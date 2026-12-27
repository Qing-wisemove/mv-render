# -*- coding: utf-8 -*-
"""把 评审/hug 里 Astra 设计的这一镜装进工程（画具 + 画面合成一个 hug.js）。"""
import pathlib
r = pathlib.Path(__file__).resolve().parent.parent
a = (r / '评审/hug/helpers.js').read_text(encoding='utf8'); b = (r / '评审/hug/hug.js').read_text(encoding='utf8')
(r / '工程/hug.js').write_text('/* 第31句：额头相抵（Astra 6.3 设计）。由 tools/装争执.py 生成 */\n' + a + b, encoding='utf8', newline='\n'); print('装好了')
