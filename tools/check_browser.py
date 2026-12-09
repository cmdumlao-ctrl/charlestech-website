"""Browser regression tests using local HTTP and mocked external responses."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
import json
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = json.loads((ROOT / 'application-catalogue.json').read_text())['applications']
APP_COUNT = len(CATALOGUE)
WINDOWS_COUNT = sum('Windows' in a['platforms'] for a in CATALOGUE)
ANDROID_COUNT = sum('Android' in a['platforms'] for a in CATALOGUE)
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
            require(page.locator("#grid .app").count()==APP_COUNT, f"Catalogue @ {width}: expected {APP_COUNT} apps")
            require(page.locator('.ct-home-shortcuts a[href="media-center.html"]').is_visible(),f"Media Center homepage shortcut @ {width}")
            require(page.locator('#mainNav a[href="media-center.html"]').count()==1,f"Media Center main navigation @ {width}")
            require(page.locator('footer a[href="media-center.html"]').is_visible(),f"Media Center footer link @ {width}")
            if width<=560:
                require(page.locator("#grid .app-view").first.bounding_box()["height"]>=44,f"Touch target @ {width}")
            require(page.locator("#priority-apps .ct-priority-card").count()==5,f"Priority showcase @ {width}")
            page.locator("#category").select_option("Games")
            require(page.locator("#grid .app").count()==sum(a["category"]=="Games" for a in CATALOGUE),f"Games filter @ {width}")
            page.locator("#resetFilters").click()
            page.locator("#search").fill("Solar")
            require(page.locator("#grid .app").count()==1,f"Search @ {width}")
            page.locator("#resetFilters").click()
            page.locator("#search").fill("battery inverter")
            require(page.locator("#grid .app").count()==1,f"Feature keyword search @ {width}")
            page.locator("#resetFilters").click()
            page.locator('#ct-category-shortcuts button[data-category="Games"]').click()
            require(page.locator("#grid .app").count()==sum(a["category"]=="Games" for a in CATALOGUE),f"Category shortcuts @ {width}")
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
            require(page.locator("#ct-showcase .ct-detail-feature-grid .ct-detail-tile").count()==4,f"Development feature cards @ {width}")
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
            # Download regression: use synthetic releases, never fetch actual installers.
            fixture_repo = "https://github.com/cmdumlao-ctrl/charlestech-website"
            def fixture_release(tag, filename, count=2, draft=False, prerelease=False):
                return {"tag_name":tag,"draft":draft,"prerelease":prerelease,"published_at":"2026-12-03T12:00:00Z","body":"Synthetic test release","assets":[{"name":filename,"state":"uploaded","size":1048576,"digest":"sha256:"+"a"*64,"download_count":count,"browser_download_url":fixture_repo+"/releases/download/"+tag+"/"+filename}]}
            fixture = [
                fixture_release("solar-learning-studio-v1.0.0","CharlesTech_Solar_Android_v1.0.0.apk"),
                fixture_release("solar-learning-studio-v12.13.0","CharlesTech_Solar_v12.13.0_Setup.exe"),
                fixture_release("puzzle-collection-v1.0.0","CharlesTech_Puzzle_Collection_v1.0.0.apk"),
                fixture_release("arcade-collection-v1.0.0","CharlesTech_Arcade_Collection_v1.0.0.apk"),
                fixture_release("ct-arcade-v1.0.0","CharlesTech_CT_Arcade_v1.0.0.apk"),
                fixture_release("solar-learning-studio-v99.0.0","draft.apk",draft=True),
                fixture_release("solar-learning-studio-v98.0.0","preview.apk",prerelease=True),
            ]
            # Match the recorded launch sizes and digests in health-monitor fixtures.
            baseline = [["solar-learning-studio-v12.13.0","CharlesTech_Solar_v12.13.0_Setup.exe",383173787,"sha256:6a6d0c5f6b6a27958fb12044c75ded56283cec2a6c8c79fcc027db87569f4cd2"],["solar-learning-studio-v1.0.0","CharlesTech_Solar_Android_v1.0.0.apk",82869579,"sha256:b6270682fc56282bfb23baac1d77148886fdb7ef1184cc8713faab4ac399736b"],["puzzle-collection-v1.0.0","CharlesTech_Puzzle_Collection_v1.0.0.apk",58853811,"sha256:5589b30f600a522c176d81d9439252077e764536468d64ce12533a4a4efadb95"],["ct-arcade-v1.0.0","CharlesTech_CT_Arcade_v1.0.0.apk",64597520,"sha256:75d40e8240f9641b8e10f0891f789ae17f12e53e379d1a828293adcb8426aaed"],["arcade-collection-v1.0.0","CharlesTech_Arcade_Collection_v1.0.0.apk",52441866,"sha256:f54fb81da9206ecc6c11b4a8b73802b4dd3817926fa91922f33e6a4105c22112"]]
            for release in fixture:
                for tag, name, size, digest in baseline:
                    if release["tag_name"] == tag:
                        release["assets"][0].update(size=size, digest=digest)
            route_pattern = "https://api.github.com/**"
            usb_repo = "https://github.com/cmdumlao-ctrl/CharlesTech-USB-Port-Share-Tool"
            usb_fixture = fixture_release("usb-port-share-tool-v1.0.0","CharlesTech_USB_Port_Share_Tool_v1.0.0_Setup.exe",count=10)
            usb_baseline = next(a for a in json.loads((ROOT/"release-baseline.json").read_text())["assets"] if a[1]=="usb-port-share-tool-v1.0.0")
            usb_fixture["assets"][0].update(size=usb_baseline[3],digest=usb_baseline[4],browser_download_url=usb_repo+"/releases/download/usb-port-share-tool-v1.0.0/CharlesTech_USB_Port_Share_Tool_v1.0.0_Setup.exe")
            usb_fixture["assets"].append({"name":"USBShare_SHA256.txt","state":"uploaded","size":116,"download_count":2,"browser_download_url":usb_repo+"/releases/download/usb-port-share-tool-v1.0.0/USBShare_SHA256.txt"})
            def handler(route):
                rows = [usb_fixture] if "/CharlesTech-USB-Port-Share-Tool/" in route.request.url else fixture
                route.fulfill(status=200,content_type="application/json",body=json.dumps(rows))
            baseline_pattern = '**/release-baseline.json'
            fixture_baseline = {'schema': 1, 'assets': [a for a in json.loads((ROOT/'release-baseline.json').read_text(encoding='utf-8'))['assets'] if a[1] in {r['tag_name'] for r in fixture} or a[1] == usb_fixture['tag_name']]}
            baseline_handler = lambda route: route.fulfill(status=200, content_type='application/json', body=json.dumps(fixture_baseline))
            ctx.route(baseline_pattern,baseline_handler)
            ctx.route(route_pattern,handler)
            try:
                page.goto(base+"index.html",wait_until="networkidle")
                require(page.locator("#publishedCount").inner_text()=="5",f"Homepage multi-repository apps @ {width}")
                require(page.locator("#downloadCount").inner_text()=="20",f"Homepage totals match download center @ {width}")
                page.goto(base+"downloads.html",wait_until="networkidle")
                require(page.locator("#dc-published").inner_text()=="5",f"Published application count @ {width}")
                require(page.locator("#dc-files").inner_text()=="6",f"Draft and preview excluded @ {width}")
                require(page.locator("#dc-download-count").inner_text()=="20",f"Download totals @ {width}")
                require(page.locator("#dc-popular article").count()==6,f"Popularity rows @ {width}")
                page.locator("#dc-version-app").select_option("solar-learning-studio")
                page.locator("#dc-version-platform").select_option("Android")
                page.locator("#dc-installed").fill("1.0.0")
                page.locator("#dc-compare").click()
                require("matches" in page.locator("#dc-version-result").inner_text(),f"Solar Android version isolation @ {width}")
                page.locator("#dc-version-platform").select_option("Windows")
                page.locator("#dc-installed").fill("12.12.0")
                page.locator("#dc-compare").click()
                require("12.13.0" in page.locator("#dc-version-result").inner_text(),f"Solar Windows update @ {width}")
                require(page.locator("#dc-version-link a.dc-download").count()==1,f"Official update asset @ {width}")
                page.locator("#dc-search").fill("puzzle-collection")
                require(page.locator("#dc-grid article").count()==1,f"Catalogue search @ {width}")
                require("12.13.0" in page.locator("#dc-version-result").inner_text(),f"Version result survives search @ {width}")
                page.locator("#dc-available").click()
                require(page.locator("#dc-grid article").count()==5,f"Published-only catalogue @ {width}")
                layout(page,f"Download Center with releases @ {width}")
                page.goto(base+"downloads.html?platform=Windows&availability=published",wait_until="networkidle")
                require(page.locator("#dc-platform").input_value()=="Windows",f"Windows deep link @ {width}")
                require(page.locator("#dc-grid article").count()==2,f"Windows available filter @ {width}")
                page.goto(base+"downloads.html?platform=Android&availability=published",wait_until="networkidle")
                require(page.locator("#dc-grid article").count()==4,f"Android available filter @ {width}")
                page.goto(base+"release-health.html",wait_until="networkidle")
                require(page.locator("#rh-ok").inner_text()=="6",f"Healthy release metadata @ {width}")
                require(page.locator("#rh-downloads").inner_text()=="20",f"Health download totals @ {width}")
                layout(page,f"Release Health @ {width}")
                fixture[0]["assets"][0]["digest"]="sha256:"+"0"*64
                page.locator("#rh-refresh").click()
                expect(page.locator("#rh-review")).to_have_text("1", timeout=15000)
                require(page.locator("#rh-ok").inner_text()=="5",f"Changed checksum detected @ {width}")
                fixture[0]["assets"][0]["digest"]=next(row[3] for row in baseline if row[0]==fixture[0]["tag_name"])
                page.goto(base+"release-notifications.html",wait_until="networkidle")
                require(page.locator('a[href$="/releases.atom"]').count()==1,f"Atom feed link @ {width}")

                page.goto(base+"share-downloads.html",wait_until="networkidle")
                require(page.locator("img.ct-qr").count()==6,f"QR inventory @ {width}")
                for im in page.locator("img.ct-qr").all():
                    require(im.evaluate("e=>e.complete && e.naturalWidth>0"),f"QR image loaded @ {width}")
                for language in ("fil","fr","es"):
                    page.goto(base+"downloads-"+language+".html",wait_until="networkidle")
                    require(page.locator("html").get_attribute("lang")==language,f"Language metadata {language}")
                    require(page.locator(".dc-card a.dc-download").count()==6,f"Localized release links {language}")
                page.goto(base+"contact.html?topic=Bug%20report&app=Solar%20Learning%20Studio",wait_until="networkidle")
                require(page.locator("#app").input_value()=="Solar Learning Studio",f"Support app prefill @ {width}")
            finally:
                ctx.unroute(route_pattern,handler)
                ctx.unroute(baseline_pattern,baseline_handler)
            # API failures should not be represented as zero verified downloads.
            fail_handler = lambda route: route.fulfill(status=503,content_type="application/json",body="{}")
            ctx.route(route_pattern,fail_handler)
            try:
                page.goto(base+"release-health.html",wait_until="networkidle")
                require("unavailable" in page.locator("#rh-status").inner_text().lower(),f"API failure handling @ {width}")
                require(page.locator("#rh-ok").inner_text()=="—",f"Unknown health remains unknown @ {width}")
            finally:
                ctx.unroute(route_pattern,fail_handler)
            page.goto(base+"app-guide.html",wait_until="networkidle")
            require(page.locator("#guide-android").is_visible(),f"Android guide default @ {width}")
            require(page.locator("#android-security").is_visible(),f"APK security guidance @ {width}")
            require("Do not install or open the APK" in page.locator("#android-security").inner_text(),f"APK harmful warning advice @ {width}")
            page.locator("#guide-platform").select_option("windows")
            require(page.locator("#guide-windows").is_visible() and not page.locator("#guide-android").is_visible(),f"Platform guide switch @ {width}")
            layout(page,f"Installation assistant @ {width}")
            page.goto(base+"compare-apps.html",wait_until="networkidle")
            page.locator("#compare-platform").select_option("Windows")
            require(page.locator("#compare-grid article:visible").count()==2,f"Windows comparison @ {width}")
            page.goto(base+"app-faq.html",wait_until="networkidle")
            page.locator("#faq-search").fill("SHA-256")
            require(page.locator("#faq-items details:visible").count()>=1,f"FAQ search @ {width}")
            page.locator("#faq-clear").click()
            require(page.locator("#faq-items details:visible").count()==12,f"FAQ reset @ {width}")
            page.locator("#faq-search").fill("malware")
            require(page.locator("#faq-items details:visible").count()>=2,f"APK security FAQ @ {width}")
            page.goto(base+"discover-apps.html",wait_until="networkidle")
            require(page.locator("#discover-grid article:visible").count()==APP_COUNT,f"Discovery catalogue @ {width}")
            page.locator("#discover-search").fill("battery inverter")
            require(page.locator("#discover-grid article:visible").count()==1,f"Discovery feature search @ {width}")
            page.locator("#discover-clear").click()
            page.locator("#discover-platform").select_option("Windows")
            require(page.locator("#discover-grid article:visible").count()==WINDOWS_COUNT,f"Discovery Windows filter @ {width}")
            layout(page,f"Discovery centre @ {width}")
            page.goto(base+"media-center.html",wait_until="networkidle")
            require(page.locator(".ct-media-art").count()==7,f"Media graphics @ {width}")
            require(page.locator("[data-share-path]").count()==7,f"Media sharing controls @ {width}")
            for art in page.locator(".ct-media-art").all():
                art.scroll_into_view_if_needed()
                require(art.evaluate("e=>e.complete && e.naturalWidth>0"),f"Media artwork loads @ {width}")
            layout(page,f"Media center @ {width}")
            page.goto(base+"app-feedback.html",wait_until="networkidle")
            page.locator("#fb-app").select_option("Solar Learning Studio")
            page.locator("#fb-platform").select_option("Windows")
            page.locator("#fb-app").select_option("CharlesTech Puzzle Collection")
            require(page.locator("#fb-platform").input_value()=="Android",f"Feedback platform guard @ {width}")
            page.goto(base+"app-feedback.html?app=DJ%20Future%20Studio",wait_until="networkidle")
            require(page.locator("#fb-app").input_value()=="DJ Future Studio",f"DJ feedback prefill @ {width}")
            page.locator("#fb-platform").select_option("Windows")
            require(page.locator("#fb-platform").input_value()=="Windows",f"DJ Windows feedback @ {width}")
            require(page.locator("#fb-consent").get_attribute("required") is not None,f"Feedback consent @ {width}")
            layout(page,f"Feedback center @ {width}")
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
            # V29: commercial centre interactions; no real messages or downloads.
            page.goto(base+"downloads.html",wait_until="networkidle")
            require(page.locator("#dc-grid .dc-card").count()==APP_COUNT,f"Central catalogue @ {width}")
            require(page.locator("#dc-grid a.dc-download").count()==0,f"No fabricated installer @ {width}")
            page.locator("#dc-platform").select_option("Android")
            require(page.locator("#dc-grid .dc-card").count()==ANDROID_COUNT,f"Android platform filter @ {width}")
            page.locator("#dc-reset").click()
            page.locator("#dc-state").select_option("published")
            require(page.locator("#dc-grid .dc-card").count()==0,f"Published filter @ {width}")
            page.locator("#dc-installed").fill("1.0.0")
            page.locator("#dc-compare").click()
            require("No published installer" in page.locator("#dc-version-result").inner_text(),f"Version check @ {width}")
            page.goto(base+"beta-testing.html",wait_until="networkidle")
            page.locator('[data-app="ct-arcade"]').click()
            require(page.locator("#beta-app").input_value()=="ct-arcade",f"Beta app selection @ {width}")
            require(page.locator("#beta-platform").input_value()=="Android",f"Beta platform @ {width}")
            page.locator("#beta-email").fill("tester@example.invalid")
            page.locator("#beta-consent").check()
            page.locator("#beta-copy").click()
            require(page.locator("#beta-preview-wrap").is_visible(),f"Beta inquiry preview @ {width}")
            require("ct arcade" in page.locator("#beta-preview").input_value().lower(),f"Beta message @ {width}")
            page.goto(base+"appointments.html",wait_until="networkidle")
            page.locator('[data-service="repair"]').click()
            require(page.locator("#ap-service").input_value()=="repair",f"Appointment selection @ {width}")
            page.locator("#ap-details").fill("Computer startup assessment requested.")
            page.locator("#ap-consent").check()
            page.locator("#ap-copy").click()
            require("not a confirmed booking" in page.locator("#ap-preview").input_value(),f"Appointment inquiry @ {width}")
            page.goto(base+"learning.html",wait_until="networkidle")
            require(page.locator(".learn-article:visible").count()==8,f"Learning catalogue @ {width}")
            page.locator("#learn-category").select_option("Solar energy")
            require(page.locator(".learn-article:visible").count()==2,f"Learning filter @ {width}")
            page.goto(base+"services.html",wait_until="networkidle")
            page.locator('[data-portfolio-filter="key"]').click()
            require(page.locator("[data-portfolio-category]:visible").count()==2,f"Portfolio filter @ {width}")
            for im in page.locator("[data-portfolio-category]:visible img").all():
                im.scroll_into_view_if_needed()
                require(im.evaluate("e=>e.complete && e.naturalWidth>0"),f"Key fob portfolio image @ {width}")
            page.goto(base+"index.html",wait_until="networkidle")
            require(page.locator('a[href="developer.html"]').count()==0,f"No public toolkit link @ {width}")
            require(page.locator('footer a[href="artwork/app-center.svg"]').count()==0,f"No promotional artwork link @ {width}")
            require(page.locator('footer a[data-github-website]').get_attribute("href")=="https://cmdumlao-ctrl.github.io/charlestech-website/",f"Backup website link @ {width}")
            response=page.goto(base+"developer.html")
            require(response is not None and response.status==404,f"Public toolkit absent @ {width}")
            ctx.close()
        browser.close()
finally:
    server.shutdown()
for f in failures: print("FAIL:",f)
print(f"Checked {len(pages)} pages across seven viewport widths; {len(failures)} failures.")
raise SystemExit(bool(failures))
