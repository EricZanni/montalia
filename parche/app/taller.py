"""Estudio dentro de la app: guarda los proyectos, manda el trabajo al motor de «estudio» y cuenta cómo va."""
import json, os, queue, re, secrets, shutil, subprocess, sys, threading, time
from pathlib import Path
import musica as musicas

RAIZ = Path(__file__).resolve().parent.parent
MOTOR = RAIZ / "estudio" / "orden.py"
PY = Path.home() / ".montador-app" / "estudio" / "env" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
SERIE = {"idioma": "es", "letra": "editorial", "color": "#F0231E", "color_texto": "#FFFFFF", "color_grande": "", "mirada": "cine", "musica": "ritmo", "volumen": "media", "fuerte": False, "subtitulos": True, "transiciones": True, "efectos": True, "cierre": True, "final": None, "limpia": True, "ajustes": {}}
HABLA = ("es", "ca", "en", "fr", "it", "pt", "de")
ESTILO = ("letra", "color", "color_texto", "color_grande", "mirada", "ajustes", "limpia")
AJUSTES = {"medio": (.36, .62), "contraste": (.8, 1.3), "saturacion": (0, 1.6), "fondo_luz": (.4, 1), "vineta": (0, .7), "halo": (0, .7), "grano": (0, .05)}
VIDEOS = {".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi", ".3gp"}
SITIO = None                          # carpeta de los proyectos; la pone el servidor
COLA, CERROJO, VIVO, PARADOS, MUESTRAS = queue.Queue(), threading.RLock(), {}, set(), set()
Fallo = Exception


def arranca(casa, fallo):
    global SITIO, Fallo
    SITIO, Fallo = casa / "estudio", fallo
    SITIO.mkdir(parents=True, exist_ok=True)
    for d in SITIO.iterdir():
        if (d / "proyecto.json").is_file() and lee(d / "proyecto.json")["estado"] == "trabajando":
            cambia(d.name, estado="error", error="Se cerró la app a medias. Vuelve a montarlo.")
    threading.Thread(target=_bucle, daemon=True).start()


def logo():
    """Cambia cuando cambia el logo: así el navegador no enseña el viejo que tiene guardado."""
    return str((RAIZ / "app" / "icono.ico").stat().st_mtime_ns)


def pagina(n):
    return (RAIZ / "app" / n).read_text(encoding="utf-8").replace("@LOGO", logo()).encode()


def lee(f, si_no=None):
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else si_no


def guarda(f, d):
    t = f.with_name(f.name + ".t" + secrets.token_hex(2))
    t.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    for _ in range(50):
        try:
            return os.replace(t, f)
        except PermissionError:
            time.sleep(.05)
    os.replace(t, f)


def carpeta(i):
    if not re.fullmatch(r"[0-9a-f]{12}", i or "") or not (SITIO / i / "proyecto.json").is_file():
        raise Fallo("Ese proyecto no existe.")
    return SITIO / i


def final(C, n="final", ext="mp4"):
    """El último vídeo montado (o su vista sin letras), o None."""
    return max(C.glob(f"{n}*.{ext}"), key=lambda f: f.name, default=None)


def directo(C):
    """El nombre de lo que usa el editor para dibujar en directo, si ya está."""
    f = max(C.glob("directo-*.json"), key=lambda f: f.stat().st_mtime, default=None)
    return f.stem[8:] if f and f.with_suffix(".mp4").exists() and (C / "fuente.mp4").exists() else None


def cambia(i, **q):
    with CERROJO:
        f = SITIO / i / "proyecto.json"
        guarda(f, {**lee(f), **q})


# ---------- trabajo ----------
FASES = {"persona": "Separándote del fondo", "profundidad": "Midiendo la profundidad", "cara y manos": "Siguiendo tu cara y tus manos"}


def _bucle():
    while True:
        i, que = COLA.get()
        if i in PARADOS or not (SITIO / i).is_dir():
            continue
        P = [SITIO / i / n for n in ("edit_plan.json", "edit_plan-anterior.json")]
        antes = [(f, f.read_bytes()) for f in P if f.exists()] if final(SITIO / i) else []
        try:
            _corre(i, que)
        except Exception as e:
            for f, b in antes:                    # el plan guardado es siempre el del vídeo que se ve
                if f.parent.is_dir():
                    f.write_bytes(b)
            t = "Lo has parado." if i in PARADOS else str(e)
            print("Estudio:", t, flush=True)
            try:
                cambia(i, estado="error" if not final(SITIO / i) else "hecho", error=t, paso=None)
            except Exception:
                pass


def _corre(i, que):
    C = SITIO / i
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1", "GLOG_minloglevel": "2"}
    P = subprocess.Popen([str(PY), "-X", "utf8", str(MOTOR), que, str(C)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, text=True, encoding="utf-8", errors="replace", start_new_session=os.name != "nt", creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
    VIVO[i] = P
    cambia(i, estado="trabajando", paso="Empezando", avance=0, error=None)
    L, texto, error, van = [], "", None, dict.fromkeys(FASES, 0)
    for s in P.stdout:
        s = s.strip()
        L.append(s)
        if s.startswith("recorte fino"):
            print("Estudio:", s, flush=True)
        a = None
        if s.startswith("@paso|"):
            _, texto, a = s.split("|")
            a = float(a)
        elif s.startswith("@error|"):
            error = s[7:]
        elif m := re.fullmatch(r"(?:(persona|profundidad|cara y manos) )?(\d+)%|escuchando", s):
            if s == "escuchando":
                texto, a = "Escuchando lo que dices", .02
            elif m[1]:                            # van varias a la vez: se suman, y se nombra la que falta
                van[m[1]] = int(m[2])
                texto = next((FASES[k] for k in FASES if van[k] < 100), FASES[m[1]])
                a = .05 + sum(van.values()) / 300 * .9
            else:
                a = int(m[2]) / 100 * .95
        if a is not None:
            cambia(i, paso=texto, avance=round(a, 3))
    VIVO.pop(i, None)
    if P.wait() or error:
        print("Estudio:", "\n".join(L[-40:]), flush=True)      # entero, para el registro
        raise RuntimeError(error or "Algo ha fallado al montar. " + " ".join(L[-2:])[:240])
    cambia(i, estado="hecho", paso=None, avance=1, error=None, hecho=int(time.time()), **({} if que == "directo" else {"pendiente": False}))


def _muestra(i):
    try:
        env = {**os.environ, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1", "GLOG_minloglevel": "2"}
        r = subprocess.run([str(PY), "-X", "utf8", str(MOTOR), "muestra", str(SITIO / i)], env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        if r.returncode:
            print("Estudio: no he podido preparar la vista previa.", r.stderr[-400:], flush=True)
    finally:
        MUESTRAS.discard(i)


def _mata(P):
    if os.name == "nt":                # también el navegador que dibuja
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(P.pid)], capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
    else:
        try:
            os.killpg(P.pid, 9)       # en Mac va en su propio grupo, con el navegador y lo demás
        except ProcessLookupError:
            pass


# ---------- lo que ve la pantalla ----------
def sonidos():
    d = RAIZ / "Mis sonidos"
    return {n: {"clase": q["clase"], "nivel": q["nivel_db"], "ruta": d / n} for n, q in lee(d / "biblioteca.json", {}).items() if (d / n).is_file()}


def lista():
    L = [lee(d / "proyecto.json") for d in SITIO.iterdir() if (d / "proyecto.json").is_file()]
    return {"listo": PY.exists(), "proyectos": sorted(({k: p.get(k) for k in ("id", "creado", "nombre", "estado", "hecho")} for p in L), key=lambda p: -p["creado"]), "canciones": musicas.canciones(), "tipos": lee(RAIZ / "estudio" / "tipos.json"), "sonidos": {n: q["clase"] for n, q in sonidos().items()},
            "niveles": {n: q["nivel"] for n, q in sonidos().items()}, "tema": lee(RAIZ / "estudio" / "theme.json"), "miradas": lee(RAIZ / "estudio" / "miradas.json")}


def publico(i):
    C = carpeta(i)
    p, plan, A = lee(C / "proyecto.json"), lee(C / "edit_plan.json"), C / "analysis.json"
    O = {**SERIE, **lee(C / "opciones.json", {})}
    O["musica"] = musicas.vale(O["musica"])
    R = {**p, "opciones": O, "directo": directo(C), "muestra": directo(C / "muestra") if (C / "muestra" / "lista").exists() else None, "revision": lee(C / "revision.json"), "director": lee(C / "director.json"), "video": bool(final(C))}
    if plan:
        R["plan"] = {k: plan[k] for k in ("events", "clips", "music") if k in plan}
        R["bruto"] = json.loads(A.read_text(encoding="utf-8"))["frames"] if A.exists() else 0
        t = C / "final-creditos.txt"
        R["creditos"] = t.read_text(encoding="utf-8-sig") if t.exists() else ""
    return R


def _opciones(d):
    R = dict(SERIE)
    for k in ("subtitulos", "transiciones", "efectos", "cierre", "fuerte", "limpia"):
        R[k] = bool(d.get(k, R[k]))
    for k, V in (("idioma", HABLA), ("volumen", ("baja", "media", "alta")), ("mirada", lee(RAIZ / "estudio" / "miradas.json")), ("letra", lee(RAIZ / "estudio" / "tipos.json"))):
        if d.get(k) in V:
            R[k] = d[k]
    for k in ("color", "color_texto", "color_grande"):
        if re.fullmatch(r"#[0-9A-Fa-f]{6}", str(d.get(k))) or k == "color_grande" and d.get(k) == "":
            R[k] = d[k]
    a = d.get("ajustes")
    R["ajustes"] = {k: round(min(b, max(z, float(a[k]))), 4) for k, (z, b) in AJUSTES.items() if isinstance(a.get(k), (int, float))} if isinstance(a, dict) else {}
    m = musicas.vale(str(d.get("musica", R["musica"])))
    R["musica"] = m if m != "propia" else "ritmo"
    f = d.get("final")
    if isinstance(f, dict) and str(f.get("hero", "")).strip() and str(f.get("button", "")).strip():
        R["final"] = {k: str(f.get(k, "")).strip()[:n] for k, n in (("support", 34), ("hero", 16), ("button", 26))}
    return R


def _estilo(C, d):
    """Letra, colores y aspecto cambiados desde el editor."""
    if isinstance(d.get("estilo"), dict):
        O = lee(C / "opciones.json", {})
        guarda(C / "opciones.json", _opciones({**O, **{k: d["estilo"][k] for k in ESTILO if k in d["estilo"]}}))


def _cambios(plan, d):
    """El plan con lo que llega del editor. Comprueba lo justo para que siempre se pueda abrir y montar."""
    E, K, M = d.get("events"), d.get("clips"), d.get("music")
    if not isinstance(E, list) or not all(isinstance(e, dict) and re.fullmatch(r"e\d+", str(e.get("id"))) and isinstance(e.get("type"), str) and all(isinstance(e.get(k), int) and e[k] >= 0 for k in ("start", "end")) for e in E):
        raise Fallo("Algo no ha llegado bien. Prueba otra vez.")
    for e in E:
        W = [w for l in e.get("lines", []) for w in l.get("words", [])]
        if e["type"] == "text" and (not W or not all(str(w.get("text", "")).strip() for w in W)):
            raise Fallo("Hay una palabra vacía.")
    corta = lambda L: [(c["in"], c["out"]) for c in L if not c.get("hold")]
    if not isinstance(K, list) or corta(K) != corta(plan["clips"]):      # los cortes no se tocan desde aquí, solo el sitio de la pantalla final
        raise Fallo("Este vídeo se ha vuelto a montar en otra ventana. Ábrelo otra vez.")
    n = {**plan, "clips": K, "events": E}
    n.pop("music", None)
    return {**n, "music": M} if isinstance(M, dict) else n


def pon(i, que):
    PARADOS.discard(i)
    cambia(i, estado="trabajando", paso="En cola", avance=0, error=None)
    COLA.put((i, que))


# ---------- peticiones ----------
def mira(web, ruta, q):
    """GET. True si era para Estudio."""
    if ruta == "/estudio":
        web.manda(pagina("estudio.html"), tipo="text/html; charset=utf-8")
    elif ruta == "/api/e":
        web.manda(lista())
    elif m := re.fullmatch(r"/api/e/(\w+)", ruta):
        web.manda(publico(m[1]))
    elif m := re.fullmatch(r"/e/(\w+)/video\.mp4", ruta):
        C = carpeta(m[1])
        web.archivo(final(C) or C / "final.mp4", (re.sub(r"[^\w-]+", "_", lee(C / "proyecto.json")["nombre"], flags=re.A)[:40] or "video") + "-montado.mp4" if "bajar" in q else None, "no-cache")
    elif m := re.fullmatch(r"/e/(\w+)/(muestra/)?(directo-[0-9a-f]+\.(?:mp4|json)|fuente\.mp4)", ruta):
        C = carpeta(m[1])
        web.archivo((C / "muestra" if m[2] else C) / m[3], cache="no-cache")
    elif m := re.fullmatch(r"/e/(\w+)/mini/(e\d+|portada)\.jpg", ruta):
        C = carpeta(m[1])
        web.archivo(C / "portada.jpg" if m[2] == "portada" else C / "mini" / f"{m[2]}.jpg", cache="no-cache")
    elif ruta.startswith("/e/sonido/") and ruta[10:] in sonidos():
        web.archivo(sonidos()[ruta[10:]]["ruta"])
    elif m := re.fullmatch(r"/e/(\w+)/encargo\.txt", ruta):
        C = carpeta(m[1])
        r = subprocess.run([str(PY), "-X", "utf8", str(MOTOR), "encargo", str(C)], capture_output=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        if r.returncode:
            raise Fallo("No he podido preparar el encargo.")
        web.manda((C / "encargo.txt").read_bytes(), tipo="text/plain; charset=utf-8")
    else:
        return False
    return True


def hace(web, ruta, q, info, ff):
    """POST, PUT y DELETE. None si no era para Estudio."""
    if web.command == "PUT" and ruta == "/api/e":
        nombre = q.get("nombre", "vídeo")
        ext = Path(nombre).suffix.lower()
        if not PY.exists() or ext not in VIDEOS:
            web.close_connection = True
            raise Fallo("Estudio no está instalado en este ordenador." if not PY.exists() else f"«{nombre[:60]}» no es un vídeo que pueda leer.")
        i = secrets.token_hex(6)
        C = SITIO / i
        C.mkdir()
        try:
            web.recibe(C / f"bruto{ext}")
            I = info(C / f"bruto{ext}")
            if not I["dur"] or not I["w"]:
                raise Fallo(f"No puedo leer «{nombre[:60]}».")
            if I["dur"] > 600:
                raise Fallo("De momento, Estudio llega hasta 10 minutos.")
            ff("-ss", f"{I['dur'] * .3:.2f}", "-i", C / f"bruto{ext}", "-frames:v", 1, "-vf", "scale=360:-2", "-q:v", 4, C / "portada.jpg")
        except BaseException:
            shutil.rmtree(C, ignore_errors=True)
            raise
        U = lee(SITIO / "ultimas.json", {})
        guarda(C / "opciones.json", _opciones({**U, "final": None}))
        guarda(C / "proyecto.json", {"id": i, "creado": int(time.time()), "nombre": Path(nombre).stem[:80], "dur": round(I["dur"], 1), "estado": "nuevo", "paso": None, "avance": 0, "error": None, "hecho": 0})
        return publico(i)
    m = re.fullmatch(r"/api/e/(\w+)(?:/(montar|guardar|final|directo|muestra|parar|auto|director|deshacer))?", ruta)
    if not m:
        return None
    i, que = m.groups()
    C = carpeta(i)
    ocupado = lee(C / "proyecto.json")["estado"] == "trabajando"
    if web.command == "POST" and que in ("parar", "muestra"):
        web.cuerpo()                               # si no se lee, estropea la petición siguiente
    if web.command == "POST" and que == "parar":
        PARADOS.add(i)
        if P := VIVO.get(i):
            _mata(P)
        else:
            cambia(i, estado="hecho" if final(C) else "nuevo", paso=None)
        return {"ok": True}
    if web.command == "DELETE" and not que:
        PARADOS.add(i)
        if P := VIVO.get(i):
            _mata(P)
            time.sleep(1)
        for _ in range(20):
            shutil.rmtree(C, ignore_errors=True)
            if not C.exists():
                return {"ok": True}
            time.sleep(.2)
        raise Fallo("Windows tiene cogido algún archivo. Prueba otra vez en un momento.")
    if web.command == "POST" and que == "muestra":   # va aparte de la cola y no molesta si falla: la vista previa es un extra
        with CERROJO:
            if i not in MUESTRAS and not (C / "muestra" / "lista").exists() and PY.exists():
                MUESTRAS.add(i)
                threading.Thread(target=_muestra, args=(i,), daemon=True).start()
        return {"muestra": publico(i)["muestra"], "va": i in MUESTRAS}
    if ocupado:
        web.close_connection = True
        raise Fallo("Espera a que termine.")
    if web.command != "POST" or not que:
        raise Fallo("No sé hacer eso.")
    d = web.cuerpo()
    if que in ("montar", "auto"):
        if que == "montar":
            O = _opciones(d.get("opciones") or {})
            guarda(C / "opciones.json", O)
            guarda(SITIO / "ultimas.json", {k: v for k, v in O.items() if k != "final"})
        pon(i, "rehace" if (C / "analysis.json").exists() else "crea")
    elif que == "guardar":                        # cada cambio se guarda al momento; el vídeo final se pone al día al descargarlo
        plan = lee(C / "edit_plan.json")
        if not plan:
            raise Fallo("No hay nada que guardar.")
        if not lee(C / "proyecto.json").get("pendiente"):
            guarda(C / "edit_plan-anterior.json", plan)
        n = _cambios(plan, d)
        _estilo(C, d)
        guarda(C / "edit_plan.json", n)
        cambia(i, pendiente=True)
        return {"ok": True}
    elif que in ("final", "directo"):
        pon(i, que)
    elif que == "deshacer":                       # se cambian una por otra: así también se puede volver
        a, b = C / "edit_plan-anterior.json", C / "edit_plan.json"
        if not a.exists():
            raise Fallo("No hay una versión anterior.")
        x, y = lee(a), lee(b)
        guarda(b, x)
        guarda(a, y)
        cambia(i, pendiente=True)
    elif que == "director":
        (C / "respuesta.txt").write_text(str(d.get("texto", "")), encoding="utf-8")
        pon(i, "recibe")
    return publico(i)
