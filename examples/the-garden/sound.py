"""The Garden. Every sound is a recording: no synthesis and no instruments. Run it to rebuild sound.wav, levels.js and credits.json."""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "skills/motion-sound-engine/scripts"))
from soundkit import *
from soundlib import *

s = (HERE / "timing.js").read_text(); TM = json.loads(s[s.index("{"):s.rindex("}") + 1]); T = TM["T"]
m = Mix(TM["dur"]); L = Library(); R = np.random.default_rng(11); turn = {}
C = dict(tw="twigs-branches", bk="bark-timber", cr="creak-stretch", lf="leaves", gr="grass-hay", so="soil-stone", im="impacts", wi="wind", th="thunder", sp="splash-bubble", dr="drops", wf="wings-flutter", pp="paper-petal", wh="whoosh", se="seeds-pods", fr="fruit-veg", fg="frogs", bi="birds", ins="insects", rn="rain", st="stream", wd="seeds-pods")
def G(k, pitch=0, cut=None, hz=None):                     # "tw9" = twigs-branches 9; long lead-ins are cut so hits are sharp
    c = k.rstrip("0123456789"); x = L.get(C[c], int(k[len(c):]), pitch=pitch); x = tight(x) if .05 < x.attack and len(x) < 3 * SR else x
    if cut: x = Clip(fade(np.asarray(x)[:int(cut * SR)].copy(), .001, min(.25, cut / 3)), x.attack)
    if hz: x = Clip(band(np.asarray(x), 0, hz), x.attack)
    return x
def A(k, t, db=-8, pan=0, send=.18, pitch=0, cut=None, hz=None, at="attack", bus="sfx"): m.add(bus, G(k, pitch, cut, hz) if isinstance(k, str) else k, t, db=db, pan=pan, send=send, at=at)
def stack(t, *parts, db=0):                               # one event, many materials, never landing on exactly the same instant
    for i, p in enumerate(parts): k, d, *o = p; o = o[0] if o else {}; A(k, t + o.pop("late", 0 if i < 2 else R.uniform(0, .012)), d + db, **o)
def BED(k, a, b, db, fi=.2, fo=.2, bus="air", hz=None, pitch=0):
    x = L.get(C[k.rstrip("0123456789")], int(k.lstrip("abcdefghijklmnopqrstuvwxyz")), pitch=pitch); y = bed(x, b - a) * np.interp(np.linspace(0, b - a, int((b - a) * SR)), [0, fi, b - a - fo, b - a], [0, 1, 1, 0])[:, None]
    y = np.stack([band(y[:, k], 110 if not hz else 45, hz or 24000, 2) for k in (0, 1)], 1)      # no rumble under the hits
    m.add(bus, y, a, db=db, send=.04)
def move(k, t, path, db, at="start", send=.12, **k2): A(around(G(k, **k2), path), t, db, at=at, send=send)
def pick(name, pool): turn[name] = turn.get(name, int(R.integers(9))) + 1; return pool[turn[name] % len(pool)]

# ---- where we are ----
BED("ins17", 0, .5, 2, .01, .02); BED("fg8", 0, .52, -1, .01, .02)                        # the night stops dead when something lands, as real crickets do
BED("ins17", .95, 2.5, -3, .9, .8); BED("fg8", 1.1, 2.5, -4, .8, .8); BED("wi32", 0, 2.4, -2, .01, .8)
BED("ins17", 1.8, 3.7, 6, .7, .02, hz=420); BED("so11", 1.75, 3.7, -13, .5, .02); BED("st1", 1.9, 3.7, -5, .8, .02, hz=260)
BED("bi61", 4.15, 6.6, 0, .7, .3); BED("bi76", 4.1, 6.6, -4, .4, .3); BED("wi36", 4.0, 8.1, -4, .3, .3)
BED("bi79", 6.4, 8.1, -1, .2, .2); BED("bi73", 6.4, 8.1, 0, .2, .2)
BED("wi56", 7.85, 9.5, 5, .25, .01); BED("lf3", 7.9, 9.5, -2, .3, .01)
BED("rn21", 9.5, 11.0, 7, .01, .15); BED("rn11", 9.5, 11.0, 3, .1, .15); BED("st13", 9.6, 11.0, -3, .3, .15)
BED("bi61", 10.95, 12.5, 2, .12, .05); BED("st43", 10.95, 12.5, -5, .2, .1); BED("bi76", 11.0, 12.5, -4, .3, .1)
BED("ins15", 12.45, 14.0, 0, .1, .005); BED("ins25", 12.45, 14.0, 6, .06, .005, pitch=-12); BED("ins19", 12.45, 14.0, 3, .06, .005)
BED("st43", 17.0, 18.44, -6, .05, .02); BED("bi79", 17.5, 18.44, -2, .05, .02); BED("bi61", 18.6, 19.5, 2, .2, .05); BED("bi76", 18.6, 19.5, 0, .2, .05)
BED("ins17", 20.75, 22.5, -5, .2, .02); BED("wi56", 20.75, 22.5, -3, .2, .02)
BED("ins17", 23.0, 24.5, 2, .7, .03); BED("fg8", 23.1, 24.5, 0, .7, .03); BED("wi32", 22.5, 26, 0, .4, .01); BED("wi60", 22.55, 26, -9, .1, .4); BED("ins17", 24.9, 26, 2, .5, .005); BED("fg8", 25.0, 26, -1, .5, .005)

# ---- 1. something falls out of the dark and lands. Everything goes quiet, then the plants answer from the middle outwards ----
move("wh7", .46, [(-25, 3), (0, .6)], -7, at="end"); move("wf8", .5, [(-20, 2.5), (0, .5)], -13, at="end")
stack(.5, ("im36", -2), ("so15", 3), ("bk31", 2), ("im44", -9), ("bk46", 0), ("so2", -9, dict(late=.03, pan=.2)), ("lf12", -5, dict(send=.4)), ("tw9", -6), db=4)
for i, k in enumerate(["lf5", "lf30", "lf25", "lf2", "gr1", "lf38", "gr13", "lf39"]): d = .06 + .055 * i; move(k, .5 + d, [((-1) ** i * min(110, 20 + 13 * i), .7 + .25 * i)] * 2, -4 - i * .3, at="attack", send=.35)
A("tw10", .72, -14, pan=-.7, send=.5); move("bi37", .78, [(70, 2), (120, 6)], -10, send=.4)                  # a bird startled off to the right
stack(1.0, ("so3", -1, dict(pan=-.4)), ("so31", 0, dict(pan=-.4, pitch=-4)), ("gr1", -8, dict(pan=-.5)))
stack(1.25, ("bk19", 3, dict(pan=-.1)), ("so7", 0, dict(pan=-.15)), ("so5", -5, dict(pan=-.1)))
stack(1.5, ("so27", 1, dict(pan=.2)), ("im19", 1), ("so25", -6, dict(pan=.35)), ("tw7", -8, dict(pan=.3, send=.4)))

# ---- 2. under the ground ----
A("so26", 1.78, -9, pitch=-9, at="start", pan=[-.4, .4], hz=2500); A("so41", 2.0, -4, pitch=-5, hz=900)
for i, (t, k) in enumerate(zip(T["drops"], ["dr28", "dr16", "dr5", "dr26", "dr66", "dr16", "dr36", "dr80"])):
    A(k, t, 4 if i < 4 else 1, pan=(-1) ** i * .35, send=.6); A("bk46", t, -5 + i * .9, pitch=-7 + i * .3, hz=500, send=.05); A(pick("so", ["so31", "so19", "so7"]), t + .012, -10 + i, hz=2200, pan=(-1) ** i * .5)
move("bk48", 2.1, [(-120, 1.2), (-30, .5)], -2, send=.25, pitch=-5); move("cr19", 2.45, [(110, 1), (50, .5)], -4, send=.25, pitch=-4); move("cr24", 2.3, [(60, 1.5), (-60, .6)], -10, pitch=-9, hz=2600)
for i in range(26): u = (i / 26) ** .6; A(pick("rt", ["tw26", "tw3", "tw43", "tw6", "tw35", "tw33"]), 2.2 + 1.48 * u + R.uniform(0, .02), -19 + 9 * u, pan=R.uniform(-.9, .9), pitch=R.uniform(-9, -3), hz=3800, send=.25)
A("bk1", 2.0, 6, send=.4); A("tw9", 2.0, -2, send=.4)
m.silence(T["hush"], T["burst"])

# ---- 3. the ground tears open and the morning rushes in ----
def eruption(t, db=0):
    stack(t, ("bk38", 2), ("im33", -1), ("im26", -5), ("tw21", -1, dict(pan=-.35, send=.4)), ("bk53", 0, dict(pan=.35, send=.3)), ("im36", -4), ("so2", -5, dict(late=.05, pan=-.5)), ("so18", -13, dict(late=.08, pan=.5, cut=.6)), ("lf14", -11, dict(late=.04, at="start", cut=.9)), ("lf5", -3, dict(late=.03, pan=-.6)), ("lf22", -10, dict(late=.05, pan=.6, cut=.6)), db=db)
    for k, a, d in (("wf6", -1, 0), ("wf1", 1, .1), ("wf9", -1, .16), ("wf2", 1, .27)): move(k, t + .1 + d, [(20 * a, .8), (110 * a, 5)], -5 + db, send=.2)
eruption(4.0, 3); move("bi43", 4.25, [(-100, 3)] * 2, -8, send=.4)
for i, (t, k, w) in enumerate(zip(T["leaves"], ["lf11", "lf37", "lf29", "lf10", "lf38", "lf26"], ["pp10", "tw23", "pp7", "tw25", "pp14", "tw17"])): p = (-1) ** i * .65; stack(t, (k, 4, dict(pan=p, cut=.5)), (w, -5, dict(pan=p)), ("bk" + str([5, 13, 16, 25, 31, 40][i]), -1, dict(pan=p * .5)), (pick("lt", ["tw9", "tw7", "tw8"]), 0, dict(pan=p)))
A("bk22", 4.5, 8, pan=.2); A("tw9", 4.5, 2)
A("cr17", 4.62, -13, pitch=-6, at="start", pan=[-.3, .4])
stack(5.0, ("im19", 3), ("bk8", 1), ("lf12", -1), ("tw9", -3))
for i, k in enumerate(["bk16", "fr9", "bk13", "fr28", "bk7", "bk52"]): t = 5.0 + i * .0625 + R.uniform(-.004, .006); A(k, t, -3 - i * .4, pan=-.6 + .24 * i, pitch=-3 + i); A(pick("l", ["gr1", "lf25", "lf1"]), t + .01, -8, pan=-.6 + .24 * i, cut=.3)

# ---- the rhythm: played on whatever this place is made of, by someone with hands ----
KIT = dict(
    wood=(["im19", "bk46"], ["bk31", "bk40", "bk58", "bk61"], ["tw9", "tw7", "tw8"], ["se10", "se40", "se13"]),
    sticks=(["bk46", "im19"], ["bk1", "bk19", "bk22", "bk28"], ["tw3", "tw26", "bk10"], ["tw29", "se4", "tw20"]),
    leaves=(["so27", "im36"], ["so3", "so7", "so15"], ["lf35", "lf41", "lf27"], ["lf25", "gr1", "lf39"]),
    water=(["sp25", "dr79"], ["dr51", "dr16", "dr26"], ["sp7", "sp1", "sp49"], ["dr31", "dr21", "dr11"]),
    wings=(["wf4", "im19"], ["wf3", "wf5", "bk31"], ["tw9", "wf7"], ["se10", "se49", "se40"]),
    husk=(["im36", "bk46"], ["se4", "bk31", "se22"], ["fr28", "se13", "fr27"], ["se1", "se37", "se7"]))
HAND = [(0, 0, 0), (3, 1, -5), (4, 2, -3), (6, 0, -4), (7, 1, -9), (8, 1, -4), (10, 0, -2), (11, 1, -7), (12, 2, -1), (14, 1, -5), (15, 1, -10)]
def play(kit, t0, t1, db=0, busy=1., start=0):
    lo, mid, snap, hat = KIT[kit]; i = start
    while t0 + (i - start) * .125 < t1 - .02:
        b = i % 16; t = t0 + (i - start) * .125 + (.014 if b % 2 else 0); feel = lambda: t + (0 if b % 4 == 0 else R.normal(.002, .006))
        for step, part, v in HAND:
            if step == b and (part != 1 or R.random() < busy): A(pick(kit + str(part), (lo, mid, snap)[part]), feel(), db + v - (4, 3, 2)[part] + R.normal(0, 1.1), pan=(0, -.35, .3)[part] + R.uniform(-.1, .1), pitch=R.uniform(-.6, .6) - (2 if part == 0 else 0), cut=.6, bus="kit", send=.12)
        if R.random() < .8 * busy: A(pick(kit + "h", hat), feel(), db - 13 + (3 if b % 4 == 2 else 0) + R.normal(0, 1.8), pan=.55 * np.sin(i * .7), cut=.35, bus="kit", send=.1)
        i += 1
play("wood", 5.0, 6.5, -2, start=4); play("sticks", 6.5, 8.0); play("leaves", 8.0, 9.5, 1, .6); play("water", 9.5, 11.0, 1); play("wings", 11.0, 12.5, -2, .8); play("husk", 12.5, 14.0, 0)

# ---- 4. climbs: a branch taking weight, one hand after another ----
for i, k in enumerate(["bk8", "bk7", "bk13", "bk16", "bk15", "bk52", "bk55", "bk9"]): t = 6.5 + i * .125; p = -.8 + i * .22; stack(t, (k, 3 + i * .3, dict(pan=p, pitch=-4 + i * 1.1)), (["pp5", "lf38", "pp14", "gr1", "lf25", "pp10", "lf11", "lf1"][i], -4, dict(pan=p, cut=.35)), (["tw9", "tw7", "tw8"][i % 3], -2 if i % 2 == 0 else -9, dict(pan=p)))
A("bk28", 7.25, 7, pan=.4); A("tw9", 7.25, 2, pan=.4)
stack(6.5, ("tw15", -4, dict(pan=-.7)), ("im19", 0)); move("cr19", 6.55, [(-70, .7), (70, .7)], -5); move("cr17", 7.44, [(-10, .8), (80, 1)], -12, pitch=-3); move("bi52", 7.35, [(95, 5)] * 2, -8, send=.5, cut=.7)
# ---- 5. falls: the gust arrives from the left, passes through you, and the canopy lets go ----
move("wi1", 8.02, [(-110, 1.6), (0, .5), (110, 2)], 1, at="peak"); stack(8.0, ("tw15", 0), ("lf12", 1), ("tw14", -4, dict(pan=.5)), ("im36", -1)); A("lf20", 8.05, -6, at="start", pan=[-.8, .8]); A("lf33", 8.6, -8, at="start", pan=[.8, -.4])
for i, (t, k) in enumerate(zip(T["fallLand"], ["lf21", "lf27", "lf35", "lf7", "lf41", "lf37"])): p = -.7 + i * .28; stack(t, (k, 2, dict(pan=p, cut=.6)), (["so27", "so3", "so15", "so7", "so27", "so15"][i], 0, dict(pan=p, pitch=-2 - i * .6)), ("im19", -2, dict(pitch=-i * .7)), (["tw9", "fr27", "tw7", "fr28", "tw8", "tw26"][i], -4, dict(pan=p)))
# ---- 6. rains: the crack is close, the roll goes over your head ----
A(G("tw18"), 9.5, 2, send=.6); A(G("tw8"), 9.5, 2, send=.6); A("im31", 9.5, -1, cut=1.2); move("th25", 9.5, [(-30, 1), (20, 1), (140, 3)], 3, at="attack", cut=1.7, send=.3)
for i in range(12):
    t = 9.5 + i * .125; A(pick("dp", ["dr1", "dr11", "dr16", "dr36", "dr46", "dr66", "dr28", "dr6"]), t + R.uniform(0, .008), -5, pan=R.uniform(-.9, .9), send=.4, pitch=R.uniform(-3, 3))
    for _ in range(3): A(pick("dt", ["dr31", "dr21", "dr41", "dr63"]), t + R.uniform(0, .12), -17, pan=R.uniform(-1, 1), send=.3, cut=.2)
A("sp46", 10.0, -3, pan=.6, cut=1.2); stack(10.0, ("dr28", 3, dict(pan=.4)), ("sp7", 2, dict(pan=.4)), ("tw9", -4, dict(pan=.3))); A("sp28", 10.5, -8, pan=-.6); move("fg3", 10.25, [(-75, 1.2)] * 2, -2, send=.4); move("fg1", 10.62, [(85, 1.8)] * 2, -3, send=.4); move("fg2", 10.8, [(-140, 3)] * 2, -7, send=.4)
# ---- 7. sings: five birds in five places. This is the only melody in the film ----
SING = [(0, 0), (.25, 1), (.5, 2), (.75, 3), (1, 4), (1.125, 1), (1.25, 0), (1.375, 3)]; BIRD = ["bi22", "bi31", "bi34", "bi28", "bi1"]
for i, (h, b) in enumerate(SING): move(BIRD[b], 11.0 + h, [(-85 + 42 * b, .8)] * 2, -1, at="attack", send=.35, pitch=R.uniform(-.5, .5))
move("bi16", 11.0, [(-140, 2.5)] * 2, -2, send=.5, cut=1.4); move("bi19", 11.3, [(130, 3.5)] * 2, -4, send=.5, cut=1.2); move("wf7", 10.8, [(-100, 2), (-30, .6)], -3); move("wf10", 11.95, [(10, .6), (100, 2)], -5); stack(11.0, ("im19", 0), ("wf2", -3), ("lf25", -3))
# ---- 8. hums: they go round your head ----
for k, (n, a0) in enumerate([("ins57", -170), ("ins37", 20), ("ins3", 90), ("ins59", -60)]): x = np.asarray(L.get("insects", int(n[3:]))); c = 1.56; y = np.tile(x, int(np.ceil(c * SR / len(x))))[:int(c * SR)]; A(around(fade(y, .05, .004), [(a0 + (560 + 60 * k) * u * (-1) ** k, .32 + .5 * np.sin(u * 6 + k) ** 2) for u in np.linspace(0, 1, 40)]), 12.44, -4 - k, at="start", send=.05)
stack(12.5, ("im36", 3), ("fr9", 0), ("pp10", 1), ("lf12", 0), ("tw7", 0, dict(send=.4)), ("im19", 1))

# ---- 9. it does not wind down. It is simply gone ----
m.silence(T["mute"], T["so"][0] - .01)

# ---- 10. one thing at a time comes back ----
so = T["so"]
stack(so[0], ("dr28", 2, dict(pan=-.5, send=1.)), ("dr16", 0, dict(pan=-.5, send=.6)), ("lf25", -8, dict(pan=-.6)))
stack(so[1], ("tw7", 0, dict(pan=-.3, send=.6)), ("lf11", 0, dict(pan=-.3, cut=.6)), ("bk31", 0, dict(pan=-.2)))
stack(so[2], ("so3", 2, dict(pan=.1)), ("so25", -4, dict(pan=.2)), ("bk40", 1)); move("bi31", so[2] + .25, [(65, 1.5)] * 2, -4, at="attack", send=.5)
stack(so[3], ("im19", 4), ("bk8", 1, dict(pan=.4)), ("bk46", 2, dict(pitch=-4)), ("lf12", -1, dict(pan=.4)))
A("bk31", so[3] + .125, -5, pan=-.3); A("bk40", so[3] + .1875, -5, pan=.3); stack(so[4], ("bk58", 0), ("tw3", -5)); A("wh82", 18.43, -6, at="peak", pan=[-.6, .2]); m.silence(18.45, 18.5)
eruption(18.5, 2); stack(18.5, ("im31", 0, dict(cut=1.)), ("sp46", -7, dict(pan=-.4)), ("bk47", 0)); [A(k, 18.5 + d, -4, pan=p, send=.3) for k, d, p in (("pp9", .02, -.6), ("pp11", .09, .6), ("pp23", .2, -.3), ("pp4", .3, .4))]
play("wood", 18.5, 19.5, 1, start=0); play("leaves", 19.0, 19.5, -2, .6)

# ---- 11. a quarter second in each place, then all of them at once ----
Q = T["recall"]
for i, k in enumerate(["bk13", "bk16", "bk52", "bk55"]): A(k, Q[0] + i * .0625, 1, pan=-.6 + .4 * i, pitch=i * 1.5)
stack(Q[0], ("tw15", -2, dict(cut=.24)), ("im19", 0)); stack(Q[1], ("lf21", 3, dict(cut=.24)), ("so27", 1), ("tw9", -2)); A(fade(np.asarray(L.get("rain", 21, b_s=.27)), .001, .03), Q[2], 7, at="start"); stack(Q[2], ("tw18", 1, dict(cut=.24)), ("sp7", 0, dict(cut=.24)), ("im31", -5, dict(cut=.24)))
move("bi31", Q[3], [(30, .7)] * 2, 3, at="attack"); stack(Q[3], ("bk1", 1), ("wf4", 0), ("tw9", -4)); move("ins3", Q[4], [(-80, .4), (80, .4)], 4); stack(Q[4], ("im36", 1), ("fr28", 0))
stack(T["eq"], ("im19", 1), ("im44", -9), ("bk8", 0), ("lf12", 0)); play("wood", 20.75, 22.5, 7); play("sticks", 20.75, 22.5, 2); play("husk", 20.75, 22.5, 1, .7); play("water", 21.25, 22.5, 2, .6); play("leaves", 21.75, 22.5, 4, .8); move("wf6", 21.0, [(-90, 1.5), (60, 1.5)], -2); move("bi19", 21.5, [(110, 2)] * 2, -3, send=.4, cut=.9)
for i in range(6): A(pick("rl", ["bk31", "bk40", "bk58"]), 22.125 + i * .0625, -1 + i, pan=(-1) ** i * .4, pitch=i * .5)

# ---- 12. night again. One drop, a held breath, and the next seed is already on its way ----
stack(22.5, ("im36", -1), ("im28", -5), ("im44", -7), ("bk47", 0), ("bk31", 2), ("bk8", 0), ("so15", 0), ("lf12", 0, dict(send=.6)), ("lf5", -3, dict(pan=-.6)), ("lf11", -3, dict(pan=.6)))
move("bi7", 23.6, [(-65, 3.5)] * 2, 2, send=.6); move("fg1", 24.05, [(100, 3)] * 2, -7, send=.5)
stack(24.5, ("dr28", 6, dict(pan=.5, send=1.)), ("dr16", 5, dict(pan=.4, send=.6)), ("sp1", -2, dict(pan=.5)), ("dr80", 1, dict(pan=.5, send=.6)), ("lf25", -5, dict(pan=.55))); A("lf30", 24.62, -9, pan=.6)
move("wh7", 26, [(-40, 5), (-25, 3)], -11, at="end")

m.gain("sfx", [(0, 0), (1.9, 0), (2.0, -3.5), (3.7, -3.5), (3.9, 0), (26, 0)])
# space between the hits: the ambience breathes out of the way of every cue instead of filling the gaps
m.gain("air", [(0, 0), (1.9, 0), (2.0, -3), (3.9, -3), (4.0, -7), (6.3, -9), (9.4, -8), (9.6, -6), (10.9, -8), (14, -7), (17, -4), (18.5, -7), (22.5, -5), (23.2, 0), (26, 0)])
m.duck("air", [c["t"] for c in TM["cues"] if c["t"] not in (14.0, 24.5)], -8, .3); m.duck("kit", [6.5, 8.0, 9.5, 11.0, 12.5], -4, .2)
m.write(HERE / "sound.wav", reverb=1.7, wet=.85, space="forest")
f0 = int((T["eq"] - .05) * 60); (HERE / "levels.js").write_text("window.LEVELS_T0=%.4f;window.LEVELS=%s;" % (f0 / 60, json.dumps(m.levels()[f0:int(T["end"] * 60) + 1])))
(HERE / "credits.json").write_text(json.dumps(L.credits(), indent=1, ensure_ascii=False)); print(len(L.used), "recordings used,", measure(HERE / "sound.wav"), "LUFS")
