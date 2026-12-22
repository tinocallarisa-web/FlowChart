# -*- coding: utf-8 -*-
"""FlowChart_Dataset.xlsx: datos de ejemplo PÚBLICOS (revisor de Microsoft, quien empieza, .pbix de muestra, ficha).

Begudes Nord, fabricante de bebidas ficticio. Una fila por planta, ruta, canal, tipo de punto de venta y provincia:
  Plant → Route → Channel → Outlet           los cuatro campos de Levels, en orden (Direct y Wholesaler se repiten bajo
                                              las dos plantas: el visual los une y un nodo tiene más de un padre)
  Region                                      provincia (no es nivel: da filas y sirve de filtro)
  Liters        miles de litros (Value)
  Target        objetivo de litros (Target, insignia KPI, Pro): Hotels y Grocery stores van por detrás
  Units, Revenue                              miles de cajas y miles de € (Tooltip fields, Pro)
  Team          On-trade team / Retail team, según el canal (Swimlane, Pro)
  PlantImage … OutletImage                   un icono SVG en Base64 por nivel (Level images, Pro)
Tiene todas las columnas para probar el Pro aunque el .pbix se entregue con el Free (guía muestra.md).

  python tools/datos_ejemplo.py
"""
import base64, os, random
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rnd = random.Random(20261222)

PLANTS = {"Lleida Plant": 0.58, "Reus Plant": 0.42}
ROUTES = {"Direct": 0.55, "Wholesaler": 0.45}
CHANNELS = {
    "On-trade": (0.48, {"Bars": 0.46, "Restaurants": 0.36, "Hotels": 0.18}),
    "Off-trade": (0.52, {"Supermarkets": 0.47, "Hypermarkets": 0.33, "Grocery stores": 0.20}),
}
REGIONS = {"Barcelona": 0.47, "Girona": 0.18, "Lleida": 0.15, "Tarragona": 0.20}
TOTAL = 36000          # miles de litros al año
# Objetivo: la mayoría cerca del plan; dos tipos de punto de venta claramente por detrás y uno por delante.
PLAN = {"Hotels": 1.22, "Grocery stores": 1.15, "Bars": 0.94}
TEAM = {"On-trade": "On-trade team", "Off-trade": "Retail team"}
PRICE = {"Bars": 1.45, "Restaurants": 1.60, "Hotels": 1.70, "Supermarkets": 0.95, "Hypermarkets": 0.88, "Grocery stores": 1.10}


def icono(color, trazo):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">'
           f'<circle cx="12" cy="12" r="11" fill="{color}"/><path d="{trazo}" fill="none" stroke="white" stroke-width="1.6" '
           f'stroke-linecap="round" stroke-linejoin="round"/></svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


IMG = {   # fábrica, camión, tienda/edificio, punto de venta
    "Plant": icono("#2B6CB0", "M5 18v-6l3 2v-2l3 2v-2l3 2v4H5zM5 18h13M8 8h1M11 8h1"),
    "Route": icono("#3E9C5B", "M4 16V9h7v7M11 12h4l3 3v1h-1M4 16h1a2 2 0 0 0 4 0h4a2 2 0 0 0 4 0h1v-2"),
    "Channel": icono("#D9A441", "M6 18V9l6-4 6 4v9M6 18h12M9 18v-4h6v4"),
    "Outlet": icono("#8E5FC4", "M4 9l1-4h14l1 4M4 9v9h16V9M4 9h16M10 18v-5h4v5"),
}


def main():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Flows"
    cols = ["Plant", "Route", "Channel", "Outlet", "Region", "Liters", "Target", "Units", "Revenue", "Team",
            "PlantImage", "RouteImage", "ChannelImage", "OutletImage"]
    ws.append(cols)
    for p, pp in PLANTS.items():
        for r, pr in ROUTES.items():
            for c, (pc, outlets) in CHANNELS.items():
                for o, po in outlets.items():
                    for g, pg in REGIONS.items():
                        v = round(TOTAL * pp * pr * pc * po * pg * rnd.uniform(0.85, 1.15), 1)
                        t = round(v * PLAN.get(o, 1.0) * rnd.uniform(0.96, 1.06), 1)
                        units = round(v / 12 * rnd.uniform(0.97, 1.03), 1)          # cajas de 12 litros
                        ws.append([p, r, c, o, g, v, t, units, round(v * PRICE[o], 1), TEAM[c],
                                   IMG["Plant"], IMG["Route"], IMG["Channel"], IMG["Outlet"]])
    for i, w in enumerate([14, 12, 11, 16, 11, 9, 9, 9, 10, 15, 20, 20, 20, 20]):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i + 1)].width = w
    ws.freeze_panes = "A2"

    nota = wb.create_sheet("About")
    for fila in [
        ["Begudes Nord — fictitious drinks company. Sample data for the Flow Chart visual by TCViz."],
        ["Liters, Target and Units are thousands; Revenue is thousands of euros."],
        [""],
        ["Field well", "Column"],
        ["Levels (in this order)", "Plant, Route, Channel, Outlet"],
        ["Value", "Liters"],
        ["Target — KPI badge (Pro)", "Target"],
        ["Swimlane (Pro)", "Team"],
        ["Tooltip fields (Pro)", "Units, Revenue"],
        ["Level images (Pro)", "PlantImage, RouteImage, ChannelImage, OutletImage (drag each column in Levels order; Power BI summarises text as First)"],
    ]:
        nota.append(fila)
    nota.column_dimensions["A"].width = 28
    nota.column_dimensions["B"].width = 80

    out = os.path.join(ROOT, "FlowChart_Dataset.xlsx")
    wb.save(out)
    print("escrito", out, ws.max_row - 1, "filas")


if __name__ == "__main__":
    main()
