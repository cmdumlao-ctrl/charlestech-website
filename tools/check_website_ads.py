"""Test staged website advertising with local fixtures only. No live advertising traffic."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
import json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "site-config.json").read_text())
APP_COUNT = len(json.loads((ROOT / "application-catalogue.json").read_text())["applications"])
SCRIPT = CONFIG["websiteAdvertising"]["scriptUrl"]
assert SCRIPT == "https://nap5k.com/tag.min.js"
assert CONFIG["websiteAdvertising"]["enabled"] is False
assert CONFIG["websiteAdvertising"]["cloudflare"]["enabled"] is True
assert CONFIG["websiteAdvertising"]["cloudflare"]["adZoneId"] == "12446455"
VIGNETTE = CONFIG['websiteAdvertising']['cloudflare']['scriptUrl']
assert VIGNETTE == 'https://n6wxm.com/vignette.min.js'
ENDPOINT = 'https://ldrws.com/401/12446455'
HTML = (ROOT / "index.html").read_text()
assert "https://nap5k.com" not in HTML and "https://n6wxm.com" not in HTML, "GitHub source CSP must stay unchanged"
assert "welcome-promo.js" not in HTML
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/"

def exercise(browser, width, enabled, invalid=False, fail=False, bad_config=False, cloudflare=False):
    origin = 'https://charlestech-website.cmdumlao.workers.dev/' if cloudflare else base
    zone = '12446455' if cloudflare else '12399029'
    provider_script = VIGNETTE if cloudflare else SCRIPT
    ctx = browser.new_context(viewport={"width": width, "height": 900}, service_workers="block")
    requests = []
    endpoint_requests = []
    cfg = json.loads(json.dumps(CONFIG))
    if cloudflare:
        cfg["websiteAdvertising"]["cloudflare"]["enabled"] = enabled
        if invalid:
            cfg["websiteAdvertising"]["cloudflare"]["adZoneId"] = "12399029"
    else:
        cfg["websiteAdvertising"]["enabled"] = enabled
        if invalid:
            cfg["websiteAdvertising"]["zoneId"] = "invalid"
    def route_all(route):
        url = route.request.url
        if url in (SCRIPT, VIGNETTE):
            assert url == provider_script, 'Unexpected ad format'
            requests.append(url)
            if fail:
                route.abort()
            else:
                route.fulfill(status=200, content_type="application/javascript",
                              body="window.__ctMockAds=(window.__ctMockAds||0)+1;")
        elif url.startswith("https://ldrws.com/"):
            endpoint_requests.append(url)
            route.fulfill(status=200, content_type="text/plain",
                          headers={"Access-Control-Allow-Origin": "*"}, body="mock response")
        elif url == origin + "index.html":
            # Simulate the Cloudflare build permission; all provider requests are intercepted.
            html = HTML.replace("script-src 'self' 'unsafe-inline';",
                                "script-src 'self' 'unsafe-inline' "+("https://n6wxm.com;" if cloudflare else "https://nap5k.com;"), 1)
            if cloudflare:
                html = html.replace("connect-src 'self' https://api.github.com https://formspree.io;",
                                    "connect-src 'self' https://api.github.com https://formspree.io https://my.rtmark.net https://jhnwr.com "+ENDPOINT+";", 1)
            route.fulfill(status=200, content_type="text/html", body=html)
        elif url.startswith(origin + "site-config.json"):
            route.fulfill(status=500 if bad_config else 200, content_type="application/json",
                          body=json.dumps(cfg))
        elif url.startswith("https://api.github.com/"):
            route.fulfill(status=200, content_type="application/json", body="[]")
        elif cloudflare and url.startswith(origin):
            response = route.fetch(url=base + url[len(origin):])
            route.fulfill(response=response)
        elif url.startswith(base):
            route.continue_()
        else:
            route.abort()
    ctx.route("**/*", route_all)
    page = ctx.new_page()
    try:
        page.goto(origin + "index.html", wait_until="networkidle")
        panel = page.locator("#ct-website-ad-preferences")
        assert not requests, "Provider requested before consent"
        if not enabled or invalid or bad_config:
            assert panel.count() == 0, "Unexpected controls for disabled/invalid configuration"
            assert page.locator("#grid .app").count() == APP_COUNT
            return
        panel.wait_for(state="visible")
        allow = page.locator("#ct-ads-allow")
        deny = page.locator("#ct-ads-decline")
        assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2"), "Mobile overflow"
        deny.click()
        assert not requests
        assert not panel.is_visible()
        page.reload(wait_until="networkidle")
        page.locator("#ct-ads-settings").click()
        panel.wait_for(state="visible")
        assert not requests, "Denied preference not respected after reload"
        allow.click()
        if fail:
            page.locator("#ct-ads-settings").click()
            panel.get_by_role("status").filter(has_text="Advertising unavailable").wait_for()
        else:
            page.locator(f'script[data-zone="{zone}"]').wait_for(state="attached")
            # Wait for execution, not merely insertion of an async script.
            from time import monotonic, sleep
            deadline = monotonic() + 8
            while page.evaluate("window.__ctMockAds || 0") != 1 and monotonic() < deadline:
                page.wait_for_timeout(100)
            assert page.evaluate("window.__ctMockAds") == 1, "Mock provider did not execute"
        assert len(requests) == 1
        if cloudflare and not fail:
            # Browser-enforced CSP, intercepted before any actual third-party request.
            assert page.evaluate("(url) => fetch(url).then(r => r.ok, () => false)", ENDPOINT+"?fixture=1")
            assert not page.evaluate("(url) => fetch(url).then(r => r.ok, () => false)", "https://ldrws.com/401/unrelated")
            assert endpoint_requests == [ENDPOINT+"?fixture=1"], endpoint_requests
        if not panel.is_visible():
            page.locator("#ct-ads-settings").click()
        allow.click()
        assert len(requests) == 1, "Repeated request in same page"
        assert page.locator("#grid .app").count() == APP_COUNT, "Catalogue interrupted"
        page.reload(wait_until="networkidle")
        page.locator("#ct-ads-settings").click()
        panel.wait_for(state="visible")
        assert len(requests) == 2, "Consent persistence not respected"
        deny.click()
        page.wait_for_load_state("networkidle")
        page.locator("#ct-ads-settings").click()
        panel.wait_for(state="visible")
        assert len(requests) == 2, "Request after withdrawal"
        assert page.evaluate("localStorage.getItem('ct-website-ads-consent-v1')") == "deny"
    finally:
        ctx.close()

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        for width in (320, 390, 1440):
            exercise(browser, width, False)
            exercise(browser, width, True)
        exercise(browser, 390, True, invalid=True)
        exercise(browser, 390, True, fail=True)
        exercise(browser, 390, True, bad_config=True)
        exercise(browser, 390, False, cloudflare=True)
        exercise(browser, 390, True, cloudflare=True)
        exercise(browser, 390, True, invalid=True, cloudflare=True)
        browser.close()
finally:
    server.shutdown()
print("PASS: 12 advertising fixture scenarios; no real ad requests.")
