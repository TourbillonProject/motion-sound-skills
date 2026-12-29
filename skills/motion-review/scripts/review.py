"""Look at and listen to a rendered video, so problems are measured instead of guessed.

usage: python review.py VIDEO [--out DIR] [--cues timing.js] [--start S] [--end S] [--frames 40] [--cols 8]

writes to --out:
  sheet.png      contact sheet with timestamps
  timeline.png   motion energy (top) over spectrogram and loudness (bottom), same time axis
  report.json    every number; a summary is also printed
needs: numpy, pillow, imageio-ffmpeg (or ffmpeg on PATH)
"""
import argparse, json, pathlib, re, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw

SR = 48000


def ffmpeg():
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


FF = ffmpeg()


def probe(path):
    txt = subprocess.run([FF, "-hide_banner", "-i", str(path)], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", txt).groups()
    w, hh = re.search(r"Video:.*?(\d{3,5})x(\d{3,5})", txt).groups()
    fps = float(re.search(r"([\d.]+) fps", txt).group(1))
    return int(h) * 3600 + int(m) * 60 + float(s), int(w), int(hh), fps, "Audio:" in txt


def frames(path, w, h, fps, t0, t1):
    raw = subprocess.run([FF, "-loglevel", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", str(path),
                          "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def audio(path, t0, t1):
    raw = subprocess.run([FF, "-loglevel", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", str(path),
                          "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def loudness(path):
    txt = subprocess.run([FF, "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr.split("Summary:")[-1]
    g = lambda p: (lambda m: float(m.group(1)) if m else None)(re.search(p, txt))
    return dict(lufs=g(r"I:\s+(-?[\d.]+)"), lra=g(r"LRA:\s+(-?[\d.]+)"), true_peak=g(r"Peak:\s+(-?[\d.]+)"))


def spans(mask, dt, min_len, off=0.0):
    out, i = [], 0
    while i < len(mask):
        if mask[i]:
            j = i
            while j < len(mask) and mask[j]:
                j += 1
            if (j - i) * dt >= min_len:
                out.append([round(off + i * dt, 2), round(off + j * dt, 2)])
            i = j
        else:
            i += 1
    return out


def stft(x, n=2048, hop=480):
    x = np.concatenate([np.zeros(n // 2, np.float32), x, np.zeros(n, np.float32)])
    k = (len(x) - n) // hop
    idx = np.arange(n)[None] + hop * np.arange(k)[:, None]
    return np.abs(np.fft.rfft(x[idx] * np.hanning(n), axis=1)), hop / SR


def onsets(S, dt):
    flux = np.concatenate([[0], np.maximum(0, np.diff(np.log1p(20 * S), axis=0)).sum(1)])
    out, r = [], int(.25 / dt)
    for i in range(1, len(flux) - 1):
        w = flux[max(0, i - r):i + r]
        if flux[i] > w.mean() + 1.5 * w.std() and flux[i] == flux[max(0, i - 4):i + 5].max():
            out.append(i * dt)
    return np.array(out), flux


def load_cues(p):
    s = pathlib.Path(p).read_text()
    d = json.loads(s[s.index("{"):s.rindex("}") + 1])
    return [(c["t"], c.get("name", c.get("sound", "?"))) for c in d["cues"] if c.get("sync", True)]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("video"); a.add_argument("--out", default="review"); a.add_argument("--cues")
    a.add_argument("--start", type=float, default=0); a.add_argument("--end", type=float)
    a.add_argument("--frames", type=int, default=40); a.add_argument("--cols", type=int, default=8)
    a = a.parse_args()
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    dur, W, H, fps, has_audio = probe(a.video)
    t0, t1 = a.start, min(a.end or dur, dur)
    rep = dict(video=str(a.video), size=[W, H], fps=fps, duration=dur, window=[t0, t1])

    # ---- picture
    f30 = min(30, fps); sw = 240 if W >= H else 136; sh = round(sw * H / W / 2) * 2
    F = frames(a.video, sw, sh, f30, t0, t1)
    d = np.abs(np.diff(F.astype(np.int16), axis=0)).mean((1, 2, 3)); dt = 1 / f30
    d = np.concatenate([[d[0]], d])
    med = np.array([np.median(d[max(0, i - 6):i + 7]) for i in range(len(d))])
    cuts = [i for i in range(1, len(d)) if d[i] > 14 and d[i] > 4 * med[i] + 4]
    rep["hard_cuts"] = [round(t0 + i * dt, 2) for i in cuts]
    rep["frozen"] = spans(d < .12, dt, .5, t0)
    rep["motion_contrast"] = round(float(np.percentile(d, 95) / (np.percentile(d, 25) + .3)), 1)
    lum = F.mean((1, 2, 3)) / 255
    rep["luma_range"] = [round(float(lum.min()), 2), round(float(lum.max()), 2)]
    n = a.frames; cw = 1600 // a.cols; ch = round(cw * H / W)
    G = frames(a.video, cw, ch, f30, t0, t1)
    sheet = Image.new("RGB", (cw * a.cols, ch * -(-n // a.cols))); dr = ImageDraw.Draw(sheet)
    for k in range(n):
        i = min(len(G) - 1, round(k * (len(G) - 1) / max(1, n - 1)))
        x, y = k % a.cols * cw, k // a.cols * ch
        sheet.paste(Image.fromarray(G[i]), (x, y)); dr.rectangle([x, y, x + 38, y + 12], fill=(0, 0, 0))
        dr.text((x + 3, y), f"{t0 + i * dt:.2f}", fill=(0, 255, 90))
    sheet.save(out / "sheet.png")

    # ---- sound
    w = 1600; img = Image.new("RGB", (w, 760), (12, 12, 14)); dr = ImageDraw.Draw(img); T = t1 - t0
    X = lambda t: (t - t0) / T * w
    if has_audio:
        A = audio(a.video, t0, t1); m = A.mean(1); S, adt = stft(m); ons, _ = onsets(S, adt)
        hop = int(SR * .02); r = np.sqrt((A[:len(A) // hop * hop].reshape(-1, hop, 2) ** 2).mean((1, 2)) + 1e-12); db = 20 * np.log10(r)
        rep.update(loudness(a.video)); rep["silences"] = spans(db < -50, .02, .12, t0)
        rep["rms_p10_p50_p95"] = [round(float(v), 1) for v in np.percentile(db, [10, 50, 95])]
        fr = np.fft.rfftfreq(2048, 1 / SR); E = (S ** 2).sum(0)
        rep["energy_share"] = {k: round(float(E[(fr >= lo) & (fr < hi)].sum() / E.sum()), 3) for k, lo, hi in
                               [("sub<80", 0, 80), ("low80-250", 80, 250), ("mid250-2k", 250, 2000), ("pres2-6k", 2000, 6000), ("air>6k", 6000, 24000)]}
        P = S[:, 3:320] ** 2; loud = P.sum(1) > np.percentile(P.sum(1), 30); top = np.sort(P[loud], 1)[:, -5:].sum(1) / (P[loud].sum(1) + 1e-9)
        rep["pure_tone_share"] = round(float(top.mean()), 2)          # how much of the sound is a few clean pitches
        side = (A[:, 0] - A[:, 1]) / 2; mid = m
        rep["stereo_side_share"] = round(float((side ** 2).sum() / ((side ** 2).sum() + (mid ** 2).sum() + 1e-9)), 2)
        rep["onsets_per_s"] = round(len(ons) / T, 1)
        ys = 30 * (600 ** (1 - np.arange(420) / 420)); kk = np.clip(ys * 2048 / SR, 0, 1023).astype(int)
        cols = np.clip(np.arange(w) / w * len(S), 0, len(S) - 1).astype(int)
        v = np.clip((20 * np.log10(S[cols][:, kk].T + 1e-6) + 45) / 90, 0, 1)
        img.paste(Image.fromarray((np.stack([np.minimum(1, v * 1.8), np.clip(v * 1.9 - .7, 0, 1), np.clip(np.sin(v * 3.1) * .7, 0, 1)], -1) * 255).astype(np.uint8)), (0, 200))
        dr.line([(i / len(db) * w, 640 + min(110, -v2 * 2)) for i, v2 in enumerate(db)], fill=(255, 230, 0))
        for f in (60, 150, 500, 1000, 4000, 10000):
            dr.text((2, 200 + 420 * (1 - np.log(f / 30) / np.log(600))), str(f), fill=(255, 255, 255))
        events = load_cues(a.cues) if a.cues else [(t0 + i * dt, "motion peak") for i in range(2, len(d) - 2)
                                                  if d[i] == d[max(0, i - 7):i + 8].max() and d[i] > 2.2 * np.median(d) + 1]
        events = [e for e in events if t0 <= e[0] <= t1]; off = []
        for t, name in events:
            k = np.abs(ons + t0 - t).argmin() if len(ons) else None
            off.append((round(t, 2), name, round(float(ons[k] + t0 - t), 3) if k is not None else None))
        good = [o for o in off if o[2] is not None and abs(o[2]) <= .07]
        rep["sync"] = dict(events=len(off), within_70ms=len(good), missed=[o for o in off if o not in good][:30])
    pk = d.max() + 1e-6
    dr.line([(X(t0 + i * dt), 190 - 175 * v2 / pk) for i, v2 in enumerate(d)], fill=(90, 220, 255), width=2)
    for c in rep["hard_cuts"]:
        dr.line([(X(c), 0), (X(c), 200)], fill=(255, 70, 70))
    for s in range(int(np.ceil(t0)), int(t1) + 1):
        dr.line([(X(s), 0), (X(s), 760)], fill=(70, 70, 80)); dr.text((X(s) + 3, 622), str(s), fill=(0, 255, 90))
    img.save(out / "timeline.png")
    (out / "report.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep))


main()
