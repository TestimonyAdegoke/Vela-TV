// Run with: npm test     Starts a throwaway Postgres in a temporary folder; every account is made up.
const { test, before, after } = require('node:test'), assert = require('node:assert/strict'), { spawn } = require('node:child_process'), fs = require('node:fs'), os = require('node:os'), path = require('node:path'), crypto = require('node:crypto');
const V = require('../app/shared.js'), { startDb } = require('./local-db.js');
const free = () => new Promise(ok => { const s = require('node:net').createServer().listen(0, '127.0.0.1', () => { const { port } = s.address(); s.close(() => ok(port)); }); });
const launch = async (env = {}) => {
  const PORT = await free(), p = spawn(process.execPath, [path.join(__dirname, 'server.js')], { env: { ...process.env, VERCEL: '', VELA_INVITE: '', VELA_SIGNUP: '', DATABASE_URL: pg.url, PORT, HOST: '127.0.0.1', ...env } }); let log = '';
  p.stderr.on('data', d => { log += d; process.stderr.write(d); }); await new Promise((ok, no) => { p.stdout.once('data', ok); p.once('exit', () => no(new Error(log))); }); return { url: `http://127.0.0.1:${PORT}`, port: PORT, stop: () => p.kill() };
};
let pg, dir, one, two, URL_;
/* Stands in for the company that carries notifications to a phone. A phone here unlocks what it gets the way a browser does. */
const carrier = { got: [], dead: new Set(), async start() { this.srv = require('node:http').createServer((q, r) => { const b = []; q.on('data', d => b.push(d)).on('end', () => { const id = q.url.slice(1); if (!this.dead.has(id)) this.got.push({ id, h: q.headers, b: Buffer.concat(b) }); r.writeHead(this.dead.has(id) ? 410 : 201); r.end(); }); }); const port = await free(); await new Promise(ok => this.srv.listen(port, '127.0.0.1', ok)); this.url = `http://127.0.0.1:${port}`; }, stop() { this.srv?.close(); } };
const pocket = () => { const e = crypto.createECDH('prime256v1'), pub = e.generateKeys(), auth = crypto.randomBytes(16), id = crypto.randomBytes(8).toString('hex'); return { id, sub: { endpoint: `${carrier.url}/${id}`, p256dh: pub.toString('base64url'), auth: auth.toString('base64url') },
  read: () => carrier.got.filter(x => x.id === id).map(({ b }) => { const salt = b.subarray(0, 16), from = b.subarray(21, 86), hk = (k, s, i, n) => Buffer.from(crypto.hkdfSync('sha256', k, s, i, n)), ikm = hk(e.computeSecret(from), auth, Buffer.concat([Buffer.from('WebPush: info\0'), pub, from]), 32), d = crypto.createDecipheriv('aes-128-gcm', hk(ikm, salt, 'Content-Encoding: aes128gcm\0', 16), hk(ikm, salt, 'Content-Encoding: nonce\0', 12)); d.setAuthTag(b.subarray(-16)); const t = Buffer.concat([d.update(b.subarray(86, -16)), d.final()]); assert.equal(t.at(-1), 2); return JSON.parse(t.subarray(0, -1)); }) }; };
before(async () => { dir = fs.mkdtempSync(path.join(os.tmpdir(), 'vela-test-')); pg = startDb(dir, await free()); await carrier.start(); one = await launch({ VELA_PUSH_TEST: carrier.url }); two = await launch({ VELA_PUSH_TEST: carrier.url }); URL_ = one.url; });
after(() => { carrier.stop(); one?.stop(); two?.stop(); pg?.stop(); fs.rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); });

const rnd = () => crypto.randomBytes(8).toString('hex'), PIN = '7391';
class Device {
  constructor(kind, url = URL_) { this.kind = kind; this.jar = {}; this.url = url; }
  async post(name, body = {}, headers = {}) {
    const r = await fetch(`${this.url}/api/${name}`, { method: 'POST', headers: { 'Content-Type': 'application/json', Origin: this.url, 'X-Vela': this.kind, Cookie: Object.entries(this.jar).map(e => e.join('=')).join('; '), ...headers }, body: typeof body === 'string' ? body : JSON.stringify(body) });
    for (const c of r.headers.getSetCookie()) { const [, k, v] = c.match(/^(\w+)=([^;]*)/); this.flags = c; if (v) this.jar[k] = v; else delete this.jar[k]; }
    return { status: r.status, ...(await r.json()) };
  }
  async mark() { const r = await fetch(`${this.url}/api/changes?as=${this.kind}`, { headers: { Cookie: `vela_${this.kind}=${this.jar['vela_' + this.kind]}` } }); return r.ok ? (await r.json()).mark : r.status; }
  state() { return this.post('sync', { groups: [] }); }
  async do(...ops) { const r = await this.post('sync', { groups: [{ id: rnd(), ops }] }); return { ...r, res: r.results?.[0] }; }
}
const family = async () => { const phone = new Device('phone'), who = { email: rnd() + '@example.test', password: rnd() + rnd() }; assert.equal((await phone.post('signup', { ...who, pin: PIN, tz: 'Africa/Lagos' })).status, 200); return { phone, who }; };
const link = async (phone, name) => { const tv = new Device('tv'), { code, secret } = await tv.post('pair/start'); assert.deepEqual((await tv.post('pair/poll', { secret })).waiting, true); const c = await phone.post('pair/claim', { code: code.toLowerCase(), name }); if (c.status !== 200) return c; assert.equal((await tv.post('pair/poll', { secret })).paired, true); assert.equal((await tv.post('pair/poll', { secret })).gone, true, 'a code works once'); return tv; };
const KID = { id: 'kid1', n: 'Ada', a: 1, max: 7, wk: 60, we: 60, bed: 20, look: V.mkLook('orbit') };
const home = async () => { const f = await family(); await f.phone.do(['kidadd', KID], ['task', 'kid1', { id: 't1', t: 'Homework', m: 20 }]); f.a = await link(f.phone, 'Living room'); f.b = await link(f.phone, 'Bedroom'); return f; };
const kid = s => s.doc.kids[0];

test('a change on the phone reaches both TVs, even through another copy of the server', async () => {
  const { phone, a, b } = await home(); b.url = two.url; const was = [(await a.state()).mark, (await b.state()).mark]; assert.equal(await a.mark(), was[0]); assert.equal(await b.mark(), was[1]);
  await phone.do(['set', 'kid1', 'wk', 90]); assert.notEqual(await a.mark(), was[0]); assert.notEqual(await b.mark(), was[1]);
  for (const tv of [a, b]) assert.equal(kid(await tv.state()).wk, 90); assert.equal(await b.mark(), (await b.state()).mark, 'quiet again once fetched');
  const s = await phone.state(); assert.equal(s.acct.tvs.find(t => t.n === 'Living room').on, true); await phone.post('tv/remove', { id: s.acct.tvs[0].id }); assert.equal(await a.mark(), 401, 'a removed TV is told');
});
test('many changes at once through two copies are all kept', async () => {
  const { phone, a, b } = await home(), day = (await a.state()).doc.day; b.url = two.url;
  const r = await Promise.all(Array.from({ length: 24 }, (_, i) => [a, b, phone][i % 3].do(i % 3 === 2 ? ['bonus', 'kid1', 1] : ['used', 'kid1', 5, day]))); assert.ok(r.every(x => x.res.ok));
  const k = kid(await a.state()); assert.deepEqual([k.used, k.bonus], [80, 8]);
});
test('screen time from two TVs adds up, and a repeated message counts once', async () => {
  const { a, b } = await home(), day = (await a.state()).doc.day, g = { id: rnd(), ops: [['used', 'kid1', 60, day]] };
  await Promise.all([a.post('sync', { groups: [g] }), b.do(['used', 'kid1', 30, day])]); await a.post('sync', { groups: [g] });
  assert.equal(kid(await a.state()).used, 90);
  await a.do(['used', 'kid1', 600, V.next(V.next(day))]); assert.equal(kid(await a.state()).used, 90, 'time for another day is not added to today');
});
test('a profile photo reaches every device of the family, and nobody else', async () => {
  const { phone, a, b } = await home(), jpg = 'data:image/jpeg;base64,' + Buffer.concat([Buffer.from([255, 216, 255, 224]), Buffer.alloc(600, 7), Buffer.from([255, 217])]).toString('base64');
  const get = (d, id) => fetch(`${d.url}/api/photo?as=${d.kind}&id=${id}`, { headers: { Cookie: `vela_${d.kind}=${d.jar['vela_' + d.kind]}` } });
  assert.equal((await a.post('photo', { who: 'kid1', data: jpg })).status, 403, 'a locked TV cannot change it'); const was = await a.mark(); assert.equal((await phone.post('photo', { who: 'kid1', data: jpg })).status, 200); assert.notEqual(await a.mark(), was);
  const id = kid(await a.state()).pic; for (const d of [phone, a, b]) { const r = await get(d, id); assert.equal(r.status, 200); assert.equal(r.headers.get('content-type'), 'image/jpeg'); assert.equal((await r.arrayBuffer()).byteLength, 606); }
  const other = await family(); assert.equal((await get(other.phone, id)).status, 404); assert.equal((await fetch(`${phone.url}/api/photo?as=phone&id=${id}`)).status, 401);
  for (const data of ['data:image/svg+xml;base64,PHN2Zz4=', 'data:image/jpeg;base64,PHN2Zz4=', 'x', null, jpg.replace(/^(.{40})/, '$1!')]) assert.equal((await phone.post('photo', { who: 'kid1', data })).status, 400);
  assert.equal((await phone.post('photo', { who: 'nobody', data: jpg })).status, 404); await phone.post('photo', { who: 'adult', data: jpg }); const s = await phone.state(), mine = s.doc.adult.pic; assert.ok(mine);
  await phone.do(['set', 'kid1', 'a', 3]); assert.equal(kid(await a.state()).pic, id, 'other changes leave the photo alone');
  await phone.do(['kiddel', 'kid1']); assert.equal((await get(phone, id)).status, 404, 'removed with the profile'); assert.equal((await get(phone, mine)).status, 200); await phone.post('photo', { who: 'adult', data: '' }); assert.equal((await get(phone, mine)).status, 404); assert.equal((await phone.state()).doc.adult.pic, undefined);
});
test('a reward approved on two devices is given once', async () => {
  const { phone, a } = await home(); assert.ok((await a.do(['state', 'kid1', 't1', 'todo', 'wait'])).res.ok); await a.post('unlock', { pin: PIN });
  const give = [['bonus', 'kid1', 20], ['state', 'kid1', 't1', 'wait', 'done']], r = await Promise.all([phone.do(...give), a.do(...give)]);
  assert.deepEqual(r.map(x => x.res.ok).sort(), [false, true]); assert.equal(kid(await phone.state()).bonus, 20);
});
test('without the PIN a TV cannot loosen anything', async () => {
  const { phone, a } = await home(), before = JSON.stringify((await phone.state()).doc);
  for (const op of [['bonus', 'kid1', 60], ['set', 'kid1', 'wk', 480], ['set', 'kid1', 'paused', false], ['set', 'kid1', 'max', 16], ['add', 'kid1', 'ok', 'noon'], ['kiddel', 'kid1'], ['taskdel', 'kid1', 't1'], ['state', 'kid1', 't1', 'todo', 'done'], ['req', { id: 'r', k: 'kid1', t: 'time', v: 120 }], ['add', 'kid1', 'apps', 'com.netflix.ninja'], ['used', 'kid1', -500, 'x']]) assert.equal((await a.do(op)).res.ok, false, op.join());
  assert.equal(JSON.stringify((await phone.state()).doc), before);
  for (const [n, b] of [['pin', { pin: '1111' }], ['tv/remove', { id: 'x' }]]) assert.equal((await a.post(n, b)).status, 403);
  assert.equal((await a.post('password', { password: 'x', next: 'long enough one' })).status, 401); assert.equal((await a.post('pair/claim', { code: 'AAAAAA' })).status, 401);
  assert.equal((await a.state()).acct.email, undefined, 'a TV never receives the email'); assert.ok(!JSON.stringify(await a.state()).includes(PIN));
  assert.ok((await a.do(['req', { id: 'r1', k: 'kid1', t: 'time', v: 15 }])).res.ok, 'asking is always allowed');
  // Frame styles, art and favourites: chosen by a parent, seen on the TV. Here, because each new family counts towards the pairing limit.
  assert.equal((await a.state()).doc.home.show, 'Photos');
  assert.ok((await phone.do(['home', 'show', 'Both'], ['home', 'art', 'sea,fav'], ['home', 'style', 'Mat'], ['home', 'frame', 'Gold'], ['pick', '1947.209', 1], ['pick', '1930.189', 1])).res.ok);
  const e = (await a.state()).doc; assert.deepEqual([e.home.show, e.home.art, e.home.style, e.home.frame, e.home.mat, e.picks], ['Both', 'sea,fav', 'Mat', 'Gold', 'Ivory', ['1947.209', '1930.189']]);
  assert.ok((await phone.do(['pick', '1947.209', 0], ['home', 'art', ''])).res.ok); assert.deepEqual((await a.state()).doc.picks, ['1930.189']);
  for (const op of [['pick', '1947.209', 1], ['home', 'art', 'sea'], ['home', 'show', 'Art']]) assert.equal((await a.do(op)).res.ok, false, 'a locked TV cannot');
  assert.ok((await phone.do(['home', 'style', 'Salon'], ['home', 'trans', 'Curtain'], ['home', 'pace', 'Calm'], ['home', 'motion', 'Drift'], ['home', 'frame', 'Florentine'])).res.ok); const g = (await a.state()).doc.home; assert.deepEqual([g.style, g.trans, g.pace, g.motion, g.frame], ['Salon', 'Curtain', 'Calm', 'Drift', 'Florentine']);
  for (const op of [['home', 'trans', 'Spin'], ['home', 'motion', ''], ['home', 'pace', 3], ['home', 'style', 'toString'], ['pick', '../x', 1], ['pick', 5, 1], ['home', 'art', 'a,,b'], ['home', 'art', 'x'.repeat(300)], ['home', 'show', 'All'], ['home', 'frame', '#fff;x']]) assert.equal((await phone.do(op)).res.ok, false, op.join());
});
test('the PIN opens parent settings, and locking closes them', async () => {
  const { a } = await home(); assert.equal((await a.post('unlock', { pin: PIN })).status, 200); assert.ok((await a.do(['bonus', 'kid1', 15])).res.ok);
  await a.post('lock'); assert.equal((await a.do(['bonus', 'kid1', 15])).res.code, 'locked');
});
test('PIN guessing is stopped, even many at once', async () => {
  const { a } = await home(), r = await Promise.all(Array.from({ length: 20 }, (_, i) => a.post('unlock', { pin: String(1000 + i) })));
  assert.ok(r.filter(x => x.status === 403).length <= 4); assert.equal((await a.post('unlock', { pin: PIN })).status, 429, 'the right PIN waits too');
});
test('only works on our own list can be fetched', async () => {
  for (const id of ['', 'nope', '1947.209/../x', '..%2F..', 'https://example.com']) assert.equal((await fetch(`${URL_}/api/art?id=${id}`)).status, 404, id);
});
test('password guessing is stopped', async () => {
  const { who } = await family(), d = new Device('phone'); for (let i = 0; i < 10; i++) assert.equal((await d.post('signin', { email: who.email, password: 'wrong' + i })).status, 401);
  assert.equal((await d.post('signin', who)).status, 429);
});
test('families cannot see or touch each other', async () => {
  const x = await home(), y = await home(), id = (await x.phone.state()).acct.tvs[0].id; await y.phone.post('tv/remove', { id }); assert.equal((await x.phone.state()).acct.tvs.length, 2);
  await y.phone.do(['set', 'kid1', 'n', 'Eve']); assert.equal(kid(await x.phone.state()).n, 'Ada');
  assert.equal((await new Device('phone').state()).status, 401); const t = new Device('phone'); t.jar.vela_phone = x.a.jar.vela_tv; assert.equal((await t.state()).status, 401, 'a TV sign-in is not a phone sign-in');
});
test('removing a TV cuts it off, and the plan limit holds', async () => {
  const { phone, a } = await home(); assert.ok(await link(phone, 'Third') instanceof Device); assert.equal((await link(phone, 'Fourth')).code, 'limit');
  const id = (await phone.state()).acct.tvs.find(t => t.n === 'Living room').id; await phone.post('tv/remove', { id }); assert.equal((await a.state()).status, 401);
  for (let i = 2; i <= 5; i++) assert.ok((await phone.do(['kidadd', { ...KID, id: 'kid' + i }])).res.ok); assert.equal((await phone.do(['kidadd', { ...KID, id: 'kid6' }])).res.code, 'limit');
});
test('requests from other sites are refused, and cookies are protected', async () => {
  const { phone } = await family(); assert.match(phone.flags, /HttpOnly; SameSite=Strict/);
  assert.equal((await phone.post('sync', {}, { Origin: 'https://evil.example' })).status, 403); assert.equal((await phone.post('sync', '{}', { 'Content-Type': 'text/plain' })).status, 403);
});
test('damaged or hostile changes leave the record untouched', async () => {
  const { phone } = await home(), before = JSON.stringify((await phone.state()).doc);
  for (const op of [null, [], ['set', 'kid1', '__proto__', {}], ['set', 'kid1', 'constructor', 1], ['set', 'kid1', 'wk', 1e9], ['set', 'kid1', 'wk', '60'], ['set', 'kid1', 'n', 'x'.repeat(50)], ['set', 'nobody', 'n', 'A'], ['look', 'kid1', { k: '"><img>' }], ['prog', '__proto__', 'a', 1], ['add', 'kid1', 'ok', '<script>'], ['nonsense']]) assert.equal((await phone.do(op)).res.ok, false, JSON.stringify(op));
  assert.equal((await phone.do(['bonus', 'kid1', 60], ['nonsense'])).res.ok, false, 'all or nothing'); assert.equal(JSON.stringify((await phone.state()).doc), before);
  assert.equal((await phone.post('sync', 'x'.repeat(10))).status, 400); for (const p of ['/server/data/vela.db', '/server/server.js', '/img/../server/server.js', '/%2e%2e/server/server.js']) assert.equal((await fetch(URL_ + p)).status, 404);
});
test('changing the password signs out other phones; deleting removes everything', async () => {
  const { phone, who, a } = await home(), other = new Device('phone'); await other.post('signin', who); const next = rnd() + rnd();
  assert.equal((await phone.post('password', { password: 'nope', next })).status, 403); assert.equal((await phone.post('password', { password: who.password, next })).status, 200);
  assert.equal((await other.state()).status, 401); assert.equal((await phone.state()).status, 200);
  assert.equal((await phone.post('account/delete', { password: next })).status, 200); assert.equal((await a.state()).status, 401); assert.equal((await other.post('signin', { email: who.email, password: next })).status, 401);
});
test('a TV lists its apps; a parent allows one for a child', async () => {
  const { phone, a } = await home(); assert.ok((await a.do(['device', { apps: [{ p: 'com.netflix.ninja', n: 'Netflix' }], guard: true }])).res.ok);
  let s = await phone.state(); const id = s.acct.tvs.find(t => t.n === 'Living room').id; assert.deepEqual(s.doc.tvapps[id], { apps: [{ p: 'com.netflix.ninja', n: 'Netflix' }], guard: true });
  assert.ok((await a.do(['req', { id: 'r9', k: 'kid1', t: 'app', v: 'com.netflix.ninja' }])).res.ok);
  assert.ok((await phone.do(['add', 'kid1', 'apps', 'com.netflix.ninja'], ['reqdel', 'r9'])).res.ok); assert.deepEqual(kid(await a.state()).apps, ['com.netflix.ninja']);
  assert.equal((await phone.do(['add', 'kid1', 'apps', '"><img src=x>'])).res.ok, false); assert.equal((await a.do(['device', { apps: [{ p: '../x', n: 'x' }] }])).res.ok, false);
  await phone.post('tv/remove', { id }); s = await phone.state(); assert.equal(s.doc.tvapps[id], undefined);
});
test('a new day resets time and keeps history', () => {
  let d = V.apply(V.newDoc('2026-12-23'), [['kidadd', KID], ['task', 'kid1', { id: 't1', t: 'Tidy', m: 10 }], ['state', 'kid1', 't1', 'todo', 'done'], ['used', 'kid1', 1800, '2026-12-23'], ['bonus', 'kid1', 15]]);
  d = V.rollover(d, '2026-12-25'); const k = d.kids[0]; assert.deepEqual([k.used, k.bonus, k.tasks[0].s, k.hist.slice(-2), d.day], [0, 0, 'todo', [30, 0], '2026-12-25']);
});
test('what a device works out as changed rebuilds the same record', () => {
  const a = V.apply(V.newDoc('2026-12-23'), [['kidadd', KID], ['task', 'kid1', { id: 't1', t: 'Tidy', m: 10 }]]), b = V.clone(a), k = b.kids[0];
  Object.assign(k, { n: 'Ade', bonus: 30, used: 120, paused: true }); k.off.push('Kids Club'); k.tasks.push({ id: 't2', t: 'Read', m: 15, s: 'wait' }); k.look.k = 'frost'; b.req.push({ id: 'r1', k: 'kid1', t: 'title', v: 'noon' }); b.prog.kid1 = { fox: .5 }; b.saved.push({ n: 'Mix', l: V.mkLook('ink') });
  const d = V.diff(a, b); assert.deepEqual(V.apply(a, [...d.main, ...d.meter]), b);
});

test('scores keep each person’s best and wins, follow them to every TV, and go when they do', () => {
  const a = V.apply(V.newDoc('2026-01-01'), [['kidadd', KID]]), b = V.clone(a); b.best = { count: { kid1: { s: 80, w: 0 } }, climb: { kid1: { s: 0, w: 2 }, adult: { s: 0, w: 1 } } };
  const d = V.diff(a, b).main; assert.equal(d.length, 3); const c = V.apply(a, d, { locked: true }); assert.deepEqual(c.best, b.best, 'no PIN is needed to keep a score');
  assert.equal(V.apply(c, [['score', 'kid1', 'count', 60, 0]]).best.count.kid1.s, 80, 'a lower score changes nothing'); assert.equal(V.apply(c, [['score', 'kid1', 'count', 95, 0]]).best.count.kid1.s, 95); assert.deepEqual(V.diff(c, V.clone(c)).main, []);
  for (const op of [['score', 'nobody', 'count', 5, 0], ['score', 'kid1', 'paint', 5, 0], ['score', 'kid1', '__proto__', 5, 0], ['score', 'kid1', 'count', -1, 0], ['score', 'kid1', 'count', 5, 900], ['set', 'kid1', 'age', 40]]) assert.throws(() => V.apply(c, [op]), undefined, JSON.stringify(op));
  assert.deepEqual(V.apply(c, [['kiddel', 'kid1']]).best, { count: {}, climb: { adult: { s: 0, w: 1 } } }); assert.equal(V.apply(c, [['set', 'kid1', 'age', 6]]).kids[0].age, 6);
});
test('learning earns its minutes once a day, even with no PIN, and a TV cannot give itself more', async () => { await fresh(); // this many TVs in one run would reach the pairing limit
 
  const { phone, a, b } = await home(), day = (await a.state()).doc.day; assert.equal(kid(await a.state()).games, true); await phone.do(['set', 'kid1', 'earn', 10]); await a.post('lock');
  const play = (tv, s = 3, on = day, g = 'count') => tv.do(['learn', 'kid1', g, 2, s, on]);
  assert.ok((await play(a)).res.ok); await play(a, 0); await play(a, 3, '2020-01-01'); let k = kid(await a.state()); assert.deepEqual([k.rounds, k.bonus, k.learnt.count.n], [1, 0, 3], 'no stars, or another day, does not count towards today');
  await play(b); await play(b, 1, day, 'clock'); k = kid(await a.state()); assert.deepEqual([k.rounds, k.bonus], [3, 10]); await Promise.all([play(a), play(b), play(a)]); k = kid(await b.state()); assert.deepEqual([k.rounds, k.bonus], [6, 10], 'once a day');
  assert.ok((await play(a, 3, day, 'noah')).res.ok, 'a Bible story counts as a round'); assert.equal(kid(await a.state()).learnt.noah.s, 3);
  for (const op of [['set', 'kid1', 'bible', true], ['set', 'kid1', 'bfree', true], ['learn', 'kid1', 'noah', 3, 3, day], ['set', 'kid1', 'earn', 20], ['set', 'kid1', 'free', true], ['set', 'kid1', 'games', false]]) assert.equal((await a.do(op)).res.ok, false);
  for (const op of [['learn', 'kid1', 'quiz', 2, 3, day], ['learn', 'kid1', '__proto__', 2, 3, day], ['learn', 'kid1', 'count', 13, 3, day], ['learn', 'kid1', 'pairs', 6, 3, day], ['learn', 'kid1', 'count', 2, 7, day], ['learn', 'nobody', 'count', 2, 3, day]]) assert.equal((await a.do(op)).res.ok, false, JSON.stringify(op));
  const next = V.rollover(await a.state().then(s => s.doc), V.next(day)); assert.deepEqual([next.kids[0].rounds, next.kids[0].bonus, next.kids[0].learnt.count.n], [0, 0, 7]);
});
test('a finished round is worked out as one change, and older records get the new settings', () => {
  const a = V.apply(V.newDoc('2026-01-01'), [['kidadd', KID], ['set', 'kid1', 'earn', 5]]), b = V.clone(a), k = b.kids[0]; k.learnt.spell = { l: 2, s: 3, n: 1, last: 3 }; k.rounds++; k.games = false;
  const d = V.diff(a, b); assert.deepEqual(d.main.map(o => o[0]).sort(), ['learn', 'set']); assert.deepEqual(V.apply(a, d.main), b);
  const old = V.clone(a); for (const f of ['games', 'free', 'ffree', 'bible', 'bfree', 'sug', 'earn', 'age', 'rounds', 'learnt']) delete old.kids[0][f]; delete old.best; assert.equal(V.fix(old).kids[0].games, true); assert.deepEqual([old.kids[0].bible, old.kids[0].bfree], [true, false]); assert.equal(old.kids[0].earn, 0); assert.deepEqual(V.diff(V.fix(V.clone(old)), old).main, []);
});

test('a parent chooses which games one child may play, and a child cannot change it', async () => {
  const { phone, a, b } = await home(); await phone.do(['kidadd', { ...KID, id: 'kid2', n: 'Bola' }]); const before = await a.mark();
  assert.ok((await phone.do(['add', 'kid1', 'nogames', 'climb'], ['add', 'kid1', 'nogames', 'noah'])).res.ok); assert.notEqual(await a.mark(), before, 'TVs hear about it');
  for (const tv of [a, b]) assert.deepEqual((await tv.state()).doc.kids.map(k => k.nogames), [['climb', 'noah'], []]);
  for (const op of [['del', 'kid1', 'nogames', 'climb'], ['add', 'kid2', 'nogames', 'climb']]) assert.equal((await a.do(op)).res.code, 'locked');
  for (const x of ['', '../x', 5, null]) assert.equal((await phone.do(['add', 'kid1', 'nogames', x])).res.ok, false);
  await phone.do(['del', 'kid1', 'nogames', 'climb']); assert.deepEqual(kid(await a.state()).nogames, ['noah']);
  const d = V.apply(V.newDoc('2026-01-01'), [['kidadd', KID]]), e = V.clone(d); e.kids[0].nogames = ['quiz']; assert.deepEqual(V.apply(d, V.diff(d, e).main), e); delete d.kids[0].nogames; assert.deepEqual(V.fix(d).kids[0].nogames, [], 'an older record has every game on');
});
test('every game has its cover, and the server hands out all the files Play needs', async () => {
  const w = {}; for (const f of ['words', 'lessons', 'making', 'tales', 'stories', 'games']) new Function('window', fs.readFileSync(path.join(__dirname, `../app/${f}.js`), 'utf8'))(w); const L = w.VelaGames.LIST, X = w.VelaLessons; assert.equal(new Set(L.map(g => g.id)).size, 28);
  for (const g of V.LEARN) { assert.equal(w.VelaGames.max(g), V.LEVELS[g] || 5, g + ' goes as far as the record allows'); assert.ok(w.VelaGames.level(g, 3) <= w.VelaGames.level(g, 12), g + ' starts harder for older children'); }
  assert.deepEqual(L.filter(g => !g.free && !['talk', 'story'].includes(g.id)).map(g => g.id).sort(), [...V.TOPS].sort(), 'each game with a score can be recorded');
  // every sentence the games say has been recorded, and every recording lies inside its pack
  const list = JSON.parse(fs.readFileSync(path.join(__dirname, '../voice/list.json'), 'utf8')), have = new Set(Object.values(list).flatMap(Object.keys)); assert.deepEqual(X.lines(w.VelaWords, L).map(l => X.norm(l[1])).filter(k => !have.has(k)), []);
  for (const p in list) { const b = fs.readFileSync(path.join(__dirname, `../voice/${p}.bin`)); for (const [at, n, ms] of Object.values(list[p])) assert.ok(b.toString('latin1', at, at + 4) === 'OggS' && at + n <= b.length && ms > 60, p); }
  assert.deepEqual(L.filter(g => g.g === 'learn' && !g.free).map(g => g.id).sort(), [...V.LEARN].sort(), 'each learning game can be recorded');
  for (const [p, t] of [['/app/games.js', 'javascript'], ['/app/lessons.js', 'javascript'], ['/app/making.js', 'javascript'], ['/voice/making.bin', 'octet-stream'], ['/img/wear-w.webp', 'image/webp'], ['/img/wear-m-suit-w.webp', 'image/webp'], ['/voice/list.json', 'json'], ['/voice/fx.bin', 'octet-stream'], ['/voice/math.bin', 'octet-stream'], ['/img/toysb.webp', 'image/webp'], ['/img/play-bgfield.jpg', 'image/jpeg'], ['/app/words.js', 'javascript'], ['/img/toys.webp', 'image/webp'], ...L.flatMap(g => [[`/img/play-${g.id}.jpg`, 'image/jpeg'], [`/img/play-${g.id}-s.jpg`, 'image/jpeg']])]) { const r = await fetch(URL_ + p); assert.equal(r.status, 200, p); assert.ok(r.headers.get('content-type').includes(t), p); await r.arrayBuffer(); }
});

test('every Bible story has its words, pictures and recordings, and a film can be asked for in parts', async () => {
  const w = {}; for (const f of ['words', 'lessons', 'making', 'tales', 'stories', 'games']) new Function('window', fs.readFileSync(path.join(__dirname, `../app/${f}.js`), 'utf8'))(w); const { TALES, lines } = w.VelaStories, G = w.VelaGames;
  assert.deepEqual(TALES.map(t => t.id), V.TALES); assert.ok(TALES.every(t => G.byId(t.id).g === 'bible' && G.level(t.id, 4) === 1 && G.level(t.id, 9) === V.LEVELS[t.id])); assert.ok(!G.LIST.some(g => V.TALES.includes(g.id)));
  const list = JSON.parse(fs.readFileSync(path.join(__dirname, '../voice/list.json'), 'utf8')), have = new Set(Object.values(list).flatMap(Object.keys)); assert.deepEqual(lines().map(w.VelaLessons.norm).filter(k => !have.has(k)), []);
  for (const t of TALES) {
    assert.ok(t.caps.every((c, i) => c[0] < c[1] && c[1] <= t.len && c[3] && (!i || c[0] >= t.caps[i - 1][1])), t.id + ': captions follow one another'); assert.ok(t.cuts.every((c, i) => i ? c > t.cuts[i - 1] && c < t.len : c === 0));
    for (const q of t.quiz) assert.ok([1, 2].includes(q[0]) && new Set(q[2]).size === 3, q[1]); assert.ok([1, 2].every(l => t.quiz.filter(q => q[0] === l).length >= 3)); assert.equal(t.lesson.length, 3);
    for (const f of [`play-${t.id}`, `play-${t.id}-s`, ...[...t.lesson.map(l => l[2]), ...t.quiz.map(q => q[3])].map(s => `tale-${t.id}-${s}`)]) assert.ok(fs.existsSync(path.join(__dirname, `../img/${f}.jpg`)), f);
  }
  for (const f of ['tales', 'stories']) assert.equal((await fetch(`${URL_}/app/${f}.js`)).status, 200);
  const film = path.join(__dirname, '../film/noah.mp4'); if (!fs.existsSync(film)) return; // films are kept out of git
  const b = fs.readFileSync(film), get = async range => { const r = await fetch(URL_ + '/film/noah.mp4', { headers: range ? { Range: range } : {} }); return [r.status, r.headers.get('content-range'), Buffer.from(await r.arrayBuffer())]; };
  let r = await get(); assert.ok(r[0] === 200 && r[2].equals(b)); r = await get('bytes=1000-1999'); assert.deepEqual(r.slice(0, 2), [206, `bytes 1000-1999/${b.length}`]); assert.ok(r[2].equals(b.subarray(1000, 2000)));
  r = await get('bytes=-500'); assert.ok(r[0] === 206 && r[2].equals(b.subarray(-500))); r = await get(`bytes=${b.length - 9}-`); assert.ok(r[2].equals(b.subarray(-9))); assert.equal((await get(`bytes=${b.length}-`))[0], 416);
});

/* ---------- As Vercel runs it: https, visitor addresses from its network, invitations ---------- */
const hosted = async (env, f) => {
  const h = await launch({ VERCEL: '1', VELA_INVITE: 'maple-river', ...env }), site = 'https://127.0.0.1:' + h.port;
  const post = (name, body, x = {}) => fetch(`${h.url}/api/${name}`, { method: 'POST', headers: { 'Content-Type': 'application/json', Origin: site, 'X-Vela': 'phone', 'X-Forwarded-For': '203.0.113.1', ...x }, body: JSON.stringify(body) });
  try { return await f(post, h); } finally { h.stop(); }
};
const person = () => ({ email: rnd() + '@example.test', password: rnd() + rnd(), pin: PIN, tz: 'UTC' });
test('hosted: an account needs the invite code, and cookies are https only', () => hosted({}, async (post, h) => {
  const who = person();
  for (const invite of [undefined, '', 'wrong', { a: 1 }]) { const r = await post('signup', { ...who, invite }); assert.equal(r.status, 403); assert.equal((await r.json()).code, 'invite'); }
  const r = await post('signup', { ...who, invite: ' maple-river ' }); assert.equal(r.status, 200); assert.match(r.headers.getSetCookie()[0], /; Secure$/); assert.match(r.headers.get('strict-transport-security'), /max-age/);
  for (const Origin of [h.url, 'https://evil.example']) assert.equal((await post('signin', who, { Origin })).status, 403);
  const html = await (await fetch(h.url)).text(); assert.ok(html.includes('"invite":true')); assert.ok(!html.includes('maple-river')); assert.equal((await fetch(h.url + '/api/health')).status, 200);
}));
test('hosted: with no code set, nobody can join', () => hosted({ VELA_INVITE: '' }, async post => { for (const invite of [undefined, '']) assert.equal((await post('signup', { ...person(), invite })).status, 403); }));
test('hosted: one visitor guessing does not block another, and copies share the count', () => hosted({}, async post => hosted({}, async post2 => {
  const ip = rnd(), ask = (p, a) => p('pair/start', {}, { 'X-Forwarded-For': a }).then(r => r.status), r = await Promise.all(Array.from({ length: 32 }, (_, i) => ask(i % 2 ? post : post2, ip)));
  assert.equal(r.filter(x => x === 200).length, 30); assert.equal(await ask(post, ip), 429); assert.equal(await ask(post, rnd()), 200);
})));
test('a child added with the button is saved', async () => {
  // Uses the interface's own function, because a field missing there once stopped every button from working.
  const line = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8').match(/^const kid=.*;\r?$/m)[0], make = new Function('mkLook', line + 'return kid')(V.mkLook);
  const { phone } = await family(), a = (await phone.state()).doc, b = V.clone(a); b.kids.push(make('k1798068659538', 'New child', 1, 0, 60, 90, 20, 0, [], [0, 0, 0, 0, 0, 0], 'story', 0));
  const r = await phone.do(...V.diff(a, b).main); assert.ok(r.res.ok, r.res.error); assert.deepEqual(V.diff(r.doc, b).main, [], 'nothing left to send');
});

test('every layout, transition, movement and frame the page offers can be saved', () => {
  const noop = { style: {}, set textContent(x) { } }, w = {}; require('node:vm').runInNewContext(require('node:fs').readFileSync(require('node:path').join(__dirname, '../app/frame.js'), 'utf8'), { window: w, document: { createElement: () => noop, head: { append() { } } } }); const F = w.VelaFrame, V = require('../app/shared.js');
  for (const [f, o] of [['style', F.LAYOUTS], ['trans', F.TRANS], ['pace', F.PACE], ['motion', F.MOTION], ['frame', F.FRAMES], ['mat', F.MATS], ['wall', F.WALLS]]) for (const k of Object.keys(o)) V.HOMES[f](k);
  for (const k of Object.keys(F.FRAMES)) assert.doesNotMatch(F.swatch(k), /NaN|undefined/, k); for (const k of Object.keys(F.LAYOUTS)) assert.doesNotMatch(F.icon(k), /undefined/, k);
});
/* ---------- Names, the photo frame and Google Photos ---------- */
// The tests above use up what one address may do in an hour, so the counters start again here.
const fresh = async () => { const c = new (require('pg').Client)({ connectionString: pg.url }); await c.connect(); await c.query('DELETE FROM limits'); await c.end(); };
const JPG = n => Buffer.concat([Buffer.from([0xff, 0xd8, 0xff, 0xe0]), crypto.randomBytes(n), Buffer.from([0xff, 0xd9])]), as64 = b => 'data:image/jpeg;base64,' + b.toString('base64');
const see = (d, id, x = '') => fetch(`${d.url}/api/photo?as=${d.kind}&id=${id}${x}`, { headers: { Cookie: `vela_${d.kind}=${d.jar['vela_' + d.kind]}` } });
test('a parent names the family and a TV, and the TV hears about it', async () => {
  await fresh();
  const { phone, a, b } = await home(), was = await a.mark(); let s = await phone.state(); const id = s.acct.tvs[0].id;
  assert.ok((await phone.do(['home', 'fam', 'The Rivers Family'], ['home', 'after', 10], ['home', 'style', 'Gallery'])).res.ok);
  assert.equal((await phone.post('tv/rename', { id, name: '  Den\u0007 ' })).status, 200); assert.notEqual(await a.mark(), was);
  s = await a.state(); assert.equal(s.acct.tvs.find(t => t.here).n, 'Den'); assert.deepEqual([s.doc.home.fam, s.doc.home.after, s.doc.home.style], ['The Rivers Family', 10, 'Gallery']);
  for (const name of ['', '   ', 5]) assert.equal((await phone.post('tv/rename', { id, name })).status, 400);
  const other = await family(); assert.equal((await other.phone.post('tv/rename', { id, name: 'Mine' })).status, 404);
  for (const op of [['home', 'after', 7], ['home', 'fam', 'x'.repeat(25)], ['home', '__proto__', 1], ['home', 'style', 'Odd']]) assert.equal((await phone.do(op)).res?.ok ?? false, false);
  await b.post('lock'); assert.equal((await b.do(['home', 'fam', 'Kids rule'])).res.code, 'locked'); assert.equal((await b.post('tv/rename', { id, name: 'Kids' })).status, 403);
});
test('each parent has a profile of their own, and a child cannot touch it', async () => {
  const { phone, a } = await home(), MUM = { id: 'p1', n: 'Amina', a: 2, look: V.mkLook('ink') };
  for (const op of [['padd', MUM], ['pset', 'adult', 'n', 'Kid'], ['pdel', 'p1']]) assert.equal((await a.do(op)).res.ok, false, 'a locked TV cannot');
  assert.ok((await phone.do(['padd', MUM], ['pset', 'adult', 'n', 'Tunde'], ['pset', 'adult', 'a', 4])).res.ok);
  let d = (await a.state()).doc; assert.deepEqual([d.adult.n, d.adult.a, d.parents[0].n, d.parents[0].look.k], ['Tunde', 4, 'Amina', 'ink']);
  assert.ok((await a.do(['look', 'p1', V.mkLook('frost')], ['prog', 'p1', 'noon', .5])).res.ok); d = (await phone.state()).doc; assert.deepEqual([d.adult.look.k, d.parents[0].look.k, d.prog.p1.noon, d.prog.adult.noon], ['clear', 'frost', .5, undefined]);
  const jpg = as64(JPG(600)); assert.equal((await phone.post('photo', { who: 'p1', data: jpg })).status, 200); assert.equal((await phone.post('photo', { who: 'adult', data: jpg })).status, 200);
  d = (await phone.state()).doc; assert.ok(d.parents[0].pic && d.adult.pic !== d.parents[0].pic);
  for (const op of [['padd', MUM], ['padd', { ...MUM, id: 'adult' }], ['padd', { ...MUM, id: 'kid1' }], ['pset', 'p1', 'look', {}], ['pset', 'p1', 'n', ''], ['pdel', 'adult'], ['kidadd', { ...KID, id: 'p1' }], ['kiddel', 'p1'], ['bonus', 'p1', 30]]) assert.equal((await phone.do(op)).res.ok, false, op.join());
  const b = V.clone(d); b.parents[0].n = 'Ami'; b.parents.push({ id: 'p2', n: 'Gran', a: 1, look: V.mkLook('velvet') }); assert.deepEqual(V.apply(d, V.diff(d, b).main), b);
  for (const i of [2, 3, 4, 5]) assert.ok((await phone.do(['padd', { ...MUM, id: 'p' + i }])).res.ok); assert.equal((await phone.do(['padd', { ...MUM, id: 'p6' }])).res.code, 'limit');
  await phone.do(['kiddel', 'kid1']); assert.equal((await see(phone, d.parents[0].pic)).status, 200, 'removing a child leaves the photo of a parent');
  assert.ok((await phone.do(['pdel', 'p1'])).res.ok); assert.equal((await see(phone, d.parents[0].pic)).status, 404); assert.equal((await phone.state()).doc.prog.p1, undefined);
});
test('frame photos reach the TV, stay in the family, and go when removed', async () => {
  const { phone, a } = await home(), big = JPG(4e5), small = JPG(5e3), r = await phone.post('frame/add', { data: as64(big), thumb: as64(small) }); assert.equal(r.status, 200, r.error);
  assert.deepEqual((await a.state()).doc.frame, [r.id]); assert.deepEqual(Buffer.from(await (await see(a, r.id)).arrayBuffer()), big); assert.deepEqual(Buffer.from(await (await see(a, r.id, '&s=1')).arrayBuffer()), small);
  const other = await family(); assert.equal((await see(other.phone, r.id)).status, 404); await other.phone.post('frame/remove', { ids: [r.id] }); assert.equal((await see(a, r.id)).status, 200);
  for (const data of [as64(JPG(95e4)), as64(Buffer.alloc(5e3)), 'data:image/svg+xml;base64,PHN2Zz4=', '']) assert.equal((await phone.post('frame/add', { data, thumb: as64(small) })).status, 400);
  await a.post('lock'); assert.equal((await a.post('frame/add', { data: as64(small), thumb: as64(small) })).status, 403); assert.equal((await a.post('frame/remove', { ids: [r.id] })).status, 403);
  assert.equal((await phone.post('frame/remove', { ids: [r.id] })).status, 200); assert.deepEqual((await a.state()).doc.frame, []); assert.equal((await see(a, r.id)).status, 404);
});
test('the frame stops at 100 photos, even with many added at once', async () => {
  const { phone } = await family(), add = () => phone.post('frame/add', { data: as64(JPG(300)), thumb: as64(JPG(300)) }).then(r => r.status);
  for (let i = 0; i < 9; i++) await Promise.all(Array.from({ length: 11 }, add)); const r = await Promise.all(Array.from({ length: 6 }, add)); assert.deepEqual(r.sort(), [200, 403, 403, 403, 403, 403]); assert.equal((await phone.state()).doc.frame.length, 100);
});
test('Google Photos: chosen photos are copied, other people\'s links are refused, access is handed back', async () => {
  const seen = [], fake = require('node:http').createServer(async (req, res) => {
    const u = new URL(req.url, 'http://x'), port = fake.address().port; let body = ''; for await (const c of req) body += c; seen.push([req.method, u.pathname, req.headers.authorization || '']);
    const json = o => res.end(JSON.stringify(o)), item = i => ({ id: 'g' + i, type: i === 2 ? 'VIDEO' : 'PHOTO', mediaFile: { baseUrl: i === 3 ? 'https://evil.example/x' : `http://127.0.0.1:${port}/p/${i}`, mimeType: 'image/jpeg' } });
    if (u.pathname === '/token') { const q = new URLSearchParams(body); return q.get('code') === 'good' && q.get('client_secret') === 'test-secret' ? json({ access_token: 'tok', expires_in: 3599, scope: 'https://www.googleapis.com/auth/photospicker.mediaitems.readonly' }) : (res.statusCode = 400, json({ error: 'invalid_grant' })); }
    if (u.pathname.startsWith('/p/')) return res.end(JPG(u.pathname.endsWith('h360') ? 900 : 9000));
    if (u.pathname === '/v1/mediaItems') return u.searchParams.get('pageToken') ? json({ mediaItems: [item(6)] }) : json({ mediaItems: [0, 1, 2, 3, 4, 5].map(item), nextPageToken: 'two' });
    if (u.pathname === '/v1/sessions') { assert.equal(JSON.parse(body).pickingConfig.maxItemCount, '100'); return json({ id: 'sess', pickerUri: `http://127.0.0.1:${port}/pick` }); }
    json(req.method === 'GET' ? { mediaItemsSet: true } : {});
  }); await new Promise(ok => fake.listen(0, '127.0.0.1', ok));
  const h = await launch({ GOOGLE_CLIENT_ID: 'test-id', GOOGLE_CLIENT_SECRET: 'test-secret', VELA_FAKE_GOOGLE: `http://127.0.0.1:${fake.address().port}` });
  try {
    const { phone } = await family(), off = await phone.post('google/start'); assert.equal(off.status, 404, 'not offered until it is set up');
    phone.url = h.url; const url = new URL((await phone.post('google/start')).url), state = url.searchParams.get('state'); assert.equal(url.searchParams.get('redirect_uri'), h.url + '/');
    const other = (await family()).phone; other.url = h.url; assert.equal((await other.post('google/finish', { code: 'good', state })).status, 400); assert.equal((await phone.post('google/finish', { code: 'bad', state })).status, 400); assert.equal((await phone.post('google/finish', { code: 'good', state: 'x' })).status, 400);
    const f = await phone.post('google/finish', { code: 'good', state }); assert.equal(f.status, 200, f.error); assert.match(f.url, /\/pick\/autoclose$/); assert.ok(!JSON.stringify(f).includes('tok"'));
    assert.equal((await other.post('google/take', { envelope: f.envelope })).status, 400); assert.equal((await phone.post('google/poll', { envelope: f.envelope })).picked, true);
    let r = {}, added = 0, left = 0; do { r = await phone.post('google/take', { envelope: f.envelope, page: r.page, i: r.i }); assert.equal(r.status, 200, r.error); added += r.added; left += r.left; } while (!r.done);
    assert.deepEqual([added, left], [5, 2]); assert.equal((await phone.state()).doc.frame.length, 5);
    assert.ok(seen.some(x => x[0] === 'DELETE') && seen.some(x => x[1] === '/revoke')); assert.ok(seen.filter(x => x[1].startsWith('/p/')).every(x => x[2] === 'Bearer tok'));
  } finally { h.stop(); fake.close(); }
});

/* ---------- Haven, played by a small stand-in with one home ---------- */
const haven = async f => {
  const st = { todos: [], waiting: [], time: [], treats: [{ id: 'tr1', title: 'Film night', cost: 50, minutes: 45 }], acts: [], tokens: new Set(), down: 0 }, H = require('node:http').createServer(async (req, res) => {
    let b = ''; for await (const c of req) b += c; const at = req.url.split('/').pop(), out = (n, o) => { res.writeHead(n, { 'Content-Type': 'application/json' }); res.end(JSON.stringify(o)); }, body = b && JSON.parse(b), token = (req.headers.authorization || '').slice(7);
    const people = [['h-mum', 'Amina Bello', 'OWNER'], ['h-dad', 'Tunde Bello', 'PARTNER'], ['h-ada', 'Ada Bello', 'CHILD'], ['h-ben', 'Ben Bello', 'CHILD']].map(([id, name, role]) => ({ id, name, role, decides: role !== 'CHILD', earns: null })), board = () => ({ household: { name: 'Bello home', timezone: 'Africa/Lagos', today: '2026-12-24' }, shares: ['todos', 'rewards', 'approvals'], connectedBy: 'h-mum', people, todos: st.todos, events: [], shopping: [], treats: st.treats, waiting: st.waiting, time: st.time });
    if (st.down) return out(500, {}); if (at === 'connect') { if (body.code !== 'GOOD2345') return out(404, { error: 'That code was not found.', code: 'code' }); const t = 'hvs_' + rnd() + rnd(); st.tokens.add(t); return out(200, { token: t, board: board() }); }
    if (!st.tokens.has(token)) return out(401, { error: 'Not connected.', code: 'disconnected' }); if (at === 'board') return out(200, board()); if (at === 'disconnect') { st.tokens.delete(token); return out(200, { ok: true }); }
    st.acts.push(body); if (body.id === 'refuse') return out(409, { error: 'Someone else already has that one.', code: 'refused' }); const n = st.todos.find(t => t.id === body.id); if (n && body.do === 'done') { n.status = 'DONE'; if (n.minutes) st.time = st.time.filter(e => e.id !== 'e-' + n.id).concat({ id: 'e-' + n.id, who: n.who, minutes: body.as === n.who ? 0 : n.minutes }); } if (n && body.do === 'todo') { n.status = 'TODO'; st.time.forEach(e => { if (e.id === 'e-' + n.id) e.minutes = 0; }); }
    out(200, { message: 'Done.', board: board() });
  }); await new Promise(ok => H.listen(0, '127.0.0.1', ok)); const srv = await launch({ HAVEN_URL: `http://127.0.0.1:${H.address().port}` });
  const note = (id, who, minutes = 0) => st.todos.push({ id, title: id, note: '', status: 'TODO', priority: 2, dueAt: null, repeats: '', who, minutes, reward: '' }), sql = async (q, ...v) => { const c = new (require('pg').Client)({ connectionString: pg.url }); await c.connect(); const r = await c.query(q, v); await c.end(); return r.rows; };
  try { await fresh(); const h = await home(); for (const d of [h.phone, h.a, h.b]) d.url = srv.url; await f({ ...h, st, note, sql, stale: () => sql('UPDATE havens SET checked=0'), key: () => 'k-' + rnd() }); } finally { srv.stop(); H.close(); H.closeAllConnections(); }
};
test('Haven: a parent connects it, people are matched by name, and every screen gets the board', () => haven(async ({ phone, a, note, sql, st }) => {
  assert.equal((await phone.state()).haven, null); note('n1', 'h-ada'); const was = await a.mark(); assert.equal((await phone.post('haven/connect', { code: 'WRONG' })).code, 'code'); assert.equal((await a.post('haven/connect', { code: 'GOOD2345' })).status, 401, 'not from a TV');
  assert.equal((await phone.post('haven/connect', { code: 'GOOD2345' })).status, 200); assert.notEqual(await a.mark(), was); const s = await a.state(); assert.equal(s.mark, await a.mark());
  assert.deepEqual([s.haven.board.household.name, s.haven.board.todos.length, s.haven.people], ['Bello home', 1, { kid1: 'h-ada', adult: 'h-mum' }]);
  const [row] = await sql('SELECT token FROM havens'), [token] = st.tokens; assert.ok(!row.token.includes(token) && !JSON.stringify(s).includes(token), 'the token is not readable in the database or on a device');
  assert.equal((await a.post('haven/people', { who: 'adult', id: 'h-dad' })).status, 403); assert.equal((await phone.post('haven/people', { who: 'adult', id: 'nobody' })).status, 400); assert.equal((await phone.post('haven/people', { who: 'adult', id: 'h-dad' })).status, 200); assert.equal((await a.state()).haven.people.adult, 'h-dad');
  assert.equal((await phone.post('haven/disconnect')).status, 200); assert.equal(st.tokens.size, 0); assert.equal((await a.state()).haven, null); assert.equal((await phone.post('haven/act', { do: 'done', id: 'n1', as: 'adult', key: 'k-12345678' })).code, 'disconnected');
}));
test('Haven: earned TV time is added once, follows changes, and is not taken from another day', () => haven(async ({ phone, a, b, st, note, sql, stale }) => {
  await phone.do(['used', 'kid1', 0, 'x']); note('n1', 'h-ada', 25); await phone.post('haven/connect', { code: 'GOOD2345' }); const bonus = async () => kid(await phone.state()).bonus; st.time.push({ id: 'e1', who: 'h-ada', minutes: 20 }, { id: 'e2', who: 'h-ben', minutes: 99 });
  await a.mark(); assert.equal(await bonus(), 0, 'fetched only now and then'); await stale(); await Promise.all([a.mark(), b.mark(), phone.mark(), a.mark()]); assert.equal(await bonus(), 20); await stale(); await a.mark(); await stale(); await b.mark(); assert.equal(await bonus(), 20, 'not twice');
  st.time[0].minutes = 35; await stale(); await a.mark(); assert.equal(await bonus(), 35); st.time[0].minutes = 0; await stale(); await a.mark(); assert.equal(await bonus(), 0, 'taken back the same day');
  st.time[0].minutes = 30; await stale(); await a.mark(); assert.equal(await bonus(), 30); await sql("UPDATE haven_time SET day='2020-01-01'"); st.time[0].minutes = 0; await stale(); await a.mark(); assert.equal(await bonus(), 30, 'a day that is over is left alone'); await stale(); await a.mark(); assert.equal(await bonus(), 30);
  await phone.do(['kidadd', { ...KID, id: 'kid2', n: 'Ben' }]); await phone.post('haven/people', { who: 'kid2', id: 'h-ben' }); assert.equal((await phone.state()).doc.kids[1].bonus, 99, 'given as soon as Vela knows who it is for');
  await phone.post('haven/connect', { code: 'GOOD2345' }); await stale(); await a.mark(); assert.equal(await bonus(), 30, 'connecting again gives nothing twice');
}));
test('Haven: a child can only speak for themselves until the PIN is entered', () => haven(async ({ phone, a, st, note, key }) => {
  note('mine', 'h-ada', 20); note('anyone', null); note('mums', 'h-mum'); note('bens', 'h-ben'); await phone.do(['kidadd', { ...KID, id: 'kid2', n: 'Zed' }]); await phone.post('haven/connect', { code: 'GOOD2345' }); const go = (d, as, what, id, x = {}) => d.post('haven/act', { do: what, id, as, key: key(), ...x });
  for (const [as, what, id] of [['kid1', 'done', 'mums'], ['kid1', 'done', 'bens'], ['adult', 'done', 'mine'], ['adult', 'approve', 'w1'], ['kid1', 'approve', 'w1'], ['adult', 'treat', 'tr1'], ['kid1', 'claim', 'mums'], ['kid1', 'todo', 'anyone'], ['kid1', 'done', 'nothere']]) assert.equal((await go(a, as, what, id)).status, 403, [as, what, id].join());
  assert.equal((await go(a, 'adult', 'add', '', { title: 'More telly', minutes: 200 })).status, 403); assert.equal((await go(a, 'kid2', 'done', 'anyone')).code, 'people', 'not matched to anyone'); for (const as of ['__proto__', 'constructor', '', null, 'h-mum']) assert.equal((await go(a, as, 'done', 'anyone')).code, 'people'); assert.equal((await go(a, 'kid1', 'drop', 'mine')).status, 400); assert.equal(st.acts.length, 0, 'none of that reached Haven');
  assert.equal((await go(a, 'kid1', 'done', 'mine')).status, 200); assert.equal(st.acts[0].as, 'h-ada'); assert.equal(kid(await a.state()).bonus, 0, 'waits for a check'); assert.equal((await go(a, 'kid1', 'treat', 'tr1')).status, 200); assert.equal((await go(a, 'adult', 'done', 'mums')).status, 200, 'a parent’s own note needs no PIN'); assert.equal((await go(a, 'kid1', 'claim', 'anyone')).status, 200);
  await go(a, 'kid1', 'todo', 'mine'); await a.post('unlock', { pin: PIN }); const r = await go(a, 'adult', 'done', 'mine'); assert.equal(r.status, 200); assert.equal(kid(await a.state()).bonus, 20, 'time arrives with the answer'); st.time.push({ id: 'z', who: 'h-ada', minutes: 5 }); assert.equal((await go(phone, 'adult', 'approve', 'w1')).status, 200); assert.equal(kid(await a.state()).bonus, 25);
}));
test('Haven: when it is away the last board stays, and a connection ended there is noticed', () => haven(async ({ phone, a, st, note, stale, key }) => {
  note('n1', 'h-ada'); await phone.post('haven/connect', { code: 'GOOD2345' }); st.down = 1; await stale(); assert.ok(await a.mark()); let s = await a.state(); assert.equal(s.haven.board.todos.length, 1); assert.equal(s.haven.lost, false); assert.equal((await a.post('haven/act', { do: 'done', id: 'n1', as: 'kid1', key: key() })).code, 'away');
  st.down = 0; note('refuse', null); await stale(); await a.mark(); const no = await a.post('haven/act', { do: 'claim', id: 'refuse', as: 'kid1', key: key() }); assert.deepEqual([no.status, no.error], [409, 'Someone else already has that one.']); st.tokens.clear(); await stale(); const was = await a.mark(); s = await a.state(); assert.equal(s.haven.lost, true); assert.equal(s.mark, was);
  assert.equal((await phone.post('haven/connect', { code: 'GOOD2345' })).status, 200); assert.equal((await a.state()).haven.lost, false); await phone.do(['kidadd', { ...KID, id: 'kid3' }]); assert.equal((await phone.state()).haven.board.todos.length, 2);
}));

/* ---------- What children watch ---------- */
const YT = 'com.google.android.youtube.tv', rule = (x = {}) => ({ id: 'r' + rnd().slice(0, 8), act: 'block', by: 'title', v: 'Scary Clown 3', c: 'Fright TV', p: YT, who: '', from: 'adult', ...x });
const seen1 = (x = {}) => ({ id: 'w-' + rnd(), kid: 'kid1', p: YT, t: 'Counting to ten', c: 'Number Friends', at: Date.now() - 6e5, s: 60, ...x });
test('the most exact rule decides, and small differences in a title do not matter', () => {
  const on = (rules, x) => V.ruling(rules, 'kid1', { t: '', c: '', p: YT, ...x })?.act, R = rule();
  assert.equal(on([R], { t: 'SCARY  clown: 3!', c: 'fright tv' }), 'block'); assert.equal(on([R], { t: 'Scary Clown 3', c: 'Someone else' }), undefined); assert.equal(on([R], { t: 'Scary Clown 33', c: 'Fright TV' }), undefined);
  const ch = rule({ by: 'channel', v: 'Fright TV' }), good = rule({ act: 'ok', v: 'Behind the scenes' }); assert.equal(on([ch], { t: 'Anything', c: 'Fright TV' }), 'block'); assert.equal(on([ch, good], { t: 'Behind the scenes', c: 'Fright TV' }), 'ok'); assert.equal(on([ch], { t: 'Fright TV' }), undefined);
  const w = rule({ by: 'word', v: 'clown' }); assert.equal(on([w], { t: 'The Clown Show' }), 'block'); assert.equal(on([w], { t: 'Clownfish of the reef' }), undefined, 'only whole words'); assert.equal(on([w, rule({ act: 'ok', by: 'channel', v: 'Circus' })], { t: 'A clown', c: 'Circus' }), 'ok');
  assert.equal(on([rule({ who: '' }), rule({ who: 'kid1', act: 'ok' })], { t: 'Scary Clown 3', c: 'Fright TV' }), 'ok', 'a rule for one child comes first'); assert.equal(on([rule({ who: 'kid2' })], { t: 'Scary Clown 3', c: 'Fright TV' }), undefined);
  assert.equal(on([rule({ v: 'Episode 1', c: '', p: 'com.a.b' })], { t: 'Episode 1' }), undefined, 'with no channel, the app must match'); assert.equal(on([rule({ by: 'word', v: 'ọmọ' })], { t: 'Àwọn Ọmọ Wa' }), 'block');
});
test('a parent blocks a show; every TV hears it, and a child cannot undo it', async () => {
  const { phone, a } = await home(), before = await a.mark(), R = rule(); assert.equal((await phone.do(['rule', R])).res.ok, true); assert.notEqual(await a.mark(), before); assert.deepEqual((await a.state()).doc.rules, [R]);
  for (const op of [['ruledel', R.id], ['rule', rule({ act: 'ok' })], ['home', 'hist', 0]]) assert.equal((await a.do(op)).res.code, 'locked');
  const flip = rule({ act: 'ok', v: 'scary clown 3' }); await phone.do(['rule', flip]); assert.deepEqual((await a.state()).doc.rules.map(r => r.id), [flip.id], 'a new choice for the same show replaces the old one');
  for (const x of [{ by: 'all' }, { v: '' }, { v: 5 }, { v: 'x'.repeat(301) }, { who: 'nobody' }, { p: 'no' }, { from: '../x' }]) assert.equal((await phone.do(['rule', rule(x)])).res.ok, false);
  await phone.do(['rule', rule({ who: 'kid1', v: 'Only Ada' })]); await phone.do(['kiddel', 'kid1']); assert.deepEqual((await phone.state()).doc.rules.map(r => r.id), [flip.id], 'rules for a child leave with the child');
});
test('rules survive being worked out as changes', () => { const a = V.newDoc('2026-01-01'), b = V.clone(a), R = rule(); b.rules = [R]; const c = V.apply(a, V.diff(a, b).main); assert.deepEqual(c.rules, [R]); assert.deepEqual(V.apply(c, V.diff(c, a).main).rules, []); });
test('the history adds up once, stays in the family, and only parents can read it', async () => {
  const { phone, a, b } = await home(), x = seen1(), list = async d => (await d.post('watch/list')); assert.equal((await a.post('watch/add', { items: [x] })).status, 200);
  await a.post('watch/add', { items: [{ ...x, s: 90 }, x, { ...x, s: 45 }] }); await b.post('watch/add', { items: [seen1({ s: 30 }), seen1({ t: '', s: 300 }), seen1({ t: 'Scary', s: 2, held: true })] });
  const r = await list(phone), one = r.shows.find(s => s.t === x.t); assert.equal(one.s, 120, 'two TVs add up, repeats do not'); assert.equal(one.c, 'Number Friends'); assert.equal(r.shows.find(s => s.t === 'Scary').held, true); assert.equal(r.shows.length, 3);
  assert.equal((await list(a)).code, 'locked'); await a.post('unlock', { pin: PIN }); assert.equal((await list(a)).shows.length, 3); assert.equal((await list(new Device('phone'))).status, 401);
  const other = await home(); assert.equal((await list(other.phone)).shows.length, 0); assert.equal((await phone.post('watch/add', { items: [x] })).status, 401, 'only a TV can add');
  await a.post('watch/add', { items: [null, 5, { ...x, id: '!' }, seen1({ kid: 'nobody' }), seen1({ p: 'x y' }), seen1({ at: 5 }), seen1({ s: -4 }), seen1({ t: 'Good one' })] }); assert.equal((await list(phone)).shows.length, 4, 'odd items are left out and the rest are kept');
  await phone.do(['home', 'hist', 0]); await a.post('watch/add', { items: [seen1({ t: 'After it was off' })] }); assert.equal((await list(phone)).shows.length, 4, 'nothing is kept once it is off');
  await phone.post('watch/clear'); assert.equal((await list(phone)).shows.length, 0); await phone.do(['home', 'hist', 1]); await a.post('watch/add', { items: [x] }); await phone.do(['kiddel', 'kid1']); assert.equal((await list(phone)).shows.length, 0);
});
test('parents tag and comment under their own names, and the other one is told', async () => {
  const { phone, a } = await home(); await phone.do(['padd', { id: 'dad', n: 'Chidi', a: 2, look: V.mkLook('clear') }]); const before = await phone.mark(), w = { t: 'Scary Clown 3', c: 'Fright TV', p: YT };
  assert.equal((await phone.post('watch/say', { ...w, from: 'adult', tag: 'scary', text: 'He had bad dreams <b>after</b> this' })).status, 200); assert.notEqual(await phone.mark(), before);
  let r = await phone.post('watch/list'); assert.equal(r.remarks[0].who, 'adult'); assert.equal(r.remarks[0].tag, 'scary'); assert.equal(r.remarks[0].t, w.t); await phone.post('watch/seen', { from: 'dad' }); r = await phone.post('watch/list'); assert.ok(r.seen.dad >= r.remarks[0].at); assert.equal(r.seen.adult, undefined);
  for (const x of [{ from: 'dad' }, { from: 'dad', tag: 'nope' }, { from: 'kid1', text: 'hi' }, { from: 'dad', text: 'hi', t: '' }]) assert.ok((await phone.post('watch/say', { ...w, ...x })).status >= 400);
  assert.equal((await a.post('watch/say', { ...w, from: 'dad', text: 'from a child' })).code, 'locked'); const id = r.remarks[0].id; assert.equal((await phone.post('watch/unsay', { id, from: 'dad' })).status, 404); const other = await home(); assert.equal((await other.phone.post('watch/unsay', { id, from: 'adult' })).status, 404);
  assert.equal((await phone.post('watch/unsay', { id, from: 'adult' })).status, 200); assert.equal((await phone.post('watch/list')).remarks.length, 0);
});

/* ---------- Notifications ---------- */
test('messages are locked exactly as the standard says (RFC 8291, its own example)', () => {
  const u = s => Buffer.from(s, 'base64url'), out = require('./push.js').lock('When I grow up, I want to be a watermelon', u('BCVxsr7N_eNgVRqvHtD0zTZsEc6-VV-JvLexhqUzORcxaOzi6-AYWXvTBHm4bjyPjs7Vd8pZGH6SRpkNtoIAiw4'), u('BTBZMqHH6r4Tts7J_aSIgg'), u('yfWPiYE-n46HLnH0KqZOF1fJJU3MYrct3AELtAQ-oRw'), u('DGv6ra1nlYgDCS1FRnbzlw'));
  assert.equal(out.toString('base64url'), 'DGv6ra1nlYgDCS1FRnbzlwAAEABBBP4z9KsN6nGRTbVYI_c7VJSPQTBtkgcy27mlmlMoZIIgDll6e3vCYLocInmYWAmS6TlzAC8wEqKK6PBru3jl7A_yl95bQpu6cVPTpK4Mqgkf1CXztLVBSt2Ks3oZwbuwXPXLWyouBWLVWGNWQexSgSxsj_Qulcy4a-fN');
});
test('a child asks, the phone hears it, and the answer from the notification counts once', async () => {
  const { phone, a } = await home(), p = pocket(), all = ['ask', 'done', 'say', 'safe', 'held']; assert.equal((await phone.post('push/on', { ...p.sub, who: 'adult', kinds: all })).status, 200);
  await a.do(['req', { id: 'r1', k: 'kid1', t: 'time', v: 15 }]); const [n] = p.read(); assert.equal(n.title, 'Ada asked for 15 more minutes'); assert.deepEqual(n.ask, { kind: 'req', id: 'r1' }); const h = carrier.got.find(x => x.id === p.id).h, [, tok, k] = h.authorization.match(/^vapid t=(\S+), k=(\S+)$/), [x, y, z] = tok.split('.');
  const raw = Buffer.from(k, 'base64url'), key = crypto.createPublicKey({ format: 'jwk', key: { kty: 'EC', crv: 'P-256', x: raw.subarray(1, 33).toString('base64url'), y: raw.subarray(33).toString('base64url') } }); assert.ok(crypto.verify('sha256', Buffer.from(x + '.' + y), { key, dsaEncoding: 'ieee-p1363' }, Buffer.from(z, 'base64url')), 'signed by this server'); assert.equal(JSON.parse(Buffer.from(y, 'base64url')).aud, carrier.url); assert.equal((await phone.post('push/key')).key, k); assert.equal((await new Device('phone', two.url).post('push/key')).status, 401);
  assert.equal((await a.post('answer', { kind: 'req', id: 'r1', yes: true })).status, 401, 'a TV cannot answer'); const both = await Promise.all([1, 2].map(() => phone.post('answer', { kind: 'req', id: 'r1', yes: true }))); assert.deepEqual(both.map(r => r.message).sort(), ['Ada has 15 more minutes', 'Already handled']); let s = await phone.state(); assert.equal(kid(s).bonus, 15); assert.equal(s.doc.req.length, 0);
  await a.do(['state', 'kid1', 't1', 'todo', 'wait']); assert.equal(p.read()[1].title, 'Ada finished: Homework'); assert.equal((await phone.post('answer', { kind: 'task', id: 't1', kid: 'kid1', yes: false })).message, 'Ada can try again'); assert.equal(kid(await phone.state()).tasks[0].s, 'todo');
  await a.do(['req', { id: 'r2', k: 'kid1', t: 'app', v: 'com.netflix.ninja' }]); await phone.post('answer', { kind: 'req', id: 'r2', yes: true }); assert.deepEqual(kid(await phone.state()).apps, ['com.netflix.ninja']);
  await a.do(['device', { apps: [], guard: true }]); await a.do(['device', { apps: [], guard: false }]); assert.equal(p.read().at(-1).title, 'App protection is off on Living room'); const m = p.read().length;
  const w = { id: 'w-' + rnd(), kid: 'kid1', p: 'com.google.android.youtube.tv', t: 'Bad one', c: 'C', at: Date.now(), s: 1, held: true }; await a.post('watch/add', { items: [w] }); await a.post('watch/add', { items: [{ ...w, s: 2 }] }); assert.deepEqual(p.read().slice(m).map(n => n.title), ['Ada opened a blocked video'], 'told once');
});
test('each phone hears only what it chose, never itself, and only its own family', async () => {
  const { phone, who, a } = await home(); await phone.do(['padd', { id: 'dad', n: 'Chidi', a: 2, look: V.mkLook('clear') }]); const dad = new Device('phone'); await dad.post('signin', who); const p1 = pocket(), p2 = pocket(), p3 = pocket(), other = await family();
  await phone.post('push/on', { ...p1.sub, who: 'adult', kinds: ['ask', 'say'] }); await dad.post('push/on', { ...p2.sub, who: 'dad', kinds: ['say'] }); await other.phone.post('push/on', { ...p3.sub, who: 'adult', kinds: ['ask', 'say'] });
  await a.do(['req', { id: 'r1', k: 'kid1', t: 'time', v: 15 }]); assert.deepEqual([p1.read().length, p2.read().length, p3.read().length], [1, 0, 0]);
  await phone.post('watch/say', { t: 'X', c: 'Y', p: 'com.a.b', from: 'adult', tag: 'scary', text: 'See this' }); assert.deepEqual([p1.read().length, p2.read().length], [1, 1]); assert.equal(p2.read()[0].body, 'Too scary: See this');
  await dad.post('signout'); await phone.post('watch/say', { t: 'X', c: 'Y', p: 'com.a.b', from: 'adult', text: 'again' }); assert.equal(p2.read().length, 1, 'signed out, so silent'); carrier.dead.add(p1.id); assert.equal((await phone.post('push/test')).status, 502); assert.equal((await phone.post('push/test')).status, 404, 'a browser that is gone is forgotten');
  for (const e of ['http://fcm.googleapis.com/x', 'https://example.com/x', 'https://fcm.googleapis.com.evil.test/x', 'https://a@fcm.googleapis.com/x', 'https://fcm.googleapis.com:8443/x', 'http://127.0.0.1:5432/x', 'nope']) assert.equal((await phone.post('push/on', { ...p1.sub, endpoint: e, who: 'adult', kinds: ['ask'] })).status, 400, e);
  assert.equal((await phone.post('push/on', { ...p1.sub, endpoint: 'https://fcm.googleapis.com/fcm/send/x', p256dh: 'AAAA', who: 'adult', kinds: ['ask'] })).status, 400);
});
test('the website can be installed; the TV page cannot', async () => {
  const get = async p => { const r = await fetch(URL_ + p); return { s: r.status, t: r.headers.get('content-type'), csp: r.headers.get('content-security-policy') || '', b: Buffer.from(await r.arrayBuffer()) }; }, m = await get('/app/vela.webmanifest'), j = JSON.parse(m.b); assert.equal(m.t, 'application/manifest+json');
  for (const i of j.icons) { const r = await get(i.src); assert.equal(r.t, 'image/png'); assert.equal(`${r.b.readUInt32BE(16)}x${r.b.readUInt32BE(20)}`, i.sizes); } assert.match((await get('/sw.js')).t, /javascript/); for (const f of ['/app/icon-180.png', '/app/badge.png']) assert.equal((await get(f)).s, 200);
  const p = await get('/'), tv = await get('/tv'); assert.match(p.b.toString(), /rel="manifest"/); assert.match(p.csp, /worker-src 'self'/); assert.doesNotMatch(tv.b.toString(), /rel="manifest"/);
});

test('the TV app hands out every picture, script and recording it is packed with', () => {
  const root = path.join(__dirname, '..'), java = fs.readFileSync(path.join(root, 'android/app/src/main/java/tv/vela/app/Page.java'), 'utf8');
  const rules = [...java.matchAll(/p\.matches\("(\/(?:app|voice|film|img)\/[^"]+)"\)/g)].map(m => new RegExp('^' + m[1].replaceAll('\\\\', '\\') + '$')); assert.ok(rules.length >= 5);
  const packed = { app: /^(?!sw\.).*\.js$/, img: /\.(jpg|webp)$/, voice: /./ };
  for (const d in packed) { const all = fs.readdirSync(path.join(root, d)).filter(f => packed[d].test(f)); assert.ok(all.length); assert.deepEqual(all.filter(f => !rules.some(r => r.test(`/${d}/${f}`))), []); }
});
