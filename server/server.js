/* Vela account and sync server. Needs Node 24 or newer and a Postgres database.
   /     the parent's phone or computer     /tv   the television
   Runs on Vercel (api/index.js hands every request to "handle") or on its own: node server/local.js
   Settings (environment): DATABASE_URL, VELA_INVITE (code needed to create an account), VELA_SIGNUP ("open" lets anyone
   join), HAVEN_URL and VELA_KEY (see haven.js), PORT, HOST. Copies of this server can run side by side: everything they share is in the database. */
const http = require('node:http'), fs = require('node:fs'), path = require('node:path'), crypto = require('node:crypto');
const { promisify } = require('node:util'), { db, tx, setup, close } = require('./db.js');
const V = require('../app/shared.js'), ART = new Set(require('../app/art.js').flatMap(c => c[2].map(w => w[0])));

const ROOT = path.join(__dirname, '..'), HOSTED = !!process.env.VERCEL, INVITE = process.env.VELA_INVITE || '';
// Online, forgetting to set a code must not quietly open the doors.
const SIGNUP = process.env.VELA_SIGNUP === 'open' ? 'open' : INVITE ? 'invite' : HOSTED ? 'closed' : 'open';

/* Draft plan limits. Every account is on Family until billing exists. */
const PLANS = { Free: { tvs: 1, kids: 1 }, Family: { tvs: 3, kids: 5 }, 'Family Plus': { tvs: 6, kids: 1000 } };

class Fail extends Error { constructor(status, msg, code = '') { super(msg); this.status = status; this.code = code; } }
const sha = s => crypto.createHash('sha256').update(s).digest('hex'), token = () => crypto.randomBytes(32).toString('base64url'), uid = () => crypto.randomBytes(9).toString('hex');
const MIN = 6e4, DAY = 864e5;

/* ---------- Passwords and PINs: salted scrypt, never stored or logged as typed ---------- */
const scrypt = promisify(crypto.scrypt), COST = { N: 32768, r: 8, p: 1, maxmem: 64 * 1024 * 1024 };
const hash = async s => { const salt = crypto.randomBytes(16); return salt.toString('hex') + ':' + (await scrypt(s.normalize('NFKC'), salt, 32, COST)).toString('hex'); };
const matches = async (s, h) => { const [salt, want] = h.split(':'); return crypto.timingSafeEqual(await scrypt(s.normalize('NFKC'), Buffer.from(salt, 'hex'), 32, COST), Buffer.from(want, 'hex')); };
const DUMMY = hash(token());

/* ---------- Limits on guessing: counted in the database, so every copy of the server shares them ---------- */
const lkey = key => sha('limit:' + key); // addresses and emails are not kept readable
const limit = async (key, max, ms) => {
  const now = Date.now(), r = await db.one('INSERT INTO limits(key,n,ends) VALUES($1,1,$2) ON CONFLICT(key) DO UPDATE SET n=CASE WHEN limits.ends<$3 THEN 1 ELSE limits.n+1 END, ends=CASE WHEN limits.ends<$3 THEN $2 ELSE limits.ends END RETURNING n', lkey(key), now + ms, now);
  if (r.n > max) throw new Fail(429, 'Too many tries. Wait a few minutes and try again.', 'slow');
  if (Math.random() < .02) await tidy();
};
const tidy = async () => { const now = Date.now(); for (const [q, t] of [['limits WHERE ends<$1', now], ['pairings WHERE expires<$1', now], ['sessions WHERE expires<$1', now], ['applied WHERE at<$1', now - 30 * DAY]]) await db.run('DELETE FROM ' + q, t); await Watch.tidy(); };

/* ---------- Checks on what people type ---------- */
const str = (x, max) => typeof x === 'string' && x.length <= max ? x : '';
const email = x => { const e = str(x, 254).trim().toLowerCase(); if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(e)) throw new Fail(400, 'Enter a valid email address.', 'email'); return e; };
const password = x => { const p = str(x, 200); if (p.length < 10) throw new Fail(400, 'Use a password of at least 10 characters.', 'password'); return p; };
const pin = x => { if (!/^\d{4}$/.test(str(x, 4))) throw new Fail(400, 'The parent PIN is 4 digits.', 'pin'); return x; };
const zone = x => { try { new Intl.DateTimeFormat('en', { timeZone: str(x, 64) || 'UTC' }); return x || 'UTC'; } catch { return 'UTC'; } };
// Only a plain JPEG of a reasonable size is ever stored or shown.
const isJpeg = (b, max) => b.length > 200 && b.length < max && b[0] === 0xff && b[1] === 0xd8 && b[2] === 0xff;
const jpeg = (x, max) => { const m = str(x, max * 1.4).match(/^data:image\/jpeg;base64,([A-Za-z0-9+/]+={0,2})$/), b = m && Buffer.from(m[1], 'base64'); return b && isJpeg(b, max) && b.at(-2) === 0xff && b.at(-1) === 0xd9 ? b : null; };
const FRAME = 100; // photos in one family's frame
const today = (tz, at = Date.now()) => new Date(at).toLocaleDateString('en-CA', { timeZone: tz });

/* ---------- Sessions ---------- */
const COOKIE = { phone: 'vela_phone', tv: 'vela_tv' }, LIFE = { phone: 90 * DAY, tv: 3650 * DAY };
const setCookie = (res, kind, t) => res.appendHeader('Set-Cookie', `${COOKIE[kind]}=${t}; Path=/; HttpOnly; SameSite=Strict; Max-Age=${t ? LIFE[kind] / 1000 | 0 : 0}${HOSTED ? '; Secure' : ''}`);
const newSession = async (t, res, account, kind, name) => { const k = token(), now = Date.now(); await t.run('INSERT INTO sessions(id,hash,account,kind,name,created,seen,expires) VALUES($1,$2,$3,$4,$5,$6,$6,$7)', uid(), sha(k), account, kind, name, now, now + LIFE[kind]); return () => setCookie(res, kind, k); };
const session = async (req, kind) => {
  const m = (req.headers.cookie || '').match(new RegExp('(?:^|; )' + COOKIE[kind] + '=([\\w-]{20,})')); if (!m) return null;
  const now = Date.now(), s = await db.one('SELECT s.*, a.rev, a.wv, h.v AS hv, h.checked AS hc FROM sessions s JOIN accounts a ON a.id=s.account LEFT JOIN havens h ON h.account=s.account WHERE s.hash=$1 AND s.kind=$2 AND s.expires>$3', sha(m[1]), kind, now);
  if (s && now - s.seen > 15e3) await db.run('UPDATE sessions SET seen=$1 WHERE id=$2', now, s.id);
  return s || null;
};
const isOpen = s => s.kind === 'phone' || s.unlocked > Date.now();

/* ---------- The family record ---------- */
// Screens ask "anything new?" every few seconds. The mark changes when the record does, or when a TV comes, goes or is added.
const tvs = (t, id) => t.all("SELECT id,name,seen>$2 AS on FROM sessions WHERE account=$1 AND kind='tv' AND expires>$3 ORDER BY created", id, Date.now() - 45e3, Date.now());
const mark = (rev, list, hv, wv) => rev + '.' + list.map(x => x.id.slice(0, 8) + (x.on ? 1 : 0)).join('.') + (hv ? '.h' + hv : '') + (wv ? '.w' + wv : '');
const news = async (t, id) => { const [a, h, list] = [await t.one('SELECT rev,wv FROM accounts WHERE id=$1', id), await t.one('SELECT v FROM havens WHERE account=$1', id), await tvs(t, id)]; return mark(a?.rev, list, h?.v, a?.wv); };
// "hold" makes other changes to the same family wait their turn until this one is saved.
const load = async (t, id, hold) => { const a = await t.one('SELECT * FROM accounts WHERE id=$1' + (hold ? ' FOR UPDATE' : ''), id); if (!a) throw new Fail(401, 'Sign in again.', 'auth'); a.doc = V.fix(a.doc); return a; };
const store = async (t, a, doc) => { a.doc = doc; a.rev++; await t.run('UPDATE accounts SET doc=$1, rev=$2 WHERE id=$3', JSON.stringify(doc), a.rev, a.id); };
const view = (a, s, list, hv, haven) => ({
  rev: a.rev, mark: mark(a.rev, list, hv, a.wv), wv: a.wv, haven, doc: a.doc, open: isOpen(s),
  acct: { plan: a.plan, tvs: list.map(t => ({ id: t.id, n: t.name, here: t.id === s.id, on: t.on })), ...(s.kind === 'phone' ? { email: a.email } : {}) }
});

async function addFrame(account, id, data, thumb) {
  return tx(async t => {
    const a = await load(t, account, true); if (a.doc.frame.includes(id)) return id; if (a.doc.frame.length >= FRAME) throw new Fail(403, `The frame holds up to ${FRAME} photos. Remove some first.`, 'limit');
    await t.run('INSERT INTO frames(account,id,data,thumb) VALUES($1,$2,$3,$4) ON CONFLICT(account,id) DO UPDATE SET data=$3, thumb=$4', a.id, id, data, thumb); a.doc.frame.push(id); await store(t, a, a.doc); return id;
  });
}

async function sync(s, body) {
  const groups = Array.isArray(body.groups) ? body.groups.slice(0, 100) : [];
  if (!groups.length) { const [a, list, h] = await Promise.all([load(db, s.account), tvs(db, s.account), Haven.view(db, s.account)]); if (a.doc.day === today(a.tz)) return { ...view(a, s, list, s.hv, h), results: [] }; }
  let tell = []; const out = await tx(async t => {
    const a = await load(t, s.account, true), results = [], done = [], open = isOpen(s), d = V.rollover(a.doc, today(a.tz));
    const ctx = { locked: !open, device: s.kind === 'tv' ? s.id : '', maxKids: PLANS[a.plan].kids, yesterday: new Date(Date.parse(d.day + 'T12:00:00Z') - DAY).toISOString().slice(0, 10) };
    const seen = new Set((await t.all('SELECT gid FROM applied WHERE session=$1 AND gid=ANY($2)', s.id, groups.map(g => str(g?.id, 40)))).map(x => x.gid));
    let doc = d;
    for (const g of groups) {
      const gid = str(g?.id, 40); if (!gid) { results.push({ id: '', ok: false, code: 'invalid', error: 'That change was not understood.' }); continue; }
      // A TV that lost its connection sends the same group again. It must count only once.
      if (seen.has(gid)) { results.push({ id: gid, ok: true }); continue; }
      try { doc = V.apply(doc, g.ops, ctx); seen.add(gid); done.push(gid); results.push({ id: gid, ok: true }); }
      catch (e) { if (!(e instanceof V.Refused)) throw e; results.push({ id: gid, ok: false, code: e.code, error: e.message }); }
    }
    if (done.length) await t.run('INSERT INTO applied(session,gid,at) SELECT $1, g, $3 FROM unnest($2::text[]) g', s.id, done, Date.now());
    const ids = d => [...V.adults(d).map(x => x[0]), ...d.kids.map(k => k.id)], who = ids(doc);
    if (ids(a.doc).some(i => !who.includes(i))) { await t.run('DELETE FROM photos WHERE account=$1 AND NOT who=ANY($2)', a.id, who); await Watch.forget(t, a.id, doc.kids.map(k => k.id)); }
    if (done.length) tell = Push.events(d, doc, s.kind === 'tv' ? s : null);
    if (doc !== a.doc) await store(t, a, doc);
    if (s.kind === 'tv' && open && done.length) await t.run('UPDATE sessions SET unlocked=$1 WHERE id=$2 AND unlocked>0', Date.now() + 15 * MIN, s.id);
    return { ...view(a, s, await tvs(t, a.id), s.hv, await Haven.view(t, a.id)), results };
  });
  await Push.send(s.account, tell, s.id); return out;
}

/* ---------- Requests ---------- */
const CODE = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
const need = (s, kind) => { if (!s || (kind && s.kind !== kind)) throw new Fail(401, 'Sign in again.', 'auth'); return s; };
const parent = s => { need(s); if (!isOpen(s)) throw new Fail(403, 'Enter the parent PIN again.', 'locked'); return s; };

const Push = require('./push.js')({ need, limit, load, db, tx, store, Fail, str, V, MIN, HOSTED, today });
const Haven = require('./haven.js')({ Push, need, parent, limit, load, store, db, tx, Fail, str, today, isOpen, V, MIN });

const Watch = require('./watch.js')({ Push, need, parent, limit, load, db, tx, Fail, str, uid, V, MIN, DAY });

const API = {
  ...Haven.api, ...Watch.api, ...Push.api,
  async signup({ body, res, ip }) {
    await limit('signup:' + ip, 20, 60 * MIN);
    if (SIGNUP === 'closed') throw new Fail(403, 'New accounts are not open yet.', 'invite');
    if (SIGNUP === 'invite' && !crypto.timingSafeEqual(Buffer.from(sha(str(body.invite, 100).trim())), Buffer.from(sha(INVITE)))) throw new Fail(403, 'That invite code is not right.', 'invite');
    const e = email(body.email), p = password(body.password), n = pin(body.pin), tz = zone(body.tz), [pw, ph] = await Promise.all([hash(p), hash(n)]), id = uid();
    let ok; try { ok = await tx(async t => { await t.run('INSERT INTO accounts(id,email,pw,pin,tz,plan,doc,created) VALUES($1,$2,$3,$4,$5,$6,$7,$8)', id, e, pw, ph, tz, 'Family', JSON.stringify(V.newDoc(today(tz))), Date.now()); return newSession(t, res, id, 'phone', 'Phone'); }); }
    catch (x) { if (x.code === '23505') throw new Fail(409, 'That email already has an account. Sign in instead.', 'email'); throw x; }
    ok(); return { ok: true };
  },
  async signin({ body, res, ip }) {
    const e = str(body.email, 254).trim().toLowerCase(); await limit('signin:' + ip, 50, 15 * MIN); await limit('signin:' + e, 10, 15 * MIN);
    const a = await db.one('SELECT id,pw FROM accounts WHERE email=$1', e), good = await matches(str(body.password, 200), a?.pw || await DUMMY);
    if (!a || !good) throw new Fail(401, 'That email and password do not match.', 'match');
    await db.run('DELETE FROM limits WHERE key=$1', lkey('signin:' + e)); (await newSession(db, res, a.id, 'phone', 'Phone'))(); return { ok: true };
  },
  async signout({ s, res }) { if (s?.kind === 'phone') await db.run('DELETE FROM sessions WHERE id=$1', s.id); setCookie(res, 'phone', ''); return { ok: true }; },
  async password({ s, body }) {
    need(s, 'phone'); await limit('pw:' + s.account, 10, 15 * MIN); const p = password(body.next), a = await load(db, s.account);
    if (!await matches(str(body.password, 200), a.pw)) throw new Fail(403, 'Your current password is not right.', 'match');
    const h = await hash(p); await tx(async t => { await t.run('UPDATE accounts SET pw=$1 WHERE id=$2', h, a.id); await t.run("DELETE FROM sessions WHERE account=$1 AND kind='phone' AND id<>$2", a.id, s.id); }); return { ok: true };
  },
  async 'account/delete'({ s, body, res }) {
    need(s, 'phone'); await limit('pw:' + s.account, 10, 15 * MIN); const a = await load(db, s.account);
    if (!await matches(str(body.password, 200), a.pw)) throw new Fail(403, 'Your password is not right.', 'match');
    await db.run('DELETE FROM accounts WHERE id=$1', a.id); setCookie(res, 'phone', ''); return { ok: true };
  },
  sync({ s, body }) { return sync(need(s), body); },
  async unlock({ s, body }) {
    need(s, 'tv'); const now = Date.now(), wait = t => { const m = Math.max(1, Math.ceil((t - now) / MIN)); throw new Fail(429, `Too many tries. Wait ${m} ${m === 1 ? 'minute' : 'minutes'}.`, 'slow'); };
    // Counted before checking, in one step, so many guesses sent at once cannot slip past the limit. A wait after every fifth: 1, 5, then 30 minutes.
    const a = await db.one(`UPDATE accounts SET pinbad=pinbad+1, pinuntil=CASE WHEN (pinbad+1)%5<>0 THEN 0 ELSE $2::bigint+CASE pinbad+1 WHEN 5 THEN 1 WHEN 10 THEN 5 ELSE 30 END*60000 END WHERE id=$1 AND pinuntil<=$2 RETURNING pin,pinuntil`, s.account, now);
    if (!a) wait((await load(db, s.account)).pinuntil);
    if (!await matches(str(body.pin, 4), a.pin)) { if (a.pinuntil) wait(a.pinuntil); throw new Fail(403, 'That PIN is not right.', 'match'); }
    await tx(async t => { await t.run('UPDATE accounts SET pinbad=0, pinuntil=0 WHERE id=$1', s.account); await t.run('UPDATE sessions SET unlocked=$1 WHERE id=$2', Date.now() + 15 * MIN, s.id); }); return { ok: true };
  },
  async lock({ s }) { need(s, 'tv'); await db.run('UPDATE sessions SET unlocked=0 WHERE id=$1', s.id); return { ok: true }; },
  async pin({ s, body }) {
    parent(s); const h = await hash(pin(body.pin));
    await tx(async t => { await t.run('UPDATE accounts SET pin=$1, pinbad=0, pinuntil=0 WHERE id=$2', h, s.account); await t.run("UPDATE sessions SET unlocked=0 WHERE account=$1 AND kind='tv' AND id<>$2", s.account, s.id); }); return { ok: true };
  },
  /* A profile photo, or '' to remove it. The page sends a small square JPEG. The record holds only its id, which changes with every photo. */
  async photo({ s, body }) {
    parent(s); await limit('photo:' + s.account, 40, 60 * MIN); const who = str(body.who, 24), data = str(body.data, 280e3), b = jpeg(data, 2e5);
    if (body.data !== '' && !b) throw new Fail(400, 'That photo could not be used. Try another one.', 'photo');
    return tx(async t => {
      const a = await load(t, s.account, true), p = V.adult(a.doc, who) || a.doc.kids.find(k => k.id === who); if (!p) throw new Fail(404, 'That profile was removed on another device.', 'conflict');
      if (b) { p.pic = uid(); await t.run('INSERT INTO photos(account,who,id,data) VALUES($1,$2,$3,$4) ON CONFLICT(account,who) DO UPDATE SET id=$3, data=$4', a.id, who, p.pic, b); } else { delete p.pic; await t.run('DELETE FROM photos WHERE account=$1 AND who=$2', a.id, who); }
      await store(t, a, a.doc); return { ok: true };
    });
  },
  /* ---------- The photo frame. A photo is stored once, with a small copy for the phone's list. ---------- */
  async 'frame/add'({ s, body }) {
    parent(s); await limit('frame:' + s.account, 400, 60 * MIN); const b = jpeg(body.data, 9e5), small = jpeg(body.thumb, 6e4); if (!b || !small) throw new Fail(400, 'That photo could not be used. Try another one.', 'photo');
    return { ok: true, id: await addFrame(s.account, uid(), b, small) };
  },
  async 'frame/remove'({ s, body }) {
    parent(s); const ids = (Array.isArray(body.ids) ? body.ids : []).filter(x => str(x, 40)).slice(0, FRAME);
    return tx(async t => { const a = await load(t, s.account, true); await t.run('DELETE FROM frames WHERE account=$1 AND id=ANY($2)', a.id, ids); a.doc.frame = a.doc.frame.filter(x => !ids.includes(x)); await store(t, a, a.doc); return { ok: true }; });
  },
  async 'tv/rename'({ s, body }) {
    parent(s); const name = str(body.name, 200).replace(/[\u0000-\u001f\u007f]/g, '').trim().slice(0, 24); if (!name) throw new Fail(400, 'Type a name for the TV.', 'name');
    return tx(async t => { const a = await load(t, s.account, true); if (!await t.run("UPDATE sessions SET name=$1 WHERE id=$2 AND account=$3 AND kind='tv'", name, str(body.id, 40), a.id)) throw new Fail(404, 'That TV is no longer linked.', 'conflict'); await store(t, a, a.doc); return { ok: true }; });
  },
  ...require('./google.js')({ need, parent, limit, load, db, Fail, str, uid, sha, token, isJpeg, addFrame: (...x) => addFrame(...x), FRAME, MIN }),
  async 'pair/start'({ ip }) {
    await limit('pair:' + ip, 30, 10 * MIN); const secret = token(), code = Array.from({ length: 6 }, () => CODE[crypto.randomInt(CODE.length)]).join('');
    await db.run('INSERT INTO pairings(secret,code,expires) VALUES($1,$2,$3)', sha(secret), sha(code), Date.now() + 10 * MIN); return { code, secret };
  },
  async 'pair/claim'({ s, body }) {
    need(s, 'phone'); await limit('claim:' + s.account, 10, 10 * MIN);
    const code = str(body.code, 12).toUpperCase().replace(/[^A-Z0-9]/g, ''), name = str(body.name, 200).trim().slice(0, 24) || 'TV';
    return tx(async t => {
      const a = await load(t, s.account, true), max = PLANS[a.plan].tvs; if ((await tvs(t, a.id)).length >= max) throw new Fail(403, `Your plan covers ${max} TVs. Remove one first.`, 'limit');
      if (!await t.run('UPDATE pairings SET account=$1, name=$2 WHERE code=$3 AND account IS NULL AND expires>$4', a.id, name, sha(code), Date.now())) throw new Fail(404, 'That code was not found. Check the TV for the current one.', 'code');
      return { ok: true };
    });
  },
  async 'pair/poll'({ body, res }) {
    const h = sha(str(body.secret, 100)), p = await db.one('SELECT account FROM pairings WHERE secret=$1 AND expires>$2', h, Date.now()); if (!p) return { gone: true }; if (!p.account) return { waiting: true };
    const ok = await tx(async t => { const a = await load(t, p.account, true), got = await t.one('DELETE FROM pairings WHERE secret=$1 RETURNING name', h); if (!got) return; if ((await tvs(t, a.id)).length >= PLANS[a.plan].tvs) throw new Fail(403, 'This plan has no room for another TV.', 'limit'); return newSession(t, res, a.id, 'tv', got.name); });
    if (!ok) return { gone: true }; ok(); return { paired: true };
  },
  async 'tv/remove'({ s, body, res }) {
    parent(s); const id = str(body.id, 40);
    const gone = await tx(async t => { const a = await load(t, s.account, true); if (!await t.run("DELETE FROM sessions WHERE id=$1 AND account=$2 AND kind='tv'", id, a.id)) return 0; if (a.doc.tvapps[id]) { delete a.doc.tvapps[id]; await store(t, a, a.doc); } return 1; });
    if (gone && id === s.id) setCookie(res, 'tv', ''); return { ok: true };
  }
};

/* ---------- Pages and files ---------- */
const TYPES = { '.png': 'image/png', '.webmanifest': 'application/manifest+json', '.bin': 'application/octet-stream', '.mp4': 'video/mp4', '.json': 'application/json', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.js': 'text/javascript; charset=utf-8' };
// On Vercel these files are served straight from its network, before a request gets here.
const FILES = new Map([['/app/shared.js', 'app/shared.js'], ['/app/live.js', 'app/live.js'], ['/app/art.js', 'app/art.js'], ['/app/frame.js', 'app/frame.js'], ['/app/games.js', 'app/games.js'], ['/app/words.js', 'app/words.js'], ['/app/lessons.js', 'app/lessons.js'], ['/app/making.js', 'app/making.js'], ['/app/tales.js', 'app/tales.js'], ['/app/stories.js', 'app/stories.js'], ...(HOSTED || !fs.existsSync(path.join(ROOT, 'film')) ? [] : fs.readdirSync(path.join(ROOT, 'film'))).filter(f => /^[a-z]+\.mp4$/.test(f)).map(f => ['/film/' + f, 'film/' + f]), ...(fs.existsSync(path.join(ROOT, 'voice')) ? fs.readdirSync(path.join(ROOT, 'voice')) : []).filter(f => /^[a-z0-9-]+\.(bin|json)$/.test(f)).map(f => ['/voice/' + f, 'voice/' + f]), ['/sw.js', 'app/sw.js'], ...['icon-180.png', 'icon-192.png', 'icon-512.png', 'badge.png', 'vela.webmanifest'].map(f => ['/app/' + f, 'app/' + f]), ...(HOSTED ? [] : fs.readdirSync(path.join(ROOT, 'img'))).filter(f => /\.(jpg|webp)$/.test(f)).map(f => ['/img/' + f, 'img/' + f])]);
// What makes the website an app a phone can install. Not for TVs.
const HEAD = `<title>Vela</title>
<link rel="manifest" href="/app/vela.webmanifest"><link rel="icon" type="image/png" href="/app/icon-192.png"><link rel="apple-touch-icon" href="/app/icon-180.png">
<meta name="theme-color" content="#0b0c10"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Vela"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="description" content="Screen time, shows and rewards for the family TV.">`;
function page(res, mode) {
  const nonce = crypto.randomBytes(16).toString('base64');
  const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8').replace(/<script>/g, () => `<script nonce="${nonce}">`)
    .replace(/<script nonce/, () => `<script nonce="${nonce}">window.VELA=${JSON.stringify({ mode, invite: SIGNUP === 'invite', google: !!process.env.GOOGLE_CLIENT_ID && !!process.env.GOOGLE_CLIENT_SECRET, haven: Haven.on })}</script><script src="/app/shared.js"></script><script src="/app/live.js"></script>\n<script nonce`);
  const phone = mode === 'phone', body = phone ? html.replace(/<title>[^<]*<\/title>\s*<meta name="claude:search"[^>]*>/, HEAD).replace('content="width=device-width,initial-scale=1"', 'content="width=device-width,initial-scale=1,viewport-fit=cover"') : html;
  res.writeHead(200, {
    'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store',
    'Content-Security-Policy': `default-src 'none'; script-src 'self' 'nonce-${nonce}'; style-src 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data: blob:; media-src 'self' blob:; connect-src 'self';${phone ? " manifest-src 'self'; worker-src 'self';" : ''} base-uri 'none'; form-action 'none'; frame-ancestors 'none'`
  }); res.end(body);
}
const read = (req, max) => new Promise((ok, no) => { let n = 0; const b = []; req.on('data', d => { if ((n += d.length) > max) { no(new Fail(413, 'That is too large.')); req.destroy(); } else b.push(d); }).on('end', () => { try { const v = JSON.parse(Buffer.concat(b).toString() || '{}'); ok(v && typeof v === 'object' ? v : {}); } catch { no(new Fail(400, 'That request was not understood.')); } }).on('error', no); });

async function handle(req, res) {
  res.setHeader('X-Content-Type-Options', 'nosniff'); res.setHeader('Referrer-Policy', 'no-referrer');
  if (HOSTED) res.setHeader('Strict-Transport-Security', 'max-age=31536000');
  try {
    const url = new URL(req.url, 'http://x'), p = url.pathname, json = out => { res.writeHead(200, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }); res.end(JSON.stringify(out)); };
    if (req.method === 'GET' || req.method === 'HEAD') {
      if (p === '/') return page(res, 'phone');
      if (p === '/tv') return page(res, 'tv');
      if (p === '/api/changes') { const s = need(await session(req, url.searchParams.get('as') === 'tv' ? 'tv' : 'phone')); if (await Haven.refresh(s, url.searchParams.has('b'))) return json({ mark: await news(db, s.account) }); return json({ mark: mark(s.rev, await tvs(db, s.account), s.hv, s.wv) }); }
      if (p === '/api/photo') { // only for this family's own devices
        const s = need(await session(req, url.searchParams.get('as') === 'tv' ? 'tv' : 'phone')), id = str(url.searchParams.get('id'), 40), x = await db.one(`SELECT data FROM photos WHERE account=$1 AND id=$2 UNION ALL SELECT ${url.searchParams.has('s') ? 'thumb' : 'data'} FROM frames WHERE account=$1 AND id=$2`, s.account, id); if (!x) throw new Fail(404, 'Not found.');
        res.writeHead(200, { 'Content-Type': 'image/jpeg', 'Content-Security-Policy': "default-src 'none'", 'Cache-Control': 'private, max-age=31536000, immutable' }); return res.end(x.data);
      }
      /* A work from the museum's open collection, see app/art.js. The same for everyone, so it may be kept by networks on the way. Only works on
         our list, so this cannot be used to fetch anything else. Online, Vercel makes a copy of the right size; "raw" is the museum's own. */
      if (p === '/api/art') {
        const id = str(url.searchParams.get('id'), 24), small = url.searchParams.has('s'), keep = 'public, max-age=2592000, s-maxage=31536000'; if (!ART.has(id)) throw new Fail(404, 'Not found.');
        const from = k => `https://openaccess-cdn.clevelandart.org/${id}/${id}_${k}.jpg`;
        if (HOSTED && !url.searchParams.has('raw')) { res.writeHead(302, { Location: `/_vercel/image?url=${encodeURIComponent(from(small ? 'web' : 'print'))}&w=${small ? 384 : 1920}&q=80`, 'Cache-Control': keep }); return res.end(); }
        const r = await fetch(from('web'), { signal: AbortSignal.timeout(15e3), redirect: 'error' }).catch(() => null), b = r?.ok ? Buffer.from(await r.arrayBuffer()) : null;
        if (!b || !isJpeg(b, 4e6)) throw new Fail(502, 'That picture could not be fetched.');
        res.writeHead(200, { 'Content-Type': 'image/jpeg', 'Content-Security-Policy': "default-src 'none'", 'Cache-Control': keep }); return res.end(b);
      }
      if (p === '/api/health') { await db.one('SELECT 1'); return json({ ok: true }); }
      const f = FILES.get(p); if (!f) throw new Fail(404, 'Not found.');
      const ext = path.extname(f);
      if (ext === '.mp4') { // a player asks for a film in parts, so that it can move about in it
        const file = path.join(ROOT, f), n = fs.statSync(file).size, m = /^bytes=(\d*)-(\d*)$/.exec(req.headers.range || ''), from = m && m[1] ? +m[1] : m && m[2] ? Math.max(0, n - m[2]) : 0, to = m && m[1] && m[2] ? Math.min(n - 1, +m[2]) : n - 1;
        if (m && (from > to || from >= n)) { res.writeHead(416, { 'Content-Range': `bytes */${n}` }); return res.end(); }
        res.writeHead(m ? 206 : 200, { 'Content-Type': 'video/mp4', 'Accept-Ranges': 'bytes', 'Content-Length': to - from + 1, 'Cache-Control': 'public, max-age=86400', ...(m && { 'Content-Range': `bytes ${from}-${to}/${n}` }) });
        if (req.method === 'HEAD') return res.end(); const part = fs.createReadStream(file, { start: from, end: to }); res.on('close', () => part.destroy()); return part.pipe(res);
      }
      res.writeHead(200, { 'Content-Type': TYPES[ext], 'Cache-Control': ext === '.jpg' ? 'public, max-age=86400' : 'no-cache' }); return fs.createReadStream(path.join(ROOT, f)).pipe(res);
    }
    const name = p.startsWith('/api/') ? p.slice(5) : ''; if (req.method !== 'POST' || !Object.hasOwn(API, name)) throw new Fail(404, 'Not found.');
    // Only this site's own pages may change anything.
    if (req.headers.origin !== (HOSTED ? 'https://' : 'http://') + req.headers.host || !(req.headers['content-type'] || '').startsWith('application/json')) throw new Fail(403, 'Not allowed.', 'origin');
    // Vercel always replaces x-forwarded-for with the visitor's real address. Elsewhere anyone could make it up, so it is ignored.
    const ip = HOSTED ? String(req.headers['x-forwarded-for'] || '').split(',')[0].trim() : req.socket.remoteAddress;
    const body = await read(req, name === 'frame/add' ? 14e5 : 5e5), s = await session(req, req.headers['x-vela'] === 'tv' ? 'tv' : 'phone');
    json(await API[name]({ body, res, ip, s, site: req.headers.origin }));
  } catch (e) {
    if (!(e instanceof Fail)) console.error(req.method, req.url.split('?')[0], e);
    if (res.headersSent) return res.end();
    res.writeHead(e.status || 500, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }); res.end(JSON.stringify({ error: e instanceof Fail ? e.message : 'Something went wrong. Try again.', code: e.code && e instanceof Fail ? e.code : '' }));
  }
}

async function start() {
  await setup(); const server = http.createServer(handle), stop = () => { server.close(() => close()); server.closeAllConnections(); };
  await new Promise(ok => server.listen(+(process.env.PORT || 8770), process.env.HOST || '127.0.0.1', ok)); const at = `http://localhost:${server.address().port}/`;
  console.log(`Vela is running.\n  Parent: ${at}\n  TV:     ${at}tv`); return stop;
}
module.exports = { handle, start };
if (require.main === module) start();
