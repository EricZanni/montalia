"""Escucha un clip y guarda sus palabras con tiempos. Uso: escuchar.py clip salida.json idioma"""
import json, os, re, sys
from pathlib import Path
from base import audio, info
from codifica import CASA
from puntos import repasa

CLIP, SALIDA, IDIOMA = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
# frases que el modelo se inventa a veces en los silencios
INVENTOS = ("suscribete", "subscriviu", "subtitulos realizados", "subtitulos por", "subtitols", "amara.org", "gracias por ver", "gracies per veure", "thanks for watching", "thank you for watching", "sous-titr", "untertitel", "legendas", "sottotitoli")


def junta(antes, p, hueco):
    """El modelo separa «l» + «'illa» o «anar» + «-hi»: van juntas."""
    if not antes or hueco > .3 or len(p) < 2:
        return False
    if p[0] in "'’" and p[1].isalpha():
        return bool(re.fullmatch(r"[^\w]*[ldmnst]", antes, re.I))
    return p[0] in "-·" and p[1].isalpha() and antes[-1].isalpha()


def inventada(trozo):
    t = trozo.text.lower().translate(str.maketrans("áéíóúàèò", "aeiouaeo"))
    return trozo.no_speech_prob > .8 or trozo.no_speech_prob > .3 and any(x in t for x in INVENTOS)


def escucha():
    if not info(CLIP)["audio"]:
        return []
    x = audio(CLIP)
    if len(x) < 3200 or abs(x).max() < 1e-3:
        return []
    from faster_whisper import WhisperModel
    modelo = WhisperModel(str(CASA / "voz"), device="cpu", compute_type="int8", cpu_threads=min(8, os.cpu_count() or 4))
    R = []
    for trozo in modelo.transcribe(x, language=IDIOMA, word_timestamps=True, vad_filter=True, condition_on_previous_text=False)[0]:
        print(f"{min(99, int(trozo.end * 1600000 / len(x)))}%", flush=True)
        for w in () if inventada(trozo) else trozo.words:
            p = w.word.strip()
            if R and junta(R[-1]["p"], p, w.start - R[-1]["f"]):
                R[-1].update(p=R[-1]["p"] + p, f=round(float(w.end), 2))
            elif p and w.probability > .05:   # una palabra de más de 1,2 s casi siempre incluye un silencio delante
                ini = w.end - .5 if w.end - w.start > 1.2 else w.start
                R.append({"t": round(float(ini), 2), "f": round(float(w.end), 2), "p": p})
    return R


SALIDA.write_text(json.dumps(repasa(escucha(), IDIOMA), ensure_ascii=False), encoding="utf-8")
