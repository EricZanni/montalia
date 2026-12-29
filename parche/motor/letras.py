"""Letras y rótulos: títulos, subtítulos y palabras que aparecen una a una."""
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import base, movimiento

# nombre: (letra fuerte, grosor), (letra normal, grosor), tamaño relativo. Grosor None = la letra solo tiene uno.
TIPOS = {
    "moderna": (("Poppins-Bold", None), ("Poppins-Medium", None), .92),
    "amable": (("Quicksand", 700), ("Quicksand", 600), 1.),
    "impacto": (("BebasNeue", None), ("Poppins-Medium", None), 1.22),
    "rotunda": (("ArchivoBlack", None), ("Figtree", 600), .9),
    "revista": (("Playfair", 800), ("Playfair", 600), 1.),
    "clasica": (("Lora", 700), ("Lora", 500), 1.),
    "digital": (("Sora", 800), ("Sora", 500), .88),
    "mano": (("Kalam-Bold", None), ("Kalam-Regular", None), 1.),
    "maquina": (("JetBrainsMono", 800), ("JetBrainsMono", 500), .84),
    "potente": (("Anton", None), ("Oswald", 500), 1.08),
    "noticia": (("Oswald", 700), ("Oswald", 500), 1.06),
    "geometrica": (("Montserrat", 800), ("Montserrat", 600), .88),
    "tecnologica": (("SpaceGrotesk", 700), ("SpaceGrotesk", 500), .96),
    "comic": (("Bangers", None), ("Baloo2", 600), 1.2),
    "globo": (("Baloo2", 800), ("Baloo2", 600), 1.06),
    "caligrafia": (("Pacifico", None), ("Quicksand", 600), .88),
    "apuntes": (("Caveat", 700), ("Kalam-Regular", None), 1.3),
    "portada": (("DMSerif", None), ("Lora", 500), 1.04),
    "cine": (("Cinzel", 800), ("Cinzel", 600), .86),
}
MARGEN = 32                          # lo más cerca del borde que puede quedar un texto


@lru_cache(maxsize=256)
def fuente(letra, fuerte, tam):
    archivo, grosor = TIPOS[letra][0 if fuerte else 1]
    f = ImageFont.truetype(str(base.LETRAS / f"{archivo}.ttf"), max(8, int(tam)))
    if grosor:
        f.set_variation_by_axes([grosor])
    return f


def pega(F, color, alfa, x, y, fuerza=1.):
    """Mezcla un dibujo en el fotograma F, con su esquina en (x, y)."""
    H, W = F.shape[:2]
    h, w = alfa.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or fuerza <= 0:
        return
    a = alfa[y0 - y:y1 - y, x0 - x:x1 - x] * fuerza
    F[y0:y1, x0:x1] = (F[y0:y1, x0:x1] * (1 - a) + color[y0 - y:y1 - y, x0 - x:x1 - x] * a).astype(np.uint8)


def _capa(im):
    a = np.asarray(im)
    return a[..., 2::-1].astype(np.float32), a[..., 3:].astype(np.float32) / 255


class Rotulo:
    """Un texto repartido en líneas y centrado. Cada palabra es una capa, para poder sacarlas de una en una."""
    def __init__(s, palabras, letra, tam, ancho, color="#FFFFFF", marcas=(), vivo=None, fuerte=True, caja=False, sombra=True, lineas=2, mayusculas=False, anim="suave", escala=1.):
        """marcas: qué palabras se destacan. escala: el tamaño que ha puesto la persona; no cambia el reparto en líneas."""
        s.anim, s.largos = anim, [len(p) for p in palabras]
        pal = [((p.upper() if mayusculas else p), bool(vivo) and i < len(marcas) and bool(marcas[i])) for i, p in enumerate(palabras)]
        z = tam * (TIPOS[letra][2] if fuerte else 1.)
        while True:
            f = fuente(letra, fuerte, z)
            L, largos = s.reparte(f, pal, ancho)
            if (len(L) <= lineas and max(largos) <= ancho) or z < 22:
                break
            z *= .95
        if escala != 1:                  # las mismas líneas, más grandes o más pequeñas
            z *= escala
            f = fuente(letra, fuerte, z)
            for i, l in enumerate(L):
                L[i], x = [], 0.
                for p, k, _, _ in l:
                    L[i].append((p, k, x, f.getlength(p)))
                    x += L[i][-1][3] + f.getlength(" ")
            largos = [l[-1][2] + l[-1][3] for l in L]
        alto, m = z * 1.14, int(z * .4) + 2
        s.w, s.h = max(largos), alto * len(L)
        s.capas, s.fondo = [], None
        for i, l in enumerate(L):
            for p, k, x, a in l:
                im = Image.new("RGBA", (int(a) + 2 * m, int(alto) + 2 * m))
                sitio = (m, m + alto / 2)
                marca = k and anim == "rotulador"
                if marca:            # la palabra destacada va sobre una franja de su color
                    d = z * .13
                    ImageDraw.Draw(im).rounded_rectangle([m - d, m + alto * .06, m + a + d, m + alto * .97], z * .1, fill=vivo)
                elif sombra and not caja:
                    ImageDraw.Draw(im).text(sitio, p, font=f, anchor="lm", fill=(0, 0, 0, 220))
                    im = im.filter(ImageFilter.GaussianBlur(z * .07))
                t = Image.new("RGBA", im.size)
                ImageDraw.Draw(t).text(sitio, p, font=f, anchor="lm", fill=base.sobre(vivo) if marca else vivo if k else color)
                s.capas.append((*_capa(Image.alpha_composite(im, t)), x - largos[i] / 2 - m, (i - len(L) / 2) * alto - m, [f.getlength(p[:j + 1]) for j in range(len(p))], marca))
        s.m, s.alto = m, alto
        if caja:
            s.w, s.h = s.w + z * .8, s.h + z * .4
            im = Image.new("RGBA", (int(s.w), int(s.h)))
            ImageDraw.Draw(im).rounded_rectangle([0, 0, im.width - 1, im.height - 1], z * .3, fill=(17, 17, 20, 255))
            s.fondo = (*_capa(im), -s.w / 2, -s.h / 2)

    @staticmethod
    def reparte(f, pal, ancho):
        hueco, L, x = f.getlength(" "), [[]], 0.
        for p, k in pal:
            a = f.getlength(p)
            if L[-1] and x + a > ancho:
                L.append([])
                x = 0.
            L[-1].append((p, k, x, a))
            x += a + hueco
        return L, [l[-1][2] + l[-1][3] for l in L]

    def cabe(s, cx, cy, W, H):
        """El centro más cercano al pedido con el que el texto no se sale de la pantalla."""
        a, b = s.w / 2 + MARGEN, s.h / 2 + MARGEN
        return min(max(cx, a), max(a, W - a)), min(max(cy, b), max(b, H - b))

    def edades(s, edad):
        """Segundos que lleva cada palabra cuando el texto entero lleva «edad». Dentro de una caja entran a la vez."""
        return [edad] * len(s.capas) if s.fondo and s.anim != "letras" else movimiento.cascada(s.largos, s.anim, edad)

    def quieto(s, edad):
        """Si a los «edad» segundos ya no se mueve nada."""
        return s.edades(edad)[-1] >= max(movimiento.TEXTOS[s.anim], s.largos[-1] / movimiento.LETRAS_SEGUNDO if s.anim == "letras" else .12)

    def pinta(s, F, cx, cy, fuerza=1., edades=None):
        """edades: segundos que lleva cada palabra. Sin ellas, el texto está ya colocado."""
        if s.fondo:
            c, a, x, y = s.fondo
            pega(F, c, a, cx + x, cy + y, fuerza * (1. if not edades or s.anim == "quieta" else min(1., max(0., max(edades) / .12 + .15))))
        for i, (c, a, x, y, bordes, marca) in enumerate(s.capas):
            v = movimiento.palabra(c, a, s.anim, edades[i], s.m, s.alto, bordes, marca) if edades else (c, a, 0, 0, 1.)
            if v:
                pega(F, v[0], v[1], cx + x + v[2], cy + y + v[3], fuerza * v[4])
