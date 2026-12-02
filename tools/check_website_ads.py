"""Test staged website advertising with local fixtures only. No live advertising traffic."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
import json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "site-config.json").read_text())
SCRIPT = CONFIG["websiteAdvertising"]["scriptUrl"]
assert SCRIPT == "https://nap5k.com/tag.min.js"
assert CONFIG["websiteAdvertising"]["enabled"] is False
HTML = (ROOT / "index.html").read_text()
assert "https://nap5k.com" not in HTML, "Production CSP must stay unchanged until approval"
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/"

def exercise(browser, width, enabled, invalid=False, fail=False, bad_config=False):
    ctx = browser.new_context(viewport={"width": width, "height": 900}, service_workers="block")
    requests = []
    cfg = json.loads(json.dumps(CONFIG))
    cfg["websiteAdvertising"]["enabled"] = enabled
    if invalid:
        cfg["websiteAdvertising"]["zoneId"] = "invalid"
    def route_all(route):
        url = route.request.url
        if url == SCRIPT:
            requests.append(url)
            if fail:
                route.abort()
            else:
                route.fulfill(status=200, content_type="application/javascript",
                              body="window.__ctMockAds=(window.__ctMockAds||0)+1;")
        elif url == base + "index.html":
            # This permission is test-only. The real production CSP is untouched.
            html = HTML.replace("script-src 'self' 'unsafe-inline';",
                                "script-src 'self' 'unsafe-inline' https://nap5k.com;", 1)
            route.fulfill(status=200, content_type="text/html", body=html)
        elif url.startswith(base + "site-config.json"):
            route.fulfill(status=500 if bad_config else 200, content_type="application/json",
                          body=json.dumps(cfg))
        elif url.startswith("https://api.github.com/"):
            route.fulfill(status=200, content_type="application/json", body="[]")
        elif url.startswith(base):
            route.continue_()
        else:
            route.abort()
    ctx.route("**/*", route_all)
    page = ctx.new_page()
    try:
        page.goto(base + "index.html", wait_until="networkidle")
        panel = page.locator("#ct-website-ad-preferences")
        assert not requests, "Provider requested before consent"
        if not enabled or invalid or bad_config:
            assert panel.count() == 0, "Unexpected controls for disabled/invalid configuration"
            assert page.locator("#grid .app").count() == 12
            return
        panel.wait_for(state="visible")
        allow = page.locator("#ct-ads-allow")
        deny = page.locator("#ct-ads-decline")
        assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2"), "Mobile overflow"
        deny.click()
        assert not requests
        page.reload(wait_until="networkidle")
        panel.wait_for(state="visible")
        assert not requests, "Denied preference not respected after reload"
        allow.click()
        if fail:
            panel.get_by_role("status").filter(has_text="Advertising unavailable").wait_for()
        else:
            page.locator('script[data-zone="12399029"]').wait_for(state="attached")
            page.wait_for_load_state("networkidle")
            assert page.evaluate("window.__ctMockAds") == 1
        assert len(requests) == 1
        allow.click()
        assert len(requests) == 1, "Repeated request in same page"
        assert page.locator("#grid .app").count() == 12, "Catalogue interrupted"
        page.reload(wait_until="networkidle")
        panel.wait_for(state="visible")
        assert len(requests) == 2, "Consent persistence not respected"
        deny.click()
        page.wait_for_load_state("networkidle")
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
        browser.close()
finally:
    server.shutdown()
print("PASS: 9 advertising fixture scenarios; no real ad requests.")
