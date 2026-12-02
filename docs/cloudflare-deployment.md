# Cloudflare Workers static website deployment
Project: charlestech-website. Production branch: main.
Build command: node tools/build-cloudflare.mjs
Deploy command: npx wrangler deploy
Keep the preview command shown by Cloudflare.
Only public website assets are copied to cloudflare-dist. Repository tools, documentation, integrations and workflows are excluded. Existing GitHub Pages URLs and release links are retained during initial parallel-host testing; switch canonical and sitemap URLs only after the actual production hostname is confirmed. Existing CSP and disabled Monetag settings remain unchanged. Do not reuse the GitHub verification service worker or advertising zone on a different hostname without provider confirmation.
