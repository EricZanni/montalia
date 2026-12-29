"""El montaje como una lista de piezas que se pueden cambiar: subtítulos, cámara, imágenes, efectos y cortes.
base.json (preparar.py) es lo que sale de los vídeos o del audio. plan.json es lo que se ve y se edita.
Los tiempos son segundos del montaje automático entero. Lo que se quita no mueve nada: la vista lo salta y el vídeo final lo corta.
Aquí no se toca ningún vídeo: todo tarda milésimas, para poder hacerlo mientras la persona edita."""
import hashlib, json, re
import cortes, nombres
import musica as musicas
from base import FORMATOS, FPS, llano
from sonido import EFECTOS, FUERZA, NIVEL, elige

VERSION = 2
ZOOMS = {"ninguno": ((1.,), 0., 1e9), "tranquilos": ((1., 1.09, 1.03, 1.12), .03, 5.), "vivos": ((1., 1.2, 1.07, 1.3), .05, 2.6)}   # tamaños, avance, segundos por plano
DURA = {"corto": 4., "rato": 8., "siguiente": 1e9}
CUANTAS = {"video": {"grande": 2, "limpio": 4, "caja": 3, "palabra": 1}, "podcast": {"grande": 3, "limpio": 7, "caja": 6, "palabra": 1}}
r2 = lambda x: round(float(x), 3)


def sello(p):
    """De qué depende base.json. Si cambia, hay que volver a cortar."""
    return hashlib.sha1(json.dumps([VERSION, [[c["id"], bool(c.get("entero"))] for c in p["clips"]], p["respuestas"].get("idioma", "es"),
                                    p["respuestas"]["ritmo"] if p.get("tipo") != "podcast" else ""]).encode()).hexdigest()[:12]


def encaja(w, h, W, H, encaje):
    """Dónde cae un clip en la pantalla: (llena, x, y, ancho, alto)."""
    llena = encaje == "llenar" or (w > h) != (H > W)
    e = (max if llena else min)(W / w, H / h)
    return llena, (W - w * e) / 2, (H - h * e) / 2, w * e, h * e


def dura_titulo(base, R, plan):
    return (plan.get("titulo") or {}).get("dura") or min(2.6, base["D"] * .6) if R["titulo"].strip() else 0.


def total(base, R):
    if base["tipo"] == "podcast":
        return base["D"] + (3.2 if R["final"].strip() else .6)
    return base["D"] + (2. if R["final"].strip() else .5)


# ---------- lo que se quita ----------
def huecos(base, plan):
    """[(desde, hasta)] que no salen, ordenados. Entre dos trozos quitados no se deja un resto de menos de un cuarto de segundo."""
    G, R = base["frases"], []
    for i in sorted(set(plan.get("fuera", []))):
        if 0 <= i < len(G):
            a = max(0. if not i else G[i - 1]["b"], G[i]["a"] - .05)
            b = min(base["D"] if i + 1 == len(G) else G[i + 1]["a"], G[i]["b"] + .05)
            if R and a - R[-1][1] < .25:
                R[-1][1] = b
            else:
                R.append([a if a > .25 else 0., b])
    if R and base["D"] - R[-1][1] < .25:
        R[-1][1] = base["D"]
    return [(round(a * FPS) / FPS, round(b * FPS) / FPS) for a, b in R]


def salida(t, H):
    """El segundo del vídeo final en el que cae el segundo «t» del montaje entero."""
    return t - sum(min(t, b) - a for a, b in H if a < t)


# ---------- subtítulos ----------
def subtitulos(base, p, viejos=()):
    """Reparte lo que se dice. Si ya había subtítulos, parte de ellos: se conservan las palabras corregidas y los que se han movido."""
    R, tipo = p["respuestas"], base["tipo"]
    libres = [s for s in viejos if s.get("libre")]
    viejos = [s for s in viejos if not s.get("libre")]
    W = [dict(w, _s=s) for s in viejos for w in s["w"]] or [dict(w) for w in base["palabras"]]
    if not viejos:
        K = cortes.claves(cortes.frases(W))
        if tipo == "podcast":        # los nombres de las imágenes siempre se destacan
            K |= {x for m in p.get("imagenes", []) for x in nombres.trozos(m.get("nombre", "")) if len(x) > 2}
        for w in W:
            if llano(w["p"]) in K:
                w["k"] = 1
    S = []
    for i, (a, b, g) in enumerate(cortes.bloques(W, CUANTAS[tipo][R["subestilo"]], base["D"])):
        de = g[0].get("_s") or {}
        S.append({"id": f"s{i}", "a": r2(a), "b": r2(b), "w": [{k: v for k, v in w.items() if k != "_s"} for w in g],
                  **{k: de[k] for k in ("x", "y", "z", "off") if k in de}})
    return S + libres


# ---------- cámara (solo vídeo) ----------
def planos(base, R):
    """Cambia en los cortes y, si un trozo es largo, al empezar una frase."""
    tams, avance, cada = ZOOMS[R["zooms"]]
    inicios = [g["a"] for g in base["frases"]]
    L = []
    for i, s in enumerate(base["trozos"]):
        a, b = s["n0"], s["n0"] + s["n"]
        marcas = [a]
        for t in inicios:
            n = round(t * FPS)
            if a < n < b - FPS and n - marcas[-1] >= cada * FPS:
                marcas.append(n)
        for j, n in enumerate(marcas):
            fin = marcas[j + 1] if j + 1 < len(marcas) else b
            z = tams[len(L) % len(tams)]
            L.append({"id": f"c{len(L)}", "a": n, "b": fin, "z": z, "mas": r2(avance * min(1., (fin - n) / FPS / 4)), "s": i, "suave": j > 0})
    return L


# ---------- imágenes (solo podcast) ----------
def original(base, t):
    """Un segundo del audio tal como se subió, pasado al montaje."""
    for a, b, o in base["tramos"]:
        if t < a:
            return o
        if t < b:
            return o + t - a
    return base["D"]


def fotos(base, p, plan):
    """Cuándo sale cada imagen: al decir su nombre o en los minutos puestos a mano."""
    D, dura = base["D"], DURA[p["respuestas"]["duracion"]]
    I = p.get("imagenes", [])
    H = huecos(base, plan)
    dentro = lambda t: not any(a <= t < b for a, b in H)
    W = [w for s in plan["subs"] if not s.get("libre") for w in s["w"]] or base["palabras"]
    llama = [(original(base, s), m["id"]) for m in I for s in nombres.segundos(m.get("tiempos"))]
    llama += nombres.llamadas([w for w in W if dentro(w["t"])], [m for m in I if not nombres.segundos(m.get("tiempos"))])
    L, junto = [], {}
    for t, i in sorted(llama, key=lambda l: l[0]):      # varias imágenes con el mismo nombre salen una detrás de otra
        k = junto[round(t, 2)] = junto.get(round(t, 2), -1) + 1
        L.append([max(0., t - .15) + k * 3.5, i])
    L.sort(key=lambda l: l[0])
    S = []
    for t, i in L:
        if S and S[-1][2] == i and t <= S[-1][1] + 1.5:
            S[-1][1] = t + dura      # se vuelve a nombrar: se queda más
            continue
        if S:
            t = max(t, S[-1][0] + 1.5)
            S[-1][1] = min(t, S[-1][1])
        if t < D - .5:
            S.append([t, t + dura, i])
    R, q = [], 0.
    for a, b, i in S:
        if a - q <= (3 if q else .04):  # un hueco corto entre dos imágenes parecería un parpadeo
            a = q
        q = min(b, D)
        R.append({"a": r2(a), "b": r2(q), "img": i, "k": f"{i}@{a:.1f}"})
    if R and D - q < 3:              # la última aguanta hasta el final si queda poco
        R[-1]["b"] = r2(D)
    return R


def turnos(base, R, plan, hay):
    """[(desde, hasta, imagen o None)] sin huecos, tal como se ven. hay: las imágenes que existen."""
    T = total(base, R)
    F = sorted((f for f in plan.get("fotos", []) if not f.get("off") and f["img"] in hay and f["b"] > f["a"]), key=lambda f: f["a"])
    L, q = [], 0.
    for i, f in enumerate(F):
        a, b = max(q, f["a"]), min([f["b"]] + [g["a"] for g in F[i + 1:i + 2]])
        if b >= base["D"] - .05:
            b = T
        if b - a < .1:
            continue
        if a - q > .04:
            L.append((q, a, None))
        else:
            a = q
        L.append((a, b, f["img"]))
        q = b
    if q < T:
        L.append((q, T, None))
    return L


# ---------- sonido ----------
def golpe(base, plan, p):
    """El momento en que la música arranca de verdad: el primer cambio de plano entre 2 y 7 segundos."""
    if base["tipo"] == "podcast" or p["respuestas"]["ritmo"] == "tranquilo" or base["D"] <= 9 or p["respuestas"]["musica"] == "ninguna":
        return None
    return next((c["a"] / FPS for c in plan["planos"] if 2 <= c["a"] / FPS <= 7), None)


def desde(base, plan, p, carpeta):
    """En qué segundo de la canción se empieza."""
    m, g = elige(p, carpeta), golpe(base, plan, p)
    if not m or not m["entra"] or p["respuestas"]["ritmo"] == "tranquilo" and base["tipo"] != "podcast":
        return 0.
    return r2(max(0., m["entra"] - (g or 0)))


def efectos(base, plan, p):
    R, D = p["respuestas"], base["D"]
    fuerte, L = FUERZA[R["efectos"]], []
    if not fuerte:
        return L
    pon = lambda k, t, n, v: L.append({"k": k, "t": r2(t), "f": EFECTOS[n][0], "st": EFECTOS[n][1], "v": r2(v * fuerte)})
    if base["tipo"] == "podcast":
        hay = {m["id"] for m in p.get("imagenes", [])}
        for i, (a, _, img) in enumerate(turnos(base, R, plan, hay)):
            if img and a > .3:
                pon(f"foto{img}@{a:.1f}", a + .15, f"soplo-{i % 3 + 1}", .1)
    else:
        if R["titulo"].strip():
            pon("titulo", .12, "golpe-1", .3)
        for i, s in enumerate(base["trozos"]):
            if s["nuevo"]:
                pon(f"clip{i}", s["n0"] / FPS, f"soplo-{i % 3 + 1}", .13)
        g = golpe(base, plan, p)
        if g:
            pon("golpe", g, "golpe-2", .3)
            if not any(s["nuevo"] and abs(s["n0"] / FPS - g) < .02 for s in base["trozos"]) or R["cambio"] == "corte":
                L.append({"k": "destello", "t": r2(g), "luz": 1})
            if R["efectos"] == "muchos":
                pon("subida", g, "subida", .16)
        if R["efectos"] != "pocos":
            antes = -9.
            for s in plan["subs"]:
                for w in s["w"] if not s.get("libre") else ():
                    if w.get("k") and w["t"] - antes > 2:
                        pon(f"clic{w['t']:.1f}", w["t"], f"clic-{len(L) % 3 + 1}", .09)
                        antes = w["t"]
        if R["efectos"] == "muchos":
            for i, c in enumerate(plan["planos"]):
                if c["suave"]:
                    pon(f"plano{c['a']}", c["a"] / FPS, f"soplo-{i % 3 + 1}", .08)
    if R["final"].strip():
        pon("final", D + .1, "brillo", .1 if base["tipo"] == "podcast" else .14)
    return L


# ---------- juntarlo todo ----------
def junta(nuevos, viejos, letra):
    """Lo automático, respetando lo que la persona ha tocado, apagado o añadido."""
    V = {v["k"]: v for v in viejos if v.get("k")}
    R = [V[n["k"]] if n["k"] in V and (V[n["k"]].get("mano") or V[n["k"]].get("off")) else n for n in nuevos]
    tengo = {n["k"] for n in nuevos}
    R += [v for v in viejos if v.get("mano") and v.get("k") not in tengo]
    usados = {x["id"] for x in R if x.get("id")}
    n = 0
    for x in R:
        while not x.get("id"):
            if f"{letra}{n}" not in usados:
                x["id"] = f"{letra}{n}"
                usados.add(x["id"])
            n += 1
    return R


def con(base, p):
    """Las respuestas de las que depende cada parte del plan."""
    R = p["respuestas"]
    I = [[m["id"], m.get("nombre"), m.get("alias"), m.get("tiempos")] for m in p.get("imagenes", [])] if base["tipo"] == "podcast" else []
    C = {"subs": [R["subestilo"]], "planos": [R["zooms"]], "fotos": [R["duracion"], I]}
    C["fx"] = [R["efectos"], bool(R["titulo"].strip()), bool(R["final"].strip()), R["cambio"] == "corte", R["musica"] == "ninguna", C["planos"], C["fotos"], C["subs"]]
    C["desde"] = [R["musica"], C["planos"]]
    return C


def al_dia(base, p, plan, carpeta):
    """Rehace solo lo que depende de una respuesta que ha cambiado. Con plan vacío, lo hace todo."""
    nuevo, antes = json.loads(json.dumps(con(base, p))), (plan or {}).get("con", {})
    if not plan:
        plan = {"v": VERSION, "sello": base["sello"], "subs": [], "planos": [], "fotos": [], "fx": [], "fuera": list(base.get("fuera", [])), "titulo": {}, "final": {}, "musica_db": 0}
    toca = {k for k in nuevo if nuevo[k] != antes.get(k)}
    if "subs" in toca:
        plan["subs"] = subtitulos(base, p, plan["subs"])
    if "planos" in toca:
        plan["planos"] = planos(base, p["respuestas"]) if base["tipo"] != "podcast" else []
    if base["tipo"] == "podcast" and "fotos" in toca:
        hay = {m["id"] for m in p.get("imagenes", [])}
        plan["fotos"] = [f for f in junta(fotos(base, p, plan), plan["fotos"], "i") if f["img"] in hay]
    if "fx" in toca:
        plan["fx"] = junta(efectos(base, plan, p), plan["fx"], "x")
    if "desde" in toca:
        plan["desde"] = desde(base, plan, p, carpeta)
    plan["con"] = nuevo
    return plan


# ---------- lo que llega de la pantalla ----------
def limpia(d, base, p, sonidos):
    """El plan que manda la pantalla, comprobado: solo pasan los datos que se esperan y dentro de sus límites."""
    T = total(base, p["respuestas"]) + 5

    def n(x, a, b, defecto=None):
        try:
            x = float(x)
        except (TypeError, ValueError):
            if defecto is None:
                raise ValueError("Falta un número en el plan.")
            return defecto
        if x != x:
            raise ValueError("Número no válido en el plan.")
        return round(min(b, max(a, x)), 4)

    def pieza(x, letra):
        i = str(x.get("id", ""))
        if not re.fullmatch(letra + r"\w{1,12}", i):
            raise ValueError("Pieza sin nombre en el plan.")
        return {"id": i, **{k: 1 for k in ("off", "mano") if x.get(k)}, **({"k": str(x["k"])[:40]} if x.get("k") else {})}

    def sitio(x):
        return {**{k: n(x[k], 0, 1) for k in ("x", "y") if x.get(k) is not None}, **({"z": n(x["z"], .3, 4)} if x.get("z") is not None else {})}

    def rango(x):
        a = n(x.get("a"), 0, T)
        return {"a": a, "b": max(a + .05, n(x.get("b"), 0, T))}

    S = []
    for s in d["subs"][:20000]:
        W = [{"p": str(w["p"]).strip()[:60], "t": n(w["t"], 0, T), "f": n(w["f"], 0, T), **({"k": 1} if w.get("k") else {}), **({"corte": True} if w.get("corte") else {})} for w in s["w"][:60] if str(w.get("p", "")).strip()]
        if W:
            S.append({**pieza(s, "s"), **rango(s), **sitio(s), "w": W, **({"libre": 1} if s.get("libre") else {})})
    F = base["frases"]
    N = {"video": len(base.get("trozos", [])), "podcast": 0}[base["tipo"]]
    C = [{**pieza(c, "c"), "a": int(n(c["a"], 0, 1e7)), "b": int(n(c["b"], 0, 1e7)), "z": n(c["z"], 1, 3), "mas": n(c.get("mas"), 0, .5, 0.), "s": int(n(c["s"], 0, max(0, N - 1))), "suave": bool(c.get("suave")),
          **({"cx": n(c["cx"], 0, 1), "cy": n(c["cy"], 0, 1)} if c.get("cx") is not None else {})} for c in d["planos"][:5000]] if N else []
    C.sort(key=lambda c: c["a"])
    hay = {m["id"] for m in p.get("imagenes", [])}
    I = [{**pieza(f, "i"), **rango(f), "img": f["img"]} for f in d["fotos"][:5000] if f.get("img") in hay]
    X = []
    for x in d["fx"][:5000]:
        if x.get("luz"):
            X.append({**pieza(x, "x"), "t": n(x["t"], 0, T), "luz": 1})
        elif x.get("f") in sonidos:
            X.append({**pieza(x, "x"), "t": n(x["t"], 0, T), "f": x["f"], "st": n(x.get("st"), -12, 12, 0.), "v": n(x.get("v"), 0, 1.5, .1)})
    tit = d.get("titulo") or {}
    return {"v": VERSION, "sello": base["sello"], "subs": S, "planos": C, "fotos": I, "fx": X,
            "fuera": sorted({int(i) for i in d.get("fuera", []) if 0 <= int(i) < len(F)}),
            "titulo": {**sitio(tit), **({"dura": n(tit["dura"], .5, 15)} if tit.get("dura") else {})}, "final": sitio(d.get("final") or {}),
            "desde": n(d.get("desde"), 0, 3600, 0.), "musica_db": n(d.get("musica_db"), -30, 15, 0.), "con": d.get("con") if isinstance(d.get("con"), dict) else {}}


def huella(p, plan):
    """Si cambia, el vídeo final guardado ya no es lo que se ve."""
    q = {k: v for k, v in plan.items() if k != "con"}
    f = {m["id"] for m in p.get("imagenes", []) if m.get("portada")}
    return hashlib.sha1(json.dumps([p["respuestas"], q, sorted(f), p.get("musica")], sort_keys=True).encode()).hexdigest()[:16]
