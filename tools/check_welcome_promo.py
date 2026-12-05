"""Mocked Cloudflare welcome screen tests; never load live advertising."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
origin='https://charlestech-website.cmdumlao.workers.dev/'
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width,height in ((320,640),(390,844),(768,1024),(1440,900),(844,390)):
        ctx=browser.new_context(viewport={'width':width,'height':height})
        def route(r):
            path=r.request.url.removeprefix(origin).split('?')[0]
            if r.request.url.startswith(origin) and (path in ('welcome-promo.js','welcome-promo.css','logo.svg') or path in ['artwork/'+x+'.svg' for x in ('solar-learning-studio','dj-future-studio','dj-ultimate-beat','puzzle-collection','arcade-collection','ct-arcade','usb-port-share-tool')]):
                r.fulfill(path=str(ROOT/path))
            elif r.request.url.startswith(origin) and path in ('','index.html'):
                r.fulfill(content_type='text/html',body='<link rel="stylesheet" href="welcome-promo.css"><main>Website content</main><script src="welcome-promo.js" defer></script>')
            else: r.abort()
        ctx.route('**/*',route)
        page=ctx.new_page()
        page.goto(origin)
        dialog=page.locator('#ct-welcome-promo')
        dialog.wait_for(state='visible')
        assert page.locator('#ct-welcome-skip').is_enabled()
        first=dialog.get_attribute("data-promotion")
        assert first=="solar-learning-studio"
        assert page.locator(".ct-welcome-art").evaluate("e=>e.complete && e.naturalWidth>0") or page.locator(".ct-welcome-art").evaluate("e=>e.decode().then(()=>true)")
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.locator('#ct-welcome-skip').click()
        dialog.wait_for(state='detached')
        page.reload()
        assert dialog.count()==0
        page.evaluate("sessionStorage.removeItem('ct-welcome-promo-v1')")
        page.reload()
        dialog.wait_for(state='visible')
        assert dialog.get_attribute('data-promotion')=='dj-future-studio'
        dialog.wait_for(state='detached',timeout=8000)
        page.evaluate("sessionStorage.removeItem('ct-welcome-promo-v1')")
        page.goto(origin+'?ct-welcome=off')
        assert dialog.count()==0
        ctx.close()
    browser.close()
print('PASS: welcome skip, countdown, session frequency, bypass, and viewport fixtures')
