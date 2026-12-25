"""docs の原稿を、画像も式も入った 1 つの HTML にする（確認用）。 python check_page.py [原稿の名前]"""
import base64, re, sys
from pathlib import Path
import markdown
from latex2mathml.converter import convert
R = Path(__file__).resolve().parents[1]; NAME = sys.argv[1] if len(sys.argv) > 1 else "00_データ同化入門"; s = (R / f"docs/{NAME}.md").read_text("utf-8"); eq = []
def keep(m, block): eq.append(convert(m.group(1).strip(), display="block" if block else "inline")); return f"\n\nEQN{len(eq) - 1}X\n\n" if block else f"EQN{len(eq) - 1}X"
s = re.sub(r"\$\$(.+?)\$\$", lambda m: keep(m, True), s, flags=re.S); s = re.sub(r"\$([^$\n]+?)\$", lambda m: keep(m, False), s)
s = s.replace("<details>", '<details markdown="1">'); s = re.sub(r"!\[(.*?)\]\((.*?)\)", lambda m: f'<img alt="{re.sub("EQN.*?X", "", m[1])}" src="data:image/{Path(m[2]).suffix[1:]};base64,{base64.b64encode((R / "docs" / m[2]).read_bytes()).decode()}">', s)
md = markdown.Markdown(extensions=["tables", "sane_lists", "toc", "fenced_code", "md_in_html"], extension_configs={"toc": {"slugify": lambda v, sep: "s" + re.sub(r"\W+", "", v)[:40]}}); h = md.convert(s)
h = re.sub(r"<p>EQN(\d+)X</p>", lambda m: f'<div class="eq">{eq[int(m[1])]}</div>', h); f = lambda m: eq[int(m[1])]; h = re.sub(r"EQN(\d+)X", f, h); h = h.replace("<table>", '<div class="tb"><table>').replace("</table>", "</table></div>")
nav = "".join(f'<li><a href="#{t["id"]}">{t["name"]}</a></li>' for t in md.toc_tokens[0]["children"])
css = """body{font:17px/1.95 "Yu Gothic UI","Hiragino Sans",Meiryo,sans-serif;color:#222;margin:0 auto;max-width:820px;padding:18px}h1{font-size:1.65em;line-height:1.45}h2{color:#007567;border-bottom:3px solid #007567;margin-top:2.6em;line-height:1.5}h3{margin-top:2em;border-left:6px solid #007567;padding-left:.5em;line-height:1.5}img{display:block;width:100%;max-width:720px;margin:1.4em auto;height:auto}
.tb,.eq{overflow-x:auto;margin:1.2em 0}.eq math{font-size:1.12em}table{border-collapse:collapse;min-width:60%}th,td{border:1px solid #c5d3d0;padding:.4em .75em}th{background:#e6f2f0}nav{background:#f1f7f6;padding:.6em 1.2em;border-radius:8px}nav ul{padding-left:1.1em;margin:.3em 0}a{color:#00665a}@media(max-width:600px){body{font-size:16px;padding:12px}td,th{padding:.35em .5em}}"""
h = h.replace("<h3 id", f"<nav><b>もくじ</b><ul>{nav}</ul></nav><h3 id", 1)
(R / f"docs/{NAME[3:]}_確認用.html").write_text(f'<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{NAME[3:]}（確認用）</title><style>{css}</style><body>{h}</body></html>', "utf-8")
print("式", len(eq), "残り", len(re.findall(r"EQN\d+X", re.sub(r"base64,[^\"]*", "", h))), "$", re.sub(r"base64,[^\"]*", "", h).count("$"), "画像", h.count("<img"))
