/* 有桃花 · 一夜鱼龙舞 —— 基础画具：颜色、光晕、天空、星月、花瓣、桃树、烟花、倒影、辉光、竖排歌词
 * 画面只由时间决定：随机一律用 M.hash / M.rng。 */
(() => {
'use strict';
const M = MV.M, W = 1920, H = 1080, TAU = Math.PI * 2;
const { clamp, lerp, smooth, hash, noise, ease } = M;
const TH = window.TH = { shots: {} };

// ---------------- 颜色 ----------------
const P = TH.P = {
  night0: '#050818', night1: '#0b1433', night2: '#1b2c5c', haze: '#2a3f7a',
  warm: '#ffb561', gold: '#ffd27a', amber: '#e8943a', red: '#e8432e', hot: '#ff6a3c', flame: '#fff1c2',
  pink: '#ff9ebb', pinkPale: '#ffd6e2', rose: '#f0638e', white: '#f1ece0', moon: '#fff6d8',
  ink: '#07080f', inkBlue: '#0a1024', teal: '#2f5a66', skin: '#e2c2a4', hair: '#15121a',
};
const HEX = {};
const hex2 = (h) => HEX[h] || (HEX[h] = (() => { const n = parseInt(h.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; })());
const rgba = TH.rgba = (h, a = 1) => { const c = hex2(h); return `rgba(${c[0]},${c[1]},${c[2]},${a})`; };
const mix = TH.mix = (a, b, k) => { const A = hex2(a), B = hex2(b); k = clamp(k); return `rgb(${Math.round(lerp(A[0], B[0], k))},${Math.round(lerp(A[1], B[1], k))},${Math.round(lerp(A[2], B[2], k))})`; };
const mixHex = TH.mixHex = (a, b, k) => { const A = hex2(a), B = hex2(b); k = clamp(k); return '#' + [0, 1, 2].map(i => Math.round(lerp(A[i], B[i], k)).toString(16).padStart(2, '0')).join(''); };
const frac = TH.frac = (x) => x - Math.floor(x);
const mkc = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h)); return c; };
TH.mkc = mkc;

// ---------------- 光晕 ----------------
const SPR = {};
const spr = TH.spr = (col) => SPR[col] || (SPR[col] = (() => {
  const c = mkc(128, 128), g = c.getContext('2d'), gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, rgba(col, 1)); gr.addColorStop(.22, rgba(col, .58)); gr.addColorStop(.55, rgba(col, .16)); gr.addColorStop(1, rgba(col, 0));
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128); return c;
})());
const glow = TH.glow = (ctx, x, y, r, col, a = 1) => {
  if (a <= 0.003 || r <= 0) return;
  const pa = ctx.globalAlpha, pc = ctx.globalCompositeOperation;
  ctx.globalAlpha = pa * Math.min(1, a); ctx.globalCompositeOperation = 'lighter';
  ctx.drawImage(spr(col), x - r, y - r, r * 2, r * 2);
  ctx.globalAlpha = pa; ctx.globalCompositeOperation = pc;
};
// 不发光的柔软色团（雾、阴影、花云）
const blob = TH.blob = (ctx, x, y, rx, ry, col, a = 1) => {
  if (a <= 0.003) return; const pa = ctx.globalAlpha; ctx.globalAlpha = pa * Math.min(1, a);
  ctx.drawImage(spr(col), x - rx, y - ry, rx * 2, ry * 2); ctx.globalAlpha = pa;
};
TH.grad = (ctx, x0, y0, x1, y1, stops) => { const g = ctx.createLinearGradient(x0, y0, x1, y1); for (const [k, c] of stops) g.addColorStop(k, c); return g; };

// ---------------- 天空 ----------------
TH.sky = (ctx, stops, y0 = 0, y1 = H) => { ctx.fillStyle = TH.grad(ctx, 0, y0, 0, y1, stops); ctx.fillRect(-300, -300, W + 600, H + 600); };
TH.SKY = {
  night: [[0, '#040616'], [.45, '#0a1232'], [.8, '#16265a'], [1, '#243a78']],
  festival: [[0, '#050717'], [.5, '#0d1436'], [.82, '#2a2450'], [1, '#5a3550']],
  cold: [[0, '#030511'], [.5, '#081230'], [1, '#1a2c5a']],
  rain: [[0, '#06090f'], [.6, '#0f1a26'], [1, '#1c2e3a']],
  predawn: [[0, '#0d1238'], [.45, '#33295f'], [.75, '#8a4a72'], [1, '#e08a6e']],
  dawn: [[0, '#3b4a8c'], [.35, '#8f6aa6'], [.62, '#f0957a'], [.85, '#ffc98a'], [1, '#ffe4b0']],
  day: [[0, '#4f9fd6'], [.4, '#8cc8ea'], [.75, '#cfe9f0'], [1, '#fbeadc']],
  dusk: [[0, '#2a2a66'], [.45, '#7a4a86'], [.75, '#e5807a'], [1, '#ffc58a']],
};
const starLayer = (k) => M.cached('stars' + k, 2400, 1400, (g) => {
  const r = M.rng(101 + k * 77);
  for (let i = 0; i < 560; i++) {
    const x = r() * 2400, y = r() * 1400, m = r(), s = m > .975 ? 2.5 : m > .86 ? 1.6 : 1.0;
    g.globalAlpha = .3 + .7 * r(); g.fillStyle = ['#ffffff', '#cfe0ff', '#ffe9c4', '#dfe7ff'][Math.floor(r() * 4)];
    g.beginPath(); g.arc(x, y, s * (.6 + .5 * r()), 0, TAU); g.fill();
    if (m > .975) { g.globalAlpha *= .4; g.drawImage(spr('#cfe0ff'), x - 10, y - 10, 20, 20); }
  }
});
TH.stars = (ctx, a, t, ox = 0, oy = 0) => {
  if (a <= 0.01) return; const pa = ctx.globalAlpha;
  for (let k = 0; k < 2; k++) { ctx.globalAlpha = pa * a * (.72 + .28 * Math.sin(t * (1.1 + k * .7) + k * 2)); ctx.drawImage(starLayer(k), -240 + ox, -160 + oy); }
  ctx.globalAlpha = pa;
};
const milky = () => M.cached('milky', 2600, 1500, (g) => {
  const r = M.rng(4242), cols = ['#4f73d6', '#7b68d2', '#c77fb6', '#8fbaff', '#ffffff', '#5fd0d8'];
  const band = (u) => [lerp(-200, 2800, u), lerp(1500, -80, u) + Math.sin(u * 5) * 90];
  g.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 1100; i++) {
    const u = r(), [bx, by] = band(u), off = (r() + r() + r() - 1.5) * 300, rad = 50 + r() * 170;
    g.globalAlpha = .018 + .035 * r() * (1 - Math.min(1, Math.abs(off) / 330));
    g.drawImage(spr(cols[Math.floor(r() * cols.length)]), bx + off * .62 - rad, by + off * .78 - rad, rad * 2, rad * 2);
  }
  g.globalCompositeOperation = 'destination-out';
  for (let i = 0; i < 90; i++) { const u = r(), [bx, by] = band(u), off = (r() - .5) * 110, rad = 30 + r() * 90; g.globalAlpha = .1 + .16 * r(); g.drawImage(spr('#000000'), bx + off * .62 - rad, by + off * .78 - rad + 26, rad * 2, rad * 1.2); }
  g.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 3600; i++) {
    const u = r(), [bx, by] = band(u), off = (r() + r() + r() - 1.5) * 380;
    g.globalAlpha = .25 + .75 * r(); g.fillStyle = r() > .8 ? '#ffe6c8' : '#e6eeff';
    g.beginPath(); g.arc(bx + off * .62, by + off * .78, .5 + r() * r() * 1.5, 0, TAU); g.fill();
  }
});
TH.milky = (ctx, a, ox = 0, oy = 0, sc = 1) => { if (a <= 0.01) return; const pa = ctx.globalAlpha, pc = ctx.globalCompositeOperation; ctx.globalAlpha = pa * a; ctx.globalCompositeOperation = 'lighter'; ctx.drawImage(milky(), -340 + ox, -210 + oy, 2600 * sc, 1500 * sc); ctx.globalAlpha = pa; ctx.globalCompositeOperation = pc; };
TH.moon = (ctx, x, y, r, o = {}) => {
  const a = o.a ?? 1; if (a <= 0.01) return;
  glow(ctx, x, y, r * 6, o.halo || '#8fb0ff', .3 * a); glow(ctx, x, y, r * 2.4, '#fff1cf', .5 * a);
  ctx.save(); ctx.globalAlpha *= a;
  const g = ctx.createRadialGradient(x - r * .3, y - r * .3, r * .1, x, y, r);
  g.addColorStop(0, '#fffdf2'); g.addColorStop(.7, '#fbeec6'); g.addColorStop(1, '#efd9a2');
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); ctx.clip();
  ctx.globalAlpha *= .12; ctx.fillStyle = '#7d6c4c';
  for (const [dx, dy, rr] of [[-.32, -.22, .28], [.16, -.38, .2], [.32, .16, .3], [-.2, .36, .22], [.02, .0, .16], [-.5, .1, .12]]) { ctx.beginPath(); ctx.arc(x + dx * r, y + dy * r, rr * r, 0, TAU); ctx.fill(); }
  if (o.phase !== undefined) {   // 0 新月 → .5 满月 → 1 新月：用天色盖掉一部分
    const p = o.phase, k = Math.abs(p - .5) * 2;
    ctx.globalAlpha = a; ctx.fillStyle = o.sky || '#0a1232';
    ctx.beginPath(); ctx.arc(x + (p < .5 ? 1 : -1) * r * 2 * (1 - k) - (p < .5 ? 1 : -1) * r * 0.02, y, r * 1.04, 0, TAU);
    if (k > .02) ctx.fill();
  }
  ctx.restore();
};

// ---------------- 花瓣 ----------------
const PET = {};
const petalSpr = TH.petalSpr = (kind, blur = 0) => {
  const key = kind + '|' + blur; if (PET[key]) return PET[key];
  const cols = { pink: ['#fff3f6', '#ffc0d3', '#ff86ad'], pale: ['#ffffff', '#ffe4ec', '#ffbdd0'], glow: ['#fffaf0', '#ffd9c2', '#ff9f8a'], red: ['#ffe0b0', '#ff8a4a', '#e8432e'], gold: ['#fffbe6', '#ffe19a', '#ffb347'], rose: ['#ffe9f0', '#ff9ebb', '#e84f7e'] }[kind] || kind;
  const c = mkc(64, 64), g = c.getContext('2d');
  if (blur) g.filter = `blur(${blur}px)`;
  const gr = g.createLinearGradient(32, 56, 32, 8); gr.addColorStop(0, cols[0]); gr.addColorStop(.55, cols[1]); gr.addColorStop(1, cols[2]);
  g.fillStyle = gr; g.beginPath(); g.moveTo(32, 56); g.bezierCurveTo(8, 44, 8, 18, 26, 10); g.quadraticCurveTo(32, 16, 38, 10); g.bezierCurveTo(56, 18, 56, 44, 32, 56); g.fill();
  return (PET[key] = c);
};
// 一直飘的花瓣：z 越大越近（大、快、糊）
TH.petals = (ctx, o) => {
  const n = o.n ?? 200, t = o.t ?? M.t, seed = o.seed ?? 3, wind = o.wind ?? 60, fall = o.fall ?? 70, a0 = o.a ?? 1;
  const [x0, y0, x1, y1] = o.area || [-120, -120, W + 120, H + 120], wd = x1 - x0, ht = y1 - y0, zmin = (o.z || [.35, 2.2])[0], zmax = (o.z || [.35, 2.2])[1];
  const kinds = o.kinds || ['pink', 'pale', 'pink'], base = o.size ?? 15, pa = ctx.globalAlpha, pc = ctx.globalCompositeOperation;
  if (o.add) ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < n; i++) {
    const h1 = hash(i, seed), h2 = hash(i, seed + 1), h3 = hash(i, seed + 2), h4 = hash(i, seed + 3);
    const z = lerp(zmin, zmax, h3 * h3 * h3), vy = fall * (.55 + .9 * h2) * z, vx = wind * (.6 + .8 * h4) * z;
    const y = y0 + (((h2 * ht + t * vy + Math.sin(t * (.6 + h1) + i) * 14 * z) % ht) + ht) % ht;
    const x = x0 + (((h1 * wd + t * vx + Math.sin(t * (.9 + h4) + i * 1.3) * 34 * z) % wd) + wd) % wd;
    const rot = t * (.7 + 1.9 * h1) * (h2 > .5 ? 1 : -1) + i * 2.1, flip = Math.cos(t * (1.6 + 2.6 * h3) + i * 1.7);
    const s = base * z, im = petalSpr(kinds[i % kinds.length], z > 1.7 ? 3 : 0);
    const cs = Math.cos(rot), sn = Math.sin(rot), fy = .25 + .75 * Math.abs(flip);
    ctx.globalAlpha = pa * a0 * (o.fadeZ ? clamp(1.2 - z * .25) : 1) * (.55 + .45 * h4) * (z > 1.7 ? .8 : 1);
    ctx.save(); ctx.transform(cs * s / 32, sn * s / 32, -sn * s * fy / 32, cs * s * fy / 32, x, y); ctx.drawImage(im, -32, -32); ctx.restore();
  }
  ctx.globalAlpha = pa; ctx.globalCompositeOperation = pc;
};
// 一下炸开的花瓣：从 (x, y) 向四周，随后被风带走、下落
TH.burst = (ctx, o) => {
  const dt = (o.t ?? M.t) - o.t0; if (dt < 0 || dt > (o.life ?? 5)) return;
  const n = o.n ?? 200, seed = o.seed ?? 11, sp = o.speed ?? 900, life = o.life ?? 5, kinds = o.kinds || ['pink', 'pale', 'glow'], pa = ctx.globalAlpha, pc = ctx.globalCompositeOperation;
  if (o.add) ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < n; i++) {
    const h1 = hash(i, seed), h2 = hash(i, seed + 1), h3 = hash(i, seed + 2), h4 = hash(i, seed + 3);
    const ang = (o.ang ?? 0) + (o.arc ?? TAU) * (h1 - .5), v = sp * (.25 + .75 * h2 * h2 + .15 * h3), drag = 1.6 + h3;
    const d = v * (1 - Math.exp(-dt * drag)) / drag, z = .5 + 1.6 * h3 * h3;
    const x = o.x + Math.cos(ang) * d + (o.wind ?? 40) * dt * dt * .5 * z + Math.sin(dt * 2 + i) * 16;
    const y = o.y + Math.sin(ang) * d + (o.grav ?? 46) * dt * dt * .5 * z;
    const s = (o.size ?? 14) * z, rot = dt * (1 + 3 * h4) + i, fy = .25 + .75 * Math.abs(Math.cos(dt * (2 + 3 * h1) + i));
    const cs = Math.cos(rot), sn = Math.sin(rot);
    ctx.globalAlpha = pa * (o.a ?? 1) * smooth(0, .08, dt) * (1 - smooth(life * (.35 + .5 * h4), life * (.6 + .4 * h4), dt));
    if (ctx.globalAlpha < .01) continue;
    ctx.save(); ctx.transform(cs * s / 32, sn * s / 32, -sn * s * fy / 32, cs * s * fy / 32, x, y); ctx.drawImage(petalSpr(kinds[i % kinds.length], z > 1.7 ? 3 : 0), -32, -32); ctx.restore();
  }
  ctx.globalAlpha = pa; ctx.globalCompositeOperation = pc;
};

// ---------------- 飘带 ----------------
// 从 (x, y) 朝 ang 方向飘出去的一条带子：根部稳，梢头摆
TH.ribbon = (ctx, x, y, len, ang, t, o = {}) => {
  const n = 16, w0 = o.w ?? 7, amp = o.amp ?? .5, sp = o.speed ?? 3.2, ph = o.ph ?? 0, pts = [];
  let px = x, py = y, a = ang;
  for (let i = 0; i <= n; i++) {
    const k = i / n; pts.push([px, py, a]);
    a = ang + Math.sin(t * sp - k * 5.2 + ph) * amp * k + Math.sin(t * sp * .47 - k * 2.6 + ph * 1.7) * amp * .5 * k + (o.droop ?? .25) * k * k;
    px += Math.cos(a) * len / n; py += Math.sin(a) * len / n;
  }
  ctx.beginPath();
  const wf = o.leaf ? (k) => w0 * .5 * (.22 + .78 * Math.sin(Math.PI * Math.min(1, k * 1.08)) ** .7) * (k > .9 ? (1 - k) / .1 : 1) : (k) => w0 * (1 - .75 * k) * .5;
  for (let i = 0; i <= n; i++) { const [qx, qy, qa] = pts[i], w = wf(i / n); const nx = -Math.sin(qa) * w, ny = Math.cos(qa) * w; if (i === 0) ctx.moveTo(qx + nx, qy + ny); else ctx.lineTo(qx + nx, qy + ny); }
  for (let i = n; i >= 0; i--) { const [qx, qy, qa] = pts[i], w = wf(i / n); const nx = -Math.sin(qa) * w, ny = Math.cos(qa) * w; ctx.lineTo(qx - nx, qy - ny); }
  ctx.closePath(); ctx.fillStyle = o.col || P.pink; ctx.fill();
  return pts[n];
};

// ---------------- 桃树 ----------------
const TREES = {};
TH.tree = (seed, o = {}) => {
  const key = seed + '|' + JSON.stringify(o); if (TREES[key]) return TREES[key];
  const r = M.rng(seed * 7919 + 13), segs = [], bl = [], tips = [];
  const maxD = o.depth ?? 6, spread = o.spread ?? .62, dens = o.dens ?? .8;
  const br = (x, y, ang, len, w, d) => {
    const n = d === 0 ? 4 : 3; let a = ang;
    for (let i = 0; i < n; i++) {
      a += (r() - .5) * (d === 0 ? .22 : .5) + (d > 1 ? .05 * Math.sign(Math.sin(a)) : 0);
      const l = len / n, x1 = x + Math.sin(a) * l, y1 = y - Math.cos(a) * l;
      segs.push({ x0: x, y0: y, x1, y1, w: w * (1 - .3 * (i + .5) / n), d, g: d + i / n });
      // 桃花贴着细枝开：一朵挨一朵，不成团
      if (d >= maxD - 2) { const m = Math.max(1, Math.round(l / 15)); for (let q = 0; q < m; q++) if (r() < dens) { const k = (q + r()) / m; bl.push({ x: lerp(x, x1, k) + (r() - .5) * 13, y: lerp(y, y1, k) + (r() - .5) * 13, s: .5 + .6 * r(), v: Math.floor(r() * 8), k: r(), d }); } }
      x = x1; y = y1;
    }
    if (d >= maxD || len < 13) { tips.push({ x, y, d, k: r() }); bl.push({ x, y, s: .45 + .3 * r(), v: Math.floor(r() * 8), k: r(), d }); return; }
    const kids = d < 2 ? 2 + (r() < .55 ? 1 : 0) : 2;
    for (let i = 0; i < kids; i++) { const off = (i - (kids - 1) / 2) * spread * (1.05 + .5 * r()) + (r() - .5) * .3; br(x, y, a + off, len * (.68 + .16 * r()), w * .64, d + 1); }
  };
  br(0, 0, o.lean ?? 0, o.trunk ?? 150, o.w ?? 24, 0);
  let minX = 0, maxX = 0, minY = 0; for (const s of segs) { minX = Math.min(minX, s.x1); maxX = Math.max(maxX, s.x1); minY = Math.min(minY, s.y1); }
  return (TREES[key] = { segs, bl, tips, maxD, minX, maxX, minY });
};
const FLW = {};
const flowerSpr = (kind, v) => {
  const key = kind + v; if (FLW[key]) return FLW[key];
  const cols = { pink: ['#ffd3e0', '#ff9dbd', '#e24d7c'], pale: ['#fff0f4', '#ffc4d6', '#f07a9e'], night: ['#ffc9d8', '#f78aab', '#c93a6c'], deep: ['#ffb3c9', '#f56f99', '#b82c5c'], white: ['#ffffff', '#f4f0ff', '#d9d4f0'] }[kind];
  const c = mkc(48, 48), g = c.getContext('2d'); g.translate(24, 24); g.rotate(v * .7);
  for (let i = 0; i < 5; i++) {
    g.save(); g.rotate(i * TAU / 5);
    const gr = g.createLinearGradient(0, 0, 0, -21); gr.addColorStop(0, cols[2]); gr.addColorStop(.35, cols[1]); gr.addColorStop(1, cols[0]);
    g.fillStyle = gr; g.beginPath(); g.moveTo(0, -2); g.bezierCurveTo(-11, -8, -9, -20, 0, -21); g.bezierCurveTo(9, -20, 11, -8, 0, -2); g.fill(); g.restore();
  }
  g.fillStyle = cols[2]; g.beginPath(); g.arc(0, 0, 3.2, 0, TAU); g.fill();
  g.fillStyle = '#ffe9a0'; for (let i = 0; i < 6; i++) { g.beginPath(); g.arc(Math.cos(i * 1.05) * 5.5, Math.sin(i * 1.05) * 5.5, 1, 0, TAU); g.fill(); }
  return (FLW[key] = c);
};
TH.flowerSpr = flowerSpr;
// o: t, sway, grow 0..1, bloom 0..1, col 枝干色, kind 花色, glow 夜里花的光, flip, lanterns 0..1（枝头挂小灯）, leaf 0..1（绿叶）, snow 0..1
TH.drawTree = (ctx, T, x, y, sc, o = {}) => {
  const t = o.t ?? M.t, sway = o.sway ?? 1, grow = (o.grow ?? 1) * (T.maxD + 1.01), bloom = o.bloom ?? 1, kind = o.kind || 'pink';
  const sw = (px, py) => sway * Math.min(1, Math.max(0, -py) / 420) ** 1.4 * (Math.sin(t * 1.15 + px * .004) * 20 + Math.sin(t * 2.35 + py * .011) * 6);
  ctx.save(); ctx.translate(x, y); ctx.scale(sc * (o.flip ? -1 : 1), sc); ctx.lineCap = 'round'; ctx.strokeStyle = o.col || '#1b1114';
  for (const s of T.segs) {
    const k = clamp(grow - s.g * 1.0, 0, 1 / 3) * 3; if (k <= 0) continue;
    const ax = s.x0 + sw(s.x0, s.y0), bx = lerp(s.x0, s.x1, k), by = lerp(s.y0, s.y1, k);
    ctx.lineWidth = Math.max(1.1 / sc, s.w); ctx.beginPath(); ctx.moveTo(ax, s.y0); ctx.lineTo(bx + sw(bx, by), by); ctx.stroke();
  }
  if (o.rim) { ctx.strokeStyle = o.rim; ctx.globalAlpha *= .55; for (const s of T.segs) { if (s.d > 3 || grow < s.g + 1 / 3) continue; ctx.lineWidth = Math.max(1 / sc, s.w * .22); const off = s.w * .34; ctx.beginPath(); ctx.moveTo(s.x0 + sw(s.x0, s.y0) + off, s.y0 - off * .3); ctx.lineTo(s.x1 + sw(s.x1, s.y1) + off, s.y1 - off * .3); ctx.stroke(); } ctx.globalAlpha /= .55; }
  const pa = ctx.globalAlpha;
  if (o.leaf > 0.01) { for (const b of T.bl) { const k = clamp(o.leaf * 1.5 - b.k * .5); if (k <= 0) continue; ctx.globalAlpha = pa * .9; ctx.fillStyle = o.leafCol || (b.v % 2 ? '#5f9a58' : '#7fb26a'); ctx.beginPath(); ctx.ellipse(b.x + sw(b.x, b.y), b.y + 4, 11 * b.s * k, 5.5 * b.s * k, b.v, 0, TAU); ctx.fill(); } ctx.globalAlpha = pa; }
  if (bloom > 0.01) {
    if (o.cloud) { for (const tp of T.tips) blob(ctx, tp.x + sw(tp.x, tp.y), tp.y, 80, 70, o.cloud, (o.cloudA ?? .09) * bloom); }
    if (o.glow) { for (let i = 0; i < T.tips.length; i += 2) { const tp = T.tips[i]; glow(ctx, tp.x + sw(tp.x, tp.y), tp.y, 80, o.glow, (o.glowA ?? .06) * bloom); } }
    for (const b of T.bl) {
      const k = clamp((bloom * 1.35 - b.k * .35) * 3); if (k <= 0) continue;
      const s = 27 * b.s * ease.outBack(k, 1.6) * (o.flowerScale ?? 1);
      ctx.drawImage(flowerSpr(kind === 'mix' ? (b.v % 3 ? 'pink' : 'pale') : kind, b.v), b.x + sw(b.x, b.y) - s / 2, b.y - s / 2, s, s);
    }
  }
  if (o.fruit > 0.01) { for (const tp of T.tips) { if (tp.k > .5) continue; const k = clamp(o.fruit * 1.4 - tp.k); if (k <= 0) continue; const fx = tp.x + sw(tp.x, tp.y), fy = tp.y + 12; ctx.fillStyle = '#ff9a7a'; ctx.beginPath(); ctx.arc(fx, fy, 10 * k, 0, TAU); ctx.fill(); ctx.fillStyle = '#ffd0a8'; ctx.beginPath(); ctx.arc(fx - 3, fy - 3, 4 * k, 0, TAU); ctx.fill(); } }
  if (o.snow > 0.01) { ctx.strokeStyle = '#f4f6ff'; ctx.globalAlpha = pa * o.snow; for (const s of T.segs) { if (s.d > 4) continue; ctx.lineWidth = Math.max(1.5, s.w * .45); ctx.beginPath(); ctx.moveTo(s.x0 + sw(s.x0, s.y0), s.y0 - s.w * .4); ctx.lineTo(s.x1 + sw(s.x1, s.y1), s.y1 - s.w * .4); ctx.stroke(); } ctx.globalAlpha = pa; }
  if (o.lanterns > 0.01) {
    for (let i = 0; i < T.tips.length; i++) {
      const tp = T.tips[i]; if (tp.k > (o.lanDensity ?? .55)) continue;
      const on = clamp(o.lanterns * 1.4 - tp.k * .8) * (o.lanFlicker ? .8 + .2 * Math.sin(t * (3 + tp.k * 4) + i) : 1); if (on <= 0) continue;
      const lx = tp.x + sw(tp.x, tp.y) + Math.sin(t * 1.6 + i) * 2.5, ly = tp.y + 16 + tp.k * 26, c = i % 3 === 0 ? P.gold : (i % 3 === 1 ? P.hot : P.pink);
      ctx.strokeStyle = 'rgba(10,8,12,.7)'; ctx.lineWidth = 1 / sc; ctx.beginPath(); ctx.moveTo(tp.x + sw(tp.x, tp.y), tp.y); ctx.lineTo(lx, ly - 7); ctx.stroke();
      glow(ctx, lx, ly, 46, c, .5 * on); ctx.fillStyle = mix('#3a1410', c, on); ctx.beginPath(); ctx.ellipse(lx, ly, 6.5, 8, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = rgba(P.flame, .9 * on); ctx.beginPath(); ctx.ellipse(lx, ly, 3, 4.2, 0, 0, TAU); ctx.fill();
    }
  }
  ctx.restore();
};
// 远景用：一整棵开满的树画一次存起来
TH.treeImg = (seed, o = {}) => M.cached('treeimg' + seed + JSON.stringify(o), 900, 760, (g) => { const T = TH.tree(seed, o.shape || {}); TH.drawTree(g, T, 450, 740, o.sc ?? 1, { t: 0, sway: 0, ...o }); });

// ---------------- 烟花（桃花形） ----------------
TH.firework = (ctx, x, y, R, t0, t, o = {}) => {
  const dt = t - t0, seed = o.seed ?? 5, life = o.life ?? 2.8; if (dt < -1 || dt > life) return;
  const col = o.col || P.pink, col2 = o.col2 || P.gold;
  if (dt < 0) { const k = 1 + dt, yy = lerp(H + 30, y, ease.out3(k)), xx = x + Math.sin(k * 9) * 5; for (let i = 0; i < 8; i++) glow(ctx, xx + Math.sin((k - i * .012) * 9) * 5, yy + i * 14, 7 - i * .6, P.gold, (.9 - i * .1) * (1 - k * .3)); return; }
  const k = dt / life, e = 1 - Math.exp(-dt * 3.4), n = o.n ?? 110, rot = o.rot ?? hash(seed, 9) * TAU;
  glow(ctx, x, y, R * (.5 + e), col, .35 * Math.exp(-dt * 3));
  for (let i = 0; i < n; i++) {
    const th = i / n * TAU + hash(i, seed) * .04, pet = .5 + .5 * Math.abs(Math.cos(2.5 * (th + rot)));
    const tw = (1 - k) ** 1.5 * (.55 + .45 * Math.sin(t * 28 + i * 2.4));
    for (let q = 0; q < 4; q++) {
      const eq = 1 - Math.exp(-Math.max(0, dt - q * .045) * 3.4), rr = R * pet * eq * (.82 + .18 * hash(i, seed + 1));
      glow(ctx, x + Math.cos(th) * rr, y + Math.sin(th) * rr + dt * dt * 22 * (1 + .5 * hash(i, seed + 2)), (q ? 5 : 8) * (1 - k * .5), q ? col : (i % 4 ? col : col2), tw * (1 - q * .24));
    }
  }
  for (let i = 0; i < 14; i++) { const th = i / 14 * TAU, rr = R * .16 * e; glow(ctx, x + Math.cos(th) * rr, y + Math.sin(th) * rr + dt * dt * 18, 6, col2, (1 - k) ** 2); }
};

// ---------------- 水面倒影：把 yLine 以上已经画好的东西镜像到下面 ----------------
TH.reflect = (ctx, yLine, depth, t, o = {}) => {
  const c = ctx.canvas, SC = c.width / W, strip = o.strip ?? 2, amp = o.amp ?? 6, sq = o.squash ?? 1, pa = ctx.globalAlpha;
  ctx.save(); ctx.setTransform(SC, 0, 0, SC, 0, 0); ctx.beginPath(); ctx.rect(0, yLine, W, depth); ctx.clip();
  ctx.fillStyle = o.base || '#060a1c'; ctx.fillRect(0, yLine, W, depth);
  ctx.globalAlpha = pa * (o.a ?? .8);
  for (let i = 0; i * strip < depth; i++) {
    const dy = i * strip, sy = yLine - (dy + strip) * sq; if (sy < 0) break;
    const kk = dy / depth, dx = Math.sin(dy * .075 + t * 2.1) * amp * (.25 + kk) + Math.sin(dy * .19 - t * 3.3) * amp * .3 * kk;
    ctx.drawImage(c, 0, sy * SC, c.width, strip * sq * SC, dx - 8, yLine + dy, W + 16, strip + .6);
  }
  ctx.globalAlpha = pa;
  ctx.fillStyle = TH.grad(ctx, 0, yLine, 0, yLine + depth, [[0, rgba(o.tint || '#081030', o.tintA0 ?? .25)], [1, rgba(o.tint || '#081030', o.tintA1 ?? .78)]]); ctx.fillRect(0, yLine, W, depth);
  if (o.glints !== 0) { ctx.globalCompositeOperation = 'lighter'; const n = o.glints ?? 70; for (let i = 0; i < n; i++) { const h1 = hash(i, 71), h2 = hash(i, 72), yy = yLine + 6 + h2 * h2 * (depth - 10), w = (14 + 50 * h1) * (.4 + (yy - yLine) / depth), a = Math.max(0, Math.sin(t * (1.2 + 2 * h1) + i * 2.3)); ctx.globalAlpha = pa * a * .22; ctx.fillStyle = o.glintCol || '#ffe2b0'; ctx.fillRect(((h1 * 7919) % 1) * W + Math.sin(t + i) * 12 - w / 2, yy, w, 1.6); } }
  ctx.restore();
};

// ---------------- 辉光（post）：亮的地方向外晕开 ----------------
const SM = {};
const small = (k, w, h) => { let c = SM[k]; if (!c || c.width !== w || c.height !== h) c = SM[k] = mkc(w, h); return c; };
TH.bloom = (ctx, amt = .5) => {
  if (amt <= 0.01) return;
  const c = ctx.canvas, w = c.width, h = c.height, s1 = small('b1', w >> 2, h >> 2), s2 = small('b2', w >> 3, h >> 3);
  // 只让亮处（约 0.55 以上）往外晕：先压暗再拉对比
  const g1 = s1.getContext('2d'); g1.globalCompositeOperation = 'copy'; g1.filter = 'blur(3px) brightness(0.62) contrast(3)'; g1.drawImage(c, 0, 0, s1.width, s1.height);
  g1.filter = 'none';
  const g2 = s2.getContext('2d'); g2.globalCompositeOperation = 'copy'; g2.filter = 'blur(5px)'; g2.drawImage(s1, 0, 0, s2.width, s2.height); g2.filter = 'none';
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'lighter'; ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
  ctx.globalAlpha = amt * .7; ctx.drawImage(s1, 0, 0, w, h); ctx.globalAlpha = amt; ctx.drawImage(s2, 0, 0, w, h); ctx.restore();
};
// 整个画面罩一层颜色（统一色调）
TH.tint = (ctx, col, a, mode = 'soft-light') => { if (a <= 0.005) return; ctx.save(); ctx.globalCompositeOperation = mode; ctx.globalAlpha *= a; ctx.fillStyle = col; ctx.fillRect(-300, -300, W + 600, H + 600); ctx.restore(); };
TH.fadeBlack = (ctx, a, col = '#000') => { if (a <= 0.003) return; ctx.save(); ctx.globalAlpha *= clamp(a); ctx.fillStyle = col; ctx.fillRect(-300, -300, W + 600, H + 600); ctx.restore(); };
// 雨丝
TH.rain = (ctx, t, a = 1, o = {}) => {
  if (a <= 0.01) return; const n = o.n ?? 260, sl = o.slant ?? -.18, pa = ctx.globalAlpha; ctx.save(); ctx.lineCap = 'round';
  for (let i = 0; i < n; i++) {
    const h1 = hash(i, 301), h2 = hash(i, 302), h3 = hash(i, 303), z = .4 + 1.6 * h3 * h3, sp = 1500 * (.6 + .5 * h2) * z;
    const y = ((h2 * 1300 + t * sp) % 1300) - 110, x = ((h1 * 2300 + y * sl + 2300) % 2300) - 190, len = 26 * z + 14;
    ctx.globalAlpha = pa * a * (.12 + .22 * h1) * Math.min(1, z); ctx.strokeStyle = o.col || '#bcd0e6'; ctx.lineWidth = .8 + z * .7;
    ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + sl * len, y + len); ctx.stroke();
  }
  ctx.restore(); ctx.globalAlpha = pa;
};

// ---------------- 竖排歌词（题在画上） ----------------
const GS = {};
const gspr = (ch, px, font, fill, shadow) => {
  const key = ch + px + font + fill + shadow; if (GS[key]) return GS[key];
  const pad = Math.ceil(px * .45), c = mkc(px + pad * 2, px + pad * 2), g = c.getContext('2d');
  g.font = `${px}px "${font}", "LXGWWenKai", serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  const cx = c.width / 2, cy = c.height / 2 + px * .03;
  if (shadow) { g.shadowColor = shadow; g.shadowBlur = px * .2; g.fillStyle = shadow; g.fillText(ch, cx, cy); g.shadowBlur = px * .09; g.fillText(ch, cx, cy); g.shadowBlur = 0; g.shadowColor = 'transparent'; }
  g.fillStyle = fill; g.fillText(ch, cx, cy);
  return (GS[key] = c);
};
TH.TONE = {
  night: { fill: '#f6eedd', wet: '#ffd2a0', shadow: 'rgba(4,6,18,.92)' },
  cold: { fill: '#eaf0ff', wet: '#bfd4ff', shadow: 'rgba(2,4,14,.92)' },
  warm: { fill: '#fff0d2', wet: '#ffb86a', shadow: 'rgba(20,6,4,.92)' },
  pink: { fill: '#fff4f6', wet: '#ffb3c8', shadow: 'rgba(40,6,26,.88)' },
  day: { fill: '#3a1c22', wet: '#c8344e', shadow: 'rgba(255,250,244,.95)' },
  dawn: { fill: '#fff6e8', wet: '#ffd08a', shadow: 'rgba(60,20,40,.85)' },
};
// LY[n] = { x, y, px, cols: ['赏花赋月', '不是我本领'], tone, hook: 前几个字放大, hpx, font, gap, stagger }
TH.LY = {};
TH.lyrics = (ctx, t) => {
  const lines = M.song.lines;
  for (let li = 0; li < lines.length; li++) {
    const L = lines[li], cfg = TH.LY[L.n]; if (!cfg) continue;
    const next = lines[li + 1], endBy = next ? next.t0 - .05 : 1e9, fade = clamp(endBy - L.t1, .12, cfg.fade ?? .4), hold = Math.min(endBy - fade, L.t1 + (cfg.hold ?? 1.1));   // 下一句开口前这一句已经收干净
    if (t < L.t0 - .06 || t > hold + fade) continue;
    const ex = clamp((t - hold) / fade), tone = TH.TONE[cfg.tone || 'night'], font = cfg.font || 'MaShanZheng', px0 = cfg.px ?? 124;
    if (cfg.band) { const b = cfg.band; blob(ctx, b[0], b[1], b[2], b[3], b[5] || '#0a0716', b[4] * smooth(L.t0 - .1, L.t0 + .4, t) * (1 - ex)); }   // 花太密的地方给字垫一块暗
    let j = 0, colX = cfg.x, amax = 0, rowY = cfg.y; const pa = ctx.globalAlpha, hz = !!cfg.horiz;   // horiz：横着写，cols 当成一行一行
    for (let ci = 0; ci < cfg.cols.length; ci++) {
      const txt = [...cfg.cols[ci]]; const isHook = cfg.hook && ci === 0, px = isHook ? (cfg.hpx ?? px0 * 1.5) : px0;
      let y = cfg.y + (ci > 0 ? (cfg.stagger ?? px0 * .55) * ci : 0) + (ci > 0 && cfg.hook ? (cfg.hookDrop ?? 0) : 0), xx = cfg.x + (hz && ci > 0 ? (cfg.indent ?? 0) * ci : 0);
      if (ci > 0) { colX -= (cfg.gap ?? 1.18) * (cfg.hook && ci === 1 ? (px0 + (cfg.hpx ?? px0 * 1.5)) / 2 : px0); rowY += (cfg.rowGap ?? 1.16) * (cfg.hook && ci === 1 ? (cfg.hpx ?? px0 * 1.5) : px0); }
      for (const ch of txt) {
        const c = L.chars[j++]; if (!c) break;
        const age = t - c.t, adv = px * (cfg.lead ?? 1.02);
        if (age >= -0.02) {
          const on = clamp((age + .02) / .26), a = smooth(0, .5, on) * (1 - ex), sc = 1 + .2 * (1 - ease.out3(on));
          const jx = (hash(j, L.n * 13 + 1) - .5) * px * .05, jr = (hash(j, L.n * 13 + 2) - .5) * .05;
          const s = (px + Math.ceil(px * .45) * 2) * sc, cy = (hz ? rowY + jx : y) + px / 2 - ex * 14;
          ctx.save(); ctx.translate(hz ? xx + px / 2 : colX + jx, cy); ctx.rotate(jr);
          ctx.globalAlpha = pa * a; ctx.drawImage(gspr(ch, px, font, tone.fill, tone.shadow), -s / 2, -s / 2, s, s);
          const wet = 1 - clamp(age / .55); if (wet > 0.01) { ctx.globalAlpha = pa * a * wet; ctx.drawImage(gspr(ch, px, font, tone.wet, null), -s / 2, -s / 2, s, s); }
          ctx.restore(); amax = Math.max(amax, a);
        }
        if (hz) xx += adv; else y += adv;
      }
    }
    ctx.globalAlpha = pa;
    if (amax > .02) M.logLyric(L.n, px0, amax, L.text);
  }
};
// 竖着写一列字（标题、落款）
TH.vtext = (ctx, str, x, y, px, o = {}) => {
  const font = o.font || 'MaShanZheng', pa = ctx.globalAlpha; let yy = y;
  [...str].forEach((ch, i) => {
    const k = o.reveal === undefined ? 1 : clamp(o.reveal * str.length - i); if (k <= 0) { yy += px * (o.lead ?? 1.04); return; }
    const s = (px + Math.ceil(px * .45) * 2) * (1 + .12 * (1 - ease.out3(k)));
    ctx.globalAlpha = pa * (o.a ?? 1) * smooth(0, .6, k); ctx.drawImage(gspr(ch, px, font, o.fill || '#f6eedd', o.shadow === undefined ? 'rgba(4,6,18,.9)' : o.shadow), x - s / 2, yy + px / 2 - s / 2, s, s);
    yy += px * (o.lead ?? 1.04);
  });
  ctx.globalAlpha = pa;
};
// 朱文小印
TH.seal = (ctx, str, x, y, px, a = 1) => {
  if (a <= 0.01) return; const n = [...str].length, w = px * 1.25, h = px * n * 1.04 + px * .3;
  ctx.save(); ctx.globalAlpha *= a; ctx.fillStyle = '#c8321f'; ctx.beginPath(); ctx.roundRect(x - w / 2, y, w, h, px * .12); ctx.fill();
  ctx.font = `${px}px "NotoSerifSC-900", serif`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#fff3e0';
  [...str].forEach((ch, i) => ctx.fillText(ch, x, y + px * .15 + px * .52 + i * px * 1.04)); ctx.restore();
};
})();
