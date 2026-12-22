# -*- coding: utf-8 -*-
"""stringResources (44 idiomas de Power BI), src/strings.ts y la lista de pbiviz.json desde tools/caps_en.json +
tools/ui_en.json + tools/i18n/<locale>.json.

Desde 1.3.0.0 las traducciones van en un fichero por idioma (como Sankey), por TEXTO inglés, no por clave: el mismo
texto en dos claves se traduce una vez. tools/i18n/_fuente.json lista los textos que hay que traducir, con su clave.
Ejecutar desde la raíz:  python tools/gen_capabilities.py && python tools/extract_ui.py && python tools/i18n.py
Con --fuente solo escribe tools/i18n/_fuente.json (y dice qué falta en cada idioma), sin tocar nada más.
"""
import io, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
I18N = os.path.join(ROOT, "tools", "i18n")
POWERBI = ["ar-SA", "bg-BG", "ca-ES", "cs-CZ", "da-DK", "de-DE", "el-GR", "en-US", "es-ES", "et-EE", "eu-ES", "fi-FI",
           "fr-FR", "gl-ES", "he-IL", "hi-IN", "hr-HR", "hu-HU", "id-ID", "it-IT", "ja-JP", "kk-KZ", "ko-KR", "lt-LT",
           "lv-LV", "ms-MY", "nb-NO", "nl-NL", "pl-PL", "pt-BR", "pt-PT", "ro-RO", "ru-RU", "sk-SK", "sl-SI",
           "sr-Cyrl-RS", "sr-Latn-RS", "sv-SE", "th-TH", "tr-TR", "uk-UA", "vi-VN", "zh-CN", "zh-TW"]
PH = re.compile(r"\{\d+\}")


def cargar(p):
    return json.load(io.open(p, encoding="utf-8"))


def main():
    caps, ui = cargar(os.path.join(ROOT, "tools", "caps_en.json")), cargar(os.path.join(ROOT, "tools", "ui_en.json"))
    todo = dict(caps)
    todo.update(ui)
    textos = sorted(set(todo.values()))
    fuente = {t: sorted(k for k, v in todo.items() if v == t) for t in textos}
    os.makedirs(I18N, exist_ok=True)
    io.open(os.path.join(I18N, "_fuente.json"), "w", encoding="utf-8", newline="\n").write(
        json.dumps(fuente, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    errores, por_idioma = [], {"en-US": dict(todo)}
    for loc in POWERBI:
        if loc == "en-US":
            continue
        p = os.path.join(I18N, loc + ".json")
        T = cargar(p) if os.path.exists(p) else {}
        faltan = [t for t in textos if not str(T.get(t, "")).strip()]
        if faltan:
            errores.append("%s: faltan %d (%s)" % (loc, len(faltan), " | ".join(faltan[:4])))
            continue
        for t in textos:
            if sorted(PH.findall(t)) != sorted(PH.findall(T[t])):
                errores.append("%s: marcadores distintos en %r" % (loc, t))
        por_idioma[loc] = {k: T[v] for k, v in todo.items()}
    if "--fuente" in sys.argv:
        print("%d textos en tools/i18n/_fuente.json" % len(textos))
        print("\n".join(errores) or "Todos los idiomas completos.")
        return
    if errores:
        sys.exit("Traducciones incompletas:\n  " + "\n  ".join(errores))
    for lang, d in por_idioma.items():
        carpeta = os.path.join(ROOT, "stringResources", lang)
        os.makedirs(carpeta, exist_ok=True)
        # resources.resjson: solo las claves de capabilities (es lo que lee Power BI para el panel)
        res = {k: d[k] for k in caps}
        io.open(os.path.join(carpeta, "resources.resjson"), "w", encoding="utf-8", newline="\n").write(
            json.dumps(res, indent=2, ensure_ascii=False, sort_keys=True) + "\n")
    # strings.ts: todo (capabilities y textos propios), porque Desktop no traduce lo que no está en capabilities
    tabla = {lang: d for lang, d in por_idioma.items() if lang != "en-US"}
    ts = ("// Textos del visual por idioma. Generado por tools/i18n.py: no editar a mano.\n"
          "// Desktop solo traduce con getDisplayName las claves de capabilities; el resto viaja en el bundle.\n"
          "export const STRINGS: Record<string, Record<string, string>> = "
          + json.dumps(tabla, ensure_ascii=False, indent=1, sort_keys=True) + ";\n")
    io.open(os.path.join(ROOT, "src", "strings.ts"), "w", encoding="utf-8", newline="\n").write(ts)
    # pbiviz.json: la lista de stringResources, los 44
    pp = os.path.join(ROOT, "pbiviz.json")
    pb = cargar(pp)
    pb["stringResources"] = ["./stringResources/%s/resources.resjson" % l for l in POWERBI]
    io.open(pp, "w", encoding="utf-8", newline="\n").write(json.dumps(pb, indent=4, ensure_ascii=False) + "\n")
    print("%d claves, %d textos, %d idiomas" % (len(todo), len(textos), len(por_idioma)))


if __name__ == "__main__":
    main()
