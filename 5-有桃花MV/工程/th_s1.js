/* 有桃花 · 镜头一：前奏 + 第一段主歌（点灯 → 灯会 → 她在灯火阑珊处 → 赏花赋月 / 阔气 / 朋友劝 / 沙漠的鱼 / 星空 / 不放弃 / 人海 / 选择权 / 差点运气 / 加固决心） */
(() => { 'use strict';
const M = MV.M, W = 1920, H = 1080, TAU = Math.PI * 2, TH = window.TH, P = TH.P, S = TH.shots;
const { clamp, lerp, smooth, hash, ease } = M, { glow, blob, rgba, mix } = TH;
const RC = {}; const R = TH.R = (r) => (RC[r] ??= M.ref(r));
const seg = TH.seg = (t, a, b) => clamp((t - a) / (b - a));

// ---------------- 长街 ----------------
const SHOP = { lans: [] };
const shopRow = () => M.cached('shopRow', 3400, 640, (g) => {
  const r = M.rng(88); let x = 0;
  while (x < 3400) {
    const w = 300 + r() * 220, h = 330 + r() * 70, top = 640 - h, ow = w * .64, ox = x + (w - ow) / 2;
    g.fillStyle = '#0a0d26'; g.fillRect(x, top, w, h);
    const gr = g.createLinearGradient(0, top + 100, 0, 640); gr.addColorStop(0, '#ffc477'); gr.addColorStop(.55, '#f08a45'); gr.addColorStop(1, '#8a3320'); g.fillStyle = gr; g.fillRect(ox, top + 104, ow, h - 104);
    g.fillStyle = '#0a0d26'; for (let k = 1; k < 5; k++) g.fillRect(ox + ow * k / 5 - 2.5, top + 104, 5, 64); g.fillRect(ox, top + 164, ow, 6); g.fillRect(ox, 640 - 70, ow, 70);
    for (let k = 0; k < 3; k++) { const px = ox + ow * (.2 + .3 * k + .1 * r()), ph = 90 + r() * 50; g.beginPath(); g.ellipse(px, 640 - 70 - ph, 17, 19, 0, 0, TAU); g.fill(); g.fillRect(px - 26, 640 - 70 - ph + 16, 52, ph); }
    g.fillStyle = '#060818'; g.fillRect(x, top, 18, h); g.fillRect(x + w - 18, top, 18, h);
    TH.house(g, x + w / 2, top + 12, w * .97, 0, 70 + r() * 30, '#05061a', { eave: 36, up: 18 });
    if (r() > .35) { g.fillStyle = r() > .5 ? '#7a1c18' : '#1c3a52'; g.fillRect(x + w - 60, top + 40, 34, 150); }
    for (let k = 0; k < 4; k++) SHOP.lans.push({ x: x + w * (k + .5) / 4, y: top + 44, k: r() });
    x += w + 8;
  }
});
// o: t, cx, gy 地面, dim 压暗, cool 右边变冷的程度
TH.street = (ctx, o = {}) => {
  const t = o.t ?? M.t, cx = o.cx ?? 0, gy = o.gy ?? 900;
  TH.sky(ctx, TH.SKY.festival); TH.stars(ctx, .7, t, -cx * .02); glow(ctx, 960, gy - 200, 1200, '#ff8a4a', .25);
  ctx.save(); ctx.globalAlpha = .8; ctx.drawImage(TH._nearTown(), -300 - (cx * .35) % 900, gy - 640 - 250, 2900 * .8, 470 * .8); ctx.restore();
  const sx = -((cx * .8) % 1700) - 100; ctx.drawImage(shopRow(), sx, gy - 640);
  for (const L of SHOP.lans) { const x = L.x + sx; if (x < -60 || x > W + 60) continue; TH.lanRound(ctx, x + Math.sin(t * 1.5 + L.k * 9) * 3, L.y + gy - 640 + 16, 17, { col: L.k > .5 ? P.hot : P.gold, t, seed: L.k * 40, glowR: 5 }); }
  ctx.fillStyle = TH.grad(ctx, 0, gy, 0, H, [[0, '#2a1a30'], [.3, '#140f26'], [1, '#07081a']]); ctx.fillRect(-100, gy, W + 200, H - gy + 100);
  for (let i = 0; i < 9; i++) blob(ctx, ((i * 260 - cx * .8) % 2300 + 2300) % 2300 - 190, gy + 30, 200, 34, '#ff9a55', .22);
  if (o.dim) TH.fadeBlack(ctx, o.dim, '#05061a');
};
// 一排走动的人。o: t, y, u, n, seed, v（速度，正往右）, cx, col, rim, jit, span
TH.crowdRow = (ctx, o) => {
  const span = o.span ?? 2600, t = o.t ?? M.t;
  for (let i = 0; i < o.n; i++) {
    const h1 = hash(i, o.seed), h2 = hash(i, o.seed + 1), h3 = hash(i, o.seed + 2), v = o.v * (.75 + .5 * h2);
    const x = (((h1 * span + t * v - (o.cx ?? 0)) % span) + span) % span - (span - W) / 2;
    TH.folk(ctx, x, o.y + (h3 - .5) * (o.jit ?? 20), o.u * (.9 + .2 * h3), o.seed * 100 + i, { dir: Math.sign(v) || 1, t, walk: t * 1.5 + i, col: o.col, rim: o.rim, lan: o.lan, lanGlow: o.lanGlow });
  }
};
// 近处虚掉的灯影（前景）
const bokeh = TH.bokeh = (ctx, t, n, seed, a = 1, v = 30) => { for (let i = 0; i < n; i++) { const h1 = hash(i, seed), h2 = hash(i, seed + 1), h3 = hash(i, seed + 2); const x = ((h1 * 2400 + t * v * (.5 + h3)) % 2400) - 240, y = h2 * H, r = 40 + 90 * h3; glow(ctx, x, y, r, [P.warm, P.gold, P.hot, P.pink][i % 4], a * (.1 + .12 * h2) * (.7 + .3 * Math.sin(t * 2 + i))); } };

// ---------------- 前奏 ----------------
// 黑暗里一只手拿火引子凑过来，bar1 那一拍烛火点着，纸鲤鱼从里面亮起来
S.spark = (ctx, s) => {
  const t = s.t, t1 = R('bar1'), lit = smooth(t1 - .05, t1 + .7, t) * (1 + .5 * Math.exp(-Math.max(0, t - t1) / .25)), rise = ease.inOut3(seg(t, R('bar2'), R('bar3') + .4));
  ctx.fillStyle = TH.grad(ctx, 0, 0, 0, H, [[0, '#04050f'], [1, '#0a0b1c']]); ctx.fillRect(0, 0, W, H);
  const fx = 1010, fy = 560 - rise * 150 + Math.sin(t * 1.1) * 8;
  glow(ctx, fx, fy, 900, '#ff7a3c', .16 * lit);
  ctx.strokeStyle = 'rgba(40,24,16,.9)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(fx + 120, fy - 105); ctx.lineTo(fx + 40, -40); ctx.moveTo(fx - 85, fy - 85); ctx.lineTo(fx + 40, -40); ctx.stroke();
  TH.fish(ctx, fx, fy, 2.1, { t, lit: clamp(lit), wag: .5 + lit, glowA: 1.1, ang: Math.sin(t * .8) * .03 });
  // 火引子 + 手
  const k = ease.inOut2(seg(t, .1, t1 + .02)) - ease.in3(seg(t, t1 + .5, t1 + 2.2)), hx = lerp(-260, 880, k), hy = lerp(980, 640, k) - rise * 60;
  TH.hand(ctx, hx - 70, hy + 60, 1.25, -.5, { sleeve: '#0d1620', skin: '#1a1216', curl: .5 });
  ctx.strokeStyle = '#3a2a1a'; ctx.lineWidth = 7; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(hx - 20, hy + 30); ctx.lineTo(hx + 62, hy - 58); ctx.stroke();
  const fl = .8 + .2 * Math.sin(t * 23) * Math.sin(t * 7); glow(ctx, hx + 66, hy - 66, 70, P.hot, .7 * fl * clamp(k * 3)); glow(ctx, hx + 66, hy - 66, 22, P.flame, fl * clamp(k * 3));
  for (let i = 0; i < 26; i++) { const h1 = hash(i, 31), life = 2.5 + 2 * h1, kk = TH.frac(h1 + t / life), x = fx + (hash(i, 32) - .5) * 700 + Math.sin(t + i) * 20, y = fy + 120 - kk * 420; glow(ctx, x, y, 5, P.gold, lit * (1 - kk) * .5); }
  TH.fadeBlack(ctx, 1 - smooth(0, .8, t));
};
// 全城的灯从左到右亮起来，标题写上去
S.title = (ctx, s) => {
  const lt = s.lt, t = s.t;
  TH.town(ctx, { t, cx: 40 + lt * 16, onX: lerp(-300, 2900, ease.out2(clamp(lt / 2.4))), moonX: 1500 });
  TH.firework(ctx, 1040, 250, 190, R('bar4'), t, { seed: 3 }); TH.firework(ctx, 1280, 330, 130, R('bar4.3'), t, { seed: 8, col: P.gold, col2: P.pink }); TH.firework(ctx, 780, 190, 150, R('bar4.4') + .2, t, { seed: 12 });
  TH.petals(ctx, { t, n: 50, a: .7 * smooth(1.5, 3.5, lt), wind: 40, fall: 40, kinds: ['glow', 'pink'] });
  TH.vtext(ctx, '有桃花', 420, 96, 196, { reveal: (lt - .35) / 1.5 }); TH.seal(ctx, '许嵩', 290, 520, 40, smooth(2.0, 2.5, lt));
  TH.vtext(ctx, '词曲唱·许嵩', 208, 300, 34, { font: 'LXGWWenKai', a: smooth(2.4, 3.2, lt) * .85, lead: 1.2 });
};
// 他提着鱼灯走进灯会
S.enter = (ctx, s) => {
  const t = s.t, lt = s.lt, v = 150, u = 50, cx = lt * v;
  TH.street(ctx, { t, cx });
  TH.crowdRow(ctx, { t, y: 900, u: 40, n: 12, seed: 5, v: -50, cx, col: '#0c0b1c', rim: rgba(P.warm, .55), jit: 10 });
  const A = TH.he(ctx, 760, 925, u, { t, walk: (lt * v) / (4 * .85 * u), armF: [1.05, .55], sil: true, rim: rgba(P.warm, .8) });
  const tx = A.hand[0] + 150, ty = A.hand[1] - 235; TH.pole(ctx, A.hand[0], A.hand[1], tx, ty, 5);
  TH.carryFish(ctx, tx, ty, .78, { t, swing: Math.sin(t * 2.6) * .16 - .1, wag: 1.2 });
  TH.crowdRow(ctx, { t, y: 1335, u: 66, n: 7, seed: 9, v: -90, cx: cx * 1.6, col: '#04040e', rim: rgba(P.warm, .35), jit: 20, lan: null });   // 前景只露肩和头，不挡他
  bokeh(ctx, t, 10, 44, 1);
};
// 灯火阑珊处：桥那头没有灯，她一个人仰头看天
S.her = (ctx, s) => {
  const t = s.t, lt = s.lt;
  TH.sky(ctx, TH.SKY.night); TH.milky(ctx, .35, 300, -40); TH.stars(ctx, 1, t); TH.moon(ctx, 1500, 200, 100);
  glow(ctx, 60, 760, 900, '#ff8a4a', .5); ctx.save(); ctx.globalAlpha = .9; ctx.drawImage(TH._nearTown(), -1500, 560, 2900 * .6, 470 * .6); ctx.restore();
  for (let i = 0; i < 26; i++) { const x = hash(i, 61) * 520, y = 690 + hash(i, 62) * 90; glow(ctx, x, y, 16, i % 3 ? P.warm : P.hot, .7 * (.7 + .3 * Math.sin(t * 3 + i))); }
  TH.reflect(ctx, 800, 280, t, { amp: 8, tintA0: .2, tintA1: .8 });
  const deck = TH.bridge(ctx, { x0: -200, x1: 2120, base: 800, rise: 250, col: '#060a20', rim: rgba('#9fb8ff', .5) });
  const sx = 1240, sy = deck(sx) + 4;
  TH.she(ctx, sx, sy, 34, { t, dir: 1, wind: .7, head: -.35, rim: rgba('#dfe8ff', .9), aura: .14, armB: [.1, .1], armF: [.25, .2] });
  ctx.strokeStyle = '#0a0c14'; ctx.lineWidth = 2; const lx = sx + 46, ly = sy - 96 + Math.sin(t * 1.4) * 3; ctx.beginPath(); ctx.moveTo(sx + 30, sy - 132); ctx.lineTo(lx, ly - 14); ctx.stroke();
  TH.lanRound(ctx, lx, ly, 15, { col: '#8a93b8', a: 0, t });
  const hx = 280 + lt * 46, hyy = deck(hx) + 4, A = TH.he(ctx, hx, hyy, 30, { t, walk: (lt * 46) / (4 * .85 * 30), armF: [1.1, .5], sil: true, rim: rgba(P.warm, .8) });
  const tx = A.hand[0] + 80, ty = A.hand[1] - 130; TH.pole(ctx, A.hand[0], A.hand[1], tx, ty, 3);
  TH.carryFish(ctx, tx, ty, .46, { t, swing: -.5 * smooth(1.2, 3, lt) + Math.sin(t * 2.2) * .08, tilt: -.25 * smooth(1.2, 3, lt), wag: 1.4 });
};

// ---------------- 第一段主歌 ----------------
// 第1句：别人的诗写在孔明灯上飞向月亮，他的灯上只画了条歪鱼，飞不起来
S.poets = (ctx, s) => {
  const t = s.t, lt = s.lt, tb = R('line1@不'), tc = R('line1@本');
  TH.sky(ctx, TH.SKY.night); TH.stars(ctx, .9, t); TH.moon(ctx, 1010, 330, 215);
  ctx.drawImage(TH._mount(), -300, 560);
  const poems = ['花间酒', '明月光', '春风词', '清辉赋', '云想衣', '相思引', '水调歌'];
  for (let i = 0; i < 7; i++) { const h = hash(i, 71), life = 9 + 4 * h, k = TH.frac(h * 3.1 + (t - 20) / life), x = 620 + i * 150 + Math.sin(t * .5 + i) * 30 - k * 120 * (i - 3) / 3, y = 760 - k * 760; TH.lanSky(ctx, x, y, 46 - k * 16, { t, text: poems[i], seed: i, a: smooth(0, .08, k) * (1 - smooth(.8, 1, k)) }); }
  // 露台、赏花的人、一树白花
  ctx.fillStyle = '#060a1e'; ctx.beginPath(); ctx.moveTo(900, 1090); ctx.lineTo(900, 800); ctx.lineTo(1960, 770); ctx.lineTo(1960, 1090); ctx.fill();
  ctx.strokeStyle = '#060a1e'; ctx.lineWidth = 6; for (let x = 920; x < 1960; x += 70) { ctx.beginPath(); ctx.moveTo(x, 800 - (x - 900) * .028); ctx.lineTo(x, 746 - (x - 900) * .028); ctx.stroke(); } ctx.beginPath(); ctx.moveTo(900, 750); ctx.lineTo(1960, 720); ctx.stroke();
  TH.drawTree(ctx, TH.tree(31, { depth: 6 }), 1720, 790, 1.1, { t, sway: .5, col: '#05071a', bloom: 1, kind: 'white', glow: '#cfd8ff', glowA: .05 });
  [[1150, 4, 1.1], [1300, 3, .5], [1480, 4, 1.7]].forEach(([x, kind, a], i) => { const F = TH.folk(ctx, x, 792 - (x - 900) * .028, 44, 20 + i, { t, kind, dir: i === 1 ? 1 : -1, arm: a + Math.sin(t * 1.3 + i) * .15, col: '#080a1c', rim: rgba('#ffe9c4', .7), lan: null }); if (i !== 1) { ctx.strokeStyle = '#080a1c'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(F.hand[0], F.hand[1]); ctx.lineTo(F.hand[0] - 14, F.hand[1] - 46); ctx.stroke(); } });
  // 他在台下：灯放出去，升一点就歪下来，他伸手去接
  ctx.fillStyle = '#04061a'; ctx.beginPath(); ctx.moveTo(-10, 1090); ctx.lineTo(-10, 930); ctx.quadraticCurveTo(450, 900, 900, 960); ctx.lineTo(900, 1090); ctx.fill();
  const up = ease.out2(seg(t, s.t0 + .1, tb)), down = ease.in2(seg(t, tb, tc + .5)), ly = 760 - up * 250 + down * 200, lx = 470 + Math.sin(t * 2) * 10 + down * 40;
  TH.lanSky(ctx, lx, ly, 52, { t, fish: 1, rot: down * .9 + Math.sin(t * 5) * .1 * down, lit: 1 - down * .75 * (.6 + .4 * Math.sin(t * 20)) });
  TH.he(ctx, 400, 930, 48, { t, armF: [2.0 + .5 * down - up * .3, .3], armB: [1.4 * down + .2, .5], head: -.3, sil: true, rim: rgba('#ffe9c4', .6) });
  TH.petals(ctx, { t, n: 26, a: .8, area: [1250, 250, 2000, 820], wind: -46, fall: 44, kinds: ['pale'], size: 12 });
};
// 第2句：公子一行金灯开路，他和纸鱼灯被挤在路边
S.rich = (ctx, s) => {
  const t = s.t, lt = s.lt, cx = 200 + lt * 26, px = 1640 - lt * 120, tk = R('line2@阔');
  TH.street(ctx, { t, cx }); glow(ctx, px - 150, 650, 800, P.gold, .35);
  for (let i = 0; i < 5; i++) { const x = px + 330 - i * 190, F = TH.folk(ctx, x, 905, 50, 60 + i, { t, dir: -1, kind: i % 2 ? 3 : 0, walk: t * 1.4 + i * .3, arm: 2.2, col: '#0b0a1a', rim: rgba(P.gold, .8), lan: null });
    ctx.strokeStyle = '#1a1208'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(F.hand[0], F.hand[1] + 40); ctx.lineTo(F.hand[0] - 20, F.hand[1] - 250); ctx.stroke(); TH.lanPalace(ctx, F.hand[0] - 20, F.hand[1] - 190, 54, { t, seed: i }); }
  // 公子：高、金边、摇扇
  const dx = px - 250, D = TH.he(ctx, dx, 910, 60, { t, dir: -1, walk: t * .9, stride: .6, robe: '#5a2a66', sash: P.gold, skin: '#d9b99a', armF: [1.25, 1.1], armB: [-.2, .3], rim: rgba(P.gold, .95), head: -.12 });
  ctx.save(); ctx.translate(D.hand[0], D.hand[1]); ctx.rotate(-.5 + Math.sin(t * 5) * .3); ctx.fillStyle = P.gold; ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, 62, -2.3, -.85); ctx.closePath(); ctx.fill(); ctx.strokeStyle = '#a0641a'; ctx.lineWidth = 2; for (let k = 0; k < 6; k++) { const a = -2.3 + k * .29; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.cos(a) * 62, Math.sin(a) * 62); ctx.stroke(); } ctx.restore();
  // 伞盖
  ctx.strokeStyle = '#1a1208'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(dx + 90, 900); ctx.lineTo(dx + 40, 370); ctx.stroke(); ctx.fillStyle = '#8a1c1c'; ctx.beginPath(); ctx.moveTo(dx - 150, 400); ctx.quadraticCurveTo(dx + 40, 280, dx + 230, 400); ctx.quadraticCurveTo(dx + 40, 370, dx - 150, 400); ctx.fill(); ctx.strokeStyle = P.gold; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(dx - 150, 400); ctx.quadraticCurveTo(dx + 40, 370, dx + 230, 400); ctx.stroke();
  const bs = M.pulse(['line2@阔', 'line2@气'], { decay: .5 }); for (let i = 0; i < 40; i++) { const a = hash(i, 81) * TAU, d = 150 + (40 + 400 * hash(i, 82)) * (1 - Math.exp(-Math.max(0, t - tk) * 2.5)); glow(ctx, dx + Math.cos(a) * d, 640 + Math.sin(a) * d * .7, 9, P.gold, bs * .8); }
  // 看热闹的人挤在前景左边和中间；右下角留给他
  [[90, 0], [340, 1], [640, 4], [960, 3], [1250, 0]].forEach(([x, kind], i) => TH.folk(ctx, x + Math.sin(t * .7 + i) * 6, 1120 + (i % 2) * 24, 70, 190 + i, { t, dir: 1, kind, arm: .5 + .2 * Math.sin(t * 1.1 + i * 2), col: '#04040e', rim: rgba(P.gold, .5), lan: null }));
  // 他：右下角，小、暗，往边上让
  const hx = 1640 + smooth(1.5, 3.5, lt) * 90, A = TH.he(ctx, hx, 1010, 50, { t, dir: -1, lean: -.12 * smooth(1.5, 3.5, lt), armF: [.9, .9], sil: true, rim: rgba(P.gold, .45) });
  const tx = A.hand[0] - 40, ty = A.hand[1] - 130; TH.pole(ctx, A.hand[0], A.hand[1], tx, ty, 4); TH.carryFish(ctx, tx, ty, .6, { t, flip: true, swing: Math.sin(t * 2) * .08, wag: .5, lit: .55, tilt: .25 * smooth(2, 4, lt) });
};
// 第3句：朋友拽着往亮处拉，鱼灯却像罗盘一样指着桥那头的她
S.friends = (ctx, s) => {
  const t = s.t, lt = s.lt, tz = R('line3@追'), go = smooth(tz - .1, tz + 1.4, t);
  TH.sky(ctx, TH.SKY.night); TH.stars(ctx, .9, t); TH.moon(ctx, 1745, 135, 64);
  glow(ctx, 100, 700, 1000, '#ff8a4a', .55);
  ctx.save(); ctx.translate(-360, 300); ctx.scale(1.25, 1.25); ctx.drawImage(shopRow(), 0, 0, 900, 640, 0, -120, 900, 640); ctx.restore();
  ctx.strokeStyle = 'rgba(8,8,22,.9)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(-20, 230); ctx.quadraticCurveTo(340, 320, 700, 236); ctx.stroke();   // 灯串的绳
  for (let k = 0; k < 4; k++) TH.lanRound(ctx, 120 + k * 150, 300 - Math.abs(k - 1.5) * 12 + Math.sin(t * 1.4 + k) * 3, 22, { col: k % 2 ? P.hot : P.gold, t, seed: k });
  const deck = TH.bridge(ctx, { x0: 700, x1: 3300, base: 905, rise: 330, col: '#060a20', rim: rgba('#9fb8ff', .45) });
  ctx.fillStyle = TH.grad(ctx, 0, 900, 0, H, [[0, '#1c1428'], [1, '#07081a']]); ctx.fillRect(-10, 900, 720, 200);
  const sx = 1560 + lt * 26, sy = deck(sx) + 4; TH.she(ctx, sx, sy, 24, { t, dir: 1, wind: .6, rim: rgba('#dfe8ff', .9), aura: .16, sil: false });
  const hx = 800 + go * 70, hy = Math.min(905, deck(hx) + 4);
  TH.folk(ctx, hx - 250, 905, 50, 91, { t, dir: 1, kind: 3, arm: 1.5 + Math.sin(t * 6) * .1, col: '#0a0a1a', rim: rgba(P.warm, .8), lan: null });
  TH.folk(ctx, hx - 120, 912, 52, 92, { t, dir: 1, kind: 0, arm: 1.35, col: '#0a0a1a', rim: rgba(P.warm, .8), lan: P.gold });
  const A = TH.he(ctx, hx, hy, 50, { t, lean: .2 + go * .12, walk: go * .5 + .12, armF: [1.5, .2], armB: [-1.0, -.3], sil: true, rim: rgba(P.warm, .7) });
  TH.folk(ctx, hx + 130, hy + 6, 50, 93, { t, dir: -1, kind: 4, arm: 1.6 + Math.sin(t * 5) * .12, col: '#0a0a1a', rim: rgba('#9fb8ff', .5), lan: null });
  const tx = A.hand[0] + 150, ty = A.hand[1] - 80; TH.pole(ctx, A.hand[0], A.hand[1], tx, ty, 5);
  TH.carryFish(ctx, tx, ty, .7, { t, swing: 1.0 + go * .25 + Math.sin(t * 7) * .04, tilt: .25, wag: 1.8 + go });
};
// 别做一条……：朋友的手指着黑处；鱼灯挣断了线，自己往暗里游
S.slip = (ctx, s) => {
  const t = s.t, lt = s.lt, k = ease.in2(clamp(lt / s.dur));
  ctx.fillStyle = TH.grad(ctx, 0, 0, W, 0, [[0, '#3a1e2a'], [.45, '#10122e'], [1, '#050a22']]); ctx.fillRect(0, 0, W, H);
  glow(ctx, -100, 600, 900, '#ff8a4a', .5); TH.stars(ctx, .8 * smooth(.3, 1, .5 + k), t, 0, 0);
  ctx.strokeStyle = 'rgba(30,18,12,.9)'; ctx.lineWidth = 4; ctx.lineCap = 'round';
  for (const [x0, len, ph] of [[830, 250, 0], [700, 220, 2]]) { ctx.beginPath(); ctx.moveTo(x0, -20); ctx.quadraticCurveTo(x0 + 60 + Math.sin(t * 5 + ph) * 50, len * .6, x0 + 30 + Math.sin(t * 4 + ph) * 90 * (.3 + k), len + 60); ctx.stroke(); }
  const fx = 880 + k * 760, fy = 500 - Math.sin(k * 3) * 60;
  TH.fish(ctx, fx, fy, 1.5 - k * .3, { t, wag: 2.2, w: 9, ang: -.1 - k * .12, glowA: 1.1 });
  const pxh = 420 + Math.sin(t * 3) * 8;
  ctx.save(); ctx.translate(pxh, 820); ctx.rotate(-.33); ctx.scale(1.5, 1.5); ctx.strokeStyle = '#0c0a16'; ctx.lineCap = 'round'; ctx.lineWidth = 34; ctx.beginPath(); ctx.moveTo(60, -14); ctx.lineTo(232, -22); ctx.stroke(); ctx.restore();   // 伸出去的食指（接在手上）
  TH.hand(ctx, pxh, 820, 1.5, -.33, { sleeve: '#0c0a16', skin: '#0c0a16', curl: .9 });
};
// 沙漠：灯火以外，月下的沙丘。她在远处沙脊上
S.dunes = (ctx, s) => {
  const t = s.t, lt = s.lt, cx = 300 + lt * 60;
  TH.dunes(ctx, { t, cx, wind: .8, milky: .3, onLayer: (c, L, top) => { if (L === 1) TH.she(c, 1330, top(1330) + 4, 20, { t, dir: 1, wind: .9, rim: rgba('#e6eeff', .9), aura: .2 }); } });
  glow(ctx, 60 + lt * 200, 930, 300, P.hot, .5); glow(ctx, 60 + lt * 200, 930, 90, P.flame, .6);
};
// 的鱼：俯看沙面，沙纹像水纹，红鲤在沙里游
S.sandkoi = (ctx, s) => {
  const t = s.t, lt = s.lt, path = (tt) => { const q = tt - s.t0 + .9; return [250 + q * 300, 900 - q * 150 + Math.sin(q * 1.5) * 110]; }, p = path(t);
  TH.sandTop(ctx, { t, fish: p, scroll: lt * 70 });
  // 她的影子从上面斜下来
  ctx.save(); ctx.globalAlpha = .4; ctx.fillStyle = '#040826'; ctx.beginPath(); ctx.moveTo(1500, -10); ctx.quadraticCurveTo(1470, 200, 1390, 330); ctx.quadraticCurveTo(1500, 250, 1570, -10); ctx.fill(); ctx.restore();
  glow(ctx, p[0], p[1], 520, P.hot, .32);
  const e = ease.outBack(clamp(lt / .45), 1.4); TH.koi(ctx, path, t, { len: 620 * e, a: clamp(lt / .2) });
  TH.burst(ctx, { x: path(s.t0)[0], y: path(s.t0)[1], t0: s.t0, t, n: 70, speed: 500, kinds: ['gold', 'glow'], add: true, life: 2.2, grav: 20, size: 9 });
};
// 第15句：镜头上摇——没有灯的地方，才看得见整条银河
S.stars = (ctx, s) => {
  const t = s.t, lt = s.lt, k = ease.inOut2(clamp(lt / 5.9)), ty = k * 360, cx = 500 + lt * 26, tn = R('line5@不');
  TH.dunes(ctx, { t, cx, tiltY: ty, wind: .35, milky: .25 + .95 * k, milkyY: -ty * .1, moonX: 240, moonY: 300, moonR: 62, moonA: 1 - k * .5,
    onLayer: (c, L, top) => {
      if (L === 0) { glow(c, 330, top(330) - 6, 260, '#ff8a4a', .35); for (let i = 0; i < 14; i++) glow(c, 250 + i * 13, top(250 + i * 13) - 3 - hash(i, 5) * 5, 5, P.warm, .8 * (.7 + .3 * Math.sin(t * 3 + i))); }
      if (L === 1) TH.she(c, 1240, top(1240) + 4, 30, { t, dir: 1, wind: .5, head: -.5, rim: rgba('#e6eeff', .9), aura: .16, armF: [.15, .1] });
      if (L === 2) { const fx = 520 + lt * 55, path = (tt) => [520 + (tt - s.t0) * 55, top(fx) - 60 - ty * .42 + Math.sin(tt * 1.2) * 14]; TH.koi(c, path, t, { len: 170, wake: 30, und: 1.6 }); }
    } });
  const d = t - tn; if (d > 0 && d < 1.1) { const x = 1500 - d * 900, y = 120 + d * 330; for (let i = 0; i < 16; i++) glow(ctx, x + i * 16, y - i * 5.8, 9 - i * .4, '#ffffff', (1 - d / 1.1) * (1 - i / 16)); }
};
// 第16句：一阵冷风，烛火几乎灭了；他拿身子护住，火又亮起来
S.wind = (ctx, s) => {
  const t = s.t, lt = s.lt, ta = R('line6@容'), tb = R('line6@放');
  const lit = 1 - .88 * smooth(ta - 1.2, ta + .3, t) + 1.25 * smooth(tb - .05, tb + .5, t) + .4 * Math.exp(-Math.max(0, t - tb) / .5) * (t > tb ? 1 : 0);
  const gust = smooth(s.t0, ta, t) * (1 - smooth(tb, tb + 1.5, t)), up2 = smooth(tb + .5, tb + 2.9, t);
  TH.sky(ctx, TH.SKY.cold); TH.stars(ctx, .8, t, lt * 6, 0);
  ctx.drawImage(TH._mount(), -500 + lt * 8, 520);
  ctx.fillStyle = TH.grad(ctx, 0, 860, 0, H, [[0, '#101a40'], [1, '#050818']]); ctx.fillRect(0, 880, W, 200);
  // 膝盖以上的中近景：他弓着身子，两只手臂把鱼灯拢在怀里
  const u = 112, hx = 720, skinC = mix('#2a2024', '#d9a47a', clamp(lit)), A = TH.he(ctx, hx, 1160, u, { t, lean: .14 + gust * .24 - .1 * up2, head: .32 * gust - .28 * up2, armF: [.95 - gust * .08 + .5 * up2, .5 + gust * .2 - .22 * up2], armB: [.5 + gust * .12 + .5 * up2, 1.0 - .55 * up2], robe: mix('#101c24', '#2a4a56', clamp(lit)), skin: skinC, rim: rgba(P.hot, .25 + .6 * clamp(lit)), rimD: [3, -1], windA: -1.2 * gust });
  const fx = (A.hand[0] + A.handB[0]) / 2 + 26, fy = Math.max(A.hand[1], A.handB[1]) + 52;
  TH.fish(ctx, fx, fy, .92, { t, lit: clamp(lit, .06, 1), glowA: clamp(lit, 0, 1.6), wag: 1 + gust * 2, w: 5, ang: .12 * gust });
  ctx.fillStyle = skinC; for (const hnd of [A.handB, A.hand]) { ctx.beginPath(); ctx.arc(hnd[0], hnd[1] + 8, .19 * u, 0, TAU); ctx.fill(); }
  ctx.save(); ctx.lineCap = 'round'; for (let i = 0; i < 90; i++) { const h1 = hash(i, 111), h2 = hash(i, 112), sp = 1700 * (.6 + h1), x = W + 200 - ((h1 * 2400 + t * sp) % 2500), y = h2 * H + Math.sin(t * 2 + i) * 20; ctx.strokeStyle = rgba('#dfe8ff', gust * (.1 + .25 * h2)); ctx.lineWidth = 1 + 2 * h1; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 60 + 120 * h1, y + 6); ctx.stroke(); } ctx.restore();
  if (t > tb) for (let i = 0; i < 26; i++) { const h1 = hash(i, 113), life = 1.6 + 1.6 * h1, kk = TH.frac(h1 * 7 + (t - tb) / life); if (t - tb < kk * life) continue; glow(ctx, fx + (hash(i, 114) - .5) * 240 + Math.sin(t * 2 + i) * 22 + kk * 60, fy - 40 - kk * (300 + 260 * hash(i, 115)), 5 + 3 * h1, i % 3 ? P.gold : P.hot, (1 - kk) * .75); }
  TH.fadeBlack(ctx, .35 * (1 - clamp(lit)), '#02030c');
};
// 第17句：满街的人和灯往一边流，只有一条红鱼逆着游。params.wave = 第二段的浪
S.crowdsea = (ctx, s) => {
  const t = s.t, lt = s.lt, wave = s.params.wave ? 1 : 0, ln = s.params.line || 7, tz = R(`line${ln}@真`), dim = smooth(tz - .25, tz + .2, t), hb = Math.exp(-TH.frac((t - tz) / .76) / .16) * (t > tz ? 1 : 0);
  ctx.fillStyle = TH.grad(ctx, 0, 0, 0, H, [[0, '#0a0b22'], [.4, '#1c1430'], [1, '#2a1a2c']]); ctx.fillRect(0, 0, W, H); glow(ctx, 960, 200, 1300, '#ff8a4a', .3 * (1 - dim * .7));
  const fxp = 520 + lt * 110, rowY = (r) => 200 + r * r * 7.2 + r * 30, fishRow = 7;
  for (let r = 0; r < 12; r++) {
    const y0 = rowY(r), sc = .35 + r * .085, n = Math.round(46 - r * 2.4), v = -(40 + r * 16);
    for (let i = 0; i < n; i++) {
      const h1 = hash(i, 200 + r), h2 = hash(i, 220 + r), h3 = hash(i, 240 + r), span = W + 300, x = (((h1 * span + t * v * (.8 + .4 * h2)) % span) + span) % span - 150;
      const wv = wave ? Math.sin(x * .0042 - t * 1.6 + r * .5) * (30 + r * 7) + Math.sin(x * .011 + t * 2.3) * 10 : Math.sin(t * 3 + i + r) * 2.5, y = y0 + wv + (h3 - .5) * 18 * sc;
      const a = 1 - dim * .78; ctx.fillStyle = mix('#05050f', '#0c0a1a', r / 12);
      ctx.beginPath(); ctx.ellipse(x, y, 30 * sc, 34 * sc, 0, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.ellipse(x, y + 78 * sc, 54 * sc, 60 * sc, 0, 0, TAU); ctx.fill();
      ctx.strokeStyle = rgba(P.warm, .3 * a); ctx.lineWidth = 1.5 + sc; ctx.beginPath(); ctx.ellipse(x, y, 29 * sc, 33 * sc, 0, Math.PI * 1.05, Math.PI * 1.7); ctx.stroke(); ctx.beginPath(); ctx.ellipse(x, y + 78 * sc, 53 * sc, 59 * sc, 0, Math.PI * 1.08, Math.PI * 1.42); ctx.stroke();   // 头肩上一道暖色的轮廓光
      if (h2 > .3) { const c = h3 > .6 ? P.gold : (h3 > .25 ? P.warm : '#ffcf9a'), lx = x - 50 * sc, ly = y + 26 * sc; glow(ctx, lx, ly, 70 * sc, c, .5 * a); glow(ctx, lx, ly, 16 * sc, P.flame, .9 * a); }
    }
    if (r === fishRow) { const fy = y0 - 130 + (wave ? Math.sin(fxp * .0042 - t * 1.6 + r * .5) * 46 : 0) + Math.sin(t * 2.2) * 8;
      ctx.strokeStyle = '#06060f'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(fxp - 30, fy + 240); ctx.lineTo(fxp + 10, fy - 70); ctx.stroke();
      TH.carryFish(ctx, fxp + 10, fy - 70, .92, { t, swing: Math.sin(t * 2.4) * .12, wag: 1.6, glowA: 1 + .9 * hb + .5 * dim, glowR: 1 + .3 * hb }); glow(ctx, fxp + 40, fy + 40, 300 + 160 * hb, P.red, .3 * dim + .3 * hb); }
  }
  TH.tint(ctx, '#1a2a6a', .5 * dim, 'multiply');
};
// 第18句：桥顶，他把灯递到两人中间；她抬了抬手，他把灯搁在栏杆上，退后一步
S.choice = (ctx, s) => {
  const t = s.t, lt = s.lt, tx = R('line8@选'), tn = R('line8@你'), reach = smooth(s.t0 + .2, s.t0 + 1.5, t) * (1 - smooth(tn - .2, tn + 1.2, t)), put = smooth(tx, tx + 1.1, t), away = smooth(tn, tn + 1.6, t);
  TH.sky(ctx, TH.SKY.night); TH.milky(ctx, .4, 200, 40); TH.stars(ctx, 1, t); TH.moon(ctx, 985, 290, 196);
  glow(ctx, -100, 900, 800, '#ff8a4a', .3);
  for (let i = 0; i < 9; i++) { const h1 = hash(i, 121), life = 13 + 8 * h1, kk = TH.frac(h1 * 5.3 + t / life); TH.lanSky(ctx, 60 + hash(i, 122) * 620 + kk * 90 + Math.sin(t * .6 + i) * 10, 800 - kk * 820, 11 + 9 * hash(i, 123), { t, seed: i, a: .8 * smooth(0, .1, kk) * (1 - smooth(.85, 1, kk)) }); }
  const hb = Math.exp(-M.since('beat') / .28) * put;
  const deck = TH.bridge(ctx, { x0: -500, x1: 2420, base: 1000, rise: 190, col: '#050920', rim: rgba('#b9ccff', .5) });
  const u = 62, hx = 700 - put * 70, sx = 1270, by = deck(960);
  const fx = lerp(hx + 250, 985, put), fy = lerp(by - 300, by - 128, put);
  const A = TH.he(ctx, hx, deck(hx) + 6, u, { t, lean: .06 + .14 * put * (1 - away), head: .1 * put + .16 * away, armF: [lerp(1.45, .25, put) + .5 * away, lerp(.15, .3, put) + 1.1 * away], armB: [-.1, .2], robe: '#1c343e', skin: '#b98f70', rim: rgba(P.hot, .7), rimD: [3, -1] });
  if (put < .98) { ctx.strokeStyle = '#120c08'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(A.hand[0], A.hand[1]); ctx.lineTo(fx - 40, fy - 70); ctx.stroke(); }
  TH.fish(ctx, fx, fy, .62, { t, wag: 1 - put * .6 + .5 * hb, ang: Math.sin(t * 2) * .04 * (1 - put), glowA: 1 + .7 * hb, glowR: 1 + .25 * hb });
  const B = TH.she(ctx, sx, deck(sx) + 6, u, { t, dir: -1, wind: .45 + .4 * away, head: -.42 * away, lean: -.03 * away, armF: [.15 + 1.0 * reach, .3 * reach], armB: [-.15, .1], rim: rgba('#e6eeff', .9), aura: .1 });
  const lx = B.handB[0] + 6, ly = B.handB[1] + 70 + Math.sin(t * 1.4) * 3; ctx.strokeStyle = '#0a0c14'; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(B.handB[0], B.handB[1]); ctx.lineTo(lx, ly - 24); ctx.stroke(); TH.lanRound(ctx, lx, ly, 26, { col: '#8a93b8', a: 0, t });
};
// 第19句：亭子里人刚走；船刚离岸；他沿着河岸追
S.luck = (ctx, s) => {
  const t = s.t, lt = s.lt, t2 = R('bar25.3'), t3 = R('bar26');
  if (t < t2) {   // 亭子：只剩飘带的一角
    const k = (t - s.t0) / (t2 - s.t0);
    TH.sky(ctx, TH.SKY.night); TH.stars(ctx, .9, t); TH.moon(ctx, 400, 220, 80); ctx.drawImage(TH._mount(), -200, 480);
    ctx.fillStyle = '#060a20'; ctx.fillRect(0, 880, W, 200); TH.house(ctx, 1250, 470, 520, 0, 150, '#060a20', { eave: 110, up: 50 }); for (const x of [1010, 1170, 1330, 1490]) ctx.fillRect(x - 9, 470, 18, 410); ctx.fillRect(960, 850, 580, 40);
    TH.ribbon(ctx, 1930 - k * 40, 560, 300, Math.PI + .2, t, { w: 14, amp: .5, col: P.pink, speed: 4 }); TH.ribbon(ctx, 1930 - k * 20, 600, 260, Math.PI - .1, t, { w: 12, amp: .5, col: '#ffd6e2', speed: 4.6, ph: 2 });
    TH.petals(ctx, { t, n: 14, area: [1100, 500, 1900, 900], wind: -60, fall: 50 });
    const hx = 300 + k * 520, u = 50, A = TH.he(ctx, hx, 880, u, { t, walk: (k * 520) / (4 * 1.15 * u), stride: 1.15, lean: .28, armF: [1.2, .6], armB: [-.9, -.6], sil: true, rim: rgba(P.hot, .7) });
    const px = A.hand[0] + 110, py = A.hand[1] - 190; TH.pole(ctx, A.hand[0], A.hand[1], px, py, 5); TH.carryFish(ctx, px, py, .66, { t, swing: -.5 + Math.sin(t * 6) * .1, wag: 2 });
  } else if (t < t3) {   // 渡口：船刚走，雨下来了
    const k = (t - t2) / (t3 - t2);
    TH.sky(ctx, TH.SKY.rain); glow(ctx, 1700, 500, 700, '#3a5a7a', .3);
    ctx.fillStyle = '#0a141c'; ctx.fillRect(0, 700, W, 400); TH.reflect(ctx, 700, 380, t, { amp: 9, tint: '#0a1620', tintA0: .3, tintA1: .8, base: '#081018' });
    const bx = 1180 + k * 260, bw = 330; ctx.fillStyle = '#04080e'; ctx.beginPath(); ctx.moveTo(bx - bw / 2, 690); ctx.quadraticCurveTo(bx, 750, bx + bw / 2 + 40, 672); ctx.lineTo(bx + bw / 2 + 10, 700); ctx.quadraticCurveTo(bx, 770, bx - bw / 2 + 10, 712); ctx.fill();
    TH.she(ctx, bx + 20, 700, 24, { t, dir: 1, wind: -.5, rim: rgba('#cfdcf0', .8), armF: [1.6, .9] }); ctx.strokeStyle = '#04080e'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(bx + 46, 640); ctx.lineTo(bx + 46, 510); ctx.stroke(); ctx.fillStyle = '#c85a6a'; ctx.beginPath(); ctx.moveTo(bx - 40, 530); ctx.quadraticCurveTo(bx + 46, 440, bx + 132, 530); ctx.quadraticCurveTo(bx + 46, 505, bx - 40, 530); ctx.fill();
    TH.folk(ctx, bx - 110, 700, 22, 131, { t, dir: 1, kind: 0, arm: 1.2, col: '#04080e', lan: null }); ctx.beginPath(); ctx.moveTo(bx - 120, 560); ctx.lineTo(bx - 70, 800); ctx.stroke();
    ctx.fillStyle = '#04080e'; ctx.fillRect(0, 760, 640, 26); for (const x of [120, 360, 600]) ctx.fillRect(x, 760, 16, 200);
    const hx = 330 + k * 200, u = 46, A = TH.he(ctx, hx, 762, u, { t, walk: k * 1.4, stride: 1.0, lean: .3, armF: [1.6, .1], armB: [-.5, -.4], sil: true, rim: rgba(P.hot, .7) });
    TH.fish(ctx, A.hand[0] + 100, A.hand[1] + 30, .5, { t, wag: 1.6, lit: .8 }); TH.rain(ctx, t, .9 * k + .2);
  } else {   // 沿岸追着船跑
    const k = t - t3, v = 520, u = 56, cx = k * v;
    TH.sky(ctx, TH.SKY.rain); ctx.drawImage(TH._mount(), -300 - cx * .04, 380); glow(ctx, 1500, 640, 600, '#3a5a7a', .3);
    ctx.fillStyle = TH.grad(ctx, 0, 640, 0, 880, [[0, '#1c3644'], [1, '#12242e']]); ctx.fillRect(0, 640, W, 240); const bx = 1500 - k * 40; ctx.fillStyle = '#04080e'; ctx.beginPath(); ctx.moveTo(bx - 90, 650); ctx.quadraticCurveTo(bx, 676, bx + 110, 644); ctx.lineTo(bx + 100, 656); ctx.quadraticCurveTo(bx, 690, bx - 84, 662); ctx.fill(); ctx.fillStyle = '#c85a6a'; ctx.beginPath(); ctx.moveTo(bx - 20, 600); ctx.quadraticCurveTo(bx + 14, 566, bx + 48, 600); ctx.fill(); glow(ctx, bx + 14, 630, 60, '#dfe8ff', .25);
    TH.reflect(ctx, 700, 190, t, { amp: 7, tint: '#16303c', tintA0: .2, tintA1: .55, base: '#12242e', glints: 30 });
    ctx.fillStyle = '#050a12'; ctx.fillRect(0, 880, W, 200);
    for (let i = 0; i < 7; i++) { const x = ((i * 430 - cx) % 3000 + 3000) % 3000 - 500; TH.drawTree(ctx, TH.tree(40 + i % 3, { depth: 5 }), x, 890, .8 + (i % 3) * .2, { t, sway: 2, col: '#04070e', bloom: 0 }); }
    const A = TH.he(ctx, 760, 884, u, { t, walk: cx / (4 * 1.35 * u), stride: 1.35, lean: .36, armF: [1.75, .15], armB: [-1.1, -.7], sil: true, rim: rgba(P.hot, .8), windA: .5 });
    TH.fish(ctx, A.hand[0] + 150, A.hand[1] - 10, .66, { t, wag: 2.4, w: 10, ang: -.08 });
    for (let i = 0; i < 20; i++) { const kk = TH.frac(hash(i, 141) + t * 1.4); glow(ctx, A.hand[0] + 60 - kk * 520, A.hand[1] + (hash(i, 142) - .5) * 90 + kk * 60, 6, P.gold, (1 - kk) * .7); }
    TH.rain(ctx, t, 1, { slant: -.45 });
  }
};
// 第20句：每瞥见她一次，鱼灯的骨节上就多缠一道红线、火更亮一分。最后他把灯举过头顶，四周静下来
S.resolve = (ctx, s) => {
  const t = s.t, lt = s.lt, tg = R('line10@加'), tj = R('line10@决'), th = R('bar28'), hush = smooth(th, th + 1.2, t), lift = ease.inOut3(seg(t, th, R('line11') - .15));
  ctx.fillStyle = TH.grad(ctx, 0, 0, 0, H, [[0, '#050818'], [1, '#0d1026']]); ctx.fillRect(0, 0, W, H); TH.stars(ctx, .5 + .5 * hush, t);
  const gl = [[R('line10'), 290, 0], [R('line10@你'), 1190, 1], [tg, 740, 2]];
  for (const [t0, x, kind] of gl) { const a = smooth(t0 - .05, t0 + .25, t) * (1 - smooth(t0 + 1.3, t0 + 2.3, t)) * (1 - hush); if (a < .01) continue;
    ctx.save(); ctx.globalAlpha = a; ctx.beginPath(); ctx.roundRect(x - 190, 90, 380, 620, 190); ctx.clip();
    ctx.fillStyle = TH.grad(ctx, 0, 90, 0, 710, kind === 1 ? [[0, '#101c2a'], [1, '#1c2e3a']] : [[0, '#0b1433'], [1, '#243a78']]); ctx.fillRect(x - 190, 90, 380, 620); glow(ctx, x, 300, 300, '#9fb8ff', .3);
    TH.she(ctx, x + 20, 690, 62, { t, dir: kind === 2 ? -1 : 1, wind: .6, rim: rgba('#e6eeff', .9), head: kind === 0 ? -.3 : 0 });
    if (kind === 0) { ctx.strokeStyle = '#04061a'; ctx.lineWidth = 10; for (let q = -2; q <= 2; q++) { ctx.beginPath(); ctx.moveTo(x + q * 80, 90); ctx.lineTo(x + q * 80, 710); ctx.stroke(); } for (let q = 0; q < 5; q++) { ctx.beginPath(); ctx.moveTo(x - 190, 150 + q * 130); ctx.lineTo(x + 190, 150 + q * 130); ctx.stroke(); } }
    if (kind === 1) TH.rain(ctx, t, .8); if (kind === 2) for (let i = 0; i < 7; i++) { ctx.fillStyle = '#04040e'; ctx.beginPath(); ctx.ellipse(x - 190 + i * 64 + Math.sin(t * 2 + i) * 6, 700, 40, 70 + (i % 3) * 30, 0, 0, TAU); ctx.fill(); }
    ctx.restore(); ctx.save(); ctx.globalAlpha = a * .5; ctx.strokeStyle = '#b9ccff'; ctx.lineWidth = 2; ctx.beginPath(); ctx.roundRect(x - 190, 90, 380, 620, 190); ctx.stroke(); ctx.restore(); }
  const n = gl.filter(g => t >= g[0]).length, flare = Math.exp(-Math.max(0, t - tj) / .6) * (t > tj ? 1 : 0), fy = 800 - lift * 420 + Math.sin(t * 1.3) * 6, sc = 1.25;
  glow(ctx, 960, fy, 700, P.hot, .12 * n + .3 * flare);
  TH.fish(ctx, 960, fy, sc, { t, wag: .8 + flare, glowA: .6 + .22 * n + .8 * flare, glowR: 1 + .3 * flare });
  // 红线：缠在三处骨节上
  const wraps = [[70, 54], [10, 50], [-45, 40]];
  for (let i = 0; i < 3; i++) { const k = ease.out3(seg(t, tg + i * .19, tg + i * .19 + .3)); if (k <= 0) continue; const [lx, hh] = wraps[i]; ctx.strokeStyle = '#ff3b2e'; ctx.lineWidth = 5; ctx.lineCap = 'round'; for (let q = 0; q < 3; q++) { ctx.beginPath(); ctx.moveTo(960 + (lx - 4 + q * 4) * sc, fy - hh * sc * .95); ctx.lineTo(960 + (lx - 4 + q * 4) * sc, fy - hh * sc * .95 + hh * sc * 1.95 * k); ctx.stroke(); } }
  for (let i = 0; i < 50; i++) { const a = hash(i, 151) * TAU, d = (80 + 460 * hash(i, 152)) * (1 - Math.exp(-Math.max(0, t - tj) * 3)); glow(ctx, 960 + Math.cos(a) * d, fy + Math.sin(a) * d * .7 + (t - tj) ** 2 * 30, 7, i % 2 ? P.gold : P.hot, flare); }
  // 两只手捧着；抬头的剪影
  TH.hand(ctx, 960 - 250, fy + 150, 1.1, -.35, { sleeve: '#0d1820', skin: '#150f14', curl: .4 }); TH.hand(ctx, 960 + 250, fy + 150, 1.1, Math.PI + .35, { sleeve: '#0d1820', skin: '#150f14', curl: .4, flip: true });
  TH.fadeBlack(ctx, .25 * hush, '#02030c');
};

// 歌词位置（竖排，题在画面空处）
Object.assign(TH.LY, {
  1: { x: 300, y: 110, get cols() { return MV.M.splitLine(1, [4]); }, tone: 'cold' },
  2: { x: 330, y: 80, px: 112, get cols() { return MV.M.splitLine(2, [5]); }, tone: 'warm' },
  3: { x: 1450, y: 56, px: 100, stagger: 30, get cols() { return MV.M.splitLine(3, [5, 4]); }, tone: 'night' },
  4: { x: 330, y: 130, get cols() { return MV.M.splitLine(4, [4]); }, tone: 'cold' },
  5: { x: 1740, y: 110, get cols() { return MV.M.splitLine(5, [4]); }, tone: 'cold' },
  6: { x: 1640, y: 130, get cols() { return MV.M.splitLine(6, [5]); }, tone: 'night' },
  7: { x: 1760, y: 90, px: 110, get cols() { return MV.M.splitLine(7, [7]); }, tone: 'warm' },
  8: { x: 300, y: 120, get cols() { return MV.M.splitLine(8, [3]); }, tone: 'cold' },
  9: { x: 1760, y: 90, px: 110, get cols() { return MV.M.splitLine(9, [5]); }, tone: 'night' },
  10: { x: 1795, y: 96, px: 104, get cols() { return MV.M.splitLine(10, [5, 3]); }, tone: 'warm' },
});
})();
