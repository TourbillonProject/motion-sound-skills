"""Render a film page (one that defines window.FILM and window.shoot, see motion.js) to stills or MP4.

  python render.py film.html stills 0 1.2 4.0 --out stills       individual frames
  python render.py film.html sheet --start 4 --end 6 --n 24       contact sheet (look at this before every full render)
  python render.py film.html video --audio sound.wav --out film.mp4 [--fps 30] [--sub 6] [--workers 3]
needs: playwright (+ chromium), numpy, pillow, imageio-ffmpeg
"""
import argparse, base64, io, pathlib, shutil, subprocess, sys, time
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright


def ffmpeg():
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def launch(p):
    """Playwright's own Chromium, else any other installed one: a cached build, then Chrome or Edge."""
    args = ["--force-color-profile=srgb", "--allow-file-access-from-files"]
    home = pathlib.Path.home(); roots = [home / "Library/Caches/ms-playwright", home / ".cache/ms-playwright", home / "AppData/Local/ms-playwright"]
    names = ("chrome-headless-shell", "chrome-headless-shell.exe", "headless_shell", "Google Chrome for Testing", "Chromium", "chrome", "chrome.exe")
    cached = sorted((f for r in roots if r.exists() for d in r.glob("chromium*") for f in d.glob("**/*") if f.name in names and f.is_file()), key=lambda f: ("headless" in str(f), str(f)), reverse=True)
    tries = [{}] + [{"executable_path": str(f)} for f in cached] + [{"channel": "chrome"}, {"channel": "msedge"}]; err = None
    for k in tries:
        try: return p.chromium.launch(args=args, **k)
        except Exception as e: err = err or e
    sys.exit(f"no usable Chromium found; run: python -m playwright install chromium\n{str(err)[:300]}")


class Page:
    def __init__(self, p, url):
        self.b = launch(p)
        self.pg = self.b.new_page(); self.errors = []
        self.pg.on("pageerror", lambda e: self.errors.append(str(e))); self.pg.on("console", lambda m: m.type == "error" and self.errors.append(m.text))
        self.pg.goto(url); self.pg.evaluate("window.ready")
        if self.errors: sys.exit("page error: " + "; ".join(self.errors))
        self.film = self.pg.evaluate("window.FILM"); self.canvas = bool(self.film.get("canvas")); self.pg.set_viewport_size({"width": self.film["w"], "height": self.film["h"]})
        self.cdp = self.pg.context.new_cdp_session(self.pg)

    def grab(self, t, sub=1, shutter=.5, fmt="png"):
        self.pg.evaluate(f"window.shoot({t:.6f},{sub},{shutter})")
        if self.errors: sys.exit("page error: " + "; ".join(self.errors))
        if fmt == "jpeg" and self.canvas:      # reading the canvas directly is faster than a screenshot
            return base64.b64decode(self.pg.evaluate("document.querySelector('canvas').toDataURL('image/jpeg', .98)").split(",", 1)[1])
        o = {"format": fmt, "optimizeForSpeed": True}
        if fmt == "jpeg": o = {"format": "jpeg", "quality": 98}
        return base64.b64decode(self.cdp.send("Page.captureScreenshot", o)["data"])


def main():
    a = argparse.ArgumentParser(); a.add_argument("page"); a.add_argument("mode", choices=["stills", "sheet", "video", "chunk"]); a.add_argument("times", nargs="*", type=float)
    a.add_argument("--out"); a.add_argument("--audio"); a.add_argument("--fps", type=int); a.add_argument("--sub", type=int, default=6); a.add_argument("--shutter", type=float, default=.5)
    a.add_argument("--workers", type=int, default=3); a.add_argument("--start", type=float, default=0); a.add_argument("--end", type=float)
    a.add_argument("--n", type=int, default=40); a.add_argument("--cols", type=int, default=5); a.add_argument("--f0", type=int); a.add_argument("--f1", type=int); a.add_argument("--crf", type=int, default=20)
    a = a.parse_args(); url = pathlib.Path(a.page).resolve().as_uri(); FF = ffmpeg()
    if a.mode in ("stills", "sheet"):
        with sync_playwright() as p:
            pg = Page(p, url); W, H = pg.film["w"], pg.film["h"]
            if a.mode == "stills":
                out = pathlib.Path(a.out or "stills"); out.mkdir(parents=True, exist_ok=True)
                for t in a.times: (out / f"t_{t:06.2f}.png").write_bytes(pg.grab(t, a.sub, a.shutter))
            else:
                end = a.end or pg.film["dur"]; cw = 1600 // a.cols; ch = round(cw * H / W); im = Image.new("RGB", (cw * a.cols, ch * -(-a.n // a.cols))); d = ImageDraw.Draw(im)
                for k in range(a.n):
                    t = a.start + (end - a.start) * k / max(1, a.n - 1); x, y = k % a.cols * cw, k // a.cols * ch
                    im.paste(Image.open(io.BytesIO(pg.grab(min(t, pg.film["dur"] - .001), a.sub, a.shutter, "jpeg"))).resize((cw, ch), Image.BILINEAR), (x, y)); d.rectangle([x, y, x + 40, y + 12], fill=(0, 0, 0)); d.text((x + 3, y), f"{t:.2f}", fill=(0, 255, 90))
                im.save(a.out or "sheet.png")
            pg.b.close()
        return
    if a.mode == "chunk":
        with sync_playwright() as p:
            pg = Page(p, url); fps = a.fps
            enc = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(fps), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", str(a.crf), "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", a.out], stdin=subprocess.PIPE)
            for f in range(a.f0, a.f1): enc.stdin.write(pg.grab(f / fps, a.sub, a.shutter, "jpeg"))
            enc.stdin.close(); code = enc.wait(); pg.b.close()
        sys.exit(code)
    with sync_playwright() as p:
        pg = Page(p, url); film = pg.film; pg.b.close()
    fps = a.fps or film["fps"]; end = a.end or film["dur"]; f0, f1 = round(a.start * fps), round(end * fps); out = pathlib.Path(a.out or "film.mp4").resolve(); parts = out.parent / (out.stem + "_parts"); parts.mkdir(parents=True, exist_ok=True)
    t0 = time.time(); ed = [f0 + round((f1 - f0) * i / a.workers) for i in range(a.workers + 1)]; ps = []
    for i in range(a.workers):
        ps.append(subprocess.Popen([sys.executable, __file__, a.page, "chunk", "--fps", str(fps), "--sub", str(a.sub), "--shutter", str(a.shutter), "--crf", str(a.crf), "--f0", str(ed[i]), "--f1", str(ed[i + 1]), "--out", str(parts / f"{i}.mp4")]))
    if any([q.wait() for q in ps]): sys.exit("a render worker failed")
    (parts / "list.txt").write_text("".join(f"file '{i}.mp4'\n" for i in range(a.workers)))
    cmd = [FF, "-y", "-loglevel", "error", "-f", "concat", "-i", str(parts / "list.txt")]
    if a.audio: cmd += ["-ss", str(a.start), "-t", str(end - a.start), "-i", a.audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "320k"]
    subprocess.run(cmd + ["-c:v", "copy", "-movflags", "+faststart", str(out)], check=True); shutil.rmtree(parts)
    print(f"wrote {out} ({f1 - f0} frames in {time.time() - t0:.0f}s)")


main()
