"""Efectos de sonido propios (sintetizados, sin licencias de terceros) para Boina Orejeada.
Uso: python3 scripts/sfx-sintetico.py <carpeta_salida>"""
import sys, os, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR = 48000
rng = np.random.default_rng(7)

def pink(n):
    w = rng.standard_normal(n)
    f = np.fft.rfft(w); k = np.arange(len(f)); k[0] = 1
    return np.fft.irfft(f / np.sqrt(k), n)

def sweep_bp(x, f0, f1, f2, q=1.2, blocks=200):
    """Pasabanda que barre f0 -> f1 -> f2 (por bloques con crossfade)."""
    n = len(x); out = np.zeros(n); edges = np.linspace(0, n, blocks + 1).astype(int)
    t = np.linspace(0, 1, blocks)
    fc = np.where(t < 0.6, f0 * (f1 / f0) ** (t / 0.6), f1 * (f2 / f1) ** ((t - 0.6) / 0.4))
    pad = 2048
    for i in range(blocks):
        a, b = edges[i], edges[i + 1]
        lo, hi = fc[i] / (1 + 1 / q), min(fc[i] * (1 + 1 / q), SR / 2 - 100)
        sos = butter(2, [lo, hi], btype="band", fs=SR, output="sos")
        s = max(0, a - pad); seg = sosfilt(sos, x[s:b]); out[a:b] = seg[a - s:]
    return out

def env(n, peak=0.6, a=2.0, r=2.5):
    t = np.linspace(0, 1, n)
    return np.where(t < peak, (t / peak) ** a, ((1 - t) / (1 - peak)) ** r)

def norm(x, db):
    return x / (np.max(np.abs(x)) + 1e-9) * 10 ** (db / 20)

def stereo(x, pan_from=-0.4, pan_to=0.4):
    p = np.linspace(pan_from, pan_to, len(x))
    l = x * np.cos((p + 1) * np.pi / 4); r = x * np.sin((p + 1) * np.pi / 4)
    return np.stack([l, r], 1)

def fade(x, ms_in=5, ms_out=20):
    a, b = int(SR * ms_in / 1000), int(SR * ms_out / 1000)
    x = x.copy(); x[:a] *= np.linspace(0, 1, a)[:, None] if x.ndim > 1 else np.linspace(0, 1, a)
    x[-b:] *= np.linspace(1, 0, b)[:, None] if x.ndim > 1 else np.linspace(1, 0, b)
    return x

def whoosh(dur, f0, f1, f2, peak=0.6, db=-6, pan=(-0.5, 0.5)):
    n = int(SR * dur); x = sweep_bp(pink(n), f0, f1, f2) * env(n, peak)
    return fade(stereo(norm(x, db), *pan))

def hit(dur=1.3, f0=62, f1=40, db=-5):
    n = int(SR * dur); t = np.arange(n) / SR
    fr = f1 + (f0 - f1) * np.exp(-t * 6); ph = 2 * np.pi * np.cumsum(fr) / SR
    body = np.sin(ph) * np.exp(-t * 3.2)
    click = sosfilt(butter(2, 900, fs=SR, output="sos"), pink(n)) * np.exp(-t * 60) * 0.5
    x = norm(body + click, db); return fade(np.stack([x, x], 1), 2, 80)

def riser(dur=1.3, db=-8):
    n = int(SR * dur); t = np.arange(n) / SR
    noise = sweep_bp(pink(n), 250, 2500, 4000, q=2.5) * (t / dur) ** 2.2
    fr = 180 * (5 ** (t / dur)); tone = np.sin(2 * np.pi * np.cumsum(fr) / SR) * (t / dur) ** 3 * 0.25
    x = norm(noise + tone, db); return fade(stereo(x, -0.2, 0.2), 20, 25)

def tick(db=-14):
    n = int(SR * 0.09); t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 1350 * t) + 0.4 * np.sin(2 * np.pi * 2900 * t)) * np.exp(-t * 70)
    x = norm(x, db); return fade(np.stack([x, x], 1), 1, 10)

def cola(dur=2.0, db=-10):
    n = int(SR * dur); t = np.arange(n) / SR
    sw = sweep_bp(pink(n), 2500, 700, 250, q=1.0) * env(n, 0.15, 1.5, 1.6)
    low = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 2.0) * 0.6
    x = norm(sw + low, db); return fade(stereo(x, 0.3, -0.3), 10, 300)

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
fx = {
    "whoosh-suave": whoosh(0.7, 350, 2600, 700, db=-7),
    "whoosh-suave-2": whoosh(0.65, 300, 2200, 600, db=-7, pan=(0.5, -0.5)),
    "whoosh-grave": whoosh(0.9, 120, 900, 220, peak=0.55, db=-6, pan=(-0.2, 0.2)),
    "swish-mate": whoosh(0.4, 1200, 6000, 2500, peak=0.45, db=-9, pan=(-0.3, 0.5)),
    "golpe-grave": hit(),
    "riser": riser(),
    "tick": tick(),
    "cola-cierre": cola(),
}
for k, v in fx.items():
    wavfile.write(f"{out}/{k}.wav", SR, (v * 32767).astype(np.int16))
    print(k, round(len(v) / SR, 2), "s")
