(()=>{'use strict';
const key='ct-welcome-promo-v1',url=new URL(location.href);
if(location.hostname!=='charlestech-website.cmdumlao.workers.dev'||!['/','/index','/index.html'].includes(location.pathname)||url.hash||url.searchParams.get('ct-ads')==='off'||url.searchParams.get('ct-welcome')==='off')return;
let seen;try{seen=sessionStorage.getItem(key);if(seen)return;sessionStorage.setItem(key,'1')}catch(_){return}
const dialog=document.createElement('dialog');dialog.id='ct-welcome-promo';dialog.className='ct-welcome-promo';dialog.setAttribute('aria-labelledby','ct-welcome-title');
dialog.innerHTML='<div class="ct-welcome-top"><span>CHARLESTECH · WELCOME</span><button type="button" id="ct-welcome-skip" autofocus>Skip</button></div><img src="logo.svg" width="96" height="64" alt="CharlesTech"><h2 id="ct-welcome-title">Support Independent Development</h2><p>CharlesTech is supported in part by advertising. Thank you for being part of our growing community.</p><div class="ct-welcome-feature"><span>CHARLESTECH PROMOTION</span><strong>Technology. Learning. Gaming.</strong><p>Discover our Windows and Android applications and technical services.</p></div><div class="ct-welcome-counter" aria-hidden="true" id="ct-welcome-count">5</div><p>Continuing to CharlesTech automatically in five seconds.</p><button type="button" id="ct-welcome-continue">Continue to website</button><small>Advertising interaction is entirely optional.</small>';
document.body.append(dialog);
let timer,done=false;function finish(){if(done)return;done=true;clearInterval(timer);if(dialog.open)dialog.close();dialog.remove();document.documentElement.classList.remove('ct-welcome-open');window.dispatchEvent(new Event('ct-welcome-finished'))}
dialog.querySelector('#ct-welcome-skip').onclick=finish;dialog.querySelector('#ct-welcome-continue').onclick=finish;dialog.addEventListener('cancel',e=>{e.preventDefault();finish()});dialog.addEventListener('close',finish);
try{dialog.showModal();document.documentElement.classList.add('ct-welcome-open')}catch(_){finish();return}
const deadline=performance.now()+5000;timer=setInterval(()=>{const left=Math.max(0,Math.ceil((deadline-performance.now())/1000));dialog.querySelector('#ct-welcome-count').textContent=String(left);if(left===0)finish()},100);
window.addEventListener('pageshow',e=>{if(e.persisted)finish()});
})();