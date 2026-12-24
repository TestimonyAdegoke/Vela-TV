/* Haven, the app a family runs its home with (chores, calendar, shopping, rewards). A parent connects it once with a short code
   from Haven's Screens page. From then on this server fetches the home's board for the family's TVs and phones, passes on what
   they do there, and adds the TV time that chores and treats earn to a child's day.
   Settings (environment): HAVEN_URL, the address of Haven. Without it none of this shows. VELA_KEY, a secret for keeping the
   connection's token unreadable in the database; without it one is made from DATABASE_URL, and changing that address then means
   connecting again. */
const crypto = require('node:crypto');
const AT = (process.env.HAVEN_URL || '').replace(/\/+$/, ''); // only ever from the settings, so nobody can point this server elsewhere
const EVERY = 6e4, OPEN = 15e3; // how old the board may get, and while somebody is looking at it

module.exports = ({ Push, need, parent, limit, load, store, db, tx, Fail, str, today, isOpen, V, MIN }) => {
  const key = () => crypto.createHash('sha256').update('vela-haven:' + (process.env.VELA_KEY || process.env.DATABASE_URL)).digest();
  const seal = x => { const iv = crypto.randomBytes(12), c = crypto.createCipheriv('aes-256-gcm', key(), iv), b = Buffer.concat([c.update(x), c.final()]); return Buffer.concat([iv, c.getAuthTag(), b]).toString('base64url'); };
  const open = x => { try { const b = Buffer.from(x, 'base64url'), d = crypto.createDecipheriv('aes-256-gcm', key(), b.subarray(0, 12)); d.setAuthTag(b.subarray(12, 28)); return d.update(b.subarray(28)) + d.final(); } catch { throw new Fail(409, 'Connect Haven again.', 'disconnected'); } };

  async function call(path, token, body) {
    if (!AT) throw new Fail(404, 'Haven is not set up yet.', 'haven');
    let r, j; try {
      r = await fetch(`${AT}/api/screens/${path}`, { method: body ? 'POST' : 'GET', redirect: 'error', signal: AbortSignal.timeout(9e3), headers: { ...(token ? { Authorization: 'Bearer ' + token } : {}), ...(body ? { 'Content-Type': 'application/json' } : {}) }, body: body && JSON.stringify(body) });
      const t = await r.text(); if (t.length > 5e5) throw 0; j = JSON.parse(t);
    } catch { throw new Fail(502, 'Haven did not answer. Try again in a moment.', 'away'); }
    if (r.ok) return j; if (r.status >= 500) throw new Fail(502, 'Haven had a problem. Try again in a moment.', 'away');
    throw new Fail(409, str(j.error, 300) || 'Haven could not do that.', str(j.code, 40));
  }
  const board = b => { if (!b?.household || ['people', 'todos', 'events', 'shopping', 'treats', 'waiting', 'time', 'shares'].some(k => !Array.isArray(b[k]))) throw new Fail(502, 'Haven did not answer. Try again in a moment.', 'away'); return b; };
  const lost = (account, token) => db.run('UPDATE havens SET lost=TRUE, v=$1 WHERE account=$2 AND token=$3', Date.now(), account, token);

  /* TV time. Haven says how many minutes each decision gives in all; what was already given is remembered here, so only the
     difference is added. Nothing counts twice, and a chore that is reopened takes its minutes back, unless that day is over. */
  async function giveTime(t, a, people, b) {
    if (!b.time.length) return; const had = new Map((await t.all('SELECT * FROM haven_time WHERE account=$1 AND entry=ANY($2)', a.id, b.time.map(e => str(e.id, 60)))).map(x => [x.entry, x]));
    const doc = V.clone(V.rollover(a.doc, today(a.tz))); let n = 0;
    for (const e of b.time) {
      const id = str(e.id, 60), h = had.get(id), kid = h?.kid ?? doc.kids.find(k => people[k.id] === e.who)?.id, m = Number.isInteger(e.minutes) ? Math.max(-480, Math.min(480, e.minutes)) : 0, more = m - (h?.minutes || 0);
      if (!id || !kid || !more) continue; const k = doc.kids.find(k => k.id === kid); if (k && (!h || more * h.minutes >= 0 || h.day === doc.day)) { V.give(k, more, doc.day); n++; }
      await t.run('INSERT INTO haven_time(account,entry,kid,minutes,day) VALUES($1,$2,$3,$4,$5) ON CONFLICT(account,entry) DO UPDATE SET minutes=$4, day=$5', a.id, id, kid, m, doc.day);
    }
    if (n) await store(t, a, doc);
  }
  /* Keeps a board that was asked for at "since". An answer that was overtaken by a newer one is dropped. */
  const keep = async (account, token, b, since) => { const tell = []; await tx(async t => {
    const a = await load(t, account, true), h = await t.one('SELECT token,people,asof,board::text AS was FROM havens WHERE account=$1 FOR UPDATE', account); if (!h || h.token !== token || h.asof > since) return;
    const now = JSON.stringify(b); await t.run('UPDATE havens SET board=$1, asof=$2, good=$3, lost=FALSE, v=CASE WHEN $4 THEN $3 ELSE v END WHERE account=$5', now, since, Date.now(), now !== h.was, account);
    await giveTime(t, a, h.people, b);
    const old = new Set(JSON.parse(h.was).waiting.map(w => w.id)), name = id => { const i = Object.keys(h.people).find(k => h.people[k] === id); return a.doc.kids.find(k => k.id === i)?.n || b.people.find(p => p.id === id)?.name || 'Someone'; };
    for (const w of b.waiting) if (!old.has(w.id)) tell.push({ kind: w.treat ? 'ask' : 'done', tag: 'haven-' + w.id, go: 'over', title: `${name(w.who)} ${w.treat ? 'would like' : 'finished'}: ${str(w.title, 200)}`, body: w.treat ? `Uses ${str(w.text, 60)}` : `Earns ${str(w.text, 60)}` });
  }); await Push.send(account, tell); };
  /* Called while devices ask for news. The first one to find the board old fetches it for everybody. */
  async function refresh(s, looking) {
    const now = Date.now(); if (!AT || !s.hv || now - s.hc < (looking ? OPEN : EVERY)) return false;
    const h = await db.one('UPDATE havens SET checked=$1 WHERE account=$2 AND checked=$3 AND NOT lost RETURNING token', now, s.account, s.hc); if (!h) return false;
    try { await keep(s.account, h.token, board(await call('board', open(h.token))), now); } catch (e) { if (e.code === 'disconnected') await lost(s.account, h.token); else if (!(e instanceof Fail)) throw e; }
    return true;
  }
  const view = async (t, account) => { const h = AT && await t.one('SELECT board,people,good,lost FROM havens WHERE account=$1', account); return h ? { board: h.board, people: h.people, at: h.good, lost: h.lost } : null; };

  /* A first guess at who is who, by first name. A parent can change it. */
  function guess(doc, b) {
    const first = n => String(n).trim().split(/\s+/)[0].toLowerCase(), out = {}, free = new Set(b.people.map(p => p.id)), take = (i, p) => { if (p && free.has(p.id)) { out[i] = p.id; free.delete(p.id); } }, kids = b.people.filter(p => p.role === 'CHILD');
    const adults = V.adults(doc), grown = b.people.filter(p => p.role !== 'CHILD');
    for (const k of doc.kids) take(k.id, kids.find(p => first(p.name) === first(k.n))); for (const [i, p] of adults) take(i, grown.find(x => first(x.name) === first(p.n)));
    if (doc.kids.length === 1 && kids.length === 1) take(doc.kids[0].id, kids[0]); if (adults.length === 1 && !out.adult) take('adult', grown.find(p => p.id === b.connectedBy)); return out;
  }
  const DO = { done: 'id', start: 'id', todo: 'id', claim: 'id', bought: 'id', unbought: 'id', treat: 'id', approve: 'id', decline: 'id', buy: 'name', add: 'title' };

  return { on: !!AT, refresh, view, api: {
    async 'haven/connect'({ s, body }) {
      need(s, 'phone'); parent(s); await limit('haven:' + s.account, 15, 15 * MIN); const since = Date.now(), r = await call('connect', '', { code: str(body.code, 20), name: 'Vela' }), b = board(r.board), token = seal(str(r.token, 200));
      await tx(async t => { const a = await load(t, s.account, true); await t.run('INSERT INTO havens(account,token,board,people,v,checked,good,asof) VALUES($1,$2,$3,$4,$5,$5,$5,$6) ON CONFLICT(account) DO UPDATE SET token=$2, board=$3, people=$4, v=$5, checked=$5, good=$5, asof=$6, lost=FALSE', a.id, token, JSON.stringify(b), JSON.stringify(guess(a.doc, b)), Date.now(), since); });
      return { ok: true };
    },
    /* Which person in Haven a profile here belongs to. '' for nobody. */
    async 'haven/people'({ s, body }) {
      parent(s); const who = str(body.who, 24), id = str(body.id, 60);
      return tx(async t => {
        const a = await load(t, s.account, true), h = await t.one('SELECT board,people FROM havens WHERE account=$1 FOR UPDATE', a.id); if (!h) throw new Fail(404, 'Haven is not connected.', 'haven');
        const all = [...V.adults(a.doc).map(x => x[0]), ...a.doc.kids.map(k => k.id)]; if (!all.includes(who) || id && !h.board.people.some(p => p.id === id)) throw new Fail(400, 'That person is no longer in this home.', 'people');
        const people = Object.fromEntries(Object.entries(h.people).filter(([k, x]) => k !== who && x !== id && all.includes(k))); if (id) people[who] = id;
        await t.run('UPDATE havens SET people=$1, v=$2 WHERE account=$3', JSON.stringify(people), Date.now(), a.id); await giveTime(t, a, people, h.board); return { ok: true };
      });
    },
    /* Does one thing in Haven for one person. Haven checks what that person may do. Here we check that whoever holds the remote may
       speak for them: without the PIN, only a person's own notes, notes for anyone, shopping, and a child asking for a treat. */
    async 'haven/act'({ s, body }) {
      need(s); await limit('havenact:' + s.account, 300, 10 * MIN); const what = str(body.do, 12), field = Object.hasOwn(DO, what) && DO[what]; if (!field) throw new Fail(400, 'That was not understood.', 'invalid');
      const [a, h] = await Promise.all([load(db, s.account), db.one('SELECT token,board,people,lost FROM havens WHERE account=$1', s.account)]); if (!h || h.lost) throw new Fail(409, 'Connect Haven again.', 'disconnected');
      const kid = a.doc.kids.find(k => k.id === body.as), who = kid || V.adult(a.doc, body.as), me = who && Object.hasOwn(h.people, body.as) && h.people[body.as]; if (!me) throw new Fail(409, `Choose who ${who ? who.n : 'you are'} in Haven first. Open Vela on your phone, then Account.`, 'people');
      const note = h.board.todos.find(x => x.id === body.id), mine = note?.who === me, free = note && !note.who;
      if (kid ? ['approve', 'decline', 'add'].includes(what) : what === 'treat') throw new Fail(403, 'A parent does that.', 'locked');
      if (!isOpen(s) && !(({ done: mine || free, start: mine || free, todo: mine, claim: free, bought: 1, unbought: 1, buy: 1, treat: kid })[what])) throw new Fail(403, 'Enter the parent PIN again.', 'locked');
      const since = Date.now(), ask = { do: what, as: me, key: str(body.key, 60), [field]: str(body[field], 220), ...(what === 'add' ? { who: body.who ? str(body.who, 60) : null, minutes: Number.isInteger(body.minutes) ? body.minutes : 0 } : {}) };
      try { const r = await call('act', open(h.token), ask); await keep(s.account, h.token, board(r.board), since); return { ok: true, message: str(r.message, 300) }; }
      catch (e) { if (e.code === 'disconnected') await lost(s.account, h.token); throw e; }
    },
    async 'haven/disconnect'({ s }) {
      need(s, 'phone'); parent(s); const h = await db.one('DELETE FROM havens WHERE account=$1 RETURNING token', s.account);
      if (h) try { await call('disconnect', open(h.token), {}); } catch { } // gone here either way
      return { ok: true };
    }
  } };
};
