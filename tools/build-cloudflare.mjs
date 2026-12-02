// Build a public-only Cloudflare asset directory. No dependencies required.
import { readdirSync, mkdirSync, rmSync, copyFileSync, cpSync, existsSync, writeFileSync, readFileSync } from 'node:fs';
import { resolve, join } from 'node:path';
const root = process.cwd();
const out = resolve(root, 'cloudflare-dist');
rmSync(out, { recursive: true, force: true });
mkdirSync(out, { recursive: true });
for (const entry of readdirSync(root, { withFileTypes: true })) {
  if (entry.isFile() && /\.(html|js|css|svg|json|txt|xml)$/.test(entry.name) &&
      !['wrangler.json','package.json','package-lock.json'].includes(entry.name)) {
    copyFileSync(join(root, entry.name), join(out, entry.name));
  }
}
for (const dir of ['apps','artwork','car-logos']) {
  cpSync(join(root,dir),join(out,dir),{recursive:true});
}
// Publish the Cloudflare-specific Monetag verification file without registering it.
copyFileSync(join(root,'integrations','monetag-cloudflare','sw.js'),join(out,'sw.js'));
for (const file of ['index.html','404.html','site-config.json','website-ads.js','website-privacy.html']) {
  if (!existsSync(join(out,file))) throw new Error('Missing public asset: '+file);
}
const cfg = JSON.parse(readFileSync(join(out,'site-config.json'),'utf8'));
if (cfg.websiteAdvertising?.cloudflare?.enabled === true) {
  const path = join(out,'index.html');
  const html = readFileSync(path,'utf8');
  const old = "script-src 'self' 'unsafe-inline';";
  if (!html.includes(old)) throw new Error('Unexpected homepage CSP');
  const connect = "connect-src 'self' https://api.github.com https://formspree.io;";
  if (!html.includes(connect)) throw new Error('Unexpected connect-src policy');
  writeFileSync(path,html.replace(old,"script-src 'self' 'unsafe-inline' https://nap5k.com;")
    .replace(connect,"connect-src 'self' https://api.github.com https://formspree.io https://my.rtmark.net https://jhnwr.com;"));
}
writeFileSync(join(out,'_headers'),'/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: DENY\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n');
console.log('Cloudflare public asset build complete. Existing canonical URLs retained during parallel-host testing.');
