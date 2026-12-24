/* Notifications to parents' phones and computers, by the Web Push standard (RFC 8030, 8291, 8292). The message is locked with a key only
   that browser has, so the company carrying it (Google, Apple, Mozilla, Microsoft) cannot read it. The server's own key pair is made once and
   kept in the database. */
const crypto = require('node:crypto');
const KINDS = ['ask', 'done', 'say', 'safe', 'held'], b64 = b => Buffer.from(b).toString('base64url'), un = s => Buffer.from(s, 'base64url');
// Only the browsers' own services, so nobody can use this server to send requests elsewhere. VELA_PUSH_TEST is for the tests, and ignored online.
const HOSTS = /^(fcm\.googleapis\.com|([\w-]+\.)*push\.services\.mozilla\.com|([\w-]+\.)*notify\.windows\.com|([\w-]+\.)*push\.apple\.com)$/;

/* Locks a message for one browser. "own" and "salt" are only given by the test. */
function lock(text, p256dh, auth, own, salt = crypto.randomBytes(16)) {
  const me = crypto.createECDH('prime256v1'); own ? me.setPrivateKey(own) : me.generateKeys(); const pub = me.getPublicKey(), hk = (ikm, salt, info, n) => Buffer.from(crypto.hkdfSync('sha256', ikm, salt, info, n));
  const ikm = hk(me.computeSecret(p256dh), auth, Buffer.concat([Buffer.from('WebPush: info\0'), p256dh, pub]), 32), c = crypto.createCipheriv('aes-128-gcm', hk(ikm, salt, 'Content-Encoding: aes128gcm\0', 16), hk(ikm, salt, 'Content-Encoding: nonce\0', 12));
  const head = Buffer.alloc(5); head.writeUInt32BE(4096); head[4] = pub.length; return Buffer.concat([salt, head, pub, c.update(text), c.update(Buffer.from([2])), c.final(), c.getAuthTag()]);
}

module.exports = ({ need, limit, load, db, tx, store, Fail, str, V, MIN, HOSTED, today }) => {
  const TEST = HOSTED ? '' : process.env.VELA_PUSH_TEST || '', SITE = 'https://vela-family-tv.vercel.app';
  let mine; const keys = () => mine ??= (async () => {
    const k = crypto.generateKeyPairSync('ec', { namedCurve: 'P-256' }).privateKey.export({ format: 'jwk' }); await db.run("INSERT INTO secrets(name,value) VALUES('push',$1) ON CONFLICT DO NOTHING", JSON.stringify(k));
    const j = JSON.parse((await db.one("SELECT value FROM secrets WHERE name='push'")).value); return { key: crypto.createPrivateKey({ key: j, format: 'jwk' }), pub: b64(Buffer.concat([Buffer.from([4]), un(j.x), un(j.y)])) };
  })().catch(e => { mine = null; throw e; });
  const pass = (k, aud) => { const t = [{ typ: 'JWT', alg: 'ES256' }, { aud, exp: Math.floor(Date.now() / 1e3) + 43200, sub: SITE }].map(x => b64(JSON.stringify(x))).join('.'); return `vapid t=${t}.${b64(crypto.sign('sha256', Buffer.from(t), { key: k.key, dsaEncoding: 'ieee-p1363' }))}, k=${k.pub}`; };

  async function one(x, n) {
    const k = await keys(), r = await fetch(x.endpoint, { method: 'POST', redirect: 'error', signal: AbortSignal.timeout(4e3), headers: { Authorization: pass(k, new URL(x.endpoint).origin), 'Content-Encoding': 'aes128gcm', 'Content-Type': 'application/octet-stream', TTL: n.kind === 'ask' ? '3600' : '43200', Urgency: 'high' }, body: lock(JSON.stringify(n), un(x.p256dh), un(x.auth)) });
    if (r.status === 404 || r.status === 410) await db.run('DELETE FROM pushes WHERE session=$1 AND endpoint=$2', x.session, x.endpoint); return r.ok; // that browser no longer wants them
  }
  /* Tells a family's phones. "not" is the device it came from; an item's "by" is the parent it came from. Never throws: what happened is already saved. */
  async function send(account, items, not = '') {
    try {
      if (!items.length) return; const to = await db.all('SELECT p.* FROM pushes p JOIN sessions s ON s.id=p.session WHERE p.account=$1 AND p.session<>$2 AND s.expires>$3', account, not, Date.now()); if (!to.length) return;
      await limit('push:' + account, 120, 60 * MIN);
      await Promise.allSettled(to.flatMap(x => items.filter(n => x.kinds.split(',').includes(n.kind) && n.by !== x.who).slice(0, 5).map(({ by, ...n }) => one(x, n))));
    } catch (e) { if (!(e instanceof Fail)) console.error('notifications:', e.message); }
  }
  /* What in a changed record is worth telling a parent. */
  function events(was, now, tv) {
    const out = [], name = i => now.kids.find(k => k.id === i)?.n || 'A child', app = p => Object.values(now.tvapps).flatMap(t => t.apps).find(a => a.p === p)?.n || 'an app';
    for (const r of now.req) if (!was.req.some(x => x.id === r.id)) out.push({ kind: 'ask', tag: 'req-' + r.id, go: 'over', title: r.t === 'time' ? `${name(r.k)} asked for ${r.v} more minutes` : r.t === 'app' ? `${name(r.k)} would like to use ${app(r.v)}` : `${name(r.k)} asked to watch something`, ...(r.t === 'title' ? {} : { yes: r.t === 'time' ? `Give ${r.v} min` : 'Allow', ask: { kind: 'req', id: r.id } }) });
    for (const k of now.kids) for (const t of k.tasks) if (t.s === 'wait' && was.kids.find(x => x.id === k.id)?.tasks.find(x => x.id === t.id)?.s !== 'wait') out.push({ kind: 'done', tag: 'task-' + t.id, go: 'over', title: `${k.n} finished: ${t.t}`, body: `Earns ${t.m} minutes`, yes: `Give ${t.m} min`, ask: { kind: 'task', id: t.id, kid: k.id } });
    if (tv && was.tvapps[tv.id]?.guard && now.tvapps[tv.id] && !now.tvapps[tv.id].guard) out.push({ kind: 'safe', tag: 'safe-' + tv.id, go: 'tvs', title: `App protection is off on ${tv.name}`, body: 'Limits and blocking do not work in other apps until it is on again.' });
    return out;
  }
  const hour = tz => { const [h, m] = new Intl.DateTimeFormat('en-GB', { timeZone: tz, hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).format(new Date()).split(':'); return +h + m / 60; };

  return { send, events, api: {
    async 'push/key'({ s }) { need(s, 'phone'); return { key: (await keys()).pub }; },
    async 'push/on'({ s, body }) {
      need(s, 'phone'); await limit('pushon:' + s.account, 60, 60 * MIN); const e = str(body.endpoint, 1000), p = str(body.p256dh, 100), a = str(body.auth, 40), kinds = KINDS.filter(k => Array.isArray(body.kinds) && body.kinds.includes(k)); let u; try { u = new URL(e); } catch { }
      if (!u || !(u.protocol === 'https:' && !u.port && !u.username && HOSTS.test(u.hostname) || TEST && u.origin === TEST) || un(p).length !== 65 || un(p)[0] !== 4 || un(a).length !== 16) throw new Fail(400, 'This browser’s notifications are not supported.', 'push');
      const doc = (await load(db, s.account)).doc, who = V.adult(doc, body.who) ? body.who : 'adult';
      await tx(async t => { await t.run('DELETE FROM pushes WHERE session=$1 OR endpoint=$2', s.id, e); await t.run('INSERT INTO pushes(session,account,endpoint,p256dh,auth,who,kinds) VALUES($1,$2,$3,$4,$5,$6,$7)', s.id, s.account, e, p, a, who, kinds.join(',')); }); return { ok: true };
    },
    async 'push/off'({ s }) { need(s, 'phone'); await db.run('DELETE FROM pushes WHERE session=$1', s.id); return { ok: true }; },
    async 'push/test'({ s }) {
      need(s, 'phone'); await limit('pushtest:' + s.account, 10, 10 * MIN); const x = await db.one('SELECT * FROM pushes WHERE session=$1', s.id); if (!x) throw new Fail(404, 'Turn notifications on first.', 'push');
      if (!await one(x, { kind: 'test', title: 'Notifications are on', body: 'This is how Vela will reach you.', tag: 'test', go: 'over' }).catch(() => false)) throw new Fail(502, 'The notification could not be sent. Turn them off and on again.', 'push'); return { ok: true };
    },
    /* The buttons on a notification. The same as approving in the app; whoever is second is told it was already handled. */
    async answer({ s, body }) {
      need(s, 'phone'); const id = str(body.id, 24), yes = body.yes === true, gone = { ok: true, message: 'Already handled' };
      return tx(async t => {
        const a = await load(t, s.account, true), d = V.clone(V.rollover(a.doc, today(a.tz))); let message;
        const give = (k, m) => { V.give(k, m, d.day); const h = hour(a.tz); if ((h >= k.bed || h < 6) && Date.now() > k.ext) k.ext = Date.now() + m * 6e4; return `${k.n} has ${m} more minutes`; };
        if (body.kind === 'task') { const k = d.kids.find(k => k.id === body.kid), x = k?.tasks.find(x => x.id === id); if (x?.s !== 'wait') return gone; x.s = yes ? 'done' : 'todo'; message = yes ? give(k, x.m) : `${k.n} can try again`; }
        else { const r = d.req.find(r => r.id === id), k = r && d.kids.find(k => k.id === r.k); if (!k) return gone; d.req = d.req.filter(x => x !== r); message = 'Not this time'; if (yes && r.t === 'time') message = give(k, r.v); if (yes && r.t === 'app') { if (!k.apps.includes(r.v)) k.apps.push(r.v); message = `Allowed for ${k.n}`; } }
        await store(t, a, d); return { ok: true, message };
      });
    }
  } };
};
module.exports.lock = lock;
