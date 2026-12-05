# CharlesTech Phase 2 — release operations and media QA

Status: operations checklist. **No screenshot, video, ad revenue or performance result is claimed until captured and verified.**

## Genuine application media

### DJ Ultimate Beat R91 (Windows / Android)
1. Start the exact public Windows portable EXE and Android APK. Confirm version 1.0.0 and optional sponsor prompt.
2. Use your own or properly licensed sample audio (do not upload private or copyrighted music clips without authorization).
3. Capture real Windows screenshot(s): entire four-deck view, mixer / FX, Drops Studio and library. Keep browser, credentials and personal file paths out of view.
4. Capture Android screenshot(s): startup, mixing interface, FX and local library, avoiding account info.
5. Crop only extraneous desktop/chrome. Do not alter interface controls to imply functionality that is absent.
6. Name files `screenshots/dj-ultimate-beat/windows-four-decks.webp`, `screenshots/dj-ultimate-beat/windows-effects.webp`, `screenshots/dj-ultimate-beat/android-decks.webp`, etc. Each should correspond to a real app capture.
7. After adding the real assets to GitHub, register the relative paths under `site-config.json` → `screenshots.dj-ultimate-beat`. The existing gallery automatically displays only registered files.

### DJ Future Studio demonstration video
1. Capture the real production application at its native frame rate (ideally 1080p; downscale only if capture lags).
2. Record a 45–90-second unscripted product walkthrough: launch → load own licensed audio → scratching → EQ and FX → mixing → Windows/Android ending.
3. Remove notifications, personal filenames, third-party advertising landings and credentials from footage.
4. Do not imply unsupported recording, controller or hardware features. Confirm what the filmed build actually does.
5. Publish to your own authorized video hosting/channel, then add a verified watch URL to the DJ Future Studio app page. Avoid embedding unreviewed third-party scripts.
6. Include captions, volume-safe audio and a clear description of version/platform.

## Download analytics
The public `download-analytics.html` is sourced from GitHub's release assets. Export CSV when preparing a monthly review. Values are lifetime **asset downloads**; they are neither people, completed installs, ad clicks nor revenue. Avoid attributing traffic without separate consented analytics.

## Monetag performance / revenue
1. Sign into https://publishers.monetag.com/ using your own account, not a public website widget.
2. Filter placement IDs for each application and platform; DJ Ultimate Beat: Windows 12424413, Android 12424416.
3. Compare date ranges in one consistent timezone. Note impressions, clicks (when available), estimated revenue, eCPM/RPM, flags and payment status from the provider.
4. Record only non-sensitive aggregates in a private report. Do **not** commit payout details, account identifiers, API tokens or private analytics to the public website repo.
5. Do not click advertisements yourself or artificially generate impressions. Downloads and Monetag actions are separate denominators.

## Future release synchronization
Published GitHub Releases automatically appear on the live-app catalogue, provided the application is registered in `application-catalogue.json` and assets use the expected prefix and extensions. Website source changes deploy to Cloudflare only if repository Actions secrets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` are configured securely. A green job with a `SKIPPED` log is **not** a deployment.

Cloudflare assets must be built with `node tools/build-cloudflare.mjs`. Never recursively copy the entire repository: private operating documentation, scripts and workflows are not public static content.

## Minimum security acceptance criteria
- Keep Android signing keys, Windows certificates and license private keys outside public repositories.
- Audit dependencies and GitHub Actions periodically. Review security advisories before upgrading frameworks; avoid surprise changes to working v1.0.0 builds.
- Keep browser script CSP and public source allowlist. Confirm no public `/tools`, `/docs` or `/.github` asset paths.
- Validate downloads against SHA-256 and official release signatures when available.
- Treat malware warnings honestly; do not instruct users to disable device protection.
- Test the privacy policy and consent behavior after advertising changes.

## Low-hardware QA protocol
Use the same approved release files for each test. On an older Windows PC and an Android device: measure cold start, memory, idle CPU, audio dropout count, UI interaction latency, deck switching and 30-minute playback stability, before and after changes. Note sample rate, output device, number of decks, source media resolution/bitrate and background load. Prefer profiling and narrow fixes over rewriting the entire audio engine. Do not assert benchmarks without a reproducible measurement.

## Feedback triage
Use `app-feedback.html` for a reproduction-ready email: app/version/platform, device/OS, steps, expected outcome, actual outcome, and optional screenshot attachment prepared **in the user's email client**, not uploaded automatically. Never request logs containing personal keys or tokens.
