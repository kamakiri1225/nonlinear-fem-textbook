"""docs/ の本文から、サイトの原稿 _site_src/ を作る。

  pip install -r web/requirements.txt
  python web/prepare.py
  mkdocs serve -f web/mkdocs.yml      # http://127.0.0.1:8000 で見る

本文は docs/ だけを直す。_site_src/ と _site/ は毎回作り直す。
"""
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site_src"
REPO = "https://github.com/kamakiri1225/nonlinear-fem-textbook"


def page_name(stem):
    return "record.md" if stem == "計算の記録" else f"ch{stem[:2]}.md"


def convert(text):
    text = text.replace("](../fig/", "](fig/")

    def to_repo(m):                                    # プログラムと入力は GitHub の画面へ
        kind = "tree" if m[1].endswith("/") else "blob"
        return f"]({REPO}/{kind}/main/{m[1]})"
    text = re.sub(r"\]\(\.\./((?:python|frontistr)/[^)]*)\)", to_repo, text)
    text = text.replace("<details>", '<details markdown="1">')   # 折りたたみの中も変換する
    # 見出しの式は、右の目次では式にならないので文字にする
    text = re.sub(r"^#+ .*\$.*$", lambda m: m[0].replace(r"\xi", "ξ").replace("$", ""), text, flags=re.M)
    # 1 行の別行立ての式は、前後を空けないと文の一部として扱われる
    return re.sub(r"^(\$\$.+\$\$)[ ]*$", r"\n\1\n", text, flags=re.M)


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    pages = sorted((ROOT / "docs").glob("*.md"))
    for p in pages:
        (OUT / page_name(p.stem)).write_text(convert(p.read_text(encoding="utf-8")), encoding="utf-8")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| \d+ \| \[(.+?)\]\(docs/(\d\d)_.+?\) \| (.+?) \|$", readme, flags=re.M)
    assert len(rows) == len(pages) - 1, "README の章の表と docs/ の数が合わない"
    cards = "\n".join(
        f'<a href="ch{n}/"><img src="fig/ch{n}/00_計算の見取り図.png" alt="">'
        f"<strong>第{int(n)}章　{title}</strong><span>{q}</span></a>" for title, n, q in rows)
    index = (ROOT / "web/index.md").read_text(encoding="utf-8").replace("{{章}}", cards).replace("{{REPO}}", REPO)
    (OUT / "index.md").write_text(index, encoding="utf-8")
    shutil.copytree(ROOT / "fig", OUT / "fig")
    shutil.copytree(ROOT / "web/assets", OUT / "assets")
    print(f"{len(pages) + 1} ページ → {OUT.name}/")


if __name__ == "__main__":
    main()
