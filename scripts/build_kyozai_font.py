#!/usr/bin/env python3
"""教材の一覧ページと解説ページで使う文字だけを入れた Zen Maru Gothic を作り直す。

使い方：python3 scripts/build_kyozai_font.py <ZenMaruGothic-Medium.ttf> <ZenMaruGothic-Bold.ttf>
教材のPDFは作り直さない（それは scripts/build_kyozai.py）。一覧ページの文言だけを変えたときに使う。
"""
import re, sys, pathlib, html
from fontTools import subset
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'smaho/soudan/kyozai'
both = (OUT / 'index.html').read_text(encoding='utf-8') + (OUT / 'guide/index.html').read_text(encoding='utf-8')
text = html.unescape(re.sub(r'<style>.*?</style>', '', both, flags=re.S))
chars = sorted(set(text) | set('0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ、。・「」（）〜：／！？…ー→↓✓ 　'))
chars = [c for c in chars if c >= ' ']
for src, out in ((sys.argv[1], 'zenmarugothic-500-kyozai.woff2'), (sys.argv[2], 'zenmarugothic-700-kyozai.woff2')):
    opt = subset.Options(); opt.flavor = 'woff2'; opt.layout_features = ['*']; opt.name_IDs = [1, 2]; opt.notdef_outline = True
    f = subset.load_font(src, opt)
    s = subset.Subsetter(opt); s.populate(text=''.join(chars)); s.subset(f)
    subset.save_font(f, str(ROOT / 'fonts' / out), opt)
    print(out, (ROOT / 'fonts' / out).stat().st_size, '文字数', len(chars))
