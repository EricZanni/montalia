"""Guarda una imagen lista para usarla: girada como toca, sin transparencias y a un tamaño razonable."""
import subprocess, sys
from PIL import Image, ImageOps


def guarda(f, carpeta, i):
    """Deja img-<i>.jpg, la que sale en el vídeo, y <i>.jpg, la pequeña."""
    jpg = carpeta / f"_{i}.sips.jpg"
    try:
        if f.suffix.lower() in (".heic", ".heif", ".avif") and sys.platform == "darwin":    # fotos del iPhone: las convierte el propio Mac
            subprocess.run(["sips", "-s", "format", "jpeg", str(f), "--out", str(jpg)], capture_output=True, check=True)
            f = jpg
        with Image.open(f) as im:
            im = ImageOps.exif_transpose(im).convert("RGBA")
            if min(im.size) < 40:
                raise ValueError("Imagen vacía.")
            im.thumbnail((2600, 2600))
            fondo = Image.new("RGB", im.size, "white")
            fondo.paste(im, mask=im.getchannel("A"))
        fondo.save(carpeta / f"img-{i}.jpg", quality=93)
        fondo.thumbnail((640, 640))
        fondo.save(carpeta / f"{i}.jpg", quality=85)
    finally:
        jpg.unlink(missing_ok=True)
