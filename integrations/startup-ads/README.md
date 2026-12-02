# CharlesTech startup advertising integration kit

Status: development scaffold only. Monetag native SDK access and placement approval are pending. There is no live provider adapter, ad unit, credential, advertising request, or revenue integration.

## Shared behavior
- Instantiate one gate per application process, not per screen or foreground event.
- Call after the main UI is usable and foregrounded, only on a provider-approved placement.
- Require local release enablement, provider approval, applicable consent/privacy eligibility, and a non-ad-free edition.
- 2500 ms load deadline. Never delay access to the usable app while loading.
- Provider adapters must cancel pending loads, never auto-display on load completion, check mayShow before displaying, and resolve show on dismissal/failure. A late callback must not display an ad.
- Use provider-provided skip/close controls only. Do not simulate ad clicks, overlay ads, force browser redirects, or bypass platform policy. If the provider forbids launch interstitials, use an approved placement instead.
- Android requires lifecycle-aware integration and actual provider SDK. Kotlin sample uses kotlinx-coroutines. Flutter uses Dart 3; Windows sample targets .NET 8+.
- Windows support is unconfirmed. Leave disabled.
- No ads in Pro or White Label editions where applicable.

## Integration
Copy the matching source file into your own project. Instantiate the gate once with DisabledAdProvider and all enablement flags false. Do not add any SDK until approved. These are source templates, not built installers or a complete advertising implementation. The public site-config.json describes proposed settings only; do not let public configuration alone activate SDK execution. Final enablement requires an app release with verified adapter, placement, privacy notice and consent behavior.

## Acceptance tests before release
1. Disabled, unapproved, no consent, ad-free: zero provider loads.
2. Offline/no fill/load failure/timeout: usable app; no late ad.
3. Multiple startup calls: at most one attempt per process.
4. Background/close during load: no display.
5. Approved real ad: native close/skip works; app remains usable.
6. Resume/navigation: no repeated ads.
7. Test ads only during development, no live self-clicks.
8. Review all platform and provider requirements before release.
