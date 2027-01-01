#!/usr/bin/env python3
"""相談室と教材のページの「今月の確かめごと」を、今月（日本時間）の分に合わせる。

  python3 scripts/update_season.py            … 今月の印（class="on"・見出しの月）だけを合わせる。毎日の自動更新で動く
  python3 scripts/update_season.py --rebuild  … scripts/season_data.py の12か月分から、ブロックの中身ごと作り直す

書き換えるのは <!--SEASON:START-->…<!--SEASON:END--> の間と、見出しの（N月）だけ。
月の印を合わせるだけなら、ページに無い文字は増えない（書体の作り直しは要らない）。
テスト用：SEASON_MONTH=7 のように月を指定できる。
"""
import html, os, re, sys, pathlib
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ["smaho/soudan/index.html", "smaho/soudan/kyozai/index.html"]
E = html.escape


def month_now():
    m = os.environ.get("SEASON_MONTH")
    return int(m) if m else datetime.now(timezone(timedelta(hours=9))).month


def block(m):
    from season_data import SEASON
    out = [f'\n<div class="season" id="season-box" data-now="{m}">']
    for n, head, me, you in SEASON:
        on = ' class="on"' if n == m else ""
        out.append(f'<article data-m="{n}"{on}><h3>{n}月　{E(head)}</h3>'
                   f'<p><b>本人へ</b>　{E(me)}</p><p><b>支援者・ご家族へ</b>　{E(you)}</p></article>')
    out.append("</div>\n")
    return "\n".join(out)


def stamp(inner, m):
    inner = re.sub(r'data-now="\d+"', f'data-now="{m}"', inner)
    inner = re.sub(r'(<article data-m="(\d+)")(?: class="on")?>',
                   lambda x: x.group(1) + (' class="on">' if int(x.group(2)) == m else ">"), inner)
    return inner


def main():
    m, rebuild, changed = month_now(), "--rebuild" in sys.argv, []
    for rel in PAGES:
        p = ROOT / rel
        src = p.read_text(encoding="utf-8")
        mk = re.search(r"(<!--SEASON:START-->)(.*?)(<!--SEASON:END-->)", src, re.S)
        if not mk:
            print(f"{rel}: SEASON の目印がありません", file=sys.stderr)
            continue
        inner = block(m) if rebuild else stamp(mk.group(2), m)
        new = src[:mk.start(2)] + inner + src[mk.end(2):]
        new = re.sub(r'(<span id="season-m">)（\d+月）(</span>)', rf"\g<1>（{m}月）\g<2>", new)
        if new != src:
            p.write_text(new, encoding="utf-8")
            changed.append(rel)
    print("updated: " + ", ".join(changed) if changed else "no change")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    sys.exit(main())
