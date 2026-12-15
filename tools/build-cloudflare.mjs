// Build a public-only Cloudflare asset directory. No dependencies required.
import { readdirSync, mkdirSync, rmSync, copyFileSync, cpSync, existsSync, writeFileSync, readFileSync } from 'node:fs';
import { resolve, join, relative, sep } from 'node:path';
const root = process.cwd();
const out = resolve(root, 'cloudflare-dist');
rmSync(out, { recursive: true, force: true });
mkdirSync(out, { recursive: true });
for (const entry of readdirSync(root, { withFileTypes: true })) {
  if (entry.isFile() && /\.(html|js|css|svg|json|txt|xml)$/.test(entry.name) &&
      !['wrangler.json','package.json','package-lock.json','developer.html','release-analytics.js','release-analytics.css','screenshot-manager.js','screenshot-manager.css','application-publishing.js','provider-review.js'].includes(entry.name)) {
    copyFileSync(join(root, entry.name), join(out, entry.name));
  }
}
for (const dir of ['apps','artwork','car-logos','screenshots','ultimate-arcade'].filter(dir=>existsSync(join(root,dir)))) {
  cpSync(join(root,dir),join(out,dir),{recursive:true});
}
// Publish the Cloudflare-specific Monetag verification file without registering it.
copyFileSync(join(root,'integrations','monetag-cloudflare','sw.js'),join(out,'sw.js'));
for (const file of ['index.html','404.html','site-config.json','website-ads.js','website-privacy.html']) {
  if (!existsSync(join(out,file))) throw new Error('Missing public asset: '+file);
}
// Cloudflare is the primary public share destination. GitHub source stays intact.
const previousBase = 'https://cmdumlao-ctrl.github.io/charlestech-website/';
const publicBase = 'https://charlestech-website.cmdumlao.workers.dev/';
function rewritePublicUrls(directory) {
  for (const entry of readdirSync(directory,{withFileTypes:true})) {
    const path = join(directory,entry.name);
    if (entry.isDirectory()) {
      if (['apps','ultimate-arcade'].includes(entry.name)) rewritePublicUrls(path);
      continue;
    }
    if (!/\.(html|xml|txt|js)$/.test(entry.name) || entry.name === 'sw.js') continue;
    let content = readFileSync(path,'utf8');
    content = content.split(previousBase).join(publicBase);
    // Preserve the explicit GitHub-hosted backup link in the Cloudflare build.
    if (entry.name.endsWith('.html')) content = content.replace(/href="https:\/\/charlestech-website\.cmdumlao\.workers\.dev\/" data-github-website="true"/g, 'href="'+previousBase+'" data-github-website="true"');
    // The Worker serves extensionless canonical routes with auto-trailing-slash handling.
    // Keep existing .html links for backwards compatibility; canonical metadata and sitemap
    // use the extensionless destination.
    const clean = url => url.startsWith(publicBase) ? url.replace(/\/index\.html$/, '/').replace(/\.html$/, '') : url;
    if (entry.name.endsWith('.html')) {
      if(entry.name !== '404.html' && !/<link\b[^>]*rel=["']canonical["']/i.test(content)) {
        const canonical=clean(publicBase+relative(out,path).split(sep).join('/'));
        content=content.replace(/<\/head>/i,'<link rel="canonical" href="'+canonical+'"></head>');
      }
      content = content.replace(/(<link\b[^>]*rel="canonical"[^>]*href=")([^"]+)(")/g,(_,a,u,z)=>a+clean(u)+z)
        .replace(/(<meta\b[^>]*(?:property|name)="og:url"[^>]*content=")([^"]+)(")/g,(_,a,u,z)=>a+clean(u)+z)
        .replace(/(<link\b[^>]*rel="alternate"[^>]*href=")([^"]+)(")/g,(_,a,u,z)=>a+clean(u)+z)
        .replace(/(data-(?:share|home)-url=")([^"]+)(")/g,(_,a,u,z)=>a+clean(u)+z);
    }
    if (entry.name.endsWith('.html')) {
      content = content.replace(/(<script\s+type="application\/ld\+json">)([\s\S]*?)(<\/script>)/g,(_,start,json,end)=>{
        const rewrite = value => Array.isArray(value) ? value.map(rewrite) : value && typeof value === 'object' ? Object.fromEntries(Object.entries(value).map(([k,v])=>[k,rewrite(v)])) : typeof value === 'string' && value.startsWith(publicBase) ? value.replace(/\.html(?=$|#)/,'') : value;
        return start+JSON.stringify(rewrite(JSON.parse(json)))+end;
      });
    }
    if (entry.name === 'sitemap.xml') content = content.replace(/<loc>([^<]+)<\/loc>/g,(_,u)=>'<loc>'+clean(u)+'</loc>');
    writeFileSync(path,content);
  }
}
rewritePublicUrls(out);
const cfg = JSON.parse(readFileSync(join(out,'site-config.json'),'utf8'));
if (cfg.websiteAdvertising?.cloudflare?.enabled === true) {
  if (cfg.websiteAdvertising.cloudflare.adZoneId !== "12446455" || cfg.websiteAdvertising.cloudflare.scriptUrl !== "https://n6wxm.com/vignette.min.js" || cfg.websiteAdvertising.cloudflare.format !== "vignette-banner") throw new Error("Unexpected advertising configuration");
  const path = join(out,'index.html');
  const html = readFileSync(path,'utf8');
  const old = "script-src 'self' 'unsafe-inline';";
  if (!html.includes(old)) throw new Error('Unexpected homepage CSP');
  const connect = "connect-src 'self' https://api.github.com https://formspree.io;";
  if (!html.includes(connect)) throw new Error('Unexpected connect-src policy');
  writeFileSync(path,html.replace(/(<meta http-equiv="Content-Security-Policy" content="[^"]+">)/i,"$1<!-- CT_MONETAG_HEAD -->").replace(old,"script-src 'self' 'unsafe-inline' https://n6wxm.com;")
    .replace(connect,"connect-src 'self' https://api.github.com https://formspree.io https://my.rtmark.net https://jhnwr.com https://ldrws.com/401/12446455;"));
}
writeFileSync(join(out,'_headers'),'/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: DENY\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n');
console.log('Cloudflare public asset build complete. Cloudflare-specific canonical metadata, sharing links and sitemap generated.');
