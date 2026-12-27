# -*- coding: utf-8 -*-
"""Natural Earth（公共领域）50m 海岸线 + 城市 → 工程/earth.js，只留太平洋两岸这半边。用法：做地球数据.py 数据文件夹"""
import json, math, pathlib, sys
src = pathlib.Path(sys.argv[1]); out = pathlib.Path(__file__).resolve().parent.parent / '工程/earth.js'
C = (math.radians(176), math.radians(46))
def vis(lon, lat):
    a, b = math.radians(lon), math.radians(lat); return math.sin(b) * math.sin(C[1]) + math.cos(b) * math.cos(C[1]) * math.cos(a - C[0])
def simp(P, e):
    if len(P) < 3: return P
    (x0, y0), (x1, y1) = P[0], P[-1]; d = math.hypot(x1 - x0, y1 - y0); m, k = 0, 0
    for i in range(1, len(P) - 1):
        q = abs((x1 - x0) * (y0 - P[i][1]) - (x0 - P[i][0]) * (y1 - y0)) / d if d else math.hypot(P[i][0] - x0, P[i][1] - y0)
        if q > m: m, k = q, i
    return simp(P[:k + 1], e)[:-1] + simp(P[k:], e) if m > e else [P[0], P[-1]]
sys.setrecursionlimit(20000); L = []
for f in json.load(open(src / 'ne_50m_land.geojson', encoding='utf8'))['features']:
    g = f['geometry']
    for poly in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']):
        R = [tuple(p[:2]) for p in poly[0]]
        if max(vis(*p) for p in R) < -.15: continue
        h = len(R) // 2; S = simp(R[:h + 1], .07)[:-1] + simp(R[h:], .07); w = [p[0] for p in S]; v = [p[1] for p in S]
        if len(S) < 4 or (max(w) - min(w)) * (max(v) - min(v)) < .03: continue
        L.append([round(c, 2) for p in S for c in p])
T = []
for f in json.load(open(src / 'ne_50m_populated_places_simple.geojson', encoding='utf8'))['features']:
    x, y = f['geometry']['coordinates'][:2]; p = f['properties'].get('pop_max') or 0
    if vis(x, y) > -.05 and p > 30000: T.append([round(x, 2), round(y, 2), round(math.log10(p), 2)])
out.write_text('/* Natural Earth 50m（公共领域），由 tools/做地球数据.py 生成 */\nwindow.EARTH = ' + json.dumps({'land': L, 'city': T}, separators=(',', ':')) + ';\n', encoding='utf8'); print(len(L), sum(len(l) for l in L) // 2, len(T), out.stat().st_size)
