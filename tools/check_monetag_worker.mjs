import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import worker,{TAG,MARKER} from '../integrations/monetag-cloudflare/homepage.mjs';
const cfg=JSON.parse(readFileSync(new URL('../site-config.json',import.meta.url),'utf8'));
const html=readFileSync(new URL('../cloudflare-dist/index.html',import.meta.url),'utf8');
const origin='https://charlestech-website.cmdumlao.workers.dev';
assert.equal(TAG,"<script>(function(s){s.dataset.zone='12446455',s.src='https://n6wxm.com/vignette.min.js'})([document.documentElement, document.body].filter(Boolean).pop().appendChild(document.createElement('script')))</script>");
assert.equal(html.split(MARKER).length,2);
const env=(config=cfg)=>({ASSETS:{fetch:async r=>new URL(r.url).pathname==='/site-config.json'?Response.json(config):new Response(html,{headers:{'Content-Type':'text/html','ETag':'old'}})}});
for(const [path,cookie,expected] of [
 ['/', '',false],['/','ct_monetag_consent_v2=deny',false],['/','ct_monetag_consent_v2=allow',true],
 ['/?ct-ads=off','ct_monetag_consent_v2=allow',false],['/?ct-ads=x&ct-ads=off','ct_monetag_consent_v2=allow',false],
 ['/','ct_monetag_consent_v2=allow; ct_monetag_consent_v2=deny',false],['/','ct-website-ads-consent-v1=allow',false],
 ['/index.html','ct_monetag_consent_v2=allow',true],['/downloads','ct_monetag_consent_v2=allow',false]
]){
 const r=await worker.fetch(new Request(origin+path,{headers:{Cookie:cookie}}),env());const s=await r.text();
 assert.equal(s.split(TAG).length-1,expected?1:0,path+' '+cookie);
 if(path!='/downloads'){assert.match(r.headers.get('Cache-Control'),/no-store/);assert.equal(r.headers.get('ETag'),null);}
 if(expected)assert.ok(s.indexOf(TAG)>s.indexOf('Content-Security-Policy')&&s.indexOf(TAG)<s.indexOf('</head>'));
}
const disabled=structuredClone(cfg);disabled.websiteAdvertising.cloudflare.enabled=false;
const invalid=structuredClone(cfg);invalid.websiteAdvertising.cloudflare.adZoneId='123';
for(const config of [disabled,invalid,{}])assert.ok(!(await (await worker.fetch(new Request(origin,{headers:{Cookie:'ct_monetag_consent_v2=allow'}}),env(config))).text()).includes(TAG));
assert.ok(!(await (await worker.fetch(new Request('https://other.example/',{headers:{Cookie:'ct_monetag_consent_v2=allow'}}),env())).text()).includes(TAG));
const head=await worker.fetch(new Request(origin,{method:'HEAD',headers:{Cookie:'ct_monetag_consent_v2=allow'}}),env());assert.equal(await head.text(),'');
console.log('PASS: exact tag, consent, opt-out, invalid config, host isolation, no-store.');
