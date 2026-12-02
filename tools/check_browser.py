"""Browser regression tests using local HTTP and mocked external responses."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
import json
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/"
pages = sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*.html") if ".git" not in p.parts and "cloudflare-dist" not in p.parts)
failures = []
def require(condition, message):
    if not condition:
        failures.append(message)

def layout(page, label):
    result = page.evaluate("""() => {
      const w = document.documentElement.clientWidth;
      const offenders = [...document.querySelectorAll('main *, header *, footer *')].filter(e=>{
        if(e instanceof SVGElement || !e.getClientRects().length || getComputedStyle(e).visibility==='hidden')return false;
        const r=e.getBoundingClientRect();
        return r.width>0 && (r.right>w+2 || r.left < -2) && getComputedStyle(e).position!=='absolute';
      }).slice(0,8).map(e=>e.tagName+'.'+(typeof e.className==='string'?e.className:''));
      return {width:w,scroll:document.documentElement.scrollWidth,offenders};
    }""")
    require(result["scroll"] <= result["width"] + 2, f"{label}: document overflow {result}")
    require(not result["offenders"], f"{label}: elements outside viewport {result}")
    clipped = page.evaluate("""() => [...document.querySelectorAll('main h1,main h2,main h3,main p,main button,main a.btn,main label')].filter(e=>{
      if(!e.getClientRects().length||e.clientWidth===0||e.clientHeight===0)return false;
      const c=getComputedStyle(e);
      return (['hidden','clip'].includes(c.overflowX)&&e.scrollWidth>e.clientWidth+3)||
             (['hidden','clip'].includes(c.overflowY)&&e.scrollHeight>e.clientHeight+3);
    }).slice(0,10).map(e=>e.tagName+': '+e.textContent.trim().slice(0,80))""")
    require(not clipped, f"{label}: clipped text {clipped}")

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        for width in (320, 390, 768, 1024, 1440, 1920, 3840):
            ctx = browser.new_context(viewport={"width":width,"height":900})
            ctx.route("https://api.github.com/**",lambda route:route.fulfill(status=200,content_type="application/json",body="[]"))
            ctx.route("https://i.ytimg.com/**",lambda route:route.fulfill(status=200,content_type="image/svg+xml",body='<svg xmlns="http://www.w3.org/2000/svg" width="120" height="90"/>'))
            ctx.route("https://www.youtube-nocookie.com/**",lambda route:route.fulfill(status=200,content_type="text/html",body="<html><body>Mock player</body></html>"))
            page=ctx.new_page()
            errors=[]
            page.on("pageerror",lambda error:errors.append(str(error)))
            for path in pages:
                errors.clear()
                page.goto(base+path,wait_until="networkidle")
                layout(page,f"{path} @ {width}")
                if path.startswith("apps/"):
                    require(page.locator("#download-platforms .ct-download-card").count()>=1,f"Platform download cards {path} @ {width}")
                    require(page.locator("#download-platforms a.btn").count()==0,f"No fictitious downloads {path} @ {width}")
                    require(page.locator("#screenshots").count()==1,f"Screenshot gallery {path} @ {width}")
                require(not errors,f"{path} @ {width}: JavaScript errors {errors}")
            page.goto(base+"index.html",wait_until="networkidle")
            page.keyboard.press("Tab")
            require(page.locator(".ct-skip-main").evaluate("e=>document.activeElement===e"),f"Keyboard skip link @ {width}")
            page.keyboard.press("Enter")
            require(page.locator("#main-content").evaluate("e=>document.activeElement===e"),f"Skip to main content @ {width}")
            require(page.locator("#grid .app").count()==14, f"Catalogue @ {width}: expected 14 apps")
            if width<=560:
                require(page.locator("#grid .app-view").first.bounding_box()["height"]>=44,f"Touch target @ {width}")
            require(page.locator("#priority-apps .ct-priority-card").count()==4,f"Priority showcase @ {width}")
            page.locator("#category").select_option("Games")
            require(page.locator("#grid .app").count()==3,f"Games filter @ {width}")
            page.locator("#resetFilters").click()
            page.locator("#search").fill("Solar")
            require(page.locator("#grid .app").count()==1,f"Search @ {width}")
            page.locator("#resetFilters").click()
            page.locator("#search").fill("battery inverter")
            require(page.locator("#grid .app").count()==1,f"Feature keyword search @ {width}")
            page.locator("#resetFilters").click()
            page.locator('#ct-category-shortcuts button[data-category="Games"]').click()
            require(page.locator("#grid .app").count()==3,f"Category shortcuts @ {width}")
            page.locator("#resetFilters").click()
            page.locator("#grid .favorite").first.click()
            page.locator("#favoritesOnly").click()
            require(page.locator("#grid .app").count()==1,f"Favorites @ {width}")
            page.locator("#favoritesOnly").click()
            page.locator("#viewMode").click()
            layout(page,f"List mode @ {width}")
            page.locator("#viewMode").click()
            page.locator("#featureNext").click()
            if width<=800:
                page.locator("#navToggle").click()
                page.locator("#mainNav a").first.press("Escape")
                require(page.locator("#navToggle").get_attribute("aria-expanded")=="false",f"Mobile menu Escape @ {width}")
                page.locator("#navToggle").click()
            page.locator("#theme").click()
            require(page.locator("body.light").count()==1,f"Theme @ {width}")
            layout(page,f"Light theme @ {width}")
            page.goto(base+"index.html#app/solar-learning-studio",wait_until="networkidle")
            require(page.locator("#detail").is_visible(),f"Detail view @ {width}")
            require(page.locator("#detail h2").filter(has_text="About this application").count()==1,f"Application description @ {width}")
            require(page.locator("#detail .ct-detail-platforms .ct-detail-tile").count()==2,f"Solar platform cards @ {width}")
            require(page.locator("#detail .ct-download-unavailable").count()==2,f"Unpublished installers @ {width}")
            require(page.locator("#detail .ct-related-card").count()==3,f"Related app cards @ {width}")
            require(page.locator("#detail .ct-detail-feature-grid .ct-detail-tile").count()==3,f"Development feature cards @ {width}")
            require(page.locator("#detail h2").filter(has_text="Application demonstrations").count()==1,f"Demonstration section @ {width}")
            require(page.locator("#detail .ct-detail-nav button").count()==5,f"Detail section navigation @ {width}")
            page.locator("#detail .ct-detail-nav button").filter(has_text="Downloads").click()
            require(page.locator("#ct-downloads").evaluate("e=>document.activeElement===e"),f"Download navigation focus @ {width}")
            require("Upcoming release" in page.locator("#detail .ct-detail-readiness").inner_text(),f"Release readiness @ {width}")
            layout(page,f"App detail @ {width}")
            require(not page.locator(".ct-home-shortcuts").is_visible(),f"Homepage shortcuts hidden in detail @ {width}")
            page.evaluate("location.hash='apps'")
            page.locator("#ct-recent").wait_for(state="visible")
            require(page.locator("#ct-recent-list a").count()>=1,f"Recently viewed @ {width}")
            page.locator("#ct-clear-recent").click()
            require(not page.locator("#ct-recent").is_visible(),f"Clear recent history @ {width}")
            page.goto(base+"contact.html?topic=Beta%20testing",wait_until="networkidle")
            require(page.locator("#category").input_value()=="Beta testing",f"Beta inquiry preselection @ {width}")
            require(page.locator("#supportDetails").is_visible(),f"Support fields @ {width}")
            page.locator('.ct-support-topic[data-topic="General enquiry"]').click()
            require(not page.locator("#supportDetails").is_visible(),f"General enquiry fields hidden @ {width}")
            layout(page,f"Customer support @ {width}")
            page.goto(base+"smart-key-fob.html#videos",wait_until="networkidle")
            expected=min(6,len(json.loads((ROOT/"key-fob-videos.json").read_text())))
            require(page.locator("#videoGrid .video-card").count()==expected,f"Shorts catalogue @ {width}")
            if expected:
                page.locator("#videoGrid .video-cover").first.click()
                require(page.locator("#videoGrid iframe").count()==1,f"Inline player @ {width}")
                layout(page,f"Inline player @ {width}")
            page.goto(base+"smart-key-fob.html#enquiry",wait_until="networkidle")
            page.locator("#make").select_option("Toyota")
            require(page.locator("#model option").count()>2,f"Dependent model choices @ {width}")
            page.locator("#alcImage").wait_for(state="visible",timeout=10000)
            require(page.locator("#alcImage").evaluate("e=>e.naturalWidth>0"),f"Alcantara image @ {width}")
            require(page.locator("#alcThumbs button").count()==11,f"Alcantara color count @ {width}")
            page.locator("#alcNext").click()
            page.locator("#alcImage").wait_for(state="visible",timeout=10000)
            require("Red" in page.locator("#alcName").inner_text(),f"Carousel next @ {width}")
            page.locator("#alcZoom").click()
            require(page.locator("#alcDialog").is_visible(),f"Image dialog @ {width}")
            page.locator("#alcClose").click()
            page.locator("#alcChoose").click()
            require("Red" in page.locator("#questions").input_value(),f"Inquiry finish @ {width}")
            layout(page,f"Alcantara gallery @ {width}")
            for service in ("computer-repair.html", "laser-engraving.html"):
                page.goto(base+service,wait_until="networkidle")
                require(page.locator(".showcase-preview").count()==3,f"{service} showcase @ {width}")
                for im in page.locator(".showcase-preview img").all():
                    im.scroll_into_view_if_needed()
                    require(im.evaluate("e=>e.complete && e.naturalWidth>0"),f"{service} illustration @ {width}")
                page.locator(".showcase-preview").first.click()
                require(page.locator("#showcaseDialog").is_visible(),f"{service} popup @ {width}")
                page.locator("#showcaseClose").click()
                page.locator(".showcase-card .service-topic").first.click()
                require("Service topic:" in page.locator("#details").input_value(),f"{service} topic @ {width}")
                layout(page,f"{service} showcase @ {width}")
            for share_path in ("index.html","smart-key-fob.html","computer-repair.html","laser-engraving.html","videos.html","apps/solar-learning-studio.html"):
                page.goto(base+share_path,wait_until="networkidle")
                require(page.locator(".ct-social-bar").is_visible(),f"Social sharing {share_path} @ {width}")
                require(page.locator(".ct-social-bar a").count()==5,f"Share destinations {share_path} @ {width}")
                toggle=page.locator(".ct-social-toggle")
                panel=page.locator(".ct-social-panel")
                require(not panel.is_visible(),f"Share starts collapsed {share_path} @ {width}")
                toggle.click()
                require(panel.is_visible() and toggle.get_attribute("aria-expanded")=="true",f"Share opens {share_path} @ {width}")
                require(page.locator("[data-social-copy]").is_visible(),f"Copy link {share_path} @ {width}")
                bounds=panel.bounding_box()
                require(bounds is not None and bounds["x"]>=0 and bounds["x"]+bounds["width"]<=width+1,f"Floating share bounds {share_path} @ {width}")
                toggle.press("Escape")
                require(not panel.is_visible(),f"Share closes on Escape {share_path} @ {width}")
                toggle.click()
                toggle.click()
                require(not panel.is_visible(),f"Share toggle closes {share_path} @ {width}")
                toggle.click()
                page.mouse.click(2,2)
                require(not panel.is_visible(),f"Share outside click closes {share_path} @ {width}")
                layout(page,f"Social bar {share_path} @ {width}")
            page.goto(base+"index.html#app/solar-learning-studio",wait_until="networkidle")
            require(page.locator(".ct-social-bar").get_attribute("data-share-url").endswith("/apps/solar-learning-studio.html"),f"Application canonical share @ {width}")
            require("solar-learning-studio.html" in page.locator(".ct-social-facebook").get_attribute("href"),f"Facebook app link @ {width}")
            page.evaluate("location.hash='apps'")
            page.locator('.ct-social-bar[data-kind="website"]').wait_for(state="visible",timeout=10000)
            require(page.locator(".ct-social-bar").get_attribute("data-share-url").endswith("/charlestech-website/"),f"Homepage canonical share @ {width}")
            page.goto(base+"index.html",wait_until="networkidle")
            page.locator('a[href="website-privacy.html"]').first.evaluate("e=>e.click()")
            page.locator(".privacy-dialog #policy-content").wait_for(state="visible",timeout=10000)
            require(page.url.endswith("index.html"),f"Privacy stays in current page @ {width}")
            require("Website Privacy Policy" in page.locator(".privacy-dialog h1").inner_text(),f"Website privacy content @ {width}")
            page.locator(".privacy-dialog .privacy-tabs a").last.click()
            page.locator(".privacy-dialog h1").filter(has_text="Solar Learning Studio").wait_for(state="visible",timeout=10000)
            page.locator(".privacy-close").click()
            require(not page.locator(".privacy-dialog").is_visible(),f"Privacy close @ {width}")
            ctx.close()
        browser.close()
finally:
    server.shutdown()
for f in failures: print("FAIL:",f)
print(f"Checked {len(pages)} pages across seven viewport widths; {len(failures)} failures.")
raise SystemExit(bool(failures))
