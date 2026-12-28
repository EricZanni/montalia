"""Lo que se abre con el icono en Mac: pone la app al día, arranca el servidor y enseña la interfaz en su ventana.
Se apaga sola un par de minutos después de cerrarla; si hay un vídeo montándose o alguien la usa desde el móvil, espera.
Uso: ventana_mac.py [--suelta] [--aldia]     (--suelta: vuelve enseguida y sigue por su cuenta)"""
import hashlib, json, os, socket, subprocess, sys, time, urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CASA = Path.home() / ".montador-app"
DATOS = Path(os.environ.get("MONTADOR_CASA") or CASA / "datos")
PUERTO = int(os.environ.get("MONTADOR_PUERTO") or 8797)
NOMBRE = "Montalia"
REGISTRO = CASA / "registro.txt"
SIN_NADIE = 150          # segundos sin señales de la ventana: en segundo plano el navegador solo avisa una vez por minuto
PIEZAS = ("piezas-mac.txt", "piezas-mac-estudio.txt", "piezas-mac-ffmpeg.txt", "instala.py", "mac.sh")


def abierto():
    with socket.socket() as s:
        s.settimeout(.4)
        return s.connect_ex(("127.0.0.1", PUERTO)) == 0


def navegador():
    for n in ("Google Chrome", "Microsoft Edge"):
        for d in (Path("/Applications"), Path.home() / "Applications"):
            f = d / f"{n}.app/Contents/MacOS/{n}"
            if f.exists():
                return f


def ensena():
    u = f"http://localhost:{PUERTO}/?k={(DATOS / 'clave.txt').read_text(encoding='utf-8').strip()}"
    n = navegador()
    if not n:                        # sin Chrome ni Edge, en el navegador de siempre
        return subprocess.run(["open", u])
    subprocess.Popen([str(n), f"--app={u}", f"--user-data-dir={CASA / 'ventana'}", "--window-size=1440,900", "--no-first-run", "--no-default-browser-check", "--disable-background-mode", "--disable-extensions", "--disable-sync", "--use-mock-keychain"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


def pregunta():
    """(si está trabajando, segundos desde la última señal de la ventana)"""
    k = (DATOS / "clave.txt").read_text(encoding="utf-8").strip()
    with urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{PUERTO}/api/ocupado", headers={"Cookie": f"clave={k}"}), timeout=5) as r:
        d = json.load(r)
    return d["ocupado"], d["vista"]


def version():
    """La cuenta de las piezas que pide esta versión. mac.sh la guarda al acabar de instalar."""
    return "-".join(hashlib.sha256((AQUI / f).read_bytes()).hexdigest()[:12] for f in PIEZAS)


def al_dia():
    f = CASA / "instalado.txt"
    return f.exists() and f.read_text(encoding="ascii", errors="replace").split()[:1] == [version()]


def dice(orden, *t):
    subprocess.run(["osascript", "-e", f"on run a\n{orden}\nend run", *t], capture_output=True)


def avisa(t):
    dice(f'display dialog (item 1 of a) with title "{NOMBRE}" buttons {{"Vale"}} default button 1 with icon caution', t)


def main():
    if abierto():
        return ensena()
    if "--aldia" not in sys.argv:
        import actualiza
        try:
            if actualiza.busca():
                dice(f'display notification (item 1 of a) with title "{NOMBRE}"', "Se ha actualizado")
                return os.execv(sys.executable, [sys.executable, "-X", "utf8", str(AQUI / "ventana_mac.py"), "--aldia"])
        except (Exception, SystemExit) as e:
            print(f"No se ha podido actualizar ({e}). Se abre la versión que tenías.")
    if not al_dia():
        f = CASA / "Instalar Montalia.command"          # lo hace la Terminal, para que se vea por dónde va
        f.write_text(f'#!/bin/bash\nexec bash "{AQUI / "mac.sh"}"\n', encoding="utf-8")
        f.chmod(0o755)
        return subprocess.run(["open", str(f)])
    dice(f'display notification (item 1 of a) with title "{NOMBRE}"', "Abriendo. La primera vez puede tardar un poco.")
    with open(REGISTRO, "w", encoding="utf-8") as r:
        P = subprocess.Popen([sys.executable, "-X", "utf8", str(AQUI / "servidor.py"), "--sin-abrir", "--puerto", str(PUERTO)], stdout=r, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    for _ in range(240):
        if abierto():
            break
        if P.poll() is not None:
            return avisa("La app no ha podido abrirse.\n\n" + REGISTRO.read_text(encoding="utf-8", errors="replace")[-700:])
        time.sleep(.25)
    else:
        P.terminate()
        return avisa("La app tarda demasiado en abrirse. Prueba otra vez.")
    ensena()
    mal = 0
    while P.poll() is None:
        time.sleep(5)
        try:
            ocupado, vista = pregunta()
            mal = 0
        except (OSError, ValueError, KeyError):
            ocupado, vista, mal = True, 0, mal + 1
        if mal > 24 or not ocupado and vista > SIN_NADIE:
            P.terminate()
            P.wait()


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    if "--version" in sys.argv:
        print(version())
    elif "--suelta" in sys.argv:         # el icono tiene que quedar libre: si no, un segundo clic no haría nada
        CASA.mkdir(exist_ok=True)
        with open(CASA / "ventana.txt", "w", encoding="utf-8") as r:
            subprocess.Popen([sys.executable, "-X", "utf8", str(AQUI / "ventana_mac.py")], stdout=r, stderr=r, stdin=subprocess.DEVNULL, start_new_session=True)
    else:
        try:
            main()
        except Exception as e:
            avisa(f"La app no ha podido abrirse.\n\n{e!r}")
