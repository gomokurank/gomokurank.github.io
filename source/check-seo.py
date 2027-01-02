"""Check crawlability and consistency across rendered pages and answer data."""
import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET

import seo

root = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
base = 'https://gomokurank.github.io/'


class Page(HTMLParser):
    def __init__(self, raw):
        super().__init__(convert_charrefs=True)
        self.meta, self.links, self.text, self.schemas = {}, [], [], []
        self.script = None
        self.feed(raw)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'meta':
            self.meta[a.get('name', a.get('property'))] = a.get('content')
        elif tag == 'link':
            self.links.append(a)
        elif tag == 'script':
            self.script = a.get('type')

    def handle_data(self, text):
        if self.script == 'application/ld+json':
            self.schemas.append(json.loads(text))
        elif self.script is None:
            self.text.append(text)

    def handle_endtag(self, tag):
        if tag == 'script':
            self.script = None


canonicals = set()
for path in root.rglob('*.html'):
    doc = Page(path.read_text(encoding='utf-8'))
    if path.name == '404.html':
        assert doc.meta['robots'] == 'noindex'
        continue
    canonical = [x['href'] for x in doc.links if x.get('rel') == 'canonical']
    assert len(canonical) == 1, path
    url = base + path.relative_to(root).as_posix().removesuffix('index.html')
    assert canonical == [url] and url not in canonicals, (path, canonical)
    canonicals.add(url)
    assert doc.meta['description'] and 'noindex' not in doc.meta['robots'], path
    assert doc.meta['twitter:title'] == doc.meta['og:title'], path
    assert doc.meta['og:url'] == url, path
    assert any(x.strip() for x in doc.text), path

tree = ET.parse(root / 'sitemap.xml')
ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9',
      'x': 'http://www.w3.org/1999/xhtml'}
assert {x.text for x in tree.findall('s:url/s:loc', ns)} == canonicals
for item in tree.findall('s:url', ns):
    alts = item.findall('x:link', ns)
    if alts:
        assert {x.attrib['hreflang'] for x in alts} == {*seo.COPY, 'x-default'}

answers = json.loads((root / 'data/search-answers.json').read_text(encoding='utf-8'))
assert set(answers['answers']) == set(seo.COPY)
for language, pairs in answers['answers'].items():
    prefix = '' if language == 'en' else language + '/'
    path = root / prefix / 'faq/index.html'
    raw = path.read_text(encoding='utf-8')
    doc = Page(raw)
    schema = [x for x in doc.schemas if x['@type'] == 'FAQPage']
    assert len(schema) == 1 and len(pairs) == 10, language
    assert [x['name'] for x in schema[0]['mainEntity']] == [x['question'] for x in pairs]
    assert [x['acceptedAnswer']['text'] for x in schema[0]['mainEntity']] == [x['answer'] for x in pairs]
    visible = ' '.join(doc.text)
    for i, pair in enumerate(pairs, 1):
        assert pair['question'] in visible and pair['answer'] in visible, (language, i)
        assert f'id="answer-{i}"' in raw and pair['url'] == f'{base}{prefix}faq/#answer-{i}'

home = Page((root / 'index.html').read_text(encoding='utf-8'))
assert home.meta['google-site-verification'] == seo.GOOGLE_VERIFICATION
assert f'Sitemap: {base}sitemap.xml' in (root / 'robots.txt').read_text()
print(f'PASS SEO: {len(canonicals)} unique canonical pages, sitemap parity, 6 languages, 60 visible/schema/JSON answers, ownership tag')
