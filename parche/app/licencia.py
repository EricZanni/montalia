"""La clave de cada ordenador. No usa internet: el autor firma el código de este ordenador y aquí se comprueba la firma.
Uso: licencia.py  (sale con error si falta la clave)"""
import base64, hashlib, json, os, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import firma  # noqa: E402

DATOS = Path(os.environ.get("MONTADOR_CASA") or Path.home() / ".montador-app" / "datos")
LETRAS = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"      # sin 0, 1, I ni O, que se confunden al copiar


def _aparato():
    """El identificador que Windows o macOS dan a este ordenador. No sale de aquí: solo se usa para hacer el código."""
    if os.name == "nt":
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography", 0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as k:
            return winreg.QueryValueEx(k, "MachineGuid")[0]
    t = subprocess.run(["/usr/sbin/ioreg", "-rd1", "-c", "IOPlatformExpertDevice"], capture_output=True, text=True, timeout=20).stdout
    return re.search(r'"IOPlatformUUID" = "([^"]+)"', t)[1]


def _control(c):
    return LETRAS[hashlib.sha256(b"control:" + c.encode()).digest()[0] % 32]


def codigo():
    n = int.from_bytes(hashlib.sha256(b"montalia:" + _aparato().strip().lower().encode()).digest()[:10], "big")
    c = "".join(LETRAS[n >> 5 * i & 31] for i in range(15))
    c += _control(c)
    return "-".join(c[i:i + 4] for i in range(0, 16, 4))


def lee_codigo(t):
    """El código bien escrito, o None. La última letra avisa si se ha copiado mal."""
    c = re.sub(r"[^A-Z0-9]", "", t.upper())
    return "-".join(c[i:i + 4] for i in range(0, 16, 4)) if len(c) == 16 and set(c) <= set(LETRAS) and _control(c[:15]) == c[15] else None


def _mensaje(c):
    return b"montalia-clave-1:" + c.encode()


def crea(secreta, c):
    """La clave para el ordenador que tiene ese código. Solo puede hacerla el autor."""
    return "MONTALIA" + base64.b32encode(firma.firma(secreta, _mensaje(c))).decode().rstrip("=")


def vale(clave, c, publica=None):
    m = re.search(r"MONTALIA([A-Z2-7]{103})$", re.sub(r"[^A-Z0-9]", "", clave.upper()))
    if not m:
        return False
    publica = publica or json.loads((Path(__file__).resolve().parent / "sitio.json").read_text(encoding="utf-8"))["clave"]
    return firma.vale(bytes.fromhex(publica), _mensaje(c), base64.b32decode(m[1] + "="))


def activa():
    try:
        return vale((DATOS / "licencia.txt").read_text(encoding="ascii"), codigo())
    except (OSError, ValueError):
        return False


def guarda(clave):
    DATOS.mkdir(parents=True, exist_ok=True)
    (DATOS / "licencia.txt").write_text(re.sub(r"[^A-Z0-9]", "", clave.upper()), encoding="ascii")


if __name__ == "__main__":
    if not activa():
        sys.exit("Falta la clave. Abre Montalia y escríbela.")
