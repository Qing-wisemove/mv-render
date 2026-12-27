/* 有桃花 · 零件：人物（他 / 她 / 众人）、灯笼、鱼灯、光之锦鲤 */
(() => {
'use strict';
const M = MV.M, W = 1920, H = 1080, TAU = Math.PI * 2, TH = window.TH, P = TH.P;
const { clamp, lerp, smooth, hash, ease } = M, { glow, blob, rgba, mix } = TH;

// ---------------- 灯笼 ----------------
TH.lanRound = (ctx, x, y, r, o = {}) => {
  const col = o.col || P.hot, a = o.a ?? 1, t = o.t ?? M.t, fl = .88 + .12 * Math.sin(t * 9 + (o.seed ?? 0) * 3) * Math.sin(t * 5.3 + (o.seed ?? 0));
  glow(ctx, x, y, r * (o.glowR ?? 4.2), col, .5 * a * fl);
  ctx.save();
  const g = ctx.createRadialGradient(x, y + r * .15, r * .1, x, y, r * 1.05); g.addColorStop(0, mix(col, '#fff6d8', .2 + .65 * a)); g.addColorStop(.55, mix('#40140e', col, .35 + .65 * a)); g.addColorStop(1, mix('#2a0c0a', col, .25 + .5 * a));
  ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(x, y, r, r * .9, 0, 0, TAU); ctx.fill();
  ctx.strokeStyle = 'rgba(60,10,6,.45)'; ctx.lineWidth = Math.max(.6, r * .05); for (const k of [-.55, 0, .55]) { ctx.beginPath(); ctx.ellipse(x, y, Math.abs(k) * r + r * .02, r * .9, 0, 0, TAU); ctx.stroke(); }
  ctx.fillStyle = '#2a1a0c'; ctx.fillRect(x - r * .42, y - r * 1.02, r * .84, r * .2); ctx.fillRect(x - r * .36, y + r * .84, r * .72, r * .18);
  if (!o.noTassel) { const sw = Math.sin(t * 2.4 + (o.seed ?? 0)) * r * .25; ctx.strokeStyle = mix(col, '#a01810', .5); ctx.lineWidth = Math.max(1, r * .16); ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x, y + r); ctx.quadraticCurveTo(x, y + r * 1.5, x + sw, y + r * 2.1); ctx.stroke(); }
  ctx.restore();
};
// 宫灯：阔气人家的
TH.lanPalace = (ctx, x, y, s, o = {}) => {
  const t = o.t ?? M.t, a = o.a ?? 1, col = o.col || P.gold; glow(ctx, x, y, s * 3.6, col, .5 * a);
  ctx.save(); ctx.translate(x, y); ctx.rotate(Math.sin(t * 1.8 + (o.seed ?? 0)) * .05);
  ctx.fillStyle = '#3a240c'; ctx.beginPath(); ctx.moveTo(-s * .75, -s * .95); ctx.lineTo(s * .75, -s * .95); ctx.lineTo(s * .5, -s * .72); ctx.lineTo(-s * .5, -s * .72); ctx.fill(); ctx.fillRect(-s * .5, s * .7, s, s * .16);
  const g = ctx.createLinearGradient(-s * .5, 0, s * .5, 0); g.addColorStop(0, mix(col, '#a04a10', .45)); g.addColorStop(.5, mix(col, '#fffbe0', .6 * a)); g.addColorStop(1, mix(col, '#a04a10', .45));
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(-s * .5, -s * .72); ctx.lineTo(s * .5, -s * .72); ctx.lineTo(s * .6, 0); ctx.lineTo(s * .5, s * .7); ctx.lineTo(-s * .5, s * .7); ctx.lineTo(-s * .6, 0); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = 'rgba(90,40,8,.6)'; ctx.lineWidth = Math.max(1, s * .05); ctx.beginPath(); ctx.moveTo(-s * .2, -s * .72); ctx.lineTo(-s * .22, s * .7); ctx.moveTo(s * .2, -s * .72); ctx.lineTo(s * .22, s * .7); ctx.stroke();
  ctx.strokeStyle = '#c8321f'; ctx.lineWidth = Math.max(1, s * .09); ctx.lineCap = 'round';
  for (const k of [-.72, .72, 0]) { const sw = Math.sin(t * 2.6 + k * 3) * s * .12; ctx.beginPath(); ctx.moveTo(k * s, k ? -s * .9 : s * .86); ctx.quadraticCurveTo(k * s, (k ? -s * .3 : s * 1.3), k * s + sw, k ? s * .1 : s * 1.8); ctx.stroke(); }
  ctx.restore();
};
// 孔明灯：text 竖着写诗，或 fish = 只画了一条歪歪的鱼
TH.lanSky = (ctx, x, y, s, o = {}) => {
  const a = o.a ?? 1, t = o.t ?? M.t, lit = o.lit ?? 1; glow(ctx, x, y + s * .3, s * 3.2, P.warm, .45 * a * lit);
  ctx.save(); ctx.globalAlpha *= a; ctx.translate(x, y); ctx.rotate(o.rot ?? Math.sin(t * .9 + (o.seed ?? 0)) * .05);
  const g = ctx.createLinearGradient(0, -s, 0, s * .9); g.addColorStop(0, mix('#6a3a22', '#ffcf8a', lit)); g.addColorStop(.6, mix('#7a4426', '#ffe9b8', lit)); g.addColorStop(1, mix('#8a4a26', '#fff6d8', lit));
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(-s * .62, -s * .78); ctx.quadraticCurveTo(0, -s * 1.08, s * .62, -s * .78); ctx.quadraticCurveTo(s * .7, 0, s * .44, s * .85); ctx.lineTo(-s * .44, s * .85); ctx.quadraticCurveTo(-s * .7, 0, -s * .62, -s * .78); ctx.fill();
  if (o.text) { ctx.font = `${s * .42}px "MaShanZheng"`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = 'rgba(120,40,10,.85)'; [...o.text].slice(0, 3).forEach((ch, i) => ctx.fillText(ch, 0, -s * .42 + i * s * .44)); }
  if (o.fish) { ctx.strokeStyle = 'rgba(150,40,20,.85)'; ctx.lineWidth = s * .06; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(s * .3, 0); ctx.quadraticCurveTo(0, -s * .32, -s * .2, 0); ctx.quadraticCurveTo(0, s * .3, s * .3, 0); ctx.moveTo(-s * .2, 0); ctx.lineTo(-s * .38, -s * .16); ctx.moveTo(-s * .2, 0); ctx.lineTo(-s * .38, s * .16); ctx.stroke(); ctx.fillStyle = 'rgba(150,40,20,.85)'; ctx.beginPath(); ctx.arc(s * .14, -s * .05, s * .04, 0, TAU); ctx.fill(); }
  ctx.restore();
  if (lit > .05) glow(ctx, x, y + s * .8, s * .7, P.flame, .8 * a * lit);
};
// 荷花灯：水上漂的
TH.lanLotus = (ctx, x, y, s, o = {}) => {
  const a = o.a ?? 1, sun = o.sun ?? 0, t = o.t ?? M.t, bobY = Math.sin(t * 1.5 + (o.seed ?? 0)) * s * .08;
  const c0 = mix('#ff9ebb', '#ff3b2e', sun), c1 = mix('#ffd6e2', '#ff8a5a', sun);
  glow(ctx, x, y + bobY - s * .3, s * (2.6 + sun), mix(P.warm, '#ff5a3a', sun), (.4 + .3 * sun) * a);
  ctx.save(); ctx.translate(x, y + bobY);
  for (const [dx, rot, sc] of [[-.62, -.55, .8], [.62, .55, .8], [-.3, -.25, .95], [.3, .25, .95], [0, 0, 1.05]]) {
    ctx.save(); ctx.translate(dx * s, 0); ctx.rotate(rot); const g = ctx.createLinearGradient(0, 0, 0, -s * sc); g.addColorStop(0, c1); g.addColorStop(1, c0);
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(0, 0); ctx.bezierCurveTo(-s * .34, -s * .3, -s * .26, -s * .8 * sc, 0, -s * sc); ctx.bezierCurveTo(s * .26, -s * .8 * sc, s * .34, -s * .3, 0, 0); ctx.fill(); ctx.restore();
  }
  ctx.restore(); glow(ctx, x, y + bobY - s * .35, s * .6, P.flame, .85 * a);
};

// ---------------- 鱼灯：分节的纸鲤鱼，里头一苗烛火（他的真心） ----------------
const FP = [[150, 0], [140, 26], [122, 43], [100, 50], [70, 54], [10, 50], [-45, 40], [-95, 24]];
const fhh = (x) => { for (let i = 0; i < FP.length - 1; i++) { const [x0, h0] = FP[i], [x1, h1] = FP[i + 1]; if (x <= x0 && x >= x1) return lerp(h0, h1, (x0 - x) / (x0 - x1)); } return x > 150 ? 0 : 24; };
const SEG = [[70, 150], [10, 70], [-45, 10], [-95, -45]];
const SCALES = (() => { const a = []; let idx = 0; for (let r = 0; r < 6; r++) { const yy = -40 + r * 17; for (let c = 0; c < 9; c++) { const xx = 62 - c * 20 - (r % 2) * 10; if (xx < -92) continue; if (Math.abs(yy) < fhh(xx) * .86) a.push({ x: xx, y: yy, k: hash(idx++, 77) }); } } return a; })();
// o: t, lit 0..1, wag 摆尾幅度, flip 朝左, ang, paper 纸 0..1（少了露竹骨）, scales 0..1 剩多少鳞, glowA, ph
TH.fish = (ctx, x, y, s, o = {}) => {
  const t = o.t ?? M.t, lit = o.lit ?? 1, wag = o.wag ?? 1, paper = o.paper ?? 1, scales = o.scales ?? 1, ph = o.ph ?? 0, w = o.w ?? 3.2;
  const fl = lit * (.9 + .1 * Math.sin(t * 11 + ph) * Math.sin(t * 6.3));
  if (fl > .02) { glow(ctx, x, y, 330 * s * (o.glowR ?? 1), P.hot, .42 * fl * (o.glowA ?? 1)); glow(ctx, x, y, 170 * s, P.warm, .4 * fl * (o.glowA ?? 1)); }
  ctx.save(); ctx.translate(x, y); ctx.rotate(o.ang ?? 0); ctx.scale(s * (o.flip ? -1 : 1), s);
  const rot = (k) => wag * [-.05, 0, .11, .17, .26][k] * Math.sin(t * w - k * .85 + ph);
  const pk = o.pink ?? 0, pm = (a, b) => pk > 0 ? mix(a, b, pk) : a;   // pink：桃花纸糊的鱼灯
  const litG = ctx.createRadialGradient(40, 0, 6, 30, 0, 200); litG.addColorStop(0, pm('#fff8dc', '#ffffff')); litG.addColorStop(.22, pm('#ffd27a', '#ffe6ee')); litG.addColorStop(.55, pm('#ff8436', '#ffa3c0')); litG.addColorStop(1, pm('#de3524', '#f0638e'));
  const dimG = ctx.createLinearGradient(0, -55, 0, 55); dimG.addColorStop(0, pm('#8a3a2c', '#f08fae')); dimG.addColorStop(1, pm('#a8604a', '#ffc9d8'));
  const bone = mix('#2a120a', '#ffcf7a', 1 - paper), boneW = lerp(2.2, 3, 1 - paper);
  const fin = (pts, ribs, from) => {
    ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]); ctx.closePath();
    ctx.globalAlpha = paper * .86; ctx.fillStyle = pm(mix('#7a3226', '#ff7a3a', fl), '#ff8fb0'); ctx.fill(); ctx.globalAlpha = 1;
    ctx.strokeStyle = bone; ctx.lineWidth = boneW * .7; ctx.stroke();
    ctx.beginPath(); for (const r of ribs) { ctx.moveTo(from[0], from[1]); ctx.lineTo(r[0], r[1]); } ctx.stroke();
  };
  const segBody = (a, b) => {
    const p = new Path2D(), ha = fhh(a), hb = fhh(b), g = 2.2;
    p.moveTo(b - g, -hb * .92); p.quadraticCurveTo((a + b) / 2, -(ha + hb) / 2 * .92 - 3, a + g, -ha * .92); p.lineTo(a + g, ha); p.quadraticCurveTo((a + b) / 2, (ha + hb) / 2 + 3, b - g, hb); p.closePath(); return p;
  };
  const paint = (p, a, b, isHead) => {
    ctx.globalAlpha = paper; ctx.fillStyle = dimG; ctx.fill(p); ctx.globalAlpha = paper * fl; ctx.fillStyle = litG; ctx.fill(p); ctx.globalAlpha = 1;
    ctx.save(); ctx.clip(p);
    ctx.strokeStyle = pk > .5 ? rgba('#c8346e', .5 * paper) : rgba('#8a1c12', .5 * paper); ctx.lineWidth = 2;
    for (const sc of SCALES) { if (sc.x > a || sc.x < b || sc.k > scales) continue; if (isHead && sc.x > 78) continue; ctx.beginPath(); ctx.arc(sc.x, sc.y, 10.5, Math.PI * .5 - .3, Math.PI * 1.5 + .3); ctx.stroke(); }
    ctx.globalAlpha = paper * .55; ctx.fillStyle = '#fff3e0'; ctx.fillRect(b, fhh(b) * .45, a - b, 80); ctx.globalAlpha = 1;   // 肚皮白
    ctx.restore();
    ctx.strokeStyle = bone; ctx.lineWidth = boneW; ctx.stroke(p);
    if (paper < .98) { ctx.globalAlpha = 1 - paper; ctx.beginPath(); ctx.moveTo((a + b) / 2, -fhh((a + b) / 2) * .92); ctx.lineTo((a + b) / 2, fhh((a + b) / 2)); ctx.moveTo(a, 0); ctx.lineTo(b, 0); ctx.stroke(); ctx.globalAlpha = 1; }
  };
  // 身后三节 + 尾：一节带一节
  ctx.save();
  ctx.translate(10, 0); ctx.rotate(rot(2)); ctx.translate(-10, 0);
  ctx.save(); ctx.translate(-45, 0); ctx.rotate(rot(3)); ctx.translate(45, 0);
  ctx.save(); ctx.translate(-95, 0); ctx.rotate(rot(4)); ctx.translate(95, 0);
  fin([[-93, -20], [-140, -42], [-182, -70], [-158, -22], [-150, 0], [-158, 22], [-182, 70], [-140, 42], [-93, 20]], [[-170, -56], [-160, -30], [-152, 0], [-160, 30], [-170, 56]], [-95, 0]);
  ctx.restore();
  paint(segBody(-45, -95), -45, -95);
  ctx.restore();
  fin([[-8, 44], [-30, 76], [-44, 38]], [[-28, 66]], [-22, 42]);
  paint(segBody(10, -45), 10, -45);
  ctx.restore();
  // 中段（不动）+ 背鳍胸鳍
  fin([[62, -50], [24, -90], [-22, -70], [6, -48]], [[30, -80], [4, -68]], [34, -50]);
  fin([[54, 50], [22, 96], [4, 56]], [[26, 86]], [30, 52]);
  paint(segBody(70, 10), 70, 10);
  // 头
  ctx.save(); ctx.translate(70, 0); ctx.rotate(rot(0)); ctx.translate(-70, 0);
  const hp = new Path2D(); hp.moveTo(72.2, -54 * .92); hp.bezierCurveTo(104, -52, 150, -32, 152, 2); hp.bezierCurveTo(150, 30, 108, 54, 72.2, 54); hp.closePath();
  paint(hp, 150, 70, true);
  ctx.strokeStyle = bone; ctx.lineWidth = boneW * .8; ctx.beginPath(); ctx.arc(70, 0, 30, -1.0, 1.0); ctx.stroke();
  ctx.fillStyle = mix('#d8c8b8', '#fffdf4', fl); ctx.beginPath(); ctx.arc(112, -15, 11.5, 0, TAU); ctx.fill(); ctx.fillStyle = '#16090a'; ctx.beginPath(); ctx.arc(114.5, -14.5, 6.2, 0, TAU); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(116.5, -17, 2, 0, TAU); ctx.fill();
  ctx.strokeStyle = mix('#5a3a1a', P.gold, .5 + .5 * fl); ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(151, 6, 7, 0, TAU); ctx.stroke();
  ctx.lineWidth = 2; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(142, 20); ctx.quadraticCurveTo(156, 30, 150, 46 + Math.sin(t * 3 + ph) * 3); ctx.moveTo(134, 26); ctx.quadraticCurveTo(142, 40, 134, 52 + Math.cos(t * 3 + ph) * 3); ctx.stroke();
  ctx.restore();
  ctx.restore();
  if (fl > .02) { glow(ctx, x + Math.cos(o.ang ?? 0) * 30 * s * (o.flip ? -1 : 1), y + Math.sin(o.ang ?? 0) * 30 * s, 95 * s, P.flame, .5 * fl * lerp(1, 1.5, 1 - paper)); }
};
// 提着的鱼灯：(tx, ty) = 竿头；swing = 摆角。回来灯身中心
TH.carryFish = (ctx, tx, ty, s, o = {}) => {
  const sw = o.swing ?? 0, L = (o.drop ?? 120) * s, cx = tx + Math.sin(sw) * L, cy = ty + Math.cos(sw) * L, ang = -sw * .5 + (o.tilt ?? 0), f = o.flip ? -1 : 1;
  const pt = (lx, ly) => [cx + (Math.cos(ang) * lx * f - Math.sin(ang) * ly) * s, cy + (Math.sin(ang) * lx * f + Math.cos(ang) * ly) * s];
  const a = pt(58, -50), b = pt(-40, -40);
  ctx.strokeStyle = o.string || 'rgba(20,12,10,.85)'; ctx.lineWidth = Math.max(1, 1.6 * s); ctx.beginPath(); ctx.moveTo(tx, ty); ctx.lineTo(a[0], a[1]); ctx.moveTo(tx, ty); ctx.lineTo(b[0], b[1]); ctx.stroke();
  TH.fish(ctx, cx, cy, s, { ...o, ang });
  return [cx, cy];
};
// 竿子：从手到竿头
TH.pole = (ctx, hx, hy, tx, ty, w = 4, col = '#1a120c') => { ctx.strokeStyle = col; ctx.lineWidth = w; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(hx - (tx - hx) * .18, hy - (ty - hy) * .18); ctx.lineTo(tx, ty); ctx.stroke(); };

// ---------------- 光之锦鲤：鱼灯活过来的样子。身子 = 它游过的那一段路 ----------------
const KPAL = {
  fire: { body: [[0, '#fff8dc'], [.14, '#ffd98a'], [.42, '#ff8238'], [.75, '#e8432e'], [1, '#c8346e']], glow: P.hot, glow2: P.warm, fin: '#ff7a3a', fin2: '#ff9ebb', spark: [P.gold, P.pink, P.hot] },
  blossom: { body: [[0, '#ffffff'], [.2, '#ffe6ee'], [.5, '#ffa3c0'], [.82, '#f0638e'], [1, '#ffd0de']], glow: P.pink, glow2: '#ffffff', fin: '#ff9ebb', fin2: '#ffe0ea', spark: [P.pinkPale, P.pink, '#ffffff'] },
  moon: { body: [[0, '#ffffff'], [.3, '#eef2ff'], [.7, '#c9d6ff'], [1, '#ffd6e2']], glow: '#bcd0ff', glow2: '#ffffff', fin: '#dbe4ff', fin2: '#ffd6e2', spark: ['#ffffff', '#cfe0ff', P.pinkPale] },
  peach: { body: [[0, '#fff4f6'], [.18, '#ffc2d4'], [.5, '#ff86ad'], [.82, '#e8436e'], [1, '#ffa8c2']], glow: P.rose, glow2: P.pink, fin: '#ff7fa8', fin2: '#ffd0de', spark: [P.pinkPale, P.pink, P.rose] },
  gold: { body: [[0, '#fffbe6'], [.3, '#ffe19a'], [.7, '#ffb347'], [1, '#e8943a']], glow: P.gold, glow2: P.warm, fin: '#ffc060', fin2: '#ffe9b0', spark: [P.gold, '#fff3c4', P.warm] },
};
// path(tt) → [x, y]；o: len 身长, w 半宽, pal, a, wake 尾迹粒子数, scales 0..1, body 0..1（身子实不实）, bare 0..1（露出灯骨）, speedHint
TH.koi = (ctx, path, t, o = {}) => {
  const N = 30, len = o.len ?? 600, w0 = o.w ?? len * .125, pal = KPAL[o.pal || 'fire'], a0 = o.a ?? 1, bodyA = o.body ?? 1, scl = o.scales ?? 1;
  if (a0 <= 0.01) return null;
  // 按弧长往回取脊柱
  const sp = [path(t)], step = len / N; let acc = 0, prev = sp[0], tt = t;
  for (let i = 0; i < 900 && sp.length <= N; i++) { tt -= 1 / 200; const p = path(tt), d = Math.hypot(p[0] - prev[0], p[1] - prev[1]); acc += d; prev = p; while (acc >= step && sp.length <= N) { acc -= step; sp.push(p); } }
  while (sp.length <= N) { const a = sp[sp.length - 1], b = sp[sp.length - 2] || [a[0] + 1, a[1]], d = Math.hypot(a[0] - b[0], a[1] - b[1]) || 1; sp.push([a[0] + (a[0] - b[0]) / d * step, a[1] + (a[1] - b[1]) / d * step]); }
  const nr = [], und = o.und ?? 1;
  for (let k = 0; k <= N; k++) { const a = sp[Math.max(0, k - 1)], b = sp[Math.min(N, k + 1)], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; nr.push([-(b[1] - a[1]) / d, (b[0] - a[0]) / d]); }
  for (let k = 0; k <= N; k++) { const p = k / N, off = Math.sin(t * 5.2 - p * TAU * 1.15) * w0 * .34 * und * p ** 1.3; sp[k] = [sp[k][0] + nr[k][0] * off, sp[k][1] + nr[k][1] * off]; }
  const prof = (p) => w0 * (p < .1 ? .42 + .58 * Math.sin(p / .1 * Math.PI / 2) : p < .32 ? 1 + .06 * Math.sin((p - .1) / .22 * Math.PI) : lerp(1, .13, ((p - .32) / .68) ** 1.12));
  const fwd = [-(nr[0][1]), nr[0][0]];   // 头朝向（脊柱往回走，所以取反）
  const hd = [sp[0][0] - sp[1][0], sp[0][1] - sp[1][1]], hl = Math.hypot(hd[0], hd[1]) || 1; hd[0] /= hl; hd[1] /= hl;
  const pa = ctx.globalAlpha, pc = ctx.globalCompositeOperation; ctx.save(); ctx.globalAlpha = pa * a0;
  // 尾迹
  const wn = o.wake ?? 110;
  if (wn) { ctx.globalCompositeOperation = 'lighter'; const life = o.wakeLife ?? 1.8;
    for (let i = 0; i < wn; i++) { const h1 = hash(i, 801), h2 = hash(i, 802), h3 = hash(i, 803), age = TH.frac(h1 + t / life) * life, p = path(t - age - .05), k = age / life, s2 = (h2 - .5) * w0 * 2.4 * (.4 + k * 2);
      const x = p[0] + s2 * Math.cos(i * 2.4) + (o.wakeWind ?? 0) * age * 40, y = p[1] + s2 * Math.sin(i * 2.4) + age * age * (o.wakeGrav ?? 30); const r = (2.5 + 5 * h3) * (w0 / 60) * (1 - k * .5);
      ctx.globalAlpha = pa * a0 * (1 - k) ** 1.4 * (.5 + .5 * Math.sin(t * 9 + i)); ctx.drawImage(TH.spr(pal.spark[i % 3]), x - r * 2.2, y - r * 2.2, r * 4.4, r * 4.4); }
    ctx.globalAlpha = pa * a0; ctx.globalCompositeOperation = 'source-over'; }
  // 光晕
  glow(ctx, sp[6][0], sp[6][1], w0 * 5.5, pal.glow, .38 * (o.glowA ?? 1)); glow(ctx, sp[2][0], sp[2][1], w0 * 3, pal.glow2, .4 * (o.glowA ?? 1)); glow(ctx, sp[16][0], sp[16][1], w0 * 3.6, pal.glow, .25 * (o.glowA ?? 1));
  // 尾：七缕纱
  const te = sp[N], td = Math.atan2(sp[N][1] - sp[N - 2][1], sp[N][0] - sp[N - 2][0]);
  ctx.globalCompositeOperation = 'lighter';
  for (let q = 0; q < 9; q++) { const f = (q - 4) / 4, L = len * (.26 + .2 * Math.abs(f)) * (o.tail ?? 1);
    ctx.globalAlpha = pa * a0 * (.17 - .035 * Math.abs(f)) * lerp(.5, 1, bodyA);
    TH.ribbon(ctx, te[0], te[1], L, td + f * .7, t, { w: w0 * (1.5 - .4 * Math.abs(f)), amp: .34, speed: 4.2, ph: q * 1.1 + f * 2, col: q % 2 ? pal.fin : pal.fin2, droop: 0, leaf: 1 }); }
  // 胸鳍、腹鳍
  const finAt = (k, side, L, back) => { const b = sp[k], n = nr[k], w = prof(k / N), flap = Math.sin(t * 4 + side * 1.2 + k) * .18;
    const tdir = Math.atan2(sp[Math.min(N, k + 2)][1] - b[1], sp[Math.min(N, k + 2)][0] - b[0]), ang = tdir + side * (back + flap);
    const bx = b[0] + n[0] * w * .8 * side, by = b[1] + n[1] * w * .8 * side, tx = bx + Math.cos(ang) * L, ty = by + Math.sin(ang) * L, px = -Math.sin(ang), py = Math.cos(ang);
    const g = ctx.createLinearGradient(bx, by, tx, ty); g.addColorStop(0, rgba(pal.fin, .75)); g.addColorStop(1, rgba(pal.fin2, .05));
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(bx, by); ctx.quadraticCurveTo(bx + Math.cos(ang) * L * .5 + px * L * .42 * side, by + Math.sin(ang) * L * .5 + py * L * .42 * side, tx, ty); ctx.quadraticCurveTo(bx + Math.cos(ang) * L * .55 - px * L * .1 * side, by + Math.sin(ang) * L * .55 - py * L * .1 * side, bx, by); ctx.fill(); };
  ctx.globalAlpha = pa * a0 * lerp(.4, 1, bodyA);
  for (const sd of [-1, 1]) { finAt(7, sd, w0 * 2.3, .95); finAt(16, sd, w0 * 1.3, 1.1); }
  ctx.globalCompositeOperation = 'source-over';
  // 身子
  const body = new Path2D(), nose = [sp[0][0] + hd[0] * w0 * .62, sp[0][1] + hd[1] * w0 * .62];
  body.moveTo(nose[0], nose[1]);
  for (let k = 0; k <= N; k++) { const w = prof(k / N); if (k === 0) body.quadraticCurveTo(sp[0][0] + hd[0] * w0 * .5 + nr[0][0] * w, sp[0][1] + hd[1] * w0 * .5 + nr[0][1] * w, sp[0][0] + nr[0][0] * w, sp[0][1] + nr[0][1] * w); else body.lineTo(sp[k][0] + nr[k][0] * w, sp[k][1] + nr[k][1] * w); }
  for (let k = N; k >= 0; k--) { const w = prof(k / N); if (k === 0) { body.lineTo(sp[0][0] - nr[0][0] * w, sp[0][1] - nr[0][1] * w); body.quadraticCurveTo(sp[0][0] + hd[0] * w0 * .5 - nr[0][0] * w, sp[0][1] + hd[1] * w0 * .5 - nr[0][1] * w, nose[0], nose[1]); } else body.lineTo(sp[k][0] - nr[k][0] * w, sp[k][1] - nr[k][1] * w); }
  body.closePath();
  const g = ctx.createLinearGradient(nose[0], nose[1], sp[N][0], sp[N][1]); for (const [k, c] of pal.body) g.addColorStop(k, c);
  ctx.globalAlpha = pa * a0 * bodyA * .96; ctx.fillStyle = g; ctx.fill(body);
  // 灯骨（给光了鳞以后）
  const bare = o.bare ?? 0;
  if (bare > 0.01) { ctx.globalAlpha = pa * a0 * bare; ctx.strokeStyle = '#ffd98a'; ctx.lineWidth = Math.max(1.5, w0 * .05); ctx.stroke(body);
    ctx.beginPath(); ctx.moveTo(sp[0][0], sp[0][1]); for (let k = 1; k <= N; k++) ctx.lineTo(sp[k][0], sp[k][1]); ctx.stroke();
    ctx.beginPath(); for (let k = 3; k < N - 2; k += 3) { const w = prof(k / N); ctx.moveTo(sp[k][0] + nr[k][0] * w, sp[k][1] + nr[k][1] * w); ctx.quadraticCurveTo(sp[k][0] + hd[0] * w * .3, sp[k][1] + hd[1] * w * .3, sp[k][0] - nr[k][0] * w, sp[k][1] - nr[k][1] * w); } ctx.stroke(); }
  // 鳞光
  ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
  let si = 0;
  for (let k = 3; k < N - 5; k++) for (let j = -2; j <= 2; j++) {
    if ((k + j) & 1) continue; const id = si++; if (hash(id, 91) > scl) continue;
    const w = prof(k / N), cx = sp[k][0] + nr[k][0] * w * j / 2.7, cy = sp[k][1] + nr[k][1] * w * j / 2.7, bd = Math.atan2(sp[k + 1][1] - sp[k][1], sp[k + 1][0] - sp[k][0]), r = w * .3;
    ctx.globalAlpha = pa * a0 * (.3 + .3 * Math.sin(t * 3.4 - k * .55 + j)) * lerp(.6, 1, bodyA); ctx.strokeStyle = '#fff3d0'; ctx.lineWidth = Math.max(1, w0 * .035);
    ctx.beginPath(); ctx.arc(cx, cy, r, bd - 1.15, bd + 1.15); ctx.stroke();
  }
  // 背脊一道亮线
  ctx.globalAlpha = pa * a0 * .55 * bodyA; ctx.strokeStyle = '#fffbe6'; ctx.lineWidth = w0 * .1; ctx.beginPath(); ctx.moveTo(sp[3][0], sp[3][1]); for (let k = 4; k <= 19; k++) ctx.lineTo(sp[k][0], sp[k][1]); ctx.stroke();
  for (let k = 1; k < N; k += 2) glow(ctx, sp[k][0], sp[k][1], prof(k / N) * 2.3, k < 8 ? pal.glow2 : pal.glow, .2 * bodyA + .12 * bare);
  ctx.globalCompositeOperation = 'source-over';
  // 眼睛、须
  ctx.globalAlpha = pa * a0 * Math.max(bodyA, .5);
  for (const sd of [-1, 1]) { const ex = sp[2][0] + nr[2][0] * prof(2 / N) * .62 * sd, ey = sp[2][1] + nr[2][1] * prof(2 / N) * .62 * sd; ctx.fillStyle = '#1a0a0c'; ctx.beginPath(); ctx.arc(ex, ey, w0 * .13, 0, TAU); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(ex + hd[0] * w0 * .04, ey + hd[1] * w0 * .04 - w0 * .03, w0 * .045, 0, TAU); ctx.fill();
    ctx.strokeStyle = rgba(pal.fin2, .8); ctx.lineWidth = Math.max(1, w0 * .035); const bx = nose[0] + nr[0][0] * w0 * .3 * sd - hd[0] * w0 * .15, by = nose[1] + nr[0][1] * w0 * .3 * sd - hd[1] * w0 * .15, wv = Math.sin(t * 3 + sd) * .2;
    ctx.beginPath(); ctx.moveTo(bx, by); ctx.quadraticCurveTo(bx + (hd[0] * .5 + nr[0][0] * sd * .7) * w0, by + (hd[1] * .5 + nr[0][1] * sd * .7) * w0, bx + (nr[0][0] * sd * 1.1 - hd[0] * (.5 + wv)) * w0, by + (nr[0][1] * sd * 1.1 - hd[1] * (.5 + wv)) * w0); ctx.stroke(); }
  ctx.restore(); ctx.globalAlpha = pa; ctx.globalCompositeOperation = pc;
  return { sp, nr, head: sp[0], prof, N, w0 };
};
})();
