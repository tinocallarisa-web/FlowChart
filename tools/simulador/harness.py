# -*- coding: utf-8 -*-
"""Simulador Playwright de Flow Chart: ver el visual dibujado antes de pasarlo a Desktop.

Carga la última build (.tmp/drop/visual.js) con un host simulado y un dataView de tabla como el que llega de Power BI
(una columna por campo de Levels, Value y Swimlane). No reproduce el motor de Power BI: licencia real, tooltips y menús
solo se ven en Desktop. La licencia se simula: Pro (build de test) o sin plan (build --free, vista previa en edición).

Uso:  node build-test.js && python tools/simulador/harness.py [filtro]   → tools/simulador/capturas/*.png
      node build-test.js && python tools/simulador/harness.py --ficha     → capturas/ficha_*.png para tools/gen_infographic.py
--ficha: datos PÚBLICOS en inglés (FlowChart_Dataset.xlsx, Begudes Nord, de tools/datos_ejemplo.py), vista de lectura,
style.guide = False, dpr 3 y pocos píxeles lógicos (rechazo 100.3.2.2 del Treemap: texto legible). Con la build _test (Pro
forzado) ninguna captura lleva la marca de agua «Pro preview».
"""
import asyncio, csv, io, json, os, sys
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUNDLE = os.path.join(ROOT, ".tmp", "drop", "visual.js")
CSS = os.path.join(ROOT, ".tmp", "drop", "visual.css")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capturas")
GUID = json.load(io.open(os.path.join(ROOT, ".tmp", "drop", "pbiviz.json"), encoding="utf-8"))["visual"]["guid"]

STUB = r"""
window.__ev = [];
window.powerbi = { visuals: { plugins: {} }, extensibility: {} };
(function(){
 const PAL = window.__pal || ['#118DFF','#12239E','#E66C37','#6B007B','#E044A7','#744EC2','#D9B300','#D64550','#197278','#1AAB40'];
 let pi = 0; const pmap = {};
 function mkId(k){ return { __k:k, getKey(){return k;}, getSelector(){return {k};}, equals(o){return !!o && o.__k===k;}, includes(o){ return !!o && o.__k===k; } }; }
 let sel = [];
 window.__host = {
  eventService: { renderingStarted(){ __ev.push('S'); }, renderingFinished(){ __ev.push('F'); }, renderingFailed(o,m){ __ev.push('X'); console.error('FAILED', m); } },
  createSelectionManager(){ return { select(ids){ sel = Array.isArray(ids) ? ids : [ids]; return Promise.resolve(sel); }, clear(){ sel = []; return Promise.resolve(); }, getSelectionIds(){ return sel; },
     hasSelection(){ return sel.length > 0; }, registerOnSelectCallback(){}, showContextMenu(){ return Promise.resolve(); } }; },
  createSelectionIdBuilder(){ const k=[]; return { withTable(t,i){ k.push('r'+i); return this; }, withCategory(){ return this; },
     withMeasure(m){ k.push(m); return this; }, withSeries(){ return this; }, createSelectionId(){ return mkId(k.join('|')); } }; },
  createLocalizationManager(){ return { getDisplayName(k){ return k; } }; },
  tooltipService: { show(o){ window.__tip = o; }, move(){}, hide(){} },
  subSelectionService: { subSelect(){}, updateRegionOutlines(){} },
  licenseManager: { getAvailableServicePlans(){ return { then(ok){ ok({ plans: [], isLicenseUnsupportedEnv: false }); } }; },
     notifyFeatureBlocked(m){ window.__blocked = m; }, notifyLicenseRequired(){}, clearLicenseNotification(){ return Promise.resolve(); } },
  hostCapabilities: { allowInteractions: true }, locale: (window.__loc || 'en-US'),
  colorPalette: { isHighContrast: !!window.__hc, foreground:{value: window.__hc ? '#FFFFFF' : '#252423'}, background:{value: window.__hc ? '#000000' : '#FFFFFF'}, foregroundSelected:{value: window.__hc ? '#FFFF00' : '#1AEBFF'},
    getColor(k){ if (!(k in pmap)) pmap[k] = PAL[(pi++) % PAL.length]; return {value: pmap[k]}; } },
  fetchMoreData(){ return false; }, persistProperties(o){ window.__persist = o; }, launchUrl(){}, displayWarningIcon(){}, hideWarningIcon(){},
 };
})();
"""


def filas(nombre):
    return list(csv.DictReader(io.open(os.path.join(ROOT, nombre), encoding="utf-8-sig")))


def dataview(rows, niveles=("Level1", "Level2", "Level3", "Level4"), valor="Litros", swim=None, objects=None, imagenes=False):
    cols, idx = [], 0
    def col(name, roles, measure=False, fmt=None):
        nonlocal idx
        c = {"displayName": name, "queryName": "T." + name, "roles": roles, "index": idx, "isMeasure": measure}
        if fmt: c["format"] = fmt
        cols.append(c); idx += 1
    for n in niveles: col(n, {"levels": True})
    col(valor, {"value": True}, True, "#,0")
    if swim: col(swim, {"swimlane": True})
    if imagenes:
        for n in niveles: col(n + "Image", {"levelImages": True}, True)
    data = []
    for r in rows:
        fila = [r[n] for n in niveles] + [float(r[valor])]
        if swim: fila.append(r[swim])
        if imagenes: fila += [r[n + "Image"] for n in niveles]
        data.append(fila)
    return {"metadata": {"columns": cols, "objects": objects or {}}, "table": {"columns": cols, "rows": data}}


def ficha_dv(objects=None, target=False, swim=False, imagenes=False, tips=False):
    """FlowChart_Dataset.xlsx agregado como lo manda Power BI: una fila por combinación de agrupaciones, medidas sumadas."""
    import openpyxl
    ws = openpyxl.load_workbook(os.path.join(ROOT, "FlowChart_Dataset.xlsx"), read_only=True)["Flows"]
    it = ws.iter_rows(values_only=True)
    head = list(next(it))
    rows = [dict(zip(head, r)) for r in it if r[0]]
    niveles = ["Plant", "Route", "Channel", "Outlet"]
    grupos = niveles + (["Team"] if swim else [])
    medidas = ["Liters"] + (["Target"] if target else []) + (["Units", "Revenue"] if tips else [])
    agg = {}
    for r in rows:
        k = tuple(r[g] for g in grupos)
        a = agg.setdefault(k, {m: 0.0 for m in medidas} | {n + "Image": r[n + "Image"] for n in niveles})
        for m in medidas: a[m] += float(r[m])
    cols, idx = [], 0
    def col(name, roles, measure=False, fmt=None):
        nonlocal idx
        c = {"displayName": name, "queryName": "T." + name, "roles": roles, "index": idx, "isMeasure": measure}
        if fmt: c["format"] = fmt
        cols.append(c); idx += 1
    for n in niveles: col(n, {"levels": True})
    col("Liters", {"value": True}, True, "#,0")
    if target: col("Target", {"target": True}, True, "#,0")
    if swim: col("Team", {"swimlane": True})
    if tips:
        col("Units", {"tooltips": True}, True, "#,0"); col("Revenue", {"tooltips": True}, True, "#,0")
    if imagenes:
        for n in niveles: col(n + "Image", {"levelImages": True}, True)
    data = []
    for k, a in agg.items():
        f = list(k[:4]) + [round(a["Liters"], 1)]
        if target: f.append(round(a["Target"], 1))
        if swim: f.append(k[4])
        if tips: f += [round(a["Units"], 1), round(a["Revenue"], 1)]
        if imagenes: f += [a[n + "Image"] for n in niveles]
        data.append(f)
    obj = {"style": {"guide": False}}
    for c, v in (objects or {}).items(): obj[c] = {**obj.get(c, {}), **v}
    return {"metadata": {"columns": cols, "objects": obj}, "table": {"columns": cols, "rows": data}}


async def clic(pg, sel):
    await pg.click(sel)
    await pg.wait_for_timeout(350)


async def shot(browser, name, dv, W, H, view=1, dpr=2, loc=None, hc=False, pal=None, accion=None):
    pg = await browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=dpr)
    errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.set_content(f"<html><body style='margin:0;background:#FFFFFF'><div id='host' style='position:relative;width:{W}px;height:{H}px;overflow:hidden'></div></body></html>")
    await pg.add_style_tag(path=CSS)
    if loc: await pg.add_script_tag(content=f"window.__loc = '{loc}';")
    if hc: await pg.add_script_tag(content="window.__hc = true;")
    if pal: await pg.add_script_tag(content="window.__pal = " + json.dumps(pal) + ";")
    await pg.add_script_tag(content=STUB)
    await pg.add_script_tag(path=BUNDLE)
    await pg.evaluate("(g) => { window.__v = powerbi.visuals.plugins[g].create({ element: document.getElementById('host'), host: __host }); }", GUID)
    upd = "([dv, W, H, vm]) => { window.__dvUlt = dv; window.__vpUlt = {width: W, height: H}; __v.update({ dataViews: dv ? [dv] : [], viewport: window.__vpUlt, type: 2, operationKind: 0, viewMode: vm }); }"
    await pg.evaluate(upd, [dv, W, H, view])
    await pg.wait_for_timeout(300)
    await pg.evaluate(upd, [dv, W, H, view])     # segundo update: la licencia ya resuelta (como Desktop)
    await pg.wait_for_timeout(400)
    if accion:
        await accion(pg)
        await pg.wait_for_timeout(300)
    await pg.screenshot(path=os.path.join(OUT, name + ".png"))
    ev = await pg.evaluate("() => __ev.join('')")
    info = await pg.evaluate("""() => { const t = [...document.querySelectorAll('.flow-node text')].map(e => parseFloat(e.getAttribute('font-size')));
        const svg = document.querySelector('svg'); const z = svg ? svg.getBoundingClientRect().width / (svg.viewBox && svg.viewBox.baseVal ? svg.viewBox.baseVal.width || 1 : 1) : 0;
        const lg = document.querySelector('[style*="flex-wrap:wrap"]');
        let min = 99; document.querySelectorAll('#host *').forEach(el => { if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) return;
            const r = el.getBoundingClientRect(); if (!r.width || getComputedStyle(el).display === 'none' || el.closest('[style*="display:none"]')) return;
            const svg = el.closest('svg'); let f = parseFloat(getComputedStyle(el).fontSize);
            if (svg && svg.viewBox && svg.viewBox.baseVal && svg.viewBox.baseVal.width) f *= svg.getBoundingClientRect().width / svg.viewBox.baseVal.width;
            min = Math.min(min, f); });
        return { etiqueta: Math.max(0, ...t), escala: Math.round(z*100)/100, leyenda: lg ? getComputedStyle(lg).fontSize : '-', minimo: Math.round(min*10)/10 }; }""")
    await pg.close()
    print(f"  {name:28s} {W}x{H}  eventos {ev}  {json.dumps(info)}  {'ERRORES: ' + '; '.join(errs[:3]) if errs else ''}")


async def main():
    os.makedirs(OUT, exist_ok=True)
    filtro = next((a for a in sys.argv[1:] if not a.startswith("--")), "")
    S = filas("sample_data_swimlanes.csv")
    casos = [
        ("01_report_theme", dataview(S), 1100, 560, {}),
        ("02_classic", dataview(S, objects={"style": {"template": "default"}}), 1100, 560, {}),
        ("03_hc", dataview(S), 1100, 560, {"hc": True}),
        ("09_es", dataview(S, objects={"style": {"template": "ledger"}}), 1100, 560, {"loc": "es-ES"}),
        ("10_small_400x250", dataview(S, objects={"style": {"guide": False}}), 400, 250, {}),
        ("11_small_600x340", dataview(S, objects={"style": {"guide": False}}), 600, 340, {}),
        ("12_swim_signal", dataview(S, swim="Equipo", objects={"style": {"template": "signal"}}), 1100, 620, {}),
        ("04_hc_forzado", dataview(S, objects={"accessibility": {"highContrast": "on"}}), 1100, 560, {}),
        ("14_ar", dataview(S, objects={"style": {"template": "signal"}}), 1100, 560, {"loc": "ar-SA"}),
        ("15_ja", dataview(S), 1100, 560, {"loc": "ja-JP"}),
        ("16_ru", dataview(S, objects={"style": {"template": "terrace"}}), 1100, 560, {"loc": "ru-RU"}),
        ("17_imagenes_vertical", dataview(S, imagenes=True, objects={"style": {"guide": False}, "layoutSettings": {"direction": "vertical"}}), 1300, 660, {}),
        ("18_outline_niveles", dataview(S, objects={"style": {"template": "outline", "guide": False}, "dataPoint": {"colorByLevel": True}}), 1100, 560, {}),
        ("19_minimal_oscuro", dataview(S, objects={"style": {"template": "minimal", "guide": False}, "dataPoint": {"defaultColor": {"solid": {"color": "#1F2A37"}}}}), 1100, 560, {}),
        ("13_copy_format", dataview(S, objects={"style": {"copyFormat": True}}), 1100, 560, {}),
    ]
    if "--ficha" in sys.argv:
        F = ficha_dv
        # Letra del visual algo mayor y niveles más juntos: el diagrama cabe a más escala y el texto se lee en la ficha.
        SIN = {"layoutSettings": {"showMinimap": False, "showToolbar": False, "layerGap": 56, "nodeGap": 14},
               "nodeSettings": {"fontSize": 11, "badgeFontSize": 10, "width": 112, "height": 42},
               "legendSettings": {"fontSize": 10}, "linkSettings": {"labelSize": 10}, "swimlaneSettings": {"labelSize": 11}}
        def con(base, **extra):
            o = {k: dict(v) for k, v in base.items()}
            for c, v in extra.items(): o[c] = {**o.get(c, {}), **v}
            return o
        ETQ = con(SIN, linkSettings={"showLabels": True, "labelContent": "value", "labelSize": 10},
                  layoutSettings={"showLevelHeaders": True, "headerSize": 11, "layerGap": 90})
        REGLA = {"basis": "variance", "rule1On": True, "rule1Op": "lt", "rule1Value": -5, "rule1Color": {"solid": {"color": "#C0392B"}}}
        async def variantes(pg):
            await clic(pg, ".flow-variants-toggle")
            await clic(pg, ".flow-variant-row[data-variant-index='0']")
        # En las imágenes que se ven a menos escala, sin número de paso (la letra más pequeña del visual).
        PEQ = con(SIN, nodeSettings={"showStepNumber": False})
        # Infografías (se ven a menos de 1:1): letra aún mayor y nodos más juntos.
        GRANDE = con(PEQ, nodeSettings={"fontSize": 13, "badgeFontSize": 12, "height": 48, "width": 100})
        CENTRAL = con(GRANDE, linkSettings={"showLabels": True, "labelContent": "value", "labelSize": 12}, legendSettings={"show": False},
                      layoutSettings={"showLevelHeaders": True, "headerSize": 13, "layerGap": 120, "nodeGap": 4})
        casos = [
            # Infografía Free: imagen central, ancha y baja como su hueco (852 x 292), con cabeceras de nivel y etiquetas
            ("ficha_central", F(CENTRAL), 940, 322, {}),
            # Infografía Pro: los mismos datos, sin y con licencia
            ("ficha_free", F(con(GRANDE, layoutSettings={"layerGap": 36, "nodeGap": 6}, legendSettings={"fontSize": 12})), 680, 440, {}),
            ("ficha_pro", F(con(GRANDE, rules=REGLA, layoutSettings={"layerGap": 36, "nodeGap": 6}, legendSettings={"fontSize": 12}, swimlaneSettings={"labelSize": 13}),
                            target=True, swim=True, imagenes=True), 680, 440, {}),
            # Capturas: una idea cada una (hueco de 970 x 590 a 1366 x 768: 720 x 436 lógicos, escala 1,35)
            ("ficha_flujo", F(ETQ), 720, 436, {}),
            ("ficha_kpi", F(con(SIN, rules=REGLA), target=True), 720, 436, {}),
            ("ficha_variants", F(con(SIN, layoutSettings={"showToolbar": True})), 720, 436, {"accion": variantes}),
        ]
        # Los tres tamaños, a la misma escala en la imagen (OKviz D06)
        for t, (w, h) in {"l": (600, 340), "m": (480, 280), "s": (380, 220)}.items():
            casos.append(("ficha_size_" + t, F(PEQ), w, h, {}))
        for st in ("boardroom", "terrace"):
            casos.append(("ficha_style_" + st, F(con(GRANDE, style={"template": st}, layoutSettings={"layerGap": 36, "nodeGap": 6})), 560, 440, {}))
        casos = [(n, d, W, H, {"view": 0, "dpr": 3, **kw}) for n, d, W, H, kw in casos]
    elif "--free" in sys.argv:
        casos = [("20_free_edit_aurora", dataview(S, objects={"style": {"template": "aurora"}}), 1100, 560, {}),
                 ("21_free_read_aurora", dataview(S, objects={"style": {"template": "aurora"}}), 1100, 560, {"view": 0}),
                 ("22_free_swim", dataview(S, swim="Equipo"), 1100, 620, {})]
    for st in () if ("--free" in sys.argv or "--ficha" in sys.argv) else ("boardroom", "ledger", "editorial", "signal", "aurora", "terrace"):
        casos.append(("05_style_" + st, dataview(S, objects={"style": {"template": st}}), 1100, 560, {}))
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, dv, W, H, kw in casos:
            if filtro and filtro not in name: continue
            await shot(b, name, dv, W, H, **kw)
        await b.close()


if __name__ == "__main__":
    asyncio.run(main())
