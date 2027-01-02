#!/usr/bin/env python3
"""スマホ相談室の各ページの最後に入れる、共通の直し（ヘッダーと上のメニューをそろえる、押す場所を広げる、小さい文字を15px以上にする）。
build_kyozai.py が解説ページを作り直すときにも、同じものを入れる。"""
import re

FIX = """<style id="sm-fix">
html body{--note:15px}
html body a:not([class]){padding-block:13px}
html body .skip{position:absolute;left:8px;top:-60px;background:var(--ink,#331700);color:var(--bg,#fff);padding:.6rem 1rem;z-index:50}
html body .skip:focus{top:8px}
html body .top.sm-top{border-bottom:1px solid var(--line,#e7d9c2);background:var(--bg,#fff);position:static;height:auto;padding:0;margin:0}
html body .sm-topin{display:flex;align-items:center;justify-content:space-between;gap:12px;max-width:700px;margin:0 auto;padding:3px 16px;min-height:54px;box-sizing:border-box}
html body .sm-topin>a:first-child{display:flex;align-items:center;min-height:48px;max-width:42%}
html body .sm-topin img{height:48px;width:auto;display:block;object-fit:contain}
html body .sm-topin .sm-line{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:8px 12px;border-radius:4px;background:#06c755;color:#331700;border:2px solid #06c755;font-size:15px;font-weight:700;line-height:1.35;text-decoration:none;box-sizing:border-box}
html body header.top .btn.sm{background:#06c755;border-color:#06c755;color:#331700;min-height:48px;font-size:15px;padding:8px 12px;border-radius:4px}
html body header.top:not(.sm-top) img{height:48px;width:auto;padding:0;background:transparent;border-radius:0;object-fit:contain}
html body .rooms{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:0;padding:0 max(0px,calc((100% - 700px)/2));width:100%;box-sizing:border-box;overflow:visible;background:var(--bg,#fff);border-bottom:1px solid var(--line,#e7d9c2);font-family:inherit}
html body .rooms a{display:flex;justify-content:center;align-items:center;min-width:0;min-height:48px;padding:4px 0;border:0;border-radius:0;border-bottom:3px solid transparent;white-space:nowrap;line-height:1.3;font-size:16px;font-weight:700;text-decoration:none;color:var(--ink,#331700);background:transparent}
html body .rooms a[aria-current]{background:var(--soft2,var(--mark,#fff1cf));color:var(--ink,#331700);border-bottom-color:var(--ink,#331700)}
html body .rooms a:focus-visible{outline-offset:-4px}
html body .sm-upd{font-size:15px;color:var(--muted,var(--sub,#6a5140));margin:26px 0 0}
html body details.sm-fold{margin:18px auto 0;max-width:1000px;border:1px solid var(--line,#e7d9c2);border-radius:8px;background:var(--bg,#fff)}
html body details.sm-fold>summary{cursor:pointer;min-height:56px;display:flex;align-items:center;gap:10px;padding:10px 16px;font-size:17px;font-weight:700;list-style:none}
html body details.sm-fold>summary::-webkit-details-marker{display:none}
html body details.sm-fold>summary::before{content:"＋";font-weight:700}
html body details.sm-fold[open]>summary::before{content:"－"}
html body details.sm-fold[open]>summary{border-bottom:1px solid var(--line,#e7d9c2)}
@media print{html body .sm-top .sm-line{display:none}}
</style>
"""


def bump_fonts(src, rem=".94"):
    def r(m):
        return f"font-size:{rem}rem" if float(m.group(1)) < 0.94 else m.group(0)
    src = re.sub(r"font-size:(0?\.\d+)rem", r, src)
    src = src.replace(".adlab{font:700 12px/1.6", ".adlab{font:700 15px/1.6")
    return re.sub(r"font-size:1[0-4](?:\.\d+)?px", "font-size:15px", src)


def apply(html, rem=".94"):
    if 'id="sm-fix"' in html:
        return html
    html = bump_fonts(html, rem)
    i = html.rfind("</body>")
    return html[:i] + FIX + html[i:]
