"""Monta un vídeo corto de verdad con la app instalada. Uso: probar.py carpeta_de_la_app [puerto]"""
import json, os, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path

APP, PUERTO = Path(sys.argv[1]), int(sys.argv[2]) if sys.argv[2:] and sys.argv[2].isdigit() else 8855
MAC, S = sys.platform == "darwin", Path.cwd()
sys.dont_write_bytecode = True
sys.path.insert(0, str(APP / "motor"))
from codifica import FF, FFPROBE, h264  # noqa: E402

FRASE = "Hoy te cuento tres trucos para grabar mejor. Primero, busca una buena luz. Segundo, habla despacio. En París está la Torre Eiffel."
voz, clip = S / ("prueba-voz.aiff" if MAC else "prueba-voz.wav"), S / "prueba-clip.mp4"
if MAC:
    subprocess.run(["say", "-o", str(voz), FRASE], check=True)
else:
    subprocess.run(["powershell", "-NoProfile", "-Command", f"Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.SetOutputToWaveFile('{voz}'); $s.Speak('{FRASE}'); $s.Dispose()"], check=True)
subprocess.run([FF, "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=720x1280:r=30", "-i", str(voz), "-shortest", "-t", "9", *h264(20), "-c:a", "aac", str(clip)], check=True)
casa = Path(tempfile.mkdtemp())
CANDADO = (APP / "app/licencia.py").is_file()
if CANDADO:                          # con una firma inventada, solo en los ordenadores de prueba de GitHub
    if not os.environ.get("GITHUB_ACTIONS"):
        sys.exit("Esta prueba cambia la firma de la app: úsala solo con una copia y GITHUB_ACTIONS=1.")
    sys.path.insert(0, str(APP / "app"))
    import firma, licencia
    SECRETA = os.urandom(32)
    sitio = json.loads((APP / "app/sitio.json").read_text(encoding="utf-8"))
    (APP / "app/sitio.json").write_text(json.dumps({**sitio, "clave": firma.publica(SECRETA).hex()}), encoding="utf-8")
reg = open(S / "prueba-registro.txt", "w", encoding="utf-8")
P = subprocess.Popen([sys.executable, "-X", "utf8", str(APP / "app/servidor.py"), "--sin-abrir", "--puerto", str(PUERTO)], env={**os.environ, "MONTADOR_CASA": str(casa), "PYTHONDONTWRITEBYTECODE": "1"}, stdout=reg, stderr=reg)
B = f"http://127.0.0.1:{PUERTO}"


def pide(m, r, d=None):
    d = d if isinstance(d, bytes) or m == "GET" else json.dumps(d or {}).encode()
    k = (casa / "clave.txt").read_text().strip()
    return urllib.request.urlopen(urllib.request.Request(B + r, d, {"X-Montador": "1", "Cookie": "clave=" + k}, method=m), timeout=120).read()


api = lambda *a: json.loads(pide(*a))
datos = lambda f: subprocess.run([FFPROBE, "-v", "error", "-show_entries", "stream=codec_name,width,height,nb_frames,color_space", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout


def modo(tipo, archivo, **r):
    """Vídeo con preguntas o podcast: escuchar, abrir el editor, cambiar un texto, quitar una frase y descargar."""
    t = time.time()
    i = api("POST", "/api/p", {"tipo": tipo})["id"]
    p = api("PUT", f"/api/p/{i}/clip?nombre={archivo.name}", archivo.read_bytes())
    espera = lambda listo: [time.sleep(1) for _ in iter(lambda: not listo(api("GET", f"/api/p/{i}")) and time.time() - t < 900, False)]
    espera(lambda p: all(c["estado"] not in ("espera", "oyendo") for c in p["clips"]))
    r = {**p["respuestas"], **r}
    api("POST", f"/api/p/{i}/montar", {"respuestas": r})
    espera(lambda p: p["estado"] != "montando")
    e = api("GET", f"/api/p/{i}/editor")
    L = e["plan"]
    print(tipo, round(time.time() - t), "s:", len(L["subs"]), "textos,", len(L["fotos"]), "imágenes,", len(e["base"]["frases"]), "frases:", " / ".join(f["p"] for f in e["base"]["frases"]), flush=True)
    if L["subs"]:
        L["subs"][0].update(z=1.3, y=.3, mano=1)
    if len(e["base"]["frases"]) > 1:
        L["fuera"] = [len(e["base"]["frases"]) - 1]
    api("POST", f"/api/p/{i}", {"respuestas": e["p"]["respuestas"], "plan": L})
    api("POST", f"/api/p/{i}/final")
    espera(lambda p: p["estado"] != "montando")
    p = api("GET", f"/api/p/{i}")
    print(tipo, p["estado"], p["error"], round(time.time() - t), "s", flush=True)
    if p["estado"] != "hecho" or p["pendiente"]:
        sys.exit(1)
    f = S / f"prueba-{tipo}.mp4"
    f.write_bytes(pide("GET", f"/video/{i}.mp4"))
    print(datos(f), flush=True)


try:
    for _ in range(120):
        try:
            api("GET", "/api/ocupado")
            break
        except OSError:
            time.sleep(.5)
    if CANDADO:
        try:
            api("GET", "/api/inicio")
            sys.exit("Se puede usar sin clave.")
        except urllib.error.HTTPError as e:
            print("sin clave:", e.code)
        api("POST", "/api/activar", {"clave": licencia.crea(SECRETA, licencia.codigo())})
        api("GET", "/api/inicio")
        print("con clave: activada", flush=True)
    modo("video", clip, titulo="Prueba", idioma="es")
    wav = S / "prueba-audio.wav"
    subprocess.run([FF, "-v", "error", "-y", "-i", str(voz), str(wav)], check=True)
    modo("podcast", wav, titulo="Prueba", idioma="es", auto=True)
    if "--sin-estudio" in sys.argv:
        sys.exit(0)
    i = api("PUT", "/api/e?nombre=prueba.mp4", clip.read_bytes())["id"]
    t, paso = time.time(), None
    api("POST", f"/api/e/{i}/montar", {"opciones": {"musica": "alegre", "idioma": "es"}})
    while (p := api("GET", f"/api/e/{i}"))["estado"] == "trabajando" and time.time() - t < 3600:
        if p["paso"] != paso:
            paso = p["paso"]
            print(round(time.time() - t), paso, flush=True)
        time.sleep(2)
    print(p["estado"], p["error"], round(time.time() - t), "s", flush=True)
    if p["estado"] != "hecho":
        sys.exit(1)
    f = S / "prueba-final.mp4"
    f.write_bytes(pide("GET", f"/e/{i}/video.mp4"))
    print(datos(f))
finally:
    P.terminate()
    reg.close()
    print((S / "prueba-registro.txt").read_text(encoding="utf-8", errors="replace")[-6000:])
