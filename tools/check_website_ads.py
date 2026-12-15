"""Test consent UI and exact header tag with intercepted traffic; no live ads."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from urllib.parse import urlsplit, parse_qs
import json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'cloudflare-dist/index.html').read_text(encoding='utf-8')
CONFIG=json.loads((ROOT/'site-config.json').read_text(encoding='utf-8'))
TAG="<script>(function(s){s.dataset.zone='12446455',s.src='https://n6wxm.com/vignette.min.js'})([document.documentElement, document.body].filter(Boolean).pop().appendChild(document.createElement('script')))</script>"
MARKER='<!-- CT_MONETAG_HEAD -->'
ORIGIN='https://charlestech-website.cmdumlao.workers.dev/'
SCRIPT='https://n6wxm.com/vignette.min.js'
COOKIE='ct_monetag_consent_v2'
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT/'cloudflare-dist')))
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
def exercise(browser,width,mode):
    origin=ORIGIN if mode!='github' else 'https://cmdumlao-ctrl.github.io/'
    ctx=browser.new_context(viewport={'width':width,'height':900},service_workers='block')
    requests=[]
    cfg=json.loads(json.dumps(CONFIG))
    if mode=='disabled': cfg['websiteAdvertising']['cloudflare']['enabled']=False
    if mode=='invalid': cfg['websiteAdvertising']['cloudflare']['adZoneId']='123'
    def route_all(route):
        url=route.request.url
        if url==SCRIPT:
            requests.append(url)
            if mode=='fail': route.abort()
            else: route.fulfill(status=200,content_type='application/javascript',body='window.__ctMockAds=(window.__ctMockAds||0)+1;')
        elif url.startswith(origin) and urlsplit(url).path in ('/','/index.html','/index'):
            choices=[x.strip() for x in route.request.all_headers().get('cookie','').split(';') if x.strip().startswith(COOKIE+'=')]
            allowed=mode not in ('github','disabled','invalid','badconfig') and choices==[COOKIE+'=allow'] and 'off' not in parse_qs(urlsplit(url).query).get('ct-ads',[])
            html=HTML.replace(MARKER,'<meta name="ct-monetag-mode" content="enabled">'+TAG if allowed else '')
            route.fulfill(status=200,content_type='text/html',body=html)
        elif url.startswith(origin+'site-config.json'):
            route.fulfill(status=500 if mode=='badconfig' else 200,content_type='application/json',body=json.dumps(cfg))
        elif url.startswith('https://api.github.com/'):
            route.fulfill(status=200,content_type='application/json',body='[]')
        elif url.startswith(origin):
            route.fulfill(response=route.fetch(url=base+url[len(origin):]))
        else: route.abort()
    ctx.route('**/*',route_all)
    page=ctx.new_page()
    try:
        page.goto(origin,wait_until='networkidle')
        assert not requests
        panel=page.locator('#ct-website-ad-preferences')
        if mode in ('github','disabled','invalid','badconfig'):
            assert panel.count()==0
            return
        panel.wait_for(state='visible')
        assert page.evaluate('document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2')
        page.locator('#ct-ads-decline').click()
        assert not requests and not panel.is_visible()
        page.reload(wait_until='networkidle')
        assert not requests
        page.locator('#ct-ads-settings').click()
        with page.expect_navigation(wait_until='networkidle'):
            page.locator('#ct-ads-allow').click()
        assert len(requests)==1
        assert page.locator('meta[name="ct-monetag-mode"]').count()==1
        if mode!='fail': assert page.evaluate('window.__ctMockAds')==1
        page.locator('#ct-ads-settings').click()
        page.locator('#ct-ads-allow').click()
        assert len(requests)==1
        page.goto(origin+'?ct-ads=off',wait_until='networkidle')
        assert len(requests)==1
        page.goto(origin,wait_until='networkidle')
        assert len(requests)==2
        page.locator('#ct-ads-settings').click()
        with page.expect_navigation(wait_until='networkidle'):
            page.locator('#ct-ads-decline').click()
        assert len(requests)==2
        assert page.locator('meta[name="ct-monetag-mode"]').count()==0
        assert page.evaluate("document.cookie.includes('ct_monetag_consent_v2=deny')")
    finally: ctx.close()
try:
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        for width in (320,390,1440): exercise(browser,width,'normal')
        for mode in ('github','disabled','invalid','badconfig','fail'): exercise(browser,390,mode)
        browser.close()
finally: server.shutdown()
print('PASS: eight consent browser fixtures; no live ad requests.')
