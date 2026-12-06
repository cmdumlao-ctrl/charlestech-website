"""Validate canonical and social metadata for public pages."""
from pathlib import Path
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
from urllib.parse import urlsplit
import struct
ROOT=Path(__file__).resolve().parents[1]
BASE='https://cmdumlao-ctrl.github.io/charlestech-website/'
errors=[]
class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta={}
        self.canonical=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='meta':
            self.meta[a.get('property',a.get('name',''))]=a.get('content','')
        if tag=='link' and a.get('rel')=='canonical': self.canonical.append(a.get('href'))
pages=['illustrated-user-manuals.html','application-resource-center.html','ultimate-arcade-manual.html','ultimate-arcade-showcase.html','ultimate-arcade/index.html','download-analytics.html','dj-ultimate-beat-manual.html','discover-apps.html','media-center.html','app-feedback.html','release-notifications.html','app-guide.html','compare-apps.html','app-faq.html','downloads-fil.html','downloads-fr.html','downloads-es.html','share-downloads.html','release-health.html','index.html','downloads.html','learning.html','appointments.html','beta-testing.html','about.html','contact.html','website-privacy.html','terms.html','privacy.html','services.html','smart-key-fob.html','computer-repair.html','laser-engraving.html','videos.html']+[p.relative_to(ROOT).as_posix() for p in sorted((ROOT/'apps').glob('*.html'))]
ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
urls=[e.text for e in ET.parse(ROOT/'sitemap.xml').findall('s:url/s:loc',ns)]
if len(set(urls))!=len(urls): errors.append('Duplicate sitemap URLs')
expected_urls={BASE+('' if path=='index.html' else path.removesuffix('index.html') if path.endswith('/index.html') else path) for path in pages}
for url in sorted(set(urls)-expected_urls): errors.append(f'Unexpected sitemap URL: {url}')
if BASE+'developer.html' in urls: errors.append('Noindex developer toolkit must not appear in sitemap')
for path in pages:
    m=Metadata()
    m.feed((ROOT/path).read_text(encoding='utf-8'))
    expected=BASE+('' if path=='index.html' else path.removesuffix('index.html') if path.endswith('/index.html') else path)
    if m.canonical!=[expected]: errors.append(f'{path}: incorrect canonical')
    if expected not in urls: errors.append(f'{path}: missing sitemap entry')
    for k in ('description','og:title','og:description','og:url','og:image','twitter:card'):
        if not m.meta.get(k): errors.append(f'{path}: missing {k}')
    if m.meta.get('og:url')!=expected: errors.append(f'{path}: wrong og:url')
    image=m.meta.get('og:image','')
    if image.startswith(BASE):
        f=ROOT/image[len(BASE):]
        if not f.is_file(): errors.append(f'{path}: missing preview image')
        else:
            data=f.read_bytes()
            if len(data)<24 or data[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',data[16:24])!=(1200,630): errors.append(f'{path}: invalid preview image')
    else: errors.append(f'{path}: nonlocal social image')
for e in errors: print('FAIL:',e)
print(f'Checked {len(pages)} SEO landing pages; {len(errors)} errors')
raise SystemExit(bool(errors))
