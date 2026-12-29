---
name: motion-craft
description: Use when animating anything over time (keyframes, easing, springs, camera moves, staggers, character or object motion) or when movement looks stiff, floaty, robotic, weightless, too even, or freezes between moves. Gives timing numbers, easing choices and ways to add weight.
---

# Motion craft

Movement convinces when it has a cause, a weight and an after-effect. Animate all three.

## Every important move has four parts

| Part | Typical length | What it looks like |
|---|---|---|
| Anticipation | 0.1-0.4 s (up to 2 s for the turn) | Pull back, squash, lean, go quiet |
| Action | 0.1-0.35 s | The fast part. Motion blur. Often under 8 frames. |
| Reaction | starts on the hit | *Something else* responds: ground dips, neighbours jump, camera kicks, light spreads |
| Settle | 0.4-1.2 s | Overshoot and ring down, then a small idle movement |

The reaction is the part most often left out. An object landing on a surface that does not respond looks pasted on.

## Timing (at 30 fps)

| Move | Duration | Ease |
|---|---|---|
| Letter or small item arriving | 0.18-0.35 s | `enter`, or `fall` then `spring` |
| Word to word | 0.12-0.25 s apart | on the beat grid |
| Letters within a word | 0.02-0.05 s apart | |
| Big object arriving | 0.4-0.7 s | `enter` |
| Camera travel | 0.5-1.0 s | `travel`: slow, very fast, slow |
| Shape becoming another shape | 0.25-0.45 s | `travel` with a lag along its length |
| Leaving | 60% of the arriving time | `leave` |
| Reading hold | 0.3 s per word, 0.8 s minimum | idle drift only |

**A cue time is the moment of contact, not the start of the move.** A word that lands on the beat at 4.50 starts falling at 4.30. Starting it at 4.50 makes every hit late.

Never use linear except for constant travel (scroll, rotation, conveyor). Never give everything the same duration.

## Weight

- **Heavy**: short drop, no bounce, big reaction, low sound, camera kick 6-14 px dying in 0.3 s.
- **Light**: long hang time, 2-3 small overshoots, no camera kick, high sound.
- Stretch along the direction of travel at speed (up to 1.25x), squash on contact (0.7-0.85x tall, wider by the inverse), back to 1 with a spring.
- Travel in arcs. Straight diagonal paths look mechanical.

## Overlap

Parts of one thing should not all move together. Offset along the object:

```js
// a line changes shape as a wave from the point that was hit, not all at once
const w = M.at(t, t0 + 0.12 * Math.abs(u - uHit), 0.32, M.ease.travel);
```

Apply the same idea to letters in a word, cards in a stack, and shadow behind object (2 frames late).

## Never fully still

A frame identical to the last one for more than 0.5 s reads as a frozen video. During holds keep one quiet thing alive: camera push of 1-3% over the hold, a 2-4 px breathing drift, a blinking cursor, grain, light moving. Then make it much smaller than the real moves, so the moves still stand out.

## Motion blur

Average several moments inside each frame (6 or more, shutter 0.5). Without it, moves under 6 frames strobe. `render.py --sub 6` does this. If fast text shows separate ghost copies, raise `--sub`.

## Camera

- One continuous camera through a connected space beats a cut between separate layouts.
- Motivate it: follow the hero, push toward what matters, pull out to reveal the joke.
- Combine at least two of push, pan, tilt, roll in a big move, and let the roll be small (2-6 degrees).

## Common mistakes

| You see | Cause | Fix |
|---|---|---|
| Floaty | Ease-out only, too long | Halve the duration, add a reaction |
| Robotic | Everything starts together | Stagger and lag |
| Cheap bounce | Same spring on everything | Spring only for light things that land |
| Nothing stands out | Constant medium motion | Quieter holds, faster hits |
