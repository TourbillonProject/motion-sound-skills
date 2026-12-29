"""adds "note" (midi number, decimals = cents) and "tuned" (0..1 confidence) to the pitched sounds of a catalogue"""
import json, sys, pathlib, concurrent.futures as cf, collections
import numpy as np
sys.path.insert(0, sys.argv[2]); from soundkit import SR; from soundlib import Library
L = Library(sys.argv[1])
def f0(e):
    x = np.asarray(L.get(e)); a = int(e["attack"] * SR) + int(.03 * SR); s = x[a:a + int(.45 * SR)]
    if len(s) < int(.08 * SR): return None
    n = 1 << 18; w = np.hanning(len(s)); S = np.abs(np.fft.rfft(s * w, n)); f = np.arange(len(S)) * SR / n
    S[f < 60] = 0; S[f > 5000] = 0; k = int(S.argmax()); top = S[k]
    # lowest strong partial that explains the strongest one
    best = k
    for d in (4, 3, 2):
        c = k / d; r = int(c * .012) + 3; lo = int(c) - r
        if c * SR / n > 60 and S[lo:int(c) + r].max() > .3 * top: best = lo + int(S[lo:int(c) + r].argmax()); break
    y0, y1, y2 = np.log(S[best - 1:best + 2] + 1e-12); fr = (best + .5 * (y0 - y2) / (y0 - 2 * y1 + y2)) * SR / n
    P = S ** 2; near = np.zeros(len(S), bool)
    for h in range(1, 13):
        c = fr * h; near |= np.abs(f - c) < max(12, c * .012)
    return round(69 + 12 * np.log2(fr / 440), 2), round(float(P[near].sum() / P.sum()), 2)
C = ("chimes", "kalimba-marimba", "harp-pluck", "flute-breath"); E = [e for e in L.items if e["category"] in C and e["dur"] < 6]
with cf.ThreadPoolExecutor(6) as p: R = list(p.map(f0, E))
for e, r in zip(E, R):
    if r: e["note"], e["tuned"] = float(r[0]), r[1]
p = pathlib.Path(sys.argv[1]) / "catalog.json"; p.write_text(json.dumps(L.items, ensure_ascii=False, indent=0))
g = collections.defaultdict(list)
for e in E:
    if e.get("tuned", 0) > .8: g[e["category"]].append((e["note"], e["file"].split("/")[1][-34:-4], e["dur"], e["tuned"]))
for k, v in g.items(): print(k, len(v)); [print("  ", *r) for r in sorted(v)]
