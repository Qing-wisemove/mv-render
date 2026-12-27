/* 有桃花 · 镜头五：第三遍副歌（白天的桃花源：鱼跃院门 / 换灯和花 / 桃林里跑 / 四季）+ 尾声（吃茶 / 灯灭见银河） */
(() => { 'use strict';
const M = MV.M, W = 1920, H = 1080, TAU = Math.PI * 2, TH = window.TH, P = TH.P, S = TH.shots, R = TH.R, seg = TH.seg;
const { clamp, lerp, smooth, hash, ease } = M, { glow, blob, rgba, mix } = TH, petalAt = TH.petalAt, flowerAt = TH.flowerAt;

// 一枝桃花（拿在手里的）：从 (x, y) 朝 ang 伸出去
const sprig = TH.sprig = (ctx, x, y, len, ang, o = {}) => {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(len / 200, len / 200 * (o.flip ? -1 : 1)); ctx.strokeStyle = o.col || '#4a2a26'; ctx.lineCap = 'round';
  ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(90, -14, 200, -44); ctx.stroke(); ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(70, -8); ctx.lineTo(120, -74); ctx.moveTo(130, -24); ctx.lineTo(176, 22); ctx.stroke();
  [[200, -44, 54], [120, -74, 46], [176, 22, 42], [96, -40, 36], [150, -32, 40], [60, -6, 30], [148, -58, 30]].forEach(([fx, fy, sz], i) => flowerAt(ctx, i % 2 ? 'pale' : 'pink', i + (o.seed ?? 0), fx, fy, sz * (o.bloom ?? 1), 1));
  ctx.restore();
};
// 白天的地：浅草色，落了一层花
const dayGround = (ctx, gy, cx = 0) => { ctx.fillStyle = TH.grad(ctx, 0, gy - 6, 0, H, [[0, '#e9dcc0'], [.35, '#d3d9a8'], [1, '#aac48c']]); ctx.fillRect(-10, gy - 6, W + 20, H - gy + 16); for (let i = 0; i < 26; i++) blob(ctx, ((hash(i, 711) * 2600 - cx) % 2600 + 2600) % 2600 - 300, gy + 14 + hash(i, 712) * 150, 150 + 120 * hash(i, 713), 14 + 16 * hash(i, 714), '#ff9ebb', .32); };

// ---------------- 第28句（白天） ----------------
// 粉墙黛瓦的院门，满树桃花；bar63 粉白的锦鲤高高跃过门楼（鱼跃龙门），两扇门打开，花瓣如暴雨，两人手拉手跑出来
S.gateleap = (ctx, s) => {
  const t = s.t, lt = s.lt, t63 = R('bar63'), q = t - t63, open = ease.out3(clamp(q / .6)), gx = 1100, gy = 900, u = 47;
  const kp = (tt) => { const qq = tt - t63 + .45, uu = qq / 2.6; return [400 + qq * 540, 770 - 4 * 640 * uu * (1 - uu)]; };
  TH.sky(ctx, TH.SKY.day, 0, 880); glow(ctx, 1650, 160, 900, '#fff6d0', .2);
  TH.gate(ctx, { t, day: 1, bloom: 1, gx, gy, open, sway: 1 + 2 * Math.exp(-Math.max(0, q) * 2), inside: '#ffe3dc',
    behindWall: (c) => { glow(c, kp(t)[0], Math.min(520, kp(t)[1]), 500, P.pink, .22 * smooth(-.9, 0, q)); if (q > -.5 && q < 2.4) TH.koi(c, kp, t, { pal: 'peach', len: 760, w: 100, wake: 130, wakeLife: 2, wakeGrav: 120, glowA: .6 }); },
    inDoor: (c, x, y) => { c.fillStyle = TH.grad(c, 0, y - 330, 0, y, [[0, '#ffd6e2'], [1, '#ffeede']]); c.fillRect(x - 150, y - 330, 300, 330); for (let i = 0; i < 9; i++) flowerAt(c, i % 2 ? 'pink' : 'pale', i, x - 120 + hash(i, 721) * 240, y - 320 + hash(i, 722) * 150, 50, .9); } });
  // 两个人跑出来
  const r = q - .75;
  if (r > 0) { const d = 165 * r + 60 * r * r * Math.exp(-r), hx = gx + 60 + d, sx = hx - 112;
    TH.she(ctx, sx, gy + 4 - Math.abs(Math.sin(r * 9)) * 6, u, { t, dir: 1, lean: .16, armF: [.95, .1], armB: [-.5, -.2], wind: -.9 });
    TH.he(ctx, hx, gy + 4, u, { t, walk: d / (4 * 1.25 * u), stride: 1.25, lean: .22, armF: [.6 + .45 * Math.sin(r * 9), 1.0], armB: [-.6, -.2], windA: .6 }); }
  if (q > 0) { glow(ctx, gx, gy - 240, 500 + 800 * (1 - Math.exp(-q * 4)), '#ffd0de', .4 * Math.exp(-q * 3)); TH.burst(ctx, { x: gx, y: gy - 200, t0: t63, t, n: 320, speed: 1500, life: 4.4, size: 16, grav: 70, wind: 60 }); TH.burst(ctx, { x: 620, y: 300, t0: t63 + .3, t, n: 160, speed: 900, life: 4, size: 15, seed: 61 }); }
  TH.petals(ctx, { t, n: 60 + 200 * smooth(0, .5, q), a: .9, wind: 90, fall: 90, kinds: ['pink', 'pale', 'pink'] });
};

// 特写里的一只手臂：手腕在 (x, y)，朝 +x 伸出（flip 朝 -x）。宽袖 + 袖缘 + 握着的拳；hold(c) 画握着的东西（夹在掌和四指之间）
const cuArm = (ctx, x, y, s, flip, ang, o) => {
  const wd = o.wide ? 1 : 0;
  ctx.save(); ctx.translate(x, y); ctx.scale(flip ? -s : s, s); ctx.rotate(ang);
  const sl = new Path2D(); sl.moveTo(-1900, -230 - 80 * wd); sl.lineTo(-44, -64); sl.lineTo(-44, 76); sl.quadraticCurveTo(-110 - 70 * wd, 200 + 230 * wd, -560, 270 + 250 * wd); sl.lineTo(-1900, 380 + 330 * wd); sl.closePath();
  ctx.fillStyle = o.sleeve; ctx.fill(sl);
  ctx.save(); ctx.clip(sl);
  ctx.fillStyle = TH.mixHex(o.sleeve, o.shade, .6); ctx.beginPath(); ctx.moveTo(-44, 24); ctx.quadraticCurveTo(-420, 110 + 90 * wd, -1900, 150 + 150 * wd); ctx.lineTo(-1900, 1400); ctx.lineTo(-44, 1400); ctx.closePath(); ctx.fill();   // 与全身衣料一致的柔和背光面
  ctx.fillStyle = o.trim; ctx.fillRect(-84, -400, 40, 1800);
  ctx.restore();
  const palm = new Path2D(); palm.moveTo(-50, -27); palm.quadraticCurveTo(3, -36, 63, -28); palm.quadraticCurveTo(86, -22, 92, -5); palm.quadraticCurveTo(99, 11, 84, 26); palm.quadraticCurveTo(60, 36, 20, 32); palm.lineTo(-50, 27); palm.closePath(); ctx.fillStyle = o.skin; ctx.fill(palm);
  if (o.hold) o.hold(ctx);
  const fingers = new Path2D(); fingers.moveTo(42, -32); fingers.quadraticCurveTo(69, -40, 94, -32); fingers.quadraticCurveTo(110, -24, 107, -10); fingers.quadraticCurveTo(111, 6, 105, 23); fingers.quadraticCurveTo(96, 38, 70, 36); fingers.quadraticCurveTo(50, 34, 42, 22); fingers.closePath();
  ctx.fillStyle = o.skin; ctx.fill(fingers);   // 并拢弯曲的手指，与手掌同一肤色，无指节描线
  const thumb = new Path2D(); thumb.moveTo(-10, -25); thumb.quadraticCurveTo(22, -58, 58, -47); thumb.quadraticCurveTo(68, -42, 56, -31); thumb.quadraticCurveTo(30, -18, -10, -25); thumb.closePath(); ctx.fill(thumb);
  ctx.restore();
};

// ---------------- 第29句 ----------------
// 大桃树下：他把鱼灯交给她，她折一枝桃花给他；「给你」是两只手交换的特写
S.exchange = (ctx, s) => {
  const t = s.t, lt = s.lt, tg = R('line29@给你'), t66 = R('bar66');
  if (t < tg) {
    const k = clamp(lt / (tg - s.t0)), gy = 930, u = 62;
    TH.sky(ctx, TH.SKY.day, 0, 1250); glow(ctx, 300, 200, 900, '#fff6d0', .18); ctx.save(); ctx.globalAlpha = .22; ctx.drawImage(TH._mount(), -340, 560, 2600, 300); ctx.restore();
    dayGround(ctx, gy);
    TH.drawTree(ctx, TH.tree(81, { depth: 7, trunk: 230, w: 36, spread: .72 }), 960, gy + 6, 2.05, { t, sway: .8, col: '#4a2a26', bloom: 1, kind: 'mix', cloud: '#ffb7cd', cloudA: .1 });
    const A = TH.he(ctx, 740 + 50 * ease.inOut2(k), gy + 4, u, { t, lean: .05, armF: [.5 + .8 * smooth(.2, .8, k), .3], armB: [-.1, .2], head: -.05 });
    TH.fish(ctx, A.hand[0] + 76, A.hand[1] + 6, .5, { t, pink: 1, lit: .15, wag: .5 });
    const B = TH.she(ctx, 1180 - 50 * ease.inOut2(k), gy + 4, u, { t, dir: -1, lean: .04, armF: [.4 + .85 * smooth(.3, .9, k), .25], armB: [-.1, .15], wind: .3 });
    sprig(ctx, B.hand[0], B.hand[1], 150, Math.PI + .5, { flip: true });
    TH.petals(ctx, { t, n: 130, a: .9, wind: 40, fall: 70 });
  } else {
    const k1 = ease.out3(seg(t, tg, t66)), k2 = ease.inOut2(seg(t, t66, t66 + .9)), sw = t >= t66, y0 = 770, sc = 1.25;
    ctx.fillStyle = TH.grad(ctx, 0, 0, 0, H, [[0, '#8fc0e2'], [.45, '#eeb4c6'], [1, '#e294b2']]); ctx.fillRect(0, 0, W, H);
    for (let i = 0; i < 22; i++) blob(ctx, hash(i, 731) * W + Math.sin(t * .4 + i) * 20, hash(i, 732) * H, 180 + 160 * hash(i, 733), 150 + 120 * hash(i, 734), i % 3 ? '#ff86ad' : '#ffe0ea', .2 + .12 * hash(i, 735));
    glow(ctx, 960, 520, 700, '#ffe0ea', .1 + .25 * Math.exp(-Math.max(0, t - t66) * 2.4) * (sw ? 1 : 0));
    const bob = Math.sin(t * 1.6) * 5, hx = lerp(300, 720, k1) - 130 * k2, sx = lerp(1620, 1200, k1) + 130 * k2, hy = y0 + bob, sy = y0 - 6 - bob;
    const G1 = [hx + 60 * sc, hy], G2 = [sx - 60 * sc, sy], T0 = ctx.getTransform(), jolt = sw ? Math.exp(-(t - t66) * 3) * Math.sin((t - t66) * 9) * .16 : 0;
    const fishOn = (G, d) => { const tx = G[0] + d * 165, ty = G[1] - 440; TH.pole(ctx, G[0], G[1], tx, ty, 9, '#3a2a1c'); TH.carryFish(ctx, tx, ty, 1.5, { t, drop: 112, swing: Math.sin(t * 1.5) * .05 + jolt * d, pink: 1, lit: .15, wag: .5, glowA: .3, string: 'rgba(60,40,30,.8)' }); };
    const sprigOn = (G, d) => { ctx.strokeStyle = '#4a2a26'; ctx.lineCap = 'round'; ctx.lineWidth = 15; ctx.beginPath(); ctx.moveTo(G[0] - d * 64, G[1] + 16); ctx.lineTo(G[0], G[1]); ctx.stroke(); sprig(ctx, G[0], G[1], 390, d > 0 ? -.2 : Math.PI + .2, { flip: d < 0 }); };
    const held = (f) => (c) => { c.save(); c.setTransform(T0); f(); c.restore(); };
    cuArm(ctx, hx, hy, sc, false, -.05, { sleeve: '#2f5a66', shade: '#234650', trim: '#e8432e', skin: '#d9a47a', skin2: '#e3b28a', line: 'rgba(120,70,50,.45)', hold: held(() => sw ? sprigOn(G1, 1) : fishOn(G1, 1)) });
    cuArm(ctx, sx, sy, sc, true, -.05, { wide: 1, sleeve: '#f6f1ee', shade: '#dcd6e6', trim: '#f283a8', skin: '#f2dccb', skin2: '#f9eadc', line: 'rgba(170,120,110,.4)', hold: held(() => sw ? fishOn(G2, -1) : sprigOn(G2, -1)) });
    if (sw) TH.burst(ctx, { x: 960, y: 560, t0: t66, t, n: 150, speed: 800, life: 3.4, size: 17 });
    TH.petals(ctx, { t, n: 110, a: .9, wind: 50, fall: 80, size: 20 });
  }
};

// ---------------- 第30句 ----------------
// 横移长镜头穿过桃林，两个人跑；她从前的星图折成了纸鸢、纸鱼，牵着线在身后飞
const kite = (ctx, x, y, s, kind, t, i) => {
  ctx.save(); ctx.translate(x, y); ctx.rotate(-.25 + Math.sin(t * 1.4 + i) * .12); ctx.scale(s, s);
  for (let q = 0; q < 2; q++) TH.ribbon(ctx, -50, q * 14 - 7, 150, Math.PI + (q ? .18 : -.14), t, { w: 9, amp: .5, speed: 5, ph: i + q * 2, col: q ? '#f283a8' : '#ffd27a', droop: .1 });
  ctx.fillStyle = '#fbf3e2'; ctx.strokeStyle = 'rgba(150,110,80,.5)'; ctx.lineWidth = 2; ctx.beginPath();
  if (kind) { ctx.moveTo(64, 0); ctx.quadraticCurveTo(20, -40, -34, -8); ctx.lineTo(-62, -30); ctx.lineTo(-54, 0); ctx.lineTo(-62, 30); ctx.lineTo(-34, 8); ctx.quadraticCurveTo(20, 40, 64, 0); } else { ctx.moveTo(60, 0); ctx.lineTo(0, -44); ctx.lineTo(-56, 0); ctx.lineTo(0, 44); ctx.closePath(); }
  ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.moveTo(kind ? 64 : 60, 0); ctx.lineTo(kind ? -34 : -56, 0); if (!kind) { ctx.moveTo(0, -44); ctx.lineTo(0, 44); } ctx.stroke();
  ctx.strokeStyle = 'rgba(70,80,150,.4)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(12, -10, 9, .4, 4.2); ctx.stroke(); ctx.fillStyle = 'rgba(232,67,46,.75)'; ctx.beginPath(); ctx.arc(kind ? 36 : 22, kind ? -6 : 12, 4, 0, TAU); ctx.fill();
  ctx.restore();
};
S.run = (ctx, s) => {
  const t = s.t, lt = s.lt, v = 640, cx = lt * v, gy = 930, u = 58;
  TH.sky(ctx, TH.SKY.day, 0, 1250); glow(ctx, 1500, 180, 1000, '#fff6d0', .2); ctx.save(); ctx.globalAlpha = .2; ctx.drawImage(TH._mount(), -340 - cx * .03, 540, 2600, 320); ctx.restore();
  for (let i = 0; i < 9; i++) { const x = ((i * 430 - cx * .22) % 3870 + 3870) % 3870 - 700; ctx.save(); ctx.globalAlpha = .62; ctx.drawImage(TH.treeImg(60 + i % 3, { bloom: 1, kind: 'mix', col: '#7a5a56', cloud: '#ffb7cd', cloudA: .12 }), x, gy - 430, 520, 440); ctx.restore(); }
  dayGround(ctx, gy, cx);
  for (let i = 0; i < 6; i++) { const x = ((i * 760 - cx * .62) % 4560 + 4560) % 4560 - 900; ctx.drawImage(TH.treeImg(70 + i % 3, { bloom: 1, kind: 'mix', col: '#4a2a26', cloud: '#ffb7cd', cloudA: .1, shape: { depth: 6, trunk: 170, w: 26 } }), x, gy - 735 + 14, 900, 760); }
  const sx = 870, hx = 1058, bobS = Math.abs(Math.sin(t * 8.6)) * 7;
  // 纸鸢、纸鱼
  const B = TH.she(ctx, sx, gy + 4 - bobS, u, { t, dir: 1, lean: .2, armF: [.95, .1], armB: [-1.45, -.35], wind: -1, head: -.1 });
  for (let i = 0; i < 6; i++) { const kx = sx - 250 - i * 118 + Math.sin(t * 1.3 + i * 1.7) * 24, ky = 470 - i * 46 + (i % 2) * 70 + Math.sin(t * 1.8 + i * 2.3) * 30;
    ctx.strokeStyle = 'rgba(90,60,50,.55)'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(B.handB[0], B.handB[1]); ctx.quadraticCurveTo((B.handB[0] + kx) / 2 + 30, (B.handB[1] + ky) / 2 + 60, kx + 30, ky + 6); ctx.stroke(); kite(ctx, kx, ky, 1.05 - i * .07, i % 2, t, i); }
  TH.he(ctx, hx, gy + 4, u, { t, walk: cx / (4 * 1.3 * u), stride: 1.3, lean: .26, armF: [.55 + .5 * Math.sin(t * 8.6), 1.0], armB: [-.6, -.2], windA: .7 });
  for (let i = 0; i < 2; i++) { const x = ((i * 2300 + 900 - cx * 1.75) % 4600 + 4600) % 4600 - 800; ctx.fillStyle = 'rgba(74,38,40,.9)'; ctx.beginPath(); ctx.moveTo(x - 60, H + 10); ctx.quadraticCurveTo(x - 30, 500, x - 50, -10); ctx.lineTo(x + 50, -10); ctx.quadraticCurveTo(x + 36, 500, x + 70, H + 10); ctx.fill(); for (let k = 0; k < 5; k++) blob(ctx, x + (hash(i, 741 + k) - .5) * 520, 40 + hash(i, 751 + k) * 250, 260, 170, k % 2 ? '#ffb7cd' : '#ff86ad', .55); }
  TH.petals(ctx, { t, n: 150, a: .9, wind: -260, fall: 60, kinds: ['pink', 'pale', 'pink'], size: 17 });
};

// ---------------- 第31句 ----------------
// 固定机位的院门和桃树：四季在拍子上流转；鱼灯和她的圆灯一直并排挂着；最后一个春天，中间多了一盏很小的鱼灯
S.seasons = (ctx, s) => {
  const t = s.t, lt = s.lt, bs = [R('bar69.2'), R('bar69.4'), R('bar70.2'), R('bar70.3')], w = bs.map(b => smooth(b - .08, b + .26, t));
  const sp = 1 - w[0] + w[3], su = w[0] - w[1], au = w[1] - w[2], wi = w[2] - w[3], gx = 1180, gy = 900, u = 46;
  TH.sky(ctx, TH.SKY.day, 0, 880); glow(ctx, 300, 200, 900, '#fff6d0', .18 * (1 - wi));
  const G = TH.gate(ctx, { t, day: 1, gx, gy, bloom: sp, leaf: su + au * .75, leafCol: au > su ? '#d9903a' : null, fruit: su, snow: wi, sway: .8 });
  TH.tint(ctx, '#ffb070', .3 * au, 'soft-light'); TH.tint(ctx, '#dfe8ff', .4 * wi, 'soft-light'); TH.tint(ctx, '#fff3a0', .16 * su, 'soft-light');
  // 两盏灯并排挂在墙檐下
  const lx = gx - 330, ly = G.wallTop + 96, sway = Math.sin(t * 1.6) * .07;
  ctx.strokeStyle = '#3a2a24'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(lx, G.wallTop + 4); ctx.lineTo(lx, ly - 30); ctx.moveTo(lx - 150, G.wallTop + 4); ctx.lineTo(lx - 150, ly - 34); ctx.stroke();
  TH.fish(ctx, lx, ly, .34, { t, pink: 1, lit: .2, wag: .4, ang: sway, glowA: .4 }); TH.lanRound(ctx, lx - 150 + sway * 30, ly, 30, { col: '#ff86ad', a: .8, t, seed: 3, glowR: 2.6 });
  if (w[3] > .02) { ctx.globalAlpha = w[3]; ctx.beginPath(); ctx.moveTo(lx - 76, G.wallTop + 4); ctx.lineTo(lx - 76, ly + 6); ctx.stroke(); TH.fish(ctx, lx - 76, ly + 26, .17 * ease.outBack(w[3], 1.6), { t, pink: .5, lit: .7, wag: .8, ang: -sway, glowA: .6 }); ctx.globalAlpha = 1; }
  // 两个人：每一季在不同的地方
  // 背景仍连续换季；人物只画当前占比最大的那一季，避免多组半透明重影。
  const weights = [1 - w[0], su, au, wi, w[3]], season = weights.indexOf(Math.max(...weights));
  const fig = (n, f) => { if (n === season) f(); };
  fig(0, () => { TH.he(ctx, gx + 250, gy + 4, u, { t, armF: [.9, .4] }); TH.she(ctx, gx + 352, gy + 4, u, { t, dir: -1, wind: .3, armF: [.8, .3] }); });
  fig(1, () => { TH.she(ctx, 300, gy + 4, u, { t, dir: 1, kneel: 1, wind: .2, armF: [1.2, 1.0] }); const A = TH.he(ctx, 430, gy + 4, u, { t, dir: -1, armF: [2.5, .1], head: -.3 }); ctx.fillStyle = '#ff9a7a'; ctx.beginPath(); ctx.arc(A.hand[0], A.hand[1] - 8, 9, 0, TAU); ctx.fill(); });
  fig(2, () => { const A = TH.he(ctx, gx + 300, gy + 4, u, { t, dir: -1, lean: .12, armF: [.7 + .2 * Math.sin(t * 6), .4], armB: [.4, .5] }); ctx.strokeStyle = '#4a3020'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(A.hand[0] + 16, A.hand[1] - 70); ctx.lineTo(A.hand[0] - 40, gy + 2); ctx.stroke(); ctx.fillStyle = '#8a6a3a'; ctx.beginPath(); ctx.moveTo(A.hand[0] - 30, gy - 30); ctx.lineTo(A.hand[0] - 74, gy + 6); ctx.lineTo(A.hand[0] - 20, gy + 6); ctx.fill(); TH.she(ctx, gx - 20, gy + 2, u, { t, dir: 1, wind: .5, armF: [.5, .3] }); });
  fig(3, () => { const A = TH.he(ctx, 520, gy + 4, u, { t, armF: [1.5, 1.3] }); TH.she(ctx, 602, gy + 4, u, { t, dir: -1, wind: .2 }); ctx.strokeStyle = '#3a2420'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(A.hand[0], A.hand[1] + 6); ctx.lineTo(A.hand[0] + 16, gy - 420); ctx.stroke(); ctx.fillStyle = '#c8433a'; ctx.beginPath(); ctx.moveTo(A.hand[0] - 130, gy - 400); ctx.quadraticCurveTo(A.hand[0] + 16, gy - 500, A.hand[0] + 162, gy - 400); ctx.quadraticCurveTo(A.hand[0] + 16, gy - 428, A.hand[0] - 130, gy - 400); ctx.fill(); });
  fig(4, () => { TH.he(ctx, gx - 520, gy + 4, u, { t, dir: 1, armF: [1.5, .6], head: -.25 }); TH.she(ctx, gx - 610, gy + 4, u, { t, dir: 1, wind: .3, armF: [.9, .9], head: -.2 }); });
  if (sp > .02) TH.petals(ctx, { t, n: 110, a: .9 * sp, wind: 50, fall: 70 });
  if (au > .02) TH.petals(ctx, { t, n: 70, a: au, wind: 120, fall: 110, kinds: ['gold', 'red', 'gold'], seed: 8, size: 17 });
  if (wi > .02) TH.snow(ctx, t * 2.2, wi, 170);
};

// ---------------- 尾声 ----------------
// 背影坐着的人。who: 0 他, 1 她
const backSit = (ctx, x, y, u, who, t) => {
  const c1 = who ? '#cfc8dc' : '#1c3440', c2 = who ? '#8f88b4' : '#0e1c24', hw = who ? 1.5 : 1.3, top = y - 2.75 * u, hy = top - .6 * u, hair = '#0c0a12', sh = who ? .43 : .54;
  const b = new Path2D(); b.moveTo(x - sh * u, top + .22 * u); b.quadraticCurveTo(x, top - .14 * u, x + sh * u, top + .22 * u); b.bezierCurveTo(x + .72 * u, y - 1.5 * u, x + hw * u, y - .8 * u, x + (hw + .25) * u, y); b.quadraticCurveTo(x, y + .10 * u, x - (hw + .25) * u, y); b.bezierCurveTo(x - hw * u, y - .8 * u, x - .72 * u, y - 1.5 * u, x - sh * u, top + .22 * u); b.closePath();
  const h = new Path2D(); h.moveTo(x - .31 * u, hy + .18 * u); h.bezierCurveTo(x - .48 * u, hy - .10 * u, x - .32 * u, hy - .49 * u, x + .02 * u, hy - .46 * u); h.bezierCurveTo(x + .40 * u, hy - .47 * u, x + .46 * u, hy - .04 * u, x + .27 * u, hy + .23 * u); h.quadraticCurveTo(x + .04 * u, hy + .38 * u, x - .31 * u, hy + .18 * u); h.closePath();
  const bun = new Path2D(); bun.ellipse(x - .035 * u, hy - (who ? .62 : .55) * u, (who ? .20 : .145) * u, (who ? .29 : .20) * u, -.12, 0, TAU);
  ctx.save(); ctx.translate(-2.5 * (who ? 1 : -1), -1.5); ctx.fillStyle = rgba('#ffd9a0', .7); for (const p of [b, h, bun]) ctx.fill(p); ctx.restore();
  ctx.fillStyle = TH.grad(ctx, 0, top, 0, y, [[0, c1], [1, c2]]); ctx.fill(b);
  ctx.fillStyle = who ? '#f283a8' : P.red; const belt = new Path2D(); belt.moveTo(x - .65 * u, y - 1.44 * u); belt.quadraticCurveTo(x, y - 1.32 * u, x + .65 * u, y - 1.44 * u); belt.lineTo(x + .69 * u, y - 1.23 * u); belt.quadraticCurveTo(x, y - 1.12 * u, x - .69 * u, y - 1.23 * u); belt.closePath(); ctx.fill(belt);
  const neck = new Path2D(); neck.moveTo(x - .11 * u, top - .27 * u); neck.lineTo(x + .11 * u, top - .27 * u); neck.lineTo(x + .13 * u, top + .14 * u); neck.lineTo(x - .13 * u, top + .14 * u); neck.closePath(); ctx.fillStyle = who ? '#e6d6cc' : '#b98f70'; ctx.fill(neck);
  ctx.fillStyle = hair;
  if (who) { const tail = new Path2D(); tail.moveTo(x - .28 * u, hy + .04 * u); tail.bezierCurveTo(x - .42 * u, top + .48 * u, x - .30 * u, y - 1.50 * u, x + .02 * u, y - 1.03 * u); tail.quadraticCurveTo(x + .36 * u, y - 1.50 * u, x + .25 * u, hy + .04 * u); tail.closePath(); ctx.fill(tail); }
  ctx.fill(h); ctx.fill(bun);
  if (who) { const pin = new Path2D(); pin.moveTo(x - .40 * u, hy - .66 * u); pin.lineTo(x + .40 * u, hy - .53 * u); pin.lineTo(x + .40 * u, hy - .49 * u); pin.lineTo(x - .40 * u, hy - .62 * u); pin.closePath(); ctx.fillStyle = P.gold; ctx.fill(pin);
    TH.ribbon(ctx, x + .17 * u, hy - .48 * u, 2.6 * u, .5, t, { w: .115 * u, amp: .26, speed: 1.3, col: '#f283a8' }); TH.ribbon(ctx, x + .17 * u, hy - .44 * u, 2.1 * u, .9, t, { w: .095 * u, amp: .28, speed: 1.4, col: '#ffb3c8', ph: 2 }); }
  else { ctx.fillStyle = P.red; const band = new Path2D(); band.rect(x - .19 * u, hy - .43 * u, .38 * u, .075 * u); ctx.fill(band); TH.ribbon(ctx, x - .10 * u, hy - .41 * u, 1.0 * u, 2.3, t, { w: .09 * u, amp: .22, speed: 1.35, col: P.red, ph: 1 }); }
};
// 黄昏桃树下：一张矮几、一壶茶、两只冒热气的杯子；两人并肩看月亮升起（不如吃茶去）
S.tea = (ctx, s) => {
  const t = s.t, lt = s.lt, k = clamp(lt / s.dur), z = lerp(1.24, 1, .55 * k + .45 * ease.inOut2(k)), mr = .5 * k + .5 * ease.out2(k), gy = 900, u = 60;
  ctx.save(); ctx.translate(960, 800); ctx.scale(z, z); ctx.translate(-960, -800);
  TH.sky(ctx, TH.SKY.dusk); TH.stars(ctx, .55 * smooth(.25, 1, k), t);
  TH.moon(ctx, 960, 650 - mr * 300, 132, { halo: '#ffd9a0' });
  // 山那边，新一年的孔明灯一盏盏升起来；一尾红鲤从月亮前面游过去
  const t72 = R('bar72'), t74 = R('bar74'), kq = t - t74;
  for (let i = 0; i < 32; i++) { const h1 = hash(i, 771), h2 = hash(i, 772), age = t - t72 - h1 * 9.5; if (age < 0) continue; TH.lanSky(ctx, 150 + hash(i, 773) * 1640 + Math.sin(age * .5 + i) * 18 + age * 8, 742 - age * (30 + 30 * h2), 9 + 15 * h2, { t, seed: i, a: smooth(0, 1.2, age) * .9 }); }
  if (kq > -1.6 && kq < 5) TH.koi(ctx, (tt) => { const q = tt - t74 + 1.6; return [520 + q * 165, 470 - 150 * Math.sin(clamp(q / 6.2) * Math.PI) + Math.sin(q * 2.1) * 10]; }, t, { len: 230, w: 26, wake: 26, wakeLife: 1.4, glowA: .7, a: smooth(-1.6, -.9, kq) * (1 - smooth(4, 5, kq)) });
  ctx.drawImage(TH._mount(), -340, 480, 2600, 300);
  ctx.fillStyle = TH.grad(ctx, 0, 730, 0, 840, [[0, '#8a5a86'], [1, '#3a2c5c']]); ctx.fillRect(-200, 740, W + 400, 110);
  for (let i = 0; i < 40; i++) { const h1 = hash(i, 761), yy = 746 + hash(i, 762) * 90, a = Math.max(0, Math.sin(t * (1 + 2 * h1) + i * 2.1)); ctx.fillStyle = rgba('#ffe9c0', a * .5 * mr); ctx.fillRect(960 + (h1 - .5) * (120 + (yy - 740) * 5) - 20, yy, 40 * (.4 + h1), 2); }
  ctx.fillStyle = TH.grad(ctx, 0, 835, 0, H, [[0, '#2a2246'], [1, '#120e26']]); ctx.beginPath(); ctx.moveTo(-200, H + 200); ctx.lineTo(-200, 850); ctx.quadraticCurveTo(960, 812, W + 200, 850); ctx.lineTo(W + 200, H + 200); ctx.fill();
  TH.drawTree(ctx, TH.tree(93, { depth: 7, trunk: 250, w: 40, spread: .75, lean: .2 }), 210, gy + 30, 1.5, { t, sway: .6, col: '#150e1c', bloom: 1, kind: 'night', glow: P.pink, glowA: .05, rim: rgba('#ffd9a0', .4) });
  // 矮几、茶壶、两只杯
  ctx.fillStyle = '#1a1220'; ctx.fillRect(820, gy - 96, 280, 16); ctx.fillRect(838, gy - 82, 14, 74); ctx.fillRect(1068, gy - 82, 14, 74); ctx.fillStyle = rgba('#ffd9a0', .5); ctx.fillRect(820, gy - 96, 280, 3);
  ctx.fillStyle = '#241828'; ctx.beginPath(); ctx.ellipse(960, gy - 128, 40, 32, 0, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.arc(960, gy - 164, 7, 0, TAU); ctx.fill(); ctx.strokeStyle = '#241828'; ctx.lineWidth = 8; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(996, gy - 132); ctx.quadraticCurveTo(1022, gy - 138, 1028, gy - 158); ctx.stroke(); ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(916, gy - 130, 20, 1.2, 5.1); ctx.stroke();
  for (const cxp of [868, 1052]) { ctx.fillStyle = '#e6dccc'; ctx.beginPath(); ctx.moveTo(cxp - 15, gy - 118); ctx.lineTo(cxp + 15, gy - 118); ctx.lineTo(cxp + 10, gy - 97); ctx.lineTo(cxp - 10, gy - 97); ctx.fill(); }
  ctx.save(); ctx.lineCap = 'round';
  for (const [x0, y0] of [[868, gy - 122], [1052, gy - 122], [1030, gy - 164]]) for (let j = 0; j < 2; j++) { ctx.beginPath(); for (let q = 0; q <= 14; q++) { const yy = y0 - q * 11, xx = x0 + j * 8 - 4 + Math.sin(q * .55 + t * 1.6 + j * 2 + x0) * (3 + q * 1.1); if (q) ctx.lineTo(xx, yy); else ctx.moveTo(xx, yy); } ctx.strokeStyle = rgba('#fff6e8', .2); ctx.lineWidth = 5; ctx.stroke(); }
  ctx.restore();
  // 两盏灯搁在身边
  TH.fish(ctx, 560, gy - 44, .36, { t, pink: 1, lit: .9, wag: .2, glowA: .7 }); TH.lanRound(ctx, 1370, gy - 40, 32, { col: '#ff86ad', a: 1, t, seed: 3, noTassel: true, glowR: 3.2 });
  backSit(ctx, 730, gy + 8, u, 0, t); backSit(ctx, 1190, gy + 8, u, 1, t);
  ctx.restore();
  TH.petals(ctx, { t, n: 46, a: .8, wind: 26, fall: 34, kinds: ['pink', 'glow'] });
};
// 拉远回到小城：满城桃花；bar77 起灯一盏盏灭，没有灯的地方才看得见银河——天上一条鲤鱼星座
const KST = [[560, 120], [500, 70], [400, 50], [280, 60], [170, 90], [90, 120], [20, 56], [44, 120], [20, 184], [170, 150], [280, 180], [400, 190], [500, 170], [488, 112], [330, 54], [296, 6], [246, 58]];
const KLN = [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7], [7, 8], [8, 5], [5, 9], [9, 10], [10, 11], [11, 12], [12, 0], [14, 15], [15, 16]];
S.end = (ctx, s) => {
  const t = s.t, lt = s.lt, t77 = R('bar77'), off = seg(t, t77, t77 + 5.6), con = smooth(.25, .9, off);
  TH.town(ctx, { t, cx: 230 - lt * 9, bloom: 1, onX: lerp(2500, -500, ease.inOut2(off)), stars: .85, milky: .75 * smooth(.15, 1, off), moonX: 1560, moonY: 170, moonR: 70, haze: 1 - off * .85,
    onBridge: (c, bx, by) => { glow(c, bx - 20, by - 78, 60, P.hot, .8); glow(c, bx + 16, by - 78, 46, P.pink, .8); TH.he(c, bx - 30, by - 44, 8, { t, sil: true, rim: rgba(P.hot, .9), rimD: [1, -1] }); TH.she(c, bx + 26, by - 44, 8, { t, dir: -1, sil: true, rim: rgba(P.pink, .9), rimD: [-1, -1] }); TH.fish(c, bx - 16, by - 78, .1, { t, wag: .5 }); } });
  const ox = 640, oy = 96, sc = 1.0;
  if (con > .01) { ctx.save(); ctx.strokeStyle = rgba('#cfe0ff', .34 * con); ctx.lineWidth = 1.6; ctx.beginPath(); KLN.forEach(([a, b], i) => { const k = clamp(con * KLN.length - i); if (k <= 0) return; ctx.moveTo(ox + KST[a][0] * sc, oy + KST[a][1] * sc); ctx.lineTo(ox + lerp(KST[a][0], KST[b][0], k) * sc, oy + lerp(KST[a][1], KST[b][1], k) * sc); }); ctx.stroke(); ctx.restore();
    KST.forEach((p, i) => { const tw = .7 + .3 * Math.sin(t * 3 + i * 1.9); glow(ctx, ox + p[0] * sc, oy + p[1] * sc, i === 13 ? 16 : 11, i === 13 ? P.hot : '#ffffff', con * tw); glow(ctx, ox + p[0] * sc, oy + p[1] * sc, 34, '#bcd0ff', .25 * con * tw); }); }
  TH.petals(ctx, { t, n: 70, a: .7 * (1 - off * .6), wind: 36, fall: 40, kinds: ['pink', 'glow'] });
  const ta = smooth(.6, 2.2, lt) * (1 - smooth(s.t1 - 4.4, s.t1 - 2.4, t));
  TH.vtext(ctx, '有桃花', 330, 110, 170, { reveal: (lt - .6) / 1.6, a: ta }); TH.seal(ctx, '许嵩', 212, 470, 36, ta * smooth(2.2, 2.8, lt));
  TH.vtext(ctx, '词曲唱·许嵩', 150, 250, 30, { font: 'LXGWWenKai', a: ta * smooth(2.6, 3.4, lt) * .85, lead: 1.2 }); TH.vtext(ctx, '画面·代码绘制', 106, 250, 30, { font: 'LXGWWenKai', a: ta * smooth(3.0, 3.8, lt) * .85, lead: 1.2 });
  TH.fadeBlack(ctx, smooth(s.t1 - 3.2, s.t1 - .35, t), '#02030a');
};

// 歌词
Object.assign(TH.LY, {
  28: { x: 76, y: 506, px: 100, horiz: true, hook: true, hpx: 132, rowGap: 1.1, get cols() { return MV.M.splitLine(28, [3, 5]); }, tone: 'day' },
  29: { x: 450, y: 44, px: 100, horiz: true, hook: true, hpx: 128, rowGap: 1.12, get cols() { return MV.M.splitLine(29, [3]); }, tone: 'day' },
  30: { x: 1800, y: 56, px: 100, hook: true, hpx: 146, get cols() { return MV.M.splitLine(30, [3, 6]); }, tone: 'day', stagger: 46 },
  31: { x: 1795, y: 70, px: 112, get cols() { return MV.M.splitLine(31, [5]); }, tone: 'day', hold: 1.2 },
});
})();
