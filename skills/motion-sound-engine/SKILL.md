---
name: motion-sound-engine
description: Use when building or rendering a motion graphics video from code with picture and sound together, when needing frame-exact MP4 export, motion blur, synthesised sound effects, one timing file shared by animation and audio, or audio-reactive visuals.
---

# Motion + sound engine

Small files with one job each: `motion.js` (picture), `flora.js` (plants, birds, bees), `soundkit.py` (synthesis and mixing), `soundlib.py` (1,455 recorded sounds, placed in 3D), `render.py` (export). Picture is a pure function of time, and picture and sound read one timing file.

```
project/
  timing.js      every time in the film (window.TIMING = {...})
  sound.py       reads timing.js, writes sound.wav (and levels.js for reactive visuals)
  film.html      loads motion.js, timing.js, film.js
  film.js        M.film({w,h,fps,dur,draw,post})
```

## Setup

```bash
python3 -m venv .venv && .venv/bin/pip install numpy pillow playwright imageio-ffmpeg && .venv/bin/playwright install chromium
```

`render.py` also finds a Chromium, Chrome or Edge that is already installed.

Copy `scripts/motion.js` (and `flora.js` if used) into the project. Run the Python tools from this skill's `scripts` folder: add it to `sys.path` in `sound.py`, so `soundlib` can find the library. If the skills were copied without the `library` folder, set `SOUND_LIBRARY` to the folder holding `catalog.json`.

## Picture

```js
const T = TIMING.T;
function draw(ctx, t) {                       // called several times per frame for motion blur
  const drop = M.at(t, T.release, .22, M.ease.fall), settle = M.spring(t - T.release - .22, 3, .3);
  /* ...draw everything for this t... */
}
const grain = M.grain(1920, 1080);
M.film({ w: 1920, h: 1080, fps: 30, dur: TIMING.dur, audio: 'sound.wav', draw, post: (ctx, t, f) => grain(ctx, f, .1) });
```

`draw` may use only `t`: no `Date`, `Math.random`, or values kept from earlier frames. Use `M.rand(n)` and closed forms (`M.spring`, `M.ring`, `M.hit`). Frames render out of order.

For films with several scenes, make each one data: `{ t0, world, shape(x, t), text(g, t) }` with `t` counted from its own start. Joins can then blend any scene into the next, and a recall is the same scene played again at 4x speed.

| Helper | For |
|---|---|
| `M.at(t, t0, d, ease)` | 0 to 1 progress of one move |
| `M.track(t, [[t, v, ease], ...])` | camera and other multi-key values |
| `M.spring`, `M.ring`, `M.hit` | landing, wobble after a hit, flash or shake |
| `M.ease.enter / leave / travel / snap / fall / soft` | named by job |

`flora.js` draws printed-paper plants that sway and are pushed by sound:

```js
const bed = F.bed(7, { n: 26, even: 1, kinds: ['palm', 'fern', 'daisy'], cols: ['#1F8A5B', '#E4577B'], x: [-120, 2040], y: [1070, 1130], h: [300, 520] });
F.draw(ctx, bed, t, { hits: [[T.land, 960, 800, 1]], grow: p => M.spring(t - 4 - Math.abs(p.x - 960) / 2600, 2, .5) });
```

Make a bed once, outside `draw`. Kinds: ovate, lance, round, monstera, fern, palm, oak, grass, reed, berry, shroom, daisy. Also `F.poppy`, `F.bird`, `F.bee`, `F.stem`.

Open `film.html` in a browser to preview with sound (click to restart).

## Sound

```python
import json, pathlib
from soundkit import *
s = pathlib.Path("timing.js").read_text(); TM = json.loads(s[s.index("{"):s.rindex("}") + 1]); T = TM["T"]
m = Mix(TM["dur"])
m.add("sfx", pluck(note("D3")), T["release"], db=-3, send=.3, name="string released")
m.silence(T["release"] - .25, T["release"])
m.write("sound.wav")
```

Recorded sounds:

```bash
python soundlib.py leaf crunch --max 1.5      # search: file, kind, length, attack, brightness, title
```
```python
from soundlib import *
L = Library()
m.add("sfx", L.get("twigs-branches", 9), 4.0, at="attack")            # the recorded hit lands on 4.0, not the file start
m.add("sfx", L.play("harp-pluck", "F#4"), 4.0, at="attack", send=.3)  # in tune. Also kalimba-marimba, chimes, flute-breath
m.add("air", bed(L.get("birds", 61), 6), 4.0, at="start", db=-10)     # endless wide ambience from a mono clip
m.add("sfx", around(L.get("insects", 37), [(-90, 2), (0, .5), (90, 2)]), 5.0)   # (degrees, metres): flies past
m.add("sfx", tight(L.get("leaves", 7)), 8.5, at="attack")             # attack later than 0.1 s: cut the lead-in, or it reads as early
m.add("sfx", grow(L.get("leaves", 25), 1.5), 2.5)                     # one leaf becomes a swarm
json.dump(L.credits(), open("credits.json", "w"))                     # every recording used, with maker and link
```

Open `library/index.html` to listen to and search the library.

Buses are free-form names; `music` and `sfx` are enough for most films. `m.levels()` returns 24 band levels for each 1/60 s, so a drawn waveform can follow the real mix.

## Render, in this order

```bash
python render.py film.html sheet --n 40 --out sheet.png                     # whole film
python render.py film.html sheet --start 3.9 --end 4.6 --n 24 --out hit.png # each join and hit
python render.py film.html video --audio sound.wav --out film.mp4           # only when the sheets are right
```

Then run **motion-review** on the MP4. Use `--workers 2` or 3 on a machine with 8 GB of memory.

Complete films to learn from are in the repo: `examples/the-garden` (dense, recorded sound) and `examples/the-line` (minimal, all synthesised).

## Pages built with HTML/CSS instead of canvas

Define `window.FILM = {w,h,fps,dur}`, `window.ready` and `window.shoot = (t) => {...}` that sets every style for time `t`. Motion blur then needs canvas or an export at 60 fps.
