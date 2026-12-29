How `library/sounds` was built, in order. Only needed to change or extend the library.

1. `1_pick.py` chooses CC0 clips per category from the FSD50K metadata (title and description must match, with a deny list). Run it, and `2_get.py`, inside a folder holding the FSD50K metadata JSON and label files.
2. `2_get.py` downloads the chosen clips into `raw/`.
3. `3_clean.py raw OUT` splits, trims, levels and encodes them, and writes `catalog.json`.
4. `4_tune.py OUT ../../skills/motion-sound-engine/scripts` finds the musical note of every pitched sound.
5. `5_pages.py` rewrites `CREDITS.md` and the browser page data.
