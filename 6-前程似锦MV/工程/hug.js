/* 第31句：额头相抵（Astra 6.3 设计）。由 tools/装争执.py 生成 */
// 画具：和片子里的一致。wrap = 几个圆的外包形状；limb = 两端粗细不同的一段；finger = 一根手指
(() => { const TAU = Math.PI * 2, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const hull = (pts) => { pts = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]); const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]), half = (P) => { const h = []; for (const p of P) { while (h.length > 1 && cr(h[h.length - 2], h[h.length - 1], p) <= 0) h.pop(); h.push(p); } h.pop(); return h; }; return half(pts).concat(half(pts.reverse())); };
const wrap = (ctx, circles, col) => { const P = []; for (const [x, y, r] of circles) for (let i = 0; i < 20; i++) P.push([x + Math.cos(i / 20 * TAU) * r, y + Math.sin(i / 20 * TAU) * r]); const h = hull(P); ctx.beginPath(); h.forEach((p, i) => i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])); ctx.closePath(); if (col) { ctx.fillStyle = col; ctx.fill(); } };
const limb = (ctx, a, b, ra, rb, col) => wrap(ctx, [[a[0], a[1], ra], [b[0], b[1], rb]], col);
const finger = (g, x, y, a, len, r, curl, col, line) => { const k = [x + Math.cos(a) * len * .52, y + Math.sin(a) * len * .52], e = [k[0] + Math.cos(a + curl) * len * .48, k[1] + Math.sin(a + curl) * len * .48]; if (line) { limb(g, [x, y], k, r + .018, r * .95 + .018, line); limb(g, k, e, r * .95 + .018, r * .78 + .018, line); } limb(g, [x, y], k, r, r * .95, col); limb(g, k, e, r * .95, r * .78, col); return e; };
window.T = { TAU, clamp, wrap, limb, finger, lerp: (a, b, k) => a + (b - a) * k, io: (x) => x < .5 ? 2 * x * x : 1 - (2 - 2 * x) ** 2 / 2 };
window.PAL = { me: '#46607a', meD: '#2c3f52', you: '#d4634a', youD: '#9c4236', scarf: '#e9dcc4', skin: '#e2be9f', skinD: '#c0967a' }; })();
// 第31句  /  0–2.9 s  /  1920 × 1080
(() => {
  'use strict';
  const { clamp } = window.T;
  const P = window.PAL;
  const rad = Math.PI / 180;

  function ease(t, t0, t1) {
    const u = clamp((t - t0) / (t1 - t0));
    return u * u * (3 - 2 * u);
  }

  function fill(g, color, shape) {
    g.fillStyle = color;
    g.fill(new Path2D(shape));
  }

  function head(g, who, x, y, angle, shut, sway = 0) {
    const h = who === 'me' ? 304 : 288;
    g.save();
    g.translate(x, y);
    g.scale(who === 'me' ? h : -h, h);
    g.rotate(angle * rad);
    window.FACES.side(g, who, { eye: shut <= 0, sway });
    // 只从原侧脸取睁、闭两态。合眼时把睁眼那小片沿眼线逐渐收窄。
    if (shut > 0 && shut < 1) {
      const y = who === 'you' ? .004 : -.007;
      g.translate(0, y);
      g.scale(1, 1 - .47 * shut);
      g.translate(0, -y);
      g.beginPath();
      g.rect(.088, y - .063, .164, .098);
      g.clip();
      window.FACES.side(g, who, { eye: true, sway });
    }
    g.restore();
  }

  function lean(g, x, y, dx, dy, angle) {
    g.translate(x + dx, y + dy);
    g.rotate(angle);
    g.translate(-x, -y);
  }

  // 灰蓝大衣。高领在下颌以下收口，肩峰在 (858,552)。
  function blue(g, relax) {
    // 整片底色一直延伸到高领下面，驳领折缝没有透明区。
    fill(g, P.me,
      'M793 418 C735 449 710 495 709 577 C706 682 724 774 728 861 ' +
      'C731 941 716 1024 719 1207 L1102 1207 ' +
      'C1094 1060 1077 991 1084 876 C1095 698 1068 556 971 485 ' +
      'L876 426 Z');
    fill(g, '#293e54',
      'M811 387 Q856 418 921 430 Q933 432 936 441 Q946 467 971 485 ' +
      'Q1032 590 1055 777 Q970 561 896 500 L805 427 Z');
    fill(g, '#20344a',
      'M869 421 Q905 442 936 443 Q898 448 887 440 L935 460 Q908 462 889 450 Z');
    fill(g, '#536e87',
      'M971 485 Q1025 523 1048 598 L1031 586 Q1019 561 971 485 Z');
    fill(g, '#354d66',
      'M839 466 Q924 488 978 539 L967 553 L987 563 Q1051 697 1063 862 ' +
      'L1040 889 Q1008 741 895 598 L910 566 Z');
    // 驳领的折角落在袖山上方。
    fill(g, '#526f8b',
      'M804 371 Q885 396 981 538 L919 560 L787 422 Z');
    fill(g, '#5a7791',
      'M989 550 L911 567 Q1000 664 1063 862 Q1055 671 989 550 Z');
    fill(g, '#6b859c', 'M804 371 Q879 395 946 490 Q867 407 802 379 Z');
    fill(g, '#3d5770', 'M1063 859 Q1052 977 1071 1121 L1063 1121 Q1047 976 1063 859 Z');
    fill(g, P.meD, 'M1031 948 a10 11 0 1 0 20 0 a10 11 0 1 0 -20 0');

    // 袖子绕肩关节回落，肘弯两侧共用轮廓，手腕始终在下画框外。
    lean(g, 858, 552, 0, 0, -.081 * relax);
    fill(g, '#364e67',
      'M813 487 C888 463 942 535 935 638 L925 855 Q926 885 950 911 ' +
      'L946 925 Q955 961 1073 1212 L833 1212 Z');
    fill(g, '#405a74',
      'M754 609 C749 515 791 475 840 477 C903 479 926 541 924 619 ' +
      'L914 852 Q915 877 929 893 L939 910 L930 922 Q967 983 1040 1180 ' +
      'L865 1211 C827 1090 768 1023 764 946 Q740 779 754 609 Z');
    fill(g, '#4b657f',
      'M766 530 C796 464 879 454 911 539 Q884 488 848 486 Q800 481 766 530');
    fill(g, '#354e67',
      'M937 910 Q865 878 827 881 Q881 874 924 890 Z M930 923 Q881 904 868 904 L935 913 Z');
  }

  function coral(g, relax, nod) {
    fill(g, P.you,
      'M1285 623 C1221 671 1192 736 1164 810 C1139 889 1180 931 1183 995 ' +
      'L1171 1199 L1480 1199 Q1476 1067 1483 922 ' +
      'C1497 729 1458 651 1390 626 Z');
    fill(g, '#b64f3c', 'M1304 685 L1301 765 L1270 764 L1286 795 L1183 978 L1213 718 Z');
    // 围巾头从折角里垂下，在前襟内收住。
    fill(g, '#c7b497',
      'M1222 651 Q1188 750 1170 807 Q1156 860 1183 928 Q1220 838 1265 714 Z');
    fill(g, '#e4d5b9', 'M1209 695 Q1157 819 1179 900 Q1190 824 1239 710 Z');
    fill(g, '#efdcc2', 'M1224 697 Q1175 788 1179 859 Q1183 799 1254 705 Z');
    fill(g, '#e67557',
      'M1326 663 L1302 753 L1259 756 L1277 785 Q1232 862 1182 960 ' +
      'Q1185 857 1255 700 Z');
    fill(g, '#b95040', 'M1182 960 L1199 927 L1187 952 L1194 1060 Z');
    // 女式袖山稍窄，前臂自然朝身前落。
    g.save();
    lean(g, 1372, 710, 0, 0, .04 * relax);
    fill(g, '#b94d3c',
      'M1402 654 Q1313 658 1299 787 L1284 959 Q1265 996 1266 1007 ' +
      'L1189 1191 L1370 1191 Z');
    fill(g, '#c75944',
      'M1296 960 L1310 777 C1316 690 1356 648 1412 663 ' +
      'C1482 682 1478 763 1471 843 L1455 990 Q1445 1034 1370 1193 ' +
      'L1205 1193 L1284 1011 L1277 1001 Z');
    fill(g, '#db684e',
      'M1315 741 C1335 622 1460 643 1471 744 Q1447 673 1389 674 Q1336 684 1315 741');
    fill(g, '#b64c3d', 'M1284 990 Q1330 975 1367 955 Q1325 987 1280 1003 Z M1284 1012 L1281 1004 L1315 998 Z');
    g.restore();

    // 米白双层围巾，后侧短，前侧略有下坠。
    lean(g, 1210, 654, 0, 5, .134 - .113 * nod);
    fill(g, '#c9b79b',
      'M1210 624 C1226 598 1293 577 1369 575 Q1436 572 1448 613 ' +
      'C1462 662 1373 735 1249 726 Q1179 719 1210 624 Z');
    fill(g, P.scarf,
      'M1207 659 Q1199 634 1212 620 C1237 588 1373 560 1413 580 ' +
      'Q1447 590 1450 626 Q1340 694 1207 659 Z');
    fill(g, '#d7c6a9',
      'M1205 647 C1229 687 1379 685 1428 623 L1448 612 Q1463 645 1422 685 ' +
      'Q1355 747 1246 728 Q1181 720 1205 647 Z');
    fill(g, '#f0e3cc',
      'M1203 680 Q1235 704 1336 669 C1387 652 1425 607 1448 613 ' +
      'Q1457 623 1449 646 Q1439 686 1349 711 Q1214 743 1203 680 Z');
    fill(g, '#dfceb3', 'M1424 670 Q1347 729 1248 720 Q1344 709 1424 670');
  }

  window.HUG = {
    layers(lt) {
      const t = clamp(lt, 0, 2.9);
      const e = (a, b) => ease(t, a, b);
      // 他先俯身。她迟半拍回应，先闭眼。最后一小段留给发梢和额头贴合。
      const bow = .92 * e(.36, 1.70) + .08 * e(1.32, 2.02);
      const nod = .91 * e(.64, 1.68) + .09 * e(1.36, 2.02);
      const hisArc = Math.sin(bow * Math.PI);
      const herArc = Math.sin(nod * Math.PI);
      const he = e(.30, 1.81), she = e(.54, 1.76);
      const exhale = e(1.31, 2.18);
      const settle = 5 * e(1.55, 2.24) - 2 * e(2.25, 3.07);
      const hair = .18 * herArc - .13 * e(1.22, 1.75) + .09 * e(1.75, 2.23);
      return [
        g => {
          g.save();
          head(g, 'me', 959 + 108 * bow + 4 * hisArc, 301 + 80 * bow - 9 * hisArc + settle,
            16 + 18 * bow + hisArc, e(1.07, 1.24));
          lean(g, 858, 552, 60 * he, 29 * he + 8 * exhale - 3 * e(.1, .72) + settle, .135 * he);
          blue(g, e(.48, 1.94));
          g.restore();
        },
        g => {
          g.save();
          head(g, 'you', 1318 - 54 * nod + 3 * herArc, 448 + 13 * nod - 3 * herArc + settle,
            -13 + 21 * nod, e(.86, 1.025), hair);
          lean(g, 1362, 696, -19 * she, 5 * she + 7 * exhale - 3 * e(.4, .79) + settle, -.071 * she);
          coral(g, e(.85, 1.97), nod);
          g.restore();
        }
      ];
    }
  };

// 只给测试用的背景：夜里下雨的窗
window.HUGBG = (g) => { g.fillStyle = '#17212d'; g.fillRect(0, 0, 1920, 1080); g.fillStyle = '#0f1822'; g.fillRect(520, 40, 1140, 800); const q = g.createLinearGradient(0, 64, 0, 816); q.addColorStop(0, '#1d3146'); q.addColorStop(1, '#3b5468'); g.fillStyle = q; g.fillRect(544, 64, 1092, 752); g.fillStyle = '#0f1822'; g.fillRect(1080, 64, 20, 752); g.fillRect(544, 330, 1092, 16); g.fillStyle = '#26323e'; g.fillRect(490, 832, 1200, 24); };
})();
