"""Check actual Cloudflare deployment assets without requesting real ads."""
from pathlib import Path
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
import json
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'cloudflare-dist'
BASE='https://charlestech-website.cmdumlao.workers.dev/'
OLD='https://cmdumlao-ctrl.github.io/charlestech-website/'
ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
urls=[e.text for e in ET.parse(OUT/'sitemap.xml').findall('s:url/s:loc',ns)]
assert len(urls)==len(set(urls)) and len(urls)>=24
assert all(u.startswith(BASE) and not u.endswith('.html') for u in urls)
class Meta(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonical=[]
        self.og={}
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='link' and a.get('rel')=='canonical': self.canonical.append(a.get('href'))
        if tag=='meta' and a.get('property','').startswith('og:'): self.og[a['property']]=a.get('content')
for url in urls:
    rel=url[len(BASE):]
    path=OUT/(rel+'index.html' if rel.endswith('/') else rel+'.html' if rel else 'index.html')
    assert path.is_file(),url
    m=Meta()
    m.feed(path.read_text(encoding='utf-8'))
    assert m.canonical==[url],(path,m.canonical,url)
    if m.og.get('og:url'): assert m.og['og:url']==url,(path,m.og)
    if m.og.get('og:image'):
        image=m.og['og:image']
        assert image.startswith(BASE) and (OUT/image[len(BASE):]).is_file(),image
assert BASE+'sitemap.xml' in (OUT/'robots.txt').read_text(encoding='utf-8')
assert '12403952' in (OUT/'sw.js').read_text(encoding='utf-8')
for private in ['.git','.github','tools','docs','integrations','wrangler.jsonc','README.md','developer.html','release-analytics.js','release-analytics.css','screenshot-manager.js','screenshot-manager.css','application-publishing.js','provider-review.js']:
    assert not (OUT/private).exists(),private
cfg=json.loads((OUT/'site-config.json').read_text(encoding='utf-8'))
assert cfg['websiteAdvertising']['enabled'] is False
assert cfg['websiteAdvertising']['cloudflare']['adZoneId']=='12446455'
html=(OUT/'index.html').read_text(encoding='utf-8')
assert 'https://n6wxm.com' in html and 'https://my.rtmark.net https://jhnwr.com' in html
# Only the observed zone-specific connection is allowed; not script, image or frame access.
import re
csp=re.search(r'http-equiv="Content-Security-Policy" content="([^"]+)"',html,re.I).group(1)
directives={d.split()[0]:d.split()[1:] for d in csp.split(';') if d.strip()}
assert 'https://ldrws.com/401/12446455' in directives['connect-src']
assert 'https://ldrws.com' not in directives['connect-src']
assert sum('ldrws.com' in token for tokens in directives.values() for token in tokens)==1
assert 'ldrws.com' not in (ROOT/'index.html').read_text(encoding='utf-8')
for other in OUT.rglob('*.html'):
    if other != OUT/'index.html':
        assert 'ldrws.com' not in other.read_text(encoding='utf-8'),other
assert 'aichouphaugn.com' not in html
assert 'https://nap5k.com' not in html
assert 'https://n6wxm.com' not in (ROOT/'index.html').read_text(encoding='utf-8')
assert 'welcome-promo.js' not in html
assert html.count('<!-- CT_MONETAG_HEAD -->')==1
assert 'website-ads.js?v=31' in html
assert "s.dataset.zone='12446455'" not in html
assert not (OUT/'homepage.mjs').exists()
wrangler=json.loads((ROOT/'wrangler.jsonc').read_text())
assert wrangler['main']=='integrations/monetag-cloudflare/homepage.mjs'
assert wrangler['assets']['binding']=='ASSETS'
assert wrangler['assets']['run_worker_first']==['/','/index','/index.html']
assert cfg['websiteAdvertising']['cloudflare']['format']=='vignette-banner'
assert OLD in (ROOT/'sitemap.xml').read_text(encoding='utf-8')
assert 'href="'+OLD+'" data-github-website="true"' in html
assert 'href="developer.html"' not in html
assert 'CharlesTech promotional artwork</a>' not in html
print(f'Cloudflare artifact checks passed: {len(urls)} URLs, public assets, host isolation and advertising policy.')
