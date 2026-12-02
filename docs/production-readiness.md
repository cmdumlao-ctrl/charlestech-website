# Production readiness checklist
## Verified baseline
Prior application detail upgrade dbbb367 passed GitHub website quality checks and GitHub Pages deployment. New commits require their own checks.
## Release gates
- Confirm latest static and seven-width browser tests and Cloudflare production deployment.
- Publish only genuine authorized screenshots and demonstration videos.
- Publish verified system requirements and signed or otherwise appropriately validated release installers with SHA-256 hashes.
- Verify public download links, platform availability, release metadata, installation and uninstall on supported devices.
- Verify advertising approval, authorized origins, consent and placement without artificially generating impressions. Only one active provider initially.
- Review actual traffic and revenue in authenticated dashboards; never store credentials in public configuration.
- Review privacy disclosures before release. Direct contact delivery remains disabled until explicitly approved.
- Run real-device and production smoke tests; automated source checks do not prove production readiness.
