"""Servidor de la app. Se queda en tu PC; el móvil entra por la wifi con una clave.
Uso: servidor.py [--solo-pc] [--sin-abrir] [--puerto 8797]"""
import argparse, json, mimetypes, os, queue, re, secrets, shutil, socket, subprocess, sys, threading, time, webbrowser
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

AQUI = Path(__file__).resolve().parent
MOTOR = AQUI.parent / "motor"
sys.path.insert(0, str(MOTOR))
from base import FORMATOS, LETRAS, RAIZ, ff, info  # noqa: E402
from letras import TIPOS  # noqa: E402
from movimiento import CAMBIOS, TEXTOS  # noqa: E402
import cortes  # noqa: E402
import musica as musicas  # noqa: E402
import imagenes  # noqa: E402
import licencia  # noqa: E402
import nombres  # noqa: E402
import plan as planes  # noqa: E402
import sonido  # noqa: E402
import taller  # noqa: E402

CASA = Path(os.environ.get("MONTADOR_CASA") or Path.home() / ".montador-app" / "datos")
PROY = CASA / "proyectos"
PROY.mkdir(parents=True, exist_ok=True)
HABLA = {"es", "ca", "en", "fr", "it", "pt", "de"}
VIDEOS = {".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi", ".3gp"}
AUDIOS = {".mp3", ".wav", ".aiff", ".aif", ".m4a", ".aac", ".ogg", ".flac"}
IMAGENES = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".heic", ".heif", ".avif"}
MAXIMO = 8 * 1024 ** 3
SERIE = {"idioma": "es", "formato": "vertical", "encaje": "entero", "ritmo": "natural", "zooms": "tranquilos", "subtitulos": True,
         "subestilo": "grande", "sitio": "", "destacar": True, "mayusculas": False, "letra": "moderna", "color": "#22D0D6",
         "mirada": "natural", "musica": "ritmo", "volumen": "media", "efectos": "normal", "titulo": "", "final": "",
         "duracion": "rato", "animacion": "suave", "cambio": "corte", "limpia": True,
         "signos": True, "tamano": 1., "auto": False}
SERIE_PODCAST = {**SERIE, "formato": "horizontal", "subestilo": "limpio", "musica": "impulso", "volumen": "baja", "efectos": "pocos", "cambio": "fundido"}
VALE = {"idioma": HABLA, "formato": set(FORMATOS), "encaje": {"entero", "llenar"}, "ritmo": set(cortes.RITMOS),
        "zooms": {"ninguno", "tranquilos", "vivos"}, "subestilo": {"grande", "limpio", "caja", "palabra"},
        "letra": set(TIPOS), "animacion": set(TEXTOS), "cambio": set(CAMBIOS),
        "mirada": {"natural", "calida", "fria", "cine", "viva", "suave", "bn"}, "volumen": {"baja", "media", "alta"},
        "duracion": {"corto", "rato", "siguiente"},
        "efectos": {"ninguno", "pocos", "normal", "muchos"}}
CERROJO = threading.RLock()
PROCESOS = {}
VISTA = [time.monotonic() + 750]     # la última señal de la ventana de este ordenador; al principio, margen: la primera vez el navegador puede tardar minutos
RED = [None]                   # el acceso desde el móvil; solo existe si se pide
MOVIL = [0]                    # la última vez que alguien usó la app desde otro aparato
AVANCES = {}                   # cuánto lleva escuchado cada audio
SALEN = {}                     # cuándo sale cada imagen, para no buscarlo en cada consulta
ACTIVA = [False]              # si este ordenador tiene su clave
PARADOS = set()                # montajes que la persona ha pedido parar


LIBRES = {"/comun.css", "/comun.js", "/idiomas.js", "/icono.png", "/icono.ico", "/manifest.json", "/licencias.txt", "/api/ocupado", "/api/aqui"}     # lo que se ve sin clave


class Fallo(Exception):
    pass


def version():
    """Qué versión es y qué trae de nuevo, si la app viene de una publicación."""
    try:
        v = json.loads((AQUI / "version.json").read_text(encoding="utf-8"))
        return {"n": v["version"], "novedades": v.get("novedades", "")}
    except (OSError, ValueError, KeyError):
        return None


# ---------- proyectos ----------
def carpeta(pid):
    if not re.fullmatch(r"[0-9a-f]{12}", pid or "") or not (PROY / pid / "proyecto.json").is_file():
        raise Fallo("Ese proyecto no existe.")
    return PROY / pid


def abre(pid):
    with CERROJO:
        return json.loads((carpeta(pid) / "proyecto.json").read_text(encoding="utf-8"))


def mueve(a, b):
    """Renombra, con paciencia: Windows o el antivirus pueden tener el archivo cogido un momento."""
    for _ in range(100):
        try:
            return a.replace(b)
        except PermissionError:
            time.sleep(.1)
    a.replace(b)


def escribe(f, datos, sangria=1):
    tmp = f.with_name(f.name + "." + secrets.token_hex(3))
    tmp.write_text(json.dumps(datos, ensure_ascii=False, indent=sangria), encoding="utf-8")
    mueve(tmp, f)


def cambia(pid, hace):
    """Lee, cambia y guarda el proyecto sin que dos hilos se pisen."""
    with CERROJO:
        p = abre(pid)
        hace(p)
        escribe(PROY / pid / "proyecto.json", p)
        return p


def archivo_ultimas(tipo):
    return CASA / ("ultimas-podcast.json" if tipo == "podcast" else "ultimas.json")


def ultimas(tipo):
    f = archivo_ultimas(tipo)
    guardadas = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    return {**(SERIE_PODCAST if tipo == "podcast" else SERIE), **guardadas, "titulo": ""}


def cuando_salen(p):
    """{imagen: [segundos del audio original]}. Se calcula una vez por cada cambio."""
    c0, base, palabras, sello = PROY / p["id"], 0., [], []
    listos = [(c, c0 / f"{c['id']}.json") for c in p["clips"]]
    for c, f in listos:
        sello.append((c["id"], c["estado"], c.get("frases")))
    sello = json.dumps([sello, [[m["id"], m["nombre"], m["alias"], m["tiempos"]] for m in p["imagenes"]]])
    if SALEN.get(p["id"], (None,))[0] == sello:
        return SALEN[p["id"]][1]
    for c, f in listos:
        if c["estado"] == "listo" and f.exists():
            for i, g in enumerate(cortes.frases(json.loads(f.read_text(encoding="utf-8")))):
                m = c.get("frases", {}).get(str(i), {})
                if not m.get("fuera"):
                    palabras += [{**w, "t": w["t"] + base} for w in (cortes.reescribe(g, m["texto"]) if m.get("texto") else g)]
        base += c["dur"]
    R = {}
    for t, i in nombres.llamadas(palabras, p["imagenes"]):
        R.setdefault(i, []).append(round(t, 1))
    SALEN[p["id"]] = (sello, R)
    return R


def valida(r):
    R = dict(SERIE)
    for k, v in r.items():
        if k not in SERIE:
            continue
        if k == "musica":
            v = musicas.vale(v)
        if k in VALE and v not in VALE[k]:
            raise Fallo(f"Respuesta no válida en «{k}».")
        if k == "color" and not re.fullmatch(r"#[0-9A-Fa-f]{6}", str(v)):
            raise Fallo("Ese color no vale.")
        if k == "sitio" and v != "":       # «x,y» en tanto por ciento de la pantalla; vacío = automático
            m = re.fullmatch(r"(\d{1,3}(?:\.\d+)?),(\d{1,3}(?:\.\d+)?)", str(v))
            if not m or max(float(m[1]), float(m[2])) > 100:
                raise Fallo("Ese sitio para los subtítulos no vale.")
        if isinstance(SERIE[k], bool):
            v = bool(v)
        elif isinstance(SERIE[k], float):
            try:
                v = min(2.5, max(.4, round(float(v), 3)))
            except (TypeError, ValueError):
                raise Fallo(f"Respuesta no válida en «{k}».")
        elif not isinstance(v, str):
            raise Fallo(f"Respuesta no válida en «{k}».")
        R[k] = v[:80] if k in ("titulo", "final") else v
    return R


def publico(p):
    """Lo que ve la pantalla, con las frases de cada clip."""
    c0 = PROY / p["id"]
    clips = []
    for c in p["clips"]:
        f, fr = c0 / f"{c['id']}.json", []
        if c["estado"] == "listo" and f.exists():
            for i, g in enumerate(cortes.frases(json.loads(f.read_text(encoding="utf-8")))):
                m = c.get("frases", {}).get(str(i), {})
                fr.append({"texto": m.get("texto") or " ".join(w["p"] for w in g), "fuera": bool(m.get("fuera"))})
        clips.append({k: c.get(k) for k in ("id", "nombre", "dur", "ancho", "alto", "estado", "entero")} | {"frases": fr, "avance": AVANCES.get(c["id"], 0)})
    tipo = p.get("tipo", "video")
    salen = cuando_salen(p) if tipo == "podcast" else {}
    imagenes = [{**{k: m[k] for k in ("id", "nombre", "alias", "tiempos", "portada")}, "que": m.get("que"), "credito": m.get("credito"), "sale": salen.get(m["id"], [])} for m in p.get("imagenes", [])]
    R = {**SERIE, **p["respuestas"]}
    R["musica"] = musicas.vale(R["musica"])
    return {"respuestas": R, **{k: p.get(k) for k in ("id", "estado", "paso", "avance", "error", "hecho", "nombre_musica", "musica_lufs", "busca")},
            "editor": tiene_editor(p), "pendiente": p.get("final") != p.get("huella") or not (c0 / "final.mp4").is_file(), "tipo": tipo, "imagenes": imagenes, "clips": clips}


# ---------- el plan: lo que se edita ----------
def lee_plan(pid, cual="plan"):
    f = PROY / pid / f"{cual}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else None


def tiene_editor(p):
    """Si ya está cortado y sigue valiendo. Los proyectos de versiones anteriores hay que prepararlos una vez."""
    q = p.get("base")
    return bool(q) and q == planes.sello(p) and all(any((PROY / p["id"]).glob(f)) for f in (f"directo-{q}.*", f"voz-{q}-0.flac"))


def pon_plan(pid, d=None):
    """Guarda el plan que llega de la pantalla y pone al día lo que dependa de una respuesta que haya cambiado."""
    with CERROJO:
        p = abre(pid)
        base = lee_plan(pid, "base")
        if not base or not tiene_editor(p):
            return None
        viejo = lee_plan(pid)
        if d is not None:
            try:
                viejo = planes.limpia(d, base, p, SONIDOS)
            except (KeyError, TypeError, ValueError, AttributeError) as e:
                print("Plan:", repr(e), flush=True)
                raise Fallo("No he podido guardar el último cambio. Deshazlo y prueba otra vez.")
        if viejo and viejo.get("sello") != base["sello"]:
            viejo = None                       # es de otros cortes
        nuevo = planes.al_dia(base, p, viejo, PROY / pid)
        escribe(PROY / pid / "plan.json", nuevo, None)
        cambia(pid, lambda p: p.update(huella=planes.huella(p, nuevo)))
        return nuevo


def fija_cancion(pid):
    """Si se pidió un estilo de música, a partir de aquí manda la canción que ha tocado: el editor la enseña y se puede cambiar."""
    p = abre(pid)
    m = sonido.elige(p, PROY / pid) or {}
    nueva = m.get("archivo") or ("propia" if m else "ninguna")
    if nueva != p["respuestas"]["musica"]:
        cambia(pid, lambda p: p["respuestas"].update(musica=nueva))


def para_editar(pid):
    """Todo lo que necesita el editor al abrirse."""
    p = abre(pid)
    if not tiene_editor(p):
        raise Fallo("Este vídeo aún no está montado.")
    fija_cancion(pid)
    b, pl = lee_plan(pid, "base"), pon_plan(pid)
    for t in b["trozos"]:
        t.pop("info", None)
        t.pop("archivo", None)
    b.pop("palabras")
    picos = {n: [round(sonido.pico(n), 4), c] for n, c in SONIDOS.items()}
    return {"p": publico(abre(pid)), "base": b, "plan": pl, "canciones": musicas.canciones(), "sonidos": picos, "letras": metricas(), "nivel": sonido.NIVEL,
            "propia": p.get("musica_lufs")}


SONIDOS = {}                   # archivo: de qué clase es
_MET = {}


def metricas():
    """Lo que sube y baja cada letra, para colocar los textos en el navegador igual que en el vídeo final."""
    if not _MET:
        from letras import fuente
        for k in TIPOS:
            _MET[k] = [[x / 1000 for x in fuente(k, fuerte, 1000).getmetrics()] for fuerte in (True, False)]
    return _MET


# ---------- trabajos ----------
OIR, MONTAR, BUSCAR = queue.Queue(), queue.Queue(), queue.Queue()


def lanza(clave, orden, linea=None):
    env = {**os.environ, "PYTHONUTF8": "1", "HF_HUB_DISABLE_SYMLINKS_WARNING": "1"}
    P = subprocess.Popen([sys.executable, *map(str, orden)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env,
                         text=True, encoding="utf-8", errors="replace",
                         creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
    PROCESOS[clave] = P
    L = []
    for s in P.stdout:
        L.append(s.rstrip())
        linea and linea(s)
    PROCESOS.pop(clave, None)
    if P.wait():
        raise RuntimeError("\n".join(L[-12:]) or "El proceso se ha parado.")


def clip_estado(pid, cid, estado):
    cambia(pid, lambda p: [c.update(estado=estado) for c in p["clips"] if c["id"] == cid])


def bucle_oir():
    while True:
        pid, cid = OIR.get()
        try:
            c = next((c for c in abre(pid)["clips"] if c["id"] == cid), None)
            if not c or c["estado"] != "espera":
                continue
            idioma = abre(pid)["respuestas"].get("idioma", "es")
            AVANCES.pop(cid, None)
            clip_estado(pid, cid, "oyendo")
            lanza(cid, [MOTOR / "escuchar.py", PROY / pid / c["archivo"], PROY / pid / f"{cid}.json", idioma],
                  lambda s: AVANCES.update({cid: int(s[:s.index("%")]) / 100}) if re.match(r"\d+%", s) else None)
            # si mientras tanto se ha cambiado el idioma, está otra vez en espera: esto ya no vale
            cambia(pid, lambda p: [c.update(estado="listo", idioma=idioma) for c in p["clips"] if c["id"] == cid and c["estado"] == "oyendo"])
            busca_si_toca(pid)
        except Exception as e:
            print("Al escuchar:", e, flush=True)
            try:
                cambia(pid, lambda p: [c.update(estado="error") for c in p["clips"] if c["id"] == cid and c["estado"] == "oyendo"])
            except Exception:
                pass


def busca_si_toca(pid):
    """Con el podcast automático puesto, las imágenes se buscan en cuanto se acaba de escuchar."""
    def hace(p):
        if p.get("tipo") == "podcast" and p["respuestas"].get("auto") and p["clips"] and all(c["estado"] == "listo" for c in p["clips"]):
            oido = [[c["id"], c.get("idioma")] for c in p["clips"]]
            if (p.get("busca") or {}).get("de") != oido or p["busca"]["estado"] == "error":
                p["busca"] = {"estado": "buscando", "avance": 0, "n": 0, "de": oido}
                BUSCAR.put(pid)
    return cambia(pid, hace)


def bucle_buscar():
    while True:
        pid = BUSCAR.get()

        def linea(s):
            if s.startswith("+{"):
                m = json.loads(s[1:])

                def hace(p):
                    if not any(x.get("auto") == m["auto"] for x in p.setdefault("imagenes", [])):
                        p["imagenes"].append(m)
                        p["busca"]["n"] += 1
                cambia(pid, hace)
            elif re.match(r"\d+%", s):
                cambia(pid, lambda p: p["busca"].update(avance=int(s[:s.index("%")]) / 100))
        try:
            lanza("b" + pid, [MOTOR / "buscar.py", carpeta(pid)], linea)
            cambia(pid, lambda p: p["busca"].update(estado="hecho", avance=1))
        except Exception as e:
            print("Al buscar imágenes:", e, flush=True)
            try:
                cambia(pid, lambda p: p["busca"].update(estado="error"))
            except Exception:
                pass


def bucle_montar():
    while True:
        pid, que = MONTAR.get()
        try:
            (prepara if que == "editor" else monta)(pid)
        except Exception as e:
            print("Al montar:", e, flush=True)
            txt = "Has parado el montaje." if pid in PARADOS else str(e).strip().splitlines()[-1][:300] if str(e).strip() else "Error desconocido."
            try:
                cambia(pid, lambda p: p.update(estado="error", error=txt))
            except Exception:
                pass


def avisador(pid):
    def avisa(paso, avance=0.):
        if pid in PARADOS:
            raise RuntimeError("Has parado el montaje.")
        cambia(pid, lambda p: p.update(estado="montando", paso=paso, avance=round(avance, 3), error=None))
    return avisa


def porcentaje(avisa, paso):
    def linea(s):
        m = re.match(r"\s*(\d+)%", s)
        if m:
            avisa(paso, int(m[1]) / 100)
    return linea


def prepara(pid):
    """De las respuestas al editor: escucha, corta y reparte los textos. El vídeo final se hace al descargarlo."""
    avisa = avisador(pid)
    avisa("Escuchando lo que dices")
    while True:
        E = [c["estado"] for c in abre(pid)["clips"]]
        if "error" in E:
            raise RuntimeError("No he podido escuchar uno de los clips. Quítalo o vuelve a subirlo.")
        if all(e == "listo" for e in E):
            break
        avisa("Escuchando lo que dices", sum(1 if c["estado"] == "listo" else AVANCES.get(c["id"], 0) for c in abre(pid)["clips"]) / len(E))
        time.sleep(.7)
    busca_si_toca(pid)
    while (b := abre(pid).get("busca") or {}).get("estado") == "buscando" and abre(pid)["respuestas"].get("auto"):
        avisa("Buscando imágenes de lo que se nombra", b["avance"])
        time.sleep(.7)
    p = abre(pid)
    if not tiene_editor(p):
        avisa("Cortando y preparando el editor")
        lanza(pid, [MOTOR / "preparar.py", carpeta(pid)], porcentaje(avisa, "Cortando y preparando el editor"))
        cambia(pid, lambda p: p.update(base=planes.sello(p)))
        try:
            (PROY / pid / "plan.json").unlink(missing_ok=True)
        except PermissionError:
            pass                     # lleva otro sello: no se usará
    fija_cancion(pid)
    pon_plan(pid)
    cambia(pid, lambda p: p.update(estado="hecho", paso=None, avance=1, hecho=int(time.time())))


def monta(pid):
    """El vídeo final, a partir de lo que se ve en el editor."""
    avisa = avisador(pid)
    avisa("Haciendo tu vídeo")
    c, h = carpeta(pid), abre(pid).get("huella")
    (c / "trabajo").mkdir(exist_ok=True)
    tmp = c / "trabajo" / "_final.mp4"
    lanza(pid, [MOTOR / "montar.py", c, tmp], porcentaje(avisa, "Haciendo tu vídeo"))
    mueve(tmp, c / "final.mp4")
    cambia(pid, lambda p: p.update(final=h, estado="hecho", paso=None, avance=1))


def recupera():
    """Si el PC se apagó a medias, se retoma lo que quedaba por escuchar."""
    for d in PROY.iterdir():
        if not (d / "proyecto.json").is_file():
            continue
        p = abre(d.name)
        if p["estado"] == "montando":
            cambia(d.name, lambda p: p.update(estado="error", error="Se cerró la app a mitad del montaje. Vuelve a montarlo."))
        if (p.get("busca") or {}).get("estado") == "buscando":
            BUSCAR.put(d.name)
        for c in p["clips"]:
            if c["estado"] in ("espera", "oyendo"):
                clip_estado(d.name, c["id"], "espera")
                OIR.put((d.name, c["id"]))


# ---------- web ----------
class Web(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "MiMontador"
    sys_version = ""

    def log_message(self, *a):
        pass

    def cabeceras(self, codigo, tipo, largo, **extra):
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(largo))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        for k, v in extra.items():
            self.send_header(k.replace("_", "-"), v)
        self.end_headers()

    def manda(self, datos, codigo=200, tipo="application/json; charset=utf-8", **extra):
        b = datos if isinstance(datos, bytes) else json.dumps(datos, ensure_ascii=False).encode()
        self.cabeceras(codigo, tipo, len(b), **{"Cache_Control": "no-store", **extra})
        self.wfile.write(b)

    def archivo(self, f, nombre=None, cache="private, max-age=3600"):
        """Con trozos (Range): sin eso el iPhone no reproduce vídeo."""
        if not f.is_file():
            return self.manda({"error": "No está."}, 404)
        n = f.stat().st_size
        a, b, codigo, extra = 0, n - 1, 200, {"Accept_Ranges": "bytes", "Cache_Control": cache}
        m = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        if m and (m[1] or m[2]):
            a, b = (int(m[1]), min(int(m[2] or n - 1), n - 1)) if m[1] else (max(0, n - int(m[2])), n - 1)
            if a > b:
                return self.cabeceras(416, "text/plain", 0, Content_Range=f"bytes */{n}")
            codigo, extra["Content_Range"] = 206, f"bytes {a}-{b}/{n}"
        if nombre:
            extra["Content_Disposition"] = f'attachment; filename="{nombre}"'
        self.cabeceras(codigo, {".js": "text/javascript", ".css": "text/css"}.get(f.suffix) or mimetypes.guess_type(f.name)[0] or "application/octet-stream", b - a + 1, **extra)
        with f.open("rb") as h:
            h.seek(a)
            q = b - a + 1
            while q > 0:
                x = h.read(min(q, 1 << 18))
                if not x:
                    break
                self.wfile.write(x)
                q -= len(x)

    def cuerpo(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > 24 << 20:
            self.close_connection = True
            raise Fallo("Demasiados datos.")
        d = json.loads(self.rfile.read(n) or b"{}")
        if not isinstance(d, dict):
            raise Fallo("Datos no válidos.")
        return d

    def recibe(self, f):
        n = int(self.headers.get("Content-Length") or 0)
        if not 0 < n <= MAXIMO or shutil.disk_usage(CASA).free < n * 3 + 2 * 1024 ** 3:
            self.close_connection = True
            raise Fallo("El archivo está vacío, es demasiado grande o no queda sitio en el PC.")
        tmp = f.with_name("_" + f.name)
        try:
            with tmp.open("wb") as h:
                q = n
                while q:
                    x = self.rfile.read(min(q, 1 << 20))
                    if not x:
                        raise Fallo("La subida se ha cortado.")
                    h.write(x)
                    q -= len(x)
            mueve(tmp, f)
        except BaseException:
            try:
                tmp.unlink(missing_ok=True)
            except PermissionError:
                pass
            raise

    def entra(self):
        """La clave llega una vez en el enlace y se queda en una cookie."""
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        c = SimpleCookie(self.headers.get("Cookie", "")).get("clave")
        en_enlace = secrets.compare_digest(q.get("k", "").encode(), CLAVE.encode())
        ok = en_enlace or bool(c and secrets.compare_digest(c.value.encode(), CLAVE.encode()))
        return ok, en_enlace, unquote(u.path), q

    def atiende(self):
        try:
            ok, en_enlace, ruta, q = self.entra()
            if not ok:
                self.close_connection = True
                return self.manda("<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><p style='font:18px sans-serif;margin:40px'>Abre la app con el enlace o el código QR que sale en tu PC.".encode(),
                                  403, "text/html; charset=utf-8")
            if self.client_address[0] != "127.0.0.1":
                MOVIL[0] = time.time()
            if self.command == "GET":
                return self.get(ruta, q, en_enlace) if ACTIVA[0] or ruta in LIBRES or ruta.startswith("/letras/") else self.pide_clave(ruta, en_enlace)
            if self.headers.get("X-Montador") != "1":
                self.close_connection = True
                return self.manda({"error": "Petición no válida."}, 403)
            if ruta == "/api/activar" and self.command == "POST":
                return self.manda(self.activa())
            if not ACTIVA[0]:
                self.close_connection = True
                raise Fallo("Falta la clave de Montalia.")
            return self.manda(self.accion(ruta, q))
        except Fallo as e:
            self.manda({"error": str(e)}, 400)
        except (ConnectionError, TimeoutError):
            self.close_connection = True
        except Exception as e:
            print("Error:", self.command, urlparse(self.path).path, repr(e), flush=True)
            self.close_connection = True
            self.manda({"error": "Algo ha fallado en el PC."}, 500)

    do_GET = do_POST = do_PUT = do_DELETE = atiende

    def galleta(self, en_enlace):
        return {"Set_Cookie": f"clave={CLAVE}; Path=/; Max-Age=31536000; HttpOnly; SameSite=Strict"} if en_enlace else {}

    def pide_clave(self, ruta, en_enlace):
        if ruta not in ("/", "/editor", "/estudio"):
            return self.manda({"error": "Falta la clave de Montalia."}, 403)
        try:
            c = licencia.codigo()
        except (OSError, TypeError, subprocess.SubprocessError):
            c = "No puedo leer el código"
        self.manda(taller.pagina("activar.html").replace(b"@CODIGO", c.encode()), tipo="text/html; charset=utf-8", **self.galleta(en_enlace))

    def activa(self):
        t = str(self.cuerpo().get("clave", ""))
        if not licencia.vale(t, licencia.codigo()):
            raise Fallo("Esa clave no es de este ordenador, o falta un trozo. Cópiala entera.")
        licencia.guarda(t)
        ACTIVA[0] = True
        return {}

    def get(self, ruta, q, en_enlace):
        if ruta == "/":
            return self.manda(taller.pagina("pantalla.html"), tipo="text/html; charset=utf-8", **self.galleta(en_enlace))
        if ruta == "/manifest.json":
            return self.manda({"name": "Montalia", "short_name": "Montalia", "start_url": "/?k=" + CLAVE, "display": "standalone",
                               "background_color": "#0b0d0e", "theme_color": "#0b0d0e", "lang": "es",
                               "icons": [{"src": "/icono.png?v=" + taller.logo(), "sizes": "512x512", "type": "image/png"}]})
        if ruta in ("/icono.png", "/icono.ico"):
            return self.archivo(AQUI / ruta[1:])
        if m := re.fullmatch(r"/letras/([\w-]+\.ttf)", ruta):
            f = LETRAS / m[1]
            return self.archivo(f if f.exists() else RAIZ / "estudio" / "letras" / m[1], cache="max-age=604800")
        if ruta == "/licencias.txt":
            b = (RAIZ / "LICENCIAS.md").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)
            return
        if ruta in ("/comun.css", "/comun.js", "/idiomas.js", "/vivo.js", "/oido.js", "/letras.js", "/montaje.js", "/editor.css"):
            return self.archivo(AQUI / ruta[1:], cache="no-cache")
        if ruta == "/editor":
            return self.manda(taller.pagina("editor.html"), tipo="text/html; charset=utf-8")
        if m := re.fullmatch(r"/miradas/(\w+\.png)", ruta):
            return self.archivo(AQUI / "miradas" / m[1])
        if m := re.fullmatch(r"/p/(\w+)/(directo-[0-9a-f]{12}\.(?:mp4|m4a))", ruta):
            return self.archivo(carpeta(m[1]) / m[2])
        if m := re.fullmatch(r"/p/(\w+)/(img-[0-9a-f]{8}\.jpg)", ruta):
            return self.archivo(carpeta(m[1]) / m[2])
        if m := re.fullmatch(r"/p/(\w+)/(corte-\d+\.jpg)", ruta):
            return self.archivo(carpeta(m[1]) / "trabajo" / m[2], cache="no-cache")
        if m := re.fullmatch(r"/p/(\w+)/musica", ruta):
            return self.archivo(carpeta(m[1]) / (abre(m[1]).get("musica") or "no"), cache="no-cache")
        if m := re.fullmatch(r"/api/p/(\w+)/editor", ruta):
            return self.manda(para_editar(m[1]))
        if m := re.fullmatch(r"/web/(\w+\.js|three/three\.(?:core|module)\.js)", ruta):      # el mismo dibujante con el que se monta
            return self.archivo(RAIZ / "estudio" / "web" / m[1], cache="no-cache" if "/" not in m[1] else "max-age=604800")
        if ruta.startswith("/cancion/") and any(ruta[9:] == c["archivo"] for c in musicas.canciones()):
            return self.archivo(musicas.SITIO / ruta[9:])
        if ruta == "/qr.svg":
            import io, segno
            b = io.BytesIO()
            segno.make(enlace(), error="m").save(b, kind="svg", scale=6, border=2, xmldecl=False)
            return self.manda(b.getvalue(), tipo="image/svg+xml")
        if ruta == "/api/ocupado":            # lo pregunta la ventana antes de apagar
            v = bool(PROCESOS) or not MONTAR.empty() or not taller.COLA.empty() or any(P.poll() is None for P in list(taller.VIVO.values())) or time.time() - MOVIL[0] < 600
            return self.manda({"ocupado": v, "vista": round(time.monotonic() - VISTA[0])})
        if ruta == "/api/aqui":               # la manda la ventana cada pocos segundos
            VISTA[0] = time.monotonic()
            return self.manda({})
        if ruta == "/api/inicio":
            L = []
            for d in PROY.iterdir():
                if (d / "proyecto.json").is_file():
                    p = abre(d.name)
                    if p["clips"]:
                        L.append({"id": p["id"], "creado": p["creado"], "estado": p["estado"], "tipo": p.get("tipo", "video"),
                                  "clip": p["clips"][0]["id"] if p.get("tipo") != "podcast" else (p["imagenes"] or [{"id": None}])[0]["id"],
                                  "cuantos": len(p["clips"]), "titulo": p["respuestas"]["titulo"]})
            return self.manda({"proyectos": sorted(L, key=lambda p: -p["creado"]), "enlace": enlace() if RED[0] else None,
                               "canciones": musicas.canciones(), "version": version()})
        if m := re.fullmatch(r"/api/p/(\w+)", ruta):
            return self.manda(publico(abre(m[1])))
        if m := re.fullmatch(r"/mini/(\w+)/([0-9a-f]{8})\.jpg", ruta):
            return self.archivo(carpeta(m[1]) / f"{m[2]}.jpg")
        if m := re.fullmatch(r"/video/(\w+)\.mp4", ruta):
            return self.archivo(carpeta(m[1]) / "final.mp4", "mi-video.mp4" if "bajar" in q else None, "no-cache")
        if taller.mira(self, ruta, q):
            return
        self.manda({"error": "No está."}, 404)

    def accion(self, ruta, q):
        r = taller.hace(self, ruta, q, info, ff)
        if r is not None:
            return r
        if self.command == "POST" and ruta == "/api/movil":
            self.cuerpo()                    # si no se lee, estropea la petición siguiente
            abre_movil()
            return {"enlace": enlace()}
        if self.command == "POST" and ruta == "/api/p":
            tipo = "podcast" if self.cuerpo().get("tipo") == "podcast" else "video"
            pid = secrets.token_hex(6)
            (PROY / pid).mkdir()
            p = {"id": pid, "creado": int(time.time()), "estado": "nuevo", "tipo": tipo, "clips": [], "imagenes": [], "respuestas": ultimas(tipo)}
            if p["respuestas"]["musica"] == "propia":
                p["respuestas"]["musica"] = SERIE["musica"]
            escribe(PROY / pid / "proyecto.json", p)
            return publico(p)
        m = re.fullmatch(r"/api/p/(\w+)(?:/(clip|imagen|musica|montar|parar|final|buscar|auto)(?:/([0-9a-f]{8}))?)?", ruta)
        if not m:
            self.close_connection = True
            raise Fallo("No sé hacer eso.")
        pid, que, cid = m.groups()
        c = carpeta(pid)
        ocupado = abre(pid)["estado"] == "montando"
        if ocupado and que != "parar":
            self.close_connection = True
            raise Fallo("Espera a que termine el montaje.")
        orden = (self.command, que)
        if orden == ("PUT", "clip"):
            return self.clip(pid, c, q.get("nombre", "vídeo"))
        if orden == ("DELETE", "clip"):
            p = cambia(pid, lambda p: p.update(clips=[x for x in p["clips"] if x["id"] != cid]))
            if cid in PROCESOS:
                PROCESOS[cid].kill()
            return publico(p)
        if orden == ("PUT", "imagen"):
            return self.imagen(pid, c, q.get("nombre", "imagen"), "suelta" in q)
        if orden == ("DELETE", "imagen"):
            def quita(p):            # si la había puesto la app, que no la vuelva a traer
                p["descartadas"] = p.get("descartadas", []) + [x["auto"] for x in p.get("imagenes", []) if x["id"] == cid and x.get("auto")]
                p["imagenes"] = [x for x in p.get("imagenes", []) if x["id"] != cid]
            return publico(cambia(pid, quita))
        if orden == ("PUT", "musica"):
            ext = Path(q.get("nombre", "")).suffix.lower()
            if ext not in AUDIOS:
                self.close_connection = True
                raise Fallo("Esa música no vale. Usa MP3, WAV o M4A.")
            f = c / ("musica" + ext)
            self.recibe(f)
            if not info(f)["audio"]:
                raise Fallo("Ese archivo no tiene sonido.")
            lufs = sonido.mide(f)
            return publico(cambia(pid, lambda p: (p.update(musica=f.name, musica_lufs=lufs, nombre_musica=q["nombre"][:80]), p["respuestas"].update(musica="propia"))))
        if orden == ("POST", None):
            d = self.cuerpo()
            p = self.guarda(pid, d)
            if "plan" not in d:
                return publico(p)
            pl = pon_plan(pid, d["plan"])
            rehecho = pl and pl["con"] != d["plan"].get("con")      # lo demás ya lo tiene la pantalla
            return {**publico(abre(pid)), **({"plan": pl} if rehecho else {})}
        if orden == ("POST", "auto"):
            self.cuerpo()
            with CERROJO:
                (c / "plan.json").unlink(missing_ok=True)
                return {"plan": pon_plan(pid)}
        if orden == ("POST", "buscar"):
            self.cuerpo()
            cambia(pid, lambda p: (p["respuestas"].update(auto=True), p.update(busca=None)))
            return publico(busca_si_toca(pid))
        if orden == ("POST", "final"):
            self.cuerpo()
            if not tiene_editor(abre(pid)):
                raise Fallo("Este vídeo aún no está montado.")
            p = cambia(pid, lambda p: p.update(estado="montando", paso="En cola", avance=0, error=None))
            PARADOS.discard(pid)
            MONTAR.put((pid, "final"))
            return publico(p)
        if orden == ("POST", "montar"):
            d = self.cuerpo()
            p = self.guarda(pid, d)
            if not p["clips"]:
                raise Fallo("Sube el audio." if p.get("tipo") == "podcast" else "Sube al menos un vídeo.")
            if not d.get("seguro") and p.get("base") and lee_plan(pid) and not tiene_editor(p):
                return {"pregunta": True}      # hay que volver a cortar, y se perderían los cambios hechos en el editor
            escribe(archivo_ultimas(p.get("tipo")), p["respuestas"])
            p = cambia(pid, lambda p: p.update(estado="montando", paso="En cola", avance=0, error=None))
            for x in [x["id"] for x in p["clips"] if x["estado"] == "error"]:   # se vuelve a intentar
                clip_estado(pid, x, "espera")
                OIR.put((pid, x))
            PARADOS.discard(pid)
            MONTAR.put((pid, "editor"))
            return publico(p)
        if orden == ("POST", "parar"):
            self.cuerpo()
            if ocupado:
                PARADOS.add(pid)
                if pid in PROCESOS:
                    PROCESOS[pid].kill()
            return {}
        if orden == ("DELETE", None):
            shutil.rmtree(c)
            return {}
        self.close_connection = True
        raise Fallo("No sé hacer eso.")

    def guarda(self, pid, d):
        def hace(p):
            if "respuestas" in d:
                p["respuestas"] = valida(d["respuestas"])
            C = {c["id"]: c for c in p["clips"]}
            for x in d.get("clips", []):
                if x.get("id") in C:
                    C[x["id"]]["entero"] = bool(x.get("entero"))
                    if "frases" in x:
                        C[x["id"]]["frases"] = {str(i): {"texto": str(f.get("texto", ""))[:400], "fuera": bool(f.get("fuera"))}
                                                for i, f in enumerate(x["frases"])}
            M = {m["id"]: m for m in p.get("imagenes", [])}
            for x in d.get("imagenes", []):
                if x.get("id") in M:
                    M[x["id"]].update({k: str(x.get(k, ""))[:200] for k in ("nombre", "alias", "tiempos")}, portada=bool(x.get("portada")))
            orden = [x.get("id") for x in d.get("clips", [])]
            p["clips"].sort(key=lambda c: orden.index(c["id"]) if c["id"] in orden else len(orden))
            idioma = p["respuestas"].get("idioma", "es")
            for c in p["clips"]:         # con otro idioma hay que volver a escuchar, y las correcciones ya no sirven
                if c.get("idioma", "es") != idioma:
                    c.update(idioma=idioma, estado="espera", frases={})
                    otra.append(c["id"])
        otra = []
        p = cambia(pid, hace)
        for cid in otra:
            if cid in PROCESOS:
                PROCESOS[cid].kill()
            OIR.put((pid, cid))
        return busca_si_toca(pid)

    def clip(self, pid, c, nombre):
        ext, podcast = Path(nombre).suffix.lower(), abre(pid).get("tipo") == "podcast"
        if ext not in (AUDIOS if podcast else VIDEOS):
            self.close_connection = True
            raise Fallo(f"«{nombre[:60]}» no es un {'audio' if podcast else 'vídeo'} que pueda leer.")
        cid = secrets.token_hex(4)
        f = c / f"{cid}{ext}"
        self.recibe(f)
        I = info(f)
        if not I["dur"] or not I["audio" if podcast else "w"]:
            f.unlink()
            raise Fallo(f"No puedo leer «{nombre[:60]}».")
        podcast or ff("-ss", f"{I['dur'] * .3:.2f}", "-i", f, "-frames:v", 1, "-vf", "scale=540:-2", "-q:v", 4, c / f"{cid}.jpg")
        nuevo = {"id": cid, "nombre": nombre[:120], "archivo": f.name, "dur": I["dur"], "ancho": I["w"], "alto": I["h"],
                 "estado": "espera", "entero": podcast, "idioma": abre(pid)["respuestas"].get("idioma", "es")}
        p = cambia(pid, lambda p: p["clips"].append(nuevo))
        OIR.put((pid, cid))
        return publico(p)

    def imagen(self, pid, c, nombre, suelta=False):
        ext = Path(nombre).suffix.lower()
        if ext not in IMAGENES:
            self.close_connection = True
            raise Fallo(f"«{nombre[:60]}» no es una imagen que pueda leer.")
        iid = secrets.token_hex(4)
        f = c / f"_{iid}{ext}"
        self.recibe(f)
        try:
            imagenes.guarda(f, c, iid)
        except Exception as e:
            print("Imagen:", repr(e), flush=True)
            raise Fallo(f"No puedo leer «{nombre[:60]}». Prueba a guardarla como JPG o PNG.")
        finally:
            f.unlink(missing_ok=True)
        n = re.sub(r"[\s_\-]+", " ", Path(nombre).stem).strip()
        if suelta or re.match(r"(img|dsc|dscn|pxl|image|imagen|foto|photo|screenshot|captura|whatsapp|descarga|download|unnamed)\b", n, re.I) or not re.search(r"[^\W\d]{3}", n) or re.search(r"[0-9a-f]{8} ?[0-9a-f]{4}", n):
            n = ""       # nombres de cámara: mejor que lo escriba la persona
        nueva = {"id": iid, "nombre": n[:120], "alias": "", "tiempos": "", "portada": False}
        return publico(cambia(pid, lambda p: p.setdefault("imagenes", []).append(nueva)))


def ip():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:   # no envía nada: solo pregunta qué red se usaría
        try:
            s.connect(("192.0.2.1", 9))
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


def enlace(local=False):
    return f"http://{'localhost' if local else ip()}:{ARG.puerto}/?k={CLAVE}"


class Servidor(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"   # en Mac permite reabrir enseguida; en Windows dejaría abrirla dos veces


def abre_movil():
    """Escucha también en la wifi. Solo cuando se pide: así, al abrir la app, el cortafuegos no pregunta nada."""
    d = ip()
    if d == "127.0.0.1":
        raise Fallo("Este ordenador no está conectado a ninguna red.")
    if RED[0] and RED[0].server_address[0] == d:
        return
    if RED[0]:                                # ha cambiado de wifi
        RED[0].shutdown()
        RED[0].server_close()
        RED[0] = None
    try:
        s = Servidor((d, ARG.puerto), Web)
    except OSError:
        raise Fallo("No he podido abrir el acceso desde el móvil. Prueba otra vez.")
    threading.Thread(target=s.serve_forever, daemon=True).start()
    RED[0] = s


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--solo-pc", action="store_true", help="ya es siempre así; se deja por si alguien lo usa")
    a.add_argument("--sin-abrir", action="store_true")
    a.add_argument("--puerto", type=int, default=8797)
    ARG = a.parse_args()
    f = CASA / "clave.txt"
    if not f.exists():
        f.write_text(secrets.token_urlsafe(18), encoding="utf-8")
    CLAVE = f.read_text(encoding="utf-8").strip()
    try:
        S = Servidor(("127.0.0.1", ARG.puerto), Web)
    except OSError:
        print("La app ya estaba abierta.")
        ARG.sin_abrir or webbrowser.open(enlace(True))
        sys.exit()
    ACTIVA[0] = licencia.activa()
    recupera()
    taller.arranca(CASA, Fallo)
    SONIDOS.update({n: x["clase"] for n, x in taller.sonidos().items()})
    threading.Thread(target=bucle_oir, daemon=True).start()
    threading.Thread(target=bucle_montar, daemon=True).start()
    threading.Thread(target=bucle_buscar, daemon=True).start()
    print("\n  Montalia está en marcha.\n", flush=True)
    ARG.sin_abrir or webbrowser.open(enlace(True))
    try:
        S.serve_forever()
    except KeyboardInterrupt:
        pass
