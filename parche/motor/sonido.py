"""Mezcla final: voz, música y efectos."""
import random, shutil, subprocess
from functools import lru_cache
import numpy as np
import musica as musicas
from base import FF, SONIDOS, SR, ff
from limpia import ECUALIZA, PRESENCIA, limpia_crudo

CRUDO = ["-f", "s16le", "-ar", SR, "-ac", 2, "-i"]
# cuánto suena la música, en LUFS: debajo de una voz, en un podcast o sola
NIVEL = {"video": {"baja": -32, "media": -26, "alta": -21}, "podcast": {"baja": -37, "media": -32, "alta": -27}, "sola": {"baja": -20, "media": -16, "alta": -14}}
FUERZA = {"ninguno": 0., "pocos": .6, "normal": 1., "muchos": 1.7}
# cada efecto sale de un archivo de «Mis sonidos», más grave o más agudo (en semitonos)
EFECTOS = {"golpe-1": ("whoosh-transition.wav", -3), "golpe-2": ("whoosh-transition.wav", -5), "soplo-1": ("whoosh-wind.wav", 0), "soplo-2": ("swish.wav", -1), "soplo-3": ("whoosh-wind.wav", 2),
           "clic-1": ("mouse-click.wav", 0), "clic-2": ("mouse-click.wav", 1.5), "clic-3": ("mouse-click.wav", -1.5), "subida": ("riser-metallic.wav", 0), "brillo": ("whoosh-wind.wav", 4)}


def elige(p, carpeta):
    """La canción pedida, o una de ese estilo (siempre la misma para un mismo proyecto). None si no se quiere."""
    m = musicas.vale(p["respuestas"]["musica"])
    if m == "ninguna":
        return None
    if m == "propia":
        f = carpeta / p["musica"] if p.get("musica") else None
        return {"ruta": f, "entra": None, "lufs": p.get("musica_lufs")} if f and f.is_file() else None
    L = musicas.canciones()
    c = next((c for c in L if c["archivo"] == m), None) or (random.Random(p["id"]).choice(musicas.de_estilo(m) or L) if L else None)
    return c and {"ruta": musicas.SITIO / c["archivo"], "entra": c["entra"], "credito": c["credito"], "uso": c["uso"], "lufs": c.get("lufs"), "archivo": c["archivo"], "dura": c["dura"]}


def mide(f):
    """Volumen de una canción entera, en LUFS."""
    e = subprocess.run([FF, "-hide_banner", "-nostdin", "-i", str(f), "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    try:
        return max(-60., float(e.rsplit("I:", 1)[1].split("LUFS")[0]))
    except (IndexError, ValueError):
        return -14.


@lru_cache(64)
def crudo(archivo):
    r = subprocess.run([FF, "-v", "error", "-nostdin", "-i", str(SONIDOS / archivo), "-t", "12", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2)


def pico(archivo):
    x = crudo(archivo)
    return max(1e-4, float(abs(x).max())) if len(x) else 1.


@lru_cache(64)
def efecto(archivo, tono):
    """El sonido, más grave o más agudo (en semitonos) e igualado de volumen. Si falta el archivo, silencio."""
    x = crudo(archivo)
    if not len(x):
        return np.zeros((1, 2), np.float32)
    k = 2 ** (tono / 12)
    t = np.arange(int(len(x) / k)) * k
    return (np.stack([np.interp(t, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1) * .9 / pico(archivo)).astype(np.float32)


def golpe_de(x):
    """Dónde está el golpe: el centro de los 10 ms más fuertes. La vista en directo hace la misma cuenta."""
    m = SR // 100
    e = np.cumsum(np.r_[0., np.square(x, dtype=np.float64).sum(1)])
    return int(np.argmax(e[m:] - e[:-m])) + m // 2 if len(x) > m else 0


def arregla_voz(voz, total, hablan, limpia, salida, carpeta):
    """La voz del montaje entero, igualada y a buen volumen. voz y salida: archivos crudos."""
    de = voz
    if hablan and limpia:
        de = carpeta / "_limpia.raw"
        shutil.copyfile(voz, de)
        limpia_crudo(de)
    igual = "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=160"
    f = (f"{ECUALIZA},{igual},{PRESENCIA}" if limpia else f"highpass=f=75,{igual}") + ",loudnorm=I=-14:TP=-1.5:LRA=9" if hablan else "anull"
    ff(*CRUDO, de, "-af", f"{f},aresample={SR},apad,atrim=0:{total:.3f}", "-f", "s16le", "-ac", 2, salida)
    if de != voz:
        de.unlink()


def mezcla(voz, total, efectos, musica, hablan, salida, carpeta):
    """voz: archivo crudo ya arreglado. efectos: [{t, f, st, v}], t es el segundo de su punto más fuerte.
    musica: {ruta, desde, sube}, con lo que hay que subirla o bajarla en dB."""
    f = carpeta / "_efectos.raw"
    n = round(total * SR)
    e = np.memmap(f, np.int16, "w+", shape=(n, 2))
    for q in efectos:
        x = efecto(q["f"], q["st"])
        i = round(q["t"] * SR) - golpe_de(x)
        a, b = max(0, i), min(n, i + len(x))
        if b > a:
            e[a:b] = np.clip(e[a:b] + x[a - i:b - i] * q["v"] * 32767, -32768, 32767).astype(np.int16)
    e.flush()
    en = [*CRUDO, voz, *CRUDO, f]
    fc = f"[0:a]{'volume=-9dB' if musica and not hablan else 'anull'},apad,atrim=0:{total:.3f}[v];[1:a]anull[e];"
    if musica:
        en += ["-stream_loop", -1, "-i", musica["ruta"]]
        fc += (f"[2:a:0]aresample={SR},aformat=channel_layouts=stereo,atrim=start={musica['desde']:.3f},asetpts=PTS-STARTPTS,atrim=0:{total:.3f},"
               f"volume={musica['sube']:.2f}dB,afade=t=in:d=0.4,afade=t=out:st={max(0., total - 2):.3f}:d=2[m];[v][e][m]amix=inputs=3")
    else:
        fc += "[v][e]amix=inputs=2"
    fc += f":normalize=0:duration=first,alimiter=limit=0.84:level=false,aresample={SR}[s]"
    ff(*en, "-filter_complex", fc, "-map", "[s]", "-t", f"{total:.3f}", "-c:a", "aac", "-b:a", "192k", salida)
    del e
    f.unlink()
