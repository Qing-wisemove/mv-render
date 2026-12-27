/* 前程似锦 · 道具：城市、路灯、长椅、沙燕风筝、燕子、鸽群、箱子和吊牌、云锦纹样、地砖俯视 */
(() => {
'use strict';
const M = MV.M, W = 1920, H = 1080, TAU = Math.PI * 2, TH = window.TH, QC = window.QC, C = QC.C;
const { clamp, lerp, smooth, hash, noise, ease } = M, { glow, blob, rgba, mixHex, mkc, grad } = TH, { limb, wrap, poly, circ } = QC;

// ---------------- 城市轮廓：三层，越远越浅 ----------------
// col 近处颜色，far 远处颜色，win 亮着的窗的比例，old = 旧日（矮楼、水塔、烟囱）
QC.city = (ctx, y, o = {}) => {
  const old = !!o.old, seed = o.seed ?? 5, ox = o.ox ?? 0, a = o.a ?? 1; ctx.save(); ctx.globalAlpha *= a;
  for (let k = 0; k < 3; k++) {
    const key = `city${seed}${old}${k}`, img = M.cached(key, 2600, 460, (g) => {
      const r = M.rng(seed * 131 + k * 17 + 3); g.fillStyle = '#fff'; let x = -40; while (x < 2640) {
        const w = (old ? 90 : 52) + r() * (old ? 150 : 90), hh = (old ? [70, 62, 50][k] + r() * [60, 60, 70][k] : [230, 160, 90][k] * (.35 + r() * r() * 1.25)); g.fillRect(x, 460 - hh, w, hh + 2);
        if (!old && r() < .3) g.fillRect(x + w * .3, 460 - hh - 14 - r() * 18, w * .4, 60); if (!old && r() < .14) g.fillRect(x + w * .48, 460 - hh - 50 - r() * 30, 3, 80);
        if (old && r() < .35) { g.beginPath(); g.moveTo(x - 6, 460 - hh); g.lineTo(x + w / 2, 460 - hh - 34); g.lineTo(x + w + 6, 460 - hh); g.fill(); } if (old && r() < .10) { g.fillRect(x + w * .4, 460 - hh - 130, 18, 140); } if (old && r() < .12) { g.fillRect(x + w * .3, 460 - hh - 50, 5, 60); g.fillRect(x + w * .6, 460 - hh - 50, 5, 60); g.beginPath(); g.ellipse(x + w * .48, 460 - hh - 62, 34, 22, 0, 0, TAU); g.fill(); }
        x += w + (r() < .3 ? r() * 40 : 2);
      }
    });
    const c = mkT(key + o.col + o.far + (o.haze || ''), img, mixAny(o.far || '#3b4c5a', o.col || '#101a24', k / 2), o.haze, 1 - k * .42); ctx.drawImage(c, -340 + ox * (.3 + .35 * k), y - 458);
  }
  if (o.win) { const n = 330; for (let i = 0; i < n; i++) { const h1 = hash(i, seed + 7), h2 = hash(i, seed + 8), h3 = hash(i, seed + 9); if (h3 > o.win) continue; const x = h1 * 2100 - 90 + ox * .8, yy = y - 8 - h2 * h2 * (old ? 70 : 105) , wm = h2 > .5 ? '#ffd79a' : '#ffe9c4'; ctx.globalAlpha = a * (.4 + .5 * hash(i, 4)) * clamp((o.win - h3) * 12); ctx.fillStyle = wm; ctx.fillRect(x, yy, 3.4, 4.6); } }
  ctx.restore();
};
const mixAny = (a, b, k) => mixHex(a, b, k); const TT = {}; const mkT = (key, img, col, hz, hk) => { const kk = key + col; if (TT[kk]) return TT[kk]; const c = mkc(img.width, img.height), g = c.getContext('2d'); g.drawImage(img, 0, 0); g.globalCompositeOperation = 'source-in'; g.fillStyle = col; g.fillRect(0, 0, c.width, c.height); if (hz) { g.globalCompositeOperation = 'source-atop'; const q = g.createLinearGradient(0, 120, 0, 460); q.addColorStop(0, rgba(hz, 0)); q.addColorStop(1, rgba(hz, .85 * hk)); g.fillStyle = q; g.fillRect(0, 0, c.width, c.height); } return (TT[kk] = c); };

// ---------------- 路灯：双头圆灯 ----------------
QC.lamp = (ctx, x, y, h, on = 1, o = {}) => {
  const L = o.light || QC.L.night, col = o.col || '#121b24', gl = o.gl || '#ffd59a', s = h / 420, t = M.t; const heads = o.old ? [[0, -h + 6]] : [[-46 * s, -h + 42 * s], [46 * s, -h + 42 * s]];
  QC.lit(ctx, [x - 90 * s, y - h - 40 * s, 180 * s, h + 50 * s], L, (g) => { g.save(); g.translate(x, y); g.fillStyle = col; poly(g, [[-5 * s, 0], [-3.2 * s, -h + 10 * s], [3.2 * s, -h + 10 * s], [5 * s, 0]], col); g.fillRect(-14 * s, -26 * s, 28 * s, 26 * s); g.fillRect(-10 * s, -60 * s, 20 * s, 36 * s); if (!o.old) { g.strokeStyle = col; g.lineWidth = 5 * s; g.beginPath(); g.moveTo(-46 * s, -h + 62 * s); g.quadraticCurveTo(-46 * s, -h + 92 * s, 0, -h + 96 * s); g.quadraticCurveTo(46 * s, -h + 92 * s, 46 * s, -h + 62 * s); g.stroke(); poly(g, [[-5 * s, -h + 10 * s], [0, -h - 26 * s], [5 * s, -h + 10 * s]], col); } for (const [hx, hy] of heads) circ(g, hx, hy, 21 * s, mixHex('#2a3743', '#fff0cf', on)); g.restore(); });
  if (on > .01) for (const [hx, hy] of heads) { glow(ctx, x + hx, y + hy, 150 * s, gl, .55 * on); glow(ctx, x + hx, y + hy, 420 * s, gl, .16 * on); glow(ctx, x + hx, y + hy, 34 * s, '#fff6e0', .9 * on); }
};
// 地上的一团灯光
QC.pool = (ctx, x, y, r, a, col = '#ffcf8a') => { ctx.save(); ctx.translate(x, y); ctx.scale(1, .22); glow(ctx, 0, 0, r, col, a); ctx.restore(); };

// ---------------- 长椅：从背后看 / 从正面看。x = 中心，y = 地面，u = 人的头高 ----------------
QC.bench = (ctx, x, y, u, part, light, o = {}) => {
  const w = o.w ?? 7.6, col = o.col || '#5a4636', irn = o.iron || '#1a2229';
  QC.lit(ctx, [x - (w / 2 + 1) * u, y - 3.6 * u, (w + 2) * u, 3.8 * u], { ...light, dx: light.dx * u / 50, dy: light.dy * u / 50 }, (g) => {
    g.save(); g.translate(x, y); g.scale(u, u); const pl = (yy, hh, k) => { g.fillStyle = mixHex(col, '#000000', k); g.beginPath(); g.roundRect(-w / 2, yy, w, hh, .06); g.fill(); g.strokeStyle = 'rgba(0,0,0,.22)'; g.lineWidth = .02; for (let i = 0; i < 4; i++) { g.beginPath(); const yv = yy + hh * (.2 + i * .2); g.moveTo(-w / 2 + .1, yv); for (let q = 1; q < 12; q++) g.lineTo(-w / 2 + w * q / 12, yv + (hash(q, i + yy * 50 | 0) - .5) * .05); g.stroke(); } };
    if (part === 'seat' || part === 'all') { for (const s of [-1, 1]) { g.fillStyle = irn; g.fillRect(s * (w / 2 - .7) - .09, -1.75, .18, 1.75); g.beginPath(); g.ellipse(s * (w / 2 - .7), -.03, .34, .07, 0, 0, TAU); g.fill(); } pl(-1.93, .22, .25); }
    if (part === 'back' || part === 'all') { for (const s of [-1, 1]) { g.fillStyle = irn; g.fillRect(s * (w / 2 - .7) - .07, -3.25, .14, 1.6); } pl(-3.32, .40, 0); pl(-2.80, .40, .06); pl(-2.28, .30, .12); }
    g.restore();
  });
};

// ---------------- 云锦纹样（可以平铺） ----------------
const cloudM = (g, s, c1, c2, c3) => {   // 如意云头：三个往里卷的卷 + 飘带一样的尾巴，层层退晕
  const body = (grow, col) => { g.fillStyle = col; g.beginPath(); for (const [x, y, r] of [[-.62, .10, .40], [.62, .10, .40], [0, -.22, .52], [-.30, .22, .30], [.30, .22, .30]]) { g.moveTo((x) * s + (r + grow) * s, y * s); g.arc(x * s, y * s, (r + grow) * s, 0, TAU); } g.fill(); g.beginPath(); g.moveTo(-.9 * s, (.42 + grow) * s); g.bezierCurveTo(.2 * s, (.62 + grow) * s, 1.0 * s, (.30 + grow) * s, 2.1 * s, .62 * s); g.bezierCurveTo(1.2 * s, (.16 - grow) * s, .4 * s, .1 * s, -.4 * s, .1 * s); g.fill(); };
  body(.07, c1); body(.02, c2); body(-.09, c3); body(-.17, c2);
  const curl = (x, y, r, d) => { g.strokeStyle = c1; g.lineWidth = s * .075; g.lineCap = 'round'; g.beginPath(); for (let i = 0; i <= 40; i++) { const q = i / 40, a = -.4 + q * TAU * 1.45, rr = r * (1 - q * .86); const px = (x + Math.cos(a) * rr * d) * s, py = (y - Math.sin(a) * rr) * s; i ? g.lineTo(px, py) : g.moveTo(px, py); } g.stroke(); };
  curl(-.62, .10, .32, -1); curl(.62, .10, .32, 1); curl(0, -.22, .42, 1); g.lineWidth = s * .05; g.beginPath(); g.moveTo(-.2 * s, .36 * s); g.bezierCurveTo(.5 * s, .46 * s, 1.1 * s, .30 * s, 1.8 * s, .53 * s); g.stroke(); };
const flowerM = (g, s, c1, c2, c3) => { for (let i = 0; i < 8; i++) { g.save(); g.rotate(i * TAU / 8); g.fillStyle = i % 2 ? c1 : c2; g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(-.42 * s, -.35 * s, -.3 * s, -.95 * s, 0, -s); g.bezierCurveTo(.3 * s, -.95 * s, .42 * s, -.35 * s, 0, 0); g.fill(); g.restore(); } circ(g, 0, 0, .26 * s, c3); circ(g, 0, 0, .13 * s, c1); };
QC.brocade = (kind = 'warm') => M.cached('brocade' + kind, 1024, 1024, (g) => {
  const P = { warm: ['#7e2f38', '#e9b865', '#d4634a', '#f3dcb0', '#3f7c84', '#f0a08a'], cold: ['#20344a', '#9fb4bd', '#46607a', '#d6dcd8', '#d4634a', '#6f8ea0'], dawn: ['#a24a52', '#ffd48a', '#ee8672', '#fff0d0', '#4b7f97', '#ffb7a0'] }[kind];
  g.fillStyle = P[0]; g.fillRect(0, 0, 1024, 1024); g.strokeStyle = rgba(P[1], .16); g.lineWidth = 3; for (let i = -8; i < 24; i++) { g.beginPath(); g.moveTo(i * 64, 0); g.lineTo(i * 64 + 1024, 1024); g.moveTo(i * 64 + 1024, 0); g.lineTo(i * 64, 1024); g.stroke(); }
  const put = (x, y, f) => { for (const dx of [-1024, 0, 1024]) for (const dy of [-1024, 0, 1024]) { g.save(); g.translate(x + dx, y + dy); f(); g.restore(); } };
  for (let r = 0; r < 4; r++) for (let q = 0; q < 2; q++) { const x = q * 512 + (r % 2) * 256 + 128, y = r * 256 + 128, k = (q + r * 2) % 3, cs = [[P[1], P[2], P[3]], [P[1], P[4], P[3]], [P[1], P[5], P[2]]][k]; put(x, y, () => { if ((r + q) % 2) g.scale(-1, 1); cloudM(g, 118, ...cs); }); put(x + 256, y, () => { g.rotate(r * .4); flowerM(g, 62, P[2], P[5], P[1]); }); }
});

// ---------------- 沙燕风筝：身上是云锦 ----------------
const kiteImg = () => M.cached('kite', 1000, 1000, (g) => {
  g.translate(500, 470); const red = '#d4634a', dk = '#3a1f22', cr = '#f3e6c8', gd = '#e9b865', bl = '#33596b';
  const wing = (s) => { g.save(); g.scale(s, 1); g.beginPath(); g.moveTo(30, -90); g.bezierCurveTo(150, -210, 330, -230, 470, -120); g.bezierCurveTo(480, -60, 440, -10, 400, 20); g.bezierCurveTo(300, -40, 180, -20, 40, 60); g.closePath(); g.fillStyle = red; g.fill(); g.save(); g.clip(); g.globalAlpha = .9; g.drawImage(QC.brocade('dawn'), -40, -260, 560, 560); g.restore(); g.lineWidth = 9; g.strokeStyle = dk; g.stroke(); g.beginPath(); g.moveTo(470, -120); g.bezierCurveTo(480, -60, 440, -10, 400, 20); g.bezierCurveTo(380, -30, 390, -90, 470, -120); g.fillStyle = dk; g.fill(); g.restore(); };
  for (const s of [-1, 1]) { g.save(); g.scale(s, 1); g.beginPath(); g.moveTo(8, 150); g.bezierCurveTo(70, 210, 150, 300, 215, 440); g.lineTo(150, 420); g.bezierCurveTo(100, 340, 50, 280, 0, 230); g.closePath(); g.fillStyle = bl; g.fill(); g.lineWidth = 8; g.strokeStyle = dk; g.stroke(); g.fillStyle = gd; for (let i = 0; i < 3; i++) { g.beginPath(); g.ellipse(70 + i * 34, 245 + i * 52, 9, 20, -.6, 0, TAU); g.fill(); } g.restore(); }
  wing(-1); wing(1); g.beginPath(); g.moveTo(0, -215); g.bezierCurveTo(95, -210, 105, -110, 78, -60); g.bezierCurveTo(100, 40, 70, 150, 0, 210); g.bezierCurveTo(-70, 150, -100, 40, -78, -60); g.bezierCurveTo(-105, -110, -95, -210, 0, -215); g.fillStyle = cr; g.fill(); g.lineWidth = 9; g.strokeStyle = dk; g.stroke();
  g.beginPath(); g.moveTo(0, -215); g.bezierCurveTo(95, -210, 105, -110, 78, -60); g.quadraticCurveTo(0, -110, -78, -60); g.bezierCurveTo(-105, -110, -95, -210, 0, -215); g.fillStyle = dk; g.fill(); for (const s of [-1, 1]) { circ(g, s * 38, -140, 15, cr); circ(g, s * 36, -138, 7, dk); } poly(g, [[-13, -100], [13, -100], [0, -72]], gd); g.save(); g.translate(0, 50); flowerM(g, 52, red, '#f0a08a', gd); g.restore(); });
QC.kite = (ctx, x, y, s, rot = 0, o = {}) => { const im = kiteImg(); ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s * (o.fx ?? 1) / 500, s * (o.fy ?? 1) / 500); if (o.light) QC.lit(ctx, [-500, -500, 1000, 1000], { ...o.light, dx: o.light.dx * 4, dy: o.light.dy * 4 }, (g) => g.drawImage(im, -500, -470)); else ctx.drawImage(im, -500, -470); ctx.restore(); };
// 真燕子（侧飞）：flap -1..1
QC.swallow = (ctx, x, y, s, rot, flap, o = {}) => { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s * (o.flip ? -1 : 1), s); const c = o.col || '#1d2a3a', b = o.belly || '#f1e3cb';
  ctx.fillStyle = mixHex(c, '#000000', .25); ctx.beginPath(); ctx.moveTo(.18, -.03); ctx.quadraticCurveTo(-.10, -.45 * flap - .1, -.78, -1.0 * flap - .05); ctx.quadraticCurveTo(-.36, -.25 * flap, -.26, .02); ctx.fill();
  ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(-.30, -.02); ctx.quadraticCurveTo(-.8, -.05, -1.35, -.20); ctx.quadraticCurveTo(-.85, .02, -.62, .04); ctx.quadraticCurveTo(-.95, .10, -1.30, .26); ctx.quadraticCurveTo(-.7, .14, -.28, .08); ctx.fill();
  ctx.beginPath(); ctx.moveTo(.66, .0); ctx.quadraticCurveTo(.50, -.16, .30, -.15); ctx.quadraticCurveTo(-.05, -.16, -.40, .0); ctx.quadraticCurveTo(-.05, .20, .28, .15); ctx.quadraticCurveTo(.50, .12, .66, .0); ctx.fill(); ctx.fillStyle = b; ctx.beginPath(); ctx.moveTo(.42, .09); ctx.quadraticCurveTo(.1, .22, -.38, .04); ctx.quadraticCurveTo(.0, .06, .42, .09); ctx.fill(); ctx.fillStyle = '#c4523c'; ctx.beginPath(); ctx.ellipse(.47, .055, .10, .045, .1, 0, TAU); ctx.fill();
  ctx.fillStyle = mixHex(c, '#ffffff', .08); ctx.beginPath(); ctx.moveTo(.22, -.02); ctx.quadraticCurveTo(-.02, .55 * -flap - .02, -.62, 1.25 * -flap - .04); ctx.quadraticCurveTo(-.34, .34 * -flap + .02, -.22, .05); ctx.fill(); ctx.restore(); };
// 鸽子：一群从 (x0,y0) 附近一起飞起来。dt = 起飞后几秒
QC.pigeons = (ctx, dt, o = {}) => { const n = o.n ?? 60, sd = o.seed ?? 3; for (let i = 0; i < n; i++) { const h1 = hash(i, sd), h2 = hash(i, sd + 1), h3 = hash(i, sd + 2), h4 = hash(i, sd + 3), d = dt - h1 * (o.spread ?? .7); const x0 = (o.x0 ?? 200) + h2 * (o.w0 ?? 1500), y0 = (o.y0 ?? 860) + h3 * (o.h0 ?? 140), s = (o.s ?? 20) * (.55 + .9 * h3) ; let x = x0, y = y0, fl = 0, a = 1; if (d > 0) { const v = 260 + 380 * h4; x += (h2 - .5 + (o.dir ?? .3)) * v * d * 1.1 + Math.sin(d * 1.3 + i) * 30; y -= v * d * .72 + 40 * d * d * h1; fl = Math.sin(d * (17 + 5 * h1) + i * 2); } else if (o.ground === false) continue; if (y < -80 || x < -80 || x > W + 80) continue;
    const c = h4 > .7 ? '#e9ecea' : h4 > .35 ? '#7d8b95' : '#4c5a65'; ctx.save(); ctx.translate(x, y); if ((h2 - .5 + (o.dir ?? .3)) < 0) ctx.scale(-1, 1); ctx.rotate(d > 0 ? -.42 : 0); ctx.scale(s, s); const c2 = o.tint ? mixHex(c, o.tint, o.tintA ?? .4) : c; if (d > 0) { ctx.fillStyle = mixHex(c2.startsWith('#') ? c2 : '#7d8b95', '#000000', .2); ctx.beginPath(); ctx.moveTo(.25, -.05); ctx.quadraticCurveTo(-.05, -.7 * fl, -.5, -1.15 * fl); ctx.quadraticCurveTo(-.4, -.3 * fl, -.35, 0); ctx.fill(); }
    ctx.fillStyle = c2; ctx.beginPath(); ctx.ellipse(0, 0, .55, .21, .05, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.arc(.52, -.13 - (d > 0 ? 0 : .12), .15, 0, TAU); ctx.fill(); poly(ctx, [[-.42, -.1], [-1.0, -.04], [-.95, .14], [-.4, .1]], c2); if (d > 0) { ctx.beginPath(); ctx.moveTo(.28, -.05); ctx.quadraticCurveTo(0, .8 * -fl, -.42, 1.3 * -fl); ctx.quadraticCurveTo(-.34, .36 * -fl, -.32, .03); ctx.fill(); } ctx.restore(); } };

// ---------------- 行李箱 + 吊牌 ----------------
QC.suitcase = (ctx, x, y, s, light, o = {}) => { QC.lit(ctx, [x - s, y - s * 2.3, s * 2, s * 2.4], light, (g) => { g.save(); g.translate(x, y); g.scale(s, s); g.strokeStyle = '#3a4149'; g.lineWidth = .05; if (o.handle !== 0) { g.beginPath(); g.moveTo(-.2, -1.3); g.lineTo(-.2, -2.0); g.lineTo(.2, -2.0); g.lineTo(.2, -1.3); g.stroke(); } g.fillStyle = '#c9a25a'; g.beginPath(); g.roundRect(-.5, -1.4, 1.0, 1.3, .12); g.fill(); g.strokeStyle = 'rgba(70,48,18,.5)'; g.lineWidth = .035; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(-.3 + i * .2, -1.3); g.lineTo(-.3 + i * .2, -.2); g.stroke(); } for (const q of [-.36, .36]) circ(g, q, -.05, .07, '#15191d'); g.restore(); }); };
QC.tag = (ctx, x, y, s, rot, txt, o = {}) => { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); const w = s * (o.w ?? (txt.length * .92 + 1.3)), h = s * 1.7; ctx.fillStyle = 'rgba(8,12,18,.28)'; ctx.beginPath(); ctx.roundRect(5, s * .1 + 7, w, h, s * .2); ctx.fill(); ctx.fillStyle = o.col || C.paper; ctx.beginPath(); ctx.moveTo(s * .45, 0); ctx.lineTo(w, 0); ctx.lineTo(w, h); ctx.lineTo(s * .45, h); ctx.lineTo(0, h * .72); ctx.lineTo(0, h * .28); ctx.closePath(); ctx.fill(); circ(ctx, s * .42, h / 2, s * .16, '#6a5030'); circ(ctx, s * .42, h / 2, s * .09, '#1b1510'); ctx.fillStyle = o.ink || '#33261a'; ctx.font = `${s}px "LXGWWenKai", serif`; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText(txt, s * .85, h / 2 + s * .04); ctx.restore(); };

// ---------------- 俯视的地砖：格子就是经纬 ----------------
QC.topfloor = (ctx, o = {}) => { const s = o.s ?? 90, ox = o.ox ?? 0, oy = o.oy ?? 0, c0 = o.c0 || '#33424f', c1 = o.c1 || '#1c2731', ln = o.ln || '#141d26'; ctx.save(); ctx.translate(W / 2 + ox, H / 2 + oy); ctx.rotate(o.rot ?? 0); const n = Math.ceil(1500 / s), i0 = 0; for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) { const h1 = hash(i + 400, j + 900); ctx.fillStyle = mixHex(c1, c0, .30 + .5 * h1); ctx.fillRect(i * s, j * s, s + .6, s + .6); }
  ctx.strokeStyle = ln; ctx.lineWidth = Math.max(1, s * (o.lw ?? .035)); ctx.beginPath(); for (let i = -n; i <= n; i++) { ctx.moveTo(i * s, -n * s); ctx.lineTo(i * s, n * s); ctx.moveTo(-n * s, i * s); ctx.lineTo(n * s, i * s); } ctx.stroke(); ctx.restore(); };
// 空气里的浮尘：很小、很淡，一直在慢慢飘
const NOMOTE = { thread: 1, booster: 1, footprints: 1, snapshot: 1, studio: 1, square: 1, rails: 1, follow: 1, oldsquare: 1, steady: 1 };
QC.motes = (ctx, t) => { const sc = M.shot().scene; if (NOMOTE[sc] || t > 260.4) return; for (let i = 0; i < 34; i++) { const z = .4 + hash(i, 91) * 1.3, x = ((hash(i, 92) * 2100 + t * 26 * z + Math.sin(t * .7 + i) * 40) % 2100) - 90, y = ((hash(i, 93) * 1240 - t * 11 * z + Math.sin(t * .9 + i * 2) * 26) % 1240 + 1240) % 1240 - 80; glow(ctx, x, y, 5 + 9 * z, '#ffe4bc', (.12 + .20 * hash(i, 94)) * (.6 + .4 * Math.sin(t * (1 + z) + i * 3))); } };
// 暗角 + 颗粒
QC.vig = (ctx, a = .5) => { const g = M.cached('vig', 960, 540, (q) => { const r = q.createRadialGradient(480, 260, 200, 480, 270, 620); r.addColorStop(0, 'rgba(0,0,0,0)'); r.addColorStop(1, 'rgba(4,8,14,1)'); q.fillStyle = r; q.fillRect(0, 0, 960, 540); }); ctx.save(); ctx.globalAlpha *= a; ctx.drawImage(g, 0, 0, W, H); ctx.restore(); };
QC.fill = (ctx, c) => { ctx.fillStyle = c; ctx.fillRect(-400, -400, W + 800, H + 800); };
// 在 (cx, cy) 周围缩放、平移着画
QC.cam = (ctx, z, cx, cy, f, dx = 0, dy = 0, rot = 0) => { ctx.save(); ctx.translate(cx + dx, cy + dy); ctx.rotate(rot); ctx.scale(z, z); ctx.translate(-cx, -cy); f(ctx); ctx.restore(); };
// 广场远景全套：天、城、灯、积水
QC.stage = (ctx, sky, o = {}) => { const hor = o.hor ?? 640; QC.sky(ctx, sky, { hor, ...(o.sky || {}) }); if (o.above) o.above(ctx); QC.city(ctx, hor + 3, { col: '#0f1922', far: '#34495a', win: 0, ...(o.city || {}) }); const X = o.lamps || [[190, 660, 330], [520, 652, 200], [1440, 652, 200], [1750, 660, 330]]; for (const [x, y, h] of X) QC.lamp(ctx, x, y, h, o.on ?? 0, { light: o.light, old: o.old, col: o.lampCol }); if (o.mid) o.mid(ctx); QC.plaza(ctx, { hor, ...(o.floor || {}) }); if (o.on > .01) for (const [x, y, h] of X) QC.pool(ctx, x, y + 14, h * 1.1, .28 * o.on); };
})();
