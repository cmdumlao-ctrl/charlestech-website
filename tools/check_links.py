"""Audit internal links, assets, anchors and dynamic app routes in both public builds."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, urljoin, unquote
import json, re
ROOT=Path(__file__).resolve().parents[1]
HOSTS={'cmdumlao-ctrl.github.io':'/charlestech-website/','charlestech-website.cmdumlao.workers.dev':'/'}
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set(); self.links=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('id'): self.ids.add(a['id'])
        for k in ('href','src','poster','data-share-url','data-home-url'):
            if a.get(k): self.links.append(a[k])
        if tag=='meta' and a.get('property',a.get('name','')) in ('og:url','og:image','twitter:image'):
            if a.get('content'): self.links.append(a['content'])
def audit(directory,host):
    prefix=HOSTS[host]
    origin='https://'+host+prefix
    pages={}
    for p in directory.rglob('*.html'):
        if any(x in p.relative_to(directory).parts for x in ('.git','cloudflare-dist','tools','docs','integrations')): continue
        m=Page();m.feed(p.read_text(encoding='utf-8'));pages[p.resolve()]=m
    errors=[];external=set();checked=0
    for p,m in pages.items():
        rel=p.relative_to(directory).as_posix()
        for link in m.links:
            u=urlsplit(link)
            if u.scheme in ('mailto','tel','sms','data','blob'): continue
            if u.scheme and u.scheme not in ('http','https'):
                errors.append(f'{rel}: unsupported scheme {link}');continue
            dest=urlsplit(urljoin(origin+rel,link))
            if dest.hostname!=host:
                if dest.hostname: external.add(dest.scheme+'://'+dest.netloc+dest.path)
                continue
            if not dest.path.startswith(prefix):
                errors.append(f'{rel}: outside hosted path {link}');continue
            path=(directory/unquote(dest.path[len(prefix):])).resolve()
            if path.is_dir(): path=path/'index.html'
            if not path.exists() and host.endswith('workers.dev') and not path.suffix: path=path.with_suffix('.html')
            checked+=1
            if not path.is_relative_to(directory.resolve()) or not path.is_file():
                errors.append(f'{rel}: missing target {link}');continue
            frag=unquote(dest.fragment)
            if frag.startswith('app/'):
                slug=frag[4:]
                if not re.fullmatch('[a-z0-9-]+',slug) or not (directory/'apps'/ (slug+'.html')).is_file():
                    errors.append(f'{rel}: unknown application {link}')
            elif frag and path in pages and frag not in pages[path].ids:
                errors.append(f'{rel}: missing anchor {link}')
    print(f'{host}: {len(pages)} HTML pages, {checked} internal references, {len(external)} unique external destinations, {len(errors)} errors')
    for e in errors: print('FAIL:',e)
    return errors,external
a,x=audit(ROOT,'cmdumlao-ctrl.github.io')
b,y=audit(ROOT/'cloudflare-dist','charlestech-website.cmdumlao.workers.dev')
print('External destinations (inventory only; availability not asserted):')
for url in sorted(x|y): print(url)
raise SystemExit(bool(a or b))
