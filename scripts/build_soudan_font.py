#!/usr/bin/env python3
"""スマホ相談室の3ページ（入口 /smaho/、相談する /smaho/soudan/、私たちについて /smaho/about/）で使う文字だけを入れた Zen Maru Gothic を作り直す。

使い方：python3 scripts/build_soudan_font.py <ZenMaruGothic-Medium.ttf> <ZenMaruGothic-Bold.ttf>
ページの文言を変えたら、必ずこのスクリプトを動かして woff2 を作り直すこと。
（入っていない文字は端末の書体で表示され、そこだけ形が変わる）
Zen Maru Gothic は SIL Open Font License 1.1。
"""
import re, sys, pathlib, html
from fontTools import subset
ROOT = pathlib.Path(__file__).resolve().parent.parent
page = ''.join((ROOT / p).read_text(encoding='utf-8') for p in ('smaho/soudan/index.html', 'smaho/index.html', 'smaho/about/index.html'))
text = html.unescape(re.sub(r'<style>.*?</style>', '', page, flags=re.S))
chars = sorted(set(text) | set('0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ、。・「」（）〜：／！？…ー→↓✓ 　'))
chars = [c for c in chars if c >= ' ']
for src, out in ((sys.argv[1], 'zenmarugothic-500-soudan.woff2'), (sys.argv[2], 'zenmarugothic-700-soudan.woff2')):
    opt = subset.Options(); opt.flavor = 'woff2'; opt.layout_features = ['*']; opt.name_IDs = [1, 2]; opt.notdef_outline = True
    f = subset.load_font(src, opt)
    s = subset.Subsetter(opt); s.populate(text=''.join(chars)); s.subset(f)
    subset.save_font(f, str(ROOT / 'fonts' / out), opt)
    print(out, (ROOT / 'fonts' / out).stat().st_size, '文字数', len(chars))
