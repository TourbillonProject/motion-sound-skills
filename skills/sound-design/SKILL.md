---
name: sound-design
description: Use when a video or animation needs sound effects, music, a mix or audio sync, when a piece is silent, or when the audio sounds muddy, boomy, thin, cheap, repetitive, cluttered, too loud, out of time with the picture, or like stock whooshes.
---

# Sound design

Design sound with the picture, from the same timing sheet. Sound tells the viewer what things are *made of* and how *heavy* they are.

## 0. Do not make the default soundtrack

Left alone, Claude makes the same soundtrack for every film, and people recognise it. It has these signs:

| Sign | Instead |
|---|---|
| A kalimba, marimba, bell or pluck note on every word and landing | the material itself: soil, wood, paper, water. No notes on events |
| Synth sub-boom plus noise burst for every big hit | 5 to 10 recordings of real heavy things breaking, landing and scattering |
| Kick, snap, shaker, bass and pad on a strict grid | a rhythm played on objects from the scene, with uneven level, 5-10 ms of drift, and gaps |
| The same kit from start to finish | each scene's rhythm is played on what that place is made of |
| Riser, reversed swell or tape stop at the joins | a real gust, an animal going quiet, a hard cut to nothing |
| Smooth hall reverb on everything | the reflections of the actual place: `m.write(..., space="forest")` |
| Major key, everything pleasant | some sounds rough, ugly, close and too loud |

Before writing any sound code, name the film's **three materials** and its **one surprising idea** (example: the crickets stop when something lands). Use the synth and the tuned instruments only when the user asks for music or the subject is electronic.

## 1. Cue sheet first

List every visible event, then give each a row. Fill every column; "whoosh" alone is not an answer.

| t | What we see | Material | Weight | Sound | Level | Pan |
|---|---|---|---|---|---|---|
| 1.00 | word lands on string | wood on string | light | soft tap + plucked D4 | -14 | -0.2 |
| 4.00 | string released | gut string, huge | heavy | low pluck + sub + crack | 0 | wide |

Rank them. **1 to 3 heroes** per film get the full treatment, supporting events get one clean sound, and the smallest get a tick or nothing.

## 2. Build a hit from layers

Each layer owns a frequency range. Three layers is usually enough.

| Layer | Range | Gives |
|---|---|---|
| Weight | 40-90 Hz | size. Heroes only. |
| Body | 120-600 Hz | material |
| Attack | 1.5-9 kHz, under 30 ms | timing. This is what the ear syncs to. |
| Air or tail | 3 kHz up, 0.3-2 s | space |

**Sub on everything is mud.** A mix with nearly all its energy under 250 Hz disappears on a phone. If a sound is not heavy on screen, give it no sub.

## 3. Movement sounds follow the move

- A whoosh has the same length as the move and is loudest at top speed: place with `at="peak"`.
- Pan travels with the object. Pitch rises when things rise or tighten and falls when they fall.
- Repeated events (steps, letters, clicks) are a different recording every time, with uneven level and a few milliseconds of drift.
- Typing has uneven gaps.

## 4. Music

- Decide first whether the film has a **tune** at all. Many are stronger with rhythm and ambience only. If it has one, one instrument carries it, and effects stay untuned.
- Fix tempo first, and key if there is a tune.
- Build in layers: start thin, add a part at each beat of the story, remove parts for the low.
- Tuck music under a close, quiet moment with a low-pass (to 300-600 Hz) instead of only lowering it. When the filter opens on the next hit, it feels like a drop.
- Duck music 4-8 dB under heroes, recovering in 0.2-0.3 s. Under speech, 8-12 dB.

## 5. Silence is the strongest effect

- Cut everything, tails included, for **0.15-0.6 s right before** the biggest hit.
- Let the low point be close to silent for 1 s or more.
- Stop the music when the character stops.
- End clean: music out, one last small sound, let it ring.

A continuous bed from start to finish flattens the film.

## 6. Immersion

Put the listener *inside* the scene:

- **Every scene is a place.** Give it its own ambience bed in wide stereo, 10-14 dB under the hits, and change it exactly on the visual change. Two beds (one near, one far) sound like a place; one sounds like a loop.
- **Place sounds around the head** with `around()`: arrival time, head shadow, distance and dulling, not just pan. Send a few moving things past or behind the listener (bee, wing, gust). Heroes stay in the centre.
- **Change the medium with the camera.** Underground, underwater or behind glass: low-pass the ambience to 300-500 Hz and add reverb. Coming back out feels like taking a breath.
- **Crowd the texture** with `grow()`: one leaf or drop becomes a swarm that thickens toward the hit.
- **Build the drum kit from the scene's own material.** In a garden: log thump low, wood pats between, twig snap on the back-beat, seeds on top. In the rain scene the same pattern is splashes and drops.

Leave holes. If the waveform is one solid block, the ambience is too loud: pull it 6-9 dB down and duck it on every cue. A dense wall hides hits as well as a loud tune does.

## 7. Mix

| Check | Target |
|---|---|
| Loudness, social video | -14 LUFS integrated, true peak -1 dB or lower |
| Quiet-to-loud range | clearly audible: p95 minus p10 of short-term level at least 12 dB |
| Low end | mono, one source at a time (kick *or* boom) |
| Width | centre stays solid; small sounds sit out to the sides |
| Reverb | one shared room. Small sounds get a little, the sub gets none |
| Pure tones | `pure_tone_share` in **motion-review** compared with a natural reference; a jump up means notes are taking over |
| Phone test | every cue still clear with everything under 200 Hz removed |

## 8. Make it

**Start with recordings.** The repo has 1,455 free (CC0) sounds in `library/sounds`: leaves, twigs, wood, seeds, soil, drops, streams, rain, wind, thunder, birds, insects, frogs, wings, paper, whooshes, impacts, and tuned harp, kalimba, chimes and flute. Search with `motion-sound-engine/scripts/soundlib.py`.

- Pick by numbers as well as title: `dur`, `attack`, `centroid` (brightness in Hz) and `kind` (`hit` or `bed`). Titles come from the public and are sometimes wrong: a "leaf" with a centroid of 47 Hz is wind rumble.
- Use 2 to 6 takes in rotation for anything that repeats (`L.pool`).
- Weight comes from recordings too: mattress hits, distant booms, wood thumps pitched down 3 to 7 semitones. Synthesise (`soundkit.py`) only for electronic subjects or music the user asked for.
- For other sources, use only sounds licensed for the job and note source and licence. Do not lift audio from reference videos.

You cannot hear the result, so measure it with **motion-review**, and tell the user plainly that the final judgement needs their ears.
