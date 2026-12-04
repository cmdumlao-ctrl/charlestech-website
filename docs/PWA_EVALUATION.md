# CharlesTech PWA readiness evaluation

Decision: do not register a service worker yet. Cloudflare publishes integrations/monetag-cloudflare/sw.js as a provider verification resource. Do not replace that resource or grant a new worker control of the public site without reviewing provider requirements.

## Proposed safe pilot
- Separate service-worker filename, restricted scope and no interference with the advertising verification path.
- Cache only an explicit allowlist of static help and catalogue shell assets, versioned with an expiration and removal strategy.
- Never cache APKs, EXEs, GitHub release responses, third-party ads, contact submissions, or customer data.
- Display offline availability as unknown; never present cached release metadata as verified current.
- Test GitHub Pages subpath and Cloudflare extensionless routes independently, offline navigation, worker update/rollback, and consent isolation.
- Require a compatible web app manifest, properly sized icons and platform-specific installability verification before claiming installation support.

No PWA service worker, manifest, storage or advertising changes are made in this phase.
