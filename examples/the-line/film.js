/* The Line: one vermilion line is the hero; every scene is the same line doing something else.
   Everything is a pure function of time. Contact moments sit exactly on timing.js. */
const { clamp, lerp, ease, at, track, spring, ring, hit, mix, noise } = M, T = TIMING.T, W = 1920, H = 1080, X0 = -200, X1 = 2120, N = 330, RED = '#FF4326';
const WORLD = {
  ink: ['#101418', '#1B232B', '#F3EEE3'], yellow: ['#FFC928', '#F2A900', '#14181C'], mint: ['#BFE6DC', '#0F5C4E', '#0B3D34'], pink: ['#F7C8D6', '#7A1F4B', '#5A1235'],
  lilac: ['#F4F1FF', '#2B1B6B', '#2B1B6B'], sky: ['#8FD0FF', '#0B3A8C', '#082A66'], lime: ['#D7F06B', '#2F4A12', '#24390D'], grey: ['#D9D9D9', '#D0D0D0', '#7C7C7C'],
};
const KEY = '900 100px "Avenir Next"', CON = 'italic 400 100px Baskerville', xu = u => lerp(X0, X1, u), gauss = (x, w) => Math.exp(-x * x / (w * w));

/* ---- type: words are laid out once, then every letter stands on the line ---- */
const meas = document.createElement('canvas').getContext('2d'), cache = {};
function layout(parts, x, width, align = .5) {                       // parts: [text, font, relative size]
  const id = JSON.stringify([parts, x, width, align]); if (cache[id]) return cache[id];
  let cx = 0; const L = []; parts.forEach(([s, f, k], w) => { meas.font = f; [...s].forEach((c, i) => { const a = meas.measureText(s.slice(0, i)).width * k / 100, b = meas.measureText(s.slice(0, i + 1)).width * k / 100; if (c !== ' ') L.push({ c, f, k, w, x: cx + (a + b) / 2, i }); }); cx += meas.measureText(s).width * k / 100; });
  const q = width / cx; L.forEach(l => { l.x = x - width * align + l.x * q; l.size = l.k * q; }); return cache[id] = L;
}
function glyph(g, l, x, y, rot = 0, sx = 1, sy = 1) { g.save(); g.translate(x, y); g.rotate(rot); g.scale(sx * l.size / 100, sy * l.size / 100); g.font = l.f; g.textAlign = 'center'; g.fillText(l.c, 0, 0); g.restore(); }
/* a letter drops so that it touches the line exactly at `land`, then squashes and settles */
function stand(g, l, t, land, yAt, o = {}) {
  const fallD = o.d || .2; if (t < land - fallD) return; const p = clamp((t - land + fallD) / fallD), x = l.x + (o.dx || 0), s = .3 * hit(t - land, 9) * Math.cos((t - land) * 24) * (t >= land);
  const y = yAt(x), rot = Math.atan((yAt(x + 14) - yAt(x - 14)) / 28) * (o.lean ?? .85), st = t < land ? .22 * p : 0;
  glyph(g, l, x, y - 6 - (1 - ease.fall(p)) * 860, rot, 1 + s * .8 - st * .5, 1 - s + st);
}

/* ---- shapes: y (and for the loop, x) of the line at position u, scene time t ---- */
const Y = 690, dent = (x, t, list) => list.reduce((s, [x0, t0, a, w = 190]) => s + a * gauss(x - x0, w) * ring(t - t0, 4.6, 6), 0);
const vib = (u, t, A, decay = 1.3) => { if (t < 0) return 0; const v = clamp((u + .086 * 0 - .086) / .828), e = Math.exp(-decay * t); return A * e * (Math.sin(Math.PI * v) * Math.cos(2 * Math.PI * 4.5 * t) + .45 * Math.exp(-1.2 * t) * Math.sin(3 * Math.PI * v) * Math.cos(2 * Math.PI * 9 * t) + .2 * Math.exp(-2 * t) * Math.sin(6 * Math.PI * v) * Math.cos(2 * Math.PI * 13 * t)); };
const stair = (x, t) => { const s = 240, j = clamp(Math.floor(x / s), 0, 7), f = x - j * s, h = k => { let v = 0; for (let i = 1; i <= k; i++) v += spring(t - i * .125, 4.5, .5) * (t >= i * .125); return v; }; const up = j < 7 && x > 0 ? M.map(f, s - 14, s, 0, 1) : 0; return 890 - 74 * lerp(h(j), h(Math.min(7, j + 1)), up); };
const R = 262, LC = 960, LY = 850, LT = (X1 - X0) + 2 * Math.PI * R;
const loopAt = s => { const a = LC - X0; if (s < a) return [X0 + s, LY, 0]; if (s < a + 2 * Math.PI * R) { const q = (s - a) / R; return [LC + R * Math.sin(q), LY - R + R * Math.cos(q), -q]; } return [s - 2 * Math.PI * R + X0, LY, 0]; };
const qrs = d => -gauss(d, 20) + .42 * gauss(d - 44, 18) + .22 * gauss(d + 42, 20) - .16 * gauss(d - 150, 46);
const lev = (x, t) => { const f = LEVELS[clamp(Math.round((t - LEVELS_T0) * 60), 0, LEVELS.length - 1)], b = clamp(Math.abs(x - 960) / 1000) * 23, i = Math.floor(b), v = lerp(f[i], f[Math.min(23, i + 1)], b - i); return v ** 2.4; };

const grabY = t => track(t, [[T.grab, 0], [T.hush, 178, ease.soft]]), grabD = t => t < T.release ? grabY(t) + (t > T.hush ? 0 : 1) * clamp((t - T.grab) / 1.7) * 4 * noise(t * 34) + (t > T.hush ? 2.5 * Math.sin(t * 190) : 0) : 0;
const pulled = (x, t) => { const d = Math.abs(x - 960), k = Math.sqrt(d * d + 900) - 30; return grabD(t) * Math.max(0, 1 - k / 1040); };

const introL = () => layout(['This ', 'is ', 'a ', 'line.'].map((s, i) => [s, i < 3 ? CON : KEY, i < 3 ? 1.12 : 1.4]), 960, 1480);
const fling = (g, l, q) => { const d = l.x - 960; glyph(g, l, l.x - d * .15 + d * 1.7 * q, 800 - Math.abs(d) * .12 - (2700 + 700 * M.rand(l.x)) * q + 900 * q * q, q * (d > 0 ? 1 : -1) * (3 + 5 * M.rand(l.x + 5)), 1 + q * .8, 1 + q * .8); };   // thrown by the string
/* ---- scenes: start time, world, where the colour wave starts, line, letters ---- */
const word = (a, b, x, w, ka = 1, kb = 1.75, al = .5) => layout([[a + ' ', CON, ka], [b, KEY, kb]], x, w, al);
const S = [
  { t0: 0, w: 'ink', y: (x, t) => Y + dent(x, t, INTRO) + pulled(x, t), text(g, t, yAt) {
      const L = introL(), rel = t - T.release;
      for (const l of L) if (rel < 0) { const pull = (960 - l.x) * .15 * clamp(grabD(t) / 178) ** 1.4; stand(g, l, t, T.intro[l.w], yAt, { dx: pull, lean: 1 }); }
        else fling(g, l, rel);
      if (t > T.grab - .25 && rel < 0) { const p = at(t, T.grab - .25, .35, ease.snap), y = Y + grabD(t); g.beginPath(); g.arc(960, y, 25 * p, 0, 7); g.fillStyle = WORLD.ink[2]; g.fill(); g.lineWidth = 11; g.strokeStyle = RED; g.stroke(); g.fillStyle = WORLD.ink[2];
        for (const l of layout([['Pull ', CON, 1], ['it.', KEY, 1]], 960, 270)) glyph(g, l, l.x, y + 128 + (1 - p) * 60, 0, p, p); } } },
  { t0: T.release, w: 'yellow', o: [960, 868], y: (x, t) => Y + 30 + vib((x - X0) / (X1 - X0), t, 235) + vib((x - X0) / (X1 - X0), t - (T.now[3] - 4), 58, 1.7) + dent(x, t + 4, NOW), text(g, t, yAt) { if (t < .7) for (const l of introL()) fling(g, l, t); for (const l of nowL()) stand(g, l, t + 4, T.now[l.w], yAt); } },
  { t0: T.climbs, w: 'mint', o: [120, 890], y: stair, text(g, t, yAt) { [...'itclimbs'].forEach((c, i) => { const con = i < 2, l = { c, f: con ? CON : KEY, size: con ? 250 : 262, x: 120 + i * 240 - 8 }; stand(g, l, t, i * .125, yAt, { d: .15, lean: 0 }); }); } },
  { t0: T.falls, w: 'pink', o: [960, 420], y: (x, t) => t < .5 ? 430 + 470 * ease.fall(clamp(t / .5)) : 900 - 95 * Math.abs(Math.sin(Math.PI * (t - .5) / .3)) * Math.exp(-6 * (t - .5)) + dent(x, t, FALL), text(g, t, yAt) {
      for (const l of fallL()) { const land = l.w ? .56 + l.i * .05 : .5, go = land - .22, y0 = 430, p = clamp((t - go) / (land - go)), pop = at(t, -.04, .16, ease.snap);
        if (t < land) glyph(g, l, l.x + (t < go ? 3 * noise(t * 30, l.x) * clamp(t / go) : 0), y0 - 6 + ease.fall(p) * (yAt(l.x) - y0), 0, pop * (1 - .14 * p), pop * (1 + .24 * p)); else stand(g, l, t, land, yAt); } } },
  { t0: T.beats, w: 'lilac', o: [640, 560], y: (x, t) => { let y = 720; for (const [h, a] of BEAT) if (t >= h) { const q = t - h; y += a * Math.exp(-1.5 * q) * (qrs(x - 1190 - 1500 * q) + .55 * qrs(130 - 1500 * q - x)); } return y; }, text(g, t, yAt) {
      const k = 1 + BEAT.reduce((s, [h, a]) => s + a / 300 * .15 * hit(t - h, 11), 0), pop = at(t, -.05, .14, ease.snap); g.save(); g.translate(655, 712); g.scale(k * pop, k * pop); g.translate(-655, -712); for (const l of word('it', 'beats', 655, 960)) glyph(g, l, l.x, 712); g.restore(); } },
  { t0: T.sings, w: 'sky', o: [960, 600], y: (x, t) => 700 + (30 + 52 * at(t, 0, .5)) * (1 + .16 * Math.sin(t * 36) * clamp(t * 2)) * Math.sin(2 * Math.PI * (x / 1080 - 1.15 * t)), text(g, t, yAt) { for (const l of word('it', 'sings', 960, 1180)) { const p = at(t, -.05 + l.i * .025 * l.w, .16, ease.snap), y = yAt(l.x); glyph(g, l, l.x, y - 8, Math.atan((yAt(l.x + 20) - yAt(l.x - 20)) / 40) * .75, p, p * (1 + .1 * Math.sin(t * 36 + l.x))); } } },
  { t0: T.loops, w: 'lime', o: [430, 850], loop: 1, y: () => LY, text(g, t) { const mid = track(t, [[.06, 690], [1.04, 2 * Math.PI * R + 1690, M.bez(.5, 0, .55, .93)], [1.6, 2 * Math.PI * R + 1745, ease.linear]]); for (const l of word('it', 'loops', 0, 700)) { const [x, y, a] = loopAt(mid + l.x), p = at(t, -.05, .15, ease.snap); g.save(); g.translate(x, y); g.rotate(a); glyph(g, l, 0, -8, 0, p, p); g.restore(); } } },
  { t0: T.mute, w: 'grey', cut: 1, y: x => 640 + 34 * Math.sin(Math.PI * clamp((x - X0) / (X1 - X0))), text(g, t) {      // no sound: nothing eases, nothing lands, words just appear
      const put = (parts, y, times) => { for (const l of layout(parts, 960, 620)) if (t + T.mute >= times[l.w]) glyph(g, { ...l, size: 78 }, l.x, y); }; const F = '500 100px "Avenir Next"';
      put([['Without ', F, 1], ['sound,', F, 1]], 560, T.muteWords); put([["it's ", F, 1], ['just ', F, 1], ['a ', F, 1], ['line.', F, 1]], 790, T.muteWords2); } },
  { t0: T.so[0], w: 'grey', cut: 1, y: (x, t) => Y + (-6 * hit(t, 3)) + dent(x, t + T.so[0], SO), patches: 1, text(g, t, yAt) { for (const l of soL()) stand(g, l, t + T.so[0], T.so[l.w], yAt); } },
  { t0: T.full, w: 'yellow', o: [960, 700], y: (x, t) => 810 + vib((x - X0) / (X1 - X0), t, 92, 1.7), text(g, t, yAt) { for (const l of layout([['sound.', KEY, 1]], 960, 1560)) { const s = 1 + 1.1 * hit(t, 26) + .03 * hit(t % .5, 7); const x = 960 + (l.x - 960) * s; glyph(g, l, x, yAt(l.x) - 8, 0, s, s); } } },
];
const by = n => S.find(s => s.t0 === T[n]);
['climbs', 'falls', 'beats', 'sings', 'loops'].forEach((n, i) => S.push({ ...by(n), t0: T.recall[i], rate: [5.5, 3.6, 1.36, 1, 4.4][i], off: [0, .06, 0, .25, 0][i], quick: 1 }));
S.push({ t0: T.live, w: 'ink', o: [960, 560], y: (x, t) => 560 + 250 * lev(x, t + T.live) * Math.sin(x / 9.2) * gauss(x - 960, 1050) * at(t, 0, .15), text() {} });
S.push({ t0: T.end, w: 'yellow', o: [960, 620], y: (x, t) => 650 + vib((x - X0) / (X1 - X0), t, 70, 3) + vib((x - X0) / (X1 - X0), t - (T.last - T.end), 34, 2.2), text(g, t, yAt) {
    for (const l of layout([['Motion you can ', CON, 1], ['hear.', KEY, 1.7]], 960, 1500)) stand(g, l, t, l.w ? 0 : 0, yAt, { d: .12 });
    for (const l of layout('motion + sound skills for Claude Code'.split(' ').map(s => [s + ' ', '600 100px "Avenir Next"', 1]), 960, 1120)) { const p = at(t, T.credit - T.end + l.w * .07, .25); if (p > 0) { g.globalAlpha = p; glyph(g, l, l.x, 806 + 26 * (1 - p)); g.globalAlpha = 1; } } } });
S.forEach((s, i) => s.t1 = S[i + 1] ? S[i + 1].t0 : TIMING.dur);

const nowL = () => layout([['Now ', CON, 1], ["it's ", CON, 1], ['a ', CON, 1], ['sound.', KEY, 1.65]], 960, 1640), fallL = () => word('it', 'falls', 960, 1180);
const soL = () => layout([['So ', CON, 1.1], ['give ', CON, 1.1], ['every ', CON, 1.1], ['move ', KEY, 1.15], ['a', CON, 1.1]], 960, 1560);
const mid = (L, w) => { const q = L.filter(l => l.w === w); return (q[0].x + q[q.length - 1].x) / 2; };
let INTRO, NOW, FALL, SO, BEAT = [[0, 300], [.17, 170], [.5, 300], [.67, 170]];
function prep() {                                                      // needs the fonts
  const iL = introL();
  INTRO = T.intro.map((t, i) => [mid(iL, i), t, [34, 26, 20, 58][i], 200]); NOW = T.now.map((t, i) => [mid(nowL(), i), t, [30, 30, 24, 80][i], 230]);
  FALL = fallL().map(l => [l.x, l.w ? .56 + l.i * .05 : .5, 20, 120]); SO = T.so.map((t, i) => [mid(soL(), i), t, [36, 40, 44, 54, 24][i], 190]);
}

/* ---- the line itself ---- */
const local = (s, t) => ((t - s.t0) * (s.rate || 1)) + (s.off || 0), idx = t => { let i = 0; while (S[i + 1] && t >= S[i + 1].t0) i++; return i; };
const raw = (s, u, t, ground) => s.loop && !ground ? loopAt(u * LT) : [xu(u), s.y(xu(u), local(s, t))];
function point(u, t, ground) {
  const i = idx(t), s = S[i], b = raw(s, u, t, ground); if (!i || s.cut) return b; const fast = s.quick || s.t0 === T.end, lag = fast ? 0 : .09 * Math.abs(xu(u) - s.o[0]) / 1000, p = at(t, s.t0 + lag, fast ? .06 : s.t0 === T.release ? .05 : .2); if (p >= 1) return b;
  const a = raw(S[i - 1], u, t, ground); return [lerp(a[0], b[0], p), lerp(a[1], b[1], p)];
}
const curve = (t, ground) => Array.from({ length: N + 1 }, (_, k) => point(k / N, t, ground));
const trace = (g, P, dy = 0) => { g.beginPath(); P.forEach(([x, y], k) => k ? g.lineTo(x, y + dy) : g.moveTo(x, y + dy)); };
const reader = P => x => { const q = clamp((x - X0) / (X1 - X0)) * N, i = Math.min(N - 1, Math.floor(q)); return lerp(P[i][1], P[i + 1][1], q - i); };

/* ---- sound made visible: rings through a dot field ---- */
const HITS = [...T.intro.map((t, i) => [t, 420 + i * 330, 640, .5]), [4, 960, 868, 1.6], ...T.now.map((t, i) => [t, 300 + i * 330, 690, i == 3 ? 1.1 : .5]), ...Array.from({ length: 8 }, (_, i) => [6.5 + i * .125, 120 + i * 240, 890 - 74 * i, .55]), [8, 960, 900, 1.2], [8.5, 655, 600, 1], [8.67, 655, 600, .6], [9, 655, 600, 1], [9.17, 655, 600, .6], [9.5, 960, 600, .8], [9.75, 960, 600, .6], [10, 960, 600, .6], [10.25, 960, 600, .6], [10.5, 430, 850, .6], [11.02, 960, 590, 1], ...T.so.map((t, i) => [t, 330 + i * 320, 680, .6]), [16.5, 960, 700, 1.7], [17, 960, 700, .8], ...T.recall.map(t => [t, 960, 700, .9]), [19, 960, 560, .8], [19.5, 960, 560, .8], [20, 960, 640, 1.3], [21.5, 960, 640, .7]];
function dots(g, t, w) {
  const live = HITS.filter(h => t >= h[0] && t < h[0] + 1.3); g.fillStyle = mix(WORLD[w][0], WORLD[w][2], w === 'grey' ? .1 : .2); g.beginPath();
  for (let y = 24; y < 1200; y += 48) for (let x = -24; x < 1968; x += 48) { let r = 2.1, dx = 0, dy = 0; for (const [h, hx, hy, a] of live) { const q = t - h, d = Math.hypot(x - hx, y - hy) || 1, k = a * gauss(d - 1500 * q, 120) * Math.exp(-2.2 * q); r += 9 * k; dx += (x - hx) / d * 16 * k; dy += (y - hy) / d * 16 * k; } g.moveTo(x + dx + r, y + dy); g.arc(x + dx, y + dy, Math.min(r, 15), 0, 7); }
  g.fill();
}
function world(g, i, t, G, E, w = S[i].w) {                            // sky, dots, letters, ground with echoes of where the line just was
  const [bg, gr, tx] = WORLD[w], s = S[i]; g.fillStyle = bg; g.fillRect(-300, -300, 2520, 1680); if (w !== 'grey') dots(g, t, w);
  trace(g, G); g.lineTo(X1, 1500); g.lineTo(X0, 1500); g.closePath(); g.fillStyle = gr; g.fill();
  if (w !== 'grey') E.forEach((e, k) => { trace(g, e, 0); g.lineTo(X1, 1500); g.lineTo(X0, 1500); g.closePath(); g.fillStyle = mix(gr, w === 'ink' ? '#3A4651' : bg, .07 + .05 * k); g.fill(); });
  const say = () => s.text(g, local(s, t), reader(G)); g.fillStyle = tx; say();
  if (s.w !== 'ink' && w !== 'grey') { g.save(); trace(g, G); g.lineTo(X1, 1500); g.lineTo(X0, 1500); g.closePath(); g.clip(); g.fillStyle = S[i].w === 'yellow' || w === 'yellow' ? tx : bg; say(); g.restore(); }
}
const cam = t => { let z = 1 + .012 * Math.sin(t * .9), sh = 0; if (t < 4) z += .075 * at(t, 2, 1.75, ease.soft); else z += .075 * Math.exp(-7 * (t - 4)) * Math.cos((t - 4) * 20); if (t >= 12 && t < 14.5) return [1, 0, 0];
  for (const [h, a] of [[4, 20], [5.5, 7], [8, 12], [16.5, 24], [20, 11]]) sh += a * hit(t - h, 8); z += .05 * hit(t - 16.5, 5) * (t >= 16.5) + .03 * hit(t - 20, 5); return [z, sh * noise(t * 38, 1), sh * noise(t * 38, 2)]; };

function draw(g, t) {
  if (!INTRO) prep(); const i = idx(t), s = S[i], P = curve(t), G = s.loop || (i && S[i - 1].loop) ? curve(t, true) : P, [z, cx, cy] = cam(t), E = [1, 2, 3].map(k => curve(Math.max(0, t - k * .05), true).map(([x, y]) => [x, lerp(y, 900, .18 * k) + 74 * k]));
  g.fillStyle = WORLD[s.w][0]; g.fillRect(0, 0, W, H); g.translate(960 + cx, 600 + cy); g.scale(z, z); g.translate(-960, -600);
  const wave = i && !s.cut ? at(t, s.t0, s.quick ? .14 : .5, M.bez(.2, .7, .3, 1)) : 1;
  if (wave < 1) world(g, i - 1, t, G, E);
  g.save(); if (wave < 1) { g.beginPath(); g.arc(s.o[0], s.o[1], 20 + 2100 * wave, 0, 7); g.clip(); } world(g, i, t, G, E); g.restore();
  if (s.patches) { g.save(); g.beginPath(); T.so.forEach((h, k) => { if (t >= h) { const r = [210, 250, 300, 360, 420][k] * spring(t - h, 2.6, .5) + 30 * hit(t - h, 6); g.moveTo(SO[k][0] + r, 620); g.arc(SO[k][0], 620, r, 0, 7); } }); g.clip(); world(g, i, t, G, E, 'yellow'); g.restore(); }
  if (wave < 1 && !s.quick) { g.beginPath(); g.arc(s.o[0], s.o[1], 20 + 2100 * wave, 0, 7); g.lineWidth = 26 * (1 - wave) + 2; g.strokeStyle = '#FFF8EA'; g.globalAlpha = .8 * (1 - wave); g.stroke(); g.globalAlpha = 1; }
  /* hero */
  const mute = t >= T.mute && t < T.so[0], back = t >= T.so[0] && t < T.full ? T.so.filter(h => t >= h).length / 5 : 1, w = mute ? 3 : lerp(4, 17, back) + 13 * (hit(t - 4, 6) + hit(t - 16.5, 6) + .5 * hit(t - 8, 8) + .5 * hit(t - 20, 7));
  const tip = t < 1.15 ? track(t, [[0, .36], [1.1, 1, ease.soft]]) : 1; g.lineJoin = g.lineCap = 'round'; g.lineWidth = w; g.strokeStyle = mute ? '#8E8E8E' : mix('#8E8E8E', RED, back); const Q = tip < 1 ? P.slice(0, Math.ceil(tip * N)) : P; trace(g, Q); g.stroke();
  if (tip < 1) { const e = Q[Q.length - 1]; g.beginPath(); g.arc(e[0], e[1], 17, 0, 7); g.fillStyle = WORLD.ink[2]; g.fill(); }
  if (s.t0 === 0 && t > T.grab - .25) { const p = at(t, T.grab - .25, .35, ease.snap), y = Y + grabD(t); g.beginPath(); g.arc(960, y, 23 * p, 0, 7); g.fillStyle = WORLD.ink[2]; g.fill(); g.lineWidth = 11; g.stroke(); }
}
const grain = M.grain(W, H);
M.film({ w: W, h: H, fps: 30, dur: TIMING.dur, draw, post: (g, t, f) => (t < T.mute || t >= T.so[0]) && grain(g, f >> 1, .1), audio: 'sound.wav' });
