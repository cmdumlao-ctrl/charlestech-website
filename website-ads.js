/* Staged Monetag homepage integration. No network request until enabled AND opted in.
 * Activation also requires an explicit CSP update and provider review.
 */
(async function () {
  'use strict';
  const key = 'ct-website-ads-consent-v1';
  const host = location.hostname;
  const cloudflare = host === 'charlestech-website.cmdumlao.workers.dev';
  const github = host === 'cmdumlao-ctrl.github.io' || host === '127.0.0.1';
  if (!cloudflare && !github) return;
  const expectedZone = cloudflare ? '12403986' : '12399029';
  let config;
  try {
    const response = await fetch('site-config.json', {cache:'no-store'});
    if (!response.ok) return;
    config = (await response.json()).websiteAdvertising;
    if (cloudflare) {
      const target = config?.cloudflare;
      if (!target || target.hostname !== host || target.verified !== true) return;
      config = {...config, enabled:target.enabled, zoneId:target.adZoneId, scriptUrl:target.scriptUrl};
    }
  } catch (_) { return; }
  if (!config || config.enabled !== true || config.provider !== 'Monetag' ||
      config.format !== 'in-page-push' || config.zoneId !== expectedZone ||
      config.scriptUrl !== 'https://nap5k.com/tag.min.js' ||
      config.consentRequired !== true) return;
  if (new URL(location.href).searchParams.get('ct-ads') === 'off') return;
  let loaded = false;
  let choice = null;
  try { choice = localStorage.getItem(key); } catch (_) {}
  const section = document.createElement('section');
  section.setAttribute('aria-label','Optional advertising preferences');
  section.className = 'info';
  section.id = 'ct-website-ad-preferences';
  const label = document.createElement('p');
  label.textContent = 'Optional Monetag advertising may use browser or device information and cookies. Your choice does not affect access to downloads or content.';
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
  status.setAttribute('role','status');
  const load = () => {
    if (loaded) return;
    loaded = true;
    const s = document.createElement('script');
    s.dataset.zone = expectedZone;
    s.src = 'https://nap5k.com/tag.min.js';
    s.async = true;
    s.onerror = () => { status.textContent = 'Advertising unavailable. Website access is unaffected.'; };
    document.head.appendChild(s);
  };
  const save = value => { try { localStorage.setItem(key,value); return true; } catch (_) { return false; } };
  accept.onclick = () => { save('allow'); status.textContent = 'Optional ads allowed.'; load(); };
  decline.onclick = () => {
    const saved = save('deny');
    if (loaded) {
      if (!saved) { const url = new URL(location.href); url.searchParams.set('ct-ads','off'); location.replace(url.href); return; }
      location.reload(); return;
    }
    status.textContent = 'Optional ads declined.';
  };
  section.append(label,policy,document.createElement('br'),accept,decline,status);
  (document.querySelector('footer') || document.body).prepend(section);
  if (choice === 'allow') { status.textContent = 'Optional ads allowed.'; load(); }
  else if (choice === 'deny') status.textContent = 'Optional ads declined.';
})();
