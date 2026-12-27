/* 前程似锦 · 前奏 + 第一段主歌前半：线 → 夜里的广场 → 长椅 → 第28句 */
(() => {
'use strict';
const M = MV.M, W = 1920, H = 1080, TAU = Math.PI * 2, TH = window.TH, Q = window.QC, C = Q.C, S = Q.shots, L = Q.L;
const { clamp, lerp, smooth, hash, ease } = M, { glow, blob, rgba, mixHex, mkc } = TH;
const T0 = (n) => M.lineN(n).t0, WD = (n, w) => M.word(n, w), IO = ease.inOut2, IO3 = ease.inOut3;
// 各种天色配的城市和地面
const SET = Q.SET = {
  night: { sky: 'night', on: 1, light: L.lamp, city: { win: .8, far: '#1a2938', haze: '#30445a', col: '#0b131c' } },
  blue: { sky: 'blue', on: .9, light: L.blue, city: { win: .4, far: '#3a5163', haze: '#6f8c9c', col: '#13202b' }, floor: { cNear: '#1b2a37', cFar: '#4a6373' } },
  dawn: { sky: 'dawn', on: 0, light: L.dawn, city: { haze: '#c9967c', win: .08 } },
  rise: { sky: 'rise', on: 0, light: L.dawn, city: { haze: '#dfae8a', far: '#50677a', col: '#1a2834' }, floor: { cNear: '#2b3a46', cFar: '#77848a' } },
  grey: { sky: 'grey', on: 0, light: L.grey, lampCol: '#4a565d', city: { col: '#5a6870', far: '#8a979c', haze: '#a9b3b4' }, floor: { cNear: '#5c6a71', cFar: '#8f9b9f', cLine: '#4a565d', wet: .55 } },
  memory: { sky: 'memory', on: 0, light: L.mem, old: 1, lampCol: '#5b574a', lamps: [[330, 655, 250], [1600, 655, 250]], city: { old: 1, seed: 9, col: '#75705f', far: '#a49a86', haze: '#d2b998' }, floor: { cNear: '#857d6c', cFar: '#b9aa90', cLine: '#6f6754', wet: .30, tile: .8 } },
  memnight: { sky: 'memnight', on: 1, light: L.lamp, old: 1, lampCol: '#1d231d', lamps: [[330, 655, 250], [1600, 655, 250]], city: { old: 1, seed: 9, win: .5, col: '#121814', far: '#2a332a', haze: '#474c38' }, floor: { cNear: '#1b211c', cFar: '#3a4034', cLine: '#121612', wet: .35, tile: .8 } },
};
const merge = (a, b) => ({ ...a, ...b, sky: a.sky, sky2: b.sky2, city: { ...a.city, ...(b.city || {}) }, floor: { ...a.floor, ...(b.floor || {}) } });
// 场景：Q.set(ctx, 'dawn', {hor, sky:{…}, city:{…}, floor:{…}, on, mid})
const set = Q.set = (ctx, name, o = {}) => { const s = merge(SET[name], o); Q.stage(ctx, o.mix || s.sky, { ...s, sky: o.sky }); return s.light; };

// 俯视的人：头和肩
Q.topPerson = (ctx, who, x, y, u, ang, o = {}) => { const w = Q.WHO[who]; ctx.save(); ctx.translate(x, y); if (o.sh) { ctx.save(); ctx.globalAlpha *= o.shA ?? .5; ctx.fillStyle = '#05090e'; Q.wrap(ctx, [[0, 0, .5 * u], [o.sh[0], o.sh[1], .42 * u]], '#05090e'); ctx.restore(); } ctx.rotate(ang); ctx.scale(u, u); ctx.fillStyle = w.coat; ctx.beginPath(); ctx.ellipse(0, 0, .52, .95 * w.w, 0, 0, TAU); ctx.fill(); if (o.leg) { Q.limb(ctx, [.2, -.3], [1.4, -.3], .28, .2, w.leg); Q.limb(ctx, [.2, .3], [1.4, .3], .28, .2, w.leg); ctx.fillStyle = w.coat; ctx.beginPath(); ctx.ellipse(.1, 0, .62, .92 * w.w, 0, 0, TAU); ctx.fill(); } ctx.fillStyle = w.hair === 'cap' ? w.cap : w.hairC; ctx.beginPath(); ctx.ellipse(.05, 0, .46, .42, 0, 0, TAU); ctx.fill(); if (w.hair === 'cap') { ctx.beginPath(); ctx.ellipse(.42, 0, .22, .30, 0, 0, TAU); ctx.fill(); } ctx.restore(); };
Q.topBench = (ctx, x, y, w, h, o = {}) => { const col = o.col || '#5a4636'; ctx.save(); ctx.translate(x, y); ctx.rotate(o.rot || 0); ctx.fillStyle = 'rgba(4,8,12,.45)'; ctx.fillRect(-w / 2 + h * .25, -h / 2 + h * .35, w, h); for (let i = 0; i < 4; i++) { ctx.fillStyle = mixHex(col, '#000000', .05 + .08 * (i % 2)); ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2 + i * h / 4 + h * .02, w, h / 4 - h * .04, h * .03); ctx.fill(); if (h > 90) { ctx.strokeStyle = 'rgba(0,0,0,.18)'; ctx.lineWidth = h * .006; for (let k = 0; k < 3; k++) { ctx.beginPath(); const yy = -h / 2 + (i + .25 + k * .25) * h / 4; ctx.moveTo(-w / 2 + 8, yy); for (let q = 1; q <= 14; q++) ctx.lineTo(-w / 2 + w * q / 14, yy + (hash(q, i * 7 + k) - .5) * h * .02); ctx.stroke(); } } } if (o.light) { ctx.strokeStyle = o.light; ctx.globalAlpha *= .7; ctx.lineWidth = Math.max(1.5, h * .014); ctx.beginPath(); ctx.moveTo(-w / 2, -h / 2); ctx.lineTo(w / 2, -h / 2); ctx.stroke(); } ctx.restore(); };
// 坐在长椅上的两个人（背影）
Q.pairBench = (ctx, x, y, u, light, o = {}) => { const f = (g) => { Q.bench(g, x, y, u, 'seat', light, o.bench); if (o.me !== 0) Q.figFB(g, o.whoA || 'me', x - (o.gap ?? 1.25) * u, y, u, light, { sit: 1, tilt: o.tA || 0, ...(o.A || {}) }); if (o.you !== 0) Q.figFB(g, o.whoB || 'you', x + (o.gap ?? 1.25) * u, y, u * (o.kB ?? .95), light, { sit: 1, tilt: o.tB || 0, ...(o.B || {}) }); Q.bench(g, x, y, u, 'back', light, o.bench); }; Q.mirror(ctx, y, f, { a: o.mir ?? .38 }); f(ctx); };

// ===== 前奏 =====
// 黑里一根线，跟着钢琴振；定下来就是地平线。题字用线勾出来，“锦”字只有线、没有织上
S.thread = (ctx, s) => {
  const t = s.t; Q.fill(ctx, '#05080d'); const sk = smooth(7.9, 10.3, t); if (sk > 0) { ctx.save(); ctx.globalAlpha = sk; set(ctx, 'night', { hor: 700, on: sk, sky: { wind: .01 } }); ctx.restore(); TH.fadeBlack(ctx, (1 - sk) * .6, '#05080d'); }
  const rv = IO(clamp((t + .1) / 5.2)), on = M.events('kick'); const vib = (u) => { let a = 0; for (const k of on) { const d = t - k; if (d < 0) break; if (d < 2.2) a += Math.sin(u * Math.PI * (2 + (Math.round(k * 7) % 4))) * Math.sin(d * 34) * Math.exp(-d * 2.6) * 20; } return clamp(a, -46, 46); };
  const y0 = 700; Q.thread(ctx, (u) => [u * W, y0 + vib(u) * (1 - sk * .8) + Math.sin(u * 6 + t * .7) * 5 * (1 - sk)], { to: rv, w: 2.6, tip: rv < 1 ? 40 : 0, a: 1 - sk * .55, n: 160 });
  
  const tA = 2.8, tf = 1 - smooth(8.9, 10.0, t); if (t > tA && tf > 0) { ctx.save(); ctx.globalAlpha = tf; ctx.font = '176px "NotoSerifSC-700", serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
    [...'前程似锦'].forEach((ch, i) => { const k = clamp((t - tA - i * .62) / 2.6), x = 960 + (i - 1.5) * 270, y = 470 - 0; if (k <= 0) return; ctx.save(); ctx.setLineDash([IO(k) * 520, 2000]); ctx.strokeStyle = C.gold; ctx.lineWidth = 2; ctx.shadowColor = '#e9b865'; ctx.shadowBlur = 14; ctx.strokeText(ch, x, y); ctx.restore(); if (i < 3) { ctx.save(); ctx.globalAlpha *= smooth(.55, 1, k) * .95; ctx.fillStyle = '#f4ead6'; ctx.fillText(ch, x, y); ctx.restore(); } else { ctx.save(); ctx.globalAlpha *= smooth(.5, 1, k); for (let q = 0; q < 6; q++) { const xx = x - 78 + q * 30; Q.thread(ctx, (u) => [xx + Math.sin(u * 5 + q + t) * 9 * u, y + 84 + u * (150 + 0)], { w: 1.2, a: .55, n: 30, glow: .5, core: 0 }); } ctx.restore(); } });
    ctx.globalAlpha = tf * smooth(5.4, 6.6, t); Q.txt(ctx, '词 / 曲 / 唱　许嵩', 960, 850, 34, { font: 'LXGWWenKai', fill: '#cdbf9f' }); ctx.restore(); }
};
// 夜里两个人拖着箱子走进广场
S.nightwalk = (ctx, s) => {
  const p = s.p, z = lerp(1.0, 1.13, IO(p)), cx = 960, cy = 760; Q.cam(ctx, z, cx, cy, (c) => {
    const Lg = set(c, 'night', { hor: 700, lamps: [[210, 722, 370], [560, 712, 230], [1400, 712, 230], [1720, 722, 370]], sky: { wind: .01 } });
    const v = 92, xm = 470 + (s.t - s.t0) * v, u = 40, ph = xm / (Q.STRIDE * u) * TAU, y = 880;
    const f = (g) => { Q.bench(g, 1310, 872, 40, 'all', Lg, { w: 7 }); Q.fig(g, 'you', xm + 118, y, u * .95, 1, Q.POSE.walk(ph + 1.7, .92), Lg, { wind: .35 }); const hand = Q.fig(g, 'me', xm, y, u, 1, { ...Q.POSE.walk(ph, .92), aB: [-.42, .1] }, Lg, { wind: .3 }); g.save(); g.translate(hand.hB[0] - 4, y); g.rotate(-.42); Q.suitcase(g, 0, 0, 36, Lg); g.restore(); };
    Q.mirror(c, y, f, { a: .45 }); f(c);
  }); TH.fadeBlack(ctx, 1 - smooth(s.t0 - .4, s.t0 + 1, s.t + .4), '#05080d');
};
// 一只昨天留下的风筝，缠在路灯上
S.stuck = (ctx, s) => {
  const t = s.t, p = s.p; Q.cam(ctx, lerp(1.12, 1.0, IO(p)), 960, 540, (c) => {
    Q.sky(c, 'night', { hor: 1300, cover: .5, wind: .03 }); Q.lamp(c, 900, 1500, 1180, 1, { light: L.lamp }); const sw = Math.sin(t * 1.5) * .06 + Math.sin(t * 3.7) * .03, kx = 1130, ky = 470;
    const g1 = Math.max(0, IO(clamp((s.lt - 2.0) / 1.0))), hx = 1470 - g1 * 60, hy = 1000 - g1 * 150;
    const tail = (u) => [kx + 20 + Math.sin(u * 3 + t * 1.1) * 38 * u + u * (hx - kx - 20) * (g1 > 0 ? lerp(.55, 1, g1) : .55), ky + 60 + u * lerp(560, hy - ky - 60, g1)];
    c.save(); c.translate(870, 380); Q.thread(c, (u) => [Math.sin(u * 14) * 34 + u * 250, -20 + u * 100 + Math.cos(u * 14) * 22], { w: 2, a: .9 }); c.restore();
    Q.kite(c, kx, ky, 300, .42 + sw, { light: { ...L.lamp, dx: -2, fogA: .22 }, fx: 1 - .06 * Math.sin(t * 2.3) }); Q.thread(c, tail, { w: 2.4 });
    if (s.lt > 1.2) { c.save(); c.translate(lerp(1720, hx + 48, ease.out3(clamp((s.lt - 1.2) / 1.2))), lerp(1330, hy + 36, ease.out3(clamp((s.lt - 1.2) / 1.2)))); c.rotate(-2.35); Q.lit(c, [-900, -320, 1200, 640], { ...L.lamp, dx: 4, dy: 3 }, (g) => Q.reach(g, 105, { curl: lerp(.1, 1.1, g1), sleeve: C.you, sleeveD: C.youD })); c.restore(); }
  });
};
S.sitdown = (ctx, s) => { const t = s.t, k = smooth(s.t0 + 1, s.t1 + 1.5, t); Q.cam(ctx, lerp(1.0, 1.16, IO(s.p)), 960, 720, (c) => { const Lg = set(c, 'night', { mix: ['night', 'blue', k * .8], on: 1, sky: { wind: .012 }, city: { win: lerp(.8, .5, k) } }); Q.suitcase(c, 1395, 930, 74, Lg); c.save(); c.translate(560, 850); Q.kite(c, 0, 0, 88, -.35, { light: L.lamp }); c.restore(); const lean = smooth(1.6, 4.4, s.lt); Q.pairBench(c, 960, 930, 72, Lg, { tB: -.40 * lean, tA: .05 + .13 * smooth(3.4, 5.4, s.lt), gap: lerp(1.35, .98, lean) }); const mt = s.lt - 3.6; if (mt > 0 && mt < .9) { const q = mt / .9, mx = lerp(1340, 900, q), my = lerp(110, 260, q); const g = c.createLinearGradient(mx, my, mx + 240, my - 82); g.addColorStop(0, `rgba(255,244,220,${.9 * Math.sin(q * Math.PI)})`); g.addColorStop(1, 'rgba(255,244,220,0)'); c.strokeStyle = g; c.lineWidth = 3; c.beginPath(); c.moveTo(mx, my); c.lineTo(mx + 240, my - 82); c.stroke(); } }); };

// ===== 主歌一 =====
// 1 第23句：很低的地平线，一线光一个字一个字地铺开，路灯灭
S.firstlight = (ctx, s) => {
  const t = s.t, k = smooth(s.t0, WD(1, '亮') + .8, t), off = WD(1, '亮'), hor = 800; Q.cam(ctx, lerp(1.08, 1, IO(s.p)), 960, 800, (c) => {
    const Lg = set(c, 'blue', { mix: ['blue', 'dawn', k * .42], hor, on: 1 - smooth(off, off + .5, t), lamps: [[250, 822, 370], [620, 812, 220], [1330, 812, 220], [1680, 822, 370]], city: { win: .3 }, sky: { sun: [960, 800], wind: .012 } });
    const rv = ease.out2(clamp((t - s.t0 + .1) / (off - s.t0 + .5))); for (const d of [-1, 1]) Q.thread(c, (u) => [960 + d * u * 1000, hor], { to: rv, w: 3, tip: 50, a: .95 }); glow(c, 960, hor, 620 * rv + 10, '#ffcf9a', .30 * rv);
    const sc = (g) => Q.suitcase(g, 1188, 960, 35, Lg); Q.mirror(c, 960, sc, { a: .4 }); Q.pairBench(c, 960, 960, 38, Lg, { tB: -.18, mir: .5 }); sc(c);
  });
};
// 2 第24句：越升越高，两个人小到只剩两点；格子就是经纬
S.square = (ctx, s) => {
  const p = IO(s.p), sz = lerp(150, 58, p), k = sz / 100; Q.topfloor(ctx, { s: sz, rot: .20, c0: '#41535f', c1: '#223140', ln: '#17222c' }); ctx.save(); ctx.translate(W / 2, H / 2); ctx.rotate(.20); ctx.scale(k, k);
  for (const [x, y] of [[-900, -500], [900, -500], [-900, 700], [900, 700], [0, -1100]]) { Q.wrap(ctx, [[x, y, 12], [x - 760, y + 210, 16]], 'rgba(8,14,20,.42)'); for (const q of [-34, 34]) Q.circ(ctx, x, y + q, 17, '#9fb0b8'); Q.circ(ctx, x, y, 9, '#0f1820'); }
  ctx.globalAlpha = 1; const sh = [-330, 92]; Q.wrap(ctx, [[-160, 0, 40], [160, 0, 40], [-160 + sh[0] * .7, sh[1] * .7, 40], [160 + sh[0] * .7, sh[1] * .7, 40]], 'rgba(6,11,16,.42)'); Q.topBench(ctx, 0, 0, 330, 84, { light: '#a9c4d2' }); Q.topPerson(ctx, 'me', -58, 6, 42, -Math.PI / 2, { leg: 1, sh, shA: .4 }); Q.topPerson(ctx, 'you', 48, 6, 40, -Math.PI / 2, { leg: 1, sh, shA: .4 }); ctx.fillStyle = '#c9a25a'; ctx.beginPath(); ctx.roundRect(205, -20, 48, 34, 6); ctx.fill();
  const n = s.lt * 210; ctx.save(); ctx.translate(520 - n, -330 + n * .5); ctx.rotate(s.lt * 1.2); ctx.fillStyle = '#c4cbc9'; ctx.fillRect(-28, -20, 56, 40); ctx.restore(); ctx.restore();
  const g = ctx.createLinearGradient(W, 0, 0, H); g.addColorStop(0, 'rgba(190,150,120,.20)'); g.addColorStop(.6, 'rgba(10,20,30,.25)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); Q.vig(ctx, .55);
};
// 座椅特写：四条木板。o: carve 刻痕新旧, dew, leaf, col, wipe
Q.planks = (ctx, o = {}) => {
  const col = o.col || '#5b4c40', hh = 235; Q.fill(ctx, o.gapCol || '#0c1319'); for (let i = 0; i < 5; i++) { const y = -70 + i * (hh + 16); const im = M.cached('plank' + i + col, 2000, 260, (g) => { const r = M.rng(77 + i * 9); const gr = g.createLinearGradient(0, 0, 0, hh); gr.addColorStop(0, mixHex(col, '#ffffff', .16)); gr.addColorStop(.06, mixHex(col, '#ffffff', .04)); gr.addColorStop(.9, mixHex(col, '#000000', .16)); gr.addColorStop(1, mixHex(col, '#000000', .45)); g.fillStyle = gr; g.beginPath(); g.roundRect(-20, 0, 2040, hh, 14); g.fill(); for (let k = 0; k < 46; k++) { const y0 = 10 + r() * (hh - 20), a = 6 + r() * 12, f = r() * 6; g.strokeStyle = r() < .6 ? 'rgba(0,0,0,.17)' : 'rgba(255,240,220,.07)'; g.lineWidth = .8 + r() * 2; g.beginPath(); for (let x = 0; x <= 2000; x += 50) { const yy = y0 + Math.sin(x * .0021 + f) * a + Math.sin(x * .007 + f * 2) * a * .25; x ? g.lineTo(x, yy) : g.moveTo(x, yy); } g.stroke(); } for (let k = 0; k < 2; k++) { const x = r() * 1900, yy = 40 + r() * (hh - 80); for (let q = 5; q > 0; q--) { g.strokeStyle = 'rgba(0,0,0,.22)'; g.lineWidth = 2; g.beginPath(); g.ellipse(x, yy, q * 9, q * 4, 0, 0, TAU); g.stroke(); } } }); ctx.drawImage(im, -40, y); }
  // 小时候刻的一只小燕子
  if (o.carve) { ctx.save(); ctx.translate(1330, 560); ctx.rotate(-.2); ctx.lineCap = 'round'; for (const [dx, cl, lw] of [[2.5, 'rgba(255,240,215,.35)', 7], [0, 'rgba(20,12,8,.75)', 7]]) { ctx.strokeStyle = cl; ctx.globalAlpha = o.carve; ctx.lineWidth = lw; ctx.beginPath(); ctx.moveTo(-95 + dx, -20 + dx); ctx.quadraticCurveTo(-40 + dx, -50 + dx, 0 + dx, 6 + dx); ctx.quadraticCurveTo(45 + dx, -50 + dx, 100 + dx, -24 + dx); ctx.moveTo(0 + dx, 6 + dx); ctx.lineTo(-4 + dx, 40 + dx); ctx.moveTo(-4 + dx, 40 + dx); ctx.lineTo(-26 + dx, 74 + dx); ctx.moveTo(-4 + dx, 40 + dx); ctx.lineTo(20 + dx, 74 + dx); ctx.stroke(); } ctx.restore(); }
  const dirt = o.dirt ?? 0; const inWipe = (x) => o.wipe !== undefined && x < o.wipe;
  if (dirt > 0) { for (let i = 0; i < 46; i++) { const x = hash(i, 51) * W, y = hash(i, 52) * H; if (inWipe(x)) continue; blob(ctx, x, y, 50 + 110 * hash(i, 53), 26 + 40 * hash(i, 54), i % 3 ? '#14181a' : '#8b8674', .22 * dirt); } if (!inWipe(700)) { ctx.strokeStyle = 'rgba(30,20,14,.5)'; ctx.lineWidth = 9; ctx.globalAlpha = dirt; ctx.beginPath(); ctx.arc(700, 420, 88, .3, 5.6); ctx.stroke(); ctx.globalAlpha = 1; } }
  const dew = o.dew ?? 0; if (dew > 0) for (let i = 0; i < 150; i++) { const x = hash(i, 61) * W, y = hash(i, 62) * H, r = 3 + 11 * hash(i, 63) ** 2; if (inWipe(x)) continue; ctx.globalAlpha = dew; ctx.fillStyle = 'rgba(10,16,22,.35)'; ctx.beginPath(); ctx.ellipse(x + 1.5, y + 2.5, r, r * .8, 0, 0, TAU); ctx.fill(); ctx.fillStyle = o.dewCol || 'rgba(190,212,222,.42)'; ctx.beginPath(); ctx.ellipse(x, y, r, r * .8, 0, 0, TAU); ctx.fill(); ctx.fillStyle = o.dewHi || '#ffffff'; ctx.beginPath(); ctx.arc(x + r * .35, y - r * .3, r * .22, 0, TAU); ctx.fill(); ctx.globalAlpha = 1; }
};
const leaf = Q.leaf = (ctx, x, y, s, rot, col) => { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.fillStyle = 'rgba(5,8,12,.35)'; ctx.beginPath(); ctx.ellipse(.08, .12, 1, .42, 0, 0, TAU); ctx.fill(); ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-1.05, 0); ctx.quadraticCurveTo(-.2, -.75, 1.05, 0); ctx.quadraticCurveTo(-.2, .75, -1.05, 0); ctx.fill(); ctx.strokeStyle = 'rgba(0,0,0,.3)'; ctx.lineWidth = .05; ctx.beginPath(); ctx.moveTo(-1.4, .08); ctx.lineTo(.95, 0); for (let i = 0; i < 4; i++) { ctx.moveTo(-.6 + i * .38, 0); ctx.lineTo(-.35 + i * .38, -.28); ctx.moveTo(-.6 + i * .38, 0); ctx.lineTo(-.35 + i * .38, .28); } ctx.stroke(); ctx.restore(); };
// 3 第25句：露水、落叶、咖啡印，一道很旧的刻痕；袖子拂过去
S.dirty = (ctx, s) => {
  const t = s.t, tw = WD(3, '椅') - .1, k = IO(clamp((t - tw) / 1.8)); Q.cam(ctx, lerp(1.10, 1.02, s.p), 1100, 540, (c) => {
    Q.planks(c, { dirt: 1, dew: 1, carve: .55, col: '#54483f' }); for (const [x, y, sz, r, col, i] of [[430, 760, 74, .4, '#8a5a34', 0], [1010, 330, 62, 2.3, '#a5743c', 1], [1610, 800, 80, -.7, '#7a4a30', 2], [240, 280, 54, 1.4, '#96683a', 3]]) { const q = i < 2 ? k : k * .15; leaf(c, x + q * 1100, y - q * 260 * (i + 1), sz, r + q * 5, col); }
    c.save(); c.translate(lerp(-230, 1750, k), 640 - Math.sin(k * 3) * 60); c.rotate(-.06); Q.lit(c, [-1500, -420, 1800, 840], { ...L.blue, dx: 4, dy: -4, fogA: .25 }, (g) => Q.reach(g, 170, { curl: .15, drop: .3 })); c.restore();
    c.fillStyle = 'rgba(30,54,74,.30)'; c.fillRect(-200, -200, 2400, 1500);
  }); Q.vig(ctx, .6);
};
// 4 将就躺躺：头对头，看天
const lieScene = (c, z, o = {}) => { Q.topfloor(c, { s: 190, rot: 0, c0: o.c0 || '#3d505e', c1: o.c1 || '#243441', ln: '#18232d', oy: 60 }); };
S.lie = (ctx, s) => {
  const t = s.t, p = IO(s.p); ctx.save(); ctx.translate(960, 560); ctx.rotate(lerp(-.10, .03, p)); const z = lerp(1.34, 1.02, p); ctx.scale(z, z); ctx.translate(-960, -560); Q.topfloor(ctx, { s: 190, c0: '#3d505e', c1: '#243441', ln: '#18232d' });
  Q.topBench(ctx, 960, 560, 1240, 210, { light: '#a9c4d2', col: '#54483f' }); const a = ease.out3(clamp((s.lt) / .9)); Q.lying(ctx, 'me', 960 - 48 - (1 - a) * 26, 566, 66, Math.PI, { ...L.blue, fogA: .2 }, { cross: 1 }); Q.lying(ctx, 'you', 960 + 48 + (1 - a) * 26, 556, 62, 0, { ...L.blue, fogA: .16 }); Q.kite(ctx, 1360, 850, 130, .5, { light: L.blue }); Q.thread(ctx, Q.curve([[1330, 830], [1200, 800], [1100, 730], [1010, 690], [960, 640]]), { w: 2, a: .8 });
  const g = ctx.createLinearGradient(1700, 0, 200, 900); g.addColorStop(0, 'rgba(210,170,140,.16)'); g.addColorStop(1, 'rgba(8,16,26,.35)'); ctx.fillStyle = g; ctx.fillRect(-300, -300, 2600, 1800); ctx.restore(); Q.vig(ctx, .6);
};
// 5 我们的话：呵出来的白气，在两个人中间绞成一股线
S.breath = (ctx, s) => {
  const t = s.t, lt = s.lt; Q.cam(ctx, lerp(1.0, 1.07, IO(s.p)), 960, 480, (c) => {
    Q.set(c, 'night', { mix: ['night', 'blue', .45], hor: 900, on: 1, sky: { wind: .01 }, lamps: [[250, 930, 420], [1690, 930, 420]] }); c.save(); c.globalAlpha = .35; Q.fill(c, '#0b1622'); c.restore();
    const Lg = { ...L.lamp, fogA: .34 }; Q.fig(c, 'me', 420, 2560, 340, 1, { ...Q.POSE.stand(), lean: .03 }, Lg, { w: { big: 1 }, noFront: 0 }); Q.fig(c, 'you', 1500, 2520, 325, -1, { ...Q.POSE.stand(), lean: .03 }, Lg, { w: { big: 1 } });
    const mA = [560, 480], mB = [1372, 505]; for (let i = 0; i < 60; i++) { const sd = i % 2, h = hash(i, 9), d = lt - i * .045; if (d < 0) continue; const life = 2.6, k = (d % life) / life, [x, y] = sd ? mB : mA, dir = sd ? -1 : 1; blob(c, x + dir * k * 380 * (.7 + .5 * h), y - k * k * 190 + Math.sin(k * 6 + i) * 22, 30 + 110 * k, 26 + 90 * k, '#b9cbd6', .10 * Math.sin(Math.PI * k)); }
    const rv = IO(clamp(lt / 2.1)); for (const q of [0, 1]) { const m = q ? mB : mA; Q.thread(c, (u) => { const a = clamp(u / .42), b = clamp((u - .42) / .58), x = lerp(m[0], 960, IO(a)), y = lerp(m[1], 470, a) - b * 560; return [x + Math.sin(b * 17 + q * Math.PI + t * 1.6) * 34 * smooth(0, .15, b) * (1 - b * .4), y + Math.sin(a * 5 + t * 2 + q) * 12 * (1 - b)]; }, { to: rv, w: 3, col: q ? '#e08a6c' : '#8fb3cf', core: .5, tip: 26 }); }
  }); Q.vig(ctx, .5);
};
// 6 第28句：星轨就是绕起来的线，城里的窗一盏盏灭
S.allnight = (ctx, s) => {
  const t = s.t, p = s.p, hor = 800, px = 960, py = 380; Q.cam(ctx, lerp(1, 1.05, IO(p)), 960, 600, (c) => {
    const Lg = Q.set(c, 'night', { hor, on: 1, lamps: [[210, 822, 370], [1710, 822, 370]], city: { win: lerp(.85, .10, IO(p)) }, sky: { starA: .4, cover: .22 }, }); c.save(); c.beginPath(); c.rect(0, 0, W, hor - 2); c.clip(); c.globalCompositeOperation = 'lighter'; c.lineCap = 'round';
    const sw = .15 + 4.2 * ease.inOut2(clamp(s.lt / (s.dur * .95))); for (let i = 0; i < 150; i++) { const r = 24 + i * 7.6 + hash(i, 3) * 6, a0 = hash(i, 4) * TAU, len = sw * (.55 + .6 * hash(i, 5)), warm = hash(i, 6); c.strokeStyle = warm > .45 ? C.gold : '#bcd0e6'; c.globalAlpha = (.16 + .5 * hash(i, 7)) * (r > 900 ? .6 : 1); c.lineWidth = 1 + 1.6 * hash(i, 8); c.beginPath(); c.arc(px, py, r, a0, a0 + len); c.stroke(); glow(c, px + Math.cos(a0 + len) * r, py + Math.sin(a0 + len) * r, 7, '#fff0d0', .8); } c.restore();
    const ma = -2.6 + p * 2.1; TH.moon(c, 960 + Math.cos(ma) * 760, 760 + Math.sin(ma) * 620, 34, { a: .9 }); Q.city(c, hor + 3, { ...Q.SET.night.city, win: lerp(.85, .10, IO(p)) }); Q.thread(c, Q.curve([[960, 380], [990, 560], [940, 720], [985, 858]]), { w: 2.2, a: .9 }); const sc = (g) => Q.suitcase(g, 1200, 970, 37, Lg); Q.mirror(c, 970, sc, { a: .4 }); Q.pairBench(c, 960, 970, 40, Lg, { tB: -.3, tA: .12, mir: .5 }); sc(c);
  });
};
// 7 细数哀乐：结绳记事，一个结一件事，蓝的是哀，金的是乐
const MEM = [
  (g, t) => { TH.rain(g, t, 1, { n: 300, col: '#9fc0d8' }); Q.fig(g, 'me', 960, 900, 86, 1, Q.POSE.stand(), null); g.strokeStyle = '#0c141c'; g.lineWidth = 9; g.beginPath(); g.moveTo(990, 560); g.lineTo(990, 260); g.stroke(); g.fillStyle = '#26384a'; g.beginPath(); g.moveTo(690, 330); g.quadraticCurveTo(990, 70, 1290, 330); g.quadraticCurveTo(990, 270, 690, 330); g.fill(); },
  (g, t) => { g.fillStyle = '#8a4a34'; g.beginPath(); g.roundRect(660, 620, 600, 200, 24); g.fill(); g.fillStyle = '#f3dcc0'; g.beginPath(); g.roundRect(650, 570, 620, 110, 40); g.fill(); for (let i = 0; i < 5; i++) { const x = 760 + i * 100; g.fillStyle = '#d4634a'; g.fillRect(x - 9, 470, 18, 110); glow(g, x, 440, 120, '#ffc070', .8); g.fillStyle = '#fff0c0'; g.beginPath(); g.ellipse(x, 440 + Math.sin(t * 9 + i) * 2, 11, 26, 0, 0, TAU); g.fill(); } },
  (g) => { g.save(); g.translate(960, 540); for (const s of [-1, 1]) { g.save(); g.translate(s * 60, s * 26); g.rotate(s * .14); g.fillStyle = '#c9d0cd'; g.beginPath(); g.moveTo(s * 10, -130); for (let i = 0; i <= 8; i++) g.lineTo(s * (10 + (i % 2) * 22), -130 + i * 32); g.lineTo(s * 330, 130); g.lineTo(s * 330, -130); g.fill(); g.fillStyle = '#5a7488'; g.fillRect(s > 0 ? 90 : -290, -70, 200, 22); g.fillRect(s > 0 ? 90 : -290, -20, 150, 16); g.restore(); } g.restore(); },
  (g, t) => { for (let i = 0; i < 3; i++) TH.firework(g, 700 + i * 260, 380 + (i % 2) * 120, 260, M.t - 1.1 + i * .15, M.t, { col: ['#e9b865', '#d4634a', '#ffe0a0'][i], col2: '#ffe0a0', seed: i + 3 }); Q.figFB(g, 'me', 860, 1010, 60, null); Q.figFB(g, 'you', 1050, 1010, 56, null); },
  (g, t) => { g.strokeStyle = '#c5d6de'; g.lineWidth = 8; g.beginPath(); g.moveTo(960, 120); g.lineTo(960, 320); g.stroke(); g.fillStyle = 'rgba(200,220,230,.85)'; g.beginPath(); g.roundRect(860, 300, 200, 290, 40); g.fill(); g.fillStyle = '#7fa6bc'; g.beginPath(); g.roundRect(872, 430, 176, 150, 30); g.fill(); g.beginPath(); g.moveTo(960, 590); g.bezierCurveTo(960, 760, 1150, 760, 1180, 960); g.stroke(); const k = (t * .8) % 1; g.fillStyle = '#c5e0ee'; g.beginPath(); g.arc(960, 600 + k * 90, 13, 0, TAU); g.fill(); },
  (g) => { g.fillStyle = '#c98a4a'; g.beginPath(); g.moveTo(860, 560); g.lineTo(1060, 560); g.lineTo(960, 900); g.fill(); for (const [x, y, r, c] of [[905, 500, 95, '#f3dcc0'], [1015, 500, 95, '#e8907a'], [960, 400, 95, '#f6e6c8']]) Q.circ(g, x, y, r, c); },
];
S.knots = (ctx, s) => {
  const t = s.t; Q.fill(ctx, '#0c1622'); const g0 = ctx.createRadialGradient(960, 540, 60, 960, 540, 1100); g0.addColorStop(0, '#22384c'); g0.addColorStop(1, '#0a121b'); ctx.fillStyle = g0; ctx.fillRect(0, 0, W, H);
  const pan = s.lt * 250, step = 430, f = (x) => 490 + Math.sin(x * .0042) * 40 + Math.sin(x * .011 + t) * 8; const lead = 700 + s.lt * 520; Q.thread(ctx, (u) => { const x = -60 + u * (lead + 60); return [x, f(x + pan)]; }, { w: 4, n: 200, tip: lead < W ? 34 : 0 });
  for (let i = 0; i < 8; i++) { const wx = 430 + i * step, x = wx - pan; const k = ease.outBack(clamp((lead - x) / 210), 1.4); if (x < -260 || x > W + 260 || lead < x) continue; const y = f(wx), up = i % 2 ? 1 : -1, sad = i % 2 === 0, r = 140 * k, cy = y + up * 200, col = sad ? '#7fb0d4' : '#f0b860';
    Q.thread(ctx, (u) => [x + Math.sin(u * 3 + t * 2 + i) * 5, lerp(y, cy - up * r, u)], { w: 2, col, n: 20 }); glow(ctx, x, cy, r * 2.1, col, .30); ctx.save(); ctx.beginPath(); ctx.arc(x, cy, Math.max(1, r), 0, TAU); ctx.clip(); ctx.fillStyle = sad ? '#1f3a52' : '#6b3a2c'; ctx.fillRect(x - r, cy - r, 2 * r, 2 * r); ctx.translate(x, cy); ctx.scale(r / 520, r / 520); ctx.translate(-960, -560); MEM[i % 6](ctx, t); ctx.restore(); ctx.strokeStyle = col; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(x, cy, Math.max(1, r), 0, TAU); ctx.stroke();
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); for (let q = 0; q < 4; q++) { ctx.strokeStyle = q % 2 ? '#fff0c8' : col; ctx.lineWidth = 6 - q; ctx.beginPath(); ctx.ellipse(0, 0, 17 - q * 2, 11 - q, .6 + q * .8, 0, TAU); ctx.stroke(); } ctx.restore(); }
  Q.vig(ctx, .5);
};
// 8 互诉衷肠：两个人身体里各有一场夜，线从胸口连到胸口
const inside = (ctx, draw, scene) => { const c = M.layer('inside'), g = c.getContext('2d'); const m = ctx.getTransform(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, c.width, c.height); g.setTransform(m); draw(g); g.globalCompositeOperation = 'source-atop'; scene(g); g.globalCompositeOperation = 'source-over'; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(c, 0, 0); ctx.restore(); }; Q.inside = inside;
S.heart = (ctx, s) => {
  const t = s.t; Q.fill(ctx, '#9fb0b8'); const bg = ctx.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, '#7f97a4'); bg.addColorStop(1, '#c9c6b8'); ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H); const d = lerp(60, 0, ease.out3(clamp(s.lt / 2.2)));
  Q.cam(ctx, lerp(1, 1.05, s.p), 960, 560, (c) => {
    inside(c, (g) => Q.fig(g, 'me', 560 - d, 3090, 400, 1, { ...Q.POSE.stand(), lean: .04 }, null, { w: { big: 1 }, noBack: 1 }), (g) => { g.save(); g.globalAlpha = .93; g.fillStyle = TH.grad(g, 0, 0, 0, H, [[0, '#0d1826'], [1, '#2a4258']]); g.fillRect(-100, -100, 2200, 1400); g.restore(); Q.city(g, 860, { win: .8, col: '#0b131c', far: '#2a3f54', haze: '#3f5a70', ox: -200 }); TH.rain(g, t, 1.4, { n: 420, col: '#a9c8dc' }); g.fillStyle = 'rgba(120,160,190,.10)'; g.fillRect(0, 860, W, 300); });
    inside(c, (g) => Q.fig(g, 'you', 1390 + d, 3040, 385, -1, { ...Q.POSE.stand(), lean: .04 }, null, { w: { big: 1 }, noBack: 1 }), (g) => { g.save(); g.globalAlpha = .93; g.fillStyle = TH.grad(g, 0, 0, 0, H, [[0, '#3a2036'], [.5, '#a04a44'], [.72, '#e79a6a'], [.73, '#6b3a4a'], [1, '#2c1c30']]); g.fillRect(-100, -100, 2200, 1400); g.restore(); glow(g, 1330, 780, 260, '#ffd9a0', .8); for (let i = 0; i < 26; i++) { const y = 800 + i * 13; g.fillStyle = `rgba(255,214,160,${.24 * Math.abs(Math.sin(i * 1.7 + t))})`; g.fillRect(1330 - 60 - i * 7 + Math.sin(i + t * 2) * 20, y, 120 + i * 14, 3); } for (let i = 0; i < 4; i++) Q.swallow(g, 1230 + i * 66 + s.lt * 26, 900 + Math.sin(i * 2) * 50 - i * 16, 26, -.2, Math.sin(t * 9 + i * 2), { col: '#2a1624' }); });
    const beat = M.pulse('beat', { decay: .3 }); const f = Q.curve([[600 - d, 930], [760, 860], [900, 930], [1030, 850], [1180, 920], [1340 + d, 900]]); Q.thread(c, (u) => { const p = f(u); return [p[0], p[1] + Math.sin(u * 12 - t * 5) * 10 * Math.sin(Math.PI * u)]; }, { to: IO(clamp(s.lt / 1.6)), w: 4.5, col: '#c8782c', core: 1, tip: 30, glow: 1 }); for (const [x, y] of [[600 - d, 930], [1340 + d, 900]]) glow(c, x, y, 90 + 60 * beat, '#ffd090', .7 + .3 * beat);
  }); Q.vig(ctx, .35);
};
// 9 第31句：背对背，中间一道乱掉的波形，慢慢平下来，平成地平线
S.quarrel = (ctx, s) => {
  const t = s.t, tf = WD(9, '淡'), k = IO(clamp((t - tf + .1) / 1.0)), hor = 720; const Lg = Q.set(ctx, 'blue', { mix: ['blue', 'dawn', .25 + .55 * k], hor, on: 0, sky: { sun: [960, 720] }, city: { a: k * .9 + .1, win: .1 }, lamps: [] });
  const amp = (1 - k) * 210; const f = (u) => { const i = Math.floor(u * 44), fr = u * 44 - i, h = (q) => (hash(q, Math.floor(t * 9)) - .5) * 2 * (q % 2 ? 1 : -1); const v = lerp(h(i), h(i + 1), fr) * Math.sin(Math.PI * u) ** .6; return [300 + u * 1320, hor + v * amp]; }; for (let q = 0; q < 2; q++) Q.thread(ctx, q ? (u) => { const p = f(u); return [p[0], hor + (p[1] - hor) * .6 + 3]; } : f, { w: q ? 1.5 : 3.4, col: q ? '#7fa6c4' : mixHex('#e0694c', C.gold, k), a: q ? .6 : 1, n: 260, core: k }); if (k > 0) { Q.thread(ctx, (u) => [300 - u * 400, hor], { to: k, w: 3 }); Q.thread(ctx, (u) => [1620 + u * 400, hor], { to: k, w: 3 }); }
  const turn = clamp((t - tf - .55) / .5), sx = Math.cos(turn * Math.PI), u = 74, y = 975; const f2 = (g) => { for (const [who, x, d] of [['me', 420, -1], ['you', 1500, 1]]) { g.save(); g.translate(x, 0); g.scale(Math.abs(sx) < .08 ? .08 : Math.abs(sx), 1); Q.fig(g, who, 0, y, u * (who === 'you' ? .95 : 1), sx > 0 ? d : -d, { ...Q.POSE.stand(), head: lerp(.18, 0, k) }, Lg, { wind: .2 }); g.restore(); } }; Q.mirror(ctx, y, f2, { a: .4 }); f2(ctx);
};
// 10 第32句：还是那根线，一笔画出两个人和一把伞
const UMB = Q.curve([[-40, 742], [300, 742], [560, 740], [690, 738], [742, 660], [718, 540], [738, 440], [792, 398], [752, 348], [788, 290], [846, 300], [846, 366], [806, 402], [846, 452], [900, 470], [934, 440], [934, 330], [934, 215], [934, 190], [800, 208], [640, 300], [700, 176], [820, 106], [934, 90], [1050, 106], [1170, 176], [1230, 300], [1180, 268], [1132, 300], [1082, 268], [1034, 300], [984, 268], [938, 300], [940, 430], [978, 476], [1030, 440], [1072, 402], [1026, 362], [1034, 300], [1090, 284], [1124, 334], [1100, 392], [1140, 446], [1160, 548], [1136, 660], [1186, 738], [1320, 742], [1620, 742], [1960, 742]]);
S.oneline = (ctx, s) => {
  const t = s.t; ctx.fillStyle = TH.grad(ctx, 0, 0, 0, H, [[0, '#14202c'], [.7, '#2a3b48'], [1, '#1b2833']]); ctx.fillRect(0, 0, W, H); const rv = IO(clamp((s.lt + .1) / Math.min(2.5, s.dur * .82))); glow(ctx, 1250, 500, 760 * rv, '#e9a860', .34 * rv); ctx.save(); ctx.translate(1250, 500); const sc = lerp(1.10, 1.18, s.p); ctx.scale(sc, sc); ctx.translate(-934, -430 + 34);
  ctx.save(); ctx.globalAlpha = .7 * rv; for (let i = 0; i < 130; i++) { const x = hash(i, 21) * 1900, v = 620 + 300 * hash(i, 22), y = (hash(i, 23) * 900 + t * v) % 900; if (x > 640 && x < 1236 && y > 150) continue; ctx.strokeStyle = 'rgba(170,200,220,.35)'; ctx.lineWidth = 1.4; ctx.beginPath(); ctx.moveTo(x, y - 160); ctx.lineTo(x - 4, y - 130); ctx.stroke(); } ctx.restore();
  Q.thread(ctx, UMB, { to: rv, n: 700, w: 4.2, tip: rv < 1 ? 46 : 0 }); ctx.restore(); Q.vig(ctx, .5);
};
})();
