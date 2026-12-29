"""soundkit: original sound effects, instruments and a mixer in plain numpy. No samples, so nothing to license.

    from soundkit import *
    m = Mix(12.0)
    m.add("sfx", pluck(146.8), 1.0, db=-8, pan=-.3, send=.25)     # t is when the sound is HEARD (see `at=`)
    m.add("sfx", whoosh(.6), 2.0, at="peak")                      # line up its loudest moment, not its start
    m.lowpass("music", [(0, 18000), (4, 400), (6, 18000)])        # tuck music under a quiet moment
    m.gain("music", [(3.9, 0), (4, -60)]); m.silence(3.75, 4.0)   # real silence, tails included
    m.duck("music", [4.0, 4.5], db=-6)
    m.write("sound.wav", lufs=-14)
"""
import re, shutil, subprocess, wave
import numpy as np

SR = 48000
_r = np.random.default_rng(7)
def tt(d): return np.arange(int(SR * d)) / SR
def norm(x): return x / (np.abs(x).max() + 1e-9)
def noise(d): return _r.standard_normal(int(SR * d))
def note(n):
    """'D4' -> Hz"""
    k = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[n[0]] + n.count("#") - n[1:].count("b")
    return 440 * 2 ** ((k - 9) / 12 + int(n[-1]) - 4)
def fade(x, a=.003, r=.01):
    n = len(x); e = np.minimum(1, np.arange(n) / max(1, a * SR)) * np.minimum(1, (n - np.arange(n)) / max(1, r * SR)); return x * e
def band(x, lo=0, hi=24000, order=4):
    """static filter with smooth skirts"""
    X = np.fft.rfft(x, len(x) + 4096); f = np.fft.rfftfreq(len(x) + 4096, 1 / SR) + 1e-6
    g = 1 / np.sqrt(1 + (f / hi) ** (2 * order)) * (1 / np.sqrt(1 + (lo / f) ** (2 * order)) if lo else 1)
    return np.fft.irfft(X * g)[:len(x)]
def sweep(x, lo, hi, order=3):
    """time-varying band filter; lo and hi are arrays (any length) read across the sound"""
    n, h = 1024, 256; w = np.sqrt(np.hanning(n + 1)[:-1]); p = np.concatenate([np.zeros(n), x, np.zeros(n)]); k = (len(p) - n) // h
    F = np.fft.rfft(p[np.arange(n)[None] + h * np.arange(k)[:, None]] * w, axis=1); f = np.fft.rfftfreq(n, 1 / SR)[None] + 1
    q = lambda a: np.interp(np.linspace(0, 1, k), np.linspace(0, 1, len(np.atleast_1d(a))), np.atleast_1d(a))[:, None]
    F *= 1 / np.sqrt(1 + (f / q(hi)) ** (2 * order)) / np.sqrt(1 + (q(lo) / f) ** (2 * order))
    y = np.zeros(len(p)); fr = np.fft.irfft(F, axis=1) * w
    for i in range(k): y[i * h:i * h + n] += fr[i]
    return y[n:n + len(x)] / 2
def glide(f, d):
    """sine phase for a frequency curve (list of Hz spread over d)"""
    t = tt(d); return 2 * np.pi * np.cumsum(np.interp(t / d, np.linspace(0, 1, len(f)), f)) / SR

# ---- struck and plucked: these carry melody, so tune them to the music ----
def pluck(f, d=1.6, bright=.6, damp=.996):
    """plucked string (Karplus-Strong). bright 0..1, lower damp = shorter"""
    P = max(2, int(SR / f)); n = int(SR * d * f * P / SR) + 2 * P; b = np.random.default_rng(int(f * 10)).uniform(-1, 1, P)
    for _ in range(int((1 - bright) * 12)): b = .5 * (b + np.roll(b, 1))
    out = [b - b.mean()]
    while len(out) * P < n: c = out[-1]; out.append(damp * .5 * (c + np.concatenate([[c[-1]], c[:-1]])))
    y = np.concatenate(out); y = np.interp(np.arange(int(SR * d)) * (f * P / SR), np.arange(len(y)), y); return norm(fade(y, .0008, .05))
def marimba(f, d=.7):
    t = tt(d); y = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + .35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 22) + .12 * np.sin(2 * np.pi * f * 9.5 * t) * np.exp(-t * 60)
    return norm(fade(y + .25 * band(noise(d), 900, 5000) * np.exp(-t * 180), .001))
def bell(f, d=2.2):
    t = tt(d); return norm(fade(sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in [(1, 1, 2), (2.76, .5, 3.5), (5.4, .28, 6), (8.9, .14, 10)]), .002, .1))
def bass(f, d=.4):
    t = tt(d); y = np.tanh(2.2 * (np.sin(2 * np.pi * f * t) + .45 * np.sin(4 * np.pi * f * t) + .2 * np.sin(6 * np.pi * f * t))) * np.exp(-t * 5); return norm(fade(y, .004, .04))
def pad(freqs, d, cutoff=2200):
    t = tt(d); y = [sum(((t * f * (1 + dt) + p) % 1 * 2 - 1) for f in freqs for dt, p in [(-.0028 + s * .001, .1 + s), (.0031 - s * .0008, .57 - s * .2)]) for s in (0, .5)]
    return np.stack([norm(fade(band(v, 90, cutoff, 2), min(.4, d / 4), min(.6, d / 3))) for v in y], 1)
def vox(f, d=.9, vowel="a"):
    """a sung vowel. f: list of Hz to glide through"""
    t = tt(d); fr = np.interp(t / d, np.linspace(0, 1, len(f)), f) * (1 + .012 * np.sin(2 * np.pi * 5.6 * t) * np.clip(t * 4 - .6, 0, 1)); ph = np.cumsum(fr) / SR; y = np.zeros(len(t))
    F = {"a": [(800, 90, 1), (1150, 110, .6), (2900, 160, .28), (3900, 220, .12)], "o": [(450, 80, 1), (800, 100, .45), (2830, 160, .1)], "u": [(325, 70, 1), (700, 90, .25), (2700, 160, .06)]}[vowel]
    for h in range(1, 32):
        a = sum(g / (1 + ((fr * h - c) / b) ** 2) for c, b, g in F); y += a * np.sin(2 * np.pi * h * ph + h * h * .3)
    return norm(fade(y + .012 * band(noise(d), 2500, 9000), .05, .12))

# ---- impacts ----
def sub_hit(d=1.4, f0=130, f1=42):
    t = tt(d); return norm(fade(np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * 22)) / SR)) * np.exp(-t * 3), .001, .1))
def impact(d=1.6):
    """layered: sub for weight, knock for body, crack for attack, air for size"""
    t = tt(d); return norm(sub_hit(d) + .7 * band(noise(d), 90, 500) * np.exp(-t * 16) + .5 * band(noise(d), 1500, 9000) * np.exp(-t * 45) + .14 * band(noise(d), 3000, 14000) * np.exp(-t * 5))
def thud(d=.28, f=95): t = tt(d); return norm(fade(np.sin(2 * np.pi * np.cumsum(f + 90 * np.exp(-t * 50)) / SR) * np.exp(-t * 17) + .5 * band(noise(d), 150, 1400) * np.exp(-t * 60), .001))
def tap(f=900, d=.09): t = tt(d); return norm(fade(np.sin(2 * np.pi * f * t) * np.exp(-t * 70) + .7 * band(noise(d), f, f * 6) * np.exp(-t * 160), .0005))
def click(d=.05): t = tt(d); y = band(noise(d), 1800, 12000) * np.exp(-t * 500); k = int(.018 * SR); y[k:] += .6 * (band(noise(d), 1200, 8000) * np.exp(-t * 600))[:-k]; return norm(y)
def key(i=0): d = .06; t = tt(d); r = np.random.default_rng(i).random(); return norm(band(noise(d), 700 + 500 * r, 7000) * np.exp(-t * (190 + 90 * r)) + .5 * np.sin(2 * np.pi * (190 + 70 * r) * t) * np.exp(-t * 85))
def pop(f=600, d=.11): t = tt(d); return norm(fade(np.sin(glide([f, f * 1.9], d)) * np.exp(-t * 30), .002))

# ---- drums ----
def kick(d=.32): t = tt(d); return norm(fade(np.sin(2 * np.pi * np.cumsum(48 + 130 * np.exp(-t * 38)) / SR) * np.exp(-t * 9) + .22 * band(noise(d), 1500, 7000) * np.exp(-t * 220), .0005))
def snap(d=.2): t = tt(d); e = sum(np.exp(-np.maximum(0, t - o) * 190) * (t >= o) for o in (0, .009, .019)) + .5 * np.exp(-t * 28); return norm(band(noise(d), 1100, 6500) * e)
def shaker(d=.09): t = tt(d); return norm(band(noise(d), 5200, 15000) * np.minimum(1, t / .018) * np.exp(-np.maximum(0, t - .018) * 60))

# ---- movement: give these the same length and shape as the move on screen ----
def whoosh(d=.6, peak=.6, lo=250, hi=5200, body=.5):
    p = np.linspace(0, 1, int(SR * d)); s = np.where(p < peak, (p / peak) ** 2.4, ((1 - p) / (1 - peak)) ** 1.7); q = np.interp(np.linspace(0, 1, 60), p, s)
    return norm(sweep(noise(d), lo * (.4 + q), lo * 2 + (hi - lo * 2) * q ** 1.3) * s + body * sweep(noise(d), 60 + 0 * q, 160 + 500 * q) * s)
def riser(d=1.5, f0=150, f1=900):
    t = tt(d); p = t / d; return norm(sweep(noise(d), 200 + 2500 * np.linspace(0, 1, 40) ** 2, 900 + 11000 * np.linspace(0, 1, 40) ** 2) * p ** 2.4 * .8 + .5 * np.sin(glide(list(f0 * (f1 / f0) ** np.linspace(0, 1, 30)), d)) * p ** 2)
def creak(d=1.7, f0=70, f1=210, seed=3):
    """rope or wood under rising tension: stick-slip grains that speed up"""
    r = np.random.default_rng(seed); y = np.zeros(int(SR * (d + .1))); t = 0
    while t < d:
        p = t / d; g = tt(.05); f = (420 + 900 * p) * (1 + .18 * r.standard_normal()); gr = sum(a * np.sin(2 * np.pi * f * m * g) for m, a in [(1, 1), (2.3, .5), (3.9, .35)]) * np.exp(-g * (90 + 60 * r.random())); i = int(t * SR); y[i:i + len(g)] += gr * (.25 + .75 * p) * (.6 + .4 * r.random()); t += 1 / (f0 * (f1 / f0) ** p) * (3.2 - 2.2 * p) * (.7 + .6 * r.random())
    return norm(y[:int(SR * d)])
def reverse(x): return x[::-1].copy()


def forest_ir(d, side):
    r = np.random.default_rng(90 + side); n = int(d * SR); ir = np.zeros(n)
    for lo, hi, count, cut in ((.011, .06, 14, 9000), (.05, .18, 60, 5200), (.15, .45, 170, 2900), (.4, d, 420, 1500)):
        x = np.zeros(n); at = (r.uniform(lo, min(hi, d * .98), count) * SR).astype(int); np.add.at(x, at, r.choice([-1, 1], count) * r.uniform(.3, 1, count) * np.exp(-3.4 * at / SR / d) * (14 / count) ** .5); ir += band(x, 160, cut, 2)
    return ir


class Mix:
    def __init__(s, dur, tail=0): s.n = int(SR * dur); s.dur = dur; s.bus = {}; s.send = np.zeros((s.n, 2)); s.mutes = []; s.log = []; s.sends = {}
    def _b(s, b): return s.bus.setdefault(b, np.zeros((s.n, 2)))
    def add(s, bus, x, t, db=-6., pan=0., send=0., at="start", name=None):
        """at='start' | 'peak' | 'end' | 'attack': which moment of the sound lands on t. pan may be a list to travel."""
        if at == "peak": e = np.abs(x if x.ndim == 1 else x.mean(1)); w = SR // 100; t -= np.convolve(e, np.ones(w) / w, "same").argmax() / SR
        if at == "end": t -= len(x) / SR
        if at == "attack": t -= getattr(x, "attack", 0.)              # recorded clips from soundlib know where their hit is
        x = np.asarray(x)
        if x.ndim == 1: p = np.interp(np.linspace(0, 1, len(x)), np.linspace(0, 1, len(np.atleast_1d(pan))), np.atleast_1d(pan)); x = np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * 1.414
        i = round(t * SR); a = max(0, -i); x = x[a:]; i = max(0, i); x = x[:max(0, s.n - i)] * 10 ** (db / 20)
        s._b(bus)[i:i + len(x)] += x; s.sends.setdefault(bus, np.zeros((s.n, 2)))[i:i + len(x)] += x * send
        if name: s.log.append(dict(t=round(t, 3), name=name))
    def _curve(s, pts): return np.interp(np.arange(s.n) / SR, [p[0] for p in pts], [p[1] for p in pts])
    def gain(s, bus, pts): g = 10 ** (s._curve(pts) / 20)[:, None]; s._b(bus)[:] *= g; s.sends[bus] *= g
    def lowpass(s, bus, pts):
        c = np.exp(np.interp(np.linspace(0, s.dur, 2400), [p[0] for p in pts], np.log([p[1] for p in pts]))); b = s._b(bus)
        for k in (0, 1): b[:, k] = sweep(b[:, k], 1, c)
    def duck(s, bus, times, db=-6, rel=.22):
        t = np.arange(s.n) / SR; g = np.zeros(s.n)
        for h in times: d = t - h; g = np.minimum(g, np.where(d >= 0, db * np.exp(-d / rel * 1.6), np.where(d > -.01, db * (1 + d / .01), 0)))
        g = 10 ** (g / 20)[:, None]; s._b(bus)[:] *= g
    def tape_stop(s, bus, t, d=.35):
        """slow the bus to a halt, ending at t; everything after is untouched"""
        b = s._b(bus); i0, i1 = int((t - d) * SR), int(t * SR); n = i1 - i0; p = np.arange(n) / n; pos = i0 + np.cumsum((1 - p) ** 1.3)
        for k in (0, 1): b[i0:i1, k] = np.interp(pos, np.arange(s.n), b[:, k]) * (1 - p ** 6)
    def silence(s, a, b): s.mutes.append((a, b))
    def render(s, reverb=1.5, wet=1., space="room"):
        """space: "room" is a smooth hall; "forest" is scattered echoes off trunks and leaves, duller with distance"""
        x = sum(s.bus.values()); w = sum(s.sends.values()); n = int(SR * reverb); t = np.arange(n) / SR; F = 1 << (s.n + n).bit_length()
        for k in (0, 1):
            ir = forest_ir(reverb, k) if space == "forest" else band(np.random.default_rng(20 + k).standard_normal(n) * np.exp(-6.9 * t / reverb) * np.minimum(1, t / .012), 220, 7000, 2); ir /= np.sqrt((ir ** 2).sum()); x[:, k] = x[:, k] + wet * np.fft.irfft(np.fft.rfft(w[:, k], F) * np.fft.rfft(ir, F), F)[:s.n]
        for a, b in s.mutes:
            i, j = int(a * SR), int(b * SR); f = int(.006 * SR); g = np.ones(s.n); g[i:j] = 0; g[max(0, i - f):i] = np.linspace(1, 0, min(f, i)); x = x * g[:, None]
        return x
    def write(s, path, lufs=-14., ceiling=-3.5, **kw):
        x = s.render(**kw); x /= np.abs(x).max() + 1e-9; c = 10 ** (ceiling / 20)
        def limit(y):
            n = len(y); up = np.fft.irfft(np.fft.rfft(y, axis=0), n * 4, axis=0) * 4      # 4x oversampled, so peaks between samples count too
            pk = np.maximum(np.abs(y).max(1), np.abs(up).max(1).reshape(n, 4).max(1)); w = int(.004 * SR); k = len(pk) // w + 1; e = np.pad(pk, (0, k * w - len(pk))).reshape(k, w).max(1); e = np.maximum(e, np.maximum(np.roll(e, 1), np.roll(e, -1))); g = np.minimum(1, c / (e + 1e-9))
            for i in range(1, k): g[i] = min(g[i], g[i - 1] + .035)
            return np.clip(y * np.interp(np.arange(len(y)), np.arange(k) * w + w / 2, g)[:, None], -c, c)
        g = 1.
        for _ in range(4):
            y = limit(x * g); save(path, y); d = lufs - measure(path); g *= 10 ** (d / 20)
            if abs(d) < .3: break
        s.out = y; return y
    def levels(s, fps=60, bands=24):
        """per-frame band levels 0..1 of the finished mix, so the picture can react to the real sound"""
        m = s.out.mean(1); h = SR // fps; n = 2048; p = np.pad(m, (n // 2, n)); k = len(m) // h; S = np.abs(np.fft.rfft(p[np.arange(n)[None] + h * np.arange(k)[:, None]] * np.hanning(n), axis=1)); f = np.fft.rfftfreq(n, 1 / SR); e = np.geomspace(50, 11000, bands + 1)
        L = np.stack([S[:, (f >= a) & (f < max(b, a + 25))].max(1) for a, b in zip(e, e[1:])], 1); L = np.clip((20 * np.log10(L + 1e-6) + 12 - 0 * f[0]) / 48 + np.linspace(0, .25, bands), 0, 1); return np.round(L, 3).tolist()


def save(path, x):
    with wave.open(str(path), "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
def measure(path):
    ff = "ffmpeg" if shutil.which("ffmpeg") else __import__("imageio_ffmpeg").get_ffmpeg_exe()
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run([ff, "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1])
