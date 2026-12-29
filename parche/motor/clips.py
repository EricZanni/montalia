"""Leer los clips fotograma a fotograma y encajarlos en la pantalla."""
import subprocess
import cv2
import numpy as np
from base import FF, FPS
from miradas import ASPECTOS, tono


def filtro(I, w, h, encaje=None, mirada="natural"):
    """encaje None: el clip justo a ese tamaño. Si no, llenando la pantalla, o entero sobre su propio desenfoque."""
    v = "[0:v]"
    if I["hdr"]:
        v += "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
    v += f"fps={FPS},"
    if encaje is None:
        v += f"scale={w}:{h}"
    elif encaje == "llenar" or (I["w"] > I["h"]) != (h > w):
        v += f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"
    else:
        a, b = w // 8 // 2 * 2, h // 8 // 2 * 2
        v += (f"split[a][b];[a]scale={a}:{b}:force_original_aspect_ratio=increase,crop={a}:{b},gblur=sigma=6,scale={w}:{h},{tono(luz=-.09)}[f];"
              f"[b]scale={w}:{h}:force_original_aspect_ratio=decrease[c];[f][c]overlay=(W-w)/2:(H-h)/2")
    if ASPECTOS[mirada]:
        v += "," + ASPECTOS[mirada]
    return v + ",setsar=1,format=bgr24[s]"


def fotogramas(archivo, desde, n, w, h, filtro):
    """n fotogramas seguidos. Si el clip se acaba antes, se repite el último."""
    q = subprocess.Popen([FF, "-v", "error", "-nostdin", "-ss", f"{max(0., desde):.4f}", "-i", str(archivo), "-an", "-filter_complex", filtro,
                          "-map", "[s]", "-frames:v", str(n), "-f", "rawvideo", "-"], stdout=subprocess.PIPE, bufsize=w * h * 3)
    F = None
    try:
        for _ in range(n):
            b = q.stdout.read(w * h * 3)
            if len(b) == w * h * 3:
                F = np.frombuffer(b, np.uint8).reshape(h, w, 3)
            elif F is None:
                raise SystemExit("No puedo leer uno de los vídeos. Quítalo o vuelve a subirlo.")
            yield F
    finally:
        q.stdout.close()
        q.kill()
        q.wait()


def cara(F, busca=[]):
    """El centro y la barbilla de la cara más grande, de 0 a 1, o None."""
    if not busca:
        busca.append(cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml"))
    e = 640 / max(F.shape[:2])
    g = cv2.cvtColor(cv2.resize(F, None, fx=e, fy=e, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    h, w = g.shape
    L = busca[0].detectMultiScale(g, 1.1, 7, minSize=(int(min(w, h) * .14),) * 2)
    if not len(L):
        return None
    x, y, a, b = max(L, key=lambda r: r[2])
    return [round(float(v), 4) for v in ((x + a / 2) / w, (y + b / 2) / h, (y + b * 1.05) / h)]
