"""README.md の章の表と、各部の docs/ から、サイトの原稿と設定 _site_src/ を作る。

  pip install -r web/requirements.txt
  python web/prepare.py
  mkdocs build -f _site_src/ja.yml && mkdocs build -f _site_src/en.yml
  python -m http.server -d _site 8000      # http://127.0.0.1:8000 で見る

直すのは README.md、part*/docs/（日本語）、part*/docs/en/（英語）、web/ だけ。
README の表で題にリンクが付いた章だけを載せる。英語は docs/en/chNN.md がある章だけを載せる。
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


def read_parts():
    """README の「## 第N部　題」と、その下の表を読む"""
    parts = []
    for s in re.split(r"^(?=## )", (ROOT / "README.md").read_text(encoding="utf-8"), flags=re.M):
        m = re.match(r"## 第(\d)部　(.+)", s)
        if not m:
            continue
        rows = re.findall(r"^\| (\d+) \| (?:\[(.+?)\]\((.+?)\)|([^|\[]+?)) \| (.+?) \|", s, flags=re.M)
        parts.append(dict(no=int(m[1]), ja=m[2].strip(), rows=[dict(no=int(n), ja=t or u, path=p, q=q) for n, t, p, u, q in rows]))
    return parts


def convert(text, folder):
    text = re.sub(r"\]\((?:\.\./)+fig/", "](fig/", text)

    def to_repo(m):                                    # プログラムと入力は GitHub の画面へ
        return f"]({REPO}/{'tree' if m[1].endswith('/') else 'blob'}/main/{folder}/{m[1]})"
    text = re.sub(r"\]\((?:\.\./)+((?:python|frontistr)/[^)]*)\)", to_repo, text)
    text = text.replace("<details>", '<details markdown="1">')   # 折りたたみの中も変換する
    # 見出しの式は、右の目次では式にならないので文字にする
    text = re.sub(r"^#+ .*\$.*$", lambda m: m[0].replace(r"\xi", "ξ").replace("$", ""), text, flags=re.M)
    # 1 行の別行立ての式は、前後を空けないと文の一部として扱われる
    return re.sub(r"^(\$\$.+\$\$)[ ]*$", r"\n\1\n", text, flags=re.M)


def build(lang, parts):
    ja, d = lang == "ja", OUT / lang
    d.mkdir(parents=True)
    nav, top = ["  - " + ("はじめに" if ja else "Introduction") + ": index.md"], []
    for p in parts:
        n, en = p["no"], BOOK["parts"][str(p["no"])]
        name = f"第{n}部　{p['ja']}" if ja else f"Part {n}: {en['en']}"
        cards, todo, menu, folder = [], [], [], None
        for c in p["rows"]:
            src = ROOT / c["path"] if c["path"] else None
            tr = src.parent / f"en/ch{c['no']:02}.md" if src else None
            if not src or (not ja and not tr.exists()):
                if ja:
                    todo.append(f"第{c['no']}章「{c['ja']}」")
                continue
            folder, f = src.parents[1], f"ch{c['no']:02}"
            title, q = (c["ja"], c["q"]) if ja else en[str(c["no"])]
            text = convert((src if ja else tr).read_text(encoding="utf-8"), folder.name)
            if ja and not tr.exists():
                text = "---\nno_en: true\n---\n\n" + text
            (d / f"part{n}").mkdir(exist_ok=True)
            (d / f"part{n}/{f}.md").write_text(text, encoding="utf-8")
            menu.append(f'    - "{c["no"]} {title}": part{n}/{f}.md')
            cards.append(f'<a href="part{n}/{f}/"><img src="part{n}/fig/{f}/00_計算の見取り図.png" alt="" loading="lazy"><strong>'
                         + (f"第{c['no']}章　" if ja else f"Chapter {c['no']}: ") + f"{title}</strong><span>{q}</span></a>")
        top.append(f"## {name}\n")
        if folder:
            shutil.copytree(folder / "fig", d / f"part{n}/fig")
            rec = folder / "docs/計算の記録.md"
            if ja and rec.exists():
                (d / f"part{n}/record.md").write_text("---\nno_en: true\n---\n\n" + convert(rec.read_text(encoding="utf-8"), folder.name), encoding="utf-8")
                menu.append(f"    - 計算の記録: part{n}/record.md")
            nav += [f'  - "{name}":'] + menu
            top.append('<div class="chapters">\n' + "\n".join(cards) + "\n</div>\n")
        if ja and todo:
            top.append("準備中：" + "、".join(todo) + "\n")
        elif not ja and not cards:
            top.append("In preparation.\n")
    index = (WEB / ("index.md" if ja else "index.en.md")).read_text(encoding="utf-8")
    for a, b in (("{{章}}", "\n".join(top)), ("{{REPO}}", REPO), ("{{NAME}}", BOOK[lang])):
        index = index.replace(a, b)
    (d / "index.md").write_text(index, encoding="utf-8")
    shutil.copytree(WEB / "assets", d / "assets")
    for old, new in BOOK["moved"].items():             # 前の章のアドレスから、今の場所へ移す
        if (d / f"{new}.md").exists():
            (d / old).mkdir(); (d / old / "index.html").write_text(f'<!doctype html><meta charset="utf-8"><title>{BOOK[lang]}</title><meta name="robots" content="noindex"><link rel="canonical" href="../{new}/"><meta http-equiv="refresh" content="0; url=../{new}/"><a href="../{new}/">{new}</a>\n', encoding="utf-8")
    base = f"/{BOOK['repo']}/"
    y = (WEB / "mkdocs.template.yml").read_text(encoding="utf-8")
    for a, b in {"@NAME@": BOOK[lang], "@URL@": URL + ("" if ja else "en/"), "@REPO@": REPO, "@REPONAME@": "プログラムと入力" if ja else "Programs and inputs",
                 "@LANG@": lang, "@OUT@": "../_site" if ja else "../_site/en", "@NAV@": "nav:\n" + "\n".join(nav), "@JA@": base, "@EN@": base + "en/",
                 "@DARK@": "暗い表示にする" if ja else "Dark mode", "@LIGHT@": "明るい表示にする" if ja else "Light mode",
                 "@AUDIO@": "" if ja else "  - assets/audio.js\n"}.items():
        y = y.replace(a, b)
    (OUT / f"{lang}.yml").write_text(y, encoding="utf-8")


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    P = read_parts()
    for g in ("ja", "en"):
        build(g, P)
    print("載せた章:", {p["no"]: [c["no"] for c in p["rows"] if c["path"]] for p in P})
