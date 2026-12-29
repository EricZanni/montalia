"""Quita el ruido de fondo de una voz con DeepFilterNet3 (motor/voz). Todo pasa dentro del ordenador.
Uso como programa: limpia.py entrada.wav salida.wav [fuerza de 0 a 1]"""
import functools
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

SR, V, S, BANDAS, BAJAS = 48000, 960, 480, 32, 96
MODELO = Path(__file__).resolve().parent / "voz"
_n = np.arange(V) + .5
VENTANA = np.sin(np.pi / 2 * np.sin(np.pi * _n / V) ** 2).astype(np.float32)


@functools.lru_cache(1)
def _anchos():
    """Cuántas frecuencias junta cada banda, repartidas como oye el oído."""
    a = lambda f: 9.265 * np.log(1 + f / (24.7 * 9.265))
    b = lambda e: 24.7 * 9.265 * (np.exp(e / 9.265) - 1)
    R, antes, debe = [], 0, 0
    for i in range(1, BANDAS + 1):
        f = int(np.floor(b(a(SR / 2) * i / BANDAS) / (SR / V) + .5))
        n = f - antes - debe
        debe = max(0, 2 - n)
        R.append(max(2, n))
        antes = f
    R[-1] += 1
    R[-1] -= max(0, sum(R) - (V // 2 + 1))
    return np.array(R)


@functools.lru_cache(1)
def _redes():
    import onnxruntime as o
    q = o.SessionOptions()
    q.log_severity_level, q.intra_op_num_threads = 3, 6
    return [o.InferenceSession(str(MODELO / f"{n}.onnx"), q, providers=["CPUExecutionProvider"]) for n in ("enc", "erb_dec", "df_dec")]


def _sigue(x, estado, a=.99):
    """Media que avanza con el sonido."""
    R = np.empty_like(x)
    for i, v in enumerate(x):
        estado = v * (1 - a) + estado * a
        R[i] = estado
    return R


def limpia(x, fuerza=.97):
    """x: una pista a 48 kHz. Devuelve la voz sin ruido, igual de larga y sin retraso.
    Va de minuto en minuto, cada uno con 4 segundos de carrerilla: así un audio largo no llena la memoria."""
    x = np.asarray(x, np.float32)
    R, M, C, U = np.zeros_like(x), SR * 60, SR * 4, SR // 50
    P = [(max(0, a - C), a, min(len(x), a + M + U)) for a in range(0, len(x), M)]
    with ThreadPoolExecutor(3) as hilos:        # tres minutos a la vez: el resultado es el mismo
        L = list(hilos.map(lambda t: _trozo(x[t[0]:t[2]])[t[1] - t[0]:], P))
    for (p, a, b), y in zip(P, L):
        n = len(y)
        if a:                               # se empalma con lo anterior en 20 ms
            y[:U] *= np.linspace(0, 1, U, dtype=np.float32)[:n]
        if b < len(x):
            y[-U:] *= np.linspace(1, 0, U, dtype=np.float32)
        R[a:b] += y
    return R * fuerza + x * (1 - fuerza)


def _trozo(x):
    n = len(x)
    y = np.pad(x, (S, S + (-n) % S + S))
    T = (len(y) - V) // S + 1
    X = np.fft.rfft(np.lib.stride_tricks.sliding_window_view(y, V)[::S][:T] * VENTANA, axis=1).astype(np.complex64) / V
    an = _anchos()
    ini = np.concatenate([[0], np.cumsum(an)[:-1]])
    erb = 10 * np.log10(np.add.reduceat(np.abs(X) ** 2, ini, 1) / an + 1e-10)
    erb = ((erb - _sigue(erb, np.linspace(-60, -90, BANDAS))) / 40).astype(np.float32)
    B = X[:, :BAJAS]
    B = B / np.sqrt(_sigue(np.abs(B), np.linspace(1e-3, 1e-4, BAJAS)))
    # la red mira dos pasos por delante
    erb, B = (np.concatenate([q[2:], np.zeros((2, q.shape[1]), q.dtype)]) for q in (erb, B))
    enc, dec, fino = _redes()
    e0, e1, e2, e3, emb, c0, _ = enc.run(None, {"feat_erb": erb[None, None], "feat_spec": np.stack([B.real, B.imag])[None].astype(np.float32)})
    m = dec.run(None, {"emb": emb, "e3": e3, "e2": e2, "e1": e1, "e0": e0})[0][0, 0]
    c = fino.run(None, {"emb": emb, "c0": c0})[0].reshape(T, BAJAS, 5, 2)
    # arriba, cuánto se deja pasar de cada banda; abajo, donde está la voz, un filtro que mira cinco pasos
    Y = X * np.repeat(m, an, 1)
    Z = np.pad(X[:, :BAJAS], ((2, 2), (0, 0)))
    Y[:, :BAJAS] = sum(Z[i:T + i] * (c[:, :, i, 0] + 1j * c[:, :, i, 1]) for i in range(5))
    F = np.fft.irfft(Y * V, V, axis=1).astype(np.float32) * VENTANA
    R = np.zeros(T * S + S, np.float32)
    for q in (0, 1):                        # la mitad de cada ventana se suma con la siguiente
        R[q * S:q * S + T * S] += F[:, q * S:q * S + S].reshape(-1)
    return R[S:S + n]


# lo que va después: quita el retumbe, aclara el pecho, acerca la voz y suaviza las eses
ECUALIZA = "highpass=f=80,equalizer=f=260:t=q:w=1:g=-2.5"
PRESENCIA = "equalizer=f=3400:t=q:w=.9:g=3,treble=g=2:f=9000,deesser=i=0.25:m=0.5:f=0.5"


def limpia_crudo(f):
    """Limpia un archivo crudo de 16 bits y dos canales, sin moverlo de sitio."""
    m = np.memmap(f, np.int16, "r+").reshape(-1, 2)
    for a in range(0, len(m), SR * 600):    # de diez en diez minutos
        p, b = max(0, a - SR * 4), min(len(m), a + SR * 600)
        x = np.asarray(m[p:b], np.float32).mean(1) / 32768
        if a:
            x[:len(antes)] = antes          # la carrerilla, del original: lo de antes ya está limpio
        antes = x[-SR * 4:].copy()
        m[a:b] = (np.clip(limpia(x)[a - p:], -1, 1) * 32767).astype(np.int16)[:, None]
    m.flush()


if __name__ == "__main__":
    import subprocess, sys, wave
    from codifica import FF
    r = subprocess.run([FF, "-v", "error", "-nostdin", "-i", sys.argv[1], "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    x = np.frombuffer(r.stdout, np.float32)
    k = float(sys.argv[3]) if len(sys.argv) > 3 else 1.
    y = limpia(x) * k + x * (1 - k) if len(x) else x
    with wave.open(sys.argv[2], "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
