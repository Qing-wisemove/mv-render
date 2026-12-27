/* 有桃花 · 镜头四：第二遍副歌（雨里鱼龙共舞 / 单膝捧灯 / 星图飞散 / 点亮她的灯）+ 桥段（映日荷花 / 桃花笑春风 / 水里的倒影） */
(() => { 'use strict';
const M = MV.M, W = 1920, H = 1080, TAU = Math.PI * 2, TH = window.TH, P = TH.P, S = TH.shots, R = TH.R, seg = TH.seg;
const { clamp, lerp, smooth, hash, ease } = M, { glow, blob, rgba, mix } = TH, petalAt = TH.petalAt, flowerAt = TH.flowerAt;
const skyMix = TH.skyMix = (ctx, a, b, k) => { TH.sky(ctx, a); if (k > .003) { ctx.save(); ctx.globalAlpha *= clamp(k); TH.sky(ctx, b); ctx.restore(); } };

// ---------------- 第28句（雨） ----------------
// 锦鲤从雨里游上去，它经过的雨点都变成花瓣；金龙灯也腾空，一鱼一龙在天上缠绕；全城的灯离开屋檐像鱼群一样跟着
S.leap2 = (ctx, s) => {
  const t = s.t, lt = s.lt, t50 = R('bar50'), q = t - t50, front = Math.max(0, q) * 1000, cl = smooth(0, 2.4, q);
  const cen = (tt) => { const qq = Math.max(0, tt - t50); return [1060 + 250 * Math.sin(qq * .5), 380 - 50 * Math.cos(qq * .42)]; };
  const hel = (tt, ph, rx, ry, dxr) => { const qq = tt - t50, c = cen(tt), a = qq * 1.75 + ph, p = [c[0] + Math.cos(a) * rx, c[1] + Math.sin(a) * ry]; return qq < 0 ? [p[0] + qq * qq * dxr, p[1] + qq * qq * 820] : p; };   // 起拍前：沿同一条螺线从下面升上来（方向连续，身子不会折）
  const kp = (tt) => hel(tt, 2.6, 400, 180, 160), dp = (tt) => hel(tt, 2.6 + Math.PI, 470, 215, -220);
  TH.town(ctx, { t, cx: 120 + lt * 12, sky: TH.SKY.rain, stars: 0, moon: false, bloom: smooth(.3, 2.6, q), wind: 1, haze: .6 + .4 * cl,
    behind: (c) => { c.save(); c.globalAlpha = cl; TH.sky(c, TH.SKY.festival); c.restore(); TH.stars(c, .85 * cl, t); } });
  TH.fadeBlack(ctx, .4 * (1 - smooth(-.12, 0, q)), '#03040e');
  // 灯群：离开屋檐，绕着鱼和龙游
  if (q > 0) { const c = cen(t); for (let i = 0; i < 76; i++) { const h1 = hash(i, 841), h2 = hash(i, 842), h3 = hash(i, 843), h4 = hash(i, 844), ti = .15 + h3 * 1.6, k = ease.inOut2(clamp((q - ti) / 2.3)); if (q < ti) continue;
    const a = h1 * TAU + q * (.7 + .5 * h2), rr = 300 + 470 * h4, x = lerp(h1 * W, c[0] + Math.cos(a) * rr * 1.25, k), y = lerp(690 + h2 * 230, c[1] + 60 + Math.sin(a) * rr * .5, k);
    TH.lanRound(ctx, x, y, 9 + 6 * h2, { col: [P.hot, P.gold, P.warm, P.pink][i % 4], t, seed: i, glowR: 4.6 }); } }
  // 雨（锋面以外）→ 花瓣（锋面以内）
  ctx.save(); ctx.beginPath(); ctx.rect(-10, -10, W + 20, H + 20); if (front > 1) ctx.arc(700, 520, front, 0, TAU, true); ctx.clip('evenodd'); TH.rain(ctx, t, .95, { slant: -.3 }); ctx.restore();
  if (front > 1) { ctx.save(); ctx.beginPath(); ctx.arc(700, 520, front, 0, TAU); ctx.clip(); TH.petals(ctx, { t, n: 230, a: .95, wind: 60, fall: 150 - 80 * cl, kinds: ['pink', 'pale', 'glow'] }); ctx.restore();
    if (front < 2300) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = rgba(P.pink, .5 * (1 - front / 2300)); ctx.lineWidth = 26; ctx.beginPath(); ctx.arc(700, 520, front, 0, TAU); ctx.stroke(); ctx.strokeStyle = rgba('#ffffff', .5 * (1 - front / 2300)); ctx.lineWidth = 5; ctx.stroke(); ctx.restore(); } }
  if (q < 0) { for (const pth of [kp, dp]) for (let i = 0; i < 22; i++) { const k = i / 22, pp = pth(t - k * .45); glow(ctx, pp[0], pp[1], 30 * (1 - k) + 6, pth === kp ? P.hot : P.gold, (1 - k) * .75); } TH.fish(ctx, kp(t)[0], kp(t)[1], .62, { t, ang: -Math.PI / 2 + .2, wag: 2.4, w: 12, glowA: 1.3 }); return; }
  glow(ctx, 700, 520, 400 + 900 * (1 - Math.exp(-q * 4)), P.pink, .45 * Math.exp(-q * 2.4));
  TH.firework(ctx, 330, 250, 190, t50 + .76, t, { seed: 31 }); TH.firework(ctx, 1640, 560, 160, t50 + 1.52, t, { seed: 32, col: P.gold, col2: P.pink }); TH.firework(ctx, 420, 520, 150, t50 + 3.04, t, { seed: 33 });
  // 金龙（龙灯活了）：长、细，加角和须
  const gr = ease.outBack(clamp(q / .5), 1.3), D = TH.koi(ctx, dp, t, { pal: 'gold', len: 1500 * gr, w: 74, wake: 90, und: .8, tail: .7 });
  if (D) { const hd = [D.sp[0][0] - D.sp[2][0], D.sp[0][1] - D.sp[2][1]], hl = Math.hypot(hd[0], hd[1]) || 1, ux = hd[0] / hl, uy = hd[1] / hl, ha = Math.atan2(uy, ux);
    for (const sd of [-1, 1]) { const bx = D.sp[1][0] + D.nr[1][0] * 46 * sd, by = D.sp[1][1] + D.nr[1][1] * 46 * sd;
      ctx.strokeStyle = '#fff3c4'; ctx.lineWidth = 9; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(bx, by); ctx.quadraticCurveTo(bx - ux * 60 + D.nr[1][0] * 70 * sd, by - uy * 60 + D.nr[1][1] * 70 * sd, bx - ux * 150 + D.nr[1][0] * 60 * sd, by - uy * 150 + D.nr[1][1] * 60 * sd); ctx.stroke();
      TH.ribbon(ctx, D.sp[0][0] + ux * 40 + D.nr[0][0] * 30 * sd, D.sp[0][1] + uy * 40 + D.nr[0][1] * 30 * sd, 300, ha + Math.PI - sd * .5, t, { w: 9, amp: .5, speed: 4, ph: sd, col: '#ffe19a', droop: 0 });
      for (let k = 3; k < 12; k += 2) TH.ribbon(ctx, D.sp[k][0] + D.nr[k][0] * 60 * sd, D.sp[k][1] + D.nr[k][1] * 60 * sd, 120, ha + Math.PI - sd * .9, t, { w: 26, amp: .4, speed: 5, ph: k, col: k % 4 === 3 ? '#ff7a3a' : '#ffc060', leaf: 1, droop: 0 }); } }
  TH.koi(ctx, kp, t, { len: 760 * gr, w: 96, wake: 120 });
};

// ---------------- 第29句 ----------------
// 花瓣雨里：他单膝跪下，双手把只剩竹骨和一苗火的灯捧给她；她俯身伸手
S.give2 = (ctx, s) => {
  const t = s.t, lt = s.lt, ta = R('line22@我乐意'), tb = R('line22@所有'), ext = smooth(ta - .25, ta + .9, t), touch = smooth(tb - .5, tb + .6, t), gy = 978, u = 100;
  TH.gate(ctx, { t, cx: lt * 6, gx: 1600, gy: 960, bloom: smooth(0, 5.5, lt) * .85, open: 1, sway: .8, treeX: 1000, treeSc: 1.7, inside: '#2a1a20', treeRim: rgba(P.pink, .3), inDoor: (c, gx, g2) => glow(c, gx, g2 - 150, 300, P.warm, .5) });
  glow(ctx, 985, 640, 760, P.hot, .16 + .1 * touch);
  const A = TH.he(ctx, 640, gy, u, { t, kneel: 1, lean: .1, head: -.3, armF: [lerp(1.0, 1.5, ext), lerp(.95, .12, ext)], armB: [lerp(.8, 1.36, ext), lerp(1.0, .2, ext)], robe: '#1c343e', skin: '#c49a7c', rim: rgba(P.hot, .85), rimD: [3, -1] });
  const fx = (A.hand[0] + A.handB[0]) / 2 + 68, fy = Math.min(A.hand[1], A.handB[1]) + 2, fl = .88 + .12 * Math.sin(t * 9) * Math.sin(t * 5.3);
  const B = TH.she(ctx, 1320, gy, u, { t, dir: -1, lean: .06 + .13 * touch, head: .22, armF: [lerp(.2, .86, touch), lerp(.4, .06, touch)], armB: [.15, .3], wind: .3, rim: rgba('#ffc9a8', .9), rimD: [-3, -1], aura: .08 + .1 * touch, auraCol: P.hot });
  TH.fish(ctx, fx, fy, .86, { t, paper: .1, scales: 0, wag: .12, glowA: 1 + .7 * touch, glowR: 1 + .3 * touch });
  glow(ctx, fx + 26, fy, 44 + 30 * touch, P.flame, .55 * fl);
  ctx.fillStyle = '#c49a7c'; for (const hnd of [A.handB, A.hand]) { ctx.beginPath(); ctx.arc(hnd[0] + 6, hnd[1] + 26, .18 * u, 0, TAU); ctx.fill(); }
  if (t > tb) for (let i = 0; i < 40; i++) { const a = hash(i, 851) * TAU, d = (70 + 420 * hash(i, 852)) * (1 - Math.exp(-(t - tb) * 2.6)); glow(ctx, fx + Math.cos(a) * d, fy + Math.sin(a) * d * .7, 7, i % 2 ? P.gold : P.pink, Math.exp(-(t - tb) * 1.6)); }
  TH.reflect(ctx, gy + 12, H - gy - 12, t, { amp: 5, a: .5, tint: '#0a1022', tintA0: .35, tintA1: .85, glints: 40, base: '#0a0e22' });
  TH.petals(ctx, { t, n: 150, a: .9, wind: 46, fall: 76, kinds: ['pink', 'pale', 'glow'] });
};

// ---------------- 第30句 ----------------
// 她把那些星图一张张放掉：纸上的直线离开纸面散成花瓣；身后几何的窗棂弯成枝条、开出花
S.unthink = (ctx, s) => {
  const t = s.t, lt = s.lt, t54 = R('bar54'), tr = R('line23@理性思索'), bend = ease.inOut3(seg(t, tr, tr + 1.5)), bloom = seg(t, tr + .25, tr + 2.0), thr = smooth(t54 - .15, t54 + .25, t);
  ctx.fillStyle = TH.grad(ctx, 0, 0, 0, H, [[0, '#161d48'], [.75, '#27315e'], [1, '#1a2046']]); ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = '#0a0d28'; ctx.fillRect(0, 0, W, 60); for (let x = -8; x < W + 20; x += 24) { ctx.beginPath(); ctx.arc(x, 60, 12, 0, Math.PI); ctx.fill(); }
  ctx.fillStyle = TH.grad(ctx, 0, 1000, 0, H, [[0, '#2a2f5a'], [1, '#0e1232']]); ctx.fillRect(0, 1000, W, 80);
  // 圆窗
  const wx = 1010, wy = 520, wr = 330;
  glow(ctx, wx, wy, 900, mix('#ffb561', '#ff9ebb', bend), .22);
  ctx.save(); ctx.beginPath(); ctx.arc(wx, wy, wr, 0, TAU); ctx.clip();
  ctx.fillStyle = TH.grad(ctx, 0, wy - wr, 0, wy + wr, [[0, mix('#ffe2a8', '#ffe6ee', bend)], [1, mix('#ff9a4a', '#ff9ebb', bend)]]); ctx.fillRect(wx - wr, wy - wr, wr * 2, wr * 2);
  ctx.strokeStyle = mix('#1c1014', '#4a2a26', bend); ctx.lineCap = 'round';
  const disp = (i, v, along) => bend * (46 * Math.sin(along * .011 + i * 1.9 + v) + 26 * Math.sin(along * .023 + i * 3.1) + (along - 340) * .12 * ((i % 3) - 1));
  for (let v = 0; v < 2; v++) for (let i = -4; i <= 4; i++) { ctx.lineWidth = lerp(11, 6 + 9 * hash(i + 9, 861 + v), bend); ctx.beginPath(); for (let k = 0; k <= 34; k++) { const al = k * 20, off = i * 82 + disp(i, v, al), x = v ? wx + off : wx - 340 + al, y = v ? wy - 340 + al : wy + off; if (k) ctx.lineTo(x, y); else ctx.moveTo(x, y); } ctx.stroke(); }
  for (let i = -4; i <= 4; i++) for (let j = -4; j <= 4; j++) { if ((i + j) & 1) continue; const k = ease.outBack(clamp(bloom * 3.4 - hash(i + 5, j + 870) * 2.2), 1.8); if (k <= 0) continue; const al = (j + 4.15) * 82; flowerAt(ctx, (i + j) % 4 ? 'pink' : 'pale', i * 3 + j, wx + i * 82 + disp(i, 1, al), wy + j * 82 + disp(j, 0, (i + 4.15) * 82), 64 * k, 1); }
  ctx.restore();
  ctx.strokeStyle = '#120a10'; ctx.lineWidth = 30; ctx.beginPath(); ctx.arc(wx, wy, wr, 0, TAU); ctx.stroke(); ctx.strokeStyle = rgba('#ffcf9a', .25); ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(wx, wy, wr - 16, 0, TAU); ctx.stroke();
  // 她：把纸一张张扬出去
  const fling = Math.sin(clamp(TH.frac((t - t54) / .76)) * Math.PI) * (t > t54 && t < tr + .6 ? 1 : 0);
  const A = TH.she(ctx, 330, 1004, 66, { t, dir: 1, lean: .05 + .05 * fling, head: -.3 * thr, armF: [lerp(.6, 2.1 + .35 * fling, thr), .25], armB: [lerp(.3, 1.2, thr), .5], wind: .7, rim: rgba(mix('#ffcf9a', '#ffb3c8', bend), .9), rimD: [3, -1] });
  // 星图：飞出去，线一根根离开纸
  for (let i = 0; i < 9; i++) {
    const t0 = t54 + i * .38, age = t - t0; if (age < 0 || age > 4.2) continue;
    const h1 = hash(i, 881), h2 = hash(i, 882), k = age / 3.4, x = A.hand[0] + 40 + (1 - Math.exp(-age * .75)) * (1100 + 300 * h1), gone = smooth(1.1, 1.75, age), y = A.hand[1] - 40 - Math.sin(Math.min(1, k) * Math.PI * .85) * (260 + 240 * h2) + age * age * 16, rot = -.5 + age * (1.1 + 1.6 * h1) * (i % 2 ? 1 : -1), fy = .45 + .55 * Math.abs(Math.cos(age * 2.2 + i)), lift = smooth(.35, 1.3, age);
    ctx.save(); ctx.globalAlpha = 1 - gone; ctx.translate(x, y); ctx.rotate(rot); ctx.scale(1 - .35 * gone, fy * (1 - .35 * gone));
    ctx.fillStyle = '#f4ead6'; ctx.fillRect(-100, -70, 200, 140); ctx.fillStyle = 'rgba(120,90,60,.18)'; ctx.fillRect(-100, 50, 200, 20);
    ctx.strokeStyle = rgba('#3a3470', .8 * (1 - lift)); ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(0, 0, 46, 0, TAU); ctx.moveTo(-84, -40); ctx.lineTo(84, 44); ctx.moveTo(-70, 50); ctx.lineTo(60, -56); ctx.moveTo(-90, 0); ctx.lineTo(90, 0); ctx.stroke(); ctx.restore();
    if (lift > 0) for (let j = 0; j < 7; j++) { const hj = hash(i * 9 + j, 883), la = age - .35 - hj * .5; if (la < 0) continue; petalAt(ctx, j % 2 ? 'pink' : 'glow', x - la * (120 + 160 * hj) + Math.sin(la * 3 + j) * 30, y - 20 - la * 60 + la * la * 70 + (hj - .5) * 120, 17, la * 3 + j, clamp(1.6 - la * .45), .4 + .6 * Math.abs(Math.cos(la * 4 + j))); }
    if (gone > 0) for (let j = 0; j < 14; j++) { const hj = hash(i * 17 + j, 884), hk = hash(i * 17 + j, 885), la = age - 1.1 - hj * .5; if (la < 0) continue; petalAt(ctx, j % 3 ? 'pink' : 'pale', x + (hk - .5) * 190 + la * (60 + 150 * hk), y + (hj - .5) * 140 - la * 30 + la * la * 60, 19, la * 3.4 + j, clamp(1.5 - la * .5), .4 + .6 * Math.abs(Math.cos(la * 4 + j))); }
  }
  TH.burst(ctx, { x: wx, y: wy, t0: tr + .8, t, n: 120, speed: 700, life: 3.4, size: 14 });
  TH.petals(ctx, { t, n: 70, a: .8, wind: 90, fall: 60, kinds: ['pink', 'pale', 'glow'] });
};

// ---------------- 第31句 ----------------
// 两盏灯的特写：「没有看错」时她用他的火点亮了自己那盏从没亮过的灯；雨停，天色转成黎明；bar57 两个人并排提着灯
S.dawnlight = (ctx, s) => {
  const t = s.t, lt = s.lt, tl = R('line24@没有看错'), t57 = R('bar57'), dawn = smooth(s.t0, R('bar58'), t), lit = smooth(tl - .05, tl + .7, t), fl = .88 + .12 * Math.sin(t * 9) * Math.sin(t * 5.3);
  skyMix(ctx, TH.SKY.night, TH.SKY.predawn, dawn); TH.stars(ctx, .8 * (1 - dawn), t);
  if (t < t57) {
    for (let i = 0; i < 14; i++) blob(ctx, hash(i, 891) * W, 300 + hash(i, 892) * 600, 240, 170, i % 2 ? '#ff7fa8' : '#5a4a9a', .14);
    TH.bokeh(ctx, t, 10, 91, .7, 10);
    const fx = 770, fy = 660 + Math.sin(t * 1.2) * 6, lx = lerp(1390, 1112, ease.inOut2(seg(t, s.t0, tl - .15))), ly = 664 + Math.sin(t * 1.3 + 1) * 6, tr = seg(t, tl - .35, tl + .3);
    TH.hand(ctx, fx - 150, fy + 172, 1.15, -.16, { sleeve: '#22404c', cuff: '#e8432e', skin: '#c49a7c', curl: -.2 });
    TH.fish(ctx, fx, fy, 1.5, { t, paper: .1, scales: 0, wag: .1, glowA: .9 }); glow(ctx, fx + 45, fy, 60, P.flame, .5 * fl);
    ctx.strokeStyle = '#1a120c'; ctx.lineWidth = 7; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(lx + 270, ly - 330); ctx.lineTo(lx + 6, ly - 300); ctx.stroke(); ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(lx + 6, ly - 300); ctx.lineTo(lx, ly - 126); ctx.stroke();
    TH.hand(ctx, lx + 420, ly - 300, 1.1, Math.PI - .12, { sleeve: TH.mixHex('#8f95b8', '#d9d2dc', lit * .6 + dawn * .3), cuff: '#f283a8', skin: TH.mixHex('#a89aa0', '#ecdccb', lit * .7 + dawn * .2), curl: .8, flip: true });
    TH.lanRound(ctx, lx, ly, 124, { col: '#ff86ad', a: lit, t, seed: 3 });
    if (tr > 0 && tr < 1) glow(ctx, lerp(fx + 45, lx, tr), lerp(fy, ly, tr) - Math.sin(tr * Math.PI) * 50, 44, P.flame, 1);
    if (t > tl) { glow(ctx, lx, ly, 300 + 500 * (1 - Math.exp(-(t - tl) * 3)), P.pink, .5 * Math.exp(-(t - tl) * 1.5)); for (let i = 0; i < 36; i++) { const a = hash(i, 893) * TAU, d = (140 + 380 * hash(i, 894)) * (1 - Math.exp(-(t - tl) * 3)); petalAt(ctx, 'pink', lx + Math.cos(a) * d, ly + Math.sin(a) * d * .8 + (t - tl) ** 2 * 40, 16, a + t * 2, Math.exp(-(t - tl) * .9)); } }
    TH.rain(ctx, t, .85 * (1 - smooth(.3, 2.4, lt)), { slant: -.2 });
  } else {
    const k = t - t57, gy = 900, z = lerp(1.32, 1, ease.out2(clamp(k / (R('bar58') - t57))));
    ctx.save(); ctx.translate(940, 860); ctx.scale(z, z); ctx.translate(-940, -860);
    glow(ctx, 1500, 830, 900, '#ffb07a', .3 + .25 * dawn);
    ctx.save(); ctx.globalAlpha = .85; ctx.drawImage(TH._nearTown(), -300 - k * 6, 648, 2900 * .56, 470 * .56); ctx.drawImage(TH._nearTown(), 1200 - k * 6, 668, 2900 * .5, 470 * .5); ctx.restore();
    for (let i = 0; i < 5; i++) blob(ctx, 300 + i * 400 + (i % 2 ? 1 : -1) * k * 26, 180 + (i % 3) * 70, 420, 110, '#1a1640', .5 * (1 - dawn * .5));
    ctx.fillStyle = '#0c0d26'; ctx.fillRect(-400, gy - 4, W + 800, H);
    const A = TH.he(ctx, 860, gy, 58, { t, armF: [.5, .35], armB: [-.1, .2], sil: true, rim: rgba('#ffb07a', .9) }), px = A.hand[0] + 50, py = A.hand[1] - 70; TH.pole(ctx, A.hand[0], A.hand[1], px, py, 4);
    TH.carryFish(ctx, px, py, .5, { t, swing: Math.sin(t * 1.6) * .08, drop: 100, paper: .1, scales: 0, wag: .3, glowA: 1 }); glow(ctx, px + 14, py + 50, 30, P.flame, .9 * fl);
    const B = TH.she(ctx, 1010, gy, 58, { t, dir: 1, armF: [.55, .3], wind: .45, rim: rgba('#ffd0c0', .9), aura: .1, auraCol: P.pink });
    ctx.strokeStyle = '#1a120c'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(B.hand[0], B.hand[1]); ctx.lineTo(B.hand[0] + 44, B.hand[1] - 40); ctx.lineTo(B.hand[0] + 46 + Math.sin(t * 1.7) * 3, B.hand[1] + 16); ctx.stroke();
    TH.lanRound(ctx, B.hand[0] + 46 + Math.sin(t * 1.7) * 4, B.hand[1] + 44, 26, { col: '#ff86ad', a: 1, t, seed: 3 });
    ctx.restore();
    TH.reflect(ctx, 860 + (gy + 8 - 860) * z, H - (860 + (gy + 8 - 860) * z), t, { amp: 5, a: .7, tint: '#1a1640', tintA0: .2, tintA1: .7, glints: 50, base: '#0c0d26', glintCol: '#ffc9a8' });
    TH.petals(ctx, { t, n: 40, a: .7, wind: 40, fall: 36, kinds: ['pink', 'glow'] });
  }
};

// ---------------- 第25句 ----------------
const LOT = (() => { const a = []; for (let i = 0; i < 150; i++) { const d = hash(i, 911) ** 1.5; a.push({ x: hash(i, 912), d, i }); } return a.sort((p, q) => p.d - q.d); })();
// 一轮巨大的红日从河面升起，满河的荷花灯被映得通红；岸上两个小小的剪影
S.lotus = (ctx, s) => {
  const t = s.t, lt = s.lt, sun = smooth(R('line25'), R('line25@红') + .25, t), rise = ease.out2(clamp(lt / s.dur)), hy = 540, sx = 1000, sy = hy + 90 - rise * 250, sr = 250;
  TH.sky(ctx, TH.SKY.dawn, 0, hy + 30);
  glow(ctx, sx, sy, 1300, '#ff8a4a', .5); glow(ctx, sx, sy, 640, '#ffd27a', .5);
  const g = ctx.createRadialGradient(sx, sy, 20, sx, sy, sr); g.addColorStop(0, '#fff3c8'); g.addColorStop(.55, '#ff9a4a'); g.addColorStop(1, '#f0452e'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(sx, sy, sr, 0, TAU); ctx.fill();
  ctx.save(); ctx.globalAlpha = .75; ctx.drawImage(TH._mount(), -340, hy - 190, 2600, 200); ctx.restore(); TH.tint(ctx, '#ff7a5a', .0);
  ctx.fillStyle = '#4a2a5a'; ctx.fillRect(0, hy, W, H - hy);
  TH.reflect(ctx, hy, H - hy, t, { amp: 11, a: .92, base: '#3a2456', tint: '#4a2050', tintA0: .04, tintA1: .5, glints: 120, glintCol: '#ffd9a0' });
  for (const L of LOT) { const y = hy + 22 + L.d * 520, sc = 9 + 50 * L.d, x = ((L.x * 2300 + t * 10 * (.3 + L.d)) % 2300) - 190; TH.lanLotus(ctx, x, y, sc, { t, sun: sun * (.75 + .25 * hash(L.i, 913)), seed: L.i }); }
  ctx.fillStyle = '#160c26'; ctx.beginPath(); ctx.moveTo(-10, H + 10); ctx.lineTo(-10, 900); ctx.quadraticCurveTo(360, 880, 700, H + 10); ctx.fill();
  TH.he(ctx, 210, 946, 34, { t, sil: true, armF: [.5, .3], rim: rgba('#ff9a5a', .95), rimD: [2.5, -1] }); TH.she(ctx, 300, 962, 34, { t, dir: 1, sil: true, wind: .5, rim: rgba('#ff9a5a', .95), rimD: [2.5, -1] });
  TH.petals(ctx, { t, n: 30, a: .7, wind: 40, fall: 30, kinds: ['pink', 'glow'] });
};

// ---------------- 第26句 ----------------
// 阳光沿着河岸扫过去：黑黢黢的树原来全是开满的桃树，每一拍都抖一下像在笑；他朝它们甩了甩袖子，花瓣落满了那副灯骨
S.peachlaugh = (ctx, s) => {
  const t = s.t, lt = s.lt, ta = R('line26@桃花'), tb = R('line26@笑春风'), sw = lerp(-200, 2700, ease.inOut2(seg(t, s.t0 + .05, tb + .2))), gy = 920, day = seg(t, s.t0, s.t1);
  skyMix(ctx, TH.SKY.dawn, TH.SKY.day, day * .7); glow(ctx, 160, 640, 1100, '#ffd9a0', .5);
  ctx.save(); ctx.globalAlpha = .4; ctx.drawImage(TH._mount(), -340, 520, 2600, 230); ctx.restore();
  ctx.fillStyle = TH.grad(ctx, 0, 740, 0, gy, [[0, '#ffd9b8'], [1, '#e6a6a8']]); ctx.fillRect(0, 740, W, gy - 740);
  ctx.fillStyle = TH.grad(ctx, 0, gy - 10, 0, H, [[0, '#8a6a70'], [1, '#5a3a4a']]); ctx.fillRect(0, gy - 10, W, H);
  const lb = M.since('beat'), lau = Math.exp(-lb / .22) * (t > ta ? 1 : 0);
  [[820, 0], [1130, 1], [1460, 0], [1790, 1]].forEach(([x, fl], i) => { const bl = clamp((sw - x + 150) / 300), sc = 1.22 + .14 * (i % 2);
    ctx.save(); ctx.translate(x, gy); ctx.rotate(Math.sin(t * 34 + i) * .012 * lau * bl); ctx.scale(1 + .02 * lau * bl, 1 - .03 * lau * bl);
    TH.drawTree(ctx, TH.tree(52 + i, { depth: 6, trunk: 170, w: 26 }), 0, 0, sc, { t, sway: .6 + 3 * lau * bl, col: mix('#12091c', '#4a2a26', bl), bloom: bl, kind: 'mix', cloud: '#ffb7cd', cloudA: .1, flip: fl }); ctx.restore();
    if (bl > .5 && t > ta) TH.burst(ctx, { x, y: gy - 420, t0: t - lb, t, n: 26, speed: 380, life: 2.2, size: 13, seed: 40 + i, grav: 120 }); });
  const lit = clamp((sw + 100) / 500), pap = smooth(tb - .1, tb + 1.1, t);
  const B = TH.she(ctx, 380, gy + 4, 50, { t, dir: 1, lean: -.04 - .05 * lau, armF: [1.83, 1.92], armB: [.1, .2], wind: .5, rim: rgba('#fff0dc', .8) });
  const A = TH.he(ctx, 540, gy + 4 - 5 * lau, 50, { t, armF: [1.75 + .55 * Math.sin(t * 8.3) * (t > tb - .3 ? 1 : .2), .25], armB: [.5, .7], head: -.15, robe: TH.mixHex('#0c1218', '#2f5a66', lit), skin: TH.mixHex('#1a1418', '#d9a47a', lit), dark: '#1a1a24', rim: rgba('#fff0dc', .7) });
  TH.fish(ctx, A.handB[0] + 40, A.handB[1] + 40, .42, { t, paper: .1 + .9 * pap, scales: pap, pink: 1, lit: .15, wag: .4 });
  for (let i = 0; i < 16; i++) { const k = clamp((t - tb + .3 - i * .05) / .9); if (k <= 0 || k >= 1) continue; petalAt(ctx, 'pink', lerp(900 + hash(i, 921) * 500, A.handB[0] + 40, ease.in2(k)), lerp(480 + hash(i, 922) * 200, A.handB[1] + 40, k) - Math.sin(k * Math.PI) * 90, 16, k * 9 + i, 1, .6); }
  TH.petals(ctx, { t, n: 60, a: .8 * clamp(sw / 1200), wind: -50, fall: 60, kinds: ['pink', 'pale'] });
};

// ---------------- 第27句 ----------------
// 两人在岸边；镜头下摇到水里：倒影里是她举着鱼灯递向他、他手里长出一枝桃花；「我太主动」回到岸上，他挠头、她掩着笑；bar62 一条真鲤鱼跃出水面
S.mirror = (ctx, s) => {
  const t = s.t, lt = s.lt, tk = R('line27@桃花'), tu = R('line27@太主动') - .64, t62 = R('bar62'), tilt = smooth(s.t0 + .35, s.t0 + 1.5, t) * (1 - smooth(tu - .75, tu + .35, t)), ty = 470 * tilt, up = smooth(tu, tu + .5, t), q = t - t62;
  const yw = 716 - ty, gy = 700, u = 62, hx = 770, sx = 1150, grow = ease.out3(seg(t, tk - .2, tk + 1.3));
  const world = (c, mir) => {
    const laugh = up * (.5 + .5 * Math.sin(t * 11));
    for (const [x, sd, fl] of [[250, 71, 0], [1640, 72, 1]]) TH.drawTree(c, TH.tree(sd, { depth: 6, trunk: 190, w: 28 }), x, gy - ty, 1.5, { t, sway: mir ? 0 : .6, col: '#4a2a26', bloom: 1, kind: 'mix', cloud: '#ffb7cd', cloudA: .09, flip: fl });
    c.fillStyle = '#b08a86'; c.fillRect(-10, gy - ty - 4, W + 20, 22);
    const A = TH.he(c, hx, gy - ty, u, { t: mir ? 0 : t, armF: mir ? [.85, .5] : [.34, .25], armB: mir ? [-.1, .2] : [lerp(-.1, -1.86, up) + .07 * Math.sin(t * 10) * up, lerp(.2, -2.02, up) + .1 * Math.sin(t * 10 + 1) * up], head: mir ? .05 : .2 * up, lean: -.03 * up });
    const B = TH.she(c, sx, gy - ty - 3 * laugh, u, { t: mir ? 0 : t, dir: -1, wind: mir ? 0 : .35, armF: mir ? [1.42, .1] : [lerp(.2, 1.25, up), lerp(.25, 2.6, up)], armB: [-.1, .15], lean: -.04 * up, head: .16 * up });
    if (mir) {   // 倒影里：她递鱼灯，他手里一枝桃花
      TH.fish(c, B.hand[0] - 64, B.hand[1] + 4, .46, { t: 0, flip: true, pink: 1, lit: .15, wag: 0 });
      const bx = A.hand[0], by = A.hand[1]; c.strokeStyle = '#4a2a26'; c.lineCap = 'round'; c.lineWidth = 7; c.beginPath(); c.moveTo(bx, by + 10); c.quadraticCurveTo(bx + 50 * grow, by - 80 * grow, bx + 130 * grow, by - 150 * grow); c.stroke(); c.lineWidth = 4; c.beginPath(); c.moveTo(bx + 46 * grow, by - 66 * grow); c.lineTo(bx + 20 * grow, by - 150 * grow); c.moveTo(bx + 88 * grow, by - 112 * grow); c.lineTo(bx + 170 * grow, by - 104 * grow); c.stroke();
      [[130, -150, 46], [20, -150, 38], [170, -104, 38], [74, -98, 34], [102, -128, 30], [44, -112, 28]].forEach(([dx, dy, sz], i) => flowerAt(c, i % 2 ? 'pale' : 'pink', i, bx + dx * grow, by + dy * grow, sz * ease.outBack(clamp(grow * 2.4 - .5 - i * .15), 1.8), 1));
    } else { const px = A.hand[0] + 26, py = A.hand[1] - 34; TH.pole(c, A.hand[0], A.hand[1], px, py, 4); TH.carryFish(c, px, py, .5, { t, swing: Math.sin(t * 1.5) * .07, drop: 84, pink: 1, lit: .15, wag: .4 }); }
  };
  skyMix(ctx, TH.SKY.dawn, TH.SKY.day, .75 + .25 * seg(t, s.t0, s.t1)); glow(ctx, 300, 300 - ty, 1000, '#fff0c8', .22);
  ctx.save(); ctx.globalAlpha = .3; ctx.drawImage(TH._mount(), -340, 430 - ty, 2600, 260); ctx.restore();
  world(ctx, false);
  // 水：倒影单独画一遍（换了道具），再按水纹一条条错开
  const L = M.layer('thmir'), g = L.getContext('2d'), SC = L.width / W; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, L.width, L.height); g.setTransform(SC, 0, 0, SC, 0, 0);
  g.fillStyle = TH.grad(g, 0, yw, 0, yw + 900, [[0, '#eebfc0'], [.3, '#a9bfe4'], [1, '#5f86c8']]); g.fillRect(0, yw, W, H);
  g.save(); g.translate(0, 2 * yw); g.scale(1, -1); world(g, true); g.restore();
  const rip = q > 0 ? Math.exp(-q * .9) : 0, amp = lerp(10, 4, tilt) + 9 * rip;
  ctx.save(); ctx.beginPath(); ctx.rect(0, yw, W, H - yw); ctx.clip();
  for (let y = Math.max(0, yw); y < H; y += 2) { const d = y - yw, dx = Math.sin(d * .034 + t * 2.3) * amp * (.3 + d / 500) + Math.sin(d * .09 - t * 3.4) * amp * .22 + (rip > 0 ? Math.sin(Math.abs(d - 60) * .045 - q * 9) * 13 * rip : 0); ctx.drawImage(L, 0, y * SC, L.width, 2 * SC, dx - 30, y, W + 60, 2.6); }
  ctx.fillStyle = TH.grad(ctx, 0, yw, 0, yw + 700, [[0, rgba('#ffd6cc', .06)], [1, rgba('#4a70b0', .42)]]); ctx.fillRect(0, yw, W, H);
  ctx.globalCompositeOperation = 'lighter'; for (let i = 0; i < 60; i++) { const h1 = hash(i, 931), h2 = hash(i, 932), yy = yw + 8 + h2 * h2 * 700, w = (16 + 60 * h1) * (.4 + (yy - yw) / 500), a = Math.max(0, Math.sin(t * (1.2 + 2 * h1) + i * 2.3)); ctx.globalAlpha = a * .3; ctx.fillStyle = '#ffffff'; ctx.fillRect(h1 * 7919 % 1 * W - w / 2, yy, w, 2); }
  ctx.restore();
  // 真鲤鱼
  if (q > -.05 && q < 1.5) { const T = 1.2, kx = (qq) => 900 + qq * 130, ky = (qq) => yw + 60 - 4 * 300 * (qq / T) * (1 - qq / T), kp = (tt) => { const qq = tt - t62; return [kx(qq), ky(qq)]; };
    for (const q0 of [0, T]) { const dq = q - q0; if (dq < 0 || dq > 1.2) continue; for (let r = 0; r < 3; r++) { const rr = (dq * 300 + r * 46); ctx.strokeStyle = rgba('#ffffff', .7 * (1 - dq / 1.2)); ctx.lineWidth = 4 - r; ctx.beginPath(); ctx.ellipse(kx(q0), yw + 62, rr, rr * .2, 0, 0, TAU); ctx.stroke(); } for (let i = 0; i < 16; i++) { const a = -Math.PI * hash(i, 941), v = 240 + 300 * hash(i, 942); glow(ctx, kx(q0) + Math.cos(a) * v * dq, yw + 60 + Math.sin(a) * v * dq + 500 * dq * dq, 9, '#ffffff', 1 - dq / 1.2); } }
    if (q > 0 && q < T) TH.koi(ctx, kp, t, { len: 250, w: 34, wake: 30, wakeLife: .8, glowA: .5 }); }
  TH.petals(ctx, { t, n: 70, a: .85, wind: 40, fall: 46, kinds: ['pink', 'pale'] });
};

// 歌词
Object.assign(TH.LY, {
  21: { x: 470, y: 60, px: 106, hook: true, hpx: 156, get cols() { return MV.M.splitLine(21, [3, 5]); }, tone: 'pink', stagger: 50 },
  22: { x: 470, y: 60, px: 100, hook: true, hpx: 156, get cols() { return MV.M.splitLine(22, [3, 5]); }, tone: 'warm', stagger: 40, band: [345, 330, 360, 430, .7] },
  23: { x: 1800, y: 60, px: 100, hook: true, hpx: 150, get cols() { return MV.M.splitLine(23, [3, 6]); }, tone: 'pink', stagger: 48 },
  24: { x: 350, y: 70, px: 118, horiz: true, get cols() { return MV.M.splitLine(24, []); }, tone: 'dawn', hold: 2 },
  25: { x: 1760, y: 90, px: 128, get cols() { return MV.M.splitLine(25, [4]); }, tone: 'dawn' },
  26: { x: 330, y: 56, px: 112, get cols() { return MV.M.splitLine(26, [4]); }, tone: 'day' },
  27: { x: 1798, y: 56, px: 104, get cols() { return MV.M.splitLine(27, [6, 4]); }, tone: 'day', stagger: 40 },
});
})();
