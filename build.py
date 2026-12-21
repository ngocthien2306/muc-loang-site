"""Dựng trang hỗ trợ, quyền riêng tư, điều khoản cho 11 ngôn ngữ từ strings/*.json.

Chạy: python3 build.py
- strings/<lang>.json: chữ của trang (bản gốc en.json, các bản dịch giữ nguyên khoá và chỗ thay {…}).
- strings/_game_terms.json: tên mục trong game theo từng ngôn ngữ, để hướng dẫn khớp chữ trên màn hình.
Kết quả: <lang>/index.html, <lang>/privacy.html, <lang>/terms.html, và ba trang gốc tiếng Anh tự chuyển
sang ngôn ngữ của trình duyệt.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
DATE = '2026-12-20'
ISSUES = 'https://github.com/ngocthien2306/muc-loang-site/issues/new'
EULA = 'https://www.apple.com/legal/internet-services/itunes/dev/stdeula/'
# thứ tự giống danh sách ngôn ngữ trong game; mã thư mục, mã lang của HTML
LANGS = [('en', 'en'), ('vi', 'vi'), ('de', 'de'), ('es', 'es'), ('fr', 'fr'), ('it', 'it'), ('pt', 'pt-BR'), ('ru', 'ru'), ('zh', 'zh-Hans'), ('tw', 'zh-Hant'), ('ja', 'ja'), ('ko', 'ko')]
PAGES = ['index', 'privacy', 'terms']

terms = json.loads((ROOT / 'strings/_game_terms.json').read_text())
STYLE = """  body { font: 17px/1.55 Georgia, 'Noto Serif', serif; max-width: 660px; margin: 0 auto; padding: 24px 18px 60px; background: #f4ead4; color: #2e2418; }
  h1 { font-size: 26px; margin: 0 0 2px; }
  h2 { font-size: 21px; margin: 28px 0 8px; }
  h3 { font-size: 17px; margin: 18px 0 2px; }
  p, li { margin: 4px 0 10px; }
  small, .note { color: #7a6a52; font-size: 14px; }
  a { color: #23408e; }
  nav { margin: 14px 0 0; display: flex; gap: 14px; flex-wrap: wrap; }
  nav a.on { font-weight: bold; color: #2e2418; text-decoration: none; }
  .langs { margin-top: 36px; padding-top: 14px; border-top: 1px solid #d8c9a6; font-size: 14px; line-height: 2; }
  .langs a { margin-right: 12px; white-space: nowrap; }"""
# trang gốc: nếu trình duyệt dùng ngôn ngữ khác tiếng Anh mà có bản dịch thì chuyển sang
REDIRECT = """<script>
(function () {
  var have = %s, page = %s;
  var ls = (navigator.languages || [navigator.language || 'en']).map(function (l) { return String(l).toLowerCase(); });
  for (var i = 0; i < ls.length; i++) {
    var c = ls[i].split('-')[0];
    if (c === 'en') return;
    if (have.indexOf(c) >= 0) { location.replace(c + '/' + page); return; }
  }
})();
</script>"""


def fill(s: str, t: dict) -> str:
    def rep(m):
        k = m.group(1)
        if k == 'issues':
            return ISSUES
        if k == 'eula':
            return EULA
        if k == 'date':
            return DATE
        return html.escape(t[k])
    return re.sub(r'\{(\w+)\}', rep, s)


def page(code: str, hl: str, name: str, prefix: str, redirect: bool) -> str:
    s = json.loads((ROOT / f'strings/{code}.json').read_text())
    t = terms[code]
    F = lambda x: fill(x, t)
    file = 'index.html' if name == 'index' else f'{name}.html'
    titles = {'index': s['support_title'], 'privacy': t['privacy'], 'terms': t['terms']}
    nav = ''.join(
        f'<a href="{prefix}{code}/{p if p != "index" else ""}{".html" if p != "index" else ""}"{" class=\"on\"" if p == name else ""}>{html.escape(titles[p] if p != "index" else s["nav_support"])}</a>'
        for p in PAGES
    )
    if name == 'index':
        body = f"""<h2>{html.escape(s['support_title'])}</h2>
<p>{F(s['support_intro'])}</p>
<h3>{F(s['faq1_q'])}</h3>
<p>{F(s['faq1_a'])}</p>
<h3>{F(s['faq2_q'])}</h3>
<p>{F(s['faq2_a'])}</p>
<h3>{F(s['faq3_q'])}</h3>
<p>{F(s['faq3_a'])}</p>"""
    elif name == 'privacy':
        items = ''.join(f'\n  <li>{F(x)}</li>' for x in s['privacy_items'])
        body = f"""<h2>{html.escape(t['privacy'])}</h2>
<small>{F(s['updated'])}</small>
<p>{F(s['privacy_intro'])}</p>
<ul>{items}
</ul>
<p>{F(s['privacy_change'])}</p>"""
    else:
        items = ''.join(f'\n  <li>{F(x)}</li>' for x in s['terms_items'])
        body = f"""<h2>{html.escape(t['terms'])}</h2>
<small>{F(s['updated'])}</small>
<ul>{items}
</ul>"""
    if code != 'en' and name != 'index':
        body += f"\n<p class=\"note\">{F(s['translation_note'])}</p>"
    langs = ''.join(
        f'<a href="{prefix}{c}/{file if name != "index" else ""}" hreflang="{h}" lang="{h}">{html.escape(terms[c]["lang_name"])}</a>'
        for c, h in LANGS
    )
    alts = ''.join(f'\n<link rel="alternate" hreflang="{h}" href="{prefix}{c}/{file if name != "index" else ""}">' for c, h in LANGS)
    rd = REDIRECT % (json.dumps([c for c, _ in LANGS if c != 'en']), json.dumps(file if name != 'index' else '')) if redirect else ''
    return f"""<!doctype html>
<html lang="{hl}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mực Loang · Ink Bloom · {html.escape(titles[name])}</title>{alts}
{rd}
<style>
{STYLE}
</style>
</head>
<body>
<h1>Mực Loang · Ink Bloom</h1>
<small>{html.escape(s['tagline'])}</small>
<nav>{nav}</nav>
{body}
<div class="langs">{html.escape(s['languages'])}: {langs}</div>
</body>
</html>
"""


for code, hl in LANGS:
    d = ROOT / code
    d.mkdir(exist_ok=True)
    for name in PAGES:
        (d / f'{name}.html').write_text(page(code, hl, name, '../', False))
# trang gốc: bản tiếng Anh, giữ nguyên các đường link đã dùng
for name in PAGES:
    (ROOT / f'{name}.html').write_text(page('en', 'en', name, '', True))
print('xong:', len(LANGS), 'ngôn ngữ ×', len(PAGES), 'trang')
