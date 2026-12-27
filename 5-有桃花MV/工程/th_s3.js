/* 有桃花 · 镜头三：第二段主歌（一年以后：墙外的金灯 / 重糊鱼灯 / 门闩 / 舞龙冲散 / 龙身的空隙） */
(() => { 'use strict';
const M = MV.M, W = 1920, H = 1080, TAU = Math.PI * 2, TH = window.TH, P = TH.P, S = TH.shots, R = TH.R, seg = TH.seg;
const { clamp, lerp, smooth, hash, ease } = M, { glow, blob, rgba, mix } = TH, petalAt = TH.petalAt;

// 细雪
const snow = TH.snow = (ctx, t, a = 1, n = 120) => { for (let i = 0; i < n; i++) { const h1 = hash(i, 811), h2 = hash(i, 812), h3 = hash(i, 813), z = .5 + 1.5 * h3 * h3, y = ((h2 * 1200 + t * 60 * z) % 1200) - 60, x = ((h1 * 2100 + t * 22 * z + Math.sin(t * .8 + i) * 30) % 2100) - 90; glow(ctx, x, y, 3 + 5 * z, '#eef2ff', a * (.35 + .5 * h1)); } };

// 龙灯：pts 从头到尾一串密点。o: r 半径, a, dim 压暗（前景）, t
TH.dragon = (ctx, pts, t, o = {}) => {
  const r = o.r ?? 34, n = pts.length, dim = o.dim ?? 0, c1 = mix('#ffc24a', '#7a4410', dim), c0 = mix('#d8561c', '#4a1c0c', dim), c2 = mix('#fff3c4', '#b8742a', dim);
  const line = (w, col, dy = 0, from = 0) => { ctx.strokeStyle = col; ctx.lineWidth = w; ctx.beginPath(); for (let i = from; i < n; i++) { if (i === from) ctx.moveTo(pts[i][0], pts[i][1] + dy); else ctx.lineTo(pts[i][0], pts[i][1] + dy); } ctx.stroke(); };
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  if (!dim) for (let i = 0; i < n; i += 3) glow(ctx, pts[i][0], pts[i][1], r * 4.2, P.gold, .3 * (o.a ?? 1));
  // 尾：几缕火
  const te = pts[n - 1], td = Math.atan2(te[1] - pts[n - 3][1], te[0] - pts[n - 3][0]);
  for (let q = -2; q <= 2; q++) TH.ribbon(ctx, te[0], te[1], r * (4.5 - Math.abs(q)), td + q * .3, t, { w: r * .9, amp: .4, speed: 5, ph: q, col: q % 2 ? c0 : c1, leaf: 1, droop: 0 });
  // 背鳍
  ctx.fillStyle = c0; for (let i = 3; i < n - 2; i += 2) { const p = pts[i], d = Math.atan2(pts[i + 1][1] - p[1], pts[i + 1][0] - p[0]), nx = Math.sin(d), ny = -Math.cos(d), sg = ny < 0 ? 1 : -1; ctx.beginPath(); ctx.moveTo(p[0] - Math.cos(d) * r * .5, p[1] - Math.sin(d) * r * .5 + sg * ny * r * .8); ctx.lineTo(p[0] + Math.cos(d) * r * .3 + sg * nx * r * 1.7, p[1] + sg * ny * r * 1.7); ctx.lineTo(p[0] + Math.cos(d) * r * .6, p[1] + Math.sin(d) * r * .6 + sg * ny * r * .8); ctx.fill(); }
  line(r * 2, c0); line(r * 1.55, c1, -r * .08); line(r * .5, c2, r * .42);
  // 鳞、箍
  ctx.strokeStyle = rgba('#a03a10', .55); ctx.lineWidth = Math.max(1.5, r * .07);
  for (let i = 2; i < n - 1; i++) { const p = pts[i], d = Math.atan2(pts[i - 1][1] - p[1], pts[i - 1][0] - p[0]); for (const k of [-.38, .12]) { ctx.beginPath(); ctx.arc(p[0] - Math.sin(d) * r * k, p[1] + Math.cos(d) * r * k - r * .1, r * .42, d - 1.2, d + 1.2); ctx.stroke(); } }
  // 头
  const h = pts[0], hd = Math.atan2(h[1] - pts[2][1], h[0] - pts[2][0]);
  ctx.translate(h[0], h[1]); ctx.rotate(hd); if (Math.cos(hd) < 0) ctx.scale(1, -1);
  for (let q = 0; q < 4; q++) { ctx.save(); ctx.rotate(Math.PI); TH.ribbon(ctx, -r * .2, -r * (.9 - q * .5), r * 3.2, -.25 + q * .12, t, { w: r * .7, amp: .35, speed: 4.5, ph: q * 1.3, col: q % 2 ? '#e8432e' : c0, leaf: 1, droop: 0 }); ctx.restore(); }
  ctx.strokeStyle = c2; ctx.lineWidth = r * .22; for (const k of [0, 1]) { ctx.beginPath(); ctx.moveTo(r * (.2 + k * .5), -r * 1.1); ctx.quadraticCurveTo(r * (-.2 + k * .5), -r * 2.3, r * (-1.1 + k * .5), -r * 2.6); ctx.stroke(); }
  ctx.fillStyle = c0; ctx.beginPath(); ctx.moveTo(-r * 1.2, -r * 1.25); ctx.quadraticCurveTo(r * 1.2, -r * 1.7, r * 2.9, -r * .55); ctx.lineTo(r * 2.95, -r * .05); ctx.lineTo(r * 1.1, r * .1); ctx.lineTo(r * 2.7, r * .5); ctx.quadraticCurveTo(r * 1.4, r * 1.5, -r * 1.2, r * 1.25); ctx.closePath(); ctx.fill();
  ctx.fillStyle = c1; ctx.beginPath(); ctx.moveTo(-r * 1.0, -r * 1.0); ctx.quadraticCurveTo(r * 1.1, -r * 1.4, r * 2.6, -r * .5); ctx.lineTo(r * 1.0, -r * .1); ctx.lineTo(-r * 1.0, r * .2); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#fffdf4'; ctx.beginPath(); ctx.arc(r * .9, -r * .65, r * .34, 0, TAU); ctx.fill(); ctx.fillStyle = '#16090a'; ctx.beginPath(); ctx.arc(r * 1.0, -r * .65, r * .17, 0, TAU); ctx.fill();
  ctx.strokeStyle = '#e8432e'; ctx.lineWidth = r * .12; for (const k of [-1, 1]) { ctx.beginPath(); ctx.moveTo(r * 2.7, k * r * .3 - r * .1); ctx.quadraticCurveTo(r * 3.6, k * r * 1.3, r * 2.6 + Math.sin(t * 4 + k) * r * .3, k * r * 2.3); ctx.stroke(); }
  ctx.restore();
};

// ---------------- 第15句（一年以后） ----------------
// 院墙剖面把画面一分为二：墙外金灯成山、看热闹的人；墙内她一个人坐在光秃的桃树下，掌心一片红鳞
S.gifts = (ctx, s) => {
  const t = s.t, lt = s.lt, tn = R('line15@不懂你'), out = seg(t, tn, tn + 1.7), gy = 940, wx = 940;
  TH.sky(ctx, TH.SKY.cold); TH.stars(ctx, .75, t); TH.moon(ctx, 1560, 170, 56, { a: .9 });
  glow(ctx, 240, 820, 950, '#ff8a4a', .34 * (1 - out * .75));
  // 墙里：光秃的桃树，她
  ctx.save(); ctx.beginPath(); ctx.rect(-200, -200, W + 400, gy + 200); ctx.clip(); TH.drawTree(ctx, TH.tree(21, { depth: 7, trunk: 210, w: 30, spread: .66, lean: -.12 }), 1500, gy, 1.45, { t, sway: .5, col: '#070916', bloom: 0, rim: rgba('#9fb8ff', .5), snow: .5 }); ctx.restore();
  ctx.fillStyle = TH.grad(ctx, 0, gy, 0, H, [[0, '#222c58'], [1, '#0b1030']]); ctx.fillRect(0, gy, W, H - gy);
  ctx.fillStyle = rgba('#e6ecff', .1); ctx.beginPath(); ctx.ellipse(1420, gy + 30, 520, 26, 0, 0, TAU); ctx.fill();
  const A = TH.she(ctx, 1270, gy + 6, 52, { t, dir: -1, kneel: 1, head: .28, lean: .08, armF: [1.0, 1.0], armB: [.2, .4], wind: .2, rim: rgba(mix('#dfe8ff', '#ffb89a', out), .9), rimD: [-3, -1], aura: .08 + .12 * out, auraCol: P.hot });
  const hx = A.hand[0] - 6, hy = A.hand[1] - 12, pu = .8 + .2 * Math.sin(t * 3.2);
  glow(ctx, hx, hy, 60 + 190 * out, P.hot, (.5 + .3 * out) * pu); glow(ctx, hx, hy, 20 + 10 * out, P.flame, .9); petalAt(ctx, 'red', hx, hy, 15 + 5 * out, -.4, 1, .8);
  // 墙（剖面）
  ctx.fillStyle = TH.grad(ctx, wx - 56, 0, wx + 56, 0, [[0, '#33406e'], [.5, '#6a78a8'], [1, '#33406e']]); ctx.fillRect(wx - 56, 430, 112, gy - 430 + 6);
  ctx.fillStyle = 'rgba(8,12,38,.35)'; for (let k = 0; k < 9; k++) ctx.fillRect(wx - 56, 486 + k * 52, 112, 2);
  ctx.fillStyle = '#080c26'; ctx.beginPath(); ctx.moveTo(wx - 150, 452); ctx.quadraticCurveTo(wx - 60, 428, wx, 372); ctx.quadraticCurveTo(wx + 60, 428, wx + 150, 452); ctx.lineTo(wx + 132, 466); ctx.lineTo(wx - 132, 466); ctx.fill();
  for (let k = -5; k <= 5; k++) { ctx.beginPath(); ctx.arc(wx + k * 24, 466, 12, 0, Math.PI); ctx.fill(); }
  ctx.fillStyle = rgba('#eef2ff', .7); ctx.beginPath(); ctx.moveTo(wx - 132, 440); ctx.quadraticCurveTo(wx - 54, 416, wx, 366); ctx.quadraticCurveTo(wx + 54, 416, wx + 132, 440); ctx.quadraticCurveTo(wx, 410, wx - 132, 440); ctx.fill();
  // 墙外：指指点点的人，金灯堆成山
  [[470, 4, 1.55], [590, 1, 1.3], [352, 2, 1.7]].forEach(([x, kind, a], i) => TH.folk(ctx, x, gy + 4, 46, 300 + i, { t, dir: 1, kind, arm: a + Math.sin(t * 3 + i * 2) * .12, col: '#080a1c', rim: rgba(P.gold, .75 * (1 - out * .7) + .1), lan: null }));
  const heap = [[690, 0], [790, 0], [880, 0], [740, 1], [838, 1], [668, 1], [790, 2], [712, 2], [760, 3]];
  heap.forEach(([x, row], i) => { const td = tn + (heap.length - 1 - i) * .17, a = (1 - smooth(td, td + .3, t)) * (t > td - .5 && t < td ? .6 + .4 * Math.sin(t * 40 + i) : 1); TH.lanPalace(ctx, x, gy - 44 - row * 78, 44, { t, seed: i, a: .04 + .96 * a, col: TH.mixHex('#4a3c34', P.gold, a) }); });
  snow(ctx, t, .8);
  TH.fadeBlack(ctx, 1 - smooth(s.t0 - .02, s.t0 + .7, t), '#02030a');   // 一年后：从暗里亮起来
};

// ---------------- 第16句 ----------------
// 案前：他把竹骨鱼灯一格格重新糊上纸、一片片画鳞；窗外月亮圆了又缺；「放弃」时重新点着了火
S.rebuild = (ctx, s) => {
  const t = s.t, lt = s.lt, tf = R('line16@放弃'), bs = [s.t0 + .12, R('bar40.2'), R('bar40.3'), R('bar40.4')];
  const paper = .12 + .88 * bs.reduce((a, b) => a + ease.out3(seg(t, b, b + .28)), 0) / 4, sc = seg(t, bs[1], tf - .1), lit = smooth(tf - .04, tf + .45, t), flare = t > tf ? Math.exp(-(t - tf) / .5) : 0;
  ctx.fillStyle = TH.grad(ctx, 0, 0, 0, H, [[0, mix('#0b0912', '#2a1810', lit * .7)], [1, mix('#150d14', '#3a2014', lit * .7)]]); ctx.fillRect(0, 0, W, H);
  // 圆窗：月相走过一轮又一轮
  const wx = 400, wy = 300, wr = 196;
  ctx.save(); ctx.beginPath(); ctx.arc(wx, wy, wr, 0, TAU); ctx.clip(); TH.sky(ctx, TH.SKY.night, wy - wr, wy + wr); TH.stars(ctx, .8, t, lt * 30, 0);
  TH.moon(ctx, wx + 10, wy - 10, 84, { phase: TH.frac(.5 + lt / 1.52), sky: '#0a1232' }); ctx.restore();
  ctx.strokeStyle = '#1c1014'; ctx.lineWidth = 22; ctx.beginPath(); ctx.arc(wx, wy, wr, 0, TAU); ctx.stroke(); ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(wx - wr, wy + 70); ctx.lineTo(wx + wr, wy + 70); ctx.moveTo(wx - 80, wy - wr); ctx.lineTo(wx - 80, wy + wr); ctx.moveTo(wx + 96, wy + 70); ctx.lineTo(wx + 96, wy + wr); ctx.stroke();
  glow(ctx, wx, wy, 520, '#8fb0ff', .16);
  // 案
  ctx.fillStyle = TH.grad(ctx, 0, 790, 0, H, [[0, mix('#24141a', '#5a3018', lit * .6)], [1, '#0c080c']]); ctx.fillRect(0, 790, W, 300); ctx.fillStyle = rgba('#ffcf9a', .08 + .1 * lit); ctx.fillRect(0, 790, W, 5);
  for (let i = 0; i < 5; i++) { ctx.save(); ctx.translate(1420 + i * 44, 880 + (i % 2) * 30); ctx.rotate(-.3 + i * .22); ctx.fillStyle = mix('#5a1c16', '#e8432e', .35 + lit * .5); ctx.fillRect(-70, -44, 140, 88); ctx.restore(); }
  ctx.fillStyle = '#1a1014'; ctx.beginPath(); ctx.ellipse(250, 880, 92, 30, 0, 0, TAU); ctx.fill(); ctx.fillStyle = mix('#4a2a22', '#f4e6d0', .3 + lit * .4); ctx.beginPath(); ctx.ellipse(250, 872, 76, 20, 0, 0, TAU); ctx.fill();
  const fx = 930, fy = 560 + Math.sin(t * 1.1) * 5;
  if (lit > .01) glow(ctx, fx, fy, 1000, P.hot, .2 * lit + .25 * flare);
  TH.hand(ctx, fx - 330, fy + 190, 1.15, -.42, { sleeve: mix('#0d1820', '#22404c', lit), skin: mix('#1a1216', '#c9a487', lit), curl: .5 });
  TH.fish(ctx, fx, fy, 1.9, { t, paper, scales: sc, lit: clamp(lit + flare * .3), wag: .08, ang: -.04, glowA: .7 + flare });
  // 拿笔的手：笔尖在鱼身上一片片画过去
  const bk = TH.frac(lt / .76), bx = fx + 110 - sc * 250 + Math.sin(bk * TAU) * 14, by = fy - 30 + Math.sin(bk * TAU * .5) * 46, away = smooth(tf - .25, tf + .3, t), hx2 = bx + 210 + away * 260, hy2 = by + 150 + away * 120;
  ctx.strokeStyle = '#3a2416'; ctx.lineWidth = 9; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(hx2 - 40, hy2 - 20); ctx.lineTo(bx + away * 250 + 26, by + away * 110 + 20); ctx.stroke(); ctx.fillStyle = '#8a1c12'; ctx.beginPath(); ctx.moveTo(bx + away * 250 + 30, by + away * 110 + 24); ctx.lineTo(bx + away * 250, by + away * 110); ctx.lineTo(bx + away * 250 + 14, by + away * 110 + 34); ctx.fill();
  TH.hand(ctx, hx2, hy2, 1.1, Math.PI + .62, { sleeve: mix('#0d1820', '#22404c', lit), skin: mix('#1a1216', '#c9a487', lit), curl: .8, flip: true });
  if (t > tf) for (let i = 0; i < 46; i++) { const a = hash(i, 821) * TAU, d = (90 + 520 * hash(i, 822)) * (1 - Math.exp(-(t - tf) * 3)); glow(ctx, fx + Math.cos(a) * d, fy + Math.sin(a) * d * .7 + (t - tf) ** 2 * 26, 7, i % 2 ? P.gold : P.hot, flare); }
};

// ---------------- 第18句 ----------------
const inside = (ctx, t, o) => {
  const bolt = o.bolt ?? 0, open = o.open ?? 0, cx = 1230, g = 5 + open * 96, fl = .88 + .12 * Math.sin(t * 7) * Math.sin(t * 4.1), by = 548;
  ctx.fillStyle = TH.grad(ctx, 0, 0, 0, H, [[0, '#07050f'], [1, '#140c16']]); ctx.fillRect(0, 0, W, H);
  // 门外的光：门缝、门槛底下
  ctx.fillStyle = TH.grad(ctx, 0, 40, 0, 1010, [[0, '#ff8a3c'], [.5, '#ffb561'], [1, '#ffd9a0']]); ctx.fillRect(cx - 60, 40, 120, 980);
  if (o.inGap) { ctx.save(); ctx.beginPath(); ctx.rect(cx - g / 2, 40, g, 975); ctx.clip(); o.inGap(ctx); ctx.restore(); }
  for (const sd of [-1, 1]) { const x0 = sd < 0 ? 740 : cx + g / 2, w = sd < 0 ? cx - g / 2 - 740 : 1720 - cx - g / 2;
    ctx.fillStyle = TH.grad(ctx, x0, 0, x0 + w, 0, sd < 0 ? [[0, '#120a10'], [1, '#22141a']] : [[0, '#22141a'], [1, '#120a10']]); ctx.fillRect(x0, 40, w, 975);
    ctx.fillStyle = 'rgba(0,0,0,.28)'; for (let k = 1; k < 5; k++) ctx.fillRect(x0 + w * k / 5, 40, 3, 975);
    ctx.fillStyle = '#3a2a1c'; for (let rr = 0; rr < 5; rr++) for (let k = 0; k < 4; k++) { ctx.beginPath(); ctx.arc(x0 + w * (k + .5) / 4, 120 + rr * 200, 9, 0, TAU); ctx.fill(); } }
  ctx.fillStyle = '#0a0610'; ctx.fillRect(690, 0, 60, 1030); ctx.fillRect(1712, 0, 60, 1030); ctx.fillRect(690, 0, 1082, 46);
  glow(ctx, cx, 540, 300 + 620 * open, P.hot, (.3 + .4 * open) * fl); glow(ctx, cx, 1020, 760, P.warm, (.28 + .2 * open) * fl);
  ctx.fillStyle = rgba('#ffb561', (.5 + .3 * open) * fl); ctx.fillRect(750, 1012, 962, 7);
  ctx.fillStyle = TH.grad(ctx, 0, 1015, 0, H, [[0, rgba('#ffb561', .22 + .4 * open)], [1, rgba('#ffb561', 0)]]); ctx.beginPath(); ctx.moveTo(cx - g / 2 - 4, 1016); ctx.lineTo(cx + g / 2 + 4, 1016); ctx.lineTo(cx + g * 2 + 130 + open * 300, H); ctx.lineTo(cx - g * 4 - 380 - open * 500, H); ctx.fill();
  // 门闩
  const bx0 = 1000 - bolt * 252;
  for (const x of [1060, 1170, 1300, 1410]) { ctx.fillStyle = '#3a2618'; ctx.fillRect(x - 22, by - 44, 44, 88); ctx.fillStyle = '#0e080c'; ctx.fillRect(x - 14, by - 26, 28, 52); }
  ctx.fillStyle = TH.grad(ctx, 0, by - 22, 0, by + 22, [[0, '#6a4226'], [1, '#3a2214']]); ctx.beginPath(); ctx.roundRect(bx0, by - 21, 462, 42, 8); ctx.fill(); ctx.fillStyle = rgba('#ffcf9a', .25); ctx.fillRect(bx0 + 6, by - 19, 450, 4);
  return { by, bx0 };
};
// 门里：她的手搭在门闩上；「选择权」切到门外：他站在几步之外，灯垂着，不敲门；bar45 门闩滑开，门开了一掌宽
S.latch = (ctx, s) => {
  const t = s.t, lt = s.lt, tx = R('line18@选择权'), t45 = R('bar45');
  if (t >= tx && t < t45) {   // 门外
    const k = t - tx;
    const G = TH.gate(ctx, { t, cx: 20 + k * 14, gx: 1290, bloom: 0, sway: .3, treeRim: rgba('#9fb8ff', .4), snow: .5 });
    const hx = G.gx - 520, A = TH.he(ctx, hx, G.gy + 6, 56, { t, head: .22, lean: .03, armF: [.42, .25], armB: [-.08, .15], sil: true, rim: rgba(P.hot, .85), rimD: [2, -1] });
    const px = A.hand[0] + 34, py = A.hand[1] - 40; TH.pole(ctx, A.hand[0], A.hand[1], px, py, 4); TH.carryFish(ctx, px, py, .58, { t, swing: Math.sin(t * 1.5) * .07, drop: 96, wag: .5, glowA: 1.1 });
    glow(ctx, G.gx, G.gy - 120, 420, P.hot, .12); ctx.fillStyle = rgba('#ffb561', .5); ctx.fillRect(G.gx - 1.5, G.gy - G.dh, 3, G.dh);
    snow(ctx, t, .8); return;
  }
  const bolt = ease.inOut3(seg(t, t45 + .05, t45 + .95)), open = ease.inOut2(seg(t, t45 + 1.0, t45 + 2.5)), near = t < tx ? smooth(s.t0, tx, t) : 1;
  inside(ctx, t, { bolt, open, inGap: (c) => { glow(c, 1260, 620, 240, P.flame, .5 * open); } });
  const lit = open, A = TH.she(ctx, 690, 1180, 122, { t, dir: 1, head: .12 - .2 * open, lean: .03,
    armF: [lerp(1.0 + .45 * near, .78, bolt), lerp(.5 - .38 * near, 1.42, bolt)], armB: [-.1, .15], wind: .25 + .5 * open,
    col: TH.mixHex('#8d90ae', '#fff0dc', lit * .8), col2: TH.mixHex('#3f466e', '#c9a6b0', lit * .7), skin: TH.mixHex('#8c8090', '#f2dccb', lit), band: TH.mixHex('#8a4a6a', '#f283a8', .4 + lit * .6), rim: rgba(P.warm, .45 + .5 * open), rimD: [4, -1] });
  if (open > .02) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = .16 * open; ctx.fillStyle = '#ffb561'; ctx.beginPath(); ctx.moveTo(1230, 60); ctx.lineTo(1230, 1015); ctx.lineTo(380, H); ctx.lineTo(300, 300); ctx.fill(); ctx.restore(); }
};

// ---------------- 第19句 ----------------
const dragonPts = (hx, y0, t, n = 46, dx = 36, amp = 46) => { const a = []; for (let i = 0; i < n; i++) a.push([hx + i * dx, y0 + amp * Math.sin(i * .33 - t * 3.3) * Math.min(1, .4 + i * .1)]); return a; };
// 偏偏这时舞龙灯的队伍涌进巷子，金龙隔开两人、把他卷走；雨下来了，他护着火往回挤
S.parade = (ctx, s) => {
  const t = s.t, lt = s.lt, te = R('line19@努力'), fight = smooth(te - .5, te + .4, t), rainA = smooth(.8, 3.6, lt) * .9, v = 520, hx = 2010 - lt * v, u = 62;
  const G = TH.gate(ctx, { t, cx: lt * 10, gx: 1500, bloom: 0, open: .3, sway: .6 + rainA, treeRim: rgba('#9fb8ff', .35), inside: '#ffb561',
    inDoor: (c, gx, gy) => { c.fillStyle = TH.grad(c, 0, gy - 330, 0, gy, [[0, '#ff9a4a'], [1, '#ffd9a0']]); c.fillRect(gx - 150, gy - 330, 300, 330); TH.she(c, gx + 4, gy + 4, 44, { t, dir: -1, wind: .4, armF: [1.0, .5], rim: rgba('#fff0dc', .8) }); } });
  glow(ctx, G.gx, G.gy - 160, 380, P.warm, .25);
  TH.crowdRow(ctx, { t, y: 925, u: 38, n: 9, seed: 61, v: -150, cx: 0, col: '#090a1c', rim: rgba(P.gold, .5), jit: 8 });
  const pts = dragonPts(hx, 648, t);
  for (let i = 4; i < pts.length; i += 7) { const p = pts[i], F = TH.folk(ctx, p[0] + 24, 928, 40, 400 + i, { t, dir: -1, kind: i % 2 ? 3 : 0, walk: t * 2.2 + i, arm: 2.5, col: '#0a0a1c', rim: rgba(P.gold, .8), lan: null }); ctx.strokeStyle = '#1a1208'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(F.hand[0], F.hand[1] + 30); ctx.lineTo(p[0], p[1]); ctx.stroke(); }
  TH.dragon(ctx, pts, t);
  // 鼓点：龙头前面一圈圈金光
  const kb = M.pulse('beat', { decay: .3 }); glow(ctx, hx - 40, 648, 150 + 160 * kb, P.gold, .35 * kb);
  // 他：先被人流卷着往左退，再顶着往回挤，袖子护着火
  const x0 = 1090, xa = lerp(x0, 560, ease.inOut2(seg(lt, .35, 3.0))), xb = xa + 330 * ease.inOut2(seg(t, te - .3, s.t1)), ph = (xb - x0) / (4 * .85 * u);
  const A = TH.he(ctx, xb, 1030, u, { t, walk: ph, lean: lerp(-.16, .32, fight), head: lerp(-.1, .2, fight), armF: [lerp(1.1, .95, fight), lerp(.5, 1.25, fight)], armB: [lerp(-.6, .75, fight), lerp(-.3, 1.0, fight)], sil: true, rim: rgba(P.hot, .85), windA: -.6 });
  const fxx = lerp(A.hand[0] + 70, A.chest[0] + 62, fight), fyy = lerp(A.hand[1] + 30, A.chest[1] + 26, fight);
  TH.fish(ctx, fxx, fyy, lerp(.5, .4, fight), { t, wag: 1.6, w: 6, lit: .85, glowA: lerp(.9, 1.2, fight) });
  if (fight > .3) { ctx.fillStyle = '#0a0c14'; ctx.beginPath(); ctx.ellipse(fxx + 16, fyy - 34, 74, 22, .25, 0, TAU); ctx.fill(); ctx.strokeStyle = rgba(P.hot, .8); ctx.lineWidth = 2; ctx.beginPath(); ctx.ellipse(fxx + 16, fyy - 34, 74, 22, .25, Math.PI, TAU); ctx.stroke(); }
  TH.crowdRow(ctx, { t, y: 1345, u: 66, n: 7, seed: 67, v: -260, cx: 0, col: '#04040e', rim: rgba(P.gold, .4), jit: 16, lan: null });
  TH.rain(ctx, t, rainA, { slant: -.3 });
};

// ---------------- 第20句 ----------------
// 从龙身一节一节的空隙里一次次瞥见对方：每一拍她离门更远一步、他更近一步、火更亮；龙尾过去，雨里对望，他举起鱼灯
S.gaps = (ctx, s) => {
  const t = s.t, lt = s.lt, tj = R('line20@决心'), t49 = R('bar49'), bs = [R('bar48'), R('bar48.2'), R('bar48.3'), R('bar48.4')];
  const st = bs.reduce((a, b) => a + ease.out3(seg(t, b, b + .3)), 0), raise = ease.inOut3(seg(t, t49 + .3, s.t1 - .25)), u = 58, gy = 930;
  const G = TH.gate(ctx, { t, cx: 0, gx: 1570, gy, bloom: 0, open: .92, sway: 1.2, treeRim: rgba('#9fb8ff', .35), inside: '#2a1a20', inDoor: (c, gx, gy2) => { glow(c, gx, gy2 - 150, 300, P.warm, .5); } });
  const hx = 380 + st * 82, sx = 1520 - st * 74;
  const A = TH.he(ctx, hx, gy + 8, u, { t, lean: .06, armF: [lerp(1.0, 2.35, raise), lerp(.7, .12, raise)], armB: [-.15, .2], head: -.08 * raise, sil: true, rim: rgba(P.hot, .9), windA: -.4 });
  const fx = A.hand[0] + lerp(66, 30, raise), fy = A.hand[1] + lerp(24, -52, raise);
  TH.fish(ctx, fx, fy, .52, { t, wag: 1.2 + raise, glowA: .75 + .14 * st + .5 * raise, glowR: 1 + .3 * raise });
  TH.she(ctx, sx, gy + 8, u, { t, dir: -1, wind: -.5, lean: .05 * st / 4, armF: [.25 + .22 * st, .3], armB: [-.1, .1], rim: rgba('#e6eeff', .9), aura: .1 });
  TH.reflect(ctx, gy + 14, H - gy - 14, t, { amp: 5, a: .5, tint: '#0a1022', tintA0: .35, tintA1: .85, glints: 40, base: '#0a0e22' });
  TH.rain(ctx, t, .95, { slant: -.3 });
  // 前景：龙身一节一节从镜头前过去
  // 前景：金龙的身子从画面上方游过去，举龙的人一个接一个从镜头前走过——人和人之间的空隙里看见对面
  const v = 760, per = 500, tail = 2300 - v * lt;
  if (tail > -500) {
    const yAt = (x) => 380 + 50 * Math.sin(x * .0058 + t * 3.1), pts = []; for (let x = -300; x < tail; x += 40) pts.push([x, yAt(x)]);
    for (let k = 0; k < 7; k++) { const x = tail - 230 - k * per; if (x < -260 || x > W + 260) continue;
      const F = TH.folk(ctx, x, 1215, 124, 500 + k, { t, dir: -1, kind: [3, 0, 4, 3, 1, 0, 3][k], walk: t * 2.1 + k * .4, arm: 2.72, col: '#04040c', rim: rgba(P.gold, .55), rimD: [0, -3], lan: null });
      ctx.strokeStyle = '#120a06'; ctx.lineWidth = 15; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(F.hand[0] + 6, F.hand[1] + 90); ctx.lineTo(x - 70, yAt(x - 70) + 40); ctx.stroke(); }
    if (pts.length > 4) TH.dragon(ctx, pts, t, { r: 84 });
  }
  TH.fadeBlack(ctx, .14 * smooth(t49, t49 + .8, t) * (1 - raise), '#02030c');
};

// 歌词
Object.assign(TH.LY, {
  15: { x: 330, y: 80, px: 112, get cols() { return MV.M.splitLine(15, [4]); }, tone: 'cold' },
  16: { x: 1740, y: 66, px: 112, get cols() { return MV.M.splitLine(16, [5]); }, tone: 'warm' },
  17: { x: 1760, y: 90, px: 110, get cols() { return MV.M.splitLine(17, [7]); }, tone: 'warm' },
  18: { x: 310, y: 110, px: 124, get cols() { return MV.M.splitLine(18, [3]); }, tone: 'warm' },
  19: { x: 410, y: 44, px: 100, stagger: 34, get cols() { return MV.M.splitLine(19, [5, 4]); }, tone: 'night' },
  20: { x: 290, y: 64, px: 108, horiz: true, get cols() { return MV.M.splitLine(20, []); }, tone: 'night' },
});
})();
