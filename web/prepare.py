"""docs/ の本文から、サイトの原稿と設定 _site_src/ を作る。

  pip install -r web/requirements.txt
  python web/prepare.py
  mkdocs build -f _site_src/ja.yml && mkdocs build -f _site_src/en.yml
  python -m http.server -d _site 8000      # http://127.0.0.1:8000 で見る

直すのは docs/（日本語）と docs/en/（英語）、web/ だけ。_site_src/ と _site/ は毎回作り直す。
"""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB, OUT = ROOT / "web", ROOT / "_site_src"
BOOK = json.loads((WEB / "book.json").read_text(encoding="utf-8"))
REPO = f"https://github.com/kamakiri1225/{BOOK['repo']}"
URL = f"https://kamakiri1225.github.io/{BOOK['repo']}/"
CH = BOOK["chapters"]


def convert(text):
    text = re.sub(r"\]\((?:\.\./)+fig/", "](fig/", text)

    def to_repo(m):                                    # プログラムと入力は GitHub の画面へ
        return f"]({REPO}/{'tree' if m[1].endswith('/') else 'blob'}/main/{m[1]})"
    text = re.sub(r"\]\((?:\.\./)+((?:python|frontistr)/[^)]*)\)", to_repo, text)
    text = text.replace("<details>", '<details markdown="1">')   # 折りたたみの中も変換する
    # 見出しの式は、右の目次では式にならないので文字にする
    text = re.sub(r"^#+ .*\$.*$", lambda m: m[0].replace(r"\xi", "ξ").replace("$", ""), text, flags=re.M)
    # 1 行の別行立ての式は、前後を空けないと文の一部として扱われる
    return re.sub(r"^(\$\$.+\$\$)[ ]*$", r"\n\1\n", text, flags=re.M)


def build(lang):
    src, d = ROOT / "docs", OUT / lang
    d.mkdir(parents=True)
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    q = dict(re.findall(r"^\| \d+ \| \[.+?\]\(docs/(\d\d)_.+?\) \| (.+?) \|$", readme, flags=re.M))
    nav, cards = ["  - " + ("はじめに" if lang == "ja" else "Introduction") + ": index.md"], []
    for c in CH:
        n = c["no"]
        p = next(src.glob(f"{n}_*.md")) if lang == "ja" else src / "en" / f"ch{n}.md"
        (d / f"ch{n}.md").write_text(convert(p.read_text(encoding="utf-8")), encoding="utf-8")
        nav.append(f'  - "{int(n)} {c[lang]}": ch{n}.md')
        head = f"第{int(n)}章　" if lang == "ja" else f"Chapter {int(n)}: "
        cards.append(f'<a href="ch{n}/"><img src="fig/ch{n}/00_計算の見取り図.png" alt=""><strong>{head}{c[lang]}</strong><span>{q[n] if lang == "ja" else c["q_en"]}</span></a>')
    if lang == "ja":
        (d / "record.md").write_text(convert((src / "計算の記録.md").read_text(encoding="utf-8")), encoding="utf-8")
        nav.append("  - 計算の記録: record.md")
    index = (WEB / ("index.md" if lang == "ja" else "index.en.md")).read_text(encoding="utf-8")
    for a, b in (("{{章}}", "\n".join(cards)), ("{{REPO}}", REPO), ("{{NAME}}", BOOK[lang])):
        index = index.replace(a, b)
    (d / "index.md").write_text(index, encoding="utf-8")
    shutil.copytree(ROOT / "fig", d / "fig")
    shutil.copytree(WEB / "assets", d / "assets")
    base = f"/{BOOK['repo']}/"
    y = (WEB / "mkdocs.template.yml").read_text(encoding="utf-8")
    for a, b in {"@NAME@": BOOK[lang], "@URL@": URL + ("" if lang == "ja" else "en/"), "@REPO@": REPO, "@REPONAME@": "プログラムと入力" if lang == "ja" else "Programs and inputs",
                 "@LANG@": lang, "@OUT@": "../_site" if lang == "ja" else "../_site/en", "@NAV@": "nav:\n" + "\n".join(nav), "@JA@": base, "@EN@": base + "en/",
                 "@DARK@": "暗い表示にする" if lang == "ja" else "Dark mode", "@LIGHT@": "明るい表示にする" if lang == "ja" else "Light mode",
                 "@AUDIO@": "" if lang == "ja" else "  - assets/audio.js\n"}.items():
        y = y.replace(a, b)
    (OUT / f"{lang}.yml").write_text(y, encoding="utf-8")


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    langs = ["ja"] + (["en"] if all((ROOT / f"docs/en/ch{c['no']}.md").exists() for c in CH) else [])
    for g in langs:
        build(g)
    print("作った言葉:", *langs)
