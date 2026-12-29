# motion-sound-skills

Skills that make Claude Code better at **motion design** and **sound design**, plus the tools to make a finished film: a frame-exact renderer, **1,455 free recorded sounds**, a synthesizer and mixer with 3D placement, and a review tool that measures the result. No paid services.

| Skill | What it covers |
|---|---|
| `motion-direction` | The idea, the hero, the pacing map and the storyboard, before any code |
| `motion-craft` | Easing, contact, overshoot, follow-through, camera, holds |
| `kinetic-type` | Words that act out their meaning and stay readable |
| `scene-transitions` | One scene turning into the next instead of cutting |
| `graphic-look` | Colour worlds, type pairing, scale, texture |
| `sound-design` | Layered hits, immersion, silence, music that reacts, the mix |
| `motion-sound-engine` | The build: timing sheet, film page, sound library, synthesizer, renderer |
| `motion-review` | Contact sheets, sync, loudness and the pass/fail gates |

## Install

As a plugin, inside Claude Code:

```
/plugin marketplace add TourbillonProject/motion-sound-skills
/plugin install motion-sound-skills@motion-sound-skills
```

Or copy the folders in `skills/` into `~/.claude/skills/`, and set `SOUND_LIBRARY` to this repo's `library/sounds` folder.

The tools need Python 3.9+ and a Chromium browser:

```
pip install -r requirements.txt
python -m playwright install chromium
```

## Use

Ask for the film: "Make a 20 second launch film for my app, with sound." Claude picks the skills it needs.

## Sound library

`library/sounds` has 1,455 sounds in 29 categories, with the focus on plants and the places they grow: leaves, grass, twigs, bark, seeds, fruit, soil, water, rain, wind, thunder, birds, insects, frogs, wings and paper. There are also whooshes, impacts and creaks, and about 140 tuned notes of harp, kalimba, marimba, chimes and flute.

Every sound is trimmed, levelled and catalogued with its attack time, brightness and (for instruments) its note. Open [`library/index.html`](library/index.html) in a browser to search and listen.

All of them are Creative Commons Zero recordings from Freesound, free for any use. The 581 people who made them are listed in [`library/CREDITS.md`](library/CREDITS.md).

## Examples

- [`examples/the-garden`](examples/the-garden): 26 seconds, dense and botanical. 184 library recordings placed around the listener, with no synthesis and no instruments.
- [`examples/the-line`](examples/the-line): 23 seconds, minimal. All sound synthesised.

Picture and sound both read `timing.js`, so a hit you see is the hit you hear. The fonts (Avenir Next, Baskerville) come with macOS; elsewhere, change the two font names at the top of `film.js`.

```
cd examples/the-garden
python sound.py
python ../../skills/motion-sound-engine/scripts/render.py film.html video --audio sound.wav --out the-garden.mp4
python ../../skills/motion-review/scripts/review.py the-garden.mp4 --cues timing.js
```

## Where the rules come from

Ten reels by working motion designers were studied frame by frame, and their sound measured. The notes, with credit and links, are in [`docs/sample-analysis.md`](docs/sample-analysis.md). No footage, artwork or audio from them is in this repo.

## License

Code and skills: MIT. Sounds in `library/sounds`: [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
