"""writes library/CREDITS.md and library/catalog.js (data for library/index.html) from the catalogue"""
import json, pathlib, collections
R = pathlib.Path(__file__).resolve().parents[2] / "library"; C = json.loads((R / "sounds/catalog.json").read_text())
for e in C: e["by"] = e["by"].split("@")[0] or "unknown"      # some usernames are email addresses
assert all("zero" in e["license"].lower() or "cc0" in e["license"].lower() for e in C), "a sound is not CC0"
missing = [e["file"] for e in C if not (R / "sounds" / e["file"]).exists()]; assert not missing, missing[:5]
(R / "catalog.js").write_text("window.CATALOG=" + json.dumps([{k: e.get(k) for k in ("file", "category", "group", "kind", "dur", "title", "tags", "by", "source", "note", "tuned")} for e in C], ensure_ascii=False, separators=(",", ":")))
g = collections.defaultdict(dict)
for e in C: g[e["by"]][e["source"]] = e["title"]
esc = lambda s: s.replace("|", "\\|").replace("[", "(").replace("]", ")").replace("\n", " ")
o = ["# Sound credits", "", f"{len(C)} sounds, cut from {len({e['source'] for e in C})} recordings by {len(g)} people on [Freesound](https://freesound.org). Every recording was released by its maker under [Creative Commons Zero](https://creativecommons.org/publicdomain/zero/1.0/), so credit is not required. They earned it anyway.", "",
     "The clips were found through FSD50K: E. Fonseca, X. Favory, J. Pons, F. Font, X. Serra, *FSD50K: an open dataset of human-labeled sound events*, 2020, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), <https://zenodo.org/records/4060432>. Changes made here: trimmed, split, levelled, mixed to mono and re-encoded.", ""]
o += [f"- **{esc(b)}**: " + ", ".join(f"[{esc(t)[:50]}]({s})" for s, t in v.items()) for b, v in sorted(g.items(), key=lambda q: q[0].lower())]
(R / "CREDITS.md").write_text("\n".join(o) + "\n"); print(len(C), "sounds ok")
