"""Escribe el MP4 fotograma a fotograma."""
import subprocess
from base import FF, FPS
from codifica import h264


class Pelicula:
    def __init__(s, W, H, sonido, archivo, calidad=16, clave=60):
        s.p = subprocess.Popen(
            [FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(sonido),
             "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709:out_range=tv", *h264(calidad), "-g", str(clave),
             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "copy",
             "-movflags", "+faststart", str(archivo)], stdin=subprocess.PIPE)

    def pon(s, datos):
        s.p.stdin.write(datos)

    def cierra(s):
        s.p.stdin.close()
        if s.p.wait():
            raise SystemExit("No se pudo guardar el vídeo.")
