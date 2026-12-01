# Production readiness and search indexing

## Verification
- GitHub Actions: Website quality checks runs static, asset, security, SEO and Chromium browser audits.
- Preview graphics must exist before publication. The checks validate actual local PNG dimensions, canonical URLs and sitemap coverage.
- Static security checks do not establish penetration-test results or legal compliance. GitHub Pages manages HTTP response headers; the site uses a meta CSP. Inline scripts/styles remain allowed by current design.

## Google Search Console (owner action)
1. Open https://search.google.com/search-console/ and select Add property.
2. Choose URL prefix and enter https://cmdumlao-ctrl.github.io/charlestech-website/.
3. Choose HTML file verification or HTML tag. Obtain the exact file or tag from Google; do not publish a fabricated verification token.
4. Add the issued file to the repository root (or tag to the homepage head), deploy, then click Verify in Search Console.
5. Submit sitemap.xml under Sitemaps. Use URL Inspection for the homepage and key service/application pages.
6. Review indexing reports. Submission does not guarantee indexing or ranking.

The project's robots.txt is not the origin-root robots.txt. Crawlers generally consult https://cmdumlao-ctrl.github.io/robots.txt for host-level rules; use the URL-prefix sitemap submission for this project.

Advertising and direct contact submission must remain disabled until explicitly approved. Do not upload untested installers.
