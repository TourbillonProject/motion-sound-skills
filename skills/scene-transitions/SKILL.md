---
name: scene-transitions
description: Use when moving from one scene, shot or screen to the next in a video, or when a sequence feels like slides, uses crossfades or hard cuts between unrelated layouts, or loses the viewer between scenes.
---

# Scene transitions

**Something from the old scene must build the new one.** Write each join as "[thing in A] becomes [thing in B]". If you cannot, the scenes are not connected yet.

## Kinds of join

| Join | How | Length |
|---|---|---|
| Shape becomes shape | an O in the headline becomes the ring of the logo; a line becomes a horizon | 0.3-0.5 s |
| Object grows into the world | a red circle behind the subject swells until it *is* the next background | 0.3-0.45 s |
| Through | push into a pupil, a window, a letter's counter; arrive on the far side | 0.4-0.8 s |
| Hero carries us | hero falls, jumps or is thrown out of frame and lands in the next world | 0.4-1 s |
| Colour wave | the new palette spreads as a circle from the point of impact | 0.25-0.45 s |
| Pull back | the scene turns out to be a card, print or screen among others; move to the next | 0.8-1.2 s |
| Match cut | same shape, same place, new subject, on a beat | 1 frame |
| Whip | fast blurred pan; both sides move the same way at the same speed | 0.2-0.35 s |

## Rules

1. Both sides move in the same direction at the join. Old shot accelerates out, new shot decelerates in.
2. The eye should already be where the next focus appears.
3. The next text starts while the transition is finishing (overlap 0.1-0.2 s), never after a gap.
4. Main joins land on a beat, and each has its own sound (see **sound-design**).
5. Use 2 or 3 kinds per film. Repeat one so it becomes the film's habit, and save one special join for the turn.
6. Hard cuts are for runs: 3 or more quick shots, each on a beat. A single unmotivated cut looks like an error.

## Building a colour wave

Give each scene its own background *and* letters. Draw the old scene whole, clip to a circle growing from the point of impact, draw the new scene inside it, then draw the hero once over both. The wave wipes the old words, and the hero never breaks. Objects thrown by the hit should be drawn in the new scene too, or they vanish the instant they are thrown.

## Callbacks

Bring back earlier objects near the end: a quick replay of every scene at 0.25 s each, or all of them gathered in one place. It costs little and makes the film feel planned.

## Check

Render the join alone at 20 or more frames: `render.py film.html sheet --start 3.9 --end 4.6 --n 24`. Every frame should look intentional. A frame that is empty, half-covered or shows two unrelated layouts means the join is broken.
