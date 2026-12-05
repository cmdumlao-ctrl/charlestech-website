# DJ Future Studio v1.0.0 maintenance

Preserve the tested signed release and keystore. Never commit passwords or signing keys.

- Download activity: public GitHub asset download counts, not unique installs or revenue. Release Health compares approved size and digest metadata; new files require independent approval.
- Monetag: review zone 12413180 in the private publisher dashboard; Windows and Android share it so platform attribution cannot be inferred from the zone total. Record impressions, revenue, RPM and period separately from GitHub downloads. Never simulate clicks or ad impressions.
- Screenshots: capture real Windows and Android UI with authorized local audio, no personal filenames or private data. Save PNG/WebP in screenshots/dj-future-studio/ and register paths in site-config.json. Do not label promotional artwork as screenshots.
- Demo: record an actual mix with permitted audio; show deck loading, transition, effects, pads and recording. Publish only after reviewing it.
- Security: review full npm audit in separate source copy, verify Electron runtime and Android release manifest, avoid forced downgrades, test signed in-place upgrade and compare new checksums. Remaining build-tool advisories must be assessed; production npm audit is not a complete security review.
- Performance: compare baseline and candidate on low-resource Windows and Samsung Android; record cold launch, memory, CPU, audio dropouts and UI responsiveness. Test 2-deck playback, effects, pads and recording. Do not replace existing binaries until acceptance passes.
- Search indexing: submit Cloudflare sitemap in verified search console; indexing is not guaranteed.
- Cloudflare: run UTF-8 validation and deploy public asset build only. Existing GitHub release discovery handles published updates automatically; new application IDs require synchronized catalogue registration.
