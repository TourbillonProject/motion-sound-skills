"""soundlib: recorded sounds (CC0) for soundkit, plus placement in space.

    from soundkit import *; from soundlib import *
    L = Library()                                       # finds library/sounds next to the skills, or $SOUND_LIBRARY
    L.find("leaves", "crunch", max_dur=1.5, bright=True)   # -> list of entries; print them, choose by title and numbers
    m.add("music", L.play("harp-pluck", "F#4"), 4.0, at="attack")   # real instruments, in tune: harp-pluck, kalimba-marimba, chimes, flute-breath
    x = L.get("twigs-branches", 3)                      # by category + number, by file name, or an entry from find()
    m.add("sfx", x, 4.0, at="attack")                   # soundkit: the recorded attack lands on 4.0
    m.add("bed", bed(L.get("birds", 12), 8), 6.0)       # endless stereo ambience from a mono recording
    m.add("sfx", around(L.get("insects", 4), [(-80, 3), (0, .6), (85, 3)]), 10)   # flies past: (degrees, metres)
command line: python soundlib.py leaves crunch --max 1.5     lists matches
"""
import json, os, pathlib, re, shutil, subprocess, sys
import numpy as np
from soundkit import SR, band, fade, norm


def _ff():
    return "ffmpeg" if shutil.which("ffmpeg") else __import__("imageio_ffmpeg").get_ffmpeg_exe()


class Clip(np.ndarray):
    """audio that remembers where its attack is"""
    def __new__(cls, x, attack=0.): o = np.asarray(x).view(cls); o.attack = attack; return o
    def __array_finalize__(s, o): s.attack = getattr(o, "attack", 0.)


class Library:
    def __init__(s, root=None):
        here = pathlib.Path(__file__).resolve(); tries = [root, os.environ.get("SOUND_LIBRARY"), *(p / "library/sounds" for p in here.parents)]
        s.root = next((pathlib.Path(p) for p in tries if p and (pathlib.Path(p) / "catalog.json").exists()), None)
        if not s.root: raise FileNotFoundError("sound library not found: set SOUND_LIBRARY to the folder that holds catalog.json")
        s.items = json.loads((s.root / "catalog.json").read_text()); s.used = {}
    def find(s, *words, kind=None, min_dur=0, max_dur=99, bright=None, category=None):
        """every word must match; if nothing matches them all, the sounds that match the most words"""
        text = lambda e: (e["category"] + " " + e["title"] + " " + " ".join(e["tags"])).lower()
        words = [{"leaf": "lea", "tree": "wood", "ground": "soil"}.get(w.lower(), w.lower()) for w in words]; hits = [sum(w in text(e) for w in words) for e in s.items]; need = max(hits, default=0)
        r = []
        for e, h in zip(s.items, hits):
            if h == need and (need or not words) and min_dur <= e["dur"] <= max_dur and (not kind or e["kind"] == kind) and (not category or e["category"] == category): r.append(e)
        return sorted(r, key=lambda e: -e["centroid"] if bright else e["centroid"]) if bright is not None else r
    def entry(s, a, n=None):
        if isinstance(a, dict): return a
        if n is not None: return next(e for e in s.items if e["category"] == a and f"-{n:03d}-" in e["file"])
        return next(e for e in s.items if e["file"].endswith(a) or e["file"].startswith(a))
    def get(s, a, n=None, pitch=0, a_s=None, b_s=None):
        """decoded at 48 kHz. pitch in semitones (also changes speed). a_s, b_s cut a slice in seconds."""
        e = s.entry(a, n); s.used[e["file"]] = e
        raw = subprocess.run([_ff(), "-v", "error", "-i", str(s.root / e["file"]), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, "<f4").astype(float); atk = e["attack"]
        if pitch: r = 2 ** (pitch / 12); x = np.interp(np.arange(int(len(x) / r)) * r, np.arange(len(x)), x); atk /= r
        if a_s is not None or b_s is not None: x = fade(x[int((a_s or 0) * SR):int(b_s * SR) if b_s else None], .003, .02); atk = max(0, atk - (a_s or 0))
        return Clip(x, atk)
    def play(s, category, note, max_shift=7, **kw):
        """a real instrument in tune: the closest recorded note of a pitched category, moved to `note` ('F#4' or midi)"""
        if isinstance(note, str): note = 12 * (int(note[-1]) + 1) + "C C# D D# E F F# G G# A A# B".split().index(note[:-1])
        c = [e for e in s.items if e["category"] == category and e.get("tuned", 0) > .85]; e = min(c, key=lambda e: abs(note - e["note"]) - min(1.5, e["dur"]))
        if abs(note - e["note"]) > max_shift: print(f"{category}: nearest recording is {note - e['note']:+.0f} semitones away, may sound unnatural")
        x = s.get(e, pitch=note - e["note"], **kw); return Clip(norm(np.asarray(x)) * .7, x.attack)       # every note equally loud
    def pool(s, category, *words, n=8, seed=0, **kw):
        """several takes of one kind of sound, so repeats never sound like the same file twice"""
        c = s.find(*words, category=category, **kw); r = np.random.default_rng(seed); r.shuffle(c); return [s.get(e) for e in c[:n]]
    def credits(s): return [dict(file=e["file"], title=e["title"], by=e["by"], source=e["source"], license=e["license"]) for e in s.used.values()]


def tight(x, lead=.012):
    """cut the slow lead-in off a recording (a foot rolling onto leaves), so its hit is sharp enough to sync to"""
    i = max(0, int((getattr(x, "attack", 0.) - lead) * SR)); return Clip(fade(np.asarray(x)[i:].copy(), .004, .02), min(lead, getattr(x, "attack", 0.)))


def bed(x, d, spread=1., cross=.8):
    """loop a mono recording to d seconds of wide stereo: the two sides play different parts of it"""
    x = np.asarray(x); c = min(int(cross * SR), len(x) // 3); n = int(d * SR)
    def loop(off):
        y = np.zeros(n + len(x)); i = -off; w = np.sin(np.linspace(0, np.pi / 2, c)); e = np.ones(len(x)); e[:c] = w; e[-c:] = w[::-1]
        while i < n: a = max(0, -i); y[max(0, i):i + len(x)] += (x * e)[a:]; i += len(x) - c
        return y[:n]
    l, r = loop(int(len(x) * .13)), loop(int(len(x) * .61)); mid = (l + r) * .5; k = spread
    return np.stack([mid * (1 - k) + l * k, mid * (1 - k) + r * k], 1)


def around(x, path, size=.09):
    """place or move a mono sound around the listener. path: [(degrees, metres), ...] spread over its length; 0 = front, 90 = right, 180 = behind.
    Uses the real cues: arrival-time difference, head shadow, distance level, air dulling, and doppler."""
    x = np.asarray(x); n = len(x); p = np.linspace(0, 1, len(path)); q = np.linspace(0, 1, n); ang = np.radians(np.interp(q, p, [a for a, _ in path])); dist = np.maximum(.25, np.interp(q, p, [r for _, r in path]))
    dull = band(x, 0, 2600, 1); far = band(x, 0, 4200, 1); o = []; t = np.arange(n)
    behind = np.clip(-np.cos(ang), 0, 1) * .45; air = np.clip((dist - 1) / 9, 0, .8)
    for side in (-1, 1):
        lat = np.sin(ang) * side; delay = (dist - dist[0]) / 343 * SR - lat * size / 343 * SR * 1.6; idx = t - delay - delay.min() * 0
        sh = np.clip(-lat, 0, 1) * .75; w = np.clip(sh + behind, 0, .95)
        y = np.interp(idx, t, x, 0, 0) * (1 - w) * (1 - air) + np.interp(idx, t, dull, 0, 0) * w * (1 - air) + np.interp(idx, t, far, 0, 0) * air
        o.append(y * (1 - .55 * np.clip(-lat, 0, 1)) / np.maximum(.6, dist) ** .8)
    return Clip(np.stack(o, 1), getattr(x, "attack", 0.))


def grow(x, d, seed=1, start=.2, end=.02):
    """scatter one short sound into a swarm that gets denser: leaves, seeds, drops"""
    r = np.random.default_rng(seed); n = int((d + .5) * SR); y = np.zeros((n, 2)); t = 0; x = np.asarray(x)
    while t < d:
        k = t / d; s = 2 ** (r.uniform(-4, 5) / 12); g = np.interp(np.arange(int(len(x) / s)) * s, np.arange(len(x)), x) * r.uniform(.3, 1) * (.4 + .6 * k); p = r.uniform(-1, 1); i = int(t * SR); g = g[:n - i]
        y[i:i + len(g), 0] += g * np.cos((p + 1) * np.pi / 4); y[i:i + len(g), 1] += g * np.sin((p + 1) * np.pi / 4); t += (start + (end - start) * k) * r.uniform(.5, 1.5)
    return y


if __name__ == "__main__":
    a = sys.argv[1:]; mx = float(a[a.index("--max") + 1]) if "--max" in a else 99; w = [v for i, v in enumerate(a) if not v.startswith("--") and (i == 0 or a[i - 1] != "--max")]
    for e in Library().find(*w, max_dur=mx)[:60]: print(f'{e["file"]:60s} {e["kind"]} {e["dur"]:6.2f}s attack {e["attack"]:.3f} bright {e["centroid"]:5d}  {e["title"][:40]}')
