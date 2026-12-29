"""Signos de puntuación: repasa los que pone el que escucha. Abre los ¿ y ¡ que falten, pone mayúscula al empezar y cierra las frases."""
import re

FIN = ".?!…"
# palabras con las que empieza una pregunta o una exclamación
PREGUNTA = {"qué", "quién", "quiénes", "cómo", "cuándo", "cuánto", "cuánta", "cuántos", "cuántas", "dónde", "adónde", "cuál", "cuáles"}
DELANTE = {"a", "de", "con", "en", "por", "para", "desde", "hasta", "sobre", "y", "pero", "o"}    # «¿con quién…?», «¿por qué…?»


def pelada(p):
    return p.strip("¿¡.,;:?!…\"'«»()").lower()


def mayuscula(p):
    """«¿hola» -> «¿Hola». Los nombres como «iPhone» se dejan."""
    m = re.match(r"([^\w]*)(\w)(.*)", p, re.S)
    return m[1] + m[2].upper() + m[3] if m and m[2].islower() and not re.search(r"[A-ZÁÉÍÓÚ]", m[3]) else p


def _abre(P, i, j, idioma):
    """P[i..j] es una frase que acaba en ? o !. En castellano, pone el signo que abre."""
    cierra = "?" if "?" in P[j]["p"][-3:] else "!"
    abre = "¿" if cierra == "?" else "¡"
    if idioma != "es" or any(abre in w["p"] for w in P[i:j + 1]):
        return
    ini = i
    comas = [k + 1 for k in range(i, j) if P[k]["p"][-1] in ",;:"]
    for k in comas:                  # «Y entonces, cómo lo haces?» -> la pregunta empieza después de la coma
        q = k + (pelada(P[k]["p"]) in DELANTE and k < j)
        if cierra == "?" and pelada(P[q]["p"]) in PREGUNTA:
            ini = k
            break
    else:
        if comas and (j - comas[-1] < 3 or cierra == "!" and j - i > 9):     # «Es fácil, ¿no?»
            ini = comas[-1]
    P[ini]["p"] = abre + P[ini]["p"]


def repasa(palabras, idioma):
    """Devuelve las palabras con los signos repasados. No cambia lo que se dice ni los tiempos."""
    P = [{**w} for w in palabras if re.search(r"\w", w["p"])]
    for w in P:
        p = re.sub(r"([,;:])\1+", r"\1", re.sub(r"\.{3,}", "…", w["p"]))
        w["p"] = re.sub(r"(?<=[?!])\.$", "", re.sub(r"^[.,;:…?!]+(?=\w)", "", p))
    i = 0
    for j, w in enumerate(P):
        sigue = P[j + 1] if j + 1 < len(P) else None
        if w["p"][-1] not in FIN + ",;:\"»)":
            # se acaba el audio, o hay una pausa clara y lo siguiente empieza en mayúscula: ahí había un punto
            if not sigue or sigue["t"] - w["f"] > .7 and sigue["p"].lstrip("¿¡\"«")[:1].isupper():
                w["p"] += "."
        elif not sigue and w["p"][-1] in ",;:":
            w["p"] = w["p"][:-1] + "."
        if w["p"].rstrip("\"»)")[-1:] in tuple(FIN) or not sigue:
            if re.search(r"[?!][\"»)]*$", w["p"]):
                _abre(P, i, j, idioma)
            if i == 0 or P[i - 1]["p"].rstrip("\"»)")[-1:] != "…":
                P[i]["p"] = mayuscula(P[i]["p"])
            i = j + 1
    return P
