/* 前程似锦 · 画具：打光、线、人物（侧面 / 背面 / 正面 / 俯视躺着）、手、歌词 */
(() => {
'use strict';
const M = MV.M, W = 1920, H = 1080, TAU = Math.PI * 2, TH = window.TH, QC = window.QC;
const { clamp, lerp, smooth, hash, noise, ease } = M, { glow, blob, rgba, mixHex, mkc, grad } = TH;
QC.shots = {};
const C = QC.C = {
  ink: '#0b1118', me: '#46607a', meD: '#2c3f52', you: '#d4634a', youD: '#9c4236', dad: '#6f6f4c', dadD: '#4b4b33',
  trouser: '#1c232c', skin: '#e2be9f', skinD: '#c0967a', hair: '#17161a', grey: '#a9aaa6', gold: '#e9b865', goldHot: '#ffe0a0', paper: '#f1e9d8', kite: '#d4634a',
};
const lin = (k, a, b) => clamp((k - a) / (b - a));
QC.lin = lin;

// ---------------- 打光：先画到离屏，再在受光一侧留一道亮边 ----------------
const pool = []; let depth = 0;
// box = [x, y, w, h]（当前坐标系）；L = { rim, dx, dy, a, shade, shadeA, fog, fogA, top, topA }
QC.lit = (ctx, box, L, draw) => {
  const m = ctx.getTransform(), s = clamp(Math.hypot(m.a, m.b), .05, 3), B0 = box; if (Math.abs(m.b) < 1e-6 && Math.abs(m.c) < 1e-6) { const cw = ctx.canvas.width, ch = ctx.canvas.height, pad = 40, xa = (0 - m.e) / m.a, xb = (cw - m.e) / m.a, ya = (0 - m.f) / m.d, yb = (ch - m.f) / m.d, x0 = Math.max(box[0], Math.min(xa, xb) - pad), x1 = Math.min(box[0] + box[2], Math.max(xa, xb) + pad), y0 = Math.max(box[1], Math.min(ya, yb) - pad), y1 = Math.min(box[1] + box[3], Math.max(ya, yb) + pad); if (x1 <= x0 || y1 <= y0) return; box = [x0, y0, x1 - x0, y1 - y0]; }
  const w = Math.max(2, Math.ceil(box[2] * s)), h = Math.max(2, Math.ceil(box[3] * s));
  if (w > 5000 || h > 5000) { draw(ctx); return; }
  const pr = pool[depth] || (pool[depth] = [mkc(8, 8), mkc(8, 8)]); depth++;
  const [A, B] = pr; for (const c of pr) { if (c.width < w || c.height < h) { c.width = Math.max(c.width, w + 32); c.height = Math.max(c.height, h + 32); } }
  const a = A.getContext('2d'), b = B.getContext('2d');
  a.setTransform(1, 0, 0, 1, 0, 0); a.globalCompositeOperation = 'source-over'; a.globalAlpha = 1; a.clearRect(0, 0, A.width, A.height);
  a.setTransform(s, 0, 0, s, -box[0] * s, -box[1] * s); a.save(); draw(a); a.restore();
  const full = () => a.fillRect(box[0], box[1], box[2], box[3]);
  a.globalCompositeOperation = 'source-atop';
  if (L.shadeA) { const g = a.createLinearGradient(L.dx >= 0 ? B0[0] : B0[0] + B0[2], B0[1] + B0[3] * .9, L.dx >= 0 ? B0[0] + B0[2] : B0[0], B0[1]); g.addColorStop(0, rgba(L.shade || C.ink, L.shadeA)); g.addColorStop(1, rgba(L.shade || C.ink, 0)); a.fillStyle = g; full(); }
  if (L.fogA) { a.globalAlpha = L.fogA; a.fillStyle = L.fog; full(); a.globalAlpha = 1; }
  a.globalCompositeOperation = 'source-over';
  ctx.drawImage(A, 0, 0, w, h, box[0], box[1], w / s, h / s);
  if (L.a) {
    b.setTransform(1, 0, 0, 1, 0, 0); b.globalCompositeOperation = 'copy'; b.fillStyle = L.rim; b.fillRect(0, 0, B.width, B.height);
    b.globalCompositeOperation = 'destination-in'; b.drawImage(A, 0, 0, w, h, 0, 0, w, h);
    b.globalCompositeOperation = 'destination-out'; b.drawImage(A, 0, 0, w, h, -(L.dx || 0) * s, -(L.dy || 0) * s, w, h);
    const pa = ctx.globalAlpha; ctx.globalAlpha = pa * L.a; ctx.drawImage(B, 0, 0, w, h, box[0], box[1], w / s, h / s); ctx.globalAlpha = pa;
  }
  depth--;
};
// 常用的光
QC.L = {
  night: { rim: '#8fb0c8', dx: 1.5, dy: -1.5, a: .5, fog: '#101b28', fogA: .52, shade: '#060a10', shadeA: .5 },
  lamp: { rim: '#ffd9a0', dx: 2, dy: -2, a: .75, fog: '#101b28', fogA: .42, shade: '#060a10', shadeA: .5 },
  blue: { rim: '#a9c4d2', dx: 1.6, dy: -1.6, a: .6, fog: '#1b2c3c', fogA: .42, shade: '#0a121b', shadeA: .5 },
  dawn: { rim: '#ffc794', dx: 2.6, dy: -1.6, a: .95, fog: '#2e3d4c', fogA: .30, shade: '#141d28', shadeA: .55 },
  grey: { rim: '#dfe4e2', dx: .8, dy: -2, a: .4, fog: '#6b7980', fogA: .22, shade: '#27313a', shadeA: .35 },
  mem: { rim: '#fff0c4', dx: 2, dy: -2, a: .8, fog: '#b8a980', fogA: .16, shade: '#4a4630', shadeA: .35 },
};

// ---------------- 线 ----------------
// f(u) → [x, y]，u 0..1
QC.thread = (ctx, f, o = {}) => {
  const a = o.a ?? 1, u0 = o.from ?? 0, u1 = o.to ?? 1; if (a <= .004 || u1 <= u0) return;
  const n = o.n ?? 90, col = o.col || C.gold, w = o.w ?? 2.6; ctx.save(); ctx.lineCap = ctx.lineJoin = 'round'; ctx.beginPath();
  let p; for (let i = 0; i <= n; i++) { p = f(lerp(u0, u1, i / n)); i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]); }
  const pa = ctx.globalAlpha; if (o.glow !== 0) { ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = col; ctx.globalAlpha = pa * a * .12 * (o.glow ?? 1); ctx.lineWidth = w * 6; ctx.stroke(); ctx.globalAlpha = pa * a * .2 * (o.glow ?? 1); ctx.lineWidth = w * 3; ctx.stroke(); ctx.globalCompositeOperation = 'source-over'; }
  ctx.globalAlpha = pa * a; ctx.strokeStyle = col; ctx.lineWidth = w; ctx.stroke();
  if (o.core !== 0) { ctx.strokeStyle = C.goldHot; ctx.globalAlpha = pa * a * .7; ctx.lineWidth = w * .4; ctx.stroke(); }
  if (o.tip) glow(ctx, p[0], p[1], o.tip, '#ffe0a0', .9 * a);
  ctx.restore(); return p;
};
// 两点之间垂下来的线，带一点风
QC.sag = (x0, y0, x1, y1, sag = 40, t = 0, amp = 6) => (u) => [lerp(x0, x1, u) + Math.sin(u * 7 + t * 1.3) * amp * Math.sin(Math.PI * u) * .5, lerp(y0, y1, u) + Math.sin(Math.PI * u) * sag + Math.sin(u * 9 - t * 2.1) * amp * Math.sin(Math.PI * u)];
// 穿过几个点的光滑曲线
QC.curve = (pts) => { const n = pts.length - 1; return (u) => { const x = clamp(u) * n, i = Math.min(n - 1, Math.floor(x)), f = x - i, g = (k) => pts[clamp(k, 0, n)], a = g(i - 1), b = g(i), c = g(i + 1), d = g(i + 2), h = (q) => .5 * (2 * b[q] + (c[q] - a[q]) * f + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * f * f + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * f ** 3); return [h(0), h(1)]; }; };

// ---------------- 形状 ----------------
const hull = (pts) => { pts = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]); const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]), half = (P) => { const h = []; for (const p of P) { while (h.length > 1 && cr(h[h.length - 2], h[h.length - 1], p) <= 0) h.pop(); h.push(p); } h.pop(); return h; }; return half(pts).concat(half(pts.reverse())); };
// 几个圆 [x, y, r] 的外包形状
const wrap = QC.wrap = (ctx, circles, col) => { const P = []; for (const [x, y, r] of circles) for (let i = 0; i < 20; i++) P.push([x + Math.cos(i / 20 * TAU) * r, y + Math.sin(i / 20 * TAU) * r]); const h = hull(P); ctx.beginPath(); h.forEach((p, i) => i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])); ctx.closePath(); if (col) { ctx.fillStyle = col; ctx.fill(); } };
const limb = QC.limb = (ctx, a, b, ra, rb, col) => wrap(ctx, [[a[0], a[1], ra], [b[0], b[1], rb]], col);
const P2 = QC.poly = (ctx, pts, col) => { ctx.beginPath(); pts.forEach((p, i) => i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])); ctx.closePath(); if (col) { ctx.fillStyle = col; ctx.fill(); } };
QC.circ = (ctx, x, y, r, col) => { ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); };

// ---------------- 人 ----------------
// 头高 = 1，站直约 7.4。角色：me 灰蓝大衣，you 珊瑚红大衣 + 短发，dad 旧军绿 + 鸭舌帽，kid 小时候的我（同一件灰蓝，太大），old 老了的我
const WHO = QC.WHO = {
  me: { face: 'me', coat: C.me, coatD: C.meD, leg: C.trouser, hair: 'short', hairC: C.hair, len: .80, w: 1 },
  you: { face: 'you', coat: C.you, coatD: C.youD, leg: '#2b2a33', hair: 'bob', hairC: '#231a1a', len: .92, w: .88, scarf: '#e9dcc4' },
  dad: { face: 'dad', coat: C.dad, coatD: C.dadD, leg: '#2b2d2a', hair: 'cap', hairC: '#2a2826', len: .42, w: 1.08, cap: '#4a4f45' },
  dadold: { face: 'dadold', old: 1, coat: C.dad, coatD: C.dadD, leg: '#2b2d2a', hair: 'cap', hairC: '#b9b7b0', len: .42, w: 1.02, cap: '#4a4f45' },
  kid: { face: 'kid', coat: C.me, coatD: C.meD, leg: C.trouser, hair: 'bowl', hairC: C.hair, len: .9, w: .95, kid: 1 },
  teen: { face: 'me', coat: '#5f7488', coatD: '#3c4d5e', leg: C.trouser, hair: 'short', hairC: C.hair, len: .42, w: .86 },
  old: { face: 'old', coat: C.me, coatD: C.meD, leg: C.trouser, hair: 'short', hairC: '#b9bcbd', len: .80, w: 1, old: 1 },
  crowd: { face: 'me', coat: '#33424f', coatD: '#26323d', leg: '#1a222b', hair: 'short', hairC: '#12161b', len: .6, w: 1 },
};
const FD = (w) => w.faceId || w.face; // Astra 设计的脸：faces.js
const headNew = (g, w, sway, eye, cut) => { g.save(); if (w.kid) { g.scale(1.16, 1.16); g.translate(0, -.05); } if (cut) { g.beginPath(); g.rect(-1.2, -1.2, 2.4, 1.2 + cut); g.clip(); } window.FACES.side(g, FD(w), { eye, sway }); g.restore(); };
const headSide = (g, w, sway = 0) => { if (window.FACES) { headNew(g, w, clamp(sway, -1, 1), w.eye !== false, .47); return; }   // 原点 = 头中心，朝右，单位 = 头高
  const hc = w.hairC, big = w.kid ? 1.22 : 1; g.save(); g.scale(big, big); if (w.kid) g.translate(0, -.08);
  g.fillStyle = C.skin; g.beginPath(); g.moveTo(.155, -.36); g.bezierCurveTo(.265, -.27, .255, -.16, .258, -.085); g.quadraticCurveTo(.270, -.030, .330, .028); g.quadraticCurveTo(.342, .062, .290, .076);
  g.quadraticCurveTo(.276, .09, .284, .115); g.quadraticCurveTo(.314, .138, .288, .158); g.quadraticCurveTo(.270, .176, .280, .205); g.quadraticCurveTo(.290, .292, .205, .337); g.quadraticCurveTo(.095, .390, -.075, .254); g.lineTo(-.10, .62); g.lineTo(-.34, .62); g.quadraticCurveTo(-.29, .17, -.28, -.06); g.bezierCurveTo(-.29, -.36, -.035, -.49, .155, -.36); g.fill();
  g.fillStyle = C.skinD; g.globalAlpha = .55; g.beginPath(); g.moveTo(.20, .335); g.quadraticCurveTo(.05, .40, -.075, .254); g.lineTo(-.10, .62); g.lineTo(-.22, .62); g.quadraticCurveTo(-.16, .36, .20, .335); g.fill(); g.globalAlpha = 1;
  g.fillStyle = hc;
  if (w.hair === 'bob') { const s = sway * .12; g.beginPath(); g.moveTo(.27, -.13); g.bezierCurveTo(.33, -.40, .12, -.60, -.12, -.585); g.bezierCurveTo(-.46, -.57, -.56, -.24, -.53, .06); g.quadraticCurveTo(-.55 - s * .4, .34, -.60 - s, .47); g.quadraticCurveTo(-.36 - s, .60, -.10 - s * .5, .49); g.quadraticCurveTo(-.005, .28, .012, .10); g.quadraticCurveTo(.03, -.05, .10, -.13); g.quadraticCurveTo(.19, -.10, .27, -.13); g.fill(); }
  else if (w.hair === 'bowl') { g.beginPath(); g.moveTo(.285, -.10); g.bezierCurveTo(.35, -.42, .10, -.60, -.10, -.585); g.bezierCurveTo(-.46, -.56, -.52, -.20, -.43, .10); g.quadraticCurveTo(-.34, .22, -.20, .17); g.quadraticCurveTo(-.11, .04, -.05, -.05); g.quadraticCurveTo(.12, -.06, .285, -.10); g.fill(); }
  else { g.beginPath(); g.moveTo(.24, -.235); g.quadraticCurveTo(.30, -.42, .16, -.53); g.bezierCurveTo(-.02, -.63, -.40, -.57, -.455, -.24); g.quadraticCurveTo(-.47, .05, -.335, .27); g.quadraticCurveTo(-.25, .27, -.215, .17); g.quadraticCurveTo(-.14, .10, -.085, .11); g.lineTo(-.04, -.06); g.quadraticCurveTo(-.02, -.20, .07, -.25); g.quadraticCurveTo(.15, -.20, .24, -.235); g.fill(); }
  if (w.hair === 'cap') { g.fillStyle = w.cap; g.beginPath(); g.moveTo(.50, -.235); g.quadraticCurveTo(.40, -.32, .27, -.34); g.bezierCurveTo(.22, -.62, -.10, -.70, -.30, -.60); g.bezierCurveTo(-.52, -.52, -.55, -.32, -.47, -.16); g.quadraticCurveTo(-.10, -.24, .20, -.225); g.quadraticCurveTo(.36, -.20, .50, -.235); g.fill(); g.fillStyle = 'rgba(0,0,0,.25)'; g.beginPath(); g.moveTo(.50, -.235); g.quadraticCurveTo(.36, -.20, .20, -.225); g.quadraticCurveTo(-.1, -.24, -.47, -.16); g.lineTo(-.475, -.22); g.quadraticCurveTo(-.1, -.31, .27, -.30); g.quadraticCurveTo(.42, -.28, .50, -.235); g.fill(); }
  if (w.big) { g.strokeStyle = 'rgba(40,24,22,.8)'; g.lineCap = 'round'; g.lineWidth = .013; g.beginPath(); if (w.eye) { g.moveTo(.13, -.028); g.quadraticCurveTo(.18, -.062, .235, -.035); g.moveTo(.16, -.012); g.quadraticCurveTo(.19, .0, .225, -.012); } else { g.moveTo(.125, -.018); g.quadraticCurveTo(.175, .014, .23, -.012); } g.stroke(); g.strokeStyle = w.hairC; g.lineWidth = .018; g.globalAlpha = .8; g.beginPath(); g.moveTo(.11, -.115); g.quadraticCurveTo(.18, -.15, .245, -.12); g.stroke(); g.globalAlpha = 1; g.strokeStyle = 'rgba(170,190,210,.16)'; g.lineWidth = .012; for (let i = 0; i < 9; i++) { const q = i / 9; g.beginPath(); g.moveTo(.10 - q * .42, -.54 + q * .06); g.quadraticCurveTo(-.10 - q * .36, -.40 + q * .10, (w.hair === 'bob' ? -.06 : -.12) - q * .30, (w.hair === 'bob' ? .30 : -.05) + q * .05); g.stroke(); } }
  if (w.hair !== 'bob') { g.fillStyle = C.skinD; g.beginPath(); g.ellipse(-.135, .03, .055, .095, .15, 0, TAU); g.fill(); g.fillStyle = C.skin; g.beginPath(); g.ellipse(-.125, .03, .035, .07, .15, 0, TAU); g.fill(); }
  g.restore();
};
const headBig = (g, w, sway = 0) => { if (window.FACES) { headNew(g, w, clamp(sway, -1, 1), !!w.eye, 0); return; }
  const hc = w.hairC, sk = C.skin, sd = C.skinD, bob = w.hair === 'bob', old = w.old, m = bob ? 0 : 1; const face = () => { g.beginPath(); g.moveTo(.02, -.46); g.bezierCurveTo(.165, -.45, .262, -.365, .274 + m * .006, -.240); g.bezierCurveTo(.280 + m * .008, -.175, .270 + m * .008, -.130, .259 + m * .006, -.088); g.bezierCurveTo(.262 + m * .008, -.046, .288 + m * .012, -.004, .313 + m * .016, .030); g.bezierCurveTo(.328 + m * .016, .050, .322 + m * .014, .074, .292 + m * .008, .080); g.bezierCurveTo(.279 + m * .006, .084, .276 + m * .006, .097, .280 + m * .006, .112); g.bezierCurveTo(.304 + m * .004, .119, .310 + m * .004, .136, .287 + m * .005, .149); g.bezierCurveTo(.304 + m * .004, .159, .301 + m * .005, .184, .273 + m * .006, .194); g.bezierCurveTo(.262 + m * .008, .208, .271 + m * .012, .232, .264 + m * .014, .262); g.bezierCurveTo(.250 + m * .014, .312, .196 + m * .008, .335, .132, .328); g.bezierCurveTo(.045, .316, -.040, .268, -.092, .205); g.bezierCurveTo(-.080, .34, -.060, .46, .010, .64); g.lineTo(-.46, .64); g.bezierCurveTo(-.40, .46, -.375, .28, -.37, .06); g.bezierCurveTo(-.38, -.30, -.20, -.47, .02, -.46); g.closePath(); };
  g.fillStyle = sk; face(); g.fill(); g.save(); face(); g.clip(); const gr = g.createLinearGradient(.32, -.1, -.30, .16); gr.addColorStop(0, 'rgba(255,228,204,.20)'); gr.addColorStop(.45, 'rgba(180,120,92,0)'); gr.addColorStop(1, 'rgba(120,72,58,.38)'); g.fillStyle = gr; g.fillRect(-1, -1, 2, 2); g.fillStyle = 'rgba(120,72,56,.40)'; g.beginPath(); g.moveTo(.165, .330); g.bezierCurveTo(.05, .322, -.035, .275, -.092, .205); g.lineTo(-.30, .30); g.lineTo(-.40, .70); g.lineTo(.06, .70); g.bezierCurveTo(-.01, .52, .0, .40, .165, .330); g.fill(); g.fillStyle = 'rgba(216,112,92,.18)'; g.beginPath(); g.ellipse(.160, .085, .082, .055, .1, 0, TAU); g.fill(); g.restore();
  // 单眼皮的杏眼（w.eye 睁着），平眉，嘴
  g.lineCap = 'round'; g.strokeStyle = 'rgba(40,25,23,.94)'; if (w.eye) { g.fillStyle = 'rgba(250,244,236,.9)'; g.beginPath(); g.moveTo(.150, -.018); g.quadraticCurveTo(.195, -.060, .240, -.036); g.quadraticCurveTo(.238, -.010, .222, -.002); g.quadraticCurveTo(.180, .004, .150, -.018); g.fill(); g.fillStyle = '#2b1c1a'; g.beginPath(); g.ellipse(.217, -.026, .0145, .0215, .08, 0, TAU); g.fill(); g.fillStyle = 'rgba(255,255,255,.9)'; g.beginPath(); g.arc(.221, -.034, .005, 0, TAU); g.fill(); g.lineWidth = .013; g.beginPath(); g.moveTo(.144, -.018); g.quadraticCurveTo(.192, -.063, .243, -.038); g.stroke(); if (bob) { g.lineWidth = .008; g.beginPath(); g.moveTo(.240, -.039); g.lineTo(.257, -.048); g.stroke(); } } else { g.lineWidth = .0125; g.beginPath(); g.moveTo(.148, -.026); g.quadraticCurveTo(.190, .006, .238, -.012); g.stroke(); g.lineWidth = .0065; for (let i = 0; i < 3; i++) { const q = i / 2, x = lerp(.198, .238, q); g.beginPath(); g.moveTo(x, -.004 - q * .008); g.lineTo(x + .014, .012 - q * .004); g.stroke(); } }
  g.strokeStyle = old ? '#8f9294' : hc; g.globalAlpha = .80; g.lineWidth = bob ? .015 : .021; g.beginPath(); g.moveTo(.130, -.128); g.quadraticCurveTo(.195, -.152, .258, -.128); g.stroke(); g.globalAlpha = 1; g.strokeStyle = 'rgba(140,60,52,.78)'; g.lineWidth = .009; g.beginPath(); g.moveTo(.287, .149); g.quadraticCurveTo(.262, .154, .240, .146); g.stroke(); g.strokeStyle = 'rgba(150,96,76,.45)'; g.beginPath(); g.moveTo(.282, .040); g.quadraticCurveTo(.264, .062, .280, .078); g.stroke();
  if (old) { g.strokeStyle = 'rgba(122,78,62,.40)'; g.lineWidth = .007; const L = [[.115, -.012, .080, -.022, .060, -.046], [.115, .002, .085, .012, .055, .008], [.236, .094, .198, .142, .206, .204], [.08, -.24, .16, -.255, .256, -.236], [.10, -.285, .17, -.30, .245, -.285]]; for (const l of L) { g.beginPath(); g.moveTo(l[0], l[1]); g.quadraticCurveTo(l[2], l[3], l[4], l[5]); g.stroke(); } }
  if (!bob) { g.fillStyle = sk; g.beginPath(); g.moveTo(-.075, -.055); g.bezierCurveTo(-.095, -.105, -.170, -.100, -.176, -.030); g.bezierCurveTo(-.178, .030, -.150, .050, -.140, .090); g.bezierCurveTo(-.128, .115, -.095, .105, -.088, .065); g.closePath(); g.fill(); g.strokeStyle = 'rgba(130,78,60,.55)'; g.lineWidth = .009; g.beginPath(); g.moveTo(-.085, -.045); g.bezierCurveTo(-.105, -.078, -.152, -.075, -.155, -.025); g.bezierCurveTo(-.156, .012, -.130, .030, -.124, .070); g.stroke(); }
  // 头发
  g.fillStyle = hc; const sw = sway * .10; g.beginPath();
  if (bob) { g.moveTo(.262, -.165); g.bezierCurveTo(.318, -.36, .16, -.545, -.07, -.545); g.bezierCurveTo(-.36, -.55, -.49, -.30, -.475, -.02); g.bezierCurveTo(-.47, .16, -.50, .30, -.535 - sw, .43); g.quadraticCurveTo(-.42 - sw, .49, -.30 - sw, .455); g.quadraticCurveTo(-.23 - sw * .7, .50, -.13 - sw * .5, .435); g.bezierCurveTo(-.055, .33, .012, .20, .022, .055); g.bezierCurveTo(.030, -.03, .055, -.10, .105, -.165); g.quadraticCurveTo(.13, -.115, .125, -.075); g.quadraticCurveTo(.165, -.12, .175, -.185); g.quadraticCurveTo(.215, -.15, .262, -.165); }
  else if (old) { g.moveTo(.165, -.385); g.bezierCurveTo(.10, -.475, -.02, -.520, -.14, -.505); g.bezierCurveTo(-.35, -.475, -.43, -.28, -.405, -.08); g.quadraticCurveTo(-.395, .08, -.335, .205); g.quadraticCurveTo(-.27, .215, -.235, .13); g.quadraticCurveTo(-.215, .06, -.185, .055); g.quadraticCurveTo(-.200, -.075, -.125, -.110); g.quadraticCurveTo(-.085, -.110, -.060, -.045); g.lineTo(-.032, -.035); g.bezierCurveTo(-.030, -.15, .005, -.225, .065, -.265); g.quadraticCurveTo(.085, -.345, .165, -.385); }
  else { g.moveTo(.268, -.275); g.bezierCurveTo(.300, -.40, .235, -.500, .115, -.535); g.bezierCurveTo(-.08, -.585, -.35, -.515, -.415, -.275); g.bezierCurveTo(-.445, -.09, -.40, .08, -.345, .205); g.quadraticCurveTo(-.28, .215, -.240, .13); g.quadraticCurveTo(-.215, .06, -.185, .055); g.quadraticCurveTo(-.200, -.075, -.125, -.110); g.quadraticCurveTo(-.085, -.110, -.058, -.02); g.lineTo(-.030, .03); g.bezierCurveTo(-.022, -.12, .010, -.215, .085, -.265); g.quadraticCurveTo(.135, -.235, .150, -.205); g.quadraticCurveTo(.185, -.260, .268, -.275); } g.closePath(); g.fill();
  g.save(); g.clip(); g.lineWidth = .008; for (let i = 0; i < 26; i++) { const q = i / 25; g.strokeStyle = i % 3 ? (old ? 'rgba(110,118,126,.10)' : 'rgba(150,170,195,.13)') : (old ? 'rgba(255,255,255,.08)' : 'rgba(0,0,0,.35)'); g.beginPath(); g.moveTo(lerp(.24, -.16, q), lerp(-.42, -.56, q)); g.bezierCurveTo(lerp(.10, -.34, q), lerp(-.44, -.46, q), lerp(.02, -.46, q), lerp(-.24, -.16, q), lerp(bob ? .03 : -.04, -.47, q) - (bob ? sw : 0), bob ? lerp(.20, .46, q) : lerp(.0, .20, q)); g.stroke(); } g.restore(); };
// 近景半身侧影：原点 = 头中心，u = 头高
QC.bust = (ctx, who, x, y, u, dir, light, o = {}) => { const w = { ...WHO[who], big: 1, ...(o.w || {}) }, t = o.t ?? M.t; const paint = (g) => { g.save(); g.translate(x, y); g.scale(u * dir, u); g.rotate(o.rot || 0); g.fillStyle = w.coat; g.beginPath(); g.moveTo(-.36, .46); g.bezierCurveTo(-.62, .60, -1.02, .82, -1.16, 1.36); g.bezierCurveTo(-1.26, 1.9, -1.24, 2.7, -1.26, 3.8); g.lineTo(.74, 3.8); g.bezierCurveTo(.78, 2.6, .76, 1.75, .52, 1.20); g.bezierCurveTo(.40, .92, .20, .74, .02, .60); g.closePath(); g.fill(); g.fillStyle = mixHex(w.coat, w.coatD, .5); g.beginPath(); g.moveTo(-.62, .98); g.bezierCurveTo(-.98, 1.10, -1.10, 1.6, -1.08, 2.2); g.bezierCurveTo(-1.06, 2.8, -.98, 3.3, -.98, 3.8); g.lineTo(-.18, 3.8); g.bezierCurveTo(-.14, 2.8, -.16, 1.9, -.30, 1.34); g.bezierCurveTo(-.36, 1.12, -.46, 1.0, -.62, .98); g.fill();
    g.save(); headBig(g, w, (o.wind || 0) + Math.sin(t * 1.4 + x) * .12); g.restore(); if (w.scarf) { g.fillStyle = w.scarf; g.beginPath(); g.moveTo(-.50, .36); g.bezierCurveTo(-.30, .46, -.06, .46, .08, .50); g.bezierCurveTo(.22, .58, .22, .80, .08, .88); g.bezierCurveTo(-.18, .98, -.50, .88, -.62, .72); g.bezierCurveTo(-.70, .58, -.62, .38, -.50, .36); g.fill(); g.beginPath(); g.moveTo(-.06, .80); g.bezierCurveTo(.10, 1.1, .14, 1.5, .12, 1.95); g.lineTo(.42, 1.93); g.bezierCurveTo(.42, 1.45, .34, 1.05, .16, .76); g.fill(); g.strokeStyle = 'rgba(120,104,82,.35)'; g.lineWidth = .02; g.beginPath(); g.moveTo(-.52, .52); g.quadraticCurveTo(-.2, .66, .14, .62); g.moveTo(-.50, .68); g.quadraticCurveTo(-.2, .82, .10, .78); g.stroke(); } else { g.fillStyle = w.coatD; g.beginPath(); g.moveTo(-.44, .36); g.bezierCurveTo(-.30, .50, -.10, .56, .02, .58); g.lineTo(.20, .82); g.bezierCurveTo(.02, .92, -.34, .86, -.60, .66); g.closePath(); g.fill(); g.beginPath(); g.moveTo(.06, .70); g.lineTo(.50, 1.28); g.lineTo(.30, 1.52); g.lineTo(-.02, .92); g.fill(); } g.restore(); };
  if (light) QC.lit(ctx, [x - u * 1.7, y - u * .9, u * 3.4, u * 5], light, paint); else paint(ctx); return { mouth: [x + dir * u * .31, y + u * .15], eye: [x + dir * u * .22, y - u * .01] }; };
QC.headBig = headBig;
QC.headSide = headSide;
const POSE = QC.POSE = {
  stand: () => ({ lean: 0, lF: [.05, .04], lB: [-.07, .02], aF: [.06, .12], aB: [-.10, .14] }),
  walk: (ph, k = 1) => { const s = Math.sin(ph), c = Math.cos(ph); return { lean: .05 * k, lF: [.40 * k * s + .03, .10 + .62 * k * Math.max(0, c) ** 1.3], lB: [-.40 * k * s + .03, .10 + .62 * k * Math.max(0, -c) ** 1.3], aF: [-.34 * k * s, .28], aB: [.34 * k * s, .28] }; },
  run: (ph) => { const s = Math.sin(ph), c = Math.cos(ph); return { lean: .20, lF: [.78 * s + .18, .30 + 1.25 * Math.max(0, c)], lB: [-.78 * s + .18, .30 + 1.25 * Math.max(0, -c)], aF: [-.8 * s, 1.35], aB: [.8 * s, 1.35], hop: .18 * Math.abs(c) }; },
  sit: () => ({ lean: .06, lF: [1.50, 1.45], lB: [1.42, 1.50], aF: [.55, .75], aB: [.5, .8], sit: 1.95 }),
};
QC.mixPose = (a, b, k) => { const o = { ...a }; for (const q of ['lean', 'head', 'hop', 'sit']) if (a[q] !== undefined || b[q] !== undefined) o[q] = lerp(a[q] ?? 0, b[q] ?? 0, k); for (const q of ['lF', 'lB', 'aF', 'aB']) o[q] = [lerp(a[q][0], b[q][0], k), lerp(a[q][1], b[q][1], k)]; return o; };
// 侧面的人。返回手、头、肩的位置（画面坐标）
QC.fig = (ctx, who, x, y, u, dir, pose, light, o = {}) => {
  const w = { ...WHO[who], ...(o.w || {}) }, K = w.kid ? 1 : 0, T = K ? 1.20 : 1.78, S = K ? 1.12 : 1.70, TR = K ? 1.42 : 2.02, A1 = K ? .82 : 1.22, A2 = K ? .74 : 1.10, wind = o.wind ?? 0, t = o.t ?? M.t;
  const leg = (a) => { const kx = Math.sin(a[0]) * T, ky = Math.cos(a[0]) * T, b = a[0] - a[1]; return { k: [kx, ky], f: [kx + Math.sin(b) * S, ky + Math.cos(b) * S], b }; };
  const F = leg(pose.lF), B = leg(pose.lB), low = pose.sit ? pose.sit : Math.max(F.f[1], B.f[1]) + .16, hy = -low - (pose.hop || 0), hx = 0;
  const L = pose.lean || 0, sh = [hx + Math.sin(L) * TR, hy - Math.cos(L) * TR], hd = [sh[0] + Math.sin(L + .12) * .80, sh[1] - Math.cos(L + .12) * (K ? .70 : .74)];
  const arm = (a, sx) => { const s = [sh[0] + sx, sh[1] + .10], e = [s[0] + Math.sin(a[0]) * A1, s[1] + Math.cos(a[0]) * A1], q = a[0] + a[1], h = [e[0] + Math.sin(q) * A2, e[1] + Math.cos(q) * A2]; return { s, e, h, q }; };
  const reachTo = (T, sx) => { const dx = hd[0] + T[0] - (sh[0] + sx), dy = hd[1] + T[1] - (sh[1] + .10), l1 = A1, l2 = A2 + .14, d = clamp(Math.hypot(dx, dy), .2, l1 + l2 - .01), al = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)), be = Math.acos(clamp((l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2), -1, 1)); return [Math.atan2(dx, dy) - al, Math.PI - be]; };
  const AF = arm(pose.tF ? reachTo(pose.tF, 0) : pose.aF, 0), AB = arm(pose.tB ? reachTo(pose.tB, .06) : pose.aB, .06), W0 = w.w, off = (p) => [hx + p[0], hy + p[1]];
  const drawLeg = (g, l, col, sc) => { limb(g, off([0, 0]), off(l.k), .32 - .04 * K, .235 - .03 * K, col); limb(g, off(l.k), off(l.f), .225, .15, col); const f = off(l.f), a = pose.sit ? 0 : clamp(-(l.b) * .55, -.2, .75); g.save(); g.translate(f[0], f[1]); g.rotate(a); g.fillStyle = sc; g.beginPath(); g.moveTo(-.17, -.08); g.lineTo(.14, -.08); g.quadraticCurveTo(.20, .02, .40, .045); g.quadraticCurveTo(.47, .10, .43, .16); g.lineTo(-.18, .16); g.closePath(); g.fill(); g.restore(); };
  const drawArm = (g, A, col, skin) => { const c = Math.cos(A.q), s = Math.sin(A.q), hx2 = A.h[0] + s * .16, hy2 = A.h[1] + c * .16; limb(g, [A.h[0] - s * .1, A.h[1] - c * .1], [hx2, hy2], .10, .125, skin); limb(g, A.s, A.e, .33 * W0, .235, col); limb(g, A.e, A.h, .232, .175, col); };
  const paint = (g) => {
    g.save(); g.translate(x, y); g.scale(u * dir, u);
    if (o.behind) o.behind(g);
    if (!o.noBack) drawArm(g, AB, w.coatD, C.skinD);
    drawLeg(g, B, mixHex(w.leg, '#000000', .25), '#0d1014'); drawLeg(g, F, w.leg, '#14181d');
    // 大衣：下摆跟着两条大腿走
    const at = (l, k) => off([l.k[0] * k, l.k[1] * k]), fl = wind * .22 + Math.sin(t * 2.1 + x) * .02 * (1 + Math.abs(wind));
    const lo = (l) => { const p = at(l, w.len); return [p[0], p[1]]; }; const a = lo(F), b = lo(B), back = Math.min(a[0], b[0]), front = Math.max(a[0], b[0]);
    const sk = pose.sit ? [[hx - .02, hy - .05, .47 * W0], [a[0], a[1] - .02, .36]] : [[hx, hy - .1, .46 * W0], [front + .02, Math.max(a[1], b[1]) - .05, .36 * W0], [back - .10 - fl, Math.max(a[1], b[1]) - .02 - Math.abs(fl) * .3, .34 * W0]];
    wrap(g, sk, w.coat);
    wrap(g, [[sh[0] - .06, sh[1] + .22, .40 * W0], [lerp(sh[0], hx, .5) + .03, lerp(sh[1], hy, .5), .47 * W0], [hx, hy - .02, .46 * W0]], w.coat);
    wrap(g, [[sh[0] - .10, sh[1] - .02, .23], [sh[0] + .06, sh[1] + .06, .25]], w.coat);
    // 背光一侧压暗
    g.save(); g.globalAlpha = .55; wrap(g, sk); g.clip(); g.fillStyle = w.coatD; g.beginPath(); g.ellipse(back - .42, hy + .9, .52, 2.4, -.05, 0, TAU); g.fill(); g.restore();
    // 头
    g.save(); g.translate(hd[0], hd[1]); g.rotate(pose.head || 0); (w.big ? headBig : headSide)(g, w, wind + Math.sin(t * 1.7 + x) * .15); g.restore();
    // 领子 / 围巾
    if (w.scarf) { limb(g, [sh[0] - .20, sh[1] - .22], [sh[0] + .20, sh[1] - .16], .20, .18, w.scarf); const n = 7, sx = sh[0] - .24, sy = sh[1] - .16; g.strokeStyle = w.scarf; g.lineCap = 'round'; g.lineWidth = .24; g.beginPath(); g.moveTo(sx, sy); for (let i = 1; i <= n; i++) { const q = i / n; g.lineTo(sx - q * (.28 + Math.abs(wind) * 1.1) , sy + q * (1.2 - Math.abs(wind) * .75) + Math.sin(t * 3.4 - q * 5) * .13 * q * (.3 + Math.abs(wind))); } g.stroke(); }
    else limb(g, [sh[0] - .17, sh[1] - .20], [sh[0] + .15, sh[1] - .08], .15, .15, w.coatD);
    if (o.front) o.front(g, { AF, AB, sh, hd, hip: [hx, hy] });
    if (!o.noFront) drawArm(g, AF, mixHex(w.coat, '#ffffff', .05), C.skin);
    g.restore();
  };
  const R = 8.6 * u; if (light) QC.lit(ctx, [x - R * .62, y - R - (pose.hop || 0) * u, R * 1.24, R * 1.08], { ...light, dx: light.dx * clamp(u / 46, .5, 2.4), dy: light.dy * clamp(u / 46, .5, 2.4) }, paint); else paint(ctx);
  const pt = (p) => [x + p[0] * u * dir, y + p[1] * u], hp = (A) => pt([A.h[0] + Math.sin(A.q) * .2, A.h[1] + Math.cos(A.q) * .2]);
  return { hF: hp(AF), hB: hp(AB), head: pt(hd), sh: pt(sh), hip: pt([hx, hy]) };
};
// 一步的距离：走路一个周期（TAU）前进多少个头高
QC.STRIDE = 5.3; QC.RUNSTRIDE = 8.6;

// 背面 / 正面的人。o: { view, sit, armL / armR: [a, e]（向外为正）或 { to: [x, y], bend }（手要够到哪，单位头高，原点脚下中间）, tilt, legs, face, noLegs, calves }
const faceFront = (g, w, kind) => {
  const old = w.old, kid = w.kid, ink = '#2b1c1a', ey = kid ? .05 : .018; g.lineCap = 'round'; g.strokeStyle = old ? '#8b8a86' : w.hairC; g.globalAlpha = .82; g.lineWidth = w.hair === 'bob' ? .020 : .028; for (const q of [-1, 1]) { g.beginPath(); g.moveTo(q * .080, ey - .118); g.quadraticCurveTo(q * .155, ey - .140, q * .235, ey - .112); g.stroke(); } g.globalAlpha = 1;
  for (const q of [-1, 1]) { g.strokeStyle = ink; g.lineWidth = .022; g.beginPath(); if (kind === 'smile') { g.moveTo(q * .090, ey + .012); g.quadraticCurveTo(q * .152, ey - .048, q * .218, ey + .010); g.stroke(); } else if (kind === 'closed') { g.moveTo(q * .090, ey - .006); g.quadraticCurveTo(q * .152, ey + .030, q * .218, ey - .008); g.stroke(); } else { g.moveTo(q * .084, ey + .010); g.quadraticCurveTo(q * .150, ey - .040, q * .226, ey - .004); g.stroke(); g.fillStyle = ink; g.beginPath(); g.ellipse(q * .150, ey + .004, .024, kid ? .034 : .027, 0, 0, TAU); g.fill(); g.fillStyle = 'rgba(255,255,255,.85)'; g.beginPath(); g.arc(q * .150 + .008, ey - .008, .0065, 0, TAU); g.fill(); } }
  g.strokeStyle = 'rgba(150,92,70,.55)'; g.lineWidth = .016; g.beginPath(); g.moveTo(-.030, .134); g.quadraticCurveTo(0, .152, .030, .134); g.stroke(); g.fillStyle = 'rgba(214,120,98,.16)'; for (const q of [-1, 1]) { g.beginPath(); g.ellipse(q * .205, .125, .062, .040, 0, 0, TAU); g.fill(); }
  g.strokeStyle = 'rgba(148,66,58,.9)'; g.lineWidth = .020; g.beginPath(); if (kind === 'smile') { g.moveTo(-.078, .232); g.quadraticCurveTo(0, .285, .078, .232); } else if (kind === 'force') { g.moveTo(-.070, .244); g.quadraticCurveTo(0, .258, .074, .234); } else { g.moveTo(-.050, .244); g.quadraticCurveTo(0, .250, .050, .244); } g.stroke();
  if (old) { g.strokeStyle = 'rgba(130,86,66,.42)'; g.lineWidth = .013; for (const q of [-1, 1]) { g.beginPath(); g.moveTo(q * .085, .145); g.quadraticCurveTo(q * .135, .190, q * .118, .250); g.moveTo(q * .245, .0); g.lineTo(q * .285, -.016); g.moveTo(q * .245, .018); g.lineTo(q * .285, .026); g.stroke(); } } };
QC.figFB = (ctx, who, x, y, u, light, o = {}) => {
  const w = { ...WHO[who], ...(o.w || {}) }, W0 = w.w, sit = o.sit ? 1 : 0, K = w.kid ? 1 : 0, hy = K ? -(sit ? 1.35 : 2.42) : -(sit ? 1.95 : 3.55), shy = hy - (K ? 1.42 : 2.02), F1 = K ? .82 : 1.20, F2 = K ? .74 : 1.06, front = o.view === 'front', t = o.t ?? M.t, br = Math.sin(t * 1.4 + x) * .012;
  const S0 = .60 * W0, arm = (a, sd) => { const s = [sd * S0, shy + .24 - br]; if (a && a.to) { const dx = (a.to[0] - s[0]) * sd, dy = a.to[1] - s[1], l1 = F1, l2 = F2 + .14, d = clamp(Math.hypot(dx, dy), .2, l1 + l2 - .01), al = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)), be = Math.acos(clamp((l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2), -1, 1)), b = a.bend ?? 1; a = [Math.atan2(dx, dy) + al * b, -(Math.PI - be) * b]; } const e = [s[0] + sd * Math.sin(a[0]) * F1, s[1] + Math.cos(a[0]) * F1], q = a[0] + a[1], h = [e[0] + sd * Math.sin(q) * F2, e[1] + Math.cos(q) * F2]; return { s, e, h, q, sd }; };
  const AL = arm(o.armL || [.15, -.09], -1), AR = arm(o.armR || [.15, -.09], 1), sleeve = mixHex(w.coat, w.coatD, front ? .26 : .22);
  const dArm = (g, A, dflt) => { if (sit && dflt) { limb(g, A.s, [A.sd * .74 * W0, hy - .62], .24, .20, sleeve); if (front) { limb(g, [A.sd * .74 * W0, hy - .62], [A.sd * .24, hy - .16], .20, .15, sleeve); limb(g, [A.sd * .24, hy - .16], [A.sd * .09, hy - .09], .11, .11, C.skin); } return; }
    const sx = A.sd * Math.sin(A.q), cy = Math.cos(A.q); if (o.open && o.open === A.sd) { g.save(); g.translate(A.h[0] + sx * .1, A.h[1] + cy * .1); g.rotate(Math.atan2(sx, -cy)); QC.palm(g, .27, { flip: A.sd > 0, flat: !front }); g.restore(); } else { limb(g, A.h, [A.h[0] + sx * .17, A.h[1] + cy * .17], .095, .115, C.skin); } limb(g, A.s, A.e, .245, .195, sleeve); limb(g, A.e, A.h, .192, .145, sleeve); };
  const paint = (g) => {
    g.save(); g.translate(x, y); g.scale(u, u);
    if (sit && !o.noLegs) for (const s of [-1, 1]) { limb(g, [s * .27, hy + .2], [s * .29, -.16], .215, .15, w.leg); g.fillStyle = '#0f1317'; g.beginPath(); g.ellipse(s * .30, -.09, .18, .13, 0, 0, TAU); g.fill(); g.fillRect(s * .30 - .19, -.07, .38, .07); }
    if (!sit && !o.noLegs) for (const s of [-1, 1]) { const st = o.legs ? o.legs[s < 0 ? 0 : 1] : 0, lx = s * .25 * W0; limb(g, [s * .22 * W0, hy + .2], [lx, -.16 - Math.max(0, st) * .9], .275, .15, w.leg); g.fillStyle = '#0f1317'; g.beginPath(); g.ellipse(lx + s * .02, -.09 - Math.max(0, st) * .9, .17, .115, 0, 0, TAU); g.fill(); }
    const hem = sit ? hy + .30 : hy + w.len * (K ? 1.20 : 1.78), bw = .72 * W0; const raisedL = o.armL && (o.armL.to || o.armL[0] > 1), raisedR = o.armR && (o.armR.to || o.armR[0] > 1); if (!raisedL && !front) dArm(g, AL, !o.armL); if (!raisedR && !front) dArm(g, AR, !o.armR);
    g.fillStyle = w.coat; g.beginPath(); g.moveTo(-.17, shy - .20); g.bezierCurveTo(-.34 * W0, shy - .04, -.62 * W0, shy - .02, -.76 * W0, shy + .20); g.bezierCurveTo(-.80 * W0, shy + .52, -.60 * W0, lerp(shy, hy, .57), -.58 * W0, hy - .45); g.bezierCurveTo(-.60 * W0, hy, -bw, hem - .4, -bw, hem); g.quadraticCurveTo(0, hem + .10, bw, hem); g.bezierCurveTo(bw, hem - .4, .60 * W0, hy, .58 * W0, hy - .45); g.bezierCurveTo(.60 * W0, lerp(shy, hy, .57), .80 * W0, shy + .52, .76 * W0, shy + .20); g.bezierCurveTo(.62 * W0, shy - .02, .34 * W0, shy - .04, .17, shy - .20); g.closePath(); g.fill();
    g.strokeStyle = w.coatD; g.lineWidth = .040; g.lineCap = 'round';
    if (!front) { g.beginPath(); g.moveTo(0, hy + .1); g.lineTo(0, hem); g.stroke(); g.globalAlpha = .6; g.beginPath(); g.moveTo(-.36 * W0, hy - .42); g.quadraticCurveTo(0, hy - .35, .36 * W0, hy - .42); g.stroke(); g.globalAlpha = 1; }
    else { g.beginPath(); g.moveTo(.03, shy + .95); g.lineTo(.03, hem); g.stroke(); g.fillStyle = w.coatD; for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(.15, shy + (K ? .95 : 1.2) + i * (K ? .36 : .5), .042, 0, TAU); g.fill(); } QC.poly(g, [[-.17, shy - .16], [.03, shy + .92], [-.30, shy + .58], [-.36, shy + .02]], mixHex(w.coat, w.coatD, .55)); QC.poly(g, [[.17, shy - .16], [.03, shy + .92], [.34, shy + .58], [.36, shy + .02]], mixHex(w.coat, w.coatD, .40)); if (!w.scarf) QC.poly(g, [[-.13, shy - .20], [.13, shy - .20], [.03, shy + .55]], w.shirt || '#c9c6b8'); }
    if (o.mid) o.mid(g, { shy, hy });
    if (raisedL || front) dArm(g, AL, !o.armL); if (raisedR || front) dArm(g, AR, !o.armR);
    const hx = (o.tilt || 0) * .55, hyy = shy - .74; if (o.head !== 0) { limb(g, [0, shy - .20], [hx * .6, shy - .46], .165, .155, C.skinD); g.save(); g.translate(hx, hyy); g.rotate((o.tilt || 0) * .7); const big = w.kid ? 1.16 : 1; g.scale(big, big); const nf = front && window.FACES;
    if (nf) { if (o.face !== 'none') window.FACES.front(g, FD(w), { expr: o.face || (sit ? 'calm' : 'calm') }); }
    else if (front) {
      g.fillStyle = w.hairC; if (w.hair === 'bob') { g.beginPath(); g.moveTo(-.42, .40); g.bezierCurveTo(-.56, -.2, -.42, -.60, 0, -.60); g.bezierCurveTo(.42, -.60, .56, -.2, .42, .40); g.closePath(); g.fill(); }
      else { g.fillStyle = C.skin; g.beginPath(); g.ellipse(-.335, .03, .05, .09, 0, 0, TAU); g.ellipse(.335, .03, .05, .09, 0, 0, TAU); g.fill(); }
      g.fillStyle = C.skin; g.beginPath(); g.moveTo(-.330, -.12); g.bezierCurveTo(-.350, .19, -.235, .395, 0, .405); g.bezierCurveTo(.235, .395, .350, .19, .330, -.12); g.bezierCurveTo(.30, -.5, -.30, -.5, -.325, -.12); g.fill(); if (u >= 50 || o.face) faceFront(g, w, o.face || 'calm');
      g.fillStyle = w.hairC; g.beginPath(); g.moveTo(-.36, -.02); g.bezierCurveTo(-.47, -.58, -.10, -.61, .02, -.59); g.bezierCurveTo(.42, -.59, .44, -.28, .36, -.02); g.quadraticCurveTo(.33, -.20, .22, -.25); g.quadraticCurveTo(-.05, -.18, -.24, -.26); g.quadraticCurveTo(-.33, -.18, -.36, -.02); g.fill();
    } else {
      g.fillStyle = C.skinD; if (w.hair !== 'bob') { g.beginPath(); g.ellipse(-.34, .05, .05, .09, 0, 0, TAU); g.ellipse(.34, .05, .05, .09, 0, 0, TAU); g.fill(); }
      g.fillStyle = w.hairC; g.beginPath(); if (w.hair === 'bob') { g.moveTo(-.47, .42); g.bezierCurveTo(-.55, -.20, -.42, -.58, 0, -.58); g.bezierCurveTo(.42, -.58, .55, -.20, .47, .42); g.quadraticCurveTo(0, .54, -.47, .42); } else { g.moveTo(-.25, .26); g.bezierCurveTo(-.46, -.04, -.41, -.58, 0, -.58); g.bezierCurveTo(.41, -.58, .46, -.04, .25, .26); g.quadraticCurveTo(0, .36, -.25, .26); } g.fill();
    }
    if (!nf && w.hair === 'cap') { g.fillStyle = w.cap; g.beginPath(); g.moveTo(-.43, -.12); g.bezierCurveTo(-.54, -.62, .54, -.62, .43, -.12); g.quadraticCurveTo(0, front ? -.02 : -.20, -.43, -.12); g.fill(); if (front) { g.fillStyle = 'rgba(0,0,0,.35)'; g.beginPath(); g.moveTo(-.38, -.14); g.quadraticCurveTo(0, .06, .38, -.14); g.quadraticCurveTo(0, -.12, -.38, -.14); g.fill(); } }
    g.restore(); }
    if (w.scarf) { limb(g, [-.21, shy - .22], [.21, shy - .22], .17, .17, w.scarf); if (!front) limb(g, [.14, shy - .08], [.20 + Math.sin(t * 1.9) * .04, shy + .85], .14, .12, w.scarf); else limb(g, [-.14, shy - .08], [-.17, shy + .74], .13, .115, w.scarf); }
    else if (!front) limb(g, [-.17, shy - .22], [.17, shy - .22], .135, .135, w.coatD);
    if (o.top) o.top(g, { shy, hy });
    g.restore();
  };
  const R = 8.4 * u; if (light) QC.lit(ctx, [x - R * .55, y - R, R * 1.1, R * 1.04], { ...light, dx: light.dx * clamp(u / 46, .5, 2.4), dy: light.dy * clamp(u / 46, .5, 2.4) }, paint); else paint(ctx);
  const pt = (p) => [x + p[0] * u, y + p[1] * u]; return { hL: pt(AL.h), hR: pt(AR.h), head: pt([0, shy - .74]), sh: pt([0, shy]) };
};
// 俯视：仰面躺着的人。原点 = 头中心，身体朝 +x
QC.lying = (ctx, who, x, y, u, ang, light, o = {}) => {
  const w = WHO[who], t = o.t ?? M.t, br = 1 + Math.sin(t * 1.5 + (who === 'you' ? 1.4 : 0)) * .012;
  const paint = (g) => {
    g.save(); g.translate(x, y); g.rotate(ang); g.scale(u, u);
    g.save(); if (w.kid) { g.translate(.18, 0); g.scale(.66, .86); }
    if (o.hang) for (const s of [-1, 1]) { const kx = 4.86 + (s > 0 ? .12 : 0); g.fillStyle = '#0d1115'; g.beginPath(); g.ellipse(kx + .74, s * .34, .22, .17, 0, 0, TAU); g.fill(); limb(g, [kx, s * .32], [kx + .52, s * .34], .22, .16, mixHex(w.leg, '#000000', .35)); limb(g, [3.4, s * .26], [kx, s * .32], .30, .25, w.leg); }
    else for (const s of [-1, 1]) { limb(g, [3.4, s * .26], [5.1 + (s > 0 ? .1 : 0), s * .30], .30, .24, w.leg); limb(g, [5.1, s * .30], [6.6, s * .26 + (o.cross ? -s * .2 : 0)], .24, .17, w.leg); g.fillStyle = '#12161b'; g.beginPath(); g.ellipse(6.82, s * .28 + (o.cross ? -s * .2 : 0), .24, .16, 0, 0, TAU); g.fill(); }
    g.save(); g.scale(1, br); g.fillStyle = w.coat; g.beginPath(); g.moveTo(.62, -.22); g.bezierCurveTo(.70, -.62, .8, -.86 * w.w, 1.1, -.90 * w.w); g.bezierCurveTo(1.9, -.80, 2.6, -.68, 3.1, -.72); g.lineTo(2.9 + w.len * 1.6, -.80); g.quadraticCurveTo(3.05 + w.len * 1.6, 0, 2.9 + w.len * 1.6, .80); g.lineTo(3.1, .72); g.bezierCurveTo(2.6, .68, 1.9, .80, 1.1, .90 * w.w); g.bezierCurveTo(.8, .86 * w.w, .70, .62, .62, .22); g.fill();
    g.strokeStyle = w.coatD; g.lineWidth = .05; g.beginPath(); g.moveTo(1.35, .02); g.lineTo(2.9 + w.len * 1.6, .06); g.stroke(); g.fillStyle = w.coatD; for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(1.7 + i * .55, -.12, .055, 0, TAU); g.fill(); } P2(g, [[.66, -.20], [1.40, .02], [.66, .20], [.78, .46], [1.55, .02], [.78, -.46]], w.coatD); g.restore();
    // 两只手叠在肚子上；o.reach：一只手举过头顶去够另一个人
    const arm = (s, e, h) => { limb(g, h, [lerp(e[0], h[0], 1.14), lerp(e[1], h[1], 1.14)], .11, .13, C.skin); limb(g, s, e, .30, .24, mixHex(w.coat, '#ffffff', .05)); limb(g, e, h, .235, .17, mixHex(w.coat, '#ffffff', .05)); };
    arm([1.10, .70], [2.2, 1.0], [2.62, .16]); if (o.reach) arm([1.10, -.70], [.25, -1.18 - .1 * o.reach], [-.78 * o.reach - .1, -1.02]); else arm([1.10, -.70], [2.2, -1.0], [2.72, -.10]);
    if (w.scarf) limb(g, [.60, -.22], [.60, .22], .20, .20, w.scarf); else limb(g, [.62, -.2], [.62, .2], .12, .12, w.coatD);
    g.restore(); if (w.kid) g.scale(1.16, 1.16);
    if (window.FACES) { g.save(); g.rotate(-Math.PI / 2); window.FACES.front(g, FD(w), { expr: o.expr || 'calm' }); g.restore(); g.restore(); return; }
    // 头：脸朝上
    g.fillStyle = w.hairC; g.beginPath(); if (w.hair === 'bob') { g.moveTo(.30, -.52); g.bezierCurveTo(-.2, -.78, -.78, -.60, -.74, 0); g.bezierCurveTo(-.78, .60, -.2, .78, .30, .52); g.bezierCurveTo(.0, .3, .0, -.3, .30, -.52); } else { g.moveTo(.06, -.42); g.bezierCurveTo(-.3, -.56, -.62, -.40, -.61, 0); g.bezierCurveTo(-.62, .40, -.3, .56, .06, .42); } g.fill();
    g.fillStyle = C.skin; g.beginPath(); g.moveTo(-.16, -.36); g.bezierCurveTo(.22, -.36, .46, -.20, .47, 0); g.bezierCurveTo(.46, .20, .22, .36, -.16, .36); g.bezierCurveTo(-.46, .30, -.46, -.30, -.16, -.36); g.fill();
    g.fillStyle = w.hairC; g.beginPath(); g.moveTo(-.05, -.42); g.bezierCurveTo(-.5, -.55, -.62, -.2, -.60, .05); g.bezierCurveTo(-.58, .45, -.3, .5, -.05, .42); g.quadraticCurveTo(-.22, .15, -.20, .02); g.quadraticCurveTo(-.26, -.2, -.05, -.42); g.fill();
    g.fillStyle = C.skinD; g.globalAlpha = .5; g.beginPath(); g.ellipse(.17, .0, .09, .035, 0, 0, TAU); g.fill(); g.globalAlpha = 1;
    g.restore();
  };
  const R = 8 * u; QC.lit(ctx, [x - R, y - R, 2 * R, 2 * R], light, paint);
};

// ---------------- 手（特写） ----------------
const finger = (g, x, y, a, len, r, curl, col, line) => { const k = [x + Math.cos(a) * len * .52, y + Math.sin(a) * len * .52], e = [k[0] + Math.cos(a + curl) * len * .48, k[1] + Math.sin(a + curl) * len * .48]; if (line) { limb(g, [x, y], k, r + .018, r * .95 + .018, line); limb(g, k, e, r * .95 + .018, r * .78 + .018, line); } limb(g, [x, y], k, r, r * .95, col); limb(g, k, e, r * .95, r * .78, col); return e; };
QC.finger = finger;
// 张开的手掌，手指朝上，原点 = 手腕，单位 ≈ 手掌长；close 0 张开 → 1 握拳
QC.palm = (g, s = 1, o = {}) => {
  const cl = o.close ?? 0, sp = o.spread ?? 1, sk = o.skin || C.skin, ln = o.line === undefined ? C.skinD : o.line; g.save(); g.scale(s * (o.flip ? -1 : 1), s);
  const palmBody = () => { wrap(g, [[-.24, -.05, .20], [.24, -.05, .20], [-.30, -.78, .16], [.32, -.80, .14]], sk); wrap(g, [[-.17, .5, .22], [.17, .5, .22], [-.2, 0, .2], [.2, 0, .2]], sk); };
  const thumb = () => finger(g, .34, -.30, lerp(-.75, -1.9, cl) + (1 - sp) * -.4, .72, .125, lerp(-.25, -.9, cl), sk, ln);
  const F = [[.31, -.86, .13, .78], [.105, -.92, .02, .90], [-.105, -.90, -.08, .84], [-.29, -.82, -.22, .64]];
  for (const [x, y, a, l] of F) finger(g, x, y, -Math.PI / 2 + a * sp * 1.25, l * lerp(1, .42, cl), .112, 0, sk, ln); palmBody(); thumb(); wrap(g, [[.10, -.22, .22], [.30, -.30, .12]], sk);
  if (o.flat) { g.restore(); return; } g.globalAlpha *= .35; g.strokeStyle = C.skinD; g.lineWidth = .025; g.beginPath(); g.moveTo(.30, -.55); g.quadraticCurveTo(-.05, -.62, -.34, -.45); g.moveTo(.26, -.42); g.quadraticCurveTo(-.1, -.25, -.12, .0); g.stroke(); g.restore();
};
// 朝 +x 伸出去的手（手背朝观众），原点 = 指根。o: curl 手指弯、sleeve 袖子颜色、armLen
QC.reach = (g, s, o = {}) => {
  const c = o.curl ?? .1, sk = o.skin || C.skin, ln = C.skinD, L = o.armLen ?? 9; g.save(); g.scale(s, s * (o.flipY ? -1 : 1));
  if (!o.thumbLast) finger(g, -.62, -.30, -.30 + (o.thumb ?? 0), .74, .135, .18, sk, null);
  const F = [[-.02, -.30, -.09, .86], [.04, -.10, -.02, .97], [.02, .11, .05, .91], [-.05, .30, .13, .72]]; const tips = [];
  for (let i = 3; i >= 0; i--) { const [x, y, a, l] = F[i]; tips[i] = finger(g, x, y, a + c * .35, l, .108, c, sk, ln); }
  wrap(g, [[-.10, -.25, .16], [-.08, .24, .16], [-.98, -.14, .20], [-.98, .16, .20]], sk); limb(g, [-.95, 0], [-1.6, 0], .29, .25, sk);
  g.fillStyle = ln; g.globalAlpha = .4; for (let i = 0; i < 4; i++) { g.beginPath(); g.ellipse(F[i][0] - .04, F[i][1], .05, .035, 0, 0, TAU); g.fill(); } g.globalAlpha = 1;
  if (o.thumbLast) finger(g, -.62, -.16, -.12 + (o.thumb ?? 0), .74, .135, .18, sk, ln);
  const cl = o.sleeve || C.me, cd = o.sleeveD || C.meD; wrap(g, [[-1.75, 0, .42], [-L, o.drop ?? .6, .95]], cl); g.fillStyle = cd; g.beginPath(); g.ellipse(-1.62, 0, .10, .44, 0, 0, TAU); g.fill();
  g.strokeStyle = cd; g.lineWidth = .04; g.beginPath(); g.moveTo(-2.4, -.35); g.quadraticCurveTo(-2.2, 0, -2.5, .42); g.moveTo(-3.6, -.45); g.quadraticCurveTo(-3.3, .1, -3.7, .6); g.stroke();
  g.restore(); return tips;
};

// ---------------- 歌词：一行宋体，底下有一根线跟着唱词走 ----------------
const GS = {}; const gspr = (ch, px, font, fill, shadow, blur) => {
  const key = ch + px + font + fill + shadow; if (GS[key]) return GS[key]; const pad = Math.ceil(px * .4), c = mkc(px + pad * 2, px + pad * 2), g = c.getContext('2d'); g.font = `${px}px "${font}", serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; const cx = c.width / 2, cy = c.height / 2 + px * .02;
  if (shadow) { g.shadowColor = shadow; g.shadowBlur = px * .30; g.fillStyle = shadow; g.fillText(ch, cx, cy); g.shadowBlur = px * .1; g.fillText(ch, cx, cy); g.shadowColor = 'transparent'; g.shadowBlur = 0; } g.fillStyle = fill; g.fillText(ch, cx, cy); return (GS[key] = c); };
const TONE = QC.TONE = { light: { fill: '#f7f1e4', sh: 'rgba(8,14,22,.62)', th: C.gold }, ink: { fill: '#1d2731', sh: 'rgba(240,240,232,.75)', th: '#a8652c' }, warm: { fill: '#fff4dc', sh: 'rgba(52,38,16,.7)', th: '#ffd27a' } };
QC.LY = {};
// LY[n] = { rows: ['示例甲', '示例乙'], x, y, px, tone, align: 'l'|'c'|'r', v 竖排, indent, hold }
QC.lyrics = (ctx, t) => {
  const Ls = M.song.lines; for (let li = 0; li < Ls.length; li++) {
    const L = Ls[li], cf = QC.LY[L.n]; if (!cf) continue; const nx = Ls[li + 1], endBy = nx ? nx.t0 - .04 : 1e9, end = Math.min(endBy, L.t1 + (cf.hold ?? 1.2) + .5), fd = clamp(end - L.t1, .14, .5); if (t < L.t0 - .1 || t > end) continue;
    const ex = clamp((t - (end - fd)) / fd), tn = TONE[cf.tone || 'light'], px = cf.px ?? 118, font = 'NotoSerifSC-700', lead = cf.lead ?? 1.10, rows = cf.rows, pad = Math.ceil(px * .4); let j = 0, amax = 0; const pa = ctx.globalAlpha;
    rows.forEach((row, ri) => {
      const R = [...row], len = (R.length - 1) * px * lead, al = cf.align || 'l'; let x0, y0; if (cf.v) { x0 = cf.x - ri * px * 1.32; y0 = cf.y + ri * px * (cf.indent ?? .8) + px / 2; } else { x0 = cf.x + (al === 'l' ? px / 2 : al === 'c' ? -len / 2 : -len - px / 2) + ri * px * (cf.indent ?? 0); y0 = cf.y + ri * px * (cf.gap ?? 1.42); }
      let prog = -1, ta = 0; R.forEach((ch, i) => {
        const c = L.chars[j++]; if (!c) return; const age = t - c.t; if (age < -.06) return; const nxT = L.chars[j] && i < R.length - 1 ? L.chars[j].t : c.t + .45; prog = i + clamp((t - c.t) / Math.max(.12, Math.min(nxT - c.t, .8))); const on = clamp((age + .06) / .38), a = ease.out2(on) * (1 - ex), dy = (1 - ease.out3(on)) * px * .16;
        const sx = cf.v ? x0 : x0 + i * px * lead, sy = cf.v ? y0 + i * px * lead : y0, im = gspr(ch, px, font, tn.fill, tn.sh); ctx.globalAlpha = pa * a; ctx.drawImage(im, sx - px / 2 - pad, sy - px / 2 - pad + dy - ex * 8); amax = Math.max(amax, a); ta = 1;
        const wet = 1 - clamp(age / .7); if (wet > .01) glow(ctx, sx, sy, px * .8, '#ffd9a0', .16 * wet * (1 - ex));
      });
      // 线
      if (ta && prog > 0) { const lw = Math.min(prog, R.length) * px * lead - px * .1, vib = M.pulse('kick', { decay: .34 }) * 5.5, wob = (u) => (Math.sin(u * 5 + t * 1.6 + ri) * 2.0 + Math.sin(u * Math.PI * 3) * Math.sin(t * 46) * vib * Math.sin(Math.PI * u)) * (1 - ex * .5); const f = cf.v ? (u) => [x0 + px * .72 + wob(u), y0 - px * .5 + u * lw] : (u) => [x0 - px * .5 + u * lw, y0 + px * .74 + wob(u)]; ctx.globalAlpha = pa; QC.thread(ctx, f, { from: ex * .98, w: 2.4, col: tn.th, a: (1 - ex), n: 40, glow: cf.tone === 'ink' ? 0 : 1, core: cf.tone === 'ink' ? 0 : 1, tip: prog < R.length - .02 ? 16 : 0 }); }
    });
    ctx.globalAlpha = pa; if (amax > .02) M.logLyric(L.n, px, amax, L.text);
  }
};
// 把 f 画的东西按脚底 y 翻下去，带水纹，越远越淡
let mir; QC.mirror = (ctx, y, f, o = {}) => { const m = ctx.getTransform(), S = m.a, dep = o.depth ?? 330, cw = Math.round(W * .5), chh = Math.ceil(dep * .5) + 4; if (!mir) mir = mkc(cw, 400); const g = mir.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, mir.width, mir.height); g.setTransform(.5, 0, 0, -.5, 0, y * .5); f(g); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'destination-out'; const gr = g.createLinearGradient(0, 0, 0, chh); gr.addColorStop(0, `rgba(0,0,0,${o.near ?? .25})`); gr.addColorStop(1, 'rgba(0,0,0,1)'); g.fillStyle = gr; g.fillRect(0, 0, cw, mir.height);
  const pa = ctx.globalAlpha, t = M.t; ctx.globalAlpha = pa * (o.a ?? .5); for (let i = 0; i < dep; i += 4) ctx.drawImage(mir, 0, i * .5, cw, 2, Math.sin(i * .09 + t * 2.0) * (1 + i * .018) + Math.sin(i * .23 - t * 2.9) * 1.2, y + i, W, 4.3); ctx.globalAlpha = pa; };
QC.txt = (ctx, s, x, y, px, o = {}) => { ctx.save(); ctx.font = `${px}px "${o.font || 'NotoSerifSC-700'}", serif`; ctx.textAlign = o.align || 'center'; ctx.textBaseline = 'middle'; ctx.globalAlpha *= o.a ?? 1; ctx.fillStyle = o.fill || '#f7f1e4'; if (o.rot) { ctx.translate(x, y); ctx.rotate(o.rot); ctx.fillText(s, 0, 0); } else ctx.fillText(s, x, y); ctx.restore(); };
})();
