---
name: motion-direction
description: Use when starting any motion graphics video, reel, title sequence, launch film, explainer or animated ad, before writing animation code, or when a finished piece feels like a slideshow, has no idea behind it, or looks generic. Covers concept, hero element, story beats, colour script and the timing sheet.
---

# Motion direction

Decide these five things in writing before animating. A weak answer here cannot be fixed with easing.

## 1. One idea, one hero

Write one sentence: **"A [thing] that [does something], so the viewer understands [point]."**

The hero is one object that is on screen in nearly every scene and *causes* what happens: a dot that is the full stop, then the dot of an i, then a character; an ampersand that links pairs of words; a camera flying through one map. If a scene still works with the hero deleted, rewrite the scene.

Good heroes are simple enough to become other things: a line, a dot, a letter, a cursor, a card, a ring of light.

## Hook: the first second

Viewers decide before the first word. Frame 0 must hold all of these:

- a **full, finished world** (three depth layers, already moving), not a background waiting for content
- **one bright odd thing** in it that is about to do something: a glowing seed, a ball at the edge of a table
- that thing **lands by 0.5 s** with the first big sound, and **the whole frame reacts** (light, plants, camera)
- the words come *after* the hit and make a promise the film keeps

Then make the last frame match the first, so the loop has no seam.

## 2. Beats

| Beat | Share | Job |
|---|---|---|
| Hook | first 1 s | Something already moving or odd in frame 0. No fade from black, no empty frame. |
| Set-up | 10-20% | Introduce the hero and its normal state |
| Turn | 1 moment | The thing that changes everything. Biggest sound, biggest move. |
| Run | 40-50% | The idea applied 4-6 ways, one new trick per scene, getting faster |
| Low | 5-15% | Take away: colour, music or movement. Nearly always skipped, and it is what makes the ending land. |
| Payoff | 10-15% | Everything returns at once, then the point in plain words |
| Rest | last 1-2.5 s | Final frame readable and still alive |

**Pace must vary.** Put a run of 0.25-0.5 s shots next to a 1.5-2 s hold. Even spacing is what makes a video feel like a slideshow.

## 3. Words

- 2 to 6 words per scene. Write for the ear: short, concrete, a little surprising.
- Mark one keyword per line. It gets the size, the movement and the sound.
- A phrase may run across scenes ("the first loser" / "was an angel") so each scene pulls the next.

## 4. Colour script

One row per scene: background, ground or second colour, text, and the hero colour. **The hero colour never changes; the world around it does.** Change the world on story turns. Keep a dull or empty palette for the low.

## 5. Timing sheet

Pick a tempo (100-130 bpm for energetic, 70-90 for cinematic) and place every beat on it before building. At 120 bpm a beat is 0.5 s, or 15 frames at 30 fps.

Write it as one file, `timing.js`, that both picture and sound read. Nothing in either is timed by hand. See **motion-sound-engine**.

```js
window.TIMING = {
  "bpm": 120, "dur": 12,
  "T": {"draw": 0, "words": [0.5, 0.75, 1.0], "pull": 2.0, "release": 4.0},
  "cues": [{"t": 4.0, "name": "string released"}]
}
```

## Defaults to refuse

These appear when nothing was decided. Each has a replacement.

| Default | Do this |
|---|---|
| Black background, orange or purple glow | A colour script with at least 3 distinct worlds |
| Small centred text on an empty frame | Keyword at 20-40% of frame height, or text sitting on something |
| Logo, then features, then logo | The seven beats above |
| Every scene enters and leaves the same way | One new trick per scene, one shared hero |
| Frame 0 is empty | Frame 0 would work as a thumbnail |

## Next

**scene-transitions** and **kinetic-type** for the plan, **graphic-look** for style, **motion-craft** while animating, **sound-design** alongside (not after), **motion-review** before showing anyone.
