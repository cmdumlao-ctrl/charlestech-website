"""Static security and publication configuration checks. Not a penetration test."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import json
ROOT=Path(__file__).resolve().parents[1]
errors=[]
class Audit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.csp=''
        self.links=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='meta' and a.get('http-equiv','').lower()=='content-security-policy':
            self.csp=a.get('content','')
        if tag=='a':
            self.links.append(a)
        if tag=='script' and a.get('src'):
            u=urlsplit(a['src'])
            if u.scheme or u.netloc: errors.append(f'Unexpected external script: {a["src"]}')
for p in ROOT.rglob('*.html'):
    if any(part in p.relative_to(ROOT).parts for part in ('.git','cloudflare-dist')): continue
    parser=Audit()
    parser.feed(p.read_text(encoding='utf-8'))
    if p.name!='404.html':
        if not parser.csp: errors.append(f'{p.name}: missing CSP')
        if "'unsafe-eval'" in parser.csp: errors.append(f'{p.name}: unsafe-eval enabled')
        if "object-src 'none'" not in parser.csp: errors.append(f'{p.name}: object-src not restricted')
    for a in parser.links:
        if a.get('target')=='_blank' and not set(a.get('rel','').split()).intersection({'noopener','noreferrer'}):
            errors.append(f'{p.name}: new tab missing rel protection')
        if a.get('href','').strip().lower().startswith('javascript:'):
            errors.append(f'{p.name}: javascript URL')
cfg=json.loads((ROOT/'site-config.json').read_text(encoding='utf-8'))
if cfg.get('advertising',{}).get('enabled') is not False: errors.append('Advertising must remain disabled until reviewed')
if cfg.get('contact',{}).get('enabled') is not False: errors.append('Direct submission must remain disabled until reviewed')
for e in errors: print('FAIL:',e)
print(f'Security/configuration checks: {len(errors)} errors')
raise SystemExit(bool(errors))
