"""edit_plan.json -> vídeo. Uso: montar.py carpeta salida.mp4 [--rapido] [--tramo a b]
Se monta por trozos de 2 segundos. Un trozo que no cambia no se vuelve a dibujar."""
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import numpy as np
from comun import AQUI, CASA, FF, FPS, RAIZ, avisa, ff, h264, lee, origen as de_donde
from escena import Escena, activos, tema_de
from mezclar import mezcla
from textos import archivo_letra, para_montar
from validar import fallos, largo

TROZO = 60
TIPOS = {".html": "text/html; charset=utf-8", ".js": "text/javascript"}


def navegador():
    if sys.platform == "darwin":
        L = [d / f"{n}.app/Contents/MacOS/{n}" for n in ("Google Chrome", "Microsoft Edge") for d in (Path("/Applications"), Path.home() / "Applications")]
        for f in (*L, CASA / "navegador/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing"):
            if f.exists():
                return f
    for v in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        for q in (r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe"):
            f = Path(os.environ.get(v, "")) / q
            if f.exists():
                return f
    raise SystemExit("Hace falta Chrome o Edge para montar.")


class Fuente:
    """Fotogramas del bruto y de la máscara, en orden y por adelantado."""
    def __init__(s, C, w, h, lista):
        s.C, s.w, s.h, s.lista = C, w, h, lista
        s.muerto, s.hechos = False, {}
        s.con = threading.Condition()
        s.viejos = {}                # fotogramas del plano que se va, para las transiciones que enseñan los dos a la vez
        threading.Thread(target=s._corre, daemon=True).start()

    def _abre(s, n):
        t = f"{max(0, n - .5) / FPS:.5f}"
        return [subprocess.Popen([FF, "-v", "error", "-nostdin", "-ss", t, "-i", str(s.C / f), "-f", "rawvideo", "-pix_fmt", p, "-s", f"{s.w}x{s.h}", "-"], stdout=subprocess.PIPE, bufsize=1 << 22)
                for f, p in (("base.mp4", "yuv420p"), ("mascara.mkv", "gray"))]

    def _corre(s):
        P, va, B = None, None, None
        T = (s.w * s.h * 3 // 2, s.w * s.h)
        for i, (n, v) in enumerate(s.lista):
            if v is not None and v not in s.viejos:
                s.viejos = {}
                Q = s._abre(v)
                for m in sorted({q for _, q in s.lista[i:i + 40] if q is not None and v <= q < v + 40}):
                    s.viejos[m] = [p.stdout.read(t) for p, t in zip(Q, T)]
                for p in Q:
                    p.kill()
            quieto = B is not None and n == va - 1       # el mismo fotograma otra vez
            if not quieto and (P is None or not 0 <= n - va < 20):
                for p in P or ():
                    p.kill()
                P, va = s._abre(n), n
            while va <= n:
                B = [p.stdout.read(t) for p, t in zip(P, T)]
                va += 1
            if any(len(b) != t for b, t in zip(B, T)):
                B = [b if len(b) == t else bytes(t) for b, t in zip(B, T)]
                avisa(f"aviso: falta el fotograma {n} del bruto")
            with s.con:
                while len(s.hechos) > 10 and not s.muerto:
                    s.con.wait(1)
                if s.muerto:
                    break
                s.hechos[i] = b"".join(B + (s.viejos[v] if v is not None else []))
                s.con.notify_all()
        for p in P or ():
            p.kill()

    def da(s, i):
        with s.con:
            if not s.con.wait_for(lambda: i in s.hechos or s.muerto, 60):
                raise TimeoutError
            b = s.hechos.pop(i)
            s.con.notify_all()
            return b


def dibuja(C, plan, tema, A, lista, W, H, crf, salidas):
    """lista: fotogramas finales que hay que dibujar. salidas: {primer fotograma: archivo} de cada trozo."""
    origen = de_donde(plan)
    w, h = A["size"]
    viejo = {}
    for e in activos(plan, "transition"):
        if e["kind"] in ("glass", "circle"):         # el plano que se va sigue corriendo por debajo, como en una mesa de montaje
            viejo.update({n: min(A["frames"] - 1, origen[e["at"] - 1] + n - e["at"] + 1) for n in range(e["at"], e["end"])})
    for e in activos(plan, "compare"):
        d = e.get("from", origen[e["start"]])
        viejo.update({n: min(A["frames"] - 1, d + n - e["start"]) for n in range(e["start"], e["end"])})
    F = Fuente(C, w, h, [(origen[n], viejo.get(n)) for n in lista])
    S = Escena(A, plan, C)
    imagenes, textos = para_montar(plan, A, tema, S)
    datos = json.dumps({"plan": plan, "tema": tema, "color": A["color"], "ancho": W, "alto": H, "vw": w, "vh": h, "lista": lista, "cam": S.cam.round(7).tolist(), "tarjeta": S.tarjeta, "focos": S.focos, "arco": arco(plan) if activos(plan, "arc") else [], "imagenes": [i.shape[::-1] for i in imagenes], "textos": textos}).encode()
    hechos, fin, est = {}, threading.Event(), {"error": None, "grafica": "", "listos": 0}
    con = threading.Condition()
    normal = "scale=flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709:out_range=tv,format=nv12"

    def escribe():
        """Pasa los fotogramas a ffmpeg en su orden, un archivo por trozo."""
        p = None
        try:
            for i in range(len(lista)):
                with con:
                    while i not in hechos:
                        if est["error"]:
                            return
                        con.wait(1)
                    b = hechos.pop(i)
                    con.notify_all()
                if lista[i] in salidas:
                    f = salidas[lista[i]]
                    p = subprocess.Popen([FF, "-v", "error", "-nostdin", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", normal, *h264(crf), "-g", str(TROZO),
                                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-f", "mp4", str(f) + ".tmp"], stdin=subprocess.PIPE)
                p.stdin.write(b)
                if i + 1 == len(lista) or lista[i + 1] in salidas:
                    p.stdin.close()
                    if p.wait():
                        raise RuntimeError("ffmpeg no ha podido guardar un trozo")
                    os.replace(str(f) + ".tmp", f)
                    est["listos"] += 1
                    avisa(f"{est['listos'] / max(1, len(salidas)):.0%}")
        except Exception as e:
            est["error"] = est["error"] or str(e)
            fin.set()

    clave = os.urandom(12).hex()

    class Pide(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(s, *a):
            pass

        def _da(s, b, tipo="application/octet-stream", cod=200):
            s.send_response(cod)
            s.send_header("Content-Type", tipo)
            s.send_header("Content-Length", str(len(b)))
            if s.path.startswith("/?"):
                s.send_header("Set-Cookie", f"k={clave}; SameSite=Strict; HttpOnly")
            s.end_headers()
            s.wfile.write(b)

        def _pasa(s):
            return f"k={clave}" in (s.headers.get("Cookie") or "") or s.path == f"/?{clave}"

        def do_GET(s):
            if not s._pasa():
                return s._da(b"", cod=403)
            if s.path.startswith("/?"):
                return s._da((AQUI / "web/render.html").read_bytes(), TIPOS[".html"])
            if s.path == "/datos":
                return s._da(datos, "application/json")
            if s.path.startswith("/t/"):
                return s._da(imagenes[int(s.path[3:])].tobytes())
            if s.path[8:] in {t["archivo"] for t in tema["letras"].values()}:
                return s._da(archivo_letra(s.path[8:]).read_bytes(), "font/ttf")
            if s.path.startswith("/f/"):
                return s._da(F.da(int(s.path[3:])))
            f = (AQUI / s.path.lstrip("/")).resolve()
            if (AQUI / "web").resolve() in f.parents and f.suffix in TIPOS and f.is_file():
                return s._da(f.read_bytes(), TIPOS[f.suffix])
            s._da(b"", cod=404)

        def do_POST(s):
            b = s.rfile.read(int(s.headers["Content-Length"]))
            if not s._pasa():
                return s._da(b"", cod=403)
            if s.path.startswith("/s/"):
                with con:
                    con.wait_for(lambda: len(hechos) < 10 or est["error"], 60)
                    hechos[int(s.path[3:])] = b
                    con.notify_all()
            elif s.path == "/grafica":
                est["grafica"] = b.decode()
            elif s.path == "/fin":
                est["error"] = est["error"] or b.decode() or None
                fin.set()
            s._da(b"")
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Pide)
    srv.daemon_threads = True
    srv.handle_error = lambda *a: None                  # al cerrar el navegador se cortan conexiones: es normal
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    E = threading.Thread(target=escribe, daemon=True)
    E.start()
    perfil = tempfile.mkdtemp(prefix="montador-")
    # ventana pequeña y fuera de la vista: sin ventana, el navegador no usa la gráfica
    nav = subprocess.Popen([str(navegador()), f"--app=http://127.0.0.1:{srv.server_port}/?{clave}", f"--user-data-dir={perfil}", "--window-position=-3000,0", "--window-size=300,400", "--no-first-run", "--no-default-browser-check",
                            "--disable-extensions", "--disable-sync", "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--disable-backgrounding-occluded-windows", "--disable-features=CalculateNativeWinOcclusion",
                            "--force_high_performance_gpu", "--force-color-profile=srgb", *(["--use-mock-keychain"] if sys.platform == "darwin" else [])], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        while not fin.wait(1):
            if nav.poll() is not None:
                est["error"] = "El navegador se ha cerrado antes de acabar."
                break
        with con:
            con.notify_all()
        E.join(60)
        if est["error"]:
            raise SystemExit("No se ha podido montar: " + est["error"])
    finally:
        est["error"] = est["error"] or "cerrado"
        F.muerto = True
        srv.shutdown()
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(nav.pid)], capture_output=True)
        else:
            nav.terminate()          # en Mac, al cerrarse el principal se van los demás
            try:
                nav.wait(10)
            except subprocess.TimeoutExpired:
                nav.kill()
        for _ in range(10):
            shutil.rmtree(perfil, ignore_errors=True)
            if not Path(perfil).exists():
                break
            time.sleep(.3)
    return est["grafica"]


def arco(plan):
    """Los sonidos del plan para el arco: cuándo suena cada uno, cómo se llama y su onda real, en la fila que quede libre."""
    from sonidos import NOMBRES, SR, biblioteca, fuerza, toma
    R, libre = [], [0, 0]
    for s in sorted((s for e in plan["events"] if e.get("enabled", True) for s in e.get("sfx", [])), key=lambda s: s["at"]):
        y, p = toma(s["file"], float(s.get("pitch", 0)))
        v = fuerza(y, 20)[::SR // 100]
        q = np.flatnonzero(v > v.max() * .06)
        de, a = s["at"] + (q[0] * SR / 100 - p) / SR * FPS, s["at"] + (q[-1] * SR / 100 - p) / SR * FPS
        o = v[q[0]:q[-1] + 1] / v.max()
        fila = 0 if de >= libre[0] else 1
        libre[fila] = max(a, de + 5)
        R.append({"de": round(de, 2), "a": round(max(a, de + 3), 2), "nombre": NOMBRES.get(biblioteca()[s["file"]]["clase"], "Sonido"), "nota": "", "fila": fila, "onda": [round(float(x.max()), 3) for x in np.array_split(o, min(60, len(o)))]})
    return R


def _lo_que_pinta(tema, E):
    """Del tema, solo lo que sale en estos eventos: cambiar la letra o el volumen no obliga a repetir lo que no los lleva."""
    T, tipos = {k: v for k, v in tema.items() if k not in ("sonido", "voz_lufs", "nombre")}, {e["type"] for e in E}
    if not tipos & {"text", "card", "compare", "end", "arc"}:
        T.pop("letras")
        T["colores"] = {k: v for k, v in T["colores"].items() if k not in ("texto", "destacado")} if "transition" in tipos else 0
    return T


def _se_ve(x):
    """De un evento, solo lo que se dibuja, escrito siempre igual: el sonido, el motivo o un «1.0» por «1» no obligan a repetir nada."""
    if isinstance(x, dict):
        return {k: _se_ve(v) for k, v in x.items() if k not in ("sfx", "reason", "free") and not (k == "size" and v == 1 or k == "x" and v == 540 and x.get("type") == "text")}
    if isinstance(x, list):
        return [_se_ve(v) for v in x]
    return int(x) if isinstance(x, float) and x.is_integer() else x


def monta(C, salida, rapido=False, tramo=None, manda=False):
    """manda: lo ha dejado así la persona en el editor. Solo se para si no se puede dibujar."""
    C, salida = Path(C), Path(salida)
    A, plan = lee(C / "analysis.json"), lee(C / "edit_plan.json")
    falta = [f for f in ("base.mp4", "mascara.mkv") if not (C / f).exists()]
    if falta:
        raise SystemExit(f"Falta {' y '.join(falta)} en {C}. Borra analysis.json de esa carpeta y vuelve a soltar el vídeo.")
    F = fallos(plan, A, C, manda)
    if F:
        raise SystemExit("El plan tiene fallos:\n" + "\n".join(F))
    tema = tema_de(plan, C)
    W, H = (540, 960) if rapido else (1080, 1920)
    crf, N = (24 if rapido else 15), largo(plan)
    G = C / "trozos"
    G.mkdir(exist_ok=True)
    codigo = hashlib.sha1(b"".join(f.read_bytes() for f in [RAIZ / "motor" / "codifica.py", *(AQUI / f for f in ("montar.py", "escena.py", "textos.py")), *sorted((AQUI / "letras").glob("*.ttf")), *sorted((AQUI / "web").glob("*.*"))])).hexdigest()
    origen = de_donde(plan)
    a, b = tramo or (0, N)
    lista, salidas, T = [], {}, []
    z0 = min([e["scale"] for e in activos(plan, "shot")] or [1])       # el plano más abierto fija la altura de la cara en todos
    for i in range(0, N, TROZO):
        j = min(N, i + TROZO)
        if j <= a or i >= b:
            continue
        T0 = min([i] + [e["start"] for e in activos(plan, "text") if e["start"] < j and e["end"] > i])      # un texto pegado al fondo depende del encuadre con el que empezó
        Tv = min([i] + [e["at"] - 1 for e in activos(plan, "transition") if e["at"] - 1 < i < e["end"]])
        E = [{k: v for k, v in e.items() if k not in ("id", "reason", "sfx")} for e in plan["events"] if e.get("enabled", True) and e["start"] < j + (8 if e["type"] == "transition" else 0) and e["end"] > min(Tv, T0 if e["type"] != "text" else i)]
        def sella(E, *que):
            return hashlib.sha1(json.dumps([codigo, A["sello"], z0, A["version"], _lo_que_pinta(tema, E), *que, i, origen[i:j], [origen[e["at"] - 1] for e in E if e["type"] == "transition"], arco(plan) if any(e["type"] == "arc" for e in E) else 0, _se_ve(E)], sort_keys=True).encode()).hexdigest()[:20]
        f = G / f"{sella(E, W, crf)}.mp4"
        T.append(f)
        if not f.exists():
            salidas[i] = f
            lista += range(i, j)
    t0, graf = time.time(), "-"
    avisa(f"{len(salidas)} de {len(T)} trozos por dibujar")
    if lista:
        graf = dibuja(C, plan, tema, A, lista, W, H, crf, salidas)
        if "Basic Render" in graf or "SwiftShader" in graf:
            avisa("aviso: se ha montado sin la gráfica, por eso ha tardado más")
    mezcla(C, plan, tema, A, C / "_voz.wav")
    l = C / "_lista.txt"
    l.write_text("".join(f"file '{f.as_posix()}'\n" for f in T), encoding="utf-8")
    ini = a // TROZO * TROZO / FPS
    ff("-f", "concat", "-safe", 0, "-i", l, "-ss", f"{ini:.5f}", "-i", C / "_voz.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest" if tramo else "-map_metadata", *([] if tramo else [-1]), "-movflags", "+faststart", salida)
    for f in (l, C / "_voz.wav"):
        f.unlink()
    viejos = sorted(G.glob("*.mp4"), key=lambda f: f.stat().st_mtime)[:-600]
    for f in viejos:
        f.unlink()
    return {"segundos": round(time.time() - t0, 1), "dibujados": len(lista), "grafica": graf}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("carpeta")
    p.add_argument("salida")
    p.add_argument("--rapido", action="store_true")
    p.add_argument("--tramo", nargs=2, type=int)
    o = p.parse_args()
    avisa(json.dumps(monta(o.carpeta, o.salida, o.rapido, o.tramo)))
