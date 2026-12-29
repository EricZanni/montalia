"""Hace el vídeo final a partir del plan: lo mismo que se ve en el editor (app/montaje.js), a tamaño completo y desde los archivos originales.
Va fotograma a fotograma y con el audio en disco, para que una hora de programa no llene la memoria.
Uso: montar.py carpeta_del_proyecto salida.mp4"""
import sys
from collections import OrderedDict
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
import cortes, movimiento, plan, sonido
from base import FORMATOS, FPS, SR, aclara, bgr, ff, lee, llano, sobre
from clips import filtro, fotogramas
from letras import Rotulo
from salida import Pelicula

CAR, SALIDA = Path(sys.argv[1]), Path(sys.argv[2])
P, B, L = (lee(CAR / f) for f in ("proyecto.json", "base.json", "plan.json"))
R = P["respuestas"]
T = CAR / "trabajo"
T.mkdir(exist_ok=True)
W, H = FORMATOS[R["formato"]]
VERT, PODCAST, D = H > W, B["tipo"] == "podcast", B["D"]
AC, ANIM, CAMBIO = R["color"], R["animacion"], R["cambio"]
PASA = movimiento.CAMBIOS[CAMBIO]      # fotogramas que dura el paso de una imagen a otra
SOBRE = sobre(AC)                      # claro u oscuro, lo que se lea sobre su color
VIVA = AC if ANIM == "rotulador" else aclara(AC)   # la franja del rotulador va con el color tal cual
LISO = np.full((H, W, 3), bgr(AC), np.uint8)
ZOOM = {"ninguno": 0., "tranquilos": .05, "vivos": .13}[R["zooms"]] if PODCAST else 0.
HUECOS = plan.huecos(B, L)
TIT, TOTAL = plan.dura_titulo(B, R, L), plan.total(B, R)
sigue = lambda x: not x.get("off")


# ---------- vídeo ----------
def camara(F, z, centro):
    if z <= 1.0005:
        return F.copy()
    x, y = centro
    return cv2.warpAffine(F, np.float32([[z, 0, x * (1 - z)], [0, z, y * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


class Video:
    def __init__(s):
        s.S, s.i, s.lee, s.p, s.viejo = B["trozos"], -1, None, 0, None
        s.C = L["planos"]
        for t in s.S:
            _, x, y, w, h = plan.encaja(t["w"], t["h"], W, H, R["encaje"])
            c = t.get("cara")
            t["centro"], t["barbilla"] = ((x + c[0] * w, y + c[1] * h), (y + c[2] * h) / H) if c else ((W / 2, H * .42), 0.)
        s.barbilla = max(t["barbilla"] for t in s.S)

    def zoom(s, n):
        """Cuánto y hacia dónde se acerca la cámara en el fotograma n."""
        while s.p + 1 < len(s.C) and s.C[s.p + 1]["a"] <= n:
            s.p += 1
        c = s.C[s.p]
        de = lambda c, n: 1. if c.get("off") else c["z"] + c["mas"] * (n - c["a"]) / max(1, c["b"] - c["a"])
        z = de(c, n)
        if c["suave"] and s.p and n - c["a"] < 8:     # dentro de un mismo trozo la cámara se acerca, no salta
            q = de(s.C[s.p - 1], c["a"])
            z = q + (z - q) * (1 - (1 - (n - c["a"] + 1) / 8) ** 3)
        return z, ((c["cx"] * W, c["cy"] * H) if "cx" in c else s.S[c["s"]]["centro"])

    def fotograma(s, n, se_ve):
        n0 = round(D * FPS)
        if n < n0:
            if s.i < 0 or n >= s.S[s.i]["n0"] + s.S[s.i]["n"]:
                s.lee and s.lee.close()
                s.i += 1
                t = s.S[s.i]
                s.lee = fotogramas(CAR / t["archivo"], t["a"], t["n"], W, H, filtro(t["info"], W, H, R["encaje"], R["mirada"]))
            s.ultimo = next(s.lee)
            s.z = s.zoom(n)
        t, k = s.S[s.i], n - s.S[s.i]["n0"]
        cierra = PASA and k == t["n"] - 1 and s.i + 1 < len(s.S) and s.S[s.i + 1]["nuevo"]
        if not se_ve and not cierra:
            return None
        F = camara(s.ultimo, *s.z)
        if PASA and n < n0 and t["nuevo"] and s.viejo is not None and k < min(PASA, t["n"]):
            F = movimiento.cambio(s.viejo, F, (k + 1) / min(PASA, t["n"]), CAMBIO)
        if cierra:
            s.viejo = F.copy()
        return F


# ---------- podcast ----------
def abre(i):
    x = cv2.imdecode(np.fromfile(CAR / f"img-{i}.jpg", np.uint8), cv2.IMREAD_COLOR)
    if x is None:
        raise SystemExit("No puedo leer una de las imágenes. Quítala y vuelve a subirla.")
    return x


def cubre(x, w, h):
    e = max(w / x.shape[1], h / x.shape[0])
    y = cv2.resize(x, (max(w, round(x.shape[1] * e)), max(h, round(x.shape[0] * e))), interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC)
    a, b = (y.shape[1] - w) // 2, (y.shape[0] - h) // 2
    return y[b:b + h, a:a + w]


class Foto:
    """Una imagen a pantalla completa, o entera en una tarjeta sobre su propio desenfoque."""
    def __init__(s, i, llena):
        x = abre(i)
        if llena:
            s.w, s.h, s.x, s.y, s.r, s.fondo = W, H, 0, 0, 0, None
            s.img = cubre(x, W, H)
            return
        mw, mh, cy = (W * .88, H * .52, H * .4) if VERT else (W * .8, H * .72, H * .43)
        if not R["subtitulos"]:
            mh, cy = mh * 1.12, H * .5
        e = min(mw / x.shape[1], mh / x.shape[0])
        s.w, s.h = max(2, round(x.shape[1] * e)), max(2, round(x.shape[0] * e))
        s.x, s.y, s.r = (W - s.w) // 2, int(cy - s.h / 2), int(min(s.w, s.h, 560) * .06)
        b = cv2.GaussianBlur(cubre(x, W // 8, H // 8), (0, 0), 7)
        b = cv2.resize(b, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) * .5
        o = np.zeros((H // 4, W // 4), np.float32)
        o[max(0, s.y // 4 + 6):(s.y + s.h) // 4 + 6, s.x // 4:(s.x + s.w) // 4] = .55
        o = cv2.resize(cv2.GaussianBlur(o, (0, 0), 9), (W, H))[..., None]
        s.fondo = (b * (1 - o)).astype(np.uint8)
        s.img = cv2.resize(x, (s.w, s.h), interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC)
        m = Image.new("L", (s.w * 2, s.h * 2))
        ImageDraw.Draw(m).rounded_rectangle([0, 0, s.w * 2 - 1, s.h * 2 - 1], s.r * 2, fill=255)
        s.m = np.asarray(m.resize((s.w, s.h), Image.LANCZOS)).astype(np.float32)[..., None] / 255

    def dibuja(s, u):
        """u: de 0 a 1, cuánto se ha acercado"""
        z = 1 + ZOOM * u
        c = s.img if z == 1 else cv2.warpAffine(s.img, np.float32([[z, 0, s.w * (1 - z) / 2], [0, z, s.h * (1 - z) / 2]]), (s.w, s.h), flags=cv2.INTER_LINEAR)
        if s.fondo is None:
            return c.copy()
        F, r = s.fondo.copy(), s.r
        zona = F[s.y:s.y + s.h, s.x:s.x + s.w]
        esq = [(slice(a, b), slice(c0, d)) for a, b in ((0, r), (s.h - r, s.h)) for c0, d in ((0, r), (s.w - r, s.w))]
        guarda = [zona[q].astype(np.float32) for q in esq]
        zona[:] = c
        for q, g in zip(esq, guarda):
            zona[q] = (c[q] * s.m[q] + g * (1 - s.m[q])).astype(np.uint8)
        return F


class Podcast:
    """Cada imagen en su turno. Cuando no toca ninguna: la portada, o tu color, con la voz en barras."""
    def __init__(s):
        I = P.get("imagenes", [])
        s.T, s.k, s.fotos = plan.turnos(B, R, L, {m["id"] for m in I}), 0, OrderedDict()
        s.portada = next((m["id"] for m in I if m.get("portada")), None)
        s.tapa = Foto(s.portada, True) if s.portada else None
        s.velo = np.linspace(1, .35, H - int(H * .5), dtype=np.float32)[:, None, None]
        s.barra, s.barbilla = bgr(SOBRE if not s.portada else "#FFFFFF"), 0.

    def en_color(s):
        return s.T[s.k][2] is None and not s.portada

    def foto(s, i):
        if i not in s.fotos:
            s.fotos[i] = Foto(i, R["encaje"] == "llenar")
            while len(s.fotos) > 4:
                s.fotos.popitem(last=False)
        s.fotos.move_to_end(i)
        return s.fotos[i]

    def pantalla(s, k, t):
        a, b, i = s.T[k]
        u = min(1., max(0., (t - a) / max(6., min(b - a, 20.)))) if ZOOM else 0.
        if i:
            return s.foto(i).dibuja(u)
        F = s.tapa.dibuja(u) if s.tapa else LISO.copy()
        if s.tapa:
            y = int(H * .5)
            F[y:] = (F[y:] * s.velo).astype(np.uint8)
        n, paso = (25, 30) if VERT else (41, 32)
        cy = int(H * ((.56 if VERT else .64) if not s.tapa else (.64 if VERT else .72)))
        V = B["voz"]
        for k in range(n):           # la voz sale del centro hacia los lados
            v = V[min(len(V) - 1, max(0, int(t * FPS) - abs(k - n // 2)))] / 100 * (1 - abs(k - n // 2) / n)
            a, x = int(7 + v * 120), int(W / 2 + (k - n // 2) * paso)
            cv2.line(F, (x, cy - a // 2), (x, cy + a // 2), s.barra, 12, cv2.LINE_AA)
        return F

    def turno(s, t):
        while s.k + 1 < len(s.T) and s.T[s.k][1] <= t:
            s.k += 1
        return s.k

    def fotograma(s, n, se_ve):
        t = n / FPS
        k, j = s.turno(t), n - round(s.T[s.k][0] * FPS)
        if not se_ve:
            return None
        F = s.pantalla(k, t)
        if k and 0 <= j < PASA:
            F = movimiento.cambio(s.pantalla(k - 1, t), F, (j + 1) / PASA, CAMBIO)
        return F


# ---------- textos ----------
TAMANOS = {"video": {"grande": (118, True), "limpio": (86, False), "caja": (82, True), "palabra": (150, True)},
           "podcast": {"grande": (92, True), "limpio": (62, False), "caja": (58, True), "palabra": (132, True)}}
dice = (lambda p: p) if R["signos"] else (lambda p: cortes.limpia(p))
CLASE = Podcast() if PODCAST else Video()
hechos = OrderedDict()


def donde(e, x, y, rot):
    return rot.cabe(e["x"] * W if e.get("x") is not None else x, e["y"] * H if e.get("y") is not None else y, W, H)


def subtitulo(s, color):
    """El rótulo de un subtítulo, ya colocado: (rótulo, x, y)."""
    q = (s["id"], color)
    if q not in hechos:
        tam, gorda = TAMANOS[B["tipo"]][R["subestilo"]]
        caja, est = R["subestilo"] == "caja", R["subestilo"]
        liso = color and not caja
        ancho = W * (.86 if PODCAST else .84 if VERT else .7)
        lineas = (2 if est in ("limpio", "caja") else 1) if PODCAST else (2 if VERT and est != "palabra" else 1)
        rot = Rotulo([dice(w["p"]) for w in s["w"]], R["letra"], tam * (1.05 if PODCAST and VERT else 1), ancho, SOBRE if liso else "#FFFFFF",
                     [R["destacar"] and w.get("k") for w in s["w"]], None if liso else VIVA, gorda, caja, not liso, 3 if s.get("libre") else lineas, R["mayusculas"], ANIM, s.get("z", 1.) * R["tamano"])
        if R["sitio"]:
            x, y = (float(v) / 100 for v in R["sitio"].split(","))
        else:
            x, y = .5, (.755 if VERT else .885) if PODCAST else min(.79, max(.7, CLASE.barbilla + .07)) if VERT else .85
        hechos[q] = (rot, *donde(s, x * W, y * H, rot))
        while len(hechos) > 8:
            hechos.popitem(last=False)
    return hechos[q]


def edades(s, rot, t):
    """Segundos que lleva cada palabra. En vídeo, cada una entra al decirla."""
    ini = max(s["a"], TIT if not PODCAST and not s.get("libre") else 0)
    if PODCAST or s.get("libre") or rot.fondo or ANIM == "quieta":
        return rot.edades(t - ini + 1 / FPS)
    return [t - max(w["t"] - .1, ini) + 1 / FPS for w in s["w"]]


def rotulo(texto, tam, ancho, color, marcas, sombra, e):
    return Rotulo(texto, R["letra"], tam, ancho, color, marcas, VIVA if marcas else None, sombra=sombra, lineas=3, mayusculas=R["mayusculas"], anim=ANIM, escala=e.get("z", 1.))


tit = fin = None
palabras = R["titulo"].split()
if palabras:
    k = max(1, round(len(palabras) / 2)) if len(palabras) > 1 else 0
    tit = rotulo(palabras, 122, W * .82, SOBRE if not CLASE.portada else "#FFFFFF", (), bool(CLASE.portada), L["titulo"]) if PODCAST else \
        rotulo(palabras, 128, W * .84, "#FFFFFF", [i >= k for i in range(len(palabras))], True, L["titulo"])
    y_tit = H * (.5 if CLASE.portada else .36) if PODCAST else max(.6, CLASE.barbilla + .1 if VERT else 0) * H
    sitio_tit = donde(L["titulo"], W / 2, y_tit if PODCAST else min(y_tit, H * .92 - tit.h / 2), tit)
if R["final"].strip():
    fin = rotulo(R["final"].split(), 130 if PODCAST else 132, W * (.8 if PODCAST else .82), SOBRE, (), False, L["final"])
    sitio_fin = donde(L["final"], W / 2, H / 2, fin)


# ---------- sonido ----------
print("0%", flush=True)
F0 = [n for n in range(round(TOTAL * FPS)) if not any(a - 1e-6 <= n / FPS < b - 1e-6 for a, b in HUECOS)]
N = len(F0)
if F0[0] >= round(D * FPS):
    raise SystemExit("No queda nada que montar: has quitado todas las frases.")
dura = N / FPS
voz, entera = T / "_voz.raw", T / "_entera.raw"
limpia = CAR / f"voz-{B['sello']}-{int(B['hablan'] and R['limpia'])}.flac"
if not limpia.is_file():
    raise SystemExit("Este vídeo aún no está montado.")
ff("-i", limpia, "-f", "s16le", entera)
if HUECOS:                           # los trozos quitados, con las puntas suavizadas
    x = np.memmap(entera, np.int16, "r").reshape(-1, 2)
    q, quedan = 0., []
    for a, b in [*HUECOS, (TOTAL, TOTAL)]:
        if a > q:
            quedan.append((round(q * SR), round((a - q) * SR)))
        q = b
    with voz.open("wb") as sal:
        cortes.corta_voz(x, quedan, sal)
    del x
    entera.unlink()
else:
    voz.unlink(missing_ok=True)
    entera.rename(voz)
musica = sonido.elige(P, CAR)
if musica:
    quiero = sonido.NIVEL["podcast" if PODCAST else "video" if B["hablan"] else "sola"][R["volumen"]]
    fuerte = musica["lufs"] if musica["lufs"] is not None else sonido.mide(musica["ruta"])
    musica.update(desde=L["desde"], sube=quiero - fuerte + L["musica_db"])
FX = [{**x, "t": plan.salida(x["t"], HUECOS)} for x in L["fx"] if sigue(x) and not x.get("luz") and not any(a <= x["t"] < b for a, b in HUECOS)]
son = T / "_sonido.m4a"
sonido.mezcla(voz, dura, FX, musica, B["hablan"], son, T)
voz.unlink()

# ---------- imagen ----------
LUCES = [round(x["t"] * FPS) for x in L["fx"] if x.get("luz") and sigue(x)]
LIBRES = [s for s in L["subs"] if sigue(s) and s.get("libre")]
SUB = sorted((s for s in L["subs"] if sigue(s) and R["subtitulos"] and not s.get("libre")), key=lambda s: s["a"])
peli = Pelicula(W, H, son, SALIDA)
i0, quieta, clave_q, m, primero = 0, None, None, 0, F0[0]
for n in range(F0[-1] + 1):
    se_ve = m < N and F0[m] == n
    F = CLASE.fotograma(n, se_ve) if not PODCAST else None
    t, t2 = n / FPS, m / FPS         # segundo del montaje entero y del vídeo que sale
    if PODCAST:
        CLASE.turno(t)
    if not se_ve:
        continue
    m += 1
    while i0 < len(SUB) and SUB[i0]["b"] <= t:
        i0 += 1
    color = PODCAST and CLASE.en_color()
    ya = [s for s in SUB[i0:i0 + 9] if s["a"] <= t < s["b"] and t < D and (PODCAST or t2 >= TIT)] + [s for s in LIBRES if s["a"] <= t < s["b"]]
    E = [(s, subtitulo(s, color)) for s in ya]
    clave = None
    if PODCAST and CLASE.T[CLASE.k][2] and not ZOOM and n - round(CLASE.T[CLASE.k][0] * FPS) >= PASA and t < D and all(q[0].quieto(t - s["a"] + 1 / FPS) for s, q in E):
        clave = (CLASE.k, tuple(s["id"] for s in ya))
    if clave is None or clave != clave_q:
        if PODCAST:
            F = CLASE.fotograma(n, True)
        for q in LUCES:
            if 0 <= n - q < 6:
                F = cv2.addWeighted(F, 1 - (v := .45 * (1 - (n - q) / 6)), np.full_like(F, 255), v, 0)
        if tit and PODCAST and CLASE.T[CLASE.k][2] is None and (not CLASE.portada or t2 < 5):
            tit.pinta(F, *sitio_tit, 1. if not CLASE.portada else min(1., max(0., (5 - t2) * 2)), tit.edades(t2 + 1 / FPS))
        if tit and not PODCAST and t2 < TIT:
            tit.pinta(F, *sitio_tit, min(1., (TIT - t2) * 6), tit.edades(t2 + 1 / FPS))
        for s, (rot, x, y) in E:
            rot.pinta(F, x, y, 1., edades(s, rot, t))
        if fin and t >= D:
            q = min(1., (t - D) * (4 if PODCAST else 5) + .1)
            F = cv2.addWeighted(LISO, q, F, 1 - q, 0)
            fin.pinta(F, *sitio_fin, 1., fin.edades(t - D))
        if t2 > dura - .35:
            F = (F * max(0., (dura - t2) / .35)).astype(np.uint8)
        quieta, clave_q = F.tobytes(), clave
    peli.pon(quieta)
    if m % 30 == 0:
        print(f"{m / N:.0%}", flush=True)
peli.cierra()
son.unlink()
print("Hecho")
