/* What children watch: a history the TVs send, and what parents say to each other about it.
   Only parents may read either one. What is blocked is part of the family record instead (app/shared.js, "rules"),
   because a TV must know it even with no internet. History is kept for 30 days, and only for children. */
const DAYS = 30, TAGS = ['scary', 'grown', 'words', 'ask', 'with', 'great'];

module.exports = ({ Push, need, parent, limit, load, db, tx, Fail, str, uid, V, MIN, DAY }) => {
  const clean = (x, max) => (typeof x === 'string' ? x : '').replace(/[\u0000-\u001f\u007f\u200b-\u200f\u202a-\u202e\u2066-\u2069]+/g, ' ').trim().slice(0, max);
  const PKG = /^[A-Za-z][\w.]{2,119}$/, show = x => ({ t: clean(x?.t, 300), c: clean(x?.c, 200), p: PKG.test(str(x?.p, 120)) ? x.p : '' });
  const adult = (a, x) => { const i = str(x, 24); if (!V.adult(a.doc, i)) throw new Fail(409, 'Choose who you are first.', 'who'); return i; };
  const heard = (t, account) => t.run('UPDATE accounts SET wv=wv+1 WHERE id=$1', account); // makes the other parent's phone look again
  const tidy = () => db.run('DELETE FROM watched WHERE at<$1', Date.now() - DAYS * DAY);

  return { tidy, forget: (t, account, kids) => t.run('DELETE FROM watched WHERE account=$1 AND NOT kid=ANY($2)', account, kids), api: {
    /* From a TV. Each item has an id and its time so far, so sending one twice, or again with more, never counts double. Anything odd is left out,
       not refused, or one bad item would hold up all that follow. */
    async 'watch/add'({ s, body }) {
      need(s, 'tv'); await limit('watchadd:' + s.account, 400, 10 * MIN); const a = await load(db, s.account), now = Date.now(); if (!a.doc.home.hist) return { ok: true };
      const rows = new Map(); for (const x of (Array.isArray(body.items) ? body.items : []).slice(0, 100)) {
        const w = show(x), id = str(x?.id, 40); if (!/^[\w-]{8,40}$/.test(id) || !w.p || !a.doc.kids.some(k => k.id === x.kid) || !Number.isFinite(x.at) || x.at > now + DAY || x.at < now - DAYS * DAY || !Number.isFinite(x.s) || x.s < 0) continue;
        const was = rows.get(id); rows.set(id, { id, kid: x.kid, at: Math.round(x.at), secs: Math.max(was?.secs || 0, Math.min(86400, Math.round(x.s))), app: w.p, t: w.t, c: w.c, held: !!x.held || !!was?.held });
      }
      const held = [...rows.values()].filter(r => r.held && r.t), had = held.length ? new Set((await db.all('SELECT id FROM watched WHERE account=$1 AND held AND id=ANY($2)', s.account, held.map(r => r.id))).map(r => r.id)) : 0;
      if (rows.size) await db.run(`INSERT INTO watched(account,id,kid,at,secs,app,t,c,held) SELECT $1, r.id, r.kid, r.at, r.secs, r.app, r.t, r.c, r.held FROM json_to_recordset($2::json) AS r(id text, kid text, at bigint, secs int, app text, t text, c text, held boolean)
        ON CONFLICT(account,id) DO UPDATE SET secs=GREATEST(watched.secs,EXCLUDED.secs), held=watched.held OR EXCLUDED.held`, s.account, JSON.stringify([...rows.values()]));
      if (had) await Push.send(s.account, held.filter(r => !had.has(r.id)).map(r => ({ kind: 'held', tag: 'held-' + r.id, go: 'watch', title: `${a.doc.kids.find(k => k.id === r.kid).n} opened a blocked video`, body: `Vela stopped “${r.t.slice(0, 120)}”.` })), s.id);
      return { ok: true };
    },
    /* The history, one line for each child, day and show, newest first; and everything parents have said. */
    async 'watch/list'({ s }) {
      parent(s); const a = await load(db, s.account);
      const [shows, remarks, seen] = await Promise.all([
        db.all(`SELECT kid, app AS p, t, c, to_char(to_timestamp(at/1000.0) AT TIME ZONE $2,'YYYY-MM-DD') AS day, SUM(secs)::int AS s, MAX(at) AS at, BOOL_OR(held) AS held FROM watched WHERE account=$1 AND at>$3 GROUP BY kid,app,t,c,day ORDER BY MAX(at) DESC LIMIT 600`, s.account, a.tz, Date.now() - DAYS * DAY),
        db.all('SELECT id,t,c,app AS p,who,tag,text,at FROM remarks WHERE account=$1 ORDER BY at DESC LIMIT 1000', s.account), db.all('SELECT who,at FROM remark_seen WHERE account=$1', s.account)]);
      return { shows, remarks, seen: Object.fromEntries(seen.map(x => [x.who, x.at])) };
    },
    async 'watch/say'({ s, body }) {
      parent(s); await limit('say:' + s.account, 200, 60 * MIN); const w = show(body), tag = body.tag ? TAGS.includes(body.tag) ? body.tag : null : '', text = clean(body.text, 300);
      if (!w.t || !w.p || tag === null || !tag && !text) throw new Fail(400, 'Write a comment or choose a tag.', 'text');
      let name; await tx(async t => {
        const a = await load(t, s.account, true), who = adult(a, body.from); name = V.adult(a.doc, who).n; if ((await t.one('SELECT COUNT(*) AS n FROM remarks WHERE account=$1', a.id)).n >= 1000) throw new Fail(403, 'There are too many comments. Remove some older ones first.', 'limit');
        await t.run('INSERT INTO remarks(id,account,t,c,app,who,tag,text,at) VALUES($1,$2,$3,$4,$5,$6,$7,$8,$9)', uid(), a.id, w.t, w.c, w.p, who, tag, text, Date.now()); await heard(t, a.id);
      });
      const said = { scary: 'Too scary', grown: 'Too grown-up', words: 'Bad language', ask: 'Ask us first', with: 'Watch together', great: 'Great choice' }[tag];
      await Push.send(s.account, [{ kind: 'say', by: body.from, tag: 'say', go: 'say', title: `${name} on “${w.t.slice(0, 70)}”`, body: [said, text].filter(Boolean).join(': ') }], s.id); return { ok: true };
    },
    async 'watch/unsay'({ s, body }) {
      parent(s); return tx(async t => { const a = await load(t, s.account, true); if (!await t.run('DELETE FROM remarks WHERE id=$1 AND account=$2 AND who=$3', str(body.id, 40), a.id, adult(a, body.from))) throw new Fail(404, 'Only the parent who wrote it can remove it.', 'conflict'); await heard(t, a.id); return { ok: true }; });
    },
    async 'watch/seen'({ s, body }) { parent(s); const a = await load(db, s.account); await db.run('INSERT INTO remark_seen(account,who,at) VALUES($1,$2,$3) ON CONFLICT(account,who) DO UPDATE SET at=$3', a.id, adult(a, body.from), Date.now()); return { ok: true }; },
    async 'watch/clear'({ s }) { parent(s); await db.run('DELETE FROM watched WHERE account=$1', s.account); return { ok: true }; }
  } };
};
