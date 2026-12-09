# CharlesTech App Center
Primary public site: https://charlestech-website.cmdumlao.workers.dev/
GitHub Pages backup: https://cmdumlao-ctrl.github.io/charlestech-website/

## Publishing an application
1. Build and test your signed Android APK or Windows distribution. Keep signing keys, credentials and source archives private unless intentionally released.
2. Open https://github.com/cmdumlao-ctrl/charlestech-website/releases/new
3. Create a tag using one of the prefixes below, followed by -v and the actual version (for example solar-learning-studio-v1.0.0). Target main.
4. Attach only tested distribution files (.apk, .exe, .msi or Windows distribution .zip). Add compatibility, changes, and installation notes. Publish as a normal release, not a draft or prerelease.
5. Refresh the catalogue and test the public download from a signed-out browser. Verify the SHA-256 digest if provided.
6. For updates, use a new release tag. Retain Android package identity and signing key. Include both platform files in each release if you want both displayed on the homepage.

## Supported prefixes
solar-learning-studio
smart-pos
pdf-office-studio
dj-ultimate-beat
dj-touch
moviedeck
ultimate-karaoke
network-monitor-pro
puzzle-collection
arcade-collection
ct-arcade
bios-programmer
arduino-sketch-studio
esp32-technician-suite
android-runner

## Add official screenshots
Upload approved screenshots into screenshots/<app-prefix>/ on main. Edit site-config.json, adding the app prefix as a key under screenshots and a list of relative image paths. Example:
```json
{"solar-learning-studio":["screenshots/solar-learning-studio/dashboard.png"]}
```
Merge this into the screenshots object without deleting the advertising settings.

## Advertising readiness
site-config.json is a readiness record, not an advertising SDK. In-app advertising remains disabled; the Cloudflare homepage has a separate optional Monetag pilot. GitHub Pages is a software catalogue, not a commercial advertising portal. Use an approved in-app provider that accepts independent APK distribution. Verify eligibility and SDK integration, update app-specific privacy disclosures, obtain consent where required, use provider test ads, and verify payouts before enabling production ads. Never click your own live ads or incentivize invalid traffic. Do not add API secrets or payout details to this public repository.

## Launch checks
Check desktop and mobile layouts, both themes, search, filters, app links, browser back navigation, share, privacy/support links, actual download and update installation. Check API failure behavior. Verify all release assets are intended for public distribution. Actual application release and ad activation are separate steps.

## Direct contact delivery (optional)
1. Create a Formspree account and form for the support inbox; verify the receiving address and configure spam protection.
2. Copy its public HTTPS form endpoint (https://formspree.io/f/ followed by the form ID).
3. In site-config.json set contact.endpoint to that endpoint and contact.enabled to true. Never add a private key or password.
4. Verify the privacy notice, deploy, submit a test enquiry and check inbox delivery. Disable the setting if delivery fails. The email fallback works while direct mode is disabled.

## Terms
Review terms.html for suitability before public release; it is a general website terms draft, not an application license or legal review.

## Android Runner release administration
The Windows v1.0.0 installer is published at https://github.com/cmdumlao-ctrl/charlestech-website/releases/tag/android-runner-v1.0.0. The shared catalogue, release baseline and site-config.json register its release and reviewed RC25 startup screenshot. Manage releases through authenticated GitHub or the owner-only local toolkit. Do not publish the private toolkit.

## Developer toolkit
The owner toolkit is no longer published. Use authenticated GitHub and provider dashboards, or run the archived toolkit locally on a loopback-only server. Do not republish the toolkit without server-side authentication.

## Compatibility and indexing
The requirements object in site-config.json accepts verified requirement text keyed by application prefix, then by Android or Windows. Example: {"solar-learning-studio":{"Android":"Verified minimum OS and device requirements here"}}. Leave unverified requirements empty. The sitemap lists standalone public pages, including fourteen permanent application landing pages under apps/. The older hash-based detail views remain available for full release history and screenshots. Submit the sitemap to Search Console only after verifying ownership if desired. The developer toolkit has been removed from the current public site.

## Permanent application links
Share https://cmdumlao-ctrl.github.io/charlestech-website/apps/<app-prefix>.html. Each page fetches public GitHub releases and includes unique metadata. Keep these pages, the main catalogue and sitemap synchronized when adding applications.

## Local automated website audit
Run `python tools/check_site.py` from the repository root using Python 3. The audit checks static local links, duplicate HTML IDs, metadata, configuration, sitemap targets, and inline JavaScript syntax if Node.js is installed. It does not test browser interactions or live email/advertising services.

## Smart Key Fob services
The service page uses the official CharlesTech Shorts collection at https://www.youtube.com/@charlestech0227/shorts. Add verified individual video IDs to key-fob-videos.json as an array of objects with id and title fields. Do not add videos from unrelated channels. The vehicle enquiry form copies the details locally for manual submission via Messenger. Contact service activation remains deferred.

## Automatic YouTube Shorts synchronization
The Sync CharlesTech YouTube Shorts workflow runs on setup changes, manually, and every six hours (GitHub scheduling may be delayed). It reads public Shorts metadata from the official @charlestech0227 Shorts tab using yt-dlp flat playlist mode; no videos are downloaded. It retains the existing catalogue if extraction fails or returns no verified Shorts. YouTube may block hosted runners or change its public listing format. No API credentials are stored. Check the Actions log to confirm synchronization. A GITHUB_TOKEN-generated commit may not trigger GitHub Pages deployment; if needed, publish using an authorized manual commit or a separately configured Pages deployment workflow.

## Browser regression audit
Run `pip install playwright==1.51.0`, `python -m playwright install chromium`, then `python tools/check_browser.py`. The CI browser job checks all HTML pages at seven viewport widths, catalogue interactions and mocked inline video playback. External API and YouTube responses are mocked; real video playback and real device verification remain separate checks.

## Service inquiry catalogue
Computer repair and engraving topic buttons prefill a local inquiry. No request is transmitted without the customer's action in Messenger. Categories are not guarantees of repair capability or engraving material suitability. Portfolio photographs should be added only when authentic and approved. The security audit checks meta policy presence; HTTP security headers require hosting support.

## Production asset checks
`python tools/check_assets.py` reports static asset sizes and enforces core page/script budgets. `python tools/check_site.py` validates generated social image dimensions and format. These are static checks, not measured load times or a full security audit. Social sharing caches may need refreshing after deployment.

## V19 production release checklist
- Run the Website quality checks workflow and require both static-audit and browser-audit to pass for the exact revision being released.
- Confirm GitHub Pages deployment and the Cloudflare deployment separately; a generated Cloudflare build is not proof of live deployment.
- Run source checks before building: python tools/check_site.py; python tools/check_assets.py; python tools/check_security.py; python tools/check_seo.py.
- Generate the Cloudflare artifact using node tools/build-cloudflare.mjs, then run python tools/check_cloudflare.py and python tools/check_links.py.
- Run python tools/check_website_ads.py and python tools/check_browser.py with Playwright and Chromium installed. These tests mock external advertising and API traffic.
- Manually verify real Android/iOS and desktop browsers, theme contrast, text spacing, YouTube playback, email handoff and consent withdrawal.
- Publish only tested installer releases and verify download integrity and installation separately. Do not claim unpublished installers are available.
- Direct contact submission, in-app advertising and additional providers require separate verification and approval. Do not click live ads to test monetization.
- Verify search-console ownership, sitemap processing and indexing separately; metadata validation does not establish search rankings.

## Central Download Center (V20)
Open https://cmdumlao-ctrl.github.io/charlestech-website/downloads.html to filter all 14 apps by platform and publication status. The public release API is queried once per refresh (up to five pages). Only uploaded nonempty APK, EXE, MSI and ZIP assets linked to the official repository are displayed. A ZIP is not assumed to be an installer. Unavailable or failed release checks never generate placeholder download links.

## Version and Update Center (V22)
The Download Center includes platform-specific release history, plain-text changelogs and manual installed-version comparison for numeric three-part release tags. No installed software is inspected, tracked or automatically updated. Nonstandard release tags require manual comparison. Official GitHub release links remain the source of truth.

## Beta Testing Center (V23)
The beta-testing page prepares a voluntary tester inquiry locally for manual email delivery. It does not enroll anyone in Google Play, maintain a tester database, confirm access, or publish private testing links. Review requests manually and send authorized testing instructions separately. Do not claim testers are registered until enrollment is confirmed in Play Console.

## Website and application analytics (V24)
The archived local Developer Toolkit displays GitHub release asset counts, separates APK, Windows installer and ZIP download totals, and exports a local CSV snapshot after a complete API response. Counts are not unique users or successful installations. Traffic, search visibility, actual performance and advertising earnings require separately authenticated provider reports; no tracking script, credentials or private statistics are added.

## News and Technical Learning Center (V27)
learning.html contains original introductory technical guides and reads official announcements from site-config.json. Guides are educational, not service guarantees or verified application features. Announcements use their supplied dates and do not imply installer publication. Add or edit announcements using the existing Developer Toolkit and review before committing.

## Monetization management (V28)
The archived local Developer Toolkit checks eight published configuration conditions and prepares provider review checklists without changing settings. GitHub Pages is explicitly excluded from production ad loading. The Cloudflare homepage remains the only intended production placement and requires opt-in. Revenue and provider approval are not independently verified; use authenticated provider dashboards. No credentials or new provider scripts are included.

## V29 commercial launch verification
Commercial regression coverage includes download filtering and version checks, local beta and appointment inquiry preparation, learning search categories, service portfolio images, public toolkit exclusion and backup-site navigation. Automated tests use mocked releases and do not transmit inquiries. A successful local artifact build or GitHub Pages deployment is not evidence of Cloudflare deployment. Confirm both live sites, direct access to retired management routes, and real browser behavior before declaring launch complete. Keep owner administration off public hosting until independently verified server-side authentication is configured. Public Git history remains readable. Application publishing, provider approval, live advertising and search indexing are separate launch requirements.
