/* Consent UI only. The Cloudflare Worker includes the original tag in HTML. */
(async function(){
 'use strict';
 const key='ct_monetag_consent_v2',host=location.hostname;
 if(host!=='charlestech-website.cmdumlao.workers.dev'||!['/','/index','/index.html'].includes(location.pathname)||new URL(location.href).searchParams.getAll('ct-ads').includes('off'))return;
 try{
   const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),8000);
   let r;try{r=await fetch('site-config.json',{cache:'no-store',signal:controller.signal});}finally{clearTimeout(timer);}
   if(!r.ok)return;
   const a=(await r.json()).websiteAdvertising,c=a?.cloudflare;
   if(a?.provider!=='Monetag'||a.scope!=='homepage'||a.consentRequired!==true||c?.enabled!==true||c.verified!==true||c.hostname!==host||c.adZoneId!=='12446455'||c.scriptUrl!=='https://n6wxm.com/vignette.min.js'||c.format!=='vignette-banner')return;
 }catch(_){return;}
 const read=()=>{try{const rows=document.cookie.split(';').map(x=>x.trim()).filter(x=>x.startsWith(key+'='));return rows.length===1?rows[0].slice(key.length+1):null;}catch(_){return null;}};
 const save=value=>{try{document.cookie=key+'='+value+'; Path=/; Max-Age=15552000; Secure; SameSite=Strict';return read()===value;}catch(_){return false;}};
 let choice=read();
 const included=!!document.querySelector('meta[name="ct-monetag-mode"][content="enabled"]');
 const section=document.createElement('section');section.setAttribute('aria-label','Optional advertising preferences');section.className='ct-ad-consent';section.id='ct-website-ad-preferences';
 const label=document.createElement('p');label.textContent='Optional Monetag advertising may appear as a dismissible banner and may use browser or device information and cookies. Your choice does not affect access to downloads or content.';
 const policy=document.createElement('a');policy.href='website-privacy.html';policy.textContent='Privacy policy';
 const accept=document.createElement('button');accept.type='button';accept.id='ct-ads-allow';accept.textContent='Allow optional ads';
 const decline=document.createElement('button');decline.type='button';decline.id='ct-ads-decline';decline.textContent='Decline optional ads';
 const status=document.createElement('p');status.className='ct-ad-status';status.setAttribute('role','status');
 const buttons=document.createElement('div');buttons.className='actions';buttons.append(accept,decline);section.append(label,policy,buttons,status);
 const footer=document.querySelector('footer')||document.body;
 const settings=document.createElement('button');settings.type='button';settings.id='ct-ads-settings';settings.setAttribute('aria-controls',section.id);settings.setAttribute('aria-expanded','false');settings.textContent='Advertising preferences';
 function hidePanel(){section.hidden=true;settings.setAttribute('aria-expanded','false');if(section.contains(document.activeElement))settings.focus({preventScroll:true});}
 settings.onclick=()=>{if(!section.hidden){hidePanel();return;}section.hidden=false;settings.setAttribute('aria-expanded','true');section.scrollIntoView({block:'nearest'});accept.focus({preventScroll:true});};
 accept.onclick=()=>{if(!save('allow')){status.textContent='Advertising preference could not be saved. No new ad will load.';return;}if(!included){location.reload();return;}choice='allow';hidePanel();};
 decline.onclick=()=>{const saved=save('deny');if(included){if(!saved){const u=new URL(location.href);u.searchParams.set('ct-ads','off');location.replace(u.href);return;}location.reload();return;}if(!saved){status.textContent='Advertising preference could not be saved. This page remains ad-free.';return;}choice='deny';status.textContent='Optional ads declined.';hidePanel();};
 footer.prepend(settings);footer.prepend(section);
 if(choice!=='allow'&&choice!=='deny'){(document.querySelector('main')||document.body).prepend(section);settings.setAttribute('aria-expanded','true');}
 if(choice==='allow'){status.textContent=included?'Optional advertising tag included. Monetag controls delivery and dismissal.':'Optional ads allowed, but the tag was not included. Advertising may be unavailable.';hidePanel();}
 else if(choice==='deny'){status.textContent='Optional ads declined.';hidePanel();}
})();
