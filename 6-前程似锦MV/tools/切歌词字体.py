# -*- coding: utf-8 -*-
"""歌词备选字体：龙藏体（手写）、思源宋体细 / 粗。只留歌词用到的字。用法：切歌词字体.py 字体文件夹"""
import io, json, pathlib, re, sys
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
r = pathlib.Path(__file__).resolve().parent.parent; d = pathlib.Path(sys.argv[1])
text = ''.join(sorted(set(io.open(r / 'lyrics.lrc', encoding='utf8').read() + io.open(r / '工程/song.json', encoding='utf8').read()))); m = json.load(open(r / '工程/fonts/fonts.json', encoding='utf8'))
for name, src, w in (('LongCang', d / 'LongCang-Regular.ttf', None), ('SerifThin', 'C:/Windows/Fonts/NotoSerifSC-VF.ttf', 500), ('SerifHeavy', 'C:/Windows/Fonts/NotoSerifSC-VF.ttf', 720)):
    f = TTFont(src); s = subset.Subsetter(); s.populate(text=text); s.subset(f)
    if w: f = instancer.instantiateVariableFont(f, {'wght': w})
    f.flavor = 'woff2'; f.save(r / f'工程/fonts/{name}.woff2'); m[name] = f'fonts/{name}.woff2'
json.dump(m, open(r / '工程/fonts/fonts.json', 'w', encoding='utf8'), ensure_ascii=False); print('ok')
