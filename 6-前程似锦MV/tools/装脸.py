# -*- coding: utf-8 -*-
"""把 Astra 设计的 评审/face/faces.js 装进工程，并补一个“老了的父亲”（同一张脸，花白鬓角、灰眉、眼角嘴角的皱纹）。"""
import pathlib, sys
root = pathlib.Path(__file__).resolve().parent.parent
src = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else root / '评审/face/faces.js'
s = src.read_text(encoding='utf8')


def sub(a, b, n=1):
    global s
    assert s.count(a) >= 1, a
    s = s.replace(a, b, n)


sub("    const m = g.getTransform();", "    const grey = who === 'dadold'; if (grey) who = 'dad';   // 老了的父亲\n    const m = g.getTransform();")
sub("hair: hairColor[who]", "grey, hair: grey ? '#a6a7a4' : hairColor[who]")
s = s.replace("brow[who]", "(p.grey ? '#7d7873' : brow[who])")
# 鬓角那一缕：黑发时偏亮，白发时换成浅灰
i = s.index("    if (dad) {", s.index("const {fill, line, inside, close, tiny, girl, old, dad, hair} = p;"))
j = s.index("return", i)
seg = s[i:j]
import re
seg2 = re.sub(r"fill\('(#[0-9a-f]{6})'", r"fill(p.grey ? '#c9cac6' : '\1'", seg, count=1)
print(seg[:400]); s = s[:i] + seg2 + s[j:]
wr = """
  const oldLines = (p, side) => {   // 老父亲的皱纹
    if (!p.grey || p.tiny) return;
    const c = '#b07c62', w = p.close ? 4 : 7;
    if (side) for (const d of ['M150 -8 Q196 14 244 0', 'M62 -40 L22 -58', 'M62 -26 L16 -24', 'M200 112 Q150 156 160 226', 'M70 120 Q50 160 62 204']) p.line(c, w, new Path2D(d));
    else for (const k of [-1, 1]) for (const d of [[70, 6, 122, 30, 176, 8], [232, -34, 252, -46, 274, -54], [234, -20, 256, -18, 280, -14], [92, 118, 146, 158, 146, 226]]) p.line(c, w, new Path2D(`M${d[0] * k} ${d[1]} Q${d[2] * k} ${d[3]} ${d[4] * k} ${d[5]}`));
  };
"""
k = s.index("  window.FACES = {"); s = s[:k] + wr.lstrip('\n') + "\n" + s[k:]
sub("    if (dad) sideCap(p);", "    oldLines(p, true);\n    if (dad) sideCap(p);")
sub("    if (dad) frontCap(p);", "    oldLines(p, false);\n    if (dad) frontCap(p);")
(root / '工程/faces.js').write_text(s, encoding='utf8', newline='\n'); print('装好了', len(s))
