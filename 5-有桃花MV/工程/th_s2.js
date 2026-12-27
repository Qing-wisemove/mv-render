/* 有桃花 · 镜头二：第一遍副歌（鱼灯跃起 → 她的困惑 → 给出所有的鳞 → 星图长成桃枝 → 星轨） */
(() => { 'use strict';
const M = MV.M, W = 1920, H = 1080, TAU = Math.PI * 2, TH = window.TH, P = TH.P, S = TH.shots, R = TH.R, seg = TH.seg;
const { clamp, lerp, smooth, hash, ease } = M, { glow, blob, rgba, mix } = TH;

// 单独画一片花瓣 / 一朵花
const petalAt = TH.petalAt = (ctx, kind, x, y, s, rot, a = 1, fy = 1) => { if (a <= .01) return; const pa = ctx.globalAlpha, cs = Math.cos(rot), sn = Math.sin(rot); ctx.globalAlpha = pa * a; ctx.save(); ctx.transform(cs * s / 32, sn * s / 32, -sn * s * fy / 32, cs * s * fy / 32, x, y); ctx.drawImage(TH.petalSpr(kind), -32, -32); ctx.restore(); ctx.globalAlpha = pa; };
const flowerAt = TH.flowerAt = (ctx, kind, v, x, y, s, a = 1) => { if (s <= .5 || a <= .01) return; const pa = ctx.globalAlpha; ctx.globalAlpha = pa * a; ctx.drawImage(TH.flowerSpr(kind, v), x - s / 2, y - s / 2, s, s); ctx.globalAlpha = pa; };
// 夜里远处的花影和灯影
const farBlossom = (ctx, t, y0, a = 1) => { for (let i = 0; i < 18; i++) blob(ctx, hash(i, 901) * (W + 300) - 150, y0 + hash(i, 902) * 130, 150 + 110 * hash(i, 903), 90 + 60 * hash(i, 904), i % 3 ? '#ff7fa8' : '#ffb561', a * (.12 + .1 * hash(i, 905)) * (.85 + .15 * Math.sin(t * 1.3 + i))); };

// ---------------- 第28句 ----------------
// 鱼灯从他举起的手里冲上夜空；bar29 那一拍活成一条巨大的光之锦鲤游过全城，满城灯树开成桃花
S.leap = (ctx, s) => {
  const t = s.t, lt = s.lt, t29 = R('bar29'), q = t - t29, bl = smooth(0, 1.3, q);
  const kp = (tt) => { const qq = tt - t29; if (qq < 0) return [700 + qq * 30, 144 - qq * 430]; const th = 1.385 + qq * 1.22; return [800 - 540 * Math.cos(th), 340 - 200 * Math.sin(th)]; };
  TH.town(ctx, { t, cx: 60 + lt * 10, bloom: bl, moonX: 1160, moonY: 140, moonR: 64, wind: bl * .6,
    onBridge: (c, bx, by) => { TH.he(c, bx - 64, by - 42, 9, { t, sil: true, armF: [2.85, .1], armB: [2.7, .1], head: -.4, rim: rgba(P.hot, .9), rimD: [1, -1] }); TH.she(c, bx + 78, by - 40, 9, { t, dir: -1, head: -.4, wind: .5, rim: rgba('#e6eeff', .9), rimD: [-1, -1] }); } });
  TH.fadeBlack(ctx, .42 * (1 - smooth(-.12, 0, q)), '#03040e');
  const p = kp(t);
  if (q < 0) {   // 还是一盏纸灯：头朝上，拖着火星
    for (let i = 0; i < 26; i++) { const k = i / 26, pp = kp(t - k * .5); glow(ctx, pp[0] + Math.sin(i * 2.3 + t * 9) * 8 * k, pp[1], 26 * (1 - k) + 5, i % 2 ? P.gold : P.hot, (1 - k) * .7); }
    TH.fish(ctx, p[0], p[1], .5 + .25 * seg(t, s.t0, t29), { t, ang: -Math.PI / 2, wag: 2.4, w: 12, glowA: 1.3 });
  } else {
    glow(ctx, 700, 144, 500 + 900 * (1 - Math.exp(-q * 4)), P.pink, .5 * Math.exp(-q * 2.2)); glow(ctx, 700, 144, 380, P.flame, .9 * Math.exp(-q * 5));
    TH.firework(ctx, 1270, 250, 210, t29 + .6, t, { seed: 21 }); TH.firework(ctx, 400, 300, 170, t29 + 1.36, t, { seed: 22, col: P.gold, col2: P.pink }); TH.firework(ctx, 1560, 430, 150, t29 + 2.1, t, { seed: 23 });
    glow(ctx, p[0], p[1], 700, P.hot, .2);
    TH.koi(ctx, kp, t, { len: 940 * ease.outBack(clamp(q / .5), 1.3), w: 118, a: clamp(q / .12), wake: 150, wakeLife: 2.2, tail: .8 });
    TH.burst(ctx, { x: 700, y: 144, t0: t29, t, n: 300, speed: 1400, life: 4.2, size: 15, grav: 60, wind: 50 });
    TH.petals(ctx, { t, n: 150, a: bl * .9, wind: 70, fall: 60, kinds: ['pink', 'pale', 'glow'] });
  }
};
// 心中还有点困惑：近景，她在流转的光下半举着袖子挡光，退了一步；花瓣绕着她慢慢转
S.puzzled = (ctx, s) => {
  const t = s.t, lt = s.lt, back = smooth(.15, 1.3, lt), sx = 790 + back * 64;
  TH.sky(ctx, TH.SKY.festival); TH.stars(ctx, .8, t); farBlossom(ctx, t, 590, 1.3); TH.bokeh(ctx, t, 12, 77, .8, 14);
  const kp = (tt) => [-640 + (tt - s.t0 + 1.7) * 700, 84 + Math.sin(tt * 1.3) * 26], K = TH.koi(ctx, kp, t, { len: 1500, w: 185, wake: 90, wakeGrav: 90 });
  glow(ctx, K.head[0] - 420, 520, 900, P.hot, .22);
  const deck = TH.bridge(ctx, { x0: -700, x1: 2700, base: 1015, rise: 100, col: '#070a20', rim: rgba(P.hot, .5) }), sy = deck(sx) + 6, u = 80;
  const orb = (front) => { for (let i = 0; i < 28; i++) { const a = t * .75 + i * TAU / 28, sn = Math.sin(a); if ((sn > 0) !== front) continue; const r = 200 + 70 * Math.sin(i * 3.1); petalAt(ctx, i % 3 ? 'pink' : 'glow', sx + Math.cos(a) * r, sy - 330 + sn * r * .32 + (i % 5 - 2) * 46, 15 + 9 * (sn + 1), a * 2 + i, .55 + .45 * (sn + 1) / 2, .4 + .6 * Math.abs(Math.cos(a * 1.7 + i))); } };
  orb(false);
  TH.she(ctx, sx, sy, u, { t, dir: -1, lean: -.04 - .09 * back, head: -.28, armF: [1.85 + .1 * Math.sin(t * 2.2), .95], armB: [-.25 - .2 * back, .2], wind: .55, rim: rgba('#ffc9a8', .95), rimD: [-3, -2], aura: .1, auraCol: P.hot });
  orb(true);
  TH.petals(ctx, { t, n: 60, a: .8, wind: 80, fall: 50, kinds: ['pink', 'pale', 'glow'] });
};

// ---------------- 第29句 ----------------
// 锦鲤占满画面，鳞一片一片离开身子落向她；唱到「所有」只剩灯骨和一苗火
S.scales = (ctx, s) => {
  const t = s.t, lt = s.lt, tA = R('line12@我乐意'), tB = R('line12@所有'), k = seg(t, tA, tB + .45);
  TH.sky(ctx, TH.SKY.night); TH.milky(ctx, .4, 0, -40); TH.stars(ctx, .9, t); glow(ctx, 960, 1120, 1300, '#ff8a4a', .28); farBlossom(ctx, t, 840, 1);
  const deck = TH.bridge(ctx, { x0: -1200, x1: 3200, base: 1048, rise: 52, col: '#060920', rim: rgba('#ffb561', .35) });
  const kp = (tt) => [1140 + (tt - t) * 430 + Math.sin(t * .45) * 26, 395 + 68 * Math.sin(tt * 1.5) + 18 * Math.sin(t * .7)];
  const K = TH.koi(ctx, kp, t, { len: 1060, w: 142, scales: 1 - k, bare: smooth(.3, 1, k), body: lerp(1, .22, smooth(.25, 1, k)), wake: 70, glowA: lerp(1, .55, k) });
  const fl = .85 + .15 * Math.sin(t * 11) * Math.sin(t * 6.3); glow(ctx, K.sp[5][0], K.sp[5][1], 150 * (.6 + .7 * k), P.warm, .55 * k * fl); glow(ctx, K.sp[5][0], K.sp[5][1], 52, P.flame, k * fl);
  const sx = 1320, sy = deck(sx) + 5;
  // 鳞：一片接一片，落到她脚边成一地的光
  const NS = 40;
  for (let i = 0; i < NS; i++) {
    const h1 = hash(i, 931), h2 = hash(i, 932), h3 = hash(i, 933), ti = tA + (i / NS) * (tB - tA + .35), kk = clamp((t - ti) / (2.1 + .8 * h3)); if (t < ti) continue;
    const ki = 3 + Math.floor(h1 * 21), ox = K.sp[ki][0] + K.nr[ki][0] * K.prof(ki / K.N) * (h2 - .5) * 1.5, oy = K.sp[ki][1] + K.nr[ki][1] * K.prof(ki / K.N) * (h2 - .5) * 1.5;
    const gx = sx + (h2 - .5) * 620 + (h2 > .5 ? 40 : -40), gy = deck(gx) - 4 - h3 * 10, e = ease.inOut2(kk), x = lerp(ox, gx, e) + Math.sin(kk * 7 + i) * 40 * (1 - kk) * kk * 3, y = lerp(oy, gy, e * e);
    glow(ctx, x, y, 34 - 12 * kk, P.hot, .7 * (kk < 1 ? 1 : .6 + .4 * Math.sin(t * 3 + i))); petalAt(ctx, 'red', x, y, 17 - 5 * kk, kk < 1 ? t * 3 + i : h1 * 6, 1, kk < 1 ? .4 + .6 * Math.abs(Math.cos(t * 4 + i)) : .45);
  }
  TH.she(ctx, sx, sy, 31, { t, dir: -1, head: -.5, armF: [.5 + .9 * smooth(0, .5, k), .35], armB: [-.1, .15], wind: .4, rim: rgba('#ffd0b0', .9), aura: .1 + .1 * k, auraCol: P.hot });
  TH.petals(ctx, { t, n: 40, a: .6, wind: 40, fall: 40 });
};

// ---------------- 第30句 ----------------
// 她把落下的光用金线连成规整的星图；「理性思索」时直线弯了、发芽，整张图长成一枝开花的桃枝
const CHN = [[560, 905], [760, 770], [930, 650], [1090, 510], [1230, 370], [1330, 225], [905, 865], [820, 485], [700, 365], [1275, 570], [1415, 650], [1085, 255], [1395, 445]];
const CHE = [[0, 1, 9], [1, 2, 8], [2, 3, 7], [3, 4, 6], [4, 5, 4.5], [1, 6, 4.5], [2, 7, 5.5], [7, 8, 4], [3, 9, 5], [9, 10, 3.6], [4, 11, 3.8], [9, 12, 3.4]];
S.charts = (ctx, s) => {
  const t = s.t, lt = s.lt, t33 = R('bar33'), tn = R('line13@脑细胞'), tr = R('line13@理性思索');
  const snap = seg(t, t33, tn + .2), bend = ease.inOut3(seg(t, tr, tr + 1.6)), bloom = seg(t, tr + .3, tr + 2.1);
  ctx.fillStyle = TH.grad(ctx, 0, 0, W, H, [[0, '#0b1236'], [.6, '#101a48'], [1, '#1a1c4e']]); ctx.fillRect(0, 0, W, H); TH.stars(ctx, .3, t);
  glow(ctx, 1000, 560, 900, mix('#3a5ad0', '#ff7fa8', bend), .2 + .12 * bend);
  const C0 = CHN[3], gold = mix('#ffd27a', '#ffe9ee', bend), ca = (1 - bend);
  ctx.save(); ctx.lineCap = 'round';
  // 圆、刻度、辅助线：规整的那一套
  if (snap > 0 && ca > .01) {
    ctx.strokeStyle = rgba('#ffd27a', .5 * ca); ctx.lineWidth = 2;
    [250, 430].forEach((r, j) => { const a = clamp(snap * 2 - j * .5); if (a <= 0) return; ctx.beginPath(); ctx.arc(C0[0], C0[1], r * (1 + bend * .2), -Math.PI / 2, -Math.PI / 2 + TAU * ease.out3(a)); ctx.stroke(); });
    const ta = clamp(snap * 2 - .8); ctx.lineWidth = 1.6; ctx.beginPath(); for (let i = 0; i < 72 * ta; i++) { const a = -Math.PI / 2 + i * TAU / 72 + t * .1, r0 = 430, r1 = i % 6 ? 444 : 462; ctx.moveTo(C0[0] + Math.cos(a) * r0, C0[1] + Math.sin(a) * r0); ctx.lineTo(C0[0] + Math.cos(a) * r1, C0[1] + Math.sin(a) * r1); } ctx.stroke();
    ctx.strokeStyle = rgba('#ffd27a', .22 * ca); ctx.lineWidth = 1.3; const la = ease.out3(clamp(snap * 2.4));
    for (const [a, b] of [[0, 5], [8, 10], [6, 11]]) { const A = CHN[a], B = CHN[b], dx = B[0] - A[0], dy = B[1] - A[1]; ctx.beginPath(); ctx.moveTo(A[0] - dx * .6 * la, A[1] - dy * .6 * la); ctx.lineTo(B[0] + dx * .6 * la, B[1] + dy * .6 * la); ctx.stroke(); }
    ctx.strokeStyle = rgba('#ffd27a', .6 * ca); ctx.lineWidth = 1.6; CHN.forEach((n, i) => { const a = clamp(snap * 14 - i); if (a <= 0) return; ctx.beginPath(); ctx.arc(n[0], n[1], 24 * ease.outBack(a), 0, TAU); ctx.stroke(); });
  }
  // 连线：直的时候是星图，弯了以后是枝条
  const pt = (e, u, bd) => { const A = CHN[e[0]], B = CHN[e[1]], dx = B[0] - A[0], dy = B[1] - A[1], sg = (e[0] + e[1]) % 2 ? 1 : -1, cx = (A[0] + B[0]) / 2 - dy * .2 * bd * sg, cy = (A[1] + B[1]) / 2 + dx * .2 * bd * sg; return [(1 - u) * (1 - u) * A[0] + 2 * u * (1 - u) * cx + u * u * B[0], (1 - u) * (1 - u) * A[1] + 2 * u * (1 - u) * cy + u * u * B[1]]; };
  CHE.forEach((e, j) => { const pr = ease.out3(clamp(snap * 13 - j)); if (pr <= 0) return; ctx.strokeStyle = mix(gold, '#5a2a30', bend * .55); ctx.lineWidth = lerp(2.6, e[2] * 2.1, bend); ctx.beginPath(); for (let q = 0; q <= 12; q++) { const p2 = pt(e, q / 12 * pr, bend); if (q) ctx.lineTo(p2[0], p2[1]); else ctx.moveTo(p2[0], p2[1]); } ctx.stroke();
    if (bend > .02) { ctx.strokeStyle = rgba('#ffe3ec', .55 * bend); ctx.lineWidth = Math.max(1.2, e[2] * .5); ctx.beginPath(); for (let q = 0; q <= 12; q++) { const p2 = pt(e, q / 12, bend); if (q) ctx.lineTo(p2[0] - 2, p2[1] - 3); else ctx.moveTo(p2[0] - 2, p2[1] - 3); } ctx.stroke(); } });
  ctx.restore();
  // 落在格子外的花瓣（越来越多）
  for (let i = 0; i < 16; i++) { const ti = s.t0 + .4 + i * .3, a = smooth(ti, ti + .5, t); if (a <= 0) continue; const x = 500 + hash(i, 951) * 940, y = 150 + hash(i, 952) * 780; glow(ctx, x, y, 40, P.pink, .3 * a); petalAt(ctx, 'pink', x, y - (1 - a) * 90, 20, hash(i, 953) * 6 + Math.sin(t * 1.5 + i) * .2, a, .6); }
  // 光点 → 花
  CHN.forEach((n, i) => { const a = clamp(snap * 14 - i + 1), tw = .75 + .25 * Math.sin(t * 4 + i * 1.7); glow(ctx, n[0], n[1], 46 + 30 * bloom, mix(P.hot, P.pink, bend), .75 * tw); glow(ctx, n[0], n[1], 13, P.flame, (1 - bloom * .7)); if (i) flowerAt(ctx, i % 2 ? 'pink' : 'pale', i, n[0], n[1], 84 * ease.outBack(clamp(bloom * 3.2 - i * .12), 1.8), 1); });
  CHE.forEach((e, j) => { for (const u of [.36, .7]) { const p2 = pt(e, u, bend), sg = (j + (u > .5 ? 1 : 0)) % 2 ? 1 : -1; flowerAt(ctx, j % 3 ? 'pink' : 'pale', j + 3, p2[0] + sg * 16, p2[1] - 12, 58 * ease.outBack(clamp(bloom * 3.2 - .5 - j * .1 - u * .4), 1.8), 1); } });
  // 她跪在光中间，手里一根金线
  const A = TH.she(ctx, 350, 995, 62, { t, dir: 1, kneel: 1, lean: .1 - .16 * bend, head: -.1 - .32 * bend, armF: [1.3 - .55 * bend, .15 + .7 * bend], armB: [.3, .5], wind: .3, rim: rgba(mix('#ffd27a', '#ffb3c8', bend), .9), rimD: [3, -1] });
  if (ca > .02 && snap > 0) { ctx.strokeStyle = rgba('#ffd27a', .8 * ca); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(A.hand[0], A.hand[1]); ctx.quadraticCurveTo((A.hand[0] + 560) / 2, 960, 560, 905); ctx.stroke(); }
  if (t >= t33) for (let i = 0; i < 30; i++) { const a = hash(i, 961) * TAU, d = 60 + 500 * hash(i, 962) * (1 - Math.exp(-(t - t33) * 3)); glow(ctx, C0[0] + Math.cos(a) * d, C0[1] + Math.sin(a) * d, 7, P.gold, Math.exp(-(t - t33) * 2.2)); }
  TH.burst(ctx, { x: 1050, y: 520, t0: tr + .9, t, n: 110, speed: 700, life: 3.2, size: 13 });
  TH.petals(ctx, { t, n: 30 + 60 * bloom, a: .5 + .4 * bloom, wind: 50, fall: 60 });
};

// ---------------- 第31句 ----------------
// 远景：桥上两个小小的人，中间一苗火；星星拖成同心圆的星轨，月亮划过落下；火没变，她转向了火
S.trails = (ctx, s) => {
  const t = s.t, lt = s.lt, tm = R('line14@没有看错'), tE = R('bar36'), rel = smooth(R('bar37'), R('bar38') - .5, t);
  const grow = ease.inOut2(seg(t, s.t0 - .2, tE)) * (1 - rel), px = 1180, py = 330, m = seg(t, s.t0 - 1.5, tE + 1.2);
  TH.sky(ctx, TH.SKY.night); TH.milky(ctx, .3 * (1 - grow), 0, 0);
  ctx.save(); ctx.lineCap = 'round';
  for (let i = 0; i < 430; i++) {
    const h1 = hash(i, 971), h2 = hash(i, 972), h3 = hash(i, 973), r = 26 + 1500 * h1 ** .75, a0 = h2 * TAU + t * .02, len = grow * TAU * .985 + .002 + .004 * h3;
    ctx.strokeStyle = rgba(['#ffffff', '#cfe0ff', '#ffe9c4', '#bcd0ff'][i % 4], (.22 + .6 * h3) * (.55 + .45 * (1 - grow))); ctx.lineWidth = .9 + 1.5 * h3 * h3;
    ctx.beginPath(); ctx.arc(px, py, r, a0, a0 + len); ctx.stroke();
    if (h3 > .7) glow(ctx, px + Math.cos(a0 + len) * r, py + Math.sin(a0 + len) * r, 7, '#ffffff', .8 * (.7 + .3 * Math.sin(t * 3 + i)));
  }
  ctx.restore();
  TH.moon(ctx, 260 + m * 1500, 170 + m * m * 800, 74, { a: 1 - smooth(.85, 1, m) });
  ctx.drawImage(TH._mount(), -300, 610);
  TH.reflect(ctx, 870, 210, t, { amp: 6, tintA0: .15, tintA1: .75 });
  const deck = TH.bridge(ctx, { x0: -260, x1: 2180, base: 890, rise: 170, col: '#04071a', rim: rgba('#9fb8ff', .45) }), u = 27, fy = deck(960) - 62;
  const turn = t >= tm;
  TH.he(ctx, 770, deck(770) + 4, u, { t, sil: true, armF: [.3, .3], head: -.1, rim: rgba(P.hot, .8) });
  const shx = 1150 - 125 * smooth(tm + .6, R('bar38') - 1.2, t);   // 她转过身，朝那苗火走过去
  TH.she(ctx, shx, deck(shx) + 4 - Math.abs(Math.sin((1150 - shx) * .06)) * 2, u, { t, dir: turn ? -1 : 1, head: turn ? .05 : -.5, armF: turn ? [.5, .3] : [.1, .15], wind: turn ? .3 : .6, rim: rgba('#e6eeff', .9), aura: .12 });
  TH.fish(ctx, 960, fy, .32, { t, paper: .1, scales: 0, wag: .15, glowA: 1.1 });
  glow(ctx, 968, fy, 150, P.hot, .35); glow(ctx, 968, fy, 26, P.flame, .9);
  TH.petals(ctx, { t, n: 26, a: .5, wind: 30, fall: 30, kinds: ['pink', 'glow'] });
  TH.fadeBlack(ctx, smooth(s.t1 - .8, s.t1 - .06, t), '#02030a');   // 一年过去：暗下去
};

// 歌词
Object.assign(TH.LY, {
  11: { x: 1790, y: 60, px: 106, hook: true, hpx: 156, get cols() { return MV.M.splitLine(11, [3, 5]); }, tone: 'warm', stagger: 50 },
  12: { x: 1790, y: 60, px: 106, hook: true, hpx: 156, get cols() { return MV.M.splitLine(12, [3, 5]); }, tone: 'warm', stagger: 50 },
  13: { x: 1790, y: 60, px: 100, hook: true, hpx: 156, get cols() { return MV.M.splitLine(13, [3, 6]); }, tone: 'night', stagger: 48 },
  14: { x: 330, y: 110, px: 124, get cols() { return MV.M.splitLine(14, [5]); }, tone: 'cold', hold: 2.2 },
});
})();
