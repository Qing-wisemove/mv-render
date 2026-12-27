/* 有桃花 · 场景：灯会小城全景、长街、拱桥、月下沙丘、院门 */
(() => {
'use strict';
const M = MV.M, W = 1920, H = 1080, TAU = Math.PI * 2, TH = window.TH, P = TH.P;
const { clamp, lerp, smooth, hash, noise, ease } = M, { glow, blob, rgba, mix } = TH;

// 一座翘檐的屋子（剪影）：x 中心，base 地面
const house = TH.house = (g, x, base, w, h, rh, col, o = {}) => {
  const e = o.eave ?? w * .16, up = o.up ?? rh * .22, rw = o.ridge ?? w * .26, top = base - h;
  g.fillStyle = o.wall || col; g.fillRect(x - w / 2, top, w, h + 2);
  g.fillStyle = col; g.beginPath();
  g.moveTo(x - w / 2 - e, top - up); g.quadraticCurveTo(x - w / 2 - e * .2, top + 1, x - w / 2 + e * .3, top + 3); g.lineTo(x + w / 2 - e * .3, top + 3);
  g.quadraticCurveTo(x + w / 2 + e * .2, top + 1, x + w / 2 + e, top - up);
  g.quadraticCurveTo(x + rw + (w / 2 + e - rw) * .42, top - rh * .2, x + rw, top - rh); g.lineTo(x + rw + rh * .12, top - rh - rh * .1); g.lineTo(x + rw, top - rh - rh * .05);
  g.lineTo(x - rw, top - rh - rh * .05); g.lineTo(x - rw - rh * .12, top - rh - rh * .1); g.lineTo(x - rw, top - rh);
  g.quadraticCurveTo(x - rw - (w / 2 + e - rw) * .42, top - rh * .2, x - w / 2 - e, top - up); g.fill();
};
const pagoda = (g, x, base, w, n, col) => { let y = base, ww = w; for (let i = 0; i < n; i++) { const h = ww * .34, rh = ww * .2; house(g, x, y, ww * .62, h, rh, col, { eave: ww * .24, up: rh * .5, ridge: ww * .24 }); y -= h + rh * .85; ww *= .86; } g.fillStyle = col; g.fillRect(x - 2, y - ww * .5, 4, ww * .5); g.beginPath(); g.arc(x, y - ww * .5, 4, 0, TAU); g.fill(); };

const mount = () => M.cached('mount', 2600, 420, (g) => {
  for (let L = 0; L < 2; L++) { g.fillStyle = L ? '#0c1438' : '#121c48'; g.beginPath(); g.moveTo(0, 420);
    for (let x = 0; x <= 2600; x += 8) g.lineTo(x, 250 - L * 0 + L * 60 - (noise(x * .0022 + L * 9, L) * 120 + noise(x * .008, L + 3) * 34) * (L ? .8 : 1) - 60 * Math.exp(-(((x - (L ? 700 : 1900)) / 420) ** 2)));
    g.lineTo(2600, 420); g.fill(); }
  const gr = g.createLinearGradient(0, 200, 0, 420); gr.addColorStop(0, 'rgba(40,60,130,0)'); gr.addColorStop(1, 'rgba(60,70,140,.55)'); g.fillStyle = gr; g.fillRect(0, 0, 2600, 420);
});
const FAR = { lights: [] }, NEAR = { lights: [], strings: [] };
const farTown = () => M.cached('farTown', 2800, 430, (g) => {
  const r = M.rng(2027), hs = [];
  for (let i = 0; i < 120; i++) { const row = Math.floor(r() * 4); hs.push({ x: r() * 2800, row, w: (46 + r() * 80) * (1 + row * .22), h: (10 + r() * 16) * (1 + row * .25), rh: (10 + r() * 10) * (1 + row * .25) }); }
  hs.sort((a, b) => a.row - b.row);
  for (const hh of hs) { const base = 320 + hh.row * 30, col = ['#16204e', '#121a42', '#0e1536', '#0a102a'][hh.row]; house(g, hh.x, base, hh.w, hh.h, hh.rh, col);
    const nl = 1 + Math.floor(r() * 3); for (let k = 0; k < nl; k++) FAR.lights.push({ x: hh.x + (r() - .5) * hh.w * .8, y: base - hh.h * (.3 + .4 * r()), s: 1.4 + hh.row * .6 + r(), c: r() > .25 ? P.warm : (r() > .5 ? P.hot : P.gold), k: r() });
    if (r() > .4) for (const sd of [-1, 1]) FAR.lights.push({ x: hh.x + sd * (hh.w / 2 + hh.w * .1), y: base - hh.h + 5, s: 1.6 + hh.row * .5, c: P.hot, k: r() }); }
  pagoda(g, 2010, 340, 110, 7, '#0c1336'); for (let i = 0; i < 7; i++) FAR.lights.push({ x: 2010, y: 322 - i * 44 * (0.9 ** i) - i * 2, s: 2.2, c: P.gold, k: .1 * i });
  house(g, 900, 410, 250, 60, 46, '#0a102a', { eave: 50 }); house(g, 900, 318, 170, 30, 36, '#0a102a', { eave: 40 });
  for (let k = -2; k <= 2; k++) FAR.lights.push({ x: 900 + k * 44, y: 388, s: 3, c: P.warm, k: .3 + k * .05 });
  g.fillStyle = '#0a102a'; g.fillRect(0, 404, 2800, 30);
});
const nearTown = () => M.cached('nearTown', 2900, 470, (g) => {
  const r = M.rng(733); let x = -60;
  while (x < 2960) { const w = 230 + r() * 240, h = 90 + r() * 90, rh = 62 + r() * 44, cx = x + w / 2, top = 470 - h;
    house(g, cx, 470, w, h, rh, '#04061a', { eave: w * .13, wall: '#070a22' });
    const nw = 2 + Math.floor(r() * 3); for (let k = 0; k < nw; k++) if (r() > .25) NEAR.lights.push({ x: cx - w * .34 + (k / (nw - 1 || 1)) * w * .68, y: top + h * .42, w: 26 + r() * 16, h: 34 + r() * 22, k: r(), c: r() > .3 ? P.warm : P.gold });
    NEAR.strings.push({ x0: cx - w / 2 - w * .1, x1: cx + w / 2 + w * .1, y: top + 8, n: 5 + Math.floor(r() * 4), k: r() });
    x += w * (.86 + r() * .3); }
});
TH._nearTown = nearTown; TH._mount = mount;
// 灯会小城全景。o: t, cx 镜头横移, on 灯亮了多少 / onX 亮到哪儿, stars, moon, sky, bloom 枝头开成花 0..1, trees, rainA, dim 远城压暗
TH.town = (ctx, o = {}) => {
  const t = o.t ?? M.t, cx = o.cx ?? 0, on = o.on ?? 1, onX = o.onX, lit = (x) => on * (onX === undefined ? 1 : clamp((onX - x) / 220));
  TH.sky(ctx, o.sky || TH.SKY.festival); TH.stars(ctx, o.stars ?? .85, t, -cx * .02, 0);
  if (o.milky) TH.milky(ctx, o.milky, -cx * .02, 0);
  if (o.moon !== false) TH.moon(ctx, (o.moonX ?? 1470) - cx * .04, o.moonY ?? 210, o.moonR ?? 88, { a: o.moonA ?? 1 });
  if (o.behind) o.behind(ctx);
  ctx.drawImage(mount(), -260 - cx * .08, 250);
  glow(ctx, 960 - cx * .1, 640, 1000, '#ff8a4a', .2 * on * (o.haze ?? 1)); glow(ctx, 500 - cx * .1, 620, 600, '#ff6a8a', .1 * on * (o.haze ?? 1));
  const fx = -380 - cx * .2, fy = 182; ctx.drawImage(farTown(), fx, fy);
  for (const L of FAR.lights) { const sx = L.x + fx, a = lit(sx) * (.7 + .3 * Math.sin(t * (2 + L.k * 5) + L.k * 40)); if (a <= .02 || sx < -40 || sx > W + 40) continue; glow(ctx, sx, L.y + fy, L.s * 7, L.c, a * .75); ctx.fillStyle = rgba(P.flame, a); ctx.fillRect(sx - L.s * .5, L.y + fy - L.s * .5, L.s, L.s); }
  // 拱桥
  const bx = (o.bridgeX ?? 700) - cx * .3, by = 612;
  ctx.fillStyle = '#080d28'; ctx.beginPath(); ctx.moveTo(bx - 330, by + 4); ctx.quadraticCurveTo(bx, by - 150, bx + 330, by + 4); ctx.lineTo(bx + 175, by + 4); ctx.ellipse(bx, by + 4, 175, 82, 0, 0, Math.PI, true); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = '#0c1436'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(bx - 330, by - 8); ctx.quadraticCurveTo(bx, by - 164, bx + 330, by - 8); ctx.stroke();
  for (let i = 0; i <= 10; i++) { const k = i / 10, px = lerp(bx - 300, bx + 300, k), py = by - 8 - 4 * 39 * k * (1 - k) * .98 - 6; const a = lit(px) * (.75 + .25 * Math.sin(t * 3 + i)); if (a > .02) { glow(ctx, px, py, 20, i % 2 ? P.hot : P.gold, a * .8); ctx.fillStyle = rgba(P.flame, a); ctx.fillRect(px - 1.5, py - 1.5, 3, 3); } }
  if (o.onBridge) o.onBridge(ctx, bx, by);
  // 河
  TH.reflect(ctx, 614, 200, t, { amp: 7, a: .9, tintA0: .1, tintA1: .7, glints: 90 });
  if (o.onRiver) o.onRiver(ctx);
  // 近岸
  ctx.fillStyle = TH.grad(ctx, 0, 790, 0, 830, [[0, 'rgba(4,6,20,0)'], [1, 'rgba(4,6,20,1)']]); ctx.fillRect(0, 790, W, 40);
  const nx = -420 - cx * .62, ny = 640;
  if (o.trees !== false) { for (const [sd, tx, ty, sc, fl] of (o.treeSet || [[11, 170, 915, .66, 0], [12, 480, 925, .46, 1], [13, 1760, 915, .7, 0], [14, 1420, 925, .5, 1], [15, 1090, 930, .4, 0]])) {
    TH.drawTree(ctx, TH.tree(sd, { depth: 6 }), tx - cx * .56, ty, sc, { t, sway: .5 + (o.wind ?? 0), col: '#06071a', flip: fl, bloom: o.bloom ?? 0, kind: 'night', glow: P.pink, glowA: .07, flowerScale: 1.25, lanterns: lit(tx - cx * .56) * (1 - (o.bloom ?? 0) * .6), lanFlicker: true, lanDensity: .6 }); } }
  ctx.drawImage(nearTown(), nx, ny);
  for (const L of NEAR.lights) { const sx = L.x + nx, a = lit(sx) * (.8 + .2 * Math.sin(t * (1.5 + L.k * 3) + L.k * 30)); if (a <= .02 || sx < -80 || sx > W + 80) continue; glow(ctx, sx, L.y + ny, 80, L.c, a * .42); ctx.fillStyle = mix('#1a1020', L.c, a); ctx.fillRect(sx - L.w / 2, L.y + ny - L.h / 2, L.w, L.h); ctx.fillStyle = 'rgba(4,6,26,.9)'; ctx.fillRect(sx - 1, L.y + ny - L.h / 2, 2, L.h); ctx.fillRect(sx - L.w / 2, L.y + ny - 1, L.w, 2); }
  for (const S of NEAR.strings) { const x0 = S.x0 + nx, x1 = S.x1 + nx; if (x1 < -50 || x0 > W + 50) continue; ctx.strokeStyle = 'rgba(6,6,20,.9)'; ctx.lineWidth = 1.5; ctx.beginPath();
    for (let i = 0; i <= 16; i++) { const k = i / 16, px = lerp(x0, x1, k), py = S.y + ny + 4 * 24 * k * (1 - k); if (i) ctx.lineTo(px, py); else ctx.moveTo(px, py); } ctx.stroke();
    for (let i = 0; i < S.n; i++) { const k = (i + .5) / S.n, px = lerp(x0, x1, k) + Math.sin(t * 1.7 + i + S.k * 9) * 2.5, py = S.y + ny + 4 * 24 * k * (1 - k) + 13, a = lit(px); if (a > .02) TH.lanRound(ctx, px, py, 9, { col: (i + Math.floor(S.k * 5)) % 3 ? P.hot : P.gold, a, t, seed: i + S.k * 50, glowR: 5 }); } }
  if (o.rainA) TH.rain(ctx, t, o.rainA);
};

// 月下沙丘：四层，月亮在右上，朝右的坡面受光、朝左的坡面在影里。o: t, cx, moonX/Y/R, stars, milky, wind 0..1, tiltY 镜头上摇（地面下沉）, onLayer(ctx, L, top)
const DUNE = [{ base: 640, f: .0013, a: 92, par: .15 }, { base: 730, f: .00165, a: 112, par: .3 }, { base: 835, f: .0021, a: 126, par: .55 }, { base: 965, f: .0027, a: 140, par: .9 }];
const duneH = (L, x) => { const D = DUNE[L]; return D.a * (.5 * Math.sin(x * D.f + L * 2.1) + .95 * (1 - Math.abs(Math.sin(x * D.f * .62 + L * 1.3))) ** 1.3 + .16 * Math.sin(x * D.f * 3.1 + L * 5)); };
TH.duneTop = (L, x, cx = 0) => DUNE[L].base - duneH(L, x + cx * DUNE[L].par + 700);
const h3 = (h) => { const n = parseInt(h.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; };
// 逐像素算一次存起来：受光面 / 背光面的分界从沙脊斜着往下走（不是竖直的墙）
const duneImg = (L) => M.cached('dune' + L, 3800, 820, (g) => {
  const Wd = 3800, Hd = 820, img = g.createImageData(Wd, Hd), d = img.data, n = Wd + 1700, topA = new Float32Array(n), slA = new Float32Array(n);
  for (let x = 0; x < n; x++) topA[x] = 300 - duneH(L, x - 100);
  for (let x = 0; x < n; x++) slA[x] = (topA[Math.min(n - 1, x + 12)] - topA[Math.max(0, x - 12)]) / 24;
  const b0 = h3(['#1d326a', '#172a5e', '#10204e', '#091434'][L]), b1 = h3(['#16275a', '#0f1d4c', '#0a1538', '#050b22'][L]), lt = h3(['#6f8ecd', '#7f9dda', '#90ade4', '#a2bcee'][L]), r = M.rng(900 + L);
  for (let x = 0; x < Wd; x++) {
    const tp = topA[x + 100], y0 = Math.max(0, Math.floor(tp));
    for (let y = y0; y < Hd; y++) {
      const h = y - tp, s = slA[Math.min(n - 1, Math.round(x + 100 + h * .8 + h * h * .0009))];
      const lit = clamp(s * 2.8 + .1) * Math.exp(-h / (200 + L * 50)), shd = clamp(-s * 2.6) * Math.exp(-h / 160), kb = clamp((y - 120) / 600);
      const rp = 1 + (Math.sin(h * .4 + Math.sin(x * .011 + L) * 5 + x * .005) * .5) * .12 * Math.exp(-h / 380) + (r() - .5) * .07, i = (y * Wd + x) * 4;
      for (let c = 0; c < 3; c++) { let v = lerp(b0[c], b1[c], kb); v += (lt[c] - v) * lit * .92; v *= (1 - shd * .6) * rp; d[i + c] = v; }
      d[i + 3] = y === y0 ? 255 * clamp(y + 1 - tp) : 255;
    }
  }
  g.putImageData(img, 0, 0);
  g.strokeStyle = rgba('#e6eeff', .6 - L * .05); g.lineWidth = 1.6 + L * .5; g.beginPath(); for (let x = 0; x <= Wd; x += 6) { if (x === 0) g.moveTo(x, topA[100]); else g.lineTo(x, topA[x + 100]); } g.stroke();
});
TH.dunes = (ctx, o = {}) => {
  const t = o.t ?? M.t, cx = o.cx ?? 0, ty = o.tiltY ?? 0, wind = o.wind ?? .4;
  TH.sky(ctx, o.sky || TH.SKY.cold); if (o.milky) TH.milky(ctx, o.milky, -cx * .02, ty * .25 + (o.milkyY ?? 0)); TH.stars(ctx, o.stars ?? 1, t, -cx * .02, ty * .2);
  if (o.moon !== false) TH.moon(ctx, (o.moonX ?? 1420) - cx * .03, (o.moonY ?? 235) + ty * .3, o.moonR ?? 140, { a: o.moonA ?? 1, halo: '#9fbfff' });
  if (o.behind) o.behind(ctx);
  glow(ctx, 960, 640 + ty, 1100, '#4a6cc0', .2);
  for (let L = 0; L < 4; L++) {
    const D = DUNE[L], top = (x) => TH.duneTop(L, x, cx) + ty;
    ctx.drawImage(duneImg(L), -700 - cx * D.par, D.base - 300 + ty);
    ctx.fillStyle = ['#091434', '#091434', '#050b22', '#050b22'][L]; ctx.fillRect(-100, D.base + 518 + ty, W + 200, 600);
    if (L < 3) { ctx.fillStyle = TH.grad(ctx, 0, D.base + ty - 60, 0, D.base + ty + 130, [[0, 'rgba(70,100,180,0)'], [1, 'rgba(70,100,180,.16)']]); ctx.fillRect(-100, D.base + ty - 60, W + 200, 190); }
    if (wind > .02) { ctx.fillStyle = '#dfe8ff'; const pa = ctx.globalAlpha; for (let i = 0; i < 80; i++) { const h1 = hash(i, 500 + L), h2 = hash(i, 520 + L), life = 1.5 + h2, k = TH.frac(h1 + t / life), sx = ((h1 * 7.13 * W + L * 300) % (W + 300)) - 150, x = sx + k * (180 + 260 * wind) * (1 + L * .3), y = top(sx) - 2 - Math.sin(k * 3.1) * (10 + 18 * h2) * (1 + L * .3) + k * 14; ctx.globalAlpha = pa * wind * (1 - k) * .55 * (.4 + .6 * h2); ctx.fillRect(x, y, 2 + L * .9, 1.2 + L * .3); } ctx.globalAlpha = pa; }
    if (o.onLayer) o.onLayer(ctx, L, top);
  }
};

// 俯看的沙面：沙纹像水纹，一道挨一道，绕着鱼散开。fish = [x, y]
TH.sandTop = (ctx, o = {}) => {
  const t = o.t ?? M.t, fx = o.fish ? o.fish[0] : -9999, fy = o.fish ? o.fish[1] : -9999, fr = o.fishR ?? 230, sc = o.scroll ?? 0;
  ctx.fillStyle = TH.grad(ctx, 0, 0, W * .6, H, [[0, '#2c4688'], [.5, '#1a2c66'], [1, '#0b1438']]); ctx.fillRect(-100, -100, W + 200, H + 200);
  for (let i = 0; i < 7; i++) { const x = (((i * 613 - sc * .8) % 2600) + 2600) % 2600 - 340, y = 140 + (i * 397) % 900; blob(ctx, x, y, 520, 300, i % 2 ? '#060d30' : '#3a5aa8', i % 2 ? .5 : .22); }
  glow(ctx, o.moonAt ? o.moonAt[0] : 1560, o.moonAt ? o.moonAt[1] : 60, 1000, '#9dbcff', .3);
  ctx.lineCap = 'round';
  for (let q = 0; q < 56; q++) {
    const y0 = -90 + q * 23, pts = [];
    for (let x = -40; x <= W + 40; x += 14) {
      let y = y0 + Math.sin((x + sc) * .0052 + q * .21) * 17 + Math.sin((x + sc) * .0131 + q * .47) * 5 + Math.sin(x * .0021 - q * .11 + 1) * 12;
      const dx = x - fx, dy = y - fy, d = Math.hypot(dx, dy); if (d < fr * 2.4) { const k = smooth(fr * 2.4, fr * .35, d); y += Math.sign(dy || 1) * k * 26 + Math.sin(d * .045 - t * 6) * k * 6; }
      pts.push(x, y);
    }
    ctx.beginPath(); for (let i = 0; i < pts.length; i += 2) { if (i) ctx.lineTo(pts[i], pts[i + 1] + 5); else ctx.moveTo(pts[i], pts[i + 1] + 5); } ctx.strokeStyle = 'rgba(4,10,40,.42)'; ctx.lineWidth = 6; ctx.stroke();
    ctx.beginPath(); for (let i = 0; i < pts.length; i += 2) { if (i) ctx.lineTo(pts[i], pts[i + 1]); else ctx.moveTo(pts[i], pts[i + 1]); } ctx.strokeStyle = rgba('#c6d6ff', .2 + .1 * Math.sin(q * 1.3)); ctx.lineWidth = 1.7; ctx.stroke();
  }
  for (let i = 0; i < 180; i++) { const h1 = hash(i, 611), h2 = hash(i, 612), x = ((h1 * W * 3.7 - sc * .9) % (W + 80) + W + 80) % (W + 80) - 40, y = h2 * H, a = Math.max(0, Math.sin(t * (1 + 2 * h1) + i * 2.1)) ** 3; if (a < .05) continue; glow(ctx, x, y, 4 + 5 * h2, '#e6eeff', a * .7); }
};

// 一座大拱桥（近景）：桥面在上，下面是河。回来桥面高度函数 deckY(x)
TH.bridge = (ctx, o = {}) => {
  const t = o.t ?? M.t, cx = o.cx ?? 0, x0 = (o.x0 ?? -160) - cx, x1 = (o.x1 ?? 2080) - cx, base = o.base ?? 760, rise = o.rise ?? 250, mid = (x0 + x1) / 2, hw = (x1 - x0) / 2;
  const deck = (x) => base - rise * Math.max(0, 1 - ((x - mid) / hw) ** 2);
  const col = o.col || '#070b22';
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(x0, base + 30); for (let x = x0; x <= x1; x += 20) ctx.lineTo(x, deck(x)); ctx.lineTo(x1, base + 30);
  ctx.lineTo(mid + hw * .62, base + 30); ctx.ellipse(mid, base + 30, hw * .62, rise * .82, 0, 0, Math.PI, true); ctx.closePath(); ctx.fill();
  if (o.rim) { ctx.strokeStyle = o.rim; ctx.lineWidth = 2; ctx.beginPath(); for (let x = x0; x <= x1; x += 20) { if (x === x0) ctx.moveTo(x, deck(x) - 1); else ctx.lineTo(x, deck(x) - 1); } ctx.stroke(); }
  // 栏杆
  ctx.strokeStyle = col; ctx.lineWidth = 5; ctx.beginPath(); for (let x = x0; x <= x1; x += 20) { if (x === x0) ctx.moveTo(x, deck(x) - 46); else ctx.lineTo(x, deck(x) - 46); } ctx.stroke();
  ctx.lineWidth = 6; for (let x = x0 + 30; x < x1; x += 96) { ctx.beginPath(); ctx.moveTo(x, deck(x)); ctx.lineTo(x, deck(x) - 60); ctx.stroke(); ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, deck(x) - 64, 6, 0, TAU); ctx.fill(); }
  ctx.lineWidth = 2; for (let x = x0 + 30; x < x1; x += 24) { ctx.beginPath(); ctx.moveTo(x, deck(x)); ctx.lineTo(x, deck(x) - 46); ctx.stroke(); }
  return deck;
};

// 粉墙黛瓦的院门，墙里一棵桃树。o: t, cx, day 0..1, bloom, grow, open 门开多少 0..1, tree {..}, hang（门檐下挂的东西）, snow, leaf, fruit, noTree
TH.gate = (ctx, o = {}) => {
  const t = o.t ?? M.t, cx = o.cx ?? 0, day = o.day ?? 0, gx = (o.gx ?? 1180) - cx, gy = o.gy ?? 900, wallTop = gy - 400;
  const wallA = mix('#5d6b9c', '#f4eee1', day), wallB = mix('#303c6c', '#e2d7c5', day), tile = mix('#0a0f2a', '#3b4250', day), wood = mix('#1c0f14', '#7a3524', day), woodD = mix('#0e080c', '#4a1e16', day);
  // 墙里的桃树（在墙后面）
  if (!o.noTree) TH.drawTree(ctx, TH.tree(o.treeSeed ?? 21, { depth: 7, trunk: 210, w: 30, spread: .66, lean: -.12 }), (o.treeX ?? gx - 560), gy - 150, o.treeSc ?? 1.5, { t, sway: o.sway ?? .7, col: mix('#080714', '#3a2420', day), bloom: o.bloom ?? 0, grow: o.grow ?? 1, kind: day > .5 ? 'mix' : 'night', glow: day > .5 ? null : P.pink, glowA: .1, cloud: day > .5 ? '#ffb7cd' : null, leaf: o.leaf, fruit: o.fruit, snow: o.snow, rim: o.treeRim });
  if (o.behindWall) o.behindWall(ctx, gx, gy);
  // 墙
  ctx.fillStyle = TH.grad(ctx, 0, wallTop, 0, gy, [[0, wallA], [1, wallB]]); ctx.fillRect(-100, wallTop, W + 200, 400);
  const st = M.cached('wallstain', 1024, 400, (g) => { const r = M.rng(55); for (let i = 0; i < 260; i++) { const x = r() * 1024, len = 30 + r() * 150; g.fillStyle = `rgba(0,0,0,${.02 + r() * .05})`; g.fillRect(x, 0, 1 + r() * 5, len); } });
  ctx.drawImage(st, -100 - (cx % 1024), wallTop); ctx.drawImage(st, 924 - (cx % 1024), wallTop); ctx.drawImage(st, 1948 - (cx % 1024), wallTop);
  // 瓦顶
  ctx.fillStyle = tile; ctx.fillRect(-100, wallTop - 26, W + 200, 30); for (let x = -100 - (cx % 22); x < W + 100; x += 22) { ctx.beginPath(); ctx.arc(x, wallTop + 4, 11, 0, Math.PI); ctx.fill(); } ctx.fillRect(-100, wallTop - 36, W + 200, 8);
  if (o.snow > .01) { ctx.fillStyle = rgba('#f4f6ff', o.snow); ctx.fillRect(-100, wallTop - 42, W + 200, 12); }
  // 门楼
  const dw = 150, dh = 330;
  house(ctx, gx, wallTop + 18, dw * 2 + 150, 0, 92, tile, { eave: 60, up: 26, ridge: dw * .9 });
  if (o.snow > .01) { ctx.strokeStyle = rgba('#f4f6ff', o.snow); ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(gx - dw * .9, wallTop - 76); ctx.lineTo(gx + dw * .9, wallTop - 76); ctx.stroke(); }
  ctx.fillStyle = woodD; ctx.fillRect(gx - dw - 26, gy - dh - 30, dw * 2 + 52, dh + 30);
  // 门里（开了才看得见）
  const open = o.open ?? 0;
  ctx.fillStyle = o.inside || mix('#02030a', '#ffe9d0', day * .6); ctx.fillRect(gx - dw, gy - dh, dw * 2, dh);
  if (o.inDoor) { ctx.save(); ctx.beginPath(); ctx.rect(gx - dw, gy - dh, dw * 2, dh); ctx.clip(); o.inDoor(ctx, gx, gy); ctx.restore(); }
  for (const sd of [-1, 1]) { const w = dw * (1 - open * .82), x = sd < 0 ? gx - dw : gx + dw - w; ctx.fillStyle = TH.grad(ctx, x, 0, x + w, 0, [[0, sd < 0 ? wood : woodD], [1, sd < 0 ? woodD : wood]]); ctx.fillRect(x, gy - dh, w, dh);
    ctx.fillStyle = mix('#5a4a20', '#e0b050', .4 + day * .6); const kx = sd < 0 ? x + w - 22 * (1 - open * .7) : x + 22 * (1 - open * .7); ctx.beginPath(); ctx.arc(kx, gy - dh * .52, 9, 0, TAU); ctx.fill();
    ctx.fillStyle = 'rgba(0,0,0,.2)'; for (let k = 1; k < 4; k++) ctx.fillRect(x + w * k / 4, gy - dh, 1.5, dh);
    ctx.fillStyle = mix('#4a3c1c', '#e8bc5a', .35 + day * .65); for (let rr = 0; rr < 4; rr++) for (let k = 0; k < 3; k++) { ctx.beginPath(); ctx.arc(x + w * (k + .5) / 3, gy - dh + 36 + rr * (dh - 72) / 3, 4.5, 0, TAU); ctx.fill(); } }
  ctx.fillStyle = woodD; ctx.fillRect(gx - dw - 34, gy - dh - 36, dw * 2 + 68, 30);
  ctx.fillStyle = mix('#0c0a14', '#2a1c18', day); ctx.fillRect(gx - 74, gy - dh - 84, 148, 50); ctx.strokeStyle = mix('#4a3c1c', '#d8a848', .4 + day * .6); ctx.lineWidth = 3; ctx.strokeRect(gx - 70, gy - dh - 80, 140, 42);
  ctx.fillStyle = mix('#3a4270', '#b9b2a4', day); ctx.fillRect(gx - dw - 60, gy - 14, dw * 2 + 120, 16); ctx.fillRect(gx - dw - 90, gy, dw * 2 + 180, 14);
  // 地
  ctx.fillStyle = TH.grad(ctx, 0, gy, 0, H, [[0, mix('#2a376a', '#d8cbb8', day)], [1, mix('#0b1030', '#b9a892', day)]]); ctx.fillRect(-100, gy + 12, W + 200, H - gy);
  ctx.strokeStyle = rgba(day > .5 ? '#6a5a4a' : '#8fa0d8', .12); ctx.lineWidth = 1.5; for (let k = 1; k < 5; k++) { const yy = gy + 12 + k * k * 9; ctx.beginPath(); ctx.moveTo(-100, yy); ctx.lineTo(W + 100, yy); ctx.stroke(); }
  return { gx, gy, wallTop, dw, dh, hangL: [gx - dw - 70, wallTop + 30], hangR: [gx + dw + 70, wallTop + 30] };
};
})();
