"""Deja un proyecto listo para editarlo en directo. Uso: preparar.py carpeta_del_proyecto
Escribe directo-<sello>.mp4 (o .m4a en un podcast): lo que se queda, ya cortado, pequeño y sin tocar; la voz limpia va a la izquierda y la original a la derecha.
Y base.json: palabras, frases, caras y trozos con los tiempos de ese montaje."""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2
import numpy as np
import cortes, plan, sonido
from base import FPS, SR, ff, info, lee
from clips import cara, filtro, fotogramas
from puntos import repasa
from salida import Pelicula

CAR = Path(sys.argv[1])
P = lee(CAR / "proyecto.json")
R, IDIOMA = P["respuestas"], P["respuestas"].get("idioma", "es")
T = CAR / "trabajo"
T.mkdir(exist_ok=True)
PODCAST = P.get("tipo") == "podcast"
LADO = 1280                          # el lado largo de la copia ligera
MUESTRAS = SR // FPS
B = {"sello": plan.sello(P), "tipo": "podcast" if PODCAST else "video", "palabras": [], "frases": [], "fuera": [], "trozos": [], "tramos": []}
f3 = lambda x: round(float(x), 3)


def frase(g, quitada):
    """Apunta una frase entera, para poder quitarla o ponerla luego."""
    if g:
        quitada and B["fuera"].append(len(B["frases"]))
        B["frases"].append({"a": f3(g[0]["t"]), "b": f3(g[-1]["f"]), "p": " ".join(w["p"] for w in g)})
        B["palabras"] += [{**{k: v for k, v in w.items() if k != "g"}, "t": f3(w["t"]), "f": f3(w["f"])} for w in g]


def oido(c):
    """Las frases de un clip, con las correcciones que se hicieron en versiones anteriores de la app."""
    G, fuera = cortes.revisadas(c, lee(CAR / f"{c['id']}.json"))
    W = repasa([{**w, "g": i} for i, g in enumerate(G) for w in g], IDIOMA)      # los signos, después de las correcciones
    G = [[w for w in W if w["g"] == i] for i in range(len(G))]
    return G, fuera


def corta_video(voz):
    n0 = 0
    with voz.open("wb") as sal:
        for c in P["clips"]:
            f = CAR / c["archivo"]
            I = info(f)
            G, fuera = oido(c)
            e = min(1., LADO / max(I["w"], I["h"]))
            w, h = (max(2, round(x * e / 2) * 2) for x in (I["w"], I["h"]))
            mios = []
            for a, b in cortes.tramos(f, c["dur"], G, set(), R["ritmo"], c.get("entero")):
                n = max(1, round((b - a) * FPS))
                mios.append({"archivo": c["archivo"], "a": a, "n0": n0, "n": n, "w": w, "h": h, "nuevo": not mios and bool(B["trozos"]), "info": I})
                n0 += n
            antes = None
            for i, g in enumerate(G):
                L = []
                for q in g:
                    m = (q["t"] + q["f"]) / 2
                    s = next((s for s in mios if s["a"] <= m < s["a"] + s["n"] / FPS), None)
                    if s:
                        o = s["n0"] / FPS - s["a"]
                        x = {"p": q["p"], "t": max(s["n0"] / FPS, q["t"] + o), "f": min((s["n0"] + s["n"]) / FPS, q["f"] + o)}
                        if s is not antes and (B["palabras"] or L):
                            x["corte"] = True
                        antes = s
                        L.append(x)
                frase(L, i in fuera)
            lleva_voz(c, I["audio"], [(round(s["a"] * SR), s["n"] * MUESTRAS) for s in mios], sal)
            B["trozos"] += mios
    return n0 / FPS


def lleva_voz(c, hay, trozos, sal):
    crudo = T / "_crudo.raw"
    if hay and trozos:
        ff("-i", CAR / c["archivo"], "-vn", "-af", "aresample=async=1:first_pts=0", "-ac", 2, "-ar", SR, "-f", "s16le", crudo)
        x = np.memmap(crudo, np.int16, "r").reshape(-1, 2) if crudo.stat().st_size else np.zeros((0, 2), np.int16)
        cortes.corta_voz(x, trozos, sal)
        del x
        crudo.unlink()
    else:
        for _, n in trozos:
            sal.write(bytes(n * 4))


def corta_audio(voz):
    base = escrito = 0                 # segundos del audio original; muestras escritas
    with voz.open("wb") as sal:
        for c in P["clips"]:
            G, fuera = oido(c)
            dur = c["dur"]
            T_ = cortes.tramos(CAR / c["archivo"], dur, G, set(), "natural", c.get("entero") or not G)
            mios, tr = [(round(a * SR), max(1, round((b - a) * SR))) for a, b in T_], []
            lleva_voz(c, True, mios, sal)
            for (a, b), (_, n) in zip(T_, mios):
                tr.append((a, b, escrito / SR))
                escrito += n
            for i, g in enumerate(G):
                L = []
                for q in g:
                    m = (q["t"] + q["f"]) / 2
                    o = next((o + m - a for a, b, o in tr if a <= m < b), None)
                    if o is not None:
                        d = (q["f"] - q["t"]) / 2
                        L.append({"p": q["p"], "t": max(0., o - d), "f": o + d})
                frase(L, i in fuera)
            B["tramos"] += [[f3(base + a), f3(base + b), f3(o)] for a, b, o in tr]
            base += dur
    return escrito / SR


def volumen(voz):
    """Cuánto suena la voz en cada fotograma, de 0 a 120."""
    x, n = np.memmap(voz, np.int16, "r").reshape(-1, 2), MUESTRAS
    v = np.array([np.sqrt(np.mean(np.square(x[i:i + n:4, 0], dtype=np.float32))) for i in range(0, len(x), n)] or [0.])
    del x
    return (np.clip(v / max(1., np.percentile(v, 95)), 0, 1.2) * 100).round().astype(int).tolist()


def pon(de, a):
    try:
        os.replace(de, a)
    except PermissionError:
        raise SystemExit("Este proyecto está abierto en otra pestaña. Ciérrala y prueba otra vez.")


print("0%", flush=True)
voz = T / "_voz.raw"
D = B["D"] = f3((corta_audio if PODCAST else corta_video)(voz))
if D < .2:
    raise SystemExit("No queda nada que montar.")
total = plan.total(B, {"final": "x"})  # con sitio para la pantalla final, esté o no
B["hablan"] = bool(B["palabras"])
B["voz"] = volumen(voz) if PODCAST else []
print("10%", flush=True)
lados = [CAR / f"voz-{B['sello']}-{int(limpia)}.flac" for limpia in ((True, False) if B["hablan"] else (False,))]      # las usa también el vídeo final


def lado(f):
    limpia, crudo = f.stem[-1] == "1", T / f"_{f.stem}.raw"
    sonido.arregla_voz(voz, total, B["hablan"], limpia, crudo, T)
    ff(*sonido.CRUDO, crudo, "-compression_level", 3, f)
    crudo.unlink()


with ThreadPoolExecutor(2) as hilos:
    for i, _ in enumerate(hilos.map(lado, lados)):
        print(f"{25 + i * 10}%", flush=True)
son = T / "_directo.m4a"
ff(*[x for f in lados for x in ("-i", f)], "-filter_complex", "[0:a]pan=mono|c0=.5*c0+.5*c1[a];" + ("[1:a]pan=mono|c0=.5*c0+.5*c1[b];" if len(lados) > 1 else "[a]asplit[a][b];") + "[a][b]join=inputs=2:channel_layout=stereo[s]",
   "-map", "[s]", "-c:a", "aac", "-b:a", "224k", "-movflags", "+faststart", son)
voz.unlink()
nombre = f"directo-{B['sello']}" + (".m4a" if PODCAST else ".mp4")
if PODCAST:
    pon(son, CAR / nombre)
else:
    S = B["trozos"]
    W, H = max(s["w"] for s in S), max(s["h"] for s in S)
    B["caja"], tmp, hechos, N = [W, H], T / "_directo.mp4", 0, round(total * FPS)
    peli = Pelicula(W, H, son, tmp, 22, 10)
    mira = set(np.linspace(0, len(S) - 1, min(len(S), 14)).round().astype(int))
    pantalla = np.zeros((H, W, 3), np.uint8)
    for i, s in enumerate(S):
        x, y = (W - s["w"]) // 4 * 2, (H - s["h"]) // 4 * 2
        s["x"], s["y"] = x, y
        pantalla[:] = 0
        for k, F in enumerate(fotogramas(CAR / s["archivo"], s["a"], s["n"], s["w"], s["h"], filtro(s["info"], s["w"], s["h"]))):
            if i in mira and k == s["n"] // 2:
                s["cara"] = cara(F)
            pantalla[y:y + s["h"], x:x + s["w"]] = F
            peli.pon(pantalla.tobytes())
            hechos += 1
            if hechos % 30 == 0:
                print(f"{.4 + .6 * hechos / N:.0%}", flush=True)
        if i + 1 < len(S) and S[i + 1]["nuevo"]:      # el último fotograma, para el paso al clip siguiente
            cv2.imencode(".jpg", F, [cv2.IMWRITE_JPEG_QUALITY, 90])[1].tofile(T / f"corte-{i + 1}.jpg")
    for _ in range(hechos, N):
        peli.pon(pantalla.tobytes())
    peli.cierra()
    for i, s in enumerate(S):        # los trozos sin mirar usan la cara más cercana de su mismo clip
        if i not in mira:
            c = [j for j in mira if S[j]["archivo"] == s["archivo"] and S[j].get("cara")]
            s["cara"] = S[min(c, key=lambda j: abs(i - j))]["cara"] if c else None
    son.unlink()
    pon(tmp, CAR / nombre)
B["directo"] = nombre
t = CAR / "_base.json"
t.write_text(json.dumps(B, ensure_ascii=False), encoding="utf-8")
pon(t, CAR / "base.json")
for f in (*CAR.glob("directo-*"), *CAR.glob("voz-*.flac")):
    if f.name != nombre and f not in lados:
        try:
            f.unlink()
        except PermissionError:      # aún se está viendo: se borra en la próxima
            pass
print("Hecho")
