# -*- coding: utf-8 -*-
"""Simulador Playwright de KPI Card Pro 2.6: el texto encoge con el visual (norma de la colección) antes de retirar
nada, a los tamaños reales de un informe (tarjetas de ~200×100 en fila), no solo a página completa.
Datos: Begudes Nord (ficticia).

    node build-test.js
    python tools/simulador/harness.py
"""
import asyncio, io, json, os, sys
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capturas")
DROP = os.path.join(ROOT, ".tmp", "drop")
FALLOS = []

STUB = r"""
window.__ev = [];
window.powerbi = { visuals: { plugins: {} }, extensibility: {} };
(function(){
 function mkId(k){ return { __k:k, getKey(){return k;}, getSelector(){return {k};}, equals(o){return !!o && o.__k===k;}, includes(o){ return !!o && o.__k===k; } }; }
 window.__host = {
  eventService: { renderingStarted(){ __ev.push('S'); }, renderingFinished(){ __ev.push('F'); }, renderingFailed(o,m){ __ev.push("X"); console.error("FAILED", m); } },
  createSelectionManager(){ return { select(){ return Promise.resolve([]); }, clear(){ return Promise.resolve(); }, getSelectionIds(){ return []; },
     hasSelection(){ return false; }, registerOnSelectCallback(cb){}, showContextMenu(){ return Promise.resolve(); } }; },
  createSelectionIdBuilder(){ const k=[]; return { withMatrixNode(n){ k.push(String(n && n.value)); return this; }, withCategory(){ return this; },
     withMeasure(m){ k.push(m); return this; }, withSeries(){ return this; }, createSelectionId(){ return mkId(k.join('|')); } }; },
  createLocalizationManager(){ return { getDisplayName(k){ return k; } }; },
  licenseManager: { getAvailableServicePlans(){ return Promise.resolve({ plans: [], isLicenseUnsupportedEnv: false, isLicenseInfoAvailable: true }); },
     notifyLicenseRequired(){ return Promise.resolve(true); }, notifyFeatureBlocked(){ return Promise.resolve(true); }, clearLicenseNotification(){ return Promise.resolve(true); } },
  tooltipService: { enabled(){ return true; }, show(){}, move(){}, hide(){} },
  subSelectionService: { subSelect(){}, updateRegionOutlines(){} },
  hostCapabilities: { allowInteractions: true }, locale: 'en-US',
  colorPalette: { isHighContrast: false, foreground:{value:'#252423'}, background:{value:'#FFFFFF'}, foregroundSelected:{value:'#1AEBFF'},
    getColor(){ return {value:'#118DFF'}; } },
  persistProperties(){}, launchUrl(){}, applyJsonFilter(){},
 };
})();
"""


def dv(objects=None, prior=True, target=True, sec=True):
    srcs = [("Net sales", "measure", 4_870_000)]
    if prior: srcs.append(("Net sales PY", "priorPeriod", 4_410_000))
    if target: srcs.append(("Budget", "target", 5_000_000))
    if sec:
        srcs += [("Cases", "secondaryKpis", 1_240_500), ("Drop size", "secondaryKpis", 18.4)]
    sources = [{"displayName": n, "queryName": f"Sum(S.{n})", "roles": {r: True}, "isMeasure": True, "format": "#,0", "index": i}
               for i, (n, r, _) in enumerate(srcs)]
    values = {str(i): {"value": v} for i, (_, _, v) in enumerate(srcs)}
    return {"metadata": {"columns": sources, "objects": objects or {}},
            "matrix": {"rows": {"root": {"children": [{"level": 0, "values": values}]}, "levels": []},
                       "columns": {"root": {"children": [{"level": 0, "levelSourceIndex": i} for i in range(len(srcs))]},
                                   "levels": [{"sources": sources}]},
                       "valueSources": sources}}


REGIONES = [("North", 1_420_000, 1_310_000, 1_500_000), ("South", 980_000, 1_020_000, 1_000_000),
            ("East", 1_260_000, 1_100_000, 1_200_000), ("West", 1_210_000, 980_000, 1_300_000),
            ("Islands", 410_000, 395_000, 450_000), ("Andorra", 120_000, 101_000, 110_000),
            ("Centre", 760_000, 700_000, 800_000), ("Coast", 640_000, 655_000, 600_000),
            ("Mountain", 330_000, 310_000, 300_000)]


BANDERA = ("data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")


def dv_sm(objects=None, n=4, trend=False, sec=False, img=False):
    """Small multiples por región; con trend, 12 meses por tarjeta (Pro); con sec, dos secundarios (como la
    captura de Tino del 21-11: tendencia y Units/Margin en cada tarjeta)."""
    srcs = [("Net sales", "measure"), ("Net sales PY", "priorPeriod"), ("Budget", "target")]
    if sec: srcs += [("Units", "secondaryKpis"), ("Margin", "secondaryKpis"), ("Units PY", "secondaryPrior"), ("Margin PY", "secondaryPrior")]
    if img: srcs += [("Flag", "image")]
    sources = [{"displayName": nm, "queryName": f"Sum(S.{nm})", "roles": {r: True}, "isMeasure": True, "format": "#,0", "index": i}
               for i, (nm, r) in enumerate(srcs)]
    reg = {"displayName": "Region", "queryName": "S.Region", "roles": {"smallMultiples": True}, "index": len(srcs)}
    mes = {"displayName": "Month", "queryName": "S.Month", "roles": {"trend": True}, "index": len(srcs) + 1}
    def vals(v, py, bu):
        d = {"0": {"value": v}, "1": {"value": py}, "2": {"value": bu}}
        if sec: d.update({"3": {"value": round(v / 33)}, "4": {"value": round(v * 0.31)}, "5": {"value": round(v / 34)}, "6": {"value": round(v * 0.30)}})
        if img: d[str(len(srcs) - 1)] = {"value": BANDERA}
        return d
    kids = []
    for (nm, v, py, bu) in REGIONES[:n]:
        k = {"level": 0, "value": nm, "identity": {"key": nm}, "values": vals(v, py, bu)}
        if trend:
            k["children"] = [{"level": 1, "value": m, "identity": {"key": f"{nm}-{m}"},
                              "values": vals(v * (0.8 + 0.02 * m), py * (0.8 + 0.02 * m), bu)} for m in range(1, 13)]
        kids.append(k)
    levels = [{"sources": [reg]}] + ([{"sources": [mes]}] if trend else [])
    return {"metadata": {"columns": sources + [reg] + ([mes] if trend else []), "objects": objects or {}},
            "matrix": {"rows": {"root": {"children": kids}, "levels": levels},
                       "columns": {"root": {"children": [{"level": 0, "levelSourceIndex": i} for i in range(len(srcs))]},
                                   "levels": [{"sources": sources}]},
                       "valueSources": sources}}


def check(name, ok, detail=""):
    print(f"  {'OK   ' if ok else 'FALLO'} {name}{'  — ' + detail if detail else ''}")
    if not ok: FALLOS.append(name)


async def page(browser, data, W, H, name=None):
    guid = json.load(io.open(os.path.join(DROP, "pbiviz.json"), encoding="utf-8"))["visual"]["guid"]
    pg = await browser.new_page(viewport={"width": W, "height": H})
    errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.set_content(f"<html><body style='margin:0;background:#FFFFFF'><div id='host' style='position:relative;width:{W}px;height:{H}px;overflow:hidden'></div></body></html>")
    await pg.add_style_tag(path=os.path.join(DROP, "visual.css"))
    await pg.add_script_tag(content=STUB)
    await pg.add_script_tag(path=os.path.join(DROP, "visual.js"))
    await pg.evaluate("(g) => { window.__v = powerbi.visuals.plugins[g].create({ element: document.getElementById('host'), host: __host }); }", guid)
    await pg.evaluate("([dv, W, H]) => __v.update({ dataViews: [dv], viewport: {width: W, height: H}, type: 2, operationKind: 0, viewMode: 0 })", [data, W, H])
    await pg.wait_for_timeout(400)
    pg.__errs = errs
    if name:
        os.makedirs(OUT, exist_ok=True)
        await pg.screenshot(path=os.path.join(OUT, name + ".png"))
    return pg


MEDIR = """() => {
  const vis = e => e && e.offsetParent !== null && getComputedStyle(e).display !== 'none';
  const ez = e => { let z = 1, n = e; while (n) { z *= parseFloat(n.style && n.style.zoom || 1) || 1; n = n.parentElement; } return z; };
  const fs0 = e => parseFloat(getComputedStyle(e).fontSize);
  const fs = e => Math.round(fs0(e) * ez(e) * 100) / 100;
  const q = s => document.querySelector(s);
  const v = q('.kpi-value'), l = q('.kpi-label'), p = q('.kpi-variance-pill');
  const textos = Array.from(document.querySelectorAll('[data-fs0], .kpi-value, .kpi-label, .kpi-variance-pill'))
      .filter(e => vis(e) && e.textContent.trim() && !e.closest('.kpi-guide'));
  const host = document.getElementById('host').getBoundingClientRect();
  const fuera = textos.filter(e => { const r = e.getBoundingClientRect(); return r.bottom > host.bottom + 1 || r.right > host.right + 1 || r.top < host.top - 1 || r.left < host.left - 1; }).length;
  const rng = e => { const r = document.createRange(); r.selectNodeContents(e); return r.getBoundingClientRect().width; };
  const aplastados = textos.filter(e => e.offsetHeight < fs0(e) * 0.95).length;
  const sr = q('.kpi-sub-row'); let pegados = 0;
  if (sr && vis(sr)) { const k = Array.from(sr.children).map(c => c.getBoundingClientRect());
    for (let i = 1; i < k.length; i++) if (Math.abs(k[i].top - k[i-1].top) < 2 && k[i].left - k[i-1].right < 4 * ez(sr)) pegados++; }
  return { aplastados, pegados, valor: v && vis(v) ? fs(v) : null, valorCortado: v ? rng(v) > v.clientWidth + 0.5 : null,
           etiqueta: l && vis(l) ? fs(l) : null, variacion: p && vis(p) ? fs(p) : null,
           min: textos.length ? Math.min(...textos.map(fs)) : null, fuera,
           sparkline: vis(q('.kpi-sparkline')), secundarios: !!Array.from(document.querySelectorAll('.kpi-secondary-row,.kpi-secondary-stack,.kpi-secondary-stack2,.kpi-secondary-col')).find(vis) };
}"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        print("Tamaños de informe real con tamaños de letra elegidos por el autor (2.6)")
        fijo = {"mainValue": {"fontSize": 28}, "label": {"fontSize": 12}, "variance": {"fontSize": 11}}
        grande = None
        for (W, H) in ((420, 260), (260, 150), (200, 110), (200, 90), (160, 80)):
            pg = await page(b, dv(fijo), W, H, name=f"01_fijo_{W}x{H}")
            r = await pg.evaluate(MEDIR)
            if grande is None:
                grande = r
                check(f"{W}×{H}: con sitio, los tamaños elegidos", abs(r["valor"] - 28 * 4 / 3) < 0.01 and r["etiqueta"] == 16, str(r))   # 2.6: el panel va en pt (28 pt = 37,3 px; 12 pt = 16 px)
            else:
                check(f"{W}×{H}: nada se sale de la tarjeta, nada aplastado y el número no se corta", r["fuera"] == 0 and r["aplastados"] == 0 and r["pegados"] == 0 and not r["valorCortado"], str(r))
                check(f"{W}×{H}: ningún texto por debajo de 8 px × la escala mínima de la rejilla (0,4; 30-11: igual que small multiples)", (r["min"] or 99) >= 12 * 0.4 - 0.01, str(r))
                if r["etiqueta"] is not None:
                    check(f"{W}×{H}: si la etiqueta se queda, encoge con el número (proporción ~12/28)",
                          r["valor"] is not None and abs(r["etiqueta"] / r["valor"] - 12 / 28) < 0.12 or r["etiqueta"] <= 8, str(r))
            ev = await pg.evaluate("() => __ev.join('')")
            check(f"{W}×{H}: sin errores y eventos 1:1", not pg.__errs and ev.count("S") == ev.count("F") and "X" not in ev, f"{ev} {pg.__errs[:2]}")
            await pg.close()

        print("Antes de retirar, encoge: a 200×85 sin secundarios la etiqueta y la variación siguen visibles")
        pg = await page(b, dv(fijo, sec=False), 200, 85, name="02_sin_secundarios_200x85")
        r = await pg.evaluate(MEDIR)
        check("200×85: etiqueta y variación visibles, más pequeñas", r["etiqueta"] is not None and r["variacion"] is not None and r["etiqueta"] < 12 and r["fuera"] == 0, str(r))
        await pg.close()

        print("Tamaño automático (sin letra elegida): sigue llenando el visual grande")
        pg = await page(b, dv(), 900, 420, name="03_auto_900x420")
        r = await pg.evaluate(MEDIR)
        check("900×420: el número crece por encima de 28 px", (r["valor"] or 0) > 28, str(r))
        await pg.close()
        pg = await page(b, dv(), 200, 100, name="03_auto_200x100")
        r = await pg.evaluate(MEDIR)
        check("200×100 automático: nada se sale y el número entero", r["fuera"] == 0 and not r["valorCortado"], str(r))
        await pg.close()

        print("Small multiples: encoge para que entren todas sin desplazamiento y sin retirar nada")
        # Con zoom (2.6) el tamaño EN PANTALLA es letra × zoom de la tarjeta; la letra en sí no cambia.
        GRID = """() => { const g = document.querySelector('.kpi-grid'); const v = Array.from(document.querySelectorAll('.kpi-value'));
            const fs = e => parseFloat(getComputedStyle(e).fontSize);
            const z = e => { const t = e.closest('.kpi-grid > div'); return t ? (parseFloat(t.style.zoom) || 1) : 1; };
            const ap = Array.from(document.querySelectorAll('.kpi-value, .kpi-label, .kpi-variance-pill, .kpi-sub-row'))
                .filter(e => e.offsetParent !== null && e.getBoundingClientRect().height < fs(e) * z(e) * 0.95).length;
            const fondo = g.getBoundingClientRect().bottom + 0.5;
            return { tarjetas: v.length, scroll: g.scrollHeight > g.clientHeight + 1
                         || Array.from(g.children).some(t => t.getBoundingClientRect().bottom > fondo),
                     valores: [...new Set(v.map(fs))], zooms: [...new Set(Array.from(g.children).map(t => parseFloat(t.style.zoom) || 1))],
                     enPantalla: Math.min(...Array.from(document.querySelectorAll('.kpi-grid *'))
                        .filter(e => e.offsetParent !== null && e.childElementCount === 0 && e.textContent.trim()).map(e => fs(e) * z(e))),
                     aplastados: ap }; }"""
        smfijo = dict(fijo, smallMultiples={"columns": 2})
        base = 37.3333   # rejilla: el número al mismo tamaño que en la tarjeta única (30-11): 28 pt × 4/3
        for (W, H, n, espera) in ((520, 360, 4, "sitio"), (340, 200, 4, "encoge"), (340, 150, 6, "scroll")):
            pg = await page(b, dv_sm(smfijo, n), W, H, name=f"04_sm_{W}x{H}_{n}")
            r = await pg.evaluate(GRID)
            if espera == "sitio":
                check(f"SM {W}×{H} ({n}): con sitio, tamaño completo y sin scroll", r["zooms"] == [1] and abs(r["valores"][0] - base) < 0.01 and not r["scroll"], str(r))
            elif espera == "encoge":
                check(f"SM {W}×{H} ({n}): entran todas escaladas, sin scroll, mismo factor, misma estructura",
                      not r["scroll"] and len(r["zooms"]) == 1 and r["zooms"][0] < 1 and abs(r["valores"][0] - base) < 0.01 and r["aplastados"] == 0, str(r))
            else:
                check(f"SM {W}×{H} ({n}): escala (o a la mitad con scroll), mismo factor, nada aplastado",
                      len(r["zooms"]) == 1 and (not r["scroll"] or r["zooms"] == [0.4]) and r["aplastados"] == 0, str(r))
            ev = await pg.evaluate("() => __ev.join('')")
            check(f"SM {W}×{H}: sin errores y eventos 1:1", not pg.__errs and ev.count("S") == ev.count("F") and "X" not in ev, f"{ev} {pg.__errs[:2]}")
            await pg.close()

        print("Small multiples como la captura del 21-11: tendencia y secundarios, 9 tarjetas en 3 columnas")
        sm3 = dict(fijo, smallMultiples={"columns": 3})
        for (W, H) in ((560, 330), (700, 340)):
            pg = await page(b, dv_sm(sm3, 9, trend=True, sec=True, img=True), W, H, name=f"05_smfull_{W}x{H}")
            r = await pg.evaluate(GRID)
            vis = await pg.evaluate("""() => ({ nombres: Array.from(document.querySelectorAll('.kpi-label')).filter(e => e.offsetParent !== null).length,
                pills: Array.from(document.querySelectorAll('.kpi-variance-pill')).filter(e => e.offsetParent !== null).length,
                sparks: Array.from(document.querySelectorAll('.kpi-sparkline')).filter(e => e.offsetParent !== null).length,
                secs: Array.from(document.querySelectorAll('.kpi-grid > div')).filter(t => Array.from(t.querySelectorAll('.kpi-sec-value')).some(e => e.offsetParent !== null)).length,
                subs: Array.from(document.querySelectorAll('.kpi-sub-row')).filter(e => e.offsetParent !== null).length })""")
            check(f"SM completo {W}×{H}: 9 tarjetas sin scroll, mismo factor, nada aplastado",
                  r["tarjetas"] == 9 and not r["scroll"] and len(r["zooms"]) == 1 and r["aplastados"] == 0, f"{r} {vis}")
            check(f"SM completo {W}×{H}: no se retira nada (nombre, variación, prior/target, tendencia y secundarios en las 9)",
                  all(vis[k] == 9 for k in ("nombres", "sparks", "secs", "subs")) and vis["pills"] >= 9, str(vis))
            ev = await pg.evaluate("() => __ev.join('')")
            check(f"SM completo {W}×{H}: sin errores", not pg.__errs and "X" not in ev, f"{ev} {pg.__errs[:2]}")
            await pg.close()
        # Estilo fijo (Tino, 21-11): la disposición de los secundarios no cambia al reducir el visual, solo la escala.
        disp = []
        for (W, H) in ((880, 1200), (560, 330), (420, 300)):
            pg = await page(b, dv_sm(sm3, 9, trend=True, sec=True, img=True), W, H, name=f"06_estilo_{W}x{H}")
            disp.append(await pg.evaluate("() => [...new Set(Array.from(document.querySelectorAll('[class^=kpi-secondary]')).map(e => e.className))].join()"))
            await pg.close()
        check("Estilo fijo: los secundarios mantienen su disposición a 880×1200, 560×330 y 420×300", len(set(disp)) == 1 and disp[0], str(disp))
        # Sin sitio ni al mínimo (5 filas en 180 px; 3 filas completas en 260 px): completas, al mínimo, con scroll
        pg = await page(b, dv_sm(sm3, 9, trend=True, sec=True, img=True), 420, 180, name="05_smfull_420x180")
        r = await pg.evaluate(GRID)
        check("SM completo 420×180: escala; si ni a la mitad, a la mitad con scroll", len(r["zooms"]) == 1 and (not r["scroll"] or r["zooms"] == [0.4]), str(r))
        await pg.close()
        pg = await page(b, dv_sm(sm3, 9, trend=True, sec=True, img=True), 560, 260, name="05_smfull_560x260")
        r = await pg.evaluate(GRID)
        check("SM completo 560×260: escala; si ni a la mitad, a la mitad con scroll", len(r["zooms"]) == 1 and (not r["scroll"] or r["zooms"] == [0.4]), str(r))
        await pg.close()

        await b.close()
    print(f"\n{len(FALLOS)} fallos" + (": " + ", ".join(FALLOS) if FALLOS else ""))
    sys.exit(1 if FALLOS else 0)


if __name__ == "__main__":
    asyncio.run(main())
