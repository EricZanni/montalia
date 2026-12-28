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
import nombres  # noqa: E402
import sonido  # noqa: E402
import taller  # noqa: E402

CASA = Path(os.environ.get("MONTADOR_CASA") or Path.home() / ".montador-app" / "datos")
PROY = CASA / "proyectos"
PROY.mkdir(parents=True, exist_ok=True)
HABLA = {"es", "ca", "en", "fr", "it", "pt", "de"}
VIDEOS = {".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi", ".3gp"}
AUDIOS = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}
IMAGENES = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".heic", ".heif", ".avif"}
MAXIMO = 8 * 1024 ** 3
SERIE = {"idioma": "es", "formato": "vertical", "encaje": "entero", "ritmo": "natural", "zooms": "tranquilos", "subtitulos": True,
         "subestilo": "grande", "sitio": "", "destacar": True, "mayusculas": False, "letra": "moderna", "color": "#22D0D6",
         "mirada": "natural", "musica": "ritmo", "volumen": "media", "efectos": "normal", "titulo": "", "final": "",
         "duracion": "rato", "animacion": "suave", "cambio": "corte", "limpia": True}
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
PARADOS = set()                # montajes que la persona ha pedido parar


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


def escribe(f, datos):
    tmp = f.with_name(f.name + "." + secrets.token_hex(3))
    tmp.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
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
    imagenes = [{**{k: m[k] for k in ("id", "nombre", "alias", "tiempos", "portada")}, "sale": salen.get(m["id"], [])} for m in p.get("imagenes", [])]
    R = {**SERIE, **p["respuestas"]}
    R["musica"] = musicas.vale(R["musica"])
    return {"respuestas": R, **{k: p.get(k) for k in ("creditos", "id", "estado", "paso", "avance", "error", "hecho", "nombre_musica")},
            "tipo": tipo, "imagenes": imagenes, "clips": clips}


# ---------- trabajos ----------
OIR, MONTAR = queue.Queue(), queue.Queue()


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
        except Exception as e:
            print("Al escuchar:", e, flush=True)
            try:
                cambia(pid, lambda p: [c.update(estado="error") for c in p["clips"] if c["id"] == cid and c["estado"] == "oyendo"])
            except Exception:
                pass


def bucle_montar():
    while True:
        pid = MONTAR.get()
        try:
            monta(pid)
        except Exception as e:
            print("Al montar:", e, flush=True)
            txt = "Has parado el montaje." if pid in PARADOS else str(e).strip().splitlines()[-1][:300] if str(e).strip() else "Error desconocido."
            try:
                cambia(pid, lambda p: p.update(estado="error", error=txt))
            except Exception:
                pass


def monta(pid):
    def avisa(paso, avance=0.):
        if pid in PARADOS:
            raise RuntimeError("Has parado el montaje.")
        cambia(pid, lambda p: p.update(estado="montando", paso=paso, avance=round(avance, 3), error=None))

    avisa("Escuchando lo que dices")
    while True:
        E = [c["estado"] for c in abre(pid)["clips"]]
        if "error" in E:
            raise RuntimeError("No he podido escuchar uno de los clips. Quítalo o vuelve a subirlo.")
        if all(e == "listo" for e in E):
            break
        avisa("Escuchando lo que dices", sum(1 if c["estado"] == "listo" else AVANCES.get(c["id"], 0) for c in abre(pid)["clips"]) / len(E))
        time.sleep(.7)
    c, p = carpeta(pid), abre(pid)
    podcast = p.get("tipo") == "podcast"
    (c / "trabajo").mkdir(exist_ok=True)
    avisa("Montando el vídeo")
    tmp = c / "trabajo" / "_final.mp4"

    def linea(s):
        m = re.match(r"\s*(\d+)%", s)
        if m:
            avisa("Montando el vídeo", int(m[1]) / 100)

    lanza(pid, [MOTOR / ("montar_podcast.py" if podcast else "montar_video.py"), c, tmp], linea)
    mueve(tmp, c / "final.mp4")
    m = sonido.elige(p, c) or {}
    cambia(pid, lambda p: p.update(creditos={k: m[k] for k in ("credito", "uso")} if m.get("credito") else None, estado="hecho", paso=None, avance=1, hecho=int(time.time())))


def recupera():
    """Si el PC se apagó a medias, se retoma lo que quedaba por escuchar."""
    for d in PROY.iterdir():
        if not (d / "proyecto.json").is_file():
            continue
        p = abre(d.name)
        if p["estado"] == "montando":
            cambia(d.name, lambda p: p.update(estado="error", error="Se cerró la app a mitad del montaje. Vuelve a montarlo."))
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
        if n > 1 << 20:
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
                return self.get(ruta, q, en_enlace)
            if self.headers.get("X-Montador") != "1":
                self.close_connection = True
                return self.manda({"error": "Petición no válida."}, 403)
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

    def get(self, ruta, q, en_enlace):
        if ruta == "/":
            extra = {"Set_Cookie": f"clave={CLAVE}; Path=/; Max-Age=31536000; HttpOnly; SameSite=Strict"} if en_enlace else {}
            return self.manda(taller.pagina("pantalla.html"), tipo="text/html; charset=utf-8", **extra)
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
        if ruta in ("/comun.css", "/comun.js", "/idiomas.js", "/vivo.js", "/oido.js"):
            return self.archivo(AQUI / ruta[1:], cache="no-cache")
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
            v = bool(PROCESOS) or not taller.COLA.empty() or any(P.poll() is None for P in list(taller.VIVO.values())) or time.time() - MOVIL[0] < 600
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
        m = re.fullmatch(r"/api/p/(\w+)(?:/(clip|imagen|musica|montar|parar)(?:/([0-9a-f]{8}))?)?", ruta)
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
            return self.imagen(pid, c, q.get("nombre", "imagen"))
        if orden == ("DELETE", "imagen"):
            return publico(cambia(pid, lambda p: p.update(imagenes=[x for x in p.get("imagenes", []) if x["id"] != cid])))
        if orden == ("PUT", "musica"):
            ext = Path(q.get("nombre", "")).suffix.lower()
            if ext not in AUDIOS:
                self.close_connection = True
                raise Fallo("Esa música no vale. Usa MP3, WAV o M4A.")
            f = c / ("musica" + ext)
            self.recibe(f)
            if not info(f)["audio"]:
                raise Fallo("Ese archivo no tiene sonido.")
            return publico(cambia(pid, lambda p: (p.update(musica=f.name, nombre_musica=q["nombre"][:80]), p["respuestas"].update(musica="propia"))))
        if orden == ("POST", None):
            return publico(self.guarda(pid, self.cuerpo()))
        if orden == ("POST", "montar"):
            p = self.guarda(pid, self.cuerpo())
            if not p["clips"]:
                raise Fallo("Sube el audio." if p.get("tipo") == "podcast" else "Sube al menos un vídeo.")
            escribe(archivo_ultimas(p.get("tipo")), p["respuestas"])
            p = cambia(pid, lambda p: p.update(estado="montando", paso="En cola", avance=0, error=None))
            for x in [x["id"] for x in p["clips"] if x["estado"] == "error"]:   # se vuelve a intentar
                clip_estado(pid, x, "espera")
                OIR.put((pid, x))
            PARADOS.discard(pid)
            MONTAR.put(pid)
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
        return p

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

    def imagen(self, pid, c, nombre):
        ext = Path(nombre).suffix.lower()
        if ext not in IMAGENES:
            self.close_connection = True
            raise Fallo(f"«{nombre[:60]}» no es una imagen que pueda leer.")
        from PIL import Image, ImageOps
        iid = secrets.token_hex(4)
        f, jpg = c / f"_{iid}{ext}", c / f"_{iid}.sips.jpg"
        self.recibe(f)
        try:
            de = f
            if ext in (".heic", ".heif", ".avif") and sys.platform == "darwin":    # fotos del iPhone: las convierte el propio Mac
                subprocess.run(["sips", "-s", "format", "jpeg", str(f), "--out", str(jpg)], capture_output=True, check=True)
                de = jpg
            with Image.open(de) as im:
                im = ImageOps.exif_transpose(im).convert("RGBA")
                im.thumbnail((2600, 2600))
                fondo = Image.new("RGB", im.size, "white")
                fondo.paste(im, mask=im.getchannel("A"))
            fondo.save(c / f"img-{iid}.jpg", quality=93)
            fondo.thumbnail((640, 640))
            fondo.save(c / f"{iid}.jpg", quality=85)
        except Exception as e:
            print("Imagen:", repr(e), flush=True)
            raise Fallo(f"No puedo leer «{nombre[:60]}». Prueba a guardarla como JPG o PNG.")
        finally:
            f.unlink(missing_ok=True)
            jpg.unlink(missing_ok=True)
        n = re.sub(r"[\s_\-]+", " ", Path(nombre).stem).strip()
        if re.match(r"(img|dsc|dscn|pxl|image|imagen|foto|photo|screenshot|captura|whatsapp|descarga|download|unnamed)\b", n, re.I) or not re.search(r"[^\W\d]{3}", n) or re.search(r"[0-9a-f]{8} ?[0-9a-f]{4}", n):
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
    recupera()
    taller.arranca(CASA, Fallo)
    threading.Thread(target=bucle_oir, daemon=True).start()
    threading.Thread(target=bucle_montar, daemon=True).start()
    print("\n  Montalia está en marcha.\n", flush=True)
    ARG.sin_abrir or webbrowser.open(enlace(True))
    try:
        S.serve_forever()
    except KeyboardInterrupt:
        pass
