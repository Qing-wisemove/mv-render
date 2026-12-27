# -*- coding: utf-8 -*-
"""从系统的思源宋体可变字体切出中等字重（只留用到的字），OFL 许可。"""
import glob, io, re, pathlib
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
root = pathlib.Path(__file__).resolve().parent.parent
src = [p for p in glob.glob('C:/Windows/Fonts/NotoSerifSC*') + glob.glob('C:/Windows/Fonts/NotoSerifCJK*')][0]
text = ''.join(io.open(p, encoding='utf8').read() for p in glob.glob(str(root / '工程/*.js')) + [str(root / 'lyrics.lrc')])
f = TTFont(src, fontNumber=0); print(src, [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in f['fvar'].axes])
s = subset.Subsetter(); s.populate(text=''.join(sorted(set(text)))); s.subset(f)
f = instancer.instantiateVariableFont(f, {'wght': 500}); f.flavor = 'woff2'; f.save(root / '工程/fonts/NotoSerifSC-Medium.woff2'); print('ok')
