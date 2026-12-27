# -*- coding: utf-8 -*-
"""听歌拆解 + 并入两半的逐字对齐结果（align/a.json 前 21 句，b.json 后 27 句）→ 工程/song.json。"""
import json, pathlib, sys
root = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / 'tools/mv-director/scripts'))
import listen
al = root / '工程/align'


def fake(vocals, lines_all, out_dir, win=None, lang='Chinese'):
    res = []
    for f in 'ab':
        txt = (al / f'{f}.txt').read_text(encoding='utf-8').rstrip('\n').split('\n'); full = '\n'.join(txt)
        at = {}
        for it in json.loads((al / f'{f}.json').read_text(encoding='utf-8'))['items']:
            ss = it['srcs']; sp = (it['end'] - it['start']) / max(1, len(ss))
            for q, o in enumerate(ss): at[o] = [it['start'] + q * sp, it['start'] + (q + 1) * sp]
        pos = 0
        for t in txt:
            res.append([at.get(pos + i) for i, c in enumerate(t) if not c.isspace()]); pos += len(t) + 1
    assert len(res) == len(lines_all), (len(res), len(lines_all))
    return res, '强制对齐（Qwen3-ForcedAligner，前后两半分开对，约 80 ms 精度）'


listen.forced_align = fake
sys.argv = ['listen.py', str(root / 'song.mp3'), '--out', str(root / '工程'), '--stems', str(root / '工程/stems/piano'), '--lrc', str(root / 'lyrics.lrc'), '--bpm', '96']
listen.main()
S = json.loads((root / '工程/song.json').read_text(encoding='utf-8'))
for i, L in enumerate(S['lines']):   # 最后几个字拖得长：句子至少撑到最后一个字唱出来以后
    last, nx = L['chars'][-1]['t'], S['lines'][i + 1]['t0'] if i + 1 < len(S['lines']) else S['dur'] - 1
    L['sung_end'] = min(nx, max(L['sung_end'], last + .5)); L['t1'] = min(nx, max(L['t1'], last + .8))
(root / '工程/song.json').write_text(json.dumps(S, ensure_ascii=False), encoding='utf-8')
lrc = [float(l[1:3]) * 60 + float(l[4:9]) for l in (root / 'lyrics.lrc').read_text(encoding='utf-8').splitlines() if l[1:2].isdigit()]
for L, r in zip(S['lines'], lrc): print(L['n'], f"{L['t0']:.2f}", f"lrc{L['t0'] - r:+.2f}", f"止{L['sung_end']:.2f}", ' '.join(f"{c['c']}{c['t'] - L['t0']:.2f}" for c in L['chars']))
