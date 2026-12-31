from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import re
import sys
import json

ROOT = Path(__file__).resolve().parents[1]
errors = []
class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.ids = set()
        self.links = []
        self.lang = False
        self.title = False
        self.main = False
        self.description = False
        self.viewport = False
        self.canonical = None
        self.noindex = False
        self.csp = False
        self.h1 = 0
        self.og = set()
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'html':
            self.lang = bool(a.get('lang'))
        if tag == 'title':
            self.title = True
        if tag == 'main':
            self.main = True
        if tag == 'h1':
            self.h1 += 1
        if tag == 'meta':
            self.noindex |= a.get('name') == 'robots' and 'noindex' in a.get('content','').lower()
            self.description |= a.get('name') == 'description' and bool(a.get('content'))
            self.viewport |= a.get('name') == 'viewport' and bool(a.get('content'))
            self.csp |= a.get('http-equiv','').lower() == 'content-security-policy' and bool(a.get('content'))
            if a.get('property','').startswith('og:') and a.get('content'):
                self.og.add(a['property'])
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonical = a.get('href')
        if tag == 'img' and 'alt' not in a:
            errors.append(f'{self.path}: image missing alt')
        if tag == 'a' and a.get('target') == '_blank' and 'noopener' not in a.get('rel','').split():
            errors.append(f'{self.path}: external new-tab link missing noopener')
        if a.get('id'):
            if a['id'] in self.ids:
                errors.append(f'{self.path}: duplicate ID {a["id"]}')
            self.ids.add(a['id'])
        for key in ('href', 'src'):
            if a.get(key):
                self.links.append(a[key])
    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

pages = {}
for path in ROOT.glob('*.html'):
    parser = Page(path.name)
    parser.feed(path.read_text(encoding='utf-8'))
    pages[path.resolve()] = parser
    if not (parser.lang and parser.title and parser.main and parser.description and parser.viewport and parser.csp):
        errors.append(f'{path.name}: missing language, title, main, description, viewport or CSP')
    expected = 'https://tonyb760.github.io/' + ('' if path.name == 'index.html' else path.name)
    if path.name == 'ai-security.html':
        expected = 'https://tonyb760.github.io/research.html'
    if parser.canonical != expected:
        errors.append(f'{path.name}: incorrect canonical URL')
    if parser.h1 != 1:
        errors.append(f'{path.name}: expected one H1, found {parser.h1}')
    if not {'og:title','og:description','og:image','og:url','og:type'}.issubset(parser.og):
        errors.append(f'{path.name}: incomplete Open Graph metadata')
for path, page in pages.items():
    for link in page.links:
        url = urlsplit(link)
        if url.scheme or url.netloc:
            continue
        target = (path.parent / unquote(url.path)).resolve() if url.path else path
        if target.is_dir():
            target = target / 'index.html'
        if not target.is_relative_to(ROOT) or not target.exists():
            errors.append(f'{path.name}: missing local target {link}')
        elif url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
            errors.append(f'{path.name}: missing anchor {link}')
patterns = [r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----', r'gh[pousr]_[A-Za-z0-9]{30,}', r'AKIA[A-Z0-9]{16}', r'sk-[A-Za-z0-9_-]{32,}']
for path in ROOT.rglob('*'):
    if not path.is_file() or '.git' in path.parts or path.suffix not in {'.html','.js','.css','.md','.txt','.json','.xml','.svg'}:
        continue
    for pattern in patterns:
        if re.search(pattern, path.read_text(encoding='utf-8')):
            errors.append(f'{path.relative_to(ROOT)}: possible secret pattern')
import xml.etree.ElementTree as ET
sitemap = ET.parse(ROOT / 'sitemap.xml')
urls = {n.text for n in sitemap.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
expected_urls = {'https://tonyb760.github.io/' + ('' if p.name == 'index.html' else p.name) for p in pages if not pages[p].noindex}
if urls != expected_urls:
    errors.append('sitemap mismatch: ' + str(urls ^ expected_urls))
if 'Sitemap: https://tonyb760.github.io/sitemap.xml' not in (ROOT / 'robots.txt').read_text():
    errors.append('robots.txt sitemap declaration missing')
# Search metadata is tied to the canonical public identity and article.
def graph_nodes(name):
    html = (ROOT / name).read_text(encoding='utf-8')
    nodes = []
    for block in re.findall(r'<script type="application/ld\+json">([\s\S]*?)</script>', html):
        try:
            data = json.loads(block)
            nodes.extend(data.get('@graph', [data]))
        except (ValueError, TypeError, AttributeError) as exc:
            errors.append(f'{name}: invalid JSON-LD: {exc}')
    return nodes

home_nodes = graph_nodes('index.html')
person = next((n for n in home_nodes if n.get('@type') == 'Person'), {})
profile = next((n for n in home_nodes if n.get('@type') == 'ProfilePage'), {})
if not person.get('@id') or profile.get('mainEntity', {}).get('@id') != person.get('@id'):
    errors.append('index.html: ProfilePage author identity is inconsistent')
article = next((n for n in graph_nodes('bm-e001.html') if n.get('@type') == 'Article'), {})
if not article or article.get('author', {}).get('@id') != person.get('@id'):
    errors.append('bm-e001.html: Article author does not match profile')
if article.get('url') != 'https://tonyb760.github.io/bm-e001.html' or article.get('datePublished') != '2026-12-08':
    errors.append('bm-e001.html: publication URL/date mismatch')
for value in article.get('image', []):
    u = urlsplit(value.get('url', '') if isinstance(value, dict) else value)
    if u.netloc == 'tonyb760.github.io' and not (ROOT / u.path.lstrip('/')).is_file():
        errors.append('bm-e001.html: structured data image missing')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'PASS: {len(pages)} HTML pages; local links, IDs, metadata, sitemap, image alt, new-tab safety and basic secret checks')
