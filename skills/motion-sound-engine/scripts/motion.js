/* motion.js: small, dependency-free helpers for films drawn as a pure function of time.
   Everything takes t in seconds and returns a value, so any frame can be rendered on its own. */
(() => {
  const M = {};
  M.clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  M.lerp = (a, b, p) => a + (b - a) * p;
  M.map = (x, a, b, c, d) => c + (d - c) * M.clamp((x - a) / (b - a));

  /* ---- easing. Name the job, not the curve: enter, leave, travel, snap, fall. ---- */
  M.bez = (x1, y1, x2, y2) => p => {
    if (p <= 0) return 0; if (p >= 1) return 1;
    let lo = 0, hi = 1, s = p;
    for (let i = 0; i < 22; i++) {
      const x = 3 * (1 - s) ** 2 * s * x1 + 3 * (1 - s) * s * s * x2 + s ** 3;
      if (x < p) lo = s; else hi = s; s = (lo + hi) / 2;
    }
    return 3 * (1 - s) ** 2 * s * y1 + 3 * (1 - s) * s * s * y2 + s ** 3;
  };
  M.ease = {
    linear: p => p,
    enter: M.bez(.16, 1, .3, 1),      // arrives fast, settles long
    leave: M.bez(.7, 0, .84, 0),      // gathers, then gone
    travel: M.bez(.76, 0, .18, 1),    // camera and morphs: slow, very fast, slow
    snap: M.bez(.2, 1.4, .35, 1),     // small overshoot
    fall: p => p * p,                 // gravity
    soft: M.bez(.45, 0, .55, 1),
  };
  /* progress 0..1 of a move that starts at t0 and lasts d */
  M.at = (t, t0, d, e = M.ease.enter) => e(M.clamp((t - t0) / d));
  /* keyframes: [[time, value, easeIntoThisKey], ...] */
  M.track = (t, keys) => {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) {
      const [a, va] = keys[i - 1], [b, vb, e] = keys[i];
      return M.lerp(va, vb, (e || M.ease.travel)((t - a) / (b - a)));
    }
    return keys[keys.length - 1][1];
  };
  /* 0 -> 1 with real overshoot. f = wobbles per second, z = damping (0.2 loose, 0.6 firm) */
  M.spring = (t, f = 3, z = .35) => {
    if (t <= 0) return 0; const w = 2 * Math.PI * f, d = w * Math.sqrt(1 - z * z);
    return 1 - Math.exp(-z * w * t) * (Math.cos(d * t) + z * w / d * Math.sin(d * t));
  };
  /* ringing after a hit: starts at 0, swings, dies */
  M.ring = (t, f = 5, decay = 5) => t <= 0 ? 0 : Math.sin(2 * Math.PI * f * t) * Math.exp(-decay * t);
  /* instant 1, then decays: flashes, shake size, glow */
  M.hit = (t, decay = 8) => t < 0 ? 0 : Math.exp(-decay * t);
  M.rand = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  M.noise = (x, seed = 0) => { const i = Math.floor(x), f = x - i, s = f * f * (3 - 2 * f); return M.lerp(M.rand(i + seed * 57), M.rand(i + 1 + seed * 57), s) * 2 - 1; };
  M.rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  M.mix = (a, b, p) => { const A = M.rgb(a), B = M.rgb(b); return '#' + A.map((v, i) => Math.round(M.lerp(v, B[i], M.clamp(p))).toString(16).padStart(2, '0')).join(''); };

  /* ---- film: canvas + preview + frame-exact capture ----
     M.film({w,h,fps,dur,draw(ctx,t),post(ctx,t,frame),audio})
     draw is called several times per frame and averaged (motion blur); post once (grain, captions). */
  M.film = o => {
    const c = Object.assign(document.createElement('canvas'), { width: o.w, height: o.h }), x = c.getContext('2d', { alpha: false });
    const b = Object.assign(document.createElement('canvas'), { width: o.w, height: o.h }), bx = b.getContext('2d', { alpha: false });
    document.body.style.cssText = 'margin:0;background:#000;overflow:hidden'; c.style.cssText = 'display:block;width:100vw;height:100vh;object-fit:contain'; document.body.append(c);
    window.FILM = { w: o.w, h: o.h, fps: o.fps, dur: o.dur, canvas: true };
    window.shoot = (t, sub = 1, shutter = .5) => {
      for (let i = 0; i < sub; i++) {
        const g = sub > 1 ? bx : x; g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
        g.save(); o.draw(g, Math.max(0, t + ((i + .5) / sub - .5) * shutter / o.fps)); g.restore();
        if (sub > 1) { x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1 / (i + 1); x.globalCompositeOperation = 'source-over'; x.drawImage(b, 0, 0); x.globalAlpha = 1; }
      }
      if (o.post) { x.save(); o.post(x, t, Math.round(t * o.fps)); x.restore(); }
    };
    window.ready = document.fonts.ready;
    if (!navigator.webdriver) {           // opened by a person: play with sound, click to restart
      const a = o.audio ? new Audio(o.audio) : null; let s = performance.now();
      const go = () => { s = performance.now(); if (a) { a.currentTime = 0; a.play(); } }; addEventListener('click', go);
      const loop = () => { const t = a && !a.paused ? a.currentTime : (performance.now() - s) / 1000; shoot(t % o.dur); requestAnimationFrame(loop); }; loop();
    }
  };
  /* print grain: a few noise tiles, a new one each frame */
  M.grain = (w, h, n = 4) => { const tiles = [...Array(n)].map((_, k) => { const c = new OffscreenCanvas(512, 512), x = c.getContext('2d'), d = x.createImageData(512, 512); let s = 1234 + k * 999; for (let i = 0; i < d.data.length; i += 4) { s = (s * 16807) % 2147483647; const v = 128 + ((s & 255) - 128) * .9; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } x.putImageData(d, 0, 0); return c; });
    return (ctx, frame, amount = .12) => { ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = amount; const c = tiles[frame % n], ox = -Math.floor(M.rand(frame) * 256), oy = -Math.floor(M.rand(frame + 9) * 256); for (let y = oy; y < h; y += 512) for (let x = ox; x < w; x += 512) ctx.drawImage(c, x, y); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; }; };
  window.M = M;
})();
