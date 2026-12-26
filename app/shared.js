/* The family record and the only ways it can change. Runs in the browser and on the server.
   Devices never send whole records. They send groups of small operations, and the server applies
   each group completely or not at all. Screen time is sent as "add n seconds", so two TVs add up. */
(function (root, make) {
  if (typeof module === 'object' && module.exports) module.exports = make();
  else root.VelaShared = make();
})(typeof self === 'object' ? self : this, function () {
  const clone = x => JSON.parse(JSON.stringify(x));
  class Refused extends Error { constructor(code, msg) { super(msg); this.code = code; } }
  const no = (code, msg) => { throw new Refused(code, msg); };
  const bad = () => no('invalid', 'That change was not understood.');
  const conflict = () => no('conflict', 'Already handled on another device.');

  const ID = /^[a-zA-Z0-9]{1,24}$/, WORD = /^[A-Za-z]{1,12}$/;
  const id = x => typeof x === 'string' && ID.test(x) ? x : bad();
  const int = (x, a, b) => Number.isInteger(x) && x >= a && x <= b ? x : bad();
  const num = (x, a, b) => Number.isFinite(x) && x >= a && x <= b ? x : bad();
  const text = (x, max) => { if (typeof x !== 'string') bad(); x = x.replace(/[\u0000-\u001f\u007f]/g, '').trim(); return x && x.length <= max ? x : bad(); };
  const one = (x, xs) => xs.includes(x) ? x : bad();

  const LOOK_WORDS = ['font', 'r', 'card', 'foc', 'nav', 'lay', 'bk', 'wl', 'clk'], LOOK_FLAGS = ['big', 'move', 'dim', 'snd'];
  const mkLook = k => ({ k, acc: -1, font: 'Theme', r: 'Theme', card: 'Medium', foc: 'Lift', nav: 'Theme', lay: 'Theme', bk: 'Theme', wl: 'Theme', clk: 'Digital', big: 0, move: 1, dim: 0, snd: 0 });
  // A wallpaper photo stays on the TV that has it, so "photo" is never part of the shared look.
  const lookOf = l => { const o = { k: l.k, acc: l.acc }; for (const f of LOOK_WORDS) o[f] = l[f]; for (const f of LOOK_FLAGS) o[f] = l[f] ? 1 : 0; return o; };
  const checkLook = l => {
    if (!l || typeof l !== 'object') bad();
    const o = { k: typeof l.k === 'string' && WORD.test(l.k) ? l.k : bad(), acc: int(l.acc, -1, 20) };
    for (const f of LOOK_WORDS) o[f] = typeof l[f] === 'string' && WORD.test(l[f]) ? l[f] : bad();
    for (const f of LOOK_FLAGS) o[f] = l[f] ? 1 : 0;
    return o;
  };

  const FIELDS = {
    n: x => text(x, 20), a: x => int(x, 0, 5), max: x => one(x, [0, 7, 12, 16]), wk: x => int(x, 0, 480), we: x => int(x, 0, 480),
    bed: x => num(x, 17, 23.75), ext: x => num(x, 0, Date.now() + 864e5), paused: Boolean, show: Boolean, cast: Boolean, canLook: Boolean,
    // Play: whether it is allowed, whether learning and family games leave screen time alone, and the minutes three rounds of learning earn each day. sug: suggestions from apps that have no age rating
    // age: 0 when a parent has not said. bible: Bible stories are shown; bfree: they leave screen time alone
    games: Boolean, free: Boolean, ffree: Boolean, bible: Boolean, bfree: Boolean, sug: Boolean, earn: x => one(x, [0, 5, 10, 15, 20]), age: x => int(x, 0, 17)
  };
  const FLAGS = ['paused', 'show', 'cast', 'canLook', 'games', 'free', 'ffree', 'bible', 'bfree', 'sug'], NEWKID = () => ({ games: true, free: false, ffree: false, bible: true, bfree: false, sug: false, earn: 0, age: 0, rounds: 0, learnt: {} });
  const LEARN = ['count', 'abc', 'spell', 'read', 'things', 'pairs', 'next', 'clock', 'robot', 'world', 'odd', 'echo', 'shop', 'bee', 'turn'], TALES = ['creation', 'noah', 'david', 'christmas'], ROUNDS = 3; // the learning games in app/games.js, and the Bible stories in app/tales.js
  const LEVELS = { count: 12, spell: 8, read: 8, things: 6, ...Object.fromEntries(TALES.map(t => [t, 2])) }, TOPS = [...LEARN, 'climb', 'dance', 'know', 'five', 'quiz', 'act', 'four', 'close']; // how far each game goes (others to 5), and the games that keep scores
  const PKG = /^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z0-9_]+){1,12}$/, pkg = x => typeof x === 'string' && x.length <= 120 && PKG.test(x) ? x : bad();
  // off, blocked and ok belong to the sample catalogue; apps holds the real Android apps this child may open; nogames the games and Bible stories a parent turned off, so a new game is on until then.
  const LISTS = ['off', 'blocked', 'ok', 'apps', 'nogames'];
  const listItem = (l, x) => l === 'off' ? text(x, 20) : l === 'apps' ? pkg(x) : id(x);
  // The family's name and how the photo frame behaves, the same on every TV. "frame" lists the photos; the pictures themselves are kept by the server.
  const HOME = { fam: '', on: 1, after: 5, every: 20, style: 'Full', clock: 1, name: 1, hours: 4, trans: 'Dissolve', pace: 'Smooth', motion: 'In', show: 'Photos', art: 'light,land,sea,bloom', frame: 'Walnut', mat: 'Ivory', wall: 'Plaster', label: 1, hist: 1 }, FLAG = x => x ? 1 : 0;
  const HOMES = { fam: x => x === '' ? '' : text(x, 24), on: FLAG, clock: FLAG, name: FLAG, after: x => one(x, [1, 3, 5, 10, 15, 30]), every: x => one(x, [10, 20, 45, 120]), hours: x => one(x, [1, 2, 4, 8]), style: x => one(x, ['Full', 'Float', 'Mat', 'Gallery', 'Trio', 'Salon', 'Shelf', 'Split', 'Prints', 'Collage', 'Mosaic', 'Film', 'Magazine', 'Mixed']),
    trans: x => one(x, ['Dissolve', 'Dip', 'Zoom', 'Glide', 'Push', 'Rise', 'Wipe', 'Curtain', 'Page', 'Flip', 'Stack', 'Assemble', 'Surprise', 'None']), pace: x => one(x, ['Calm', 'Smooth', 'Quick']), motion: x => one(x, ['Still', 'In', 'Out', 'Pan', 'Drift', 'Mixed']),
    show: x => one(x, ['Photos', 'Art', 'Both']), art: x => typeof x === 'string' && x.length <= 200 && /^([a-z]{1,12}(,[a-z]{1,12})*)?$/.test(x) ? x : bad(), label: FLAG, hist: FLAG,
    frame: x => typeof x === 'string' && WORD.test(x) ? x : bad(), mat: x => typeof x === 'string' && WORD.test(x) ? x : bad(), wall: x => typeof x === 'string' && WORD.test(x) ? x : bad() };
  const WORK = /^[\w.-]{1,24}$/; // a work in app/art.js, by its museum number
  const fix = d => { d.home = { ...HOME, ...d.home }; d.frame ??= []; d.picks ??= []; d.tvapps ??= {}; d.best ??= {}; d.parents ??= []; d.rules ??= []; for (const k of d.kids) { k.apps ??= []; k.nogames ??= []; for (const [f, x] of Object.entries(NEWKID())) k[f] ??= x; } return d; }; // records made before real apps existed

  /* What parents have blocked, or marked as always fine: one video or show, everything from one channel, or titles with a word in them. "who" is one
     child, or '' for all. The most exact rule wins: a video before its channel, a channel before a word, one child's own before everybody's. So one good
     video can be allowed from a blocked channel. Policy.java does the same on the TV; keep the two alike. */
  const plain = x => { x = String(x ?? '').normalize('NFKC').toLowerCase(); return x.replace(/[^\p{L}\p{N}\p{M}]+/gu, ' ').trim() || x.trim(); };
  const suits = (r, x) => r.by === 'word' ? (' ' + plain(x.t) + ' ').includes(' ' + plain(r.v) + ' ') : r.by === 'channel' ? !!x.c && plain(x.c) === plain(r.v) : !!x.t && plain(x.t) === plain(r.v) && (r.c || x.c ? plain(x.c) === plain(r.c) : x.p === r.p);
  const ruling = (rules, kid, x) => { for (const by of ['title', 'channel', 'word']) for (const who of [kid, '']) { const r = rules.find(r => r.by === by && r.who === who && suits(r, x)); if (r) return r; } };
  const sameRule = (a, b) => a.by === b.by && a.who === b.who && plain(a.v) === plain(b.v) && (a.by !== 'title' || plain(a.c) === plain(b.c) && (!!a.c || a.p === b.p));
  const words = (x, max) => typeof x === 'string' && x.length <= max && !/[\u0000-\u001f\u007f]/.test(x) ? x.trim() : bad();

  /* The first parent is "adult", and has been since before there could be more. Others are listed in "parents". All of them use the same PIN and sign-in;
     what each has of their own is a name, a picture, a look and their place in what they watch. */
  const PARENTS = 5, adults = d => [['adult', d.adult], ...(d.parents || []).map(p => [p.id, p])], adult = (d, i) => adults(d).find(x => x[0] === i)?.[1];
  const newDoc = day => ({ day, adult: { n: 'Parents', a: 0, look: mkLook('clear') }, parents: [], kids: [], req: [], saved: [], prog: { adult: {} }, tvapps: {}, home: { ...HOME }, frame: [], picks: [], rules: [], best: {} });

  /* What changed between two copies. "main" must arrive promptly and in one piece; "meter" is the
     running count of minutes and playback positions, which can be collected and sent less often. */
  function diff(a, b) {
    const main = [], meter = [], same = (x, y) => JSON.stringify(x) === JSON.stringify(y), get = (d, i) => d.kids.find(k => k.id === i);
    for (const k of a.kids) if (!get(b, k.id)) main.push(['kiddel', k.id]);
    for (const k of b.kids) {
      let o = get(a, k.id);
      if (!o) {
        main.push(['kidadd', { id: k.id, n: k.n, a: k.a, max: k.max, wk: k.wk, we: k.we, bed: k.bed, look: lookOf(k.look) }]);
        o = Object.assign(clone(k), { off: [], blocked: [], ok: [], apps: [], nogames: [], tasks: [], used: 0, bonus: 0, ext: 0, paused: false, show: false, cast: true, canLook: true, ...NEWKID() });
      }
      for (const f in FIELDS) { const [x, y] = FLAGS.includes(f) ? [!!o[f], !!k[f]] : [o[f], k[f]]; if (x !== y) main.push(['set', k.id, f, y]); }
      if (k.bonus !== o.bonus) main.push(['bonus', k.id, k.bonus - o.bonus]);
      if (k.used > o.used) meter.push(['used', k.id, k.used - o.used, b.day]);
      // A finished round of a learning game. The record that counts works out the reward, so a TV cannot give itself time.
      for (const g in k.learnt || {}) { const n = k.learnt[g], w = o.learnt?.[g]; for (let i = w?.n || 0; i < n.n; i++) main.push(['learn', k.id, g, n.l, n.last || 0, b.day]); }
      for (const l of LISTS) {
        for (const x of k[l]) if (!o[l].includes(x)) main.push(['add', k.id, l, x]);
        for (const x of o[l]) if (!k[l].includes(x)) main.push(['del', k.id, l, x]);
      }
      for (const t of o.tasks) if (!k.tasks.some(x => x.id === t.id)) main.push(['taskdel', k.id, t.id]);
      for (const t of k.tasks) {
        const p = o.tasks.find(x => x.id === t.id);
        if (!p || p.t !== t.t || p.m !== t.m) main.push(['task', k.id, { id: t.id, t: t.t, m: t.m }]);
        if (p ? p.s !== t.s : t.s !== 'todo') main.push(['state', k.id, t.id, p ? p.s : 'todo', t.s]);
      }
      if (!same(lookOf(o.look), lookOf(k.look))) main.push(['look', k.id, lookOf(k.look)]);
    }
    for (const p of a.parents || []) if (!adult(b, p.id)) main.push(['pdel', p.id]);
    // Scores: best[game][person] = { s: highest score, w: games won }
    for (const g in b.best || {}) for (const w in b.best[g]) { if (!adult(b, w) && !get(b, w)) continue; const n = b.best[g][w], o = a.best?.[g]?.[w] || { s: 0, w: 0 }; if (n.s > o.s || n.w > o.w) main.push(['score', w, g, n.s, Math.min(50, Math.max(0, n.w - o.w))]); }
    for (const [i, p] of adults(b)) {
      const o = adult(a, i); if (!o) { main.push(['padd', { id: i, n: p.n, a: p.a, look: lookOf(p.look) }]); continue; }
      for (const f of ['n', 'a']) if (o[f] !== p[f]) main.push(['pset', i, f, p[f]]);
      if (!same(lookOf(o.look), lookOf(p.look))) main.push(['look', i, lookOf(p.look)]);
    }
    for (const f in HOME) if (a.home && b.home && a.home[f] !== b.home[f]) main.push(['home', f, b.home[f]]);
    for (const x of b.picks || []) if (!(a.picks || []).includes(x)) main.push(['pick', x, 1]);
    for (const x of a.picks || []) if (!(b.picks || []).includes(x)) main.push(['pick', x, 0]);
    const ru = d => d.rules || []; for (const r of ru(a)) if (!ru(b).some(x => x.id === r.id)) main.push(['ruledel', r.id]);
    for (const r of ru(b)) if (!ru(a).some(x => x.id === r.id)) main.push(['rule', r]);
    const sv = d => d.saved.map(s => ({ n: s.n, l: lookOf(s.l) }));
    if (!same(sv(a), sv(b))) main.push(['saved', sv(b)]);
    for (const r of a.req) if (!b.req.some(x => x.id === r.id) && get(b, r.k)) main.push(['reqdel', r.id]);
    for (const r of b.req) if (!a.req.some(x => x.id === r.id)) main.push(['req', { id: r.id, k: r.k, t: r.t, v: r.v }]);
    for (const w in b.prog) {
      if (!adult(b, w) && !get(b, w)) continue;
      for (const t in b.prog[w]) { const v = Math.round(b.prog[w][t] * 1e5) / 1e5; if (Math.round((a.prog[w]?.[t] || 0) * 1e5) / 1e5 !== v) meter.push(['prog', w, t, v]); }
    }
    return { main, meter };
  }

  /* Without the parent PIN a TV may only count time, keep its place, ask, report a finished task and change looks. */
  function allowed(op, doc) {
    const [t, k, x, y, z] = op, child = doc.kids.find(c => c.id === k);
    if (t === 'used' || t === 'prog' || t === 'saved' || t === 'device' || t === 'learn' || t === 'score') return true;
    if (t === 'req') return k?.t === 'title' || k?.t === 'app' || k?.v === 15;
    if (t === 'state') return y === 'todo' && z === 'wait';
    if (t === 'look') return !!adult(doc, k) || !!child?.canLook;
    return false;
  }

  /* Applies one group and returns the new record. Throws, leaving the old one untouched, if any part is refused. */
  function apply(doc, ops, ctx = {}) {
    if (!Array.isArray(ops) || !ops.length || ops.length > 400) bad();
    const d = clone(doc), kid = i => d.kids.find(k => k.id === i) || no('conflict', 'That profile was removed on another device.');
    for (const op of ops) {
      if (!Array.isArray(op)) bad();
      if (ctx.locked && !allowed(op, d)) no('locked', 'Enter the parent PIN again.');
      const [t, a, b, c, e] = op;
      if (t === 'set') { if (!Object.hasOwn(FIELDS, b)) bad(); kid(a)[b] = FIELDS[b](c); }
      else if (t === 'bonus') { const k = kid(a); k.bonus = Math.max(-1440, Math.min(1440, k.bonus + int(b, -1440, 1440))); }
      else if (t === 'used') {
        const k = kid(a); num(b, 0, 86400);
        if (c === d.day) k.used = Math.min(86400, k.used + b);
        else if (c === ctx.yesterday) k.hist[5] = Math.min(1440, k.hist[5] + Math.round(b / 60)); // counted offline before midnight
      }
      else if (t === 'learn') { // kid, game, level reached, stars, day
        const k = kid(a), was = (k.learnt ??= {})[one(b, [...LEARN, ...TALES])], [, , , , , on] = op; int(c, 1, LEVELS[b] || 5); int(e, 0, 3); k.learnt[b] = { l: c, s: Math.max(was?.s || 0, e), n: Math.min(1e6, (was?.n || 0) + 1), last: e };
        if (on === d.day && e > 0) { k.rounds = Math.min(500, (k.rounds || 0) + 1); if (k.rounds === ROUNDS && k.earn) give(k, k.earn, d.day); }
      }
      else if (t === 'score') { // person, game, score, games won: only the best score is kept
        if (!adult(d, a)) kid(a); one(b, TOPS); int(c, 0, 99999); int(e, 0, 50); const g = (d.best ??= {})[b] ??= {}, o = Object.hasOwn(g, a) ? g[a] : { s: 0, w: 0 }; g[a] = { s: Math.max(o.s, c), w: Math.min(1e6, o.w + e) };
      }
      else if (t === 'add') { one(b, LISTS); const l = kid(a)[b], v = listItem(b, c); if (!l.includes(v)) { if (l.length >= 500) bad(); l.push(v); } }
      else if (t === 'del') { one(b, LISTS); const k = kid(a); k[b] = k[b].filter(x => x !== c); }
      else if (t === 'task') {
        const k = kid(a), n = { id: id(b?.id), t: text(b.t, 60), m: int(b.m, 5, 120) }, o = k.tasks.find(x => x.id === n.id);
        if (o) Object.assign(o, n); else { if (k.tasks.length >= 30) no('limit', 'A child can have up to 30 tasks.'); k.tasks.push({ ...n, s: 'todo' }); }
      }
      else if (t === 'taskdel') { const k = kid(a); k.tasks = k.tasks.filter(x => x.id !== b); }
      else if (t === 'state') { const o = kid(a).tasks.find(x => x.id === b); one(e, ['todo', 'wait', 'done']); if (!o || o.s !== c) conflict(); o.s = e; }
      else if (t === 'look') { const l = checkLook(b); (adult(d, a) || kid(a)).look = l; }
      else if (t === 'home') { if (!Object.hasOwn(HOMES, a)) bad(); d.home = { ...HOME, ...d.home, [a]: HOMES[a](b) }; }
      else if (t === 'pick') { // a favourite artwork
        if (typeof a !== 'string' || !WORK.test(a)) bad(); const l = (d.picks || []).filter(x => x !== a); if (b) { if (l.length >= 300) no('limit', 'You can keep up to 300 favourites.'); l.push(a); } d.picks = l;
      }
      else if (t === 'rule') {
        const r = { id: id(a?.id), act: one(a.act, ['block', 'ok']), by: one(a.by, ['title', 'channel', 'word']), v: words(a.v, 300), c: '', p: '', who: a.who === '' ? '' : kid(a.who).id, from: id(a.from) };
        if (!plain(r.v)) bad(); if (r.by === 'title') { r.c = words(a.c, 200); r.p = pkg(a.p); } d.rules = (d.rules || []).filter(x => x.id !== r.id && !sameRule(x, r));
        if (d.rules.length >= 500) no('limit', 'You can keep up to 500 rules. Remove some first.'); d.rules.push(r);
      }
      else if (t === 'ruledel') { d.rules = (d.rules || []).filter(x => x.id !== a); }
      else if (t === 'saved') { if (!Array.isArray(a) || a.length > 30) no('limit', 'You can save up to 30 looks.'); d.saved = a.map(s => ({ n: text(s?.n, 40), l: checkLook(s.l) })); }
      else if (t === 'kidadd') {
        id(a?.id); if (adult(d, a.id) || d.kids.some(k => k.id === a.id)) conflict();
        if (d.kids.length >= (ctx.maxKids ?? 1e3)) no('limit', `Your plan covers ${ctx.maxKids} children.`);
        const k = { id: a.id }; for (const f of ['n', 'a', 'max', 'wk', 'we', 'bed']) k[f] = FIELDS[f](a[f]);
        d.kids.push(Object.assign(k, { used: 0, bonus: 0, ext: 0, paused: false, show: false, cast: true, canLook: true, ...NEWKID(), off: [], blocked: [], ok: [], apps: [], nogames: [], tasks: [], hist: [0, 0, 0, 0, 0, 0], look: checkLook(a.look) }));
      }
      else if (t === 'padd') {
        id(a?.id); if (adult(d, a.id) || d.kids.some(k => k.id === a.id)) conflict(); d.parents ??= [];
        if (d.parents.length >= PARENTS) no('limit', `A family can have up to ${PARENTS + 1} parents.`);
        d.parents.push({ id: a.id, n: FIELDS.n(a.n), a: FIELDS.a(a.a), look: checkLook(a.look) });
      }
      else if (t === 'pset') { const p = adult(d, a) || no('conflict', 'That profile was removed on another device.'); if (b !== 'n' && b !== 'a') bad(); p[b] = FIELDS[b](c); }
      else if (t === 'pdel') { if (!d.parents?.some(p => p.id === a)) conflict(); d.parents = d.parents.filter(p => p.id !== a); delete d.prog[a]; for (const g in d.best) delete d.best[g][a]; }
      else if (t === 'kiddel') { kid(a); d.kids = d.kids.filter(k => k.id !== a); d.req = d.req.filter(r => r.k !== a); d.rules = (d.rules || []).filter(r => r.who !== a); delete d.prog[a]; for (const g in d.best) delete d.best[g][a]; }
      else if (t === 'req') {
        kid(a?.k); const r = { id: id(a.id), k: a.k, t: one(a.t, ['title', 'time', 'app']), v: a.t === 'title' ? id(a.v) : a.t === 'app' ? pkg(a.v) : int(a.v, 5, 120) };
        if (!d.req.some(x => x.k === r.k && x.t === r.t && x.v === r.v)) { if (d.req.length >= 50) no('limit', 'There are too many requests waiting.'); d.req.push(r); }
      }
      else if (t === 'reqdel') { if (!d.req.some(r => r.id === a)) conflict(); d.req = d.req.filter(r => r.id !== a); }
      else if (t === 'device') { // a TV lists its own apps and says whether its app guard is on
        if (!Array.isArray(a?.apps) || a.apps.length > 300) bad();
        const list = a.apps.map(x => ({ p: pkg(x?.p), n: text(x.n, 60) })); if (ctx.device) d.tvapps[ctx.device] = { apps: list, guard: !!a.guard, ...(a.titles ? { titles: true } : {}) }; // left out when false: older TV apps compare what they sent
      }
      else if (t === 'prog') {
        if (!adult(d, a)) kid(a); id(b); num(c, 0, 1);
        const p = Object.hasOwn(d.prog, a) ? d.prog[a] : d.prog[a] = {};
        if (!Object.hasOwn(p, b) && Object.keys(p).length >= 2000) bad(); p[b] = c;
      }
      else bad();
    }
    return d;
  }

  /* Extra minutes for one child, from a parent or a reward. Someone who has gone over their time gets all of the new minutes. */
  function give(k, m, day) {
    const lim = () => ([0, 6].includes(new Date(day + 'T12:00:00Z').getUTCDay()) ? k.we : k.wk) + k.bonus;
    if (m > 0 && lim() * 60 < k.used) k.bonus += Math.ceil(k.used / 60 - lim()); k.bonus += m; if (lim() < 0) k.bonus -= lim(); k.bonus = Math.max(-1440, Math.min(1440, k.bonus));
  }
  const next = day => new Date(Date.parse(day + 'T12:00:00Z') + 864e5).toISOString().slice(0, 10);
  /* Starts a new day: yesterday joins the history, time and extras reset, finished tasks open again. */
  function rollover(doc, today) {
    if (doc.day >= today) return doc;
    const d = clone(doc); let n = 0;
    while (d.day < today && n++ < 7) {
      for (const k of d.kids) { k.hist = [...k.hist.slice(1), Math.round(k.used / 60)]; k.used = 0; k.bonus = 0; k.rounds = 0; for (const t of k.tasks) if (t.s === 'done') t.s = 'todo'; }
      d.day = next(d.day);
    }
    d.day = today; return d;
  }
  return { HOMES, LEARN, TALES, LEVELS, TOPS, ROUNDS, fix, give, plain, ruling, sameRule, adults, adult, clone, diff, apply, rollover, newDoc, mkLook, lookOf, Refused, next };
});
