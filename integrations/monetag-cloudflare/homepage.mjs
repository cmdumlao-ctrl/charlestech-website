// Public homepage only. No third-party requests from the Worker.
export const TAG = "<script>(function(s){s.dataset.zone='12446455',s.src='https://n6wxm.com/vignette.min.js'})([document.documentElement, document.body].filter(Boolean).pop().appendChild(document.createElement('script')))</script>";
export const MARKER = '<!-- CT_MONETAG_HEAD -->';
const HOST='charlestech-website.cmdumlao.workers.dev', COOKIE='ct_monetag_consent_v2';
export function consentAllowed(request) {
  const u=new URL(request.url);
  const values=(request.headers.get('Cookie')||'').split(';').map(x=>x.trim()).filter(x=>x.startsWith(COOKIE+'='));
  return u.hostname===HOST && u.protocol==='https:' && !u.searchParams.getAll('ct-ads').includes('off') && values.length===1 && values[0]===COOKIE+'=allow';
}
export function active(config) {
  const a=config?.websiteAdvertising,c=a?.cloudflare;
  return a?.provider==='Monetag' && a.scope==='homepage' && a.consentRequired===true && c?.enabled===true && c.verified===true &&
    c.hostname===HOST && c.adZoneId==='12446455' && c.scriptUrl==='https://n6wxm.com/vignette.min.js' && c.format==='vignette-banner';
}
export default {async fetch(request,env) {
  const u=new URL(request.url);
  if(!['/','/index','/index.html'].includes(u.pathname)||!['GET','HEAD'].includes(request.method))return env.ASSETS.fetch(request);
  const incoming=new Headers(request.headers);
  for(const k of ['If-None-Match','If-Modified-Since','Range','If-Range'])incoming.delete(k);
  const r=await env.ASSETS.fetch(new Request(request,{headers:incoming}));
  if(r.status!==200||!r.headers.get('Content-Type')?.includes('text/html'))return r;
  const headers=new Headers(r.headers);
  for(const k of ['ETag','Last-Modified','Content-Length','Content-Encoding','Accept-Ranges'])headers.delete(k);
  headers.set('Cache-Control','private, no-store, max-age=0');
  headers.append('Vary','Cookie');
  if(request.method==='HEAD')return new Response(null,{status:200,headers});
  const html=await r.text();
  let insert=false;
  if(consentAllowed(request)&&html.split(MARKER).length===2){
    try{const cfg=await env.ASSETS.fetch(new Request(new URL('/site-config.json',u)));insert=cfg.ok&&active(await cfg.json());}
    catch(_){/* fail closed */}
  }
  return new Response(html.replace(MARKER,insert?'<meta name="ct-monetag-mode" content="enabled">'+TAG:''),{status:200,headers});
}};
