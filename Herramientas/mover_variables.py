"""Mueve variables a carpetas en todo el proyecto (definiciones, eventos, JsCode, rutas de datos). Uso: mover_variables.py Astraflare.json mapa.txt [--escribir]
Mapa: una linea por estructura, "Base [@Objeto,Grupo] | Carpeta=campo,campo>nuevo ; Carpeta=..."; con @ solo cambia en esos objetos."""
import json, re, sys

def leer_mapa(ruta):
    m = []
    for l in open(ruta, encoding="utf-8"):
        l = l.strip()
        if not l or l[0] == "#": continue
        base, resto = [x.strip() for x in l.split("|")]
        objs = None
        if "@" in base: base, o = [x.strip() for x in base.split("@")]; objs = o.split(",")
        cambios = {}
        for g in resto.split(";"):
            carpeta, campos = g.strip().split("=")
            for c in campos.split(","):
                a, _, b = c.strip().partition(">")
                cambios[a] = (carpeta.strip(), b or a)
        m.append((base, objs, cambios))
    return m

def mover_def(cont, base, cambios, falta):
    """cont: lista de variables. Devuelve cuantas movio."""
    partes = base.split(".")
    for p in partes:
        v = next((x for x in cont if x["name"] == p), None)
        if v is None or v.get("type") != "structure": return 0
        cont = v.setdefault("children", [])
    n, nuevos, quedan = 0, {}, []
    for h in cont:
        if h["name"] in cambios:
            c, b = cambios[h["name"]]; h = dict(h); viejo = h["name"]; h["name"] = b; nuevos.setdefault(c, []).append(h); falta.discard((base, viejo)); n += 1
        else: quedan.append(h)
    if not n: return 0
    for c, hijos in nuevos.items():
        ya = next((x for x in quedan if x["name"] == c), None)
        if ya is None: quedan.append({"name": c, "type": "structure", "children": hijos})
        elif ya.get("type") == "structure": ya["children"].extend(hijos)
        else: raise SystemExit(f"{base}: la carpeta {c} choca con una variable suelta")
        dest = nuevos[c]; nombres = [x["name"] for x in (ya or quedan[-1])["children"]]
        assert len(nombres) == len(set(nombres)), (base, c, nombres)
    cont[:] = quedan
    return n

def main():
    ruta, mapa = sys.argv[1], leer_mapa(sys.argv[2])
    p = json.load(open(ruta, encoding="utf-8"))
    falta = {(b, c) for b, _, cs in mapa for c in cs}
    # La clave exacta por estructura; las rutas mas largas primero (Boss.Muerte.Pre antes que Boss.Muerte)
    reglas = []
    for base, objs, cs in sorted(mapa, key=lambda x: -len(x[0])):
        alt = "|".join(sorted(cs, key=len, reverse=True)); b = re.escape(base)
        reglas.append((base, objs, cs, re.compile(r"(?<!\w)" + (r"(?<!\.)" if "." in base and base.split(".")[0] in ("Temporal", "Datos") else "") + b + r"\.(" + alt + r")(?!\w)"),
                       objs and re.compile(r"(?<!\w)((?:" + "|".join(objs) + r")\.(?:Variable(?:String)?\()?" + b + r")\.(" + alt + r")(?!\w)")))
    usos = {}
    def texto(s, obj=None):
        for base, objs, cs, r, ro in reglas:
            def f(m, i):
                a = m.group(i); usos[(base, a)] = usos.get((base, a), 0) + 1
                return m.group(0)[: m.start(i) - m.start(0)] + ".".join(cs[a])
            if objs is None: s = r.sub(lambda m: f(m, 1), s)
            else:
                s = ro.sub(lambda m: f(m, 2), s)
                if obj in objs and re.match(re.escape(base) + r"\.", s): s = r.sub(lambda m: f(m, 1), s, count=1)
        return s
    def rec(x):
        if isinstance(x, dict):
            if isinstance(x.get("parameters"), list) and isinstance(x.get("type"), dict):
                ps = x["parameters"]
                for i, q in enumerate(ps):
                    ps[i] = texto(q, ps[i - 1] if i else None)
            for k, v in x.items():
                if k == "parameters" and isinstance(x.get("type"), dict): continue
                if isinstance(v, str):
                    if k not in ("name", "type"): x[k] = texto(v)
                else: rec(v)
        elif isinstance(x, list):
            for i, v in enumerate(x):
                if isinstance(v, str): x[i] = texto(v)
                else: rec(v)
    # Definiciones: globales, escenas, objetos y valores por instancia
    n = 0
    listas = [(p["variables"], None)]
    objetos = [(o["name"], o) for o in p["objects"]]
    for l in p["layouts"]:
        listas.append((l["variables"], None)); objetos += [(o["name"], o) for o in l["objects"]]
        listas += [(i.get("initialVariables", []), i["name"]) for i in l["instances"]]
    for e in p["externalLayouts"]: listas += [(i.get("initialVariables", []), i["name"]) for i in e["instances"]]
    listas += [(o.get("variables", []), nom) for nom, o in objetos]
    for base, objs, cs in sorted(mapa, key=lambda x: -len(x[0])):
        for l, dueno in listas:
            if objs is None or dueno in objs: n += mover_def(l, base, cs, falta)
    rec(p)
    print("definiciones movidas:", n, "| textos cambiados:", sum(usos.values()))
    if falta: print("NO DEFINIDAS:", sorted(falta))
    sin = [f"{b}.{c}" for b, _, cs in mapa for c in cs if (b, c) not in usos]
    if sin: print("SIN USO EN EVENTOS:", sin)
    if "--escribir" in sys.argv: open(ruta, "w", encoding="utf-8").write(json.dumps(p, indent=2, ensure_ascii=False) + "\n")

main()
