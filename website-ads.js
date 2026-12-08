/* Cloudflare-only pilot. No provider request until enabled AND opted in.
 * Only the supplied script origin is allowed in the Cloudflare build.
 */
(async function () {
  'use strict';
  const key = 'ct-website-ads-consent-v1';
  const host = location.hostname;
  const cloudflare = host === 'charlestech-website.cmdumlao.workers.dev';
  const github = host === 'cmdumlao-ctrl.github.io' || host === '127.0.0.1';
  // Enforce Cloudflare-only production placement independently of configuration.
  if (!cloudflare && !github) return;
  if (host === 'cmdumlao-ctrl.github.io') return;
  if (!['/','/index.html','/index','/charlestech-website/','/charlestech-website/index.html'].includes(location.pathname)) return;
  const expectedZone = cloudflare ? '12446455' : '12399029';
  const expectedScript = cloudflare ? 'https://n6wxm.com/vignette.min.js' : 'https://nap5k.com/tag.min.js';
  const expectedFormat = cloudflare ? 'vignette-banner' : 'in-page-push';
  let config;
  try {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 8000);
    let response;
    try { response = await fetch('site-config.json', {cache:'no-store',signal:controller.signal}); }
    finally { clearTimeout(timeout); }
    if (!response.ok) return;
    config = (await response.json()).websiteAdvertising;
    if (config?.scope !== 'homepage') return;
    if (cloudflare) {
      const target = config?.cloudflare;
      if (!target || target.hostname !== host || target.verified !== true) return;
      config = {...config, enabled:target.enabled, zoneId:target.adZoneId, scriptUrl:target.scriptUrl, format:target.format};
    }
  } catch (_) { return; }
  if (!config || config.enabled !== true || config.provider !== 'Monetag' ||
      config.format !== expectedFormat || config.zoneId !== expectedZone ||
      config.scriptUrl !== expectedScript ||
      config.consentRequired !== true) return;
  if (new URL(location.href).searchParams.get('ct-ads') === 'off') return;
  let loaded = false;
  let providerState = 'idle';
  let choice = null;
  try { choice = localStorage.getItem(key); } catch (_) {}
  const section = document.createElement('section');
  section.setAttribute('aria-label','Optional advertising preferences');
  section.className = 'ct-ad-consent';
  section.id = 'ct-website-ad-preferences';
  const label = document.createElement('p');
  label.textContent = 'Optional Monetag advertising may appear as a dismissible banner over this page and may use browser or device information and cookies. Your choice does not affect access to downloads or content.';
  const policy = document.createElement('a');
  policy.href = 'website-privacy.html';
  policy.textContent = 'Privacy policy';
  const accept = document.createElement('button');
  accept.type = 'button';
  accept.id = 'ct-ads-allow';
  accept.textContent = 'Allow optional ads';
  const decline = document.createElement('button');
  decline.type = 'button';
  decline.id = 'ct-ads-decline';
  decline.textContent = 'Decline optional ads';
  const status = document.createElement('p');
  status.className = 'ct-ad-status';
  status.setAttribute('role','status');
  const load = () => {
    if (loaded) return;
    loaded = true;
    const s = document.createElement('script');
    s.dataset.zone = expectedZone;
    s.src = expectedScript;
    s.async = true;
    s.setAttribute('data-cfasync','false');
    providerState = 'loading';
    const timeout = setTimeout(() => { if (providerState === 'loading') { providerState = 'unconfirmed'; status.textContent = 'Advertising response is slow. Website access is unaffected.'; } }, 8000);
    s.onload = () => { clearTimeout(timeout); providerState = 'script-loaded'; status.textContent = 'Optional advertising script loaded. Monetag controls banner availability and dismissal.'; };
    s.onerror = () => { clearTimeout(timeout); providerState = 'error'; status.textContent = 'Advertising unavailable. Website access is unaffected.'; };
    document.head.appendChild(s);
  };
  const save = value => { try { localStorage.setItem(key,value); return true; } catch (_) { return false; } };
  accept.onclick = () => { choice = 'allow'; save('allow'); if (!loaded) { status.textContent = 'Optional ads allowed.'; load(); } hidePanel(); };
  decline.onclick = () => {
    choice = 'deny';
    const saved = save('deny');
    if (loaded) {
      if (!saved) { const url = new URL(location.href); url.searchParams.set('ct-ads','off'); location.replace(url.href); return; }
      location.reload(); return;
    }
    status.textContent = 'Optional ads declined.';
    hidePanel();
  };
  const buttons = document.createElement('div');
  buttons.className = 'actions';
  buttons.append(accept,decline);
  section.append(label,policy,buttons,status);
  const footer = document.querySelector('footer') || document.body;
  const settings = document.createElement('button');
  settings.type = 'button';
  settings.id = 'ct-ads-settings';
  settings.setAttribute('aria-controls',section.id);
  settings.textContent = 'Advertising preferences';
  settings.setAttribute('aria-expanded','false');
  function hidePanel() { section.hidden = true; settings.setAttribute('aria-expanded','false'); if (section.contains(document.activeElement)) settings.focus({preventScroll:true}); }
  settings.onclick = () => { if (!section.hidden) { hidePanel(); return; } section.hidden = false; settings.setAttribute('aria-expanded','true'); section.scrollIntoView({block:'nearest'}); accept.focus({preventScroll:true}); };
  footer.prepend(settings);
  footer.prepend(section);
  // Ask once, near the top of the main content, without blocking navigation.
  if (choice !== 'allow' && choice !== 'deny') {
    (document.querySelector('main') || document.body).prepend(section);
    settings.setAttribute('aria-expanded','true');
  }
  if (choice === 'allow') { status.textContent = 'Optional ads allowed.'; load(); hidePanel(); }
  else if (choice === 'deny') { status.textContent = 'Optional ads declined.'; hidePanel(); }
})();
