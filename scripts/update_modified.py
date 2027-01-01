#!/usr/bin/env python3
"""各ページの更新日を、そのページを最後に直した日（git の記録）にそろえる。

deploy のたびに、アップロードの前に動かす（sitemap.xml の lastmod と同じ日付になる）。
そろえるのは、すでにページに書いてある次の2か所だけ。無いページには足さない。
  構造化データの "dateModified":"YYYY-MM-DD"
  本文の「更新日：YYYY年M月D日」
日付が取れないページ、公開日より前になるページは、元の値のまま残す。
"""
import re, subprocess, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def last_changed(rel):
    return subprocess.run(["git", "log", "-1", "--format=%cs", "--", rel],
                          capture_output=True, text=True, cwd=ROOT).stdout.strip()


def main():
    n = 0
    for p in sorted(ROOT.rglob("index.html")):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith((".git/", "docs/", "scripts/")):
            continue
        src = p.read_text(encoding="utf-8")
        if '"dateModified"' not in src and "更新日：" not in src:
            continue
        d = last_changed(rel)
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", d):
            continue
        pub = re.search(r'"datePublished":"(\d{4}-\d{2}-\d{2})', src)
        if pub and d < pub.group(1):
            continue
        y, mo, da = (int(x) for x in d.split("-"))
        new = re.sub(r'("dateModified":")\d{4}-\d{2}-\d{2}', rf"\g<1>{d}", src)
        new = re.sub(r"(更新日：)\d{4}年\d{1,2}月\d{1,2}日", rf"\g<1>{y}年{mo}月{da}日", new)
        if new != src:
            p.write_text(new, encoding="utf-8")
            n += 1
            print(rel, d)
    print(f"{n} ページの更新日をそろえました")


if __name__ == "__main__":
    main()
