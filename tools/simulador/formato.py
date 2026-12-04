# -*- coding: utf-8 -*-
"""Copiar y pegar formato (2.7). El host imita lo visto en Desktop el 04-12-2026: un color guardado como {solid:{color}}
deja la propiedad vacía (hay que guardarlo como texto) y `replace` sustituye el objeto entero.

    node build-test.js && python tools/simulador/formato.py
"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as H
from playwright.async_api import async_playwright

HOST = """([dv, W, H, loc, mode]) => {
  window.__n = 0; window.__dv = dv; window.__vm = mode; if (loc) __host.locale = loc;
  const o = dv.metadata.objects;
  const conv = p => { const r = {}; for (const k in p) { const v = p[k];
      if (v && typeof v === 'object') continue;
      r[k] = typeof v === 'string' && v[0] === '#' ? { solid: { color: v } } : v; } return r; };
  window.__up = () => __v.update({ dataViews: [JSON.parse(JSON.stringify(__dv))], viewport: { width: W, height: H }, type: 2, viewMode: __vm });
  __host.persistProperties = c => { __n++;
      for (const m of c.replace || []) o[m.objectName] = conv(m.properties);
      for (const m of c.merge || []) o[m.objectName] = Object.assign(o[m.objectName] || {}, conv(m.properties));
      for (const m of c.remove || []) for (const k in m.properties) delete o[m.objectName][k];
      setTimeout(__up, 0); };
  __up(); }"""
C = lambda h: {"solid": {"color": h}}
A = {"style": {"template": "aurora", "copyFormat": True, "guide": False}, "card": {"background": C("#c0392b"), "borderRadius": 12},
     "mainValue": {"fontSize": 26, "fontFamily": "'Segoe UI Light', wf_segoe-ui_light, helvetica, arial, sans-serif", "bold": False,
                   "color": C("#ffd167"), "displayUnit": "K", "prefix": "€"}, "status": {"show": True, "lowThreshold": 50, "goodColor": C("#00aa00")},
     "variance": {"invertColors": False, "showArrow": False}}
B = {"style": {"copyFormat": True, "guide": False}, "card": {"borderWidth": 8, "padding": 20}, "label": {"fontSize": 9, "color": C("#112233")},
     "mainValue": {"suffix": " h", "displayUnit": "none"}, "status": {"lowThreshold": 70, "highThreshold": 95, "lowerIsBetter": True},
     "variance": {"invertColors": True}, "period": {"windowSize": 6}, "accessibility": {"visualTitle": "Costs"}}


async def abrir(ctx, objs, W=560, Hh=420, loc=None, mode=1):
    d = H.dv(json.loads(json.dumps(objs)))
    pg = await H.page(ctx, d, W, Hh)
    await pg.evaluate(HOST, [d, W, Hh, loc, mode]); await pg.wait_for_timeout(150)
    return pg


async def main():
    ok = H.check
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(permissions=["clipboard-read", "clipboard-write"]); nueva = ctx.new_page
        async def np(viewport=None):
            q = await nueva(); await q.set_viewport_size(viewport); return q
        ctx.new_page = np
        a = await abrir(ctx, A)
        await a.click(".tcviz-formato button:text('Copy this format')")
        bl = await nueva(); await bl.set_content("<textarea></textarea>"); await bl.focus("textarea"); await bl.keyboard.press("Control+v")
        txt = await bl.input_value("textarea"); await bl.close(); j = json.loads(txt)["objects"]
        ok("copia colores como texto", j["card"]["background"] == "#c0392b", txt)
        ok("no viajan unidades, prefijo, umbrales ni inversión", not {"displayUnit", "prefix"} & set(j["mainValue"]) and "lowThreshold" not in j["status"] and "invertColors" not in j["variance"] and set(j["style"]) == {"template"})
        ok("tras copiar, Apply sigue apagado y lo dice", await a.is_disabled(".tcviz-formato button:text('Apply')") and "Copied" in await a.inner_text(".tcviz-formato [role=status]"))
        os.makedirs(H.OUT, exist_ok=True); await a.screenshot(path=os.path.join(H.OUT, "fmt_copiado.png"))

        q = await abrir(ctx, B)
        await q.click(".tcviz-formato textarea"); await q.keyboard.press("Control+v")
        ok("al pegar se enciende Apply", await q.is_enabled(".tcviz-formato button:text('Apply')"), await q.inner_text(".tcviz-formato [role=status]"))
        await q.screenshot(path=os.path.join(H.OUT, "fmt_pegado.png"))
        await q.evaluate("__up()"); ok("un update no borra lo pegado", len(await q.input_value(".tcviz-formato textarea")) > 100)
        await q.click(".tcviz-formato button:text('Apply')"); await q.wait_for_timeout(200)
        o = await q.evaluate("__dv.metadata.objects")
        ok("una sola llamada a persistProperties", await q.evaluate("__n") == 1)
        ok("queda el aspecto de A", o["card"] == {"background": C("#c0392b"), "borderRadius": 12} and o["mainValue"]["color"] == C("#ffd167") and o["mainValue"]["bold"] is False and o["style"]["template"] == "aurora", json.dumps(o["card"]))
        ok("lo de B que A no tenía vuelve al valor por defecto", "fontSize" not in o["label"] and "color" not in o["label"])
        ok("se conserva lo que depende del dato", o["mainValue"]["suffix"] == " h" and o["mainValue"]["displayUnit"] == "none" and o["status"]["lowThreshold"] == 70 and o["status"]["highThreshold"] == 95
           and o["status"]["lowerIsBetter"] is True and o["variance"]["invertColors"] is True and o["period"] == {"windowSize": 6} and o["accessibility"] == {"visualTitle": "Costs"}, json.dumps(o))
        ok("la guía sigue como estaba y el panel se cierra", o["style"]["guide"] is False and o["style"]["copyFormat"] is False and await q.locator(".tcviz-formato").count() == 0)
        await q.screenshot(path=os.path.join(H.OUT, "fmt_aplicado.png"))

        r = await abrir(ctx, B)
        async def pega(t): await r.fill(".tcviz-formato textarea", t); return await r.is_enabled(".tcviz-formato button:text('Apply')"), await r.inner_text(".tcviz-formato [role=status]")
        e, m = await pega("hola"); ok("texto cualquiera: rechazado", not e and "not a copied format" in m, m)
        e, m = await pega('{"tcviz":1,"visual":"pareto","objects":{}}'); ok("otro visual: rechazado", not e and "pareto" in m, m)
        e, m = await pega("x" * 200000); ok("texto enorme: rechazado", not e)
        for malo in ('null', '[]', '5', '{"tcviz":1,"visual":"kpi-card","objects":null}'):
            e, m = await pega(malo); ok("JSON raro rechazado: " + malo[:20], not e, m)
        e, m = await pega('{"tcviz":1,"visual":"kpi-card","objects":{"card":null,"__proto__":{"x":1},"mainValue":{"fontSize":9999,"bold":"yes","color":"red;}</style>","fontFamily":"a;}b{","otra":1},"general":{"formatString":"0"},"status":{"lowThreshold":1}}}')
        ok("valores fuera de tipo o de lista: se ignoran", e and "Settings ready: 1." in m, m)
        await r.click(".tcviz-formato button:text('Apply')"); await r.wait_for_timeout(200); o = await r.evaluate("__dv.metadata.objects")
        ok("el número se ajusta al máximo del panel y no entra nada más", o["mainValue"] == {"suffix": " h", "displayUnit": "none", "fontSize": 72} and "general" not in o and o["status"]["lowThreshold"] == 70, json.dumps(o["mainValue"]))

        v = await abrir(ctx, A, mode=0); ok("en lectura no sale", await v.locator(".tcviz-formato").count() == 0)
        s = await abrir(ctx, A, loc="es-ES"); ok("en español", "Copiar este formato" in await s.inner_text(".tcviz-formato")); await s.keyboard.press("Escape")
        await s.focus(".tcviz-formato textarea"); await s.keyboard.press("Escape"); await s.wait_for_timeout(150); ok("Esc lo cierra", await s.locator(".tcviz-formato").count() == 0)
        for W, Hh in ((300, 200), (200, 100)):
            z = await abrir(ctx, A, W, Hh); bb = await z.locator(".tcviz-formato").bounding_box()
            ok(f"{W}x{Hh}: dentro del visual", bb["x"] >= 0 and bb["y"] >= 0 and bb["x"] + bb["width"] <= W and bb["y"] + bb["height"] <= Hh, str(bb))
            await z.locator(".tcviz-formato button:text('Apply')").scroll_into_view_if_needed(); await z.screenshot(path=os.path.join(H.OUT, f"fmt_{W}x{Hh}.png"))
        for g in (a, q, r, v, s, z):
            ev = await g.evaluate("__ev.join('')"); ok("sin errores y eventos 1:1", not g.__errs and ev.count("S") == ev.count("F") and "X" not in ev, f"{ev} {g.__errs[:2]}")
        await b.close()
    print("FALLOS:", H.FALLOS or "ninguno"); sys.exit(bool(H.FALLOS))

asyncio.run(main())
