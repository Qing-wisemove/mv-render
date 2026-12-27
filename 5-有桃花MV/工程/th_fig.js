/* 有桃花 · 曲线侧影人物。头（不含发髻）约 .82u，站姿约八头身。
 * 骨架、手部挂点沿用原版；比例由轮廓调整，不改变镜头或道具位置。
 * 每一片衣料、头、手各自一个 Path2D，分别实色填充，避免反向子路径镂空。 */
(() => {
'use strict';
const M = MV.M, TAU = Math.PI * 2, TH = window.TH, P = TH.P;
const { clamp, lerp, smooth, hash } = M, { glow } = TH;

const path = draw => { const p = new Path2D(); draw(p); p.closePath(); return p; };
const local = (x, y, u, dir, a, draw) => {
  const p = path(draw), q = new Path2D(), c = Math.cos(a), s = Math.sin(a);
  q.addPath(p, new DOMMatrix([dir * c * u, s * u, -dir * s * u, c * u, x, y]));
  return q;
};
const circ = (arr, x, y, r, ry) => { const p = new Path2D(); p.ellipse(x, y, r, ry ?? r, 0, 0, TAU); arr.push(p); };
const fillAll = (ctx, arr, col) => { ctx.fillStyle = col; for (const p of arr) ctx.fill(p); };
const rimAll = (ctx, arrs, rim, rd) => {
  if (!rim) return;
  ctx.save(); ctx.translate(rd[0], rd[1]);
  for (const a of arrs) fillAll(ctx, a, rim);
  ctx.restore();
};
// Shot colour transitions also pass rgb(...) strings, not only hex colours.
const rgb = col => {
  if (col[0] === '#') {
    let h = col.slice(1); if (h.length === 3) h = [...h].map(c => c + c).join('');
    const n = parseInt(h, 16); return [n >> 16 & 255, n >> 8 & 255, n & 255];
  }
  const v = col.match(/[\d.]+/g); return v ? v.slice(0, 3).map(Number) : [0, 0, 0];
};
const blend = (a, b, k) => { const A = rgb(a), B = rgb(b); return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], k))).join(',')})`; };
const shade = (col, k = .15) => blend(col, '#000000', k);
const lightness = col => { const c = rgb(col); return (c[0] * .2126 + c[1] * .7152 + c[2] * .0722) / 255; };
const limb = (arr, ax, ay, wa, bx, by, wb) => {
  const a = Math.atan2(by - ay, bx - ax), nx = -Math.sin(a), ny = Math.cos(a);
  arr.push(path(p => {
    p.moveTo(ax + nx * wa, ay + ny * wa); p.lineTo(bx + nx * wb, by + ny * wb);
    p.arc(bx, by, wb, a + Math.PI / 2, a - Math.PI / 2, true);
    p.lineTo(ax - nx * wa, ay - ny * wa); p.arc(ax, ay, wa, a - Math.PI / 2, a + Math.PI / 2, true);
  }));
};
const ik = (ax, ay, bx, by, l1, l2, bend) => {
  const dx = bx - ax, dy = by - ay, d = clamp(Math.hypot(dx, dy), .001, l1 + l2 - .001), a = Math.atan2(dy, dx);
  const c = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1));
  return [ax + Math.cos(a + bend * c) * l1, ay + Math.sin(a + bend * c) * l1];
};
// Contract: 0 = down, positive = forward/up; e is the extra elbow bend.
// Do not change the shoulder anchors, lengths or .2u hand offset: props use them.
const arm = (sx, sy, a, e, dir, u, l1 = 1.3, l2 = 1.2) => {
  const ex = sx + Math.sin(a) * dir * l1 * u, ey = sy + Math.cos(a) * l1 * u;
  const wx = ex + Math.sin(a + e) * dir * l2 * u, wy = ey + Math.cos(a + e) * l2 * u;
  return { sx, sy, ex, ey, wx, wy, hx: wx + Math.sin(a + e) * dir * .2 * u, hy: wy + Math.cos(a + e) * .2 * u };
};

// Both edges respond continuously to gravity, including when an arm crosses
// vertical. A folded elbow uses two separately filled, overlapping cloth pieces.
const sleeve = (A, u, wind, t, female, phase) => {
  const pieces = [], folds = [];
  const sway = Math.sin(t * 1.15 + phase) * .035;
  const segment = (ax, ay, bx, by, rootW, endW, hang, bias) => {
    const len = Math.hypot(bx - ax, by - ay) || 1, vx = (bx - ax) / len, vy = (by - ay) / len;
    const nx = -vy, ny = vx, gravity = vx / Math.sqrt(vx * vx + .06);
    const fullness = hang * (.35 + .65 * Math.abs(vx));
    const plus = rootW * .68 + fullness * (.5 + .5 * gravity);
    const minus = rootW * .68 + fullness * (.5 - .5 * gravity);
    const midX = lerp(ax, bx, bias) + (wind * .17 + sway - vx * .06) * u;
    const midY = lerp(ay, by, bias) + hang * .22 * u;
    const lowX = midX + nx * plus * u, lowY = midY + ny * plus * u;
    const upX = midX - nx * minus * u, upY = midY - ny * minus * u;
    const p = path(p => {
      p.moveTo(ax - nx * rootW * u - vx * .12 * u, ay - ny * rootW * u - vy * .12 * u);
      p.bezierCurveTo(ax - nx * rootW * u + vx * .18 * u, ay - ny * rootW * u + vy * .18 * u, upX - vx * .22 * u, upY - vy * .22 * u, upX, upY);
      p.bezierCurveTo(upX + vx * .24 * u, upY + vy * .24 * u, bx - vx * .20 * u - nx * endW * u, by - vy * .20 * u - ny * endW * u, bx - nx * endW * u, by - ny * endW * u);
      p.lineTo(bx + nx * endW * u, by + ny * endW * u);
      p.bezierCurveTo(bx - vx * .18 * u + nx * endW * u, by - vy * .18 * u + ny * endW * u, lowX + vx * .18 * u, lowY + vy * .18 * u, lowX, lowY);
      p.bezierCurveTo(lowX - vx * .24 * u, lowY - vy * .24 * u, ax + nx * rootW * u + vx * .12 * u, ay + ny * rootW * u + vy * .12 * u, ax + nx * rootW * u - vx * .12 * u, ay + ny * rootW * u - vy * .12 * u);
    });
    pieces.push(p);
    // A filled fold, not an outline. It sits entirely inside its own sleeve.
    folds.push(path(q => {
      q.moveTo(bx + nx * endW * .75 * u, by + ny * endW * .75 * u);
      q.quadraticCurveTo(lowX + vx * .14 * u, lowY - .08 * u, lowX, lowY);
      q.quadraticCurveTo(lerp(ax, lowX, .78), lerp(ay, lowY, .78), bx - vx * .22 * u + nx * .06 * u, by - vy * .22 * u + ny * .06 * u);
    }));
  };
  segment(A.sx, A.sy, A.ex, A.ey, female ? .25 : .29, female ? .24 : .26, female ? .18 : .16, .64);
  segment(A.ex, A.ey, A.wx, A.wy, female ? .26 : .28, female ? .115 : .13, female ? .84 : .51, .40);
  return { pieces, folds };
};
const paintSleeve = (ctx, S, col, lit, sil) => {
  for (let i = 0; i < S.pieces.length; i++) {
    fillAll(ctx, [S.pieces[i]], col);
    if (lit && !sil) { ctx.save(); ctx.clip(S.pieces[i]); fillAll(ctx, [S.folds[i]], shade(col, .16)); ctx.restore(); }
  }
};

// The palm centre remains A.hx/A.hy; a prop goes through the palm, not a ball.
const hand = (A, u) => local(A.hx, A.hy, u, 1, Math.atan2(A.wy - A.ey, A.wx - A.ex), p => {
  p.moveTo(-.25, -.066); p.quadraticCurveTo(-.14, -.075, -.085, -.095);
  if (u >= 20) {
    p.quadraticCurveTo(-.045, -.15, .035, -.17); p.quadraticCurveTo(.082, -.17, .082, -.13);
    p.quadraticCurveTo(.057, -.09, .025, -.065);
  }
  p.quadraticCurveTo(.12, -.07, .19, -.04); p.quadraticCurveTo(.23, -.015, .195, .04);
  p.quadraticCurveTo(.16, .085, .04, .085); p.lineTo(-.11, .09); p.lineTo(-.25, .064);
});

// Side profile: hairline → forehead → bridge/nose → lips → chin/jaw.
// The face is a flat silhouette with no internal facial marks or face disc.
const profile = (hx, hy, u, dir, a, female) => {
  const at = draw => local(hx, hy, u, dir, a, draw), nose = female ? .365 : .405;
  const neck = at(p => {
    p.moveTo(-.19, .19); p.bezierCurveTo(-.12, .40, -.15, .58, -.20, .78);
    p.quadraticCurveTo(-.01, .85, .19, .76); p.quadraticCurveTo(.055, .50, .11, .29);
  });
  const face = at(p => {
    p.moveTo(.155, -.335); p.bezierCurveTo(.24, -.27, .205, -.16, .255, -.085);
    p.quadraticCurveTo(.285, -.035, nose, .012); p.quadraticCurveTo(nose + .018, .050, .306, .068);
    p.quadraticCurveTo(.28, .080, .293, .112); p.quadraticCurveTo(.34, .136, .305, .157);
    p.quadraticCurveTo(.274, .173, .296, .203); p.quadraticCurveTo(.304, .278, .224, .327);
    p.quadraticCurveTo(.095, .398, -.115, .274); p.quadraticCurveTo(-.29, .17, -.28, -.06);
    p.bezierCurveTo(-.29, -.34, -.035, -.49, .155, -.335);
  });
  const hair = at(p => {
    p.moveTo(.171, -.323); p.quadraticCurveTo(.085, -.46, -.105, -.455);
    p.bezierCurveTo(-.41, -.448, -.452, -.17, -.368, .055);
    p.quadraticCurveTo(-.31, .225, -.151, .29); p.lineTo(-.084, .108);
    p.quadraticCurveTo(-.12, .027, -.052, -.015); p.quadraticCurveTo(.045, -.067, .064, -.185);
    p.quadraticCurveTo(.085, -.265, .171, -.323);
  });
  const bun = at(p => {
    if (female) {
      p.moveTo(-.31, -.39); p.bezierCurveTo(-.45, -.51, -.355, -.86, -.17, -.86);
      p.bezierCurveTo(.018, -.86, .06, -.65, -.035, -.45); p.quadraticCurveTo(-.17, -.38, -.31, -.39);
    } else {
      p.moveTo(-.29, -.405); p.quadraticCurveTo(-.39, -.53, -.29, -.675);
      p.quadraticCurveTo(-.18, -.745, -.07, -.65); p.quadraticCurveTo(.012, -.54, -.074, -.405);
    }
  });
  const band = at(p => { p.moveTo(-.315, -.452); p.quadraticCurveTo(-.19, -.49, -.052, -.447); p.lineTo(-.044, -.375); p.quadraticCurveTo(-.20, -.405, -.302, -.38); });
  const pin = at(p => { p.moveTo(-.47, -.61); p.lineTo(.06, -.49); p.lineTo(.072, -.53); p.lineTo(-.462, -.657); });
  const bead = at(p => { p.moveTo(-.52, -.66); p.bezierCurveTo(-.56, -.72, -.43, -.74, -.416, -.657); p.bezierCurveTo(-.42, -.59, -.51, -.59, -.52, -.66); });
  const c = Math.cos(a), s = Math.sin(a);
  const point = (x, y) => [hx + dir * u * (x * c - y * s), hy + u * (x * s + y * c)];
  return { neck, face, hair, bun, band, pin, bead, root: point(-.30, female ? -.48 : -.415), back: point(-.32, .02), nape: point(-.12, .24) };
};

const groundShadow = (ctx, x, y, u, width) => {
  ctx.save(); ctx.translate(x, y + .025 * u); ctx.scale(width * u, .18 * u);
  const g = ctx.createRadialGradient(0, 0, .05, 0, 0, 1);
  g.addColorStop(0, 'rgba(32,36,39,.19)'); g.addColorStop(.5, 'rgba(32,36,39,.11)'); g.addColorStop(1, 'rgba(32,36,39,0)');
  ctx.fillStyle = g; ctx.fillRect(-1, -1, 2, 2); ctx.restore();
};
// Two opaque, curved tonal shapes soften the back-side shade without outlines.
const bodyShade = (ctx, body, col, topX, topY, waistX, waistY, hemX, hemY, u, dir, width) => {
  ctx.save(); ctx.clip(body);
  for (const [offset, amount] of [[.05, .07], [-.13, .15]]) {
    const p = path(p => {
      p.moveTo(topX + dir * offset * u, topY - u);
      p.bezierCurveTo(topX - dir * .10 * u, topY + u, waistX - dir * .15 * u, waistY, hemX + dir * (offset - .16) * u, hemY + .3 * u);
      p.lineTo(hemX - dir * width * u, hemY + .3 * u); p.lineTo(topX - dir * width * u, topY - u);
    });
    fillAll(ctx, [p], shade(col, amount));
  }
  ctx.restore();
};
const shoe = (arr, fx, fy, u, dir) => arr.push(local(fx, fy, u, dir, 0, p => {
  p.moveTo(-.15, -.21); p.quadraticCurveTo(.02, -.20, .09, -.13);
  p.quadraticCurveTo(.27, -.12, .31, -.045); p.quadraticCurveTo(.28, .005, .11, .005);
  p.lineTo(-.16, .005); p.quadraticCurveTo(-.21, -.025, -.15, -.21);
}));

// o: dir, lean, head, armF, armB, walk, stride, kneel, t, robe, dark,
// skin, sash, rim, rimD, sil, windA, noSash (hair override also retained).
TH.he = (ctx, x, y, u, o = {}) => {
  const dir = o.dir ?? 1, lean = o.lean ?? 0, t = o.t ?? M.t, sil = !!o.sil;
  const robe = o.robe || '#22404c', dark = o.dark || '#0a0c14', skin = sil ? dark : (o.skin || '#c9a487');
  const hair = sil ? dark : (o.hair || '#0b0a10'), sash = sil ? dark : (o.sash || P.red);
  const lit = !sil && lightness(robe) >= .21 && lightness(skin) > .46;
  const S = (o.stride ?? .85) * u, ph = o.walk, kneel = o.kneel ?? 0;
  const drop = ph === undefined ? 0 : Math.abs(Math.cos(ph * TAU)) * .1 * u;
  // These coordinates are deliberately identical to th_fig.before.js.
  const hipX = x, hipY = y - 3.3 * u + drop + kneel * 1.55 * u;
  const nkX = hipX + Math.sin(lean) * dir * 2.3 * u, nkY = hipY - Math.cos(lean) * 2.3 * u;
  const ha = lean + (o.head ?? 0), hx = nkX + Math.sin(ha) * dir * .74 * u, hy = nkY - Math.cos(ha) * .74 * u;
  const legsB = [], legsF = [], legTop = hipY - .20 * u * (1 - kneel);
  for (let k = 0; k < 2; k++) {
    let fx, fy;
    if (kneel > 0) {
      if (k) { fx = x - dir * 1.5 * u * kneel - dir * .25 * u * (1 - kneel); fy = y; }
      else { fx = x + dir * (.3 + .6 * kneel) * u; fy = y; }
    } else if (ph === undefined) { fx = x + (k ? -.26 : .26) * u * dir; fy = y; }
    else {
      const p = TH.frac(ph + k * .5);
      if (p < .5) { fx = x + dir * lerp(S, -S, p / .5); fy = y; }
      else { const q = (p - .5) / .5; fx = x + dir * lerp(-S, S, smooth(0, 1, q)); fy = y - Math.sin(Math.PI * q) * .4 * u; }
    }
    const arr = k ? legsB : legsF, lx = hipX + (k ? -.14 : .14) * u * dir;
    const kn = ik(lx, legTop, fx, fy - .14 * u, 1.79 * u, 1.74 * u, -dir);
    if (kneel) { kn[0] = lerp(kn[0], x + dir * (k ? .15 : 1.35) * u, kneel); kn[1] = lerp(kn[1], y - (k ? .18 : 1.28) * u, kneel); }
    limb(arr, lx, legTop, .24 * u, kn[0], kn[1], .185 * u);
    limb(arr, kn[0], kn[1], .185 * u, fx, fy - .14 * u, .105 * u); shoe(arr, fx, fy, u, dir);
  }
  const aF = o.armF || [.12, .22], aB = o.armB || [-.1, .18];
  const AF = arm(nkX + dir * .1 * u, nkY + .36 * u, aF[0], aF[1], dir, u);
  const AB = arm(nkX - dir * .12 * u, nkY + .36 * u, aB[0], aB[1], dir, u);
  const wind = -dir * Math.sin(o.windA ?? 0), drift = ph === undefined ? 0 : -dir * .27;
  const sB = sleeve(AB, u, wind + drift, t, false, 1.8), sF = sleeve(AF, u, wind + drift, t, false, 0);
  const hF = hand(AF, u), hB = hand(AB, u), H = profile(hx, hy, u, dir, ha, false);
  const hemY = y - .58 * u + kneel * .42 * u;
  const trail = (drift + wind * .18 + Math.sin(t * 1.1) * .035 - dir * kneel * .25) * u;
  const hemX = x + trail, waistY = hipY - .39 * u;
  const b = path(p => {
    p.moveTo(nkX - .55 * u, nkY + .32 * u); p.quadraticCurveTo(nkX - .36 * u, nkY + .12 * u, nkX - .16 * u, nkY - .14 * u);
    p.quadraticCurveTo(nkX, nkY - .10 * u, nkX + .16 * u, nkY - .14 * u);
    p.quadraticCurveTo(nkX + .36 * u, nkY + .12 * u, nkX + .55 * u, nkY + .32 * u);
    p.quadraticCurveTo(hipX + .48 * u, hipY - .95 * u, hipX + .47 * u, waistY);
    p.bezierCurveTo(hipX + .53 * u, hipY + .9 * u, hemX + .74 * u, hemY - .75 * u, hemX + .78 * u, hemY);
    p.quadraticCurveTo(hemX + .25 * u, hemY + .10 * u, hemX - .10 * u, hemY + .035 * u);
    p.quadraticCurveTo(hemX - .45 * u, hemY + .10 * u, hemX - .80 * u, hemY - .055 * u);
    p.bezierCurveTo(hemX - .71 * u, hemY - .8 * u, hipX - .54 * u, hipY + .8 * u, hipX - .47 * u, waistY);
    p.quadraticCurveTo(hipX - .48 * u, hipY - .95 * u, nkX - .55 * u, nkY + .32 * u);
  });
  if (lit) groundShadow(ctx, x - dir * .06 * u, y, u, kneel ? 1.65 : 1.25 + (ph === undefined ? 0 : .3));
  rimAll(ctx, [legsB, legsF, sB.pieces, [hB, b, H.neck, H.face, H.hair, H.bun], sF.pieces, [hF]], o.rim, o.rimD || [dir * 2.5, -1.5]);
  fillAll(ctx, legsB, sil ? dark : shade(dark, .12)); fillAll(ctx, legsF, dark);
  paintSleeve(ctx, sB, sil ? dark : shade(robe, .19), lit, sil); fillAll(ctx, [hB], skin);
  fillAll(ctx, [H.neck], skin);
  fillAll(ctx, [b], sil ? dark : robe);
  if (lit) bodyShade(ctx, b, robe, nkX, nkY, hipX, waistY, hemX, hemY, u, dir, 2.3);
  if (!sil && u >= 20) {
    ctx.save(); ctx.clip(b);
    const lapel = path(p => {
      p.moveTo(nkX - dir * .18 * u, nkY + .16 * u); p.lineTo(nkX + dir * .29 * u, nkY + .43 * u);
      p.quadraticCurveTo(hipX + dir * .12 * u, hipY - 1.1 * u, hipX - dir * .31 * u, waistY);
      p.lineTo(hipX - dir * .40 * u, waistY); p.quadraticCurveTo(nkX + dir * .04 * u, nkY + 1.10 * u, nkX + dir * .14 * u, nkY + .47 * u);
    });
    fillAll(ctx, [lapel], blend(robe, '#ffffff', .10));
    const pleat = path(p => { p.moveTo(hipX + dir * .23 * u, waistY); p.quadraticCurveTo(hipX + dir * .39 * u, hemY - u, hemX + dir * .41 * u, hemY + .12 * u); p.lineTo(hemX + dir * .28 * u, hemY + .12 * u); p.quadraticCurveTo(hipX + dir * .20 * u, hemY - u, hipX + dir * .23 * u, waistY); });
    fillAll(ctx, [pleat], shade(robe, .12)); ctx.restore();
  }
  if (!o.noSash) {
    const belt = path(p => { p.moveTo(hipX - .48 * u, waistY - .025 * u); p.quadraticCurveTo(hipX, waistY + .065 * u, hipX + .48 * u, waistY - .025 * u); p.lineTo(hipX + .48 * u, waistY + .21 * u); p.quadraticCurveTo(hipX, waistY + .28 * u, hipX - .48 * u, waistY + .21 * u); });
    fillAll(ctx, [belt], sash);
    TH.ribbon(ctx, hipX + dir * .23 * u, waistY + .15 * u, 1.32 * u, Math.PI / 2 - wind * .18 - dir * .07, t, { w: .14 * u, amp: .13, speed: 1.3, col: sash, droop: 0 });
  }
  fillAll(ctx, [H.face], skin); fillAll(ctx, [H.hair, H.bun], hair); fillAll(ctx, [H.band], sash);
  TH.ribbon(ctx, H.root[0], H.root[1], .98 * u, Math.PI / 2 + dir * 1.0 - (o.windA ?? 0), t, { w: .09 * u, amp: .22, speed: 1.35, col: sash, ph: 1 });
  paintSleeve(ctx, sF, sil ? dark : robe, lit, sil); fillAll(ctx, [hF], skin);
  return { hand: [AF.hx, AF.hy], handB: [AB.hx, AB.hy], head: [hx, hy], chest: [lerp(hipX, nkX, .7), lerp(hipY, nkY, .7)], neck: [nkX, nkY], u, dir };
};

// o: dir, lean, head, armF, armB, t, wind, col, col2, skin, hair, band,
// rim, rimD, sil, aura, auraCol, kneel.
TH.she = (ctx, x, y, u, o = {}) => {
  const dir = o.dir ?? -1, lean = o.lean ?? 0, t = o.t ?? M.t, wind = o.wind ?? .4, sil = !!o.sil, kneel = o.kneel ?? 0;
  const col = o.col || '#e9e4d8', col2 = o.col2 || '#8f9cc4', dk = '#0a0c14';
  const skin = sil ? dk : (o.skin || '#ecdccb'), hair = sil ? dk : (o.hair || '#0c0b12'), band = sil ? dk : (o.band || '#f283a8');
  const lit = !sil && lightness(col) > .50 && lightness(skin) > .50;
  const wsX = x, wsY = y - 4.25 * u + kneel * 1.75 * u;
  const nkX = wsX + Math.sin(lean) * dir * 1.45 * u, nkY = wsY - Math.cos(lean) * 1.45 * u;
  const ha = lean + (o.head ?? 0), hx = nkX + Math.sin(ha) * dir * .72 * u, hy = nkY - Math.cos(ha) * .72 * u;
  const wa = Math.PI / 2 - Math.sign(wind || 1) * (Math.PI / 2 - .25) * Math.min(1, Math.abs(wind) * 1.2);
  if (o.aura) glow(ctx, x, y - 3.4 * u, 5.2 * u, o.auraCol || '#bcd0ff', o.aura);
  const aF = o.armF || [.1, .15], aB = o.armB || [-.08, .12], sy = nkY + .34 * u;
  const AF = arm(nkX + dir * .1 * u, sy, aF[0], aF[1], dir, u, 1.2, 1.15);
  const AB = arm(nkX - dir * .1 * u, sy, aB[0], aB[1], dir, u, 1.2, 1.15);
  const sB = sleeve(AB, u, wind, t, true, 1.8), sF = sleeve(AF, u, wind, t, true, 0);
  const hF = hand(AF, u), hB = hand(AB, u), H = profile(hx, hy, u, dir, ha, true);
  const hw = (1.0 + .30 * kneel) * u, trail = (-dir * (.32 + .36 * kneel) + wind * .42 + Math.sin(t * 1.1) * .035) * u;
  const d = path(p => {
    p.moveTo(nkX - .39 * u, nkY + .30 * u); p.quadraticCurveTo(nkX - .29 * u, nkY + .06 * u, nkX - .13 * u, nkY - .14 * u);
    p.quadraticCurveTo(nkX, nkY - .10 * u, nkX + .13 * u, nkY - .14 * u);
    p.quadraticCurveTo(nkX + .29 * u, nkY + .06 * u, nkX + .39 * u, nkY + .30 * u);
    p.quadraticCurveTo(wsX + .36 * u, wsY - .52 * u, wsX + .34 * u, wsY);
    p.bezierCurveTo(wsX + .43 * u, wsY + 1.25 * u, x + hw * .84 + trail * .5, y - .95 * u, x + hw + Math.max(0, trail), y - .035 * u);
    p.quadraticCurveTo(x + trail * .6 + hw * .15, y + .09 * u, x + trail * .45, y + .045 * u);
    p.quadraticCurveTo(x - hw * .4 + trail * .4, y + .09 * u, x - hw + Math.min(0, trail), y - .06 * u);
    p.bezierCurveTo(x - hw * .84 + trail * .5, y - .95 * u, wsX - .43 * u, wsY + 1.25 * u, wsX - .34 * u, wsY);
    p.quadraticCurveTo(wsX - .36 * u, wsY - .52 * u, nkX - .39 * u, nkY + .30 * u);
  });
  const longHair = path(p => {
    p.moveTo(H.back[0], H.back[1]); p.quadraticCurveTo(hx - dir * .42 * u, hy + .30 * u, nkX - dir * .39 * u, nkY + .22 * u);
    p.bezierCurveTo(nkX - dir * .51 * u, nkY + .85 * u, wsX - dir * .52 * u + wind * .12 * u, wsY + .12 * u, wsX - dir * .45 * u + wind * .19 * u, wsY + .44 * u);
    p.quadraticCurveTo(wsX - dir * .22 * u + wind * .17 * u, wsY + .17 * u, nkX - dir * .19 * u, nkY + .48 * u);
    p.quadraticCurveTo(H.nape[0], H.nape[1], H.back[0], H.back[1]);
  });
  if (lit) groundShadow(ctx, x + trail * .22, y, u, kneel ? 1.85 : 1.65);
  rimAll(ctx, [[longHair], sB.pieces, [hB, d, H.neck, H.face, H.hair, H.bun], sF.pieces, [hF]], o.rim, o.rimD || [dir * 2.5, -1.5]);
  fillAll(ctx, [longHair], hair);
  TH.ribbon(ctx, H.root[0], H.root[1], 2.75 * u, wa - .18, t, { w: .115 * u, amp: .26, speed: 1.35, col: band, ph: 0 });
  TH.ribbon(ctx, H.root[0], H.root[1] + .045 * u, 2.3 * u, wa + .19, t, { w: .095 * u, amp: .28, speed: 1.45, col: sil ? dk : blend(band, '#ffffff', .25), ph: 2 });
  paintSleeve(ctx, sB, sil ? dk : blend(col, col2, .30), lit, sil); fillAll(ctx, [hB], skin);
  fillAll(ctx, [H.neck], skin);
  let dress = dk;
  if (!sil) {
    dress = ctx.createLinearGradient(0, nkY, 0, y); dress.addColorStop(0, col); dress.addColorStop(.43, col); dress.addColorStop(1, col2);
  }
  fillAll(ctx, [d], dress);
  if (lit) {
    // Use the same vertical colour stops for the 15% darker, back-facing panel.
    const shaded = ctx.createLinearGradient(0, nkY, 0, y); shaded.addColorStop(0, shade(col)); shaded.addColorStop(.43, shade(col)); shaded.addColorStop(1, shade(col2));
    const panel = path(p => { p.moveTo(nkX - dir * .10 * u, nkY); p.quadraticCurveTo(wsX - dir * .08 * u, wsY, x - dir * .17 * u + trail * .5, y + .2 * u); p.lineTo(x - dir * 3 * u, y + .2 * u); p.lineTo(nkX - dir * 3 * u, nkY); });
    ctx.save(); ctx.clip(d); fillAll(ctx, [panel], shaded); ctx.restore();
  }
  if (!sil && u >= 20) {
    ctx.save(); ctx.clip(d);
    for (const k of [-.62, -.24, .20, .57]) {
      const f = path(p => { p.moveTo(wsX + k * .24 * u, wsY + .06 * u); p.quadraticCurveTo(wsX + k * .47 * u + trail * .10, y - 1.7 * u, x + k * hw + trail * .58, y + .12 * u); p.lineTo(x + k * hw + trail * .58 - .055 * u, y + .12 * u); p.quadraticCurveTo(wsX + k * .45 * u + trail * .10, y - 1.7 * u, wsX + k * .24 * u, wsY + .06 * u); });
      const fg = ctx.createLinearGradient(0, wsY, 0, y); fg.addColorStop(0, blend(col, col2, .08)); fg.addColorStop(1, shade(col2, .09)); fillAll(ctx, [f], fg);
    }
    const collar = path(p => { p.moveTo(nkX - dir * .16 * u, nkY + .18 * u); p.lineTo(nkX + dir * .22 * u, nkY + .43 * u); p.lineTo(wsX - dir * .12 * u, wsY - .05 * u); p.lineTo(wsX - dir * .20 * u, wsY - .05 * u); p.lineTo(nkX + dir * .10 * u, nkY + .47 * u); });
    fillAll(ctx, [collar], blend(col, col2, .22)); ctx.restore();
  }
  const belt = path(p => { p.moveTo(wsX - .36 * u, wsY - .25 * u); p.quadraticCurveTo(wsX, wsY - .16 * u, wsX + .36 * u, wsY - .25 * u); p.lineTo(wsX + .34 * u, wsY + .005 * u); p.quadraticCurveTo(wsX, wsY + .075 * u, wsX - .34 * u, wsY + .005 * u); });
  fillAll(ctx, [belt], band);
  TH.ribbon(ctx, wsX + dir * .12 * u, wsY - .07 * u, (2.5 - kneel * .8) * u, lerp(Math.PI / 2, wa, .6) - .1, t, { w: .12 * u, amp: .22, speed: 1.3, col: band, ph: 3 });
  TH.ribbon(ctx, wsX + dir * .17 * u, wsY - .07 * u, (2.12 - kneel * .6) * u, lerp(Math.PI / 2, wa, .6) + .16, t, { w: .10 * u, amp: .24, speed: 1.4, col: sil ? dk : blend(band, '#ffffff', .3), ph: 4.4 });
  fillAll(ctx, [H.face], skin); fillAll(ctx, [H.hair, H.bun], hair);
  if (u >= 20) { fillAll(ctx, [H.pin], sil ? dk : P.gold); fillAll(ctx, [H.bead], sil ? dk : P.pink); }
  paintSleeve(ctx, sF, sil ? dk : blend(col, '#ffffff', .06), lit, sil); fillAll(ctx, [hF], skin);
  return { hand: [AF.hx, AF.hy], handB: [AB.hx, AB.hy], head: [hx, hy], chest: [nkX, nkY + .9 * u], neck: [nkX, nkY], u, dir };
};

// Crowds retain their staging and construction; only head/hat proportions shrink.
TH.folk = (ctx, x, y, u, seed, o = {}) => {
  const h1 = hash(seed, 1), h2 = hash(seed, 2), h3 = hash(seed, 3), h4 = hash(seed, 4);
  const dir = o.dir ?? (h1 > .5 ? 1 : -1), kind = o.kind ?? Math.floor(h2 * 5), t = o.t ?? M.t, col = o.col || P.ink;
  if (kind === 2) u *= .62;
  const tall = 1 + (h3 - .5) * .12, bob = o.walk === undefined ? 0 : Math.abs(Math.sin((o.walk + h4) * Math.PI)) * .09 * u;
  const top = y - 5.9 * u * tall + bob, hw = (.62 + h4 * .14) * u, parts = [], sway = Math.sin(t * 2 + seed) * .05 * u;
  const p = new Path2D(); p.moveTo(x - hw, top + .3 * u); p.quadraticCurveTo(x, top - .2 * u, x + hw, top + .3 * u);
  p.bezierCurveTo(x + hw * 1.1, top + 2.6 * u, x + hw * 1.25, y - 1.6 * u, x + hw * 1.5 + sway, y);
  p.lineTo(x - hw * 1.5 + sway, y); p.bezierCurveTo(x - hw * 1.25, y - 1.6 * u, x - hw * 1.1, top + 2.6 * u, x - hw, top + .3 * u); p.closePath(); parts.push(p);
  const hy = top - .32 * u, hx = x + dir * .08 * u; circ(parts, hx, hy, .40 * u);
  if (kind === 0) { const q = new Path2D(); q.moveTo(hx - .80 * u, hy - .16 * u); q.lineTo(hx, hy - .68 * u); q.lineTo(hx + .80 * u, hy - .16 * u); q.closePath(); parts.push(q); }
  else if (kind === 1) { circ(parts, hx - dir * .12 * u, hy - .49 * u, .24 * u); circ(parts, hx + dir * .20 * u, hy - .44 * u, .16 * u); }
  else if (kind === 4) { const q = new Path2D(); q.rect(hx - .29 * u, hy - .84 * u, .58 * u, .48 * u); q.rect(hx - .64 * u, hy - .50 * u, 1.28 * u, .08 * u); parts.push(q); }
  else if (kind === 3) circ(parts, hx - dir * .08 * u, hy - .51 * u, .16 * u);
  else { circ(parts, hx - .24 * u, hy - .40 * u, .13 * u); circ(parts, hx + .24 * u, hy - .40 * u, .13 * u); }
  const aa = o.arm ?? (.5 + h3 * .7), sx = x + dir * hw * .5, sy = top + .7 * u, ex = sx + Math.sin(aa) * dir * 1.3 * u, ey = sy + Math.cos(aa) * 1.3 * u;
  limb(parts, sx, sy, .34 * u, ex, ey, .4 * u);
  rimAll(ctx, [parts], o.rim, o.rimD || [dir * 2, -1.5]); fillAll(ctx, parts, col);
  const lan = o.lan === undefined ? (h4 > .35 ? [P.warm, P.gold, P.hot, P.pink][Math.floor(h1 * 4)] : null) : o.lan;
  if (lan) {
    const tx = ex + dir * 1.3 * u, ty = ey - 1.1 * u, lx = tx + Math.sin(t * 2.2 + seed) * .12 * u, ly = ty + .9 * u;
    ctx.strokeStyle = col; ctx.lineWidth = Math.max(1.2, .08 * u); ctx.beginPath(); ctx.moveTo(ex, ey); ctx.lineTo(tx, ty); ctx.stroke();
    ctx.lineWidth = Math.max(.8, .03 * u); ctx.beginPath(); ctx.moveTo(tx, ty); ctx.lineTo(lx, ly - .4 * u); ctx.stroke();
    TH.lanRound(ctx, lx, ly, .42 * u, { col: lan, t, seed, glowR: o.lanGlow ?? 3.4, a: o.lanA ?? 1 });
  }
  return { x, top, hand: [ex, ey], head: [hx, hy] };
};

// Close-up hand: same placement/extent and options, with a tapered wrist,
// grouped fingers and a separate thumb. All skin is one opaque colour.
TH.hand = (ctx, x, y, s, ang, o = {}) => {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s * (o.flip ? -1 : 1));
  const sl = path(p => { p.moveTo(-520, -150); p.quadraticCurveTo(-270, -119, -72, -53); p.lineTo(-72, 53); p.bezierCurveTo(-135, 130, -350, 202, -520, 230); });
  fillAll(ctx, [sl], o.sleeve || '#16262e');
  if (o.cuff) { const cuff = path(p => { p.moveTo(-99, -61); p.lineTo(-72, -53); p.lineTo(-72, 53); p.lineTo(-101, 81); }); fillAll(ctx, [cuff], o.cuff); }
  const curl = o.curl ?? 0, thumb = o.thumb ?? 0;
  const palm = path(p => {
    p.moveTo(-75, -29); p.quadraticCurveTo(-34, -36, 8, -34); p.quadraticCurveTo(48, -38, 78, -27);
    p.quadraticCurveTo(100, -20 + curl * 23, 104, -6 + curl * 26);
    p.quadraticCurveTo(105, 12 + curl * 28, 85, 17 + curl * 26);
    p.quadraticCurveTo(42, 28 + curl * 12, -6, 30); p.lineTo(-75, 29);
  });
  const th = path(p => { p.moveTo(-20, -31); p.quadraticCurveTo(9, -68, 44, -65 - thumb * 17); p.quadraticCurveTo(61, -65 - thumb * 14, 58, -52); p.quadraticCurveTo(46, -33, 16, -18); });
  fillAll(ctx, [palm, th], o.skin || '#0a0c14'); ctx.restore();
};
})();
