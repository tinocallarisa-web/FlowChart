# -*- coding: utf-8 -*-
"""Infografías y capturas de la ficha de Flow Chart (1366x768, assets/) con la plantilla común de la web.

Plantilla: C:/tcviz/datos/demo_rtm/infografias.py (la de Sankey, Gantt y Pareto). Las imágenes son del simulador
(tools/simulador/harness.py --ficha), que carga el visual real con los datos públicos de Begudes Nord
(FlowChart_Dataset.xlsx, de tools/datos_ejemplo.py). La build de prueba fuerza Pro: ninguna lleva la marca «Pro preview».
El reparto Free/Pro de 1.3 está aquí (P) y sale de src/settings.ts y capabilities.json; la ficha web (data.js) aún es la 1.2.
render() espera a que Edge escriba la imagen (04-12-2026: volvía antes y se reutilizaba la anterior).

    node build-test.js && python tools/simulador/harness.py --ficha && python tools/gen_infographic.py
Salida: assets/infographic.png, infographic-pro.png, Screenshot_1..5.png (HTML intermedios en .tmp/ficha).
"""
import html, os, shutil, subprocess, sys, tempfile, time
sys.path.insert(0, r"C:\tcviz\datos\demo_rtm")
import infografias as I
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAP = os.path.join(ROOT, "tools", "simulador", "capturas")
ASSETS = os.path.join(ROOT, "assets")
OUT = os.path.join(ROOT, ".tmp", "ficha")
os.makedirs(OUT, exist_ok=True)
e = html.escape
CSS = I.CSS % {"pop": I.uri(os.path.join(I.BASE, "tema", "Poppins"))}
LOGO = I.uri(os.path.join(I.WEB, "logos", "tcviz-logo-light.svg"))
cap = lambda n: I.uri(os.path.join(CAP, n + ".png")).replace(" ", "%20")
DATOS = "Sample data: Begudes Nord, a fictitious drinks company"

FREE_ITEMS = [
    "The complete diagram: every node and link",
    "Horizontal or vertical, zoom, fit and minimap",
    "Report theme and six classic templates",
    "Link labels, level headers, legend and tooltips",
    "Cross-filtering, keyboard and high contrast",
    "Copy and paste format between visuals",
    "44 languages; text that shrinks with the visual",
    "Accessibility card: contrast, focus, minimum text size",
]
PRO_ITEMS = [
    "Six collection styles, from Boardroom to Terrace",
    "Collapse and expand branches, node search",
    "Variants panel: the top end-to-end paths",
    "KPI badge against a Target measure",
    "Swimlanes and an image per level",
    "Extra tooltip fields",
    "Color rules by value, share or variance against Target",
]
P = {
    "name": "Flow Chart",
    "tagline": "Process and flow diagrams from a flat table: one field per step, cross-filterable, no DAX.",
    "docs": "https://tinocallarisa-web.github.io/FlowChart/support.html",
    "dataRoles": [
        {"role": "Levels", "required": True, "desc": "One field per step, in the order you drag them. At least two."},
        {"role": "Value", "required": False, "desc": "Sizes the links and nodes. Without it, each row counts 1."},
        {"role": "Target — KPI badge (Pro)", "required": False, "desc": "Actual against target on every node, ▲ or ▼."},
        {"role": "Swimlane (Pro)", "required": False, "desc": "Bands nodes by team, area or phase."},
        {"role": "Level images (Pro)", "required": False, "desc": "A Base64 image per level, in Levels order."},
        {"role": "Tooltip fields (Pro)", "required": False, "desc": "Extra measures in node and link tooltips."},
    ],
    "quickStart": [
        "Drag two or more fields into Levels, in order: Plant, Route, Channel, Outlet.",
        "Add a measure to Value; without it each row counts 1.",
        "Report theme follows your report's colours; pick a template or turn on link labels.",
        "Click a node or link to cross-filter the page.",
    ],
    "features": [{"name": x, "free": True} for x in FREE_ITEMS],
    "freemium": {"pro": PRO_ITEMS},
}


def render(h_html, png2x, png1x):
    if os.path.exists(png2x):
        os.remove(png2x)   # Edge vuelve antes de escribir la imagen: sin esto se reutilizaba la anterior (04-12-2026)
    subprocess.run([I.EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    "--allow-file-access-from-files", f"--screenshot={png2x}", "--window-size=1366,768", I.uri(h_html).replace(" ", "%20")],
                   capture_output=True, timeout=90)
    antes = -1
    for _ in range(120):
        ahora = os.path.getsize(png2x) if os.path.exists(png2x) else 0
        if ahora and ahora == antes:
            break
        antes = ahora
        time.sleep(0.5)
    Image.open(png2x).convert("RGB").resize((1366, 768), Image.LANCZOS).save(png1x, optimize=True)
    print("  ", os.path.relpath(png1x, ROOT))


def cabecera(titulo, sub, tier='<span class="pill free">Free</span><span class="pill pro">Pro</span>'):
    return (f'<div class="cab"><img class="logo" src="{LOGO}"><div class="sep"></div>'
            f'<div><h1>{e(titulo)}</h1><p>{e(sub)}</p></div><div class="tier">{tier}</div></div><div class="raya"></div>')


PIE = (f'<div class="fin"><span>tcviz.com · Power BI custom visual · {e(P["name"])}</span>'
       f'<span>{e(DATOS)} · drawn by the visual</span></div>')
FREE = '<span class="pill free">Free</span>'
PRO = '<span class="pill pro">Pro</span>'


def pagina(nombre, cuerpo, extra_css=""):
    h = os.path.join(OUT, nombre + ".html")
    open(h, "w", encoding="utf-8").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{extra_css}</style></head><body>{cuerpo}</body></html>')
    return h


# 1. Plantilla común de la web, con el diagrama como imagen central
tmp = tempfile.mkdtemp()
try:
    shutil.copy(os.path.join(CAP, "ficha_central.png"), os.path.join(tmp, "central_99.png"))
    exp, I.EXP = I.EXP, tmp
    h1 = os.path.join(OUT, "flowchart-infographic.html")
    ficha = I.ficha(P, 99, "How does the product reach the outlet?")
    assert "Power BI Desktop, TCViz theme" in ficha   # la imagen es del simulador, no de Desktop
    open(h1, "w", encoding="utf-8").write(ficha.replace("Power BI Desktop, TCViz theme", "drawn by the visual, Report theme"))
    I.EXP = exp
    render(h1, os.path.join(OUT, "flowchart-infographic@2x.png"), os.path.join(ASSETS, "infographic.png"))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# 2. Free frente a Pro con los mismos datos
DOS = """.dos{position:absolute;left:24px;right:24px;top:115px;bottom:40px;display:grid;grid-template-columns:1fr 1fr;gap:16px}
.dos .card{padding:14px 16px;display:flex;flex-direction:column}
.dos img{width:100%;border-radius:4px;display:block;border:1px solid #EEE}
.dos h2{font-size:16px} .dos .f h2{color:#3E9C5B} .dos .p h2{color:#2B6CB0}
.dos ul{list-style:none;margin-top:10px;columns:2;column-gap:18px}
.dos li{font-size:12.5px;line-height:1.35;padding-left:16px;position:relative;margin-bottom:6px;break-inside:avoid}
.dos .f li:before{content:'✓';color:#3E9C5B;position:absolute;left:0;font-weight:700}
.dos .p li:before{content:'+';color:#2B6CB0;position:absolute;left:0;font-weight:700}
.sub{font-size:12.5px;color:#666;margin:-4px 0 8px}"""
li = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)
h2 = pagina("flowchart-infographic-pro", cabecera("Free draws the flow. Pro tells you where it falls short.",
                                                 f'{P["name"]}: the same litres, from plant to outlet, without and with a licence.') + f"""
<div class="dos">
<div class="card f"><h2>Free — the complete diagram</h2><div class="sub">Litres by plant, route, channel and outlet, in the Report theme.</div>
<img src="{cap('ficha_free')}"><ul>{li(FREE_ITEMS[:6])}</ul></div>
<div class="card p"><h2>Pro — against target, by team</h2><div class="sub">KPI badge, a color rule for outlets more than 5 % behind, swimlanes and level images.</div>
<img src="{cap('ficha_pro')}"><ul>{li(PRO_ITEMS[1:7])}</ul></div>
</div>
<div class="fin"><span>tcviz.com · Power BI custom visual · {e(P["name"])}</span><span>Without a licence, Pro features are drawn under a "Pro preview" watermark while you edit.</span></div>""", DOS)
render(h2, os.path.join(OUT, "flowchart-infographic-pro@2x.png"), os.path.join(ASSETS, "infographic-pro.png"))

# 3. Capturas de la ficha: una idea por imagen (capturas de 720 x 436 lógicos en un hueco de ~970 x 590)
UNA = """.una{position:absolute;left:24px;right:24px;top:112px;bottom:40px;display:flex;gap:16px}
.una .card{padding:14px;display:flex;align-items:center;justify-content:center;flex:1;min-width:0}
.una img{max-width:100%;max-height:100%;display:block}
.una .lado{flex:0 0 300px;flex-direction:column;align-items:flex-start;justify-content:flex-start}
.una .lado h2{font-size:17px;margin-bottom:8px} .una .lado p{font-size:13.5px;line-height:1.45;color:#444;margin-bottom:10px}
.tres{position:absolute;left:24px;right:24px;top:112px;bottom:40px;display:grid;grid-template-columns:690px 1fr;grid-template-rows:auto 1fr;gap:14px}
.tres .card{padding:10px;display:flex;flex-direction:column;align-items:flex-start;min-height:0;overflow:hidden}
.tres .l{grid-row:1 / span 2}
.tres img{display:block;border:1px solid #EEE}
.tres b{font-size:12.5px;margin-bottom:6px;color:#555}
.tres .nota{font-size:13px;line-height:1.45;color:#444;margin-top:14px;max-width:640px}"""
EST = """.est{position:absolute;left:24px;right:24px;top:112px;bottom:40px;display:grid;grid-template-columns:repeat(2,1fr);gap:14px}
.est .card{padding:10px;display:flex;flex-direction:column;min-height:0;overflow:hidden}
.est img{flex:1 1 auto;min-height:0;width:100%;object-fit:contain;display:block;border-radius:3px} .est b{font-size:15px;margin-top:6px;color:#444}"""


def una(n, titulo, sub, img, lado_h, lado_p, tier):
    ps = "".join(f"<p>{e(x)}</p>" for x in lado_p)
    h = pagina(f"flowchart-shot-{n}", cabecera(titulo, sub, tier) + f"""<div class="una"><div class="card"><img src="{cap(img)}"></div>
<div class="card lado"><h2>{e(lado_h)}</h2>{ps}</div></div>""" + PIE, UNA)
    render(h, os.path.join(OUT, f"flowchart-shot-{n}@2x.png"), os.path.join(ASSETS, f"Screenshot_{n}.png"))


una(1, "How does the product reach the outlet?", "One field per step in Levels: plant, route, channel and outlet. The diagram builds itself, with no edge table and no DAX.",
    "ficha_flujo", "From a flat table to the whole flow",
    ["Repeated values at the same level merge: Direct and Wholesaler are fed by both plants.",
     "Link labels show the value, its share of the total or both; level headers name each column.",
     "Click a node or a link and the rest of the page is filtered by every row behind it."], FREE)
una(2, "Which outlets are behind target?", "KPI badge (Pro): drag a Target measure and every node shows its value and the variation against target.",
    "ficha_kpi", "Actual against target, on every node",
    ["▲ and ▼ give the direction; the badge colour, the sign.",
     "A color rule paints the nodes more than 5 % behind target: Hotels and Grocery stores.",
     "Up to three rules, by value, share of the total or variance against Target."], PRO)
una(3, "Which paths carry the most volume?", "Variants panel (Pro): the complete plant-to-outlet paths, ranked by value. Click one to trace it on the diagram.",
    "ficha_variants", "The routes that matter, ranked",
    ["Each row is a full path with its value and share of the total.",
     "The links of the traced path stay; all the others fade.",
     "Search finds a node by name, and any branch can be collapsed: the values downstream are recalculated."], PRO)
# Los tres tamaños a la misma escala (OKviz D06): x1 sobre los píxeles del visual.
K = 1.0
sz = {t: (int(w * K), int(h * K)) for t, (w, h) in {"l": (600, 340), "m": (480, 280), "s": (380, 220)}.items()}
img = lambda t: f'<img src="{cap("ficha_size_" + t)}" style="width:{sz[t][0]}px;height:{sz[t][1]}px">'
h4 = pagina("flowchart-shot-4", cabecera("It adapts to the space you give it",
            "The same visual in a large, medium and small slot, at the same scale. The whole diagram shrinks with the visual; nothing is dropped.", FREE) + f"""
<div class="tres"><div class="card l"><b>Large · 600 × 340</b>{img('l')}
<div class="nota">Text, nodes and links scale together down to 40 %; below that, scroll bars and the minimap take over. The Fit button fits any size in one click.</div></div>
<div class="card"><b>Medium · 480 × 280</b>{img('m')}</div>
<div class="card"><b>Small · 380 × 220</b>{img('s')}</div></div>""" + PIE, UNA)
render(h4, os.path.join(OUT, "flowchart-shot-4@2x.png"), os.path.join(ASSETS, "Screenshot_4.png"))
# Dos estilos grandes (uno oscuro, uno claro) y los seis nombrados en el subtítulo: nunca seis miniaturas (rechazo 100.3.2.2).
est = "".join(f'<div class="card"><img src="{cap("ficha_style_" + s)}"><b>{s.title()}</b></div>' for s in ("boardroom", "terrace"))
h5 = pagina("flowchart-shot-5", cabecera("Six collection styles",
            "Boardroom, Ledger, Editorial, Signal, Aurora and Terrace: the same looks as the rest of TCViz (Pro). Report theme and the six classic templates are free.", PRO) +
            f'<div class="est">{est}</div>' + PIE, UNA + EST)
render(h5, os.path.join(OUT, "flowchart-shot-5@2x.png"), os.path.join(ASSETS, "Screenshot_5.png"))
print("ok")
