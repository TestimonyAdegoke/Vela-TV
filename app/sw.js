/* The phone app's background worker: shows notifications, answers from their buttons, and says so when there is no connection.
   It keeps no copy of any page or family data. */
const OFF = `<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Vela</title><style>html{height:100%;background:#0b0c10;color:#f5f5f7;font:17px/1.5 system-ui,sans-serif}body{min-height:100%;margin:0;display:grid;place-content:center;text-align:center;padding:2rem;box-sizing:border-box}h1{font-size:1.6rem;margin:0 0 .5rem}p{color:#a1a3ad;margin:0 0 1.6rem}a{color:#0b0c10;background:#f5f5f7;border-radius:9rem;padding:.8rem 1.6rem;text-decoration:none;font-weight:600;justify-self:center}</style><h1>No connection</h1><p>Vela needs the internet. The TV keeps following your rules meanwhile.</p><a href="/">Try again</a></html>`;
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => { if (e.request.mode === 'navigate') e.respondWith(fetch(e.request).catch(() => new Response(OFF, { headers: { 'Content-Type': 'text/html; charset=utf-8' } }))); });

const show = (title, o) => self.registration.showNotification(title, { icon: '/app/icon-192.png', badge: '/app/badge.png', ...o });
self.addEventListener('push', e => {
  let d; try { d = e.data.json(); } catch { d = {}; }
  e.waitUntil(show(d.title || 'Vela', { body: d.body || '', tag: d.tag, renotify: !!d.tag, data: { go: d.go, ask: d.ask }, actions: d.ask ? [{ action: 'yes', title: d.yes }, { action: 'no', title: 'Not now' }] : [] }));
});
async function answer(n, yes) {
  try {
    const r = await fetch('/api/answer', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Vela': 'phone' }, body: JSON.stringify({ ...n.data.ask, yes }) }), j = await r.json();
    await show(r.ok ? j.message : 'That did not go through', { body: r.ok ? '' : j.error, tag: n.tag, silent: true, data: { go: 'over' } });
  } catch { await show('No connection', { body: 'Open Vela to answer: ' + n.title, tag: n.tag, data: { go: 'over' } }); }
}
async function open(go) {
  const all = await self.clients.matchAll({ type: 'window', includeUncontrolled: true }), c = all.find(c => new URL(c.url).pathname === '/');
  if (c) { c.postMessage({ go }); return c.focus(); } return self.clients.openWindow('/?go=' + encodeURIComponent(go || 'over'));
}
self.addEventListener('notificationclick', e => { const n = e.notification; n.close(); e.waitUntil(e.action && n.data?.ask ? answer(n, e.action === 'yes') : open(n.data?.go)); });
