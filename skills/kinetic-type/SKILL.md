---
name: kinetic-type
description: Use when words appear on screen in a video or animation (titles, captions, slogans, lyrics, narration text, typographic films) or when text just fades in, sits small in the centre, is hard to read, or feels like subtitles.
---

# Kinetic type

Type is an actor. Before choosing an effect, ask what the word *does*, and make it do that.

## Make the word do its meaning

| Word | Acting |
|---|---|
| falls | the ground drops, letters hang, then follow one at a time |
| oil / water | one floats, the other sinks |
| why? | leans in, grows, demands an answer |
| clatter | letters jitter out of step with each other |
| nothing | everything around it disappears |

If a word has no action, let the *hero* act on it: push it, light it, knock a letter out, sit on it.

## Two voices

Use a pair and keep it for the whole film:
- **Connector** ("it", "was an", "and built"): small, italic or light, 25-40% of the keyword size.
- **Keyword** ("angel", "throne", "climbs"): heavy, 20-40% of frame height, tight spacing.

Contrast the families strongly: italic serif with heavy sans, script with blackletter. Two similar sans fonts look like a mistake.

## Arrivals

Give each one a reason; do not use the same one more than twice.

- **Drop and land** on a surface that reacts (squash, dip, small thud)
- **Rise with blur**: 40-80 px up, blur 12 to 0, word by word 0.12-0.25 s apart. Good for calm lines.
- **Ink in**: a pale tint first, then full colour, letter by letter
- **Ride**: letters sit on a curve and follow it, rotated to its slope
- **Typed**: uneven gaps (0.05-0.12 s), a caret, a tick for each key
- **Swap**: one word in a fixed sentence changes, the rest slides to make room

Leaving needs a cause too: flung by the next event, wiped by the hero, swallowed by the camera.

## Reading

- On screen at least 0.3 s per word after it has *stopped* moving, 0.8 s minimum. Single words inside a fast run may drop to 0.4 s if they are 6 letters or fewer and huge.
- Contrast 4.5:1 or better for anything that must be read, during the whole hold.
- Only one line should be moving while the viewer reads.
- Keep text 5% inside the edges. In 9:16 keep the top 12% and bottom 20% clear of key words, since app buttons cover them.
- Measure with the real font and fit to width; never guess a size. Wait for `document.fonts.ready`.

## Letters on a path

Position each letter by its own advance width (`measureText`), read height and slope of the path under its centre, and rotate by about 70-100% of the slope. Use the path's length, not x, when it curls back on itself.

- Keep the word readable: one wave should be about as long as the word, with height under a third of the letters. Short, steep waves scramble it.
- Where letters dip below a surface (g, p, y), draw them again clipped to the surface in the background colour. They stay readable and look printed.
- Text that arrives while its path is still changing shape comes out scrambled. Let the path settle first (0.06 s is enough).
