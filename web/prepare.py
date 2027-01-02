"""README.md の章の表と、各部の docs/ から、サイトの原稿と設定 _site_src/ を作る。

  pip install -r web/requirements.txt
  python web/prepare.py
  mkdocs build -f _site_src/ja.yml && mkdocs build -f _site_src/en.yml
  python -m http.server -d _site 8000      # http://127.0.0.1:8000 で見る

直すのは README.md、part*/docs/（日本語）、part*/docs/en/（英語）、web/ だけ。
README の表で題にリンクが付いた章だけを載せる。英語は docs/en/chNN.md がある章だけを載せる。
学習計画は web/plan.tsv（1 行が 1 日）と web/plan.ja.md、web/plan.en.md から作る。
"""
import json
import re
import shutil
from pathlib import Path

from pymdownx.slugs import slugify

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
        group = {int(n): g[1].strip() for g in re.finditer(r"^### (.+)\n((?:(?!^### ).*\n?)*)", s, flags=re.M) for n in re.findall(r"^\| (\d+) \|", g[2], flags=re.M)}   # 「### 編の名前」の下の章
        parts.append(dict(no=int(m[1]), ja=m[2].strip(), rows=[dict(no=int(n), ja=t or u, path=p, q=q, group=group.get(int(n))) for n, t, p, u, q in rows]))
    return parts


def convert(text, folder):
    text = re.sub(r"\]\((?:\.\./)+fig/", "](fig/", text)

    def to_repo(m):                                    # プログラムと入力は GitHub の画面へ
        return f"]({REPO}/{'tree' if m[1].endswith('/') else 'blob'}/main/{folder}/{m[1]})"
    text = re.sub(r"\]\((?:\.\./)+((?:python|frontistr|openfoam)/[^)]*)\)", to_repo, text)
    text = re.sub(r"\]\((\d\d)_補足\.md", r"](ch\1_more.md", text)   # 章ごとの詳しい説明
    text = re.sub(r"\]\((\d\d)_[^)/]*\.md", r"](ch\1.md", text)   # 同じ部のほかの章へのリンク
    text = text.replace("<details>", '<details markdown="1">')   # 折りたたみの中も変換する
    # 見出しの式は、右の目次では式にならないので文字にする
    text = re.sub(r"^#+ .*\$.*$", lambda m: m[0].replace(r"\xi", "ξ").replace("$", ""), text, flags=re.M)
    # 1 行の別行立ての式は、前後を空けないと文の一部として扱われる
    return re.sub(r"^(\$\$.+\$\$)[ ]*$", r"\n\1\n", text, flags=re.M)


def headings(path):
    """章の「## 7.1 題」から、節の番号 → ページの中の行き先。式は文字に直してから、サイトと同じ決まりで作る"""
    slug = slugify(case="lower")
    return {m[1]: slug(m[0][3:], "-") for m in re.finditer(r"^## (\d+\.\d+) .*$", convert(path.read_text(encoding="utf-8"), ""), flags=re.M)}


def plan(lang, parts):
    """web/plan.tsv から、78 日の計画を作る。まだない章は「準備中」と書く"""
    ja, last, out = lang == "ja", None, []
    rows = [r.split("|") for r in (WEB / "plan.tsv").read_text(encoding="utf-8").splitlines() if r and r[0] != "#"]
    for d, (ch, sec, goal, goal_en, en, tr) in enumerate(rows, 1):
        if d % 6 == 1:
            out.append(("</ol>\n" if out else "") + f"<h3>{f'{d // 6 + 1} 週目' if ja else f'Week {d // 6 + 1}'}</h3>\n<ol>")
        first = re.match(r"\d+\.\d+", sec)
        if ch == "卒業課題":
            where = f"卒業課題　{sec}" if ja else "Final project, day " + sec[0]
        else:
            n, c = map(int, ch.split(".")); q = next(x for p in parts if p["no"] == n for x in p["rows"] if x["no"] == c)
            src = ROOT / q["path"] if q["path"] else None; tl = src.parent / f"en/ch{c:02}.md" if src else None; here = src and (ja or tl.exists())
            title = q["ja"] if ja or str(c) not in BOOK["parts"][str(n)] else BOOK["parts"][str(n)][str(c)][0]
            part = {"全部": "whole chapter", "前半": "first half", "後半": "second half"}.get(sec, sec.replace("〜", "–").replace("、", ", "))
            where = f"第{n}部 第{c}章　{title}（{sec}）" if ja else (f"Part {n}, Chapter {c}" + (f": {title}" if title != q["ja"] else "") + f" ({part})")
            if src:
                no = first[0] if first else None; hs = headings(src if ja or not here else tl)
                if no and no not in hs:
                    raise SystemExit(f"plan.tsv の {d} 日目：{ch} 章に {no} 節がない")
                up = "../" if here else "../../"
                where = f'<a href="{up}part{n}/ch{c:02}/{"#" + hs[no] if no else ""}">{where}</a>' + ("" if here else " (in Japanese)")
            else:
                where += "　準備中" if ja else " — in preparation"
        out.append(f'<li id="d{d}" data-d="{d}"><input type="checkbox" id="c{d}"><label for="c{d}">{f"{d} 日目" if ja else f"Day {d}"}</label><div><p>{where}</p><p class="goal">{goal if ja else goal_en}</p>'
                   f'<p class="en"><button type="button" aria-label="{"英文を聞く" if ja else "Listen"}">🔊</button><span lang="en">{en}</span>' + (f'<br><span class="tr">{tr}</span>' if ja else "") + "</p></div></li>")
    head = f'<div class="plan-now no-audio" hidden><progress max="{len(rows)}" value="0"></progress><output></output><a></a><p role="status"></p></div>\n'
    return head + '<div class="plan no-audio">\n' + "\n".join(out) + "\n</ol>\n</div>"


# 章の見取り図とは別に、分野全体の代表図を表紙に使う
COVERS = {
    1: ("assets/results/bracket.png", "構造解析"),
    2: ("assets/results/sink.png", "熱解析・熱構造解析"),
    3: ("part3/fig/ch02/P1_3階の模型のモード.gif", "振動解析"),
    4: ("part4/fig/ch01/P1_塑性域_FrontISTR.png", "非線形有限要素法"),
    5: ("part5/fig/ch01/02_棒をOIで直す.png", "データ同化"),
    6: ("part6/fig/ch01/08_体積率と形.png", "トポロジー最適化"),
    7: ("part7/fig/ch09/modes.svg", "計算力学技術者（振動１級）"),
    8: ("part8/fig/ch01/モーターの中身.webp", "1D CAE"),
}


def build(lang, parts):
    ja, d = lang == "ja", OUT / lang
    d.mkdir(parents=True)
    nav, top = ["  - " + ("はじめに" if ja else "Introduction") + ": index.md", "  - " + ("学習計画（1 日 1 時間）" if ja else "Study plan (one hour a day)") + ": plan.md"], []
    if ja:
        for slug, heading in (("practice", "実験による妥当性確認"), ("iot", "IoTデバイス"),
                              ("ds18b20", "デジタル温度計の製作"), ("max31856", "MAX31856の構築"), ("machine", "工作機械の設計"), ("flow", "流体解析"),
                              ("openlb", "OpenLB のインストールと格子ボルツマン法の特徴"),
                              ("lbm", "格子ボルツマン法の基礎"), ("channel", "平行平板間の定常流と始動流"),
                              ("thermalflow", "熱流体解析と固体熱伝導の連成"), ("models", "衝突モデルと乱流モデル"),
                              ("results", "解析結果と数値データ")):
            nav.append(f"  - {heading}: {slug}.md")
            (d / f"{slug}.md").write_text("---\nno_en: true\n---\n\n" + (WEB / f"{slug}.md").read_text(encoding="utf-8"), encoding="utf-8")
    if ja:
        nav.insert(1, "  - 全ページ一覧: contents.md")
    for p in parts:
        n, en = p["no"], BOOK["parts"][str(p["no"])]
        name = f"第{n}部　{p['ja']}" if ja else f"Part {n}: {en['en']}"
        cards, todo, menu, folder, group = [], [], [], None, None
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
            if ja and c["group"] != group:                # 編の変わり目：左の目次を1段下げ、表紙に見出しを入れる
                group = c["group"]
                menu.append(f'    - "{group}":')
                if cards:
                    cards.append('</div>\n')
                cards.append(f'### {group}\n\n<div class="chapters">')
            pad = "      " if group else "    "
            menu.append(f'{pad}- "{c["no"]} {title}": part{n}/{f}.md')
            more = src.parent / f"{c['no']:02}_補足.md"
            if ja and more.exists():
                (d / f"part{n}/{f}_more.md").write_text("---\nno_en: true\n---\n\n" + convert(more.read_text(encoding="utf-8"), folder.name), encoding="utf-8")
                more_title = re.search(r"^# (.+)$", more.read_text(encoding="utf-8"), re.M)[1]
                menu.append(f'{pad}- "{c["no"]} 補足　{more_title}": part{n}/{f}_more.md')
            if group is None and not cards:
                cards.append('<div class="chapters">')
            cards.append(f'<a href="{f}/"><img src="fig/{f}/00_計算の見取り図.png" alt="" loading="lazy"><strong>'
                         + (f"第{c['no']}章　" if ja else f"Chapter {c['no']}: ") + f"{title}</strong><span>{q}</span></a>")

            if ja and more.exists():
                image = re.search(r"!\[.*?\]\((.*?)\)", convert(more.read_text(encoding="utf-8"), folder.name))
                thumb = image[1] if image else f"fig/{f}/00_計算の見取り図.png"
                cards.append(f'<a href="{f}_more/"><img src="{thumb}" alt="" loading="lazy"><strong>第{c["no"]}章 補足</strong><span>{more_title}</span></a>')

        if folder:
            shutil.copytree(folder / "fig", d / f"part{n}/fig")
            rec = folder / "docs/計算の記録.md"
            if ja and rec.exists():
                (d / f"part{n}/record.md").write_text("---\nno_en: true\n---\n\n" + convert(rec.read_text(encoding="utf-8"), folder.name), encoding="utf-8")
                menu.append(f"    - 計算の記録: part{n}/record.md")
            label = "講座一覧" if ja else "All lessons"
            nav += [f'  - "{name}":', f'    - {label}: part{n}/index.md'] + menu
            cover, title = COVERS[n]
            if not ja:
                title = en["en"]
            count = sum(item.startswith("<a ") for item in cards)
            subtitle = f"第{n}部　全{count}講座を見る →" if ja else f"Part {n} · {count} lessons →"
            top.append(f'<a href="part{n}/"><img src="{cover}" alt="" loading="lazy"><strong>{title}</strong><span>{subtitle}</span></a>')
            body = ""
            body += "\n".join(cards) + "\n</div>\n"
            if ja and n == 1:
                body = '<a id="fem"></a>\n\n[有限要素法の基礎は第５章から](ch05.md)\n\n' + body
            if ja and todo:
                body += "\n準備中：" + "、".join(todo)
            flag = "---\nno_en: true\n---\n" if ja and not any(
                c["path"] and (ROOT / c["path"]).parent.joinpath(f'en/ch{c["no"]:02}.md').exists()
                for c in p["rows"]) else ""
            (d / f"part{n}/index.md").write_text(f"{flag}# {name}\n\n{body}", encoding="utf-8")
    top = ['<div class="chapters subjects">', *top, '</div>']
    index = (WEB / ("index.md" if ja else "index.en.md")).read_text(encoding="utf-8")
    for a, b in (("{{章}}", "\n".join(top)), ("{{REPO}}", REPO), ("{{NAME}}", BOOK[lang])):
        index = index.replace(a, b)
    (d / "index.md").write_text(index, encoding="utf-8")
    (d / "plan.md").write_text((WEB / f"plan.{lang}.md").read_text(encoding="utf-8").replace("{{PLAN}}", plan(lang, parts)), encoding="utf-8")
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
    from catalog import catalog
    catalog(ROOT, OUT, P, URL)
    print("載せた章:", {p["no"]: [c["no"] for c in p["rows"] if c["path"]] for p in P})
