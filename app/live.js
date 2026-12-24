/* Connects the interface in index.html to the account server: sign-in, TV pairing, live sync, offline catch-up.
   Loaded only on pages the server sends. Without it index.html is the stand-alone preview. */
window.VelaLive = (() => {
  const V = window.VelaShared, mode = window.VELA.mode, tv = mode === 'tv', KEY = 'vela-live-' + mode;
  const cid = crypto.getRandomValues(new Uint32Array(2)).join('');
  const N = window.VelaNative; let X, shadow, out = [], rev = 0, me = 'adult', ph = {}, busy = 0, again = 0, timer, hv = null, pend = [], acting = 0, wait = 0, linked = 0, offline = 0, dirty = 0, unlocked = 0, mark = '', asking = 0, askedAt = 0, touched = Date.now(), asked = 0, gen = 0, doubt = 0, wv = 0, wt = null, wAt = 0, wBusy = 0;

  const ME = 'vela-me'; // which parent uses this phone or computer
  async function api(name, body = {}) {
    let r; try { r = await fetch('/api/' + name, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Vela': mode }, body: JSON.stringify(body) }); }
    catch { throw Object.assign(new Error(tv ? 'No connection. Try again when the TV is online.' : 'No connection. Check your internet and try again.'), { code: 'offline' }); }
    const j = await r.json().catch(() => ({})); if (!r.ok) throw Object.assign(new Error(j.error || 'Something went wrong. Try again.'), { code: j.code });
    return j;
  }

  /* ---------- Record to screen, screen to record ---------- */
  const all = S => [...V.adults(S), ...S.kids.map(k => [k.id, k])], grown = id => !!V.adult(X.S, id);
  const build = (doc, acct) => {
    doc = V.fix(V.clone(doc)); const known = l => ({ ...l, k: X?.LOOKS[l.k] || !X ? l.k : 'clear' });
    const S = { v: 1, v4: 1, me, pin: '', fast: 0, draft: X?.S.draft || '', day: doc.day, adult: doc.adult, parents: doc.parents, kids: doc.kids, saved: doc.saved, prog: doc.prog, tvapps: doc.tvapps, home: doc.home, frame: doc.frame, picks: doc.picks, rules: doc.rules, best: doc.best, req: X ? doc.req.filter(r => r.t !== 'title' || X.byId(r.v)) : doc.req, acct, haven: hv && V.clone(hv) };
    if (S.haven) for (const p of pend) p.f(S.haven.board);
    for (const [id, p] of all(S)) {
      p.look = known(p.look); if (X && !(id in X.photo)) try { X.photo[id] = localStorage.getItem('vela-photo-' + id); } catch { }
      p.look.photo = ph[id] && X?.photo[id] ? 1 : 0;
    }
    S.prog[me] ??= {}; return S;
  };
  const shared = () => { const S = X.S; return V.fix({ ...V.clone({ day: S.day, adult: S.adult, parents: S.parents, kids: S.kids, req: S.req, saved: S.saved, prog: S.prog, tvapps: S.tvapps, home: S.home, frame: S.frame, picks: S.picks, rules: S.rules, best: S.best }) }); };
  const blank = () => build(V.newDoc(new Date().toLocaleDateString('en-CA')), { plan: 'Family', tvs: [] });
  const keep = () => { if (N) { N.record(linked ? JSON.stringify(shadow) : ''); N.profile(X.must() ? 'none' : grown(X.S.me) ? 'adult' : X.S.me); } if (tv && linked) try { localStorage.setItem(KEY, JSON.stringify({ me, ph, rev, doc: shadow, acct: X.S.acct, out, hv })); } catch { } };

  /* ---------- Outgoing changes ---------- */
  const uid = () => cid + '-' + Date.now().toString(36) + '-' + (gen++).toString(36);
  function queue() {
    const now = shared(), { main, meter } = V.diff(shadow, now); shadow = now;
    if (main.length) out.push({ id: uid(), ops: main });
    if (meter.length) {
      let g = out.at(-1); if (!g?.m || g.sent) out.push(g = { id: uid(), m: 1, ops: [] });
      for (const op of meter) { const o = g.ops.find(o => o[0] === op[0] && o[1] === op[1] && (op[0] === 'used' ? o[3] === op[3] : o[2] === op[2])); if (!o) g.ops.push(op); else if (op[0] === 'used') o[2] += op[2]; else o[3] = op[3]; }
    }
    return main.length ? 2 : meter.length ? 1 : 0;
  }
  let kept = '';
  function save() {
    if (!linked) return; const S = X.S; me = S.me; for (const [id, p] of all(S)) ph[id] = p.look.photo ? 1 : 0;
    const n = queue(), k = me + X.must() + JSON.stringify(ph); if (n || k !== kept) { kept = k; keep(); } if (n === 2) sync(); else if (n) later(15e3); relock();
  }
  const later = ms => { if (!timer || ms < wait) { clearTimeout(timer); wait = ms; timer = setTimeout(sync, ms); } };
  async function sync() {
    clearTimeout(timer); timer = 0; if (!linked) return; if (busy) { again = 1; return; }
    busy = 1; again = 0; const send = out.slice(0, 50); send.forEach(g => g.sent = 1);
    try {
      const r = await api('sync', { groups: send.map(({ id, ops }) => ({ id, ops })) }); if (!linked) return;
      out = out.filter(g => !send.includes(g)); if (offline) { offline = 0; X.toast('Back online'); }
      const no = r.results.find(x => !x.ok); if (no?.code === 'locked') { unlocked = 0; X.home(); } accept(r, !!no); if (no) X.toast(no.error);
    } catch (e) {
      if (e.code === 'auth') { ended(); return; }
      if (e.code === 'offline' && !offline) { offline = 1; X.toast(tv ? 'Offline. Changes will catch up later.' : e.message); } later(offline ? 5e3 : 15e3);
    } finally { busy = 0; if (linked && !timer && (again || out.some(g => !g.m))) sync(); }
  }

  /* ---------- Incoming changes ---------- */
  const live = () => tv ? X.v() === 'parents' : ['over', 'parents', 'tvs'].includes(X.v()); // pages that show minutes or which TVs are on
  const steady = S => JSON.stringify([S.haven && { ...S.haven, at: 0 }, S.adult, S.parents, S.saved, S.req, live() ? S.acct : S.acct.tvs.map(t => t.n), S.tvapps, S.home, S.frame, S.picks, S.rules, S.best, S.kids.map(k => ({ ...k, used: 0 }))]);
  function accept(r, force) {
    if (r.rev < rev) return; queue(); rev = r.rev; mark = r.mark; hv = r.haven || null; pend = pend.filter(p => !p.done);
    let doc = r.doc; for (const g of out) try { doc = V.apply(doc, g.ops); } catch { }
    const old = X.S, before = steady(old), kid = old.kids.find(k => k.id === me), left = kid && X.left(kid);
    let gone = 0; if (!V.adult(doc, me) && !doc.kids.some(k => k.id === me)) { me = 'adult'; gone = tv; }
    X.S = build(doc, r.acct); shadow = shared(); keep();
    const k = X.S.kids.find(k => k.id === me);
    if (k && kid) { const t = k.ok.find(x => !kid.ok.includes(x)); if (t && X.byId(t)) X.toast(X.byId(t).t + ' is approved'); else if (k.bonus > kid.bonus && X.left(k) > left + 60) X.toast('You have more time: ' + X.dur(X.left(k) / 60)); }
    if (gone) { X.home('who'); X.render(); } else if (force || before !== steady(X.S) || live()) draw(); report(); if (!tv && r.wv !== wv) { wv = r.wv; loadWatch(); }
  }
  const typing = () => document.activeElement?.matches?.('main input,#ov input');
  const draw = () => { if (typing()) dirty = 1; else X.render(); };
  document.addEventListener('focusout', () => setTimeout(() => { if (dirty && !typing()) { dirty = 0; X.render(); } }, 150));
  document.addEventListener('visibilitychange', () => { if (linked) sync(); });
  addEventListener('online', () => { if (linked) sync(); });
  /* Asks "anything new?" and fetches the record only if there is. A child's TV asks every 4 seconds, so a pause lands quickly.
     A hidden page does not ask. While another app is open on the TV, the Android app asks on its own. */
  async function check() {
    if (!linked || busy || asking) return; asking = 1; askedAt = Date.now();
    try { const r = await fetch('/api/changes?as=' + mode + (['board', 'mytime'].includes(X.v()) ? '&b=1' : '')); if (r.status === 401) ended(); else if (r.ok) { const j = await r.json(); if (linked && !busy && (j.mark !== mark || offline)) sync(); } } catch { if (!offline) sync(); }
    finally { asking = 0; }
  }
  const pace = () => offline ? 1e4 : tv ? (grown(me) ? 15e3 : 4e3) : Date.now() - touched < 18e4 ? 4e3 : 3e4;
  for (const e of ['pointerdown', 'keydown']) document.addEventListener(e, () => touched = Date.now(), true);
  setInterval(() => { if (linked && !document.hidden && X.watching() && Date.now() - wAt > 1e4) loadWatch(); if (linked && !document.hidden && Date.now() - askedAt >= pace() - 200) check(); }, 1e3);

  /* What the children watched and what parents said about it. Not part of the record: only parents may read it, so it is fetched when needed and never kept on a TV. */
  async function loadWatch() {
    if (!linked || wBusy) return; wBusy = 1; wAt = Date.now();
    try { const r = await api('watch/list'); if (!linked) return; const was = JSON.stringify(wt); wt = r; if (JSON.stringify(r) !== was) draw(); } catch (e) { if (e.code === 'auth') ended(); else if (!wt && X.watching() && e.code !== 'locked') { wt = null; X.toast(e.message); } } finally { wBusy = 0; }
  }
  const tell = (name, body) => said(api('watch/' + name, body).then(() => { wBusy = 0; return loadWatch(); }));

  /* ---------- Parent PIN on a TV: checked by the server ---------- */
  // away: only choosing a profile, which must still work when the internet is down. The Android app then checks the last PIN that worked.
  async function unlock(pin, away) {
    gen++; try { await api('unlock', { pin }); } catch (e) {
      if (e.code !== 'offline' || !away || !N) throw e; await new Promise(r => setTimeout(r, 80)); const r = N.checkPin(pin); // slow on purpose, so "Checking…" must be on the screen first
      if (r === 'ok') return;
      throw new Error(r === 'no' ? 'That PIN is not right.' : r === 'slow' ? 'Too many tries. Wait a few minutes.' : e.message);
    } unlocked = 1; N?.learnPin(pin);
  }
  /* What this TV has installed, for the parent's phone. */
  function report() {
    if (!N || !linked) return; const id = X.S.acct.tvs.find(t => t.here)?.id; if (!id) return;
    const on = JSON.parse(N.status()), d = { apps: X.here().filter(a => !a.s).map(a => ({ p: a.p, n: a.n })), guard: on.guard, ...(on.titles ? { titles: true } : {}) }, was = X.S.tvapps[id];
    // Just after the TV starts, Android needs a moment to start app protection. Parents are told when it goes off, so look twice.
    if (was?.guard && !d.guard) { if (!doubt) { doubt = Date.now(); setTimeout(report, 25e3); return; } if (Date.now() - doubt < 24e3) return; } else doubt = 0;
    if (JSON.stringify(was) !== JSON.stringify(d) && !out.some(g => g.d)) { out.push({ id: uid(), d: 1, ops: [['device', d]] }); sync(); }
  }
  function relock() {
    if (!tv || !unlocked || X.v() === 'parents' || X.v() === 'board' && X.opened() || X.asking()) return; unlocked = 0; wt = null;
    const go = () => { if (unlocked || !linked) return; if (busy || acting || out.some(g => !g.m)) { if (!offline) setTimeout(go, 150); } else api('lock').catch(() => { }); }; go();
  }

  /* ---------- Full-screen forms ---------- */
  const $ = q => document.querySelector(q), gate = document.createElement('div'); gate.id = 'gate'; document.body.append(gate);
  gate.addEventListener('keydown', e => { e.stopPropagation(); const s = { ArrowUp: -1, ArrowLeft: -1, ArrowDown: 1, ArrowRight: 1 }[e.key], bs = [...gate.querySelectorAll('button,input')]; if (s && e.target.tagName !== 'INPUT') { e.preventDefault(); bs[Math.max(0, Math.min(bs.length - 1, bs.indexOf(e.target) + s))]?.focus(); } if (e.key === 'Escape') gate.querySelector('[data-cancel]')?.click(); });
  const show = html => { gate.innerHTML = html; gate.className = 'on'; $('#tv').inert = true; $('#tv').style.visibility = 'hidden'; $('#ov').className = ''; };
  const hide = () => { gate.className = ''; gate.innerHTML = ''; $('#tv').inert = false; $('#tv').style.visibility = ''; };
  function form({ h, p = '', fields, go, send, alt, cancel }) {
    const e = X.esc;
    show(`<form novalidate><h1>${e(h)}</h1>${p ? `<p>${e(p)}</p>` : ''}${fields.map(f => `<label for="g-${f.id}">${e(f.l)}</label><input id="g-${f.id}" name="${f.id}" type="${f.type || 'text'}" autocomplete="${f.ac || 'off'}" ${f.max ? `maxlength="${f.max}"` : ''} ${f.num ? 'inputmode="numeric"' : ''} ${f.up ? 'autocapitalize="characters" class="up"' : ''} value="${e(f.v || '')}">${f.hint ? `<small>${e(f.hint)}</small>` : ''}`).join('')}<p class="err" role="alert"></p><button class="b go" type="submit">${e(go)}</button>${alt ? `<button class="b" type="button" data-alt>${e(alt[0])}</button>` : ''}${cancel ? '<button class="b" type="button" data-cancel>Cancel</button>' : ''}</form>`);
    const f = gate.querySelector('form'), err = f.querySelector('.err'), b = f.querySelector('[type=submit]');
    f.querySelector('[data-alt]')?.addEventListener('click', () => alt[1](f)); f.querySelector('[data-cancel]')?.addEventListener('click', hide);
    f.addEventListener('submit', async ev => { ev.preventDefault(); if (b.disabled) return; b.disabled = true; err.textContent = ''; try { await send(Object.fromEntries(new FormData(f))); } catch (x) { err.textContent = x.message; b.disabled = false; const i = f.querySelector(`[name="${x.code}"]`); (i || f.querySelector('input')).focus(); } });
    f.querySelector('input').focus();
  }
  const EMAIL = { id: 'email', l: 'Email', type: 'email', ac: 'username' }, PIN = { id: 'pin', l: 'Parent PIN', type: 'password', max: 4, num: 1, hint: 'Four digits. You type this on the TV to reach the parent settings.' };
  const signin = v => form({ h: 'Sign in to Vela', fields: [{ ...EMAIL, v }, { id: 'password', l: 'Password', type: 'password', ac: 'current-password' }], go: 'Sign in', send: async d => { await api('signin', d); await begin(); }, alt: ['Create a family account', f => signup(f.email.value)] });
  const signup = v => form({ h: 'Create your family account', p: 'One account for every TV and child at home.', fields: [{ ...EMAIL, v }, { id: 'password', l: 'Password', type: 'password', ac: 'new-password', hint: 'At least 10 characters.' }, PIN, ...(window.VELA.invite ? [{ id: 'invite', l: 'Invite code', hint: 'New accounts are by invitation for now.' }] : [])], go: 'Create account', send: async d => { await api('signup', { ...d, tz: Intl.DateTimeFormat().resolvedOptions().timeZone }); await begin(); }, alt: ['I already have an account', f => signin(f.email.value)] });

  async function pairing() {
    const my = ++asked, live = () => my === asked && !linked;
    const face = (code, note) => show(`<div class="link"><h1>Link this TV</h1><p>On your phone, open <b>${X.esc(location.host)}</b>, sign in and choose Add a TV. Then enter this code.</p><div class="code" aria-label="Pairing code">${code ? code.slice(0, 3) + ' ' + code.slice(3) : '&nbsp;'}</div><p class="note" role="status">${X.esc(note)}</p>${N ? '<div class="set"><button class="b" type="button" data-skip>Use without an account</button><button class="b" type="button" data-set>TV settings</button></div>' : ''}</div>`), wire = () => {
      gate.querySelector('[data-skip]')?.addEventListener('click', () => { asked++; localStorage.setItem('vela-skip', 1); X.must(0); hide(); keep(); X.home(); X.render(); });
      gate.querySelector('[data-set]')?.addEventListener('click', () => N.settings('main')); gate.querySelector('button')?.focus();
    };
    face('', 'Getting a code'); wire();
    while (live()) {
      try {
        const { code, secret } = await api('pair/start'); if (!live()) return; face(code, 'Waiting for your phone'); wire();
        while (live()) { await new Promise(r => setTimeout(r, 2000)); const r = await api('pair/poll', { secret }); if (r.paired) { me = 'adult'; await begin(N ? '' : 'who'); if (N) { localStorage.removeItem('vela-skip'); X.pin(X.openParents, 'Enter the parent PIN to finish'); } return; } if (r.gone) break; }
      } catch (e) { if (live()) { face('', e.message); wire(); } await new Promise(r => setTimeout(r, 6000)); }
    }
  }

  /* ---------- Starting and ending ---------- */
  async function begin(first) {
    const r = await api('sync', { groups: [] }); hide(); asked++; if (!tv) { const i = localStorage.getItem(ME); me = V.adult(V.fix(r.doc), i) ? i : 'adult'; } linked = 1; rev = 0; out = []; shadow = shared(); hv = r.haven || null; pend = []; X.S = build(r.doc, r.acct); shadow = shared(); rev = r.rev; keep(); X.home(first); X.render(); mark = r.mark; report(); if (!tv) { wv = r.wv; loadWatch(); refreshPush(); const g = GO(); if (g) X.goTo(g); } if (from) googleBack();
  }
  function ended() {
    if (!linked) return; linked = 0; mark = ''; wt = null; clearTimeout(timer); timer = 0; out = []; rev = 0; me = 'adult'; unlocked = 0; ph = {}; hv = null; pend = [];
    try { for (const k of Object.keys(localStorage)) if (k === KEY || tv && k.startsWith('vela-photo-')) localStorage.removeItem(k); } catch { } for (const k in X.photo) delete X.photo[k];
    X.must(0); X.S = blank(); keep(); X.home(); X.render(); tv ? pairing() : signin('');
  }
  async function boot(x) {
    X = x; document.documentElement.classList.add(mode); Object.assign(X.A, actions); if (N) native(); X.home(); X.render();
    let c; if (tv) try { c = JSON.parse(localStorage.getItem(KEY)); } catch { }
    if (c?.doc && c.acct) { // start from the last known record, so limits still apply with no connection
      ({ me, ph, rev, out, hv = null } = c); linked = 1; X.S = build(c.doc, c.acct); shadow = shared(); who(); X.home(); X.render(); sync(); report(); return;
    }
    const go = async () => { if (N && localStorage.getItem('vela-skip')) { keep(); return; } try { await begin(); } catch (e) { if (N || e.code === 'auth') return tv ? pairing() : signin(''); show(`<div class="link"><h1>Cannot reach Vela</h1><p>${X.esc(e.message)}</p></div>`); setTimeout(go, 5e3); } }; go();
  }

  /* ---------- Called by the Android app ---------- */
  const who = () => { if (N?.needsWho() && linked && X.S.kids.length) X.must(1); };
  const native = () => { window.VelaTV = {
    back: () => { if (gate.className) return false; return X.backed(); },
    home: () => { if (!gate.className) { X.home(); X.render(); } },
    shows: () => { if (!gate.className) X.shows(); },
    who: () => { who(); if (X.must()) { X.home(); X.render(); keep(); } },
    resume: () => { X.resume(); who(); if (!gate.className) X.render(); setTimeout(() => { if (X.loadApps() && !gate.className) X.render(); if (linked) sync(); report(); }, 350); }, // draws first, then looks what is new
    blocked: (why, p, t) => { if (gate.className || X.choosing()) return; X.home(); if (why === 'app') X.ask(p); if (why === 'show') X.held(t); X.render(); }
  }; };

  /* ---------- Family account and TVs: two pages on the website, one on a TV ---------- */
  const tvList = () => { const { B, esc } = X, a = X.S.acct; return `<div class="pn"><h2>Your TVs</h2>${a.tvs.map(t => `<div class="li"><div><h3>${esc(t.n)}</h3><span class="mute">${t.here ? 'This TV' : t.on ? 'On now' : 'Off or offline'}${X.S.tvapps[t.id] && !X.S.tvapps[t.id].guard ? '. App protection is off' : ''}</span></div><div class="set">${B('nametv|' + t.id, 'Rename')}${B('untv|' + t.id, t.here ? 'Unlink' : 'Remove')}</div></div>`).join('') || '<p>No TVs linked yet.</p>'}${tv ? `<p class="mute">To add another TV, open ${esc(location.host)} on your phone.</p>` : `<div>${B('addtv', 'Add a TV', 'go')}</div>`}</div>`; };
  const plans = () => { const { at, ic, PLANS } = X, a = X.S.acct; return `<div class="plans">${PLANS.map(([n, d, l]) => `<button class="plan" ${at('plan|' + n)} aria-pressed="${a.plan === n}"><b>${n}</b><small>${a.plan === n ? 'Your plan' : d}</small><ul>${l.map(x => `<li>${ic('check')}<span>${x}</span></li>`).join('')}</ul></button>`).join('')}</div><p class="mute sm" style="margin-top:1rem">Draft plans. Billing is not set up, so nothing is charged.</p>`; };
  function tvsPage() {
    const off = X.S.acct.tvs.some(t => X.S.tvapps[t.id] && !X.S.tvapps[t.id].guard);
    return `<h1>TVs</h1><p class="mute lead">Every TV shares the same family name, limits and photo frame.</p><div class="cols">${tvList()}${X.famRow()}${off ? `<div class="pn"><h2>App protection is off</h2><p class="mute">Until it is on, children can use other apps without limits. Turn it on at the TV: open Parents, choose a child, then Settings.</p></div>` : ''}</div>`;
  }
  function acct() {
    const { B, esc } = X, a = X.S.acct;
    if (tv) return `<h1>Family account</h1><p class="mute" style="margin-top:.7rem">Sign-in details are managed on your phone.</p><div class="cols">${X.famRow()}${tvList()}${X.havenRow()}${X.parentRow()}</div>${plans()}`;
    return `<h1>Account</h1><p class="mute lead">${esc(a.email || '')}</p><div class="cols">${X.phoneRow()}${X.parentRow()}${X.havenRow()}
 <div class="pn"><h2>Parent PIN</h2><p class="mute">Four digits that open the parent settings on every TV.</p><div>${B('newpin', 'Change parent PIN')}</div></div>
 <div class="pn"><h2>Sign-in</h2><div class="set">${B('chpw', 'Change password')}${B('signout', 'Sign out')}</div></div></div>
 <h2 class="gh">Plan</h2>${plans()}<h2 class="gh">Leaving Vela</h2><div class="set">${B('delacct', 'Delete account')}</div>`;
  }
  const said = p => p.catch(e => { if (e.code === 'auth') ended(); else X.toast(e.message); });
  const actions = {
    plan(n) { X.toast(n === X.S.acct.plan ? 'This is your plan' : 'Plans can be changed once billing is set up'); },
    untv(id) { const t = X.S.acct.tvs.find(t => t.id === id); if (t) X.sure({ h: `Remove ${X.esc(t.n)}?`, b: 'That TV will ask for a new code before it can be used with your family again.', y: 'Remove', f() { said(api('tv/remove', { id }).then(() => t.here ? ended() : sync())); } }); },
    nametv(id) { const t = X.S.acct.tvs.find(t => t.id === id); if (!t) return; form({ h: 'Name this TV', p: 'Shown on the TV and on your phone.', cancel: 1, go: 'Save', fields: [{ id: 'name', l: 'TV name', max: 24, v: t.n }], send: async d => { await api('tv/rename', { id, name: d.name }); hide(); await sync(); X.render(); X.toast('TV renamed'); } }); return 1; },
    addtv() { form({ h: 'Add a TV', p: 'Open Vela on the TV. It shows a six-character code.', cancel: 1, go: 'Add this TV', fields: [{ id: 'code', l: 'Code on the TV', max: 7, up: 1 }, { id: 'name', l: 'Name this TV', max: 24, v: 'Living room' }], send: async d => { await api('pair/claim', d); hide(); X.toast('TV linked'); X.render(); setTimeout(sync, 2500); } }); return 1; },
    chpw() { form({ h: 'Change password', p: 'Other phones and computers will be signed out.', cancel: 1, go: 'Change password', fields: [{ id: 'password', l: 'Current password', type: 'password', ac: 'current-password' }, { id: 'next', l: 'New password', type: 'password', ac: 'new-password', hint: 'At least 10 characters.' }], send: async d => { await api('password', d); hide(); X.toast('Password changed'); } }); return 1; },
    delacct() { form({ h: 'Delete this account?', p: 'Every child’s limits, tasks and history will be deleted and all TVs unlinked. This cannot be undone.', cancel: 1, go: 'Delete account', fields: [{ id: 'password', l: 'Password', type: 'password', ac: 'current-password' }], send: async d => { await api('account/delete', d); ended(); } }); return 1; },
    signout() { said(api('signout').then(() => { sub?.unsubscribe().catch(() => { }); sub = null; keepPush({}); ended(); })); },
    install() { if (!prompt_) return; const p = prompt_; prompt_ = null; p.prompt(); p.userChoice.finally(() => X.render()); return 1; },
    push() { if (pushing) return 1; pushing = sub ? 'Turning off…' : 'Turning on…'; X.render(); said((sub ? pushOff() : pushOn()).finally(() => { pushing = ''; X.render(); })); return 1; }, pushkind(k) { const s = pushSet(), kinds = s.kinds.includes(k) ? s.kinds.filter(x => x !== k) : [...s.kinds, k]; keepPush({ ...s, kinds }); said(tellPush()); }, pushtest() { said(api('push/test').then(() => X.toast('Sent. It should appear in a moment.'))); return 1; }
  };
  /* ---------- Haven. Shown at once, then sent; put back if Haven says no. The key makes a request sent twice count once. ---------- */
  async function act(body, f) {
    const p = { f }, ask = { ...body, key: uid() }, wait = ms => new Promise(r => setTimeout(r, ms)); pend.push(p); acting++; if (X.S.haven) f(X.S.haven.board);
    try { const r = await api('haven/act', ask).catch(async e => { if (e.code !== 'offline' && e.code !== 'away') throw e; await wait(1500); return api('haven/act', ask); }); if (r.message) X.toast(r.message); }
    catch (e) { pend = pend.filter(x => x !== p); if (e.code === 'auth') return ended(); if (e.code === 'locked') X.shutBoard(); if (hv) { queue(); X.S = build(shadow, X.S.acct); shadow = shared(); } X.toast(e.message); draw(); }
    finally { acting--; p.done = 1; }
    sync();
  }
  const haven = {
    act, connectHaven() { form({ h: 'Connect Haven', p: 'In Haven, open Settings, then Screens, and make a code. Type it here.', cancel: 1, go: 'Connect', fields: [{ id: 'code', l: 'Code from Haven', max: 9, up: 1 }], send: async d => { await api('haven/connect', d); hide(); await sync(); X.render(); X.toast('Haven is connected. Check who is who.'); } }); return 1; },
    matchHaven(who, id) { said(api('haven/people', { who, id }).then(sync)); }, leaveHaven() { said(api('haven/disconnect').then(sync)); }
  };
  /* ---------- The phone app: installing it, and notifications (server/push.js, app/sw.js) ---------- */
  let sub = null, prompt_ = null, reg = null, pushing = ''; const NK = 'vela-notify', ua = navigator.userAgent, ios = /iPhone|iPad|iPod/.test(ua) || /Macintosh/.test(ua) && navigator.maxTouchPoints > 1;
  const installed = () => matchMedia('(display-mode: standalone)').matches || navigator.standalone === true, canPush = () => 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window;
  const pushSet = () => { try { return { kinds: ['ask', 'done', 'say', 'safe'], ...JSON.parse(localStorage.getItem(NK)) }; } catch { return { kinds: ['ask', 'done', 'say', 'safe'] }; } }, keepPush = o => { try { localStorage.setItem(NK, JSON.stringify(o)); } catch { } };
  const GO = () => { const g = new URLSearchParams(location.search).get('go'); if (g) history.replaceState(null, '', '/'); return g; };
  if (!tv) {
    addEventListener('beforeinstallprompt', e => { e.preventDefault(); prompt_ = e; if (linked) draw(); }); addEventListener('appinstalled', () => { prompt_ = null; if (linked) draw(); });
    if ('serviceWorker' in navigator) { reg = navigator.serviceWorker.register('/sw.js').then(() => navigator.serviceWorker.ready).catch(() => null); navigator.serviceWorker.addEventListener('message', e => { if (linked && e.data?.go) { X.goTo(e.data.go); sync(); } }); }
  }
  const tellPush = () => { const j = sub.toJSON(); return api('push/on', { endpoint: j.endpoint, p256dh: j.keys.p256dh, auth: j.keys.auth, who: me, kinds: pushSet().kinds }); };
  async function refreshPush() { // the browser may have changed its address since last time, or another family signed in
    if (!canPush() || Notification.permission !== 'granted' || !pushSet().on) return; try { sub = await (await reg)?.pushManager.getSubscription() || null; if (sub) await tellPush(); draw(); } catch { }
  }
  async function pushOn() {
    const p = await Notification.requestPermission(); if (p !== 'granted') { X.render(); X.toast(p === 'denied' ? 'Notifications are blocked in this browser’s settings' : 'Notifications stay off'); return; }
    const r = await reg; if (!r) throw new Error('This browser could not turn notifications on.'); const { key } = await api('push/key');
    try { sub = await r.pushManager.getSubscription(); if (sub && !pushSet().on) { await sub.unsubscribe(); sub = null; } sub ??= await r.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: key }); await tellPush(); }
    catch (e) { sub = null; X.render(); throw e.code && typeof e.code === 'string' ? e : new Error('This browser could not turn notifications on.'); }
    keepPush({ ...pushSet(), on: 1 }); X.render(); X.toast('Notifications are on');
  }
  async function pushOff() { await api('push/off'); await sub?.unsubscribe().catch(() => { }); sub = null; keepPush({ ...pushSet(), on: 0 }); X.render(); X.toast('Notifications are off'); }
  const phoneApp = () => ({ ios, installed: installed(), install: !!prompt_, can: canPush() && (!ios || installed()), on: !!sub, busy: pushing, blocked: canPush() && Notification.permission === 'denied', kinds: pushSet().kinds });

  /* ---------- Photos from Google Photos. The parent signs in and picks at Google; see server/google.js ---------- */
  const q = new URLSearchParams(location.search); let from = !tv && q.get('state') && (q.get('code') || q.get('error')) ? { code: q.get('code'), state: q.get('state') } : null;
  if (from) history.replaceState(null, '', location.pathname);
  async function googleBack() {
    const { code, state } = from; from = null; X.openFrame(); X.render(); if (!code) { X.toast('Google Photos was not connected'); return; }
    let on = 1; const wait = ms => new Promise(r => setTimeout(r, ms)), face = (h, p, x = '') => { show(`<div class="link"><h1>${h}</h1><p role="status">${X.esc(p)}</p><div class="set" style="justify-content:center">${x}<button class="b" type="button" data-cancel>${x ? 'Cancel' : 'Stop'}</button></div></div>`); gate.querySelector('[data-cancel]').onclick = () => { on = 0; hide(); sync(); X.render(); }; };
    try {
      face('Google Photos', 'Connecting…'); const { envelope, url } = await api('google/finish', { code, state }); if (!on) return;
      face('Choose your photos', 'Google Photos opens in a new tab. Choose photos there, select Done, then come back here.', `<a class="b go" target="_blank" rel="noopener" href="${X.esc(url)}">Open Google Photos</a>`);
      while (!(await api('google/poll', { envelope }).catch(e => { if (e.code === 'offline') return {}; throw e; })).picked) { await wait(3000); if (!on) return; }
      let n = 0, miss = 0, r = {}; face('Google Photos', 'Copying your photos…');
      do { r = await api('google/take', { envelope, page: r.page, i: r.i }); if (!on) return; n += r.added; miss += r.left; gate.querySelector('[role=status]').textContent = `Copied ${n} ${n === 1 ? 'photo' : 'photos'}…`; } while (!r.done);
      hide(); await sync(); X.render(); X.toast(`${n} ${n === 1 ? 'photo' : 'photos'} added` + (miss ? `. ${miss} could not be used` : ''));
    } catch (e) { if (on) { hide(); await sync(); X.render(); X.toast(e.message); } }
  }
  /* The Android screen saver: only shows what this TV last knew, and sends nothing. */
  function dream(x) { X = x; X.S = blank(); try { const c = JSON.parse(localStorage.getItem(KEY)); if (c?.doc) { hv = c.hv || null; X.S = build(c.doc, c.acct); } } catch { } }

  let rolled = 0;
  return { ...haven, watched: () => wt, loadWatch, tell, phoneApp, iam(id) { me = id; if (!tv) try { localStorage.setItem(ME, id); } catch { } if (sub) said(tellPush()); }, linked: () => linked, pair: pairing, mode, tv, phone: !tv, boot, save, blank, acct, tvsPage, unlock, async setPhoto(who, data) { await api('photo', { who, data }); await sync(); }, addFrame: (data, thumb) => api('frame/add', { data, thumb }), delFrame: id => said(api('frame/remove', { ids: [id] }).then(sync)), refresh: () => sync(), google: () => said(api('google/start').then(r => { location.href = r.url; })), dream, setPin: pin => api('pin', { pin }), newDay() { if (linked && Date.now() - rolled > 3e5) { rolled = Date.now(); sync(); } } };
})();
