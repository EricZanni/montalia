"""El aspecto de la imagen, con filtros que están en todas las versiones de FFmpeg.
La app lo enseña en directo con las tablas de color de app/miradas. Si se cambia algo aquí, hay que rehacerlas: python miradas.py"""
from pathlib import Path


def tono(contraste=1., luz=0., color=1.):
    """Contraste, luz y viveza del color."""
    return f"lutyuv=y='(val-127.5)*{contraste}+127.5+{luz * 255:.3f}':u='(val-128)*{color}+128':v='(val-128)*{color}+128'"


ASPECTOS = {
    "natural": "",
    "calida": "colorbalance=rs=.05:bs=-.06:rm=.05:bm=-.06:rh=.03:bh=-.04," + tono(color=1.08),
    "fria": "colorbalance=rs=-.04:bs=.06:rm=-.04:bm=.05," + tono(color=0.95),
    "cine": "curves=all='0/0 .25/.19 .7/.76 1/1',colorbalance=rs=-.03:bs=.05:rh=.04:bh=-.04," + tono(color=0.86),
    "viva": tono(color=1.38, contraste=1.06),
    "suave": tono(contraste=0.9, luz=0.03, color=0.94),
    "bn": "hue=s=0," + tono(contraste=1.1),
}
LADO = 32                            # tonos por color en cada tabla


def tablas(sitio):
    """Pasa una imagen con todos los colores por cada filtro: el resultado es la tabla que usa la vista en directo."""
    import numpy as np
    from PIL import Image
    from base import ff
    sitio.mkdir(exist_ok=True)
    e = np.linspace(0, 255, LADO).round().astype(np.uint8)
    b, g, r = np.meshgrid(e, e, e, indexing="ij")
    x = np.stack([r, g, b], 3).transpose(1, 0, 2, 3).reshape(LADO, LADO * LADO, 3)
    todo = sitio / "_todo.png"       # cada color ocupa un cuadro, para que no se mezcle con el de al lado
    Image.fromarray(x.repeat(4, 0).repeat(4, 1)).save(todo)
    for n, filtro in ASPECTOS.items():
        if filtro:
            f = sitio / f"{n}.png"
            ff("-i", todo, "-vf", f"scale=out_color_matrix=bt709:out_range=tv,format=yuv444p,{filtro},scale=in_color_matrix=bt709:in_range=tv,format=rgb24", "-frames:v", 1, f)
            Image.fromarray(np.asarray(Image.open(f).convert("RGB"))[2::4, 2::4]).save(f, optimize=True)
    todo.unlink()


if __name__ == "__main__":
    tablas(Path(__file__).resolve().parent.parent / "app" / "miradas")
