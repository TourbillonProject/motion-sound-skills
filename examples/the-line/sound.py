import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "skills/motion-sound-engine/scripts"))
from soundkit import *

s = (HERE / "timing.js").read_text(); TM = json.loads(s[s.index("{"):s.rindex("}") + 1]); T = TM["T"]
m = Mix(TM["dur"]); B = .5; N = note
A = lambda *a, **k: m.add("sfx", *a, **k)
MU = lambda *a, **k: m.add("music", *a, **k)

# 1. a line is drawn, words land on it (quiet, close, wooden)
A(fade(band(noise(1.1), 1500, 7000) * np.interp(tt(1.1), [0, .1, .8, 1.1], [.3, 1, .7, 0]), .01, .2), 0, db=-22, pan=[-.9, .9], send=.2)
for t, n, p in zip(T["intro"], ["D4", "F#4", "A4", "D5"], [-.5, -.2, .1, .4]):
    A(pluck(N(n), 1.0, .45, .99), t, db=-13, pan=p, send=.3); A(tap(700 + 90 * p, .08), t, db=-15, pan=p)

# 2. pulled tight: creak and a bent string that climbs, then nothing at all
d = T["hush"] - T["grab"]
A(creak(d), T["grab"], db=-10, pan=[0, .1], send=.12)
A(sweep(np.sin(glide([146.8, 150, 165, 196, 220], d)) * .5 + ((np.cumsum(np.interp(tt(d) / d, [0, .4, 1], [73.4, 80, 110])) / SR) % 1 - .5), 60, np.geomspace(260, 5200, 30)) * np.linspace(0, 1, int(SR * d)) ** 1.6, T["grab"], db=-13, send=.15)
A(riser(d, 180, 700), T["grab"], db=-21, pan=[-.5, .5])
m.silence(T["hush"], T["release"])

# 3. release: the hero hit
def big(t, db=0):
    A(sub_hit(1.5, 120, 36.7), t, db=db - 7); A(pluck(N("D2"), 2.4, .95, .9985), t, db=db - 3, pan=-.15, send=.3); A(pluck(N("D3"), 2.2, .9, .998), t, db=db - 5, pan=.3, send=.35)
    A(pluck(N("A3"), 2., .9, .998), t + .008, db=db - 9, pan=-.45, send=.4); A(pluck(N("F#4"), 1.8, .9, .998), t + .016, db=db - 11, pan=.55, send=.4)
    A(band(noise(.35), 1800, 12000) * np.exp(-tt(.35) * 26), t, db=db - 13, send=.5)
big(T["release"])
A(whoosh(.55, .15, 400, 8000, .2), T["release"], db=-17, pan=[0, .8], send=.2)
for t, n, p in zip(T["now"], ["A3", "D4", "F#4", "D3"], [-.5, -.2, .1, .3]):
    A(marimba(N(n), .8), t, db=-9, pan=p, send=.25); A(thud(.2, 110), t, db=-15, pan=p)
A(impact(.9), T["now"][3], db=-11, send=.2)

# music: two passes of the groove, D | Bm | G | A
CH = [("D2", ["D3", "F#3", "A3", "E4"]), ("B1", ["D3", "F#3", "B3", "E4"]), ("G1", ["D3", "G3", "B3", "F#4"]), ("A1", ["E3", "A3", "C#4", "F#4"])]
def groove(t0, t1, bars, full=True):
    t = t0; i = 0
    while t < t1 - 1e-6:
        bar = int((t - t0) / 2); root, ch = CH[bars[bar % len(bars)]]; b = i % 16          # sixteenth grid
        if b % 4 == 0: MU(kick(), t, db=-7); kicks.append(t)
        if b in (4, 12): MU(snap(), t, db=-9, pan=.15, send=.25)
        if b % 2 == 0 or i % 32 > 27: MU(shaker(), t, db=-13 if b % 4 else -17, pan=-.45)
        if b in (0, 3, 6, 10, 14): MU(bass(N(root) * (2 if b in (6, 14) else 1), .3), t, db=-12)
        if full and b in (2, 5, 8, 11, 13): MU(pluck(N(ch[(b + bar) % 4]) * 2, .6, .55, .985), t, db=-19, pan=.5 if b % 2 else -.5, send=.3)
        if b == 0: MU(pad([N(c) for c in ch], min(2.2, t1 - t + .1)), t, db=-21, send=.3)
        t += .125; i += 1
kicks = []
groove(4.5, 12.0, [0, 1, 2, 3])

# 4. five verbs, one new sound idea each
for i, n in enumerate(["D4", "E4", "F#4", "A4", "B4", "D5", "E5", "F#5"]):
    A(marimba(N(n), .6), T["climbs"] + i * .125, db=-7 + i * .3, pan=-.7 + i * .2, send=.2); A(tap(500 + 110 * i, .06), T["climbs"] + i * .125, db=-17, pan=-.7 + i * .2)
A(sweep(np.sin(glide(list(1180 * (110 / 1180) ** np.linspace(0, 1, 20) ** 1.4), .5)), 60, 3000), T["falls"], db=-14, pan=[-.3, .3], send=.3)
A(whoosh(.5, .9, 300, 4200), T["falls"], db=-13, pan=[.2, -.2]); A(tap(1500), T["falls"], db=-13)
A(impact(.8), T["falls"] + .5, db=-7, send=.2)
for i in range(5): A(thud(.16, 120 + 14 * i), T["falls"] + .56 + i * .05, db=-14 - i * .4, pan=-.5 + i * .25); A(tap(520 + 70 * i, .05), T["falls"] + .56 + i * .05, db=-19, pan=-.5 + i * .25)
for h in (0, .5):
    A(thud(.3, 62), T["beats"] + h, db=-2); A(thud(.24, 80), T["beats"] + h + .17, db=-6); A(tap(1350, .12), T["beats"] + h, db=-6, pan=.2, send=.2); A(click(), T["beats"] + h, db=-13)
A(vox([N("A4"), N("D5"), N("D5"), N("F#5"), N("E5"), N("D5")], 1.05), T["sings"], db=-10, pan=[-.3, .3], send=.55); A(vox([N("F#4"), N("A4"), N("A4"), N("D5"), N("C#5"), N("A4")], 1.05, "o"), T["sings"], db=-15, pan=[.4, -.4], send=.5)
A(tap(1100), T["sings"], db=-14)
A(whoosh(1.0, .5, 300, 5200, .35), T["loops"] + .52, at="peak", db=-9, pan=[-.9, .9, .3, -.9, .5], send=.15); A(pluck(N("D5"), .8, .8, .995), T["loops"], db=-10, send=.3); A(tap(1200), T["loops"], db=-13)
A(riser(.95, 220, 1500), T["mute"] - .1, at="end", db=-19)

# 5. mute: the record stops, a switch clicks, silence
m.tape_stop("music", T["mute"], .4)
m.lowpass("music", [(0, 19000), (T["falls"] + .95, 19000), (T["beats"], 320), (T["sings"] - .04, 320), (T["sings"], 19000), (23, 19000)])
A(click(), T["mute"], db=-5)
m.silence(T["mute"] + .07, T["so"][0] - .01)

# 6. sound comes back one word at a time
so = T["so"]
A(tap(620, .1), so[0], db=-7, send=.1); A(pluck(N("D4"), 1.4, .6), so[0], db=-10, pan=-.4, send=.3)
A(pluck(N("F#4"), 1.4, .7), so[1], db=-8, pan=.4, send=.3); A(marimba(N("A3")), so[1], db=-10, pan=-.2, send=.2)
for i in range(4): MU(shaker(), so[2] + i * .125, db=-17, pan=-.4)
A(marimba(N("A4")), so[2], db=-7, pan=-.3, send=.25); A(pluck(N("D3"), 1.2, .8), so[2], db=-9, send=.2)
for i in range(4): MU(shaker(), so[3] + i * .0625, db=-17, pan=-.4)
MU(kick(), so[3], db=-6); MU(bass(N("A1"), .25), so[3], db=-9); A(snap(), so[3], db=-10, send=.2); A(marimba(N("C#5")), so[3], db=-9, pan=.3, send=.2)
A(reverse(band(noise(.4), 2500, 12000) * np.exp(-tt(.4) * 9)), T["full"] - .1, at="end", db=-14); A(tap(900), so[4], db=-10); A(marimba(N("E5"), .3), so[4], db=-11)
m.silence(T["full"] - .1, T["full"])
big(T["full"], 1); groove(T["full"], T["end"], [0, 2])

# replay: each verb's own sound, quarter of a second each
R = T["recall"]
for i, n in enumerate(["D5", "F#5", "A5", "D6"]): A(marimba(N(n), .4), R[0] + i * .0625, db=-7, pan=-.6 + .4 * i, send=.2)
A(sweep(np.sin(glide([1400, 700, 220, 110], .26)), 60, 4000), R[1], db=-11, send=.2); A(tap(1500), R[1], db=-9)
A(thud(.3, 62), R[2], db=-2); A(thud(.2, 80), R[2] + .125, db=-6); A(tap(1350, .1), R[2], db=-10)
A(vox([N("D5"), N("F#5")], .34), R[3], db=-7, send=.5); A(tap(1100), R[3], db=-10)
A(whoosh(.3, .4, 500, 7000, .2), R[4], db=-11, pan=[-1, 1]); A(pluck(N("D5"), .6, .9), R[4], db=-8, send=.3)
for i, n in enumerate(["D5", "A4", "F#5", "D5", "E5", "A5", "F#5", "E5", "D5", "A5"]): MU(pluck(N(n), .5, .8, .99), T["live"] + i * .125, db=-12, pan=.6 * (-1) ** i, send=.35)

# 7. title: band stops on one chord; one last string rings alone
m.gain("music", [(0, 0), (T["end"] - .01, 0), (T["end"] + .02, -70), (23, -70)])
big(T["end"], -3); A(pad([N(c) for c in ["D3", "A3", "D4", "F#4", "E4"]], 1.7, 1800), T["end"], db=-17, send=.5)
for i in range(7): A(key(i), T["credit"] + i * .07 + .012 * (i % 3), db=-23, pan=-.3 + .1 * i)
A(pluck(N("D4"), 1.5, .5, .9975), T["last"], db=-7, send=.5); A(tap(800, .06), T["last"], db=-17)
m.duck("music", [T["now"][3], T["falls"] + .5, *R], -5); 
m.gain("sfx", [(0, 0), (22.2, 0), (23, -40)])
m.write(HERE / "sound.wav", lufs=-14)
(HERE / "levels.js").write_text("window.LEVELS=" + json.dumps(m.levels()[int(18.4 * 60):int(20.4 * 60)]) + ";window.LEVELS_T0=18.4;")
