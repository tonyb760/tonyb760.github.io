from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import re
import sys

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
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'html':
            self.lang = bool(a.get('lang'))
        if tag == 'title':
            self.title = True
        if tag == 'main':
            self.main = True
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
    if not (parser.lang and parser.title and parser.main):
        errors.append(f'{path.name}: missing language, title or main')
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
if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'PASS: {len(pages)} HTML pages; local links, IDs, metadata and basic secret checks')
