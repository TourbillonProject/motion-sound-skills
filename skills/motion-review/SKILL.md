---
name: motion-review
description: Use when a rendered video or animation is about to be shown or called finished, when checking audio sync, loudness, frozen frames or pacing, when analysing a reference video, or when asked why a motion piece feels off.
---

# Motion review

Look at the frames and measure the sound before calling anything done. Code that runs is not evidence that the film works.

```bash
python scripts/review.py film.mp4 --cues timing.js --out review
```

Open `review/sheet.png` and `review/timeline.png`, then read the printed numbers.

## Gates

| Number | Pass | If not |
|---|---|---|
| `frozen` | empty, except a deliberate freeze | add idle movement (**motion-craft**) |
| `hard_cuts` | each is on a beat and intended | build a join (**scene-transitions**) |
| `motion_contrast` | above 6 | quieter holds, faster hits |
| `sync` | 90% of cues within 70 ms, none of the heroes missed | sound lacks an attack layer or is buried |
| `pure_tone_share` | in line with the subject: natural scenes sit well below a musical mix | effects are playing notes (**sound-design** section 0) |
| `silences` | at least one, before the biggest hit | **sound-design** section 5 |
| `lufs`, `true_peak` | -15 to -13, below -1 | re-master |
| `energy_share` | `pres2-6k` plus `air>6k` above 0.03, `sub<80` under 0.5 | too much sub, no attack |

The cue list comes from `cues` in the timing file. Without it, visible motion peaks are used.

## Look for (sheet)

1. Frame 0: would you stop for it?
2. Any two neighbouring scenes with the same layout?
3. Every line readable for long enough, at phone size?
4. Anything cut off, overlapping, or touching an edge?
5. Can you name the hero in each frame?
6. Does each join show one thing becoming another?

Then sheet every hit and join at 20+ frames. Most faults hide in the 6 frames nobody looks at.

## Report

Say what was measured, what was only looked at, and what needs a human: *sound taste cannot be judged from numbers*. List faults worst first, each with the fix. Fix and render again before showing it.

## Reading a reference

Run the same tool on a video the user supplies. Take pace, structure, kinds of join and sound placement. Leave its words, characters, logo, footage and audio.
