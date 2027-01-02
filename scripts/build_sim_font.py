#!/usr/bin/env python3
"""「うりぼの困ったスマホ」（smaho/sim/）で使う文字だけを入れた Zen Maru Gothic を作り直す。

使い方：python3 scripts/build_sim_font.py <ZenMaruGothic-Medium.ttf> <ZenMaruGothic-Bold.ttf>
事例の文面はページの中のスクリプトに書いてあるので、<style> 以外の全部の文字を入れる。
smaho/sim/index.html の文言を変えたら動かし、ページの woff2 の ?v=… を新しくする。
"""
import re, sys, pathlib, html
from fontTools import subset
ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / 'smaho/sim/index.html').read_text(encoding='utf-8')
text = html.unescape(re.sub(r'<style>.*?</style>', '', src, flags=re.S))
chars = sorted(set(text) | set('0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ、。・「」（）〜：／！？…ー→↓✓ 　'))
chars = [c for c in chars if c >= ' ']
for f, out in ((sys.argv[1], 'zenmarugothic-500-sim.woff2'), (sys.argv[2], 'zenmarugothic-700-sim.woff2')):
    opt = subset.Options(); opt.flavor = 'woff2'; opt.layout_features = ['*']; opt.name_IDs = [1, 2]; opt.notdef_outline = True
    font = subset.load_font(f, opt)
    sub = subset.Subsetter(opt); sub.populate(text=''.join(chars)); sub.subset(font)
    subset.save_font(font, str(ROOT / 'fonts' / out), opt)
    print(out, (ROOT / 'fonts' / out).stat().st_size, '文字数', len(chars))
