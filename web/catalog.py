"""Build a public table of contents and private, editable manuscript links."""
from html import escape
from pathlib import Path
from urllib.parse import quote
import re


def catalog(root, out, parts, base):
    sources = {'index.md': ['web/index.md', 'web/book.json'],
               'plan.md': ['web/plan.ja.md', 'web/plan.tsv']}
    if (root/'web/make.tsv').exists():
        sources['plan.md'].append('web/make.tsv')
    names = {}
    for part in parts:
        folder = f"part{part['no']}"
        names[folder] = f"第{part['no']}部　{part['ja']}"
        sources[folder+'/index.md'] = ['README.md', 'web/prepare.py']
        for row in part['rows']:
            if row['path']:
                src = Path(row['path'])
                n = f"{row['no']:02}"
                sources[f'{folder}/ch{n}.md'] = [src.as_posix()]
                sources[f'{folder}/ch{n}_more.md'] = [src.with_name(n+'_補足.md').as_posix()]
                sources[folder+'/record.md'] = [src.with_name('計算の記録.md').as_posix()]
    nav = (out/'ja.yml').read_text(encoding='utf-8')
    pages = re.findall(r'^ +- (.+): (\S+\.md)$', nav, re.M)
    pages = [(t.strip('"'),p) for t,p in pages if p!='contents.md']
    if {p for t,p in pages} != {p.relative_to(out/'ja').as_posix() for p in (out/'ja').rglob('*.md')}:
        raise ValueError('目次と原稿が一致しません')
    public = ['---','no_en: true','---','# 全ページ一覧','',
              f'日本語版の全{len(pages)}ページを目次順に並べました。番号と題名を押すと本文が開きます。英訳があるページには英語版を併記しています。','']
    local = ['# 原稿一覧','','題名から原稿を開きます。保存だけでは公開版に反映されません。部の目次は README.md の章表から生成します。','']
    html = ['<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>原稿一覧</title><style>body{font:16px/1.7 sans-serif;color:#18314a;margin:2em auto;padding:0 1em;max-width:62em}a{color:#075aa4}p{border-bottom:1px solid #ccd9dd;padding:.6em 0}input{padding:.6em;width:80%;max-width:30em}small{display:block}</style><h1>原稿一覧</h1>題名を押すと VS Code で原稿が開きます。保存だけでは公開版に反映されません。部の目次は README.md の章表を編集します。<br><input type="search" placeholder="番号・題名で絞り込み" oninput="document.querySelectorAll(\'p\').forEach(p=>p.hidden=!p.textContent.includes(this.value))">']
    previous = None
    for i,(title,page) in enumerate(pages,1):
        group = names.get(page.split('/')[0], '総合案内・分野別講座')
        if group != previous:
            for lines in (local,public):
                lines.extend(['','## '+group,''])
            html.append('<h2>'+escape(group)+'</h2>')
            previous = group
        if title in ['講座一覧','計算の記録']:
            title = group+'　'+title
        title = re.sub(r'^(\d+) ', r'第\1章　', title)
        label = f'{i:03}　{title}'
        url = base + re.sub(r'(?:^|/)index.md$', lambda m: '/' if m[0].startswith('/') else '',page).replace('.md','/')
        files = sources.get(page,['web/'+page]).copy()
        en = ''
        if (out/'en'/page).exists():
            en = '　[EN]('+base+'en/'+url[len(base):]+')'
            files.append({'index.md':'web/index.en.md','plan.md':'web/plan.en.md'}.get(page,
                         'web/book.json' if page.endswith('/index.md') else (Path(files[0]).parent/'en'/Path(page).name).as_posix()))
        public.append(f'- [{label}]({page})'+en)
        links, tags = [], []
        for j,path in enumerate(files):
            src = root/path
            if not src.is_file():
                raise FileNotFoundError(src)
            name = label if not j else ('英語版' if '/en/' in path or '.en.md' in path else Path(path).name)
            links.append(f'[{name}]({quote(path)})')
            tags.append(f'<a href="vscode://file/{quote(src.as_posix(),safe="/:")}">{escape(name)}</a>')
        local.append('- '+'　'.join(links)+f'　[サイト]({url})')
        html.append('<p>'+'　'.join(tags)+f'　<a href="{url}">サイト</a><small><a href="{(root/files[0]).as_uri()}">{escape(files[0])}</a></small></p>')
    (out/'ja/contents.md').write_text('\n'.join(public)+'\n',encoding='utf-8')
    (root/'原稿一覧.md').write_text('\n'.join(local)+'\n',encoding='utf-8')
    (root/'原稿一覧.html').write_text('\n'.join(html)+'</html>',encoding='utf-8')
