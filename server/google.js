/* Photos from Google Photos, through Google's own picker. The parent signs in at Google and picks photos there; Vela is only ever
   told about those. They are copied into the family's frame, then Vela gives its access back. Nothing from Google is stored: the
   phone carries the short-lived access in an envelope that only this server can open.
   Settings (environment): GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET of an OAuth "Web application" with the Google Photos Picker API on. */
const crypto = require('node:crypto');
const SCOPE = 'https://www.googleapis.com/auth/photospicker.mediaitems.readonly';
// Tests on a developer's own computer talk to a stand-in for Google. Online this setting is ignored.
const fake = !process.env.VERCEL && process.env.VELA_FAKE_GOOGLE;
const AT = fake ? { auth: fake + '/auth', token: fake + '/token', revoke: fake + '/revoke', picker: fake + '/v1' } : { auth: 'https://accounts.google.com/o/oauth2/v2/auth', token: 'https://oauth2.googleapis.com/token', revoke: 'https://oauth2.googleapis.com/revoke', picker: 'https://photospicker.googleapis.com/v1' };
const ours = u => { try { const x = new URL(u); return fake ? u.startsWith(fake) : x.protocol === 'https:' && x.hostname.endsWith('.googleusercontent.com'); } catch { return false; } }; // the access must never be sent anywhere else

module.exports = ({ need, parent, limit, load, db, Fail, sha, str, isJpeg, addFrame, FRAME, MIN }) => {
  const key = () => crypto.createHash('sha256').update('vela-envelope:' + process.env.GOOGLE_CLIENT_SECRET).digest();
  const seal = o => { const iv = crypto.randomBytes(12), c = crypto.createCipheriv('aes-256-gcm', key(), iv), b = Buffer.concat([c.update(JSON.stringify(o)), c.final()]); return Buffer.concat([iv, c.getAuthTag(), b]).toString('base64url'); };
  const late = () => new Fail(400, 'That took too long. Connect to Google Photos again.', 'google');
  const open = (x, s, kind) => {
    let o; try { const b = Buffer.from(str(x, 6000), 'base64url'), d = crypto.createDecipheriv('aes-256-gcm', key(), b.subarray(0, 12)); d.setAuthTag(b.subarray(12, 28)); o = JSON.parse(d.update(b.subarray(28)) + d.final()); } catch { throw late(); }
    if (o.kind !== kind || o.a !== s.account || o.s !== s.id || o.e < Date.now()) throw late(); return o;
  };
  const ready = s => { need(s, 'phone'); parent(s); if (!process.env.GOOGLE_CLIENT_ID || !process.env.GOOGLE_CLIENT_SECRET) throw new Fail(404, 'Google Photos is not set up yet.', 'google'); };
  const ask = async (url, o = {}) => {
    let r; try { r = await fetch(url, { ...o, redirect: 'error', signal: AbortSignal.timeout(12e3) }); } catch { throw new Fail(502, 'Google Photos did not answer. Try again.', 'google'); }
    if (!r.ok) { const e = await r.json().catch(() => ({})), why = e.error?.status || e.error || ''; console.error('google', r.status, why); throw why === 'FAILED_PRECONDITION' ? new Fail(400, 'That Google account does not use Google Photos.', 'google') : r.status === 401 || r.status === 403 || r.status === 400 ? late() : new Fail(502, 'Google Photos did not answer. Try again.', 'google'); } return r;
  };
  const bearer = o => ({ headers: { Authorization: 'Bearer ' + o.t } });
  const picture = async (o, url, max) => { const r = await ask(url, bearer(o)); if (+r.headers.get('content-length') > max) return null; const b = Buffer.from(await r.arrayBuffer()); return isJpeg(b, max) ? b : null; };
  return {
    async 'google/start'({ s, site }) {
      ready(s); await limit('google:' + s.account, 20, 60 * MIN); const state = seal({ kind: 'state', a: s.account, s: s.id, e: Date.now() + 15 * MIN });
      return { url: AT.auth + '?' + new URLSearchParams({ client_id: process.env.GOOGLE_CLIENT_ID, redirect_uri: site + '/', response_type: 'code', scope: SCOPE, access_type: 'online', prompt: 'select_account', state }) };
    },
    async 'google/finish'({ s, body, site }) {
      ready(s); open(body.state, s, 'state'); // proves this phone asked, so nobody can slip in a link of their own
      const r = await (await ask(AT.token, { method: 'POST', body: new URLSearchParams({ client_id: process.env.GOOGLE_CLIENT_ID, client_secret: process.env.GOOGLE_CLIENT_SECRET, code: str(body.code, 2000), grant_type: 'authorization_code', redirect_uri: site + '/' }) })).json();
      if (!String(r.scope || '').split(' ').includes(SCOPE)) throw new Fail(403, 'Google Photos was not allowed. Try again and allow access.', 'google');
      const room = FRAME - (await load(db, s.account)).doc.frame.length; if (room < 1) throw new Fail(403, `The frame holds up to ${FRAME} photos. Remove some first.`, 'limit');
      const p = await (await ask(AT.picker + '/sessions', { method: 'POST', headers: { Authorization: 'Bearer ' + r.access_token, 'Content-Type': 'application/json' }, body: JSON.stringify({ pickingConfig: { maxItemCount: String(room) } }) })).json();
      return { envelope: seal({ kind: 'pick', a: s.account, s: s.id, e: Date.now() + Math.min(55 * MIN, (r.expires_in || 3600) * 1000), t: r.access_token, g: p.id }), url: p.pickerUri + '/autoclose' };
    },
    async 'google/poll'({ s, body }) { ready(s); const o = open(body.envelope, s, 'pick'), r = await (await ask(`${AT.picker}/sessions/${encodeURIComponent(o.g)}`, bearer(o))).json(); return { picked: !!r.mediaItemsSet }; },
    /* Copies a few photos at a time, so no single request takes long. "page" and "i" say where to go on. */
    async 'google/take'({ s, body }) {
      ready(s); const o = open(body.envelope, s, 'pick'), i = Number.isInteger(body.i) && body.i >= 0 ? body.i : 0, page = str(body.page, 2000);
      const l = await (await ask(`${AT.picker}/mediaItems?` + new URLSearchParams({ sessionId: o.g, pageSize: '50', ...(page ? { pageToken: page } : {}) }), bearer(o))).json(), items = l.mediaItems || [], now = items.slice(i, i + 4);
      const got = await Promise.all(now.map(async m => {
        const u = m.mediaFile?.baseUrl; if (m.type !== 'PHOTO' || !ours(u)) return 0;
        const [b, small] = await Promise.all([picture(o, u + '=w1920-h1440', 2e6), picture(o, u + '=w360-h360', 2e5)]); return b && small ? [sha(s.account + m.id).slice(0, 18), b, small] : 0; // the same photo picked twice is kept once
      }));
      let added = 0; for (const g of got) if (g) { await addFrame(s.account, ...g); added++; }
      const more = i + 4 < items.length, done = !more && !l.nextPageToken;
      if (done) { await ask(`${AT.picker}/sessions/${encodeURIComponent(o.g)}`, { method: 'DELETE', ...bearer(o) }).catch(() => { }); await ask(AT.revoke, { method: 'POST', body: new URLSearchParams({ token: o.t }) }).catch(() => { }); }
      return { added, left: now.length - added, done, i: more ? i + 4 : 0, page: more ? page : l.nextPageToken || '' };
    }
  };
};
