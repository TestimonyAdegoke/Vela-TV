/* Bible stories: a film, then what it teaches, a verse, a few questions, and something to do and to talk about.
   app/games.js opens a story with its own helpers (c), as it does the lessons. Words come from app/tales.js, films from film/, pictures from img/tale-*.jpg,
   recordings from voice/bible.bin. All of it is made in studio/film. */
window.VelaStories = (() => {
  const TALES = window.VelaTales || [], AFTER = { learn: 'What did we learn?', do: 'Try this today.', talk: 'Talk about it together.', done: 'Well done!', no: 'Not quite. Let us look again.' };
  const css = `
.gm .vid{position:absolute;inset:0;background:#000}.gm .vid video{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;background:#000}
.gm .vid .pp_{position:absolute;inset:0;width:100%;height:100%;cursor:default}
.gm .cap{position:absolute;left:0;right:0;bottom:3.6rem;text-align:center;pointer-events:none;padding:0 12%}.gm .cap span{display:inline;box-decoration-break:clone;-webkit-box-decoration-break:clone;padding:.28rem .9rem;border-radius:.5rem;background:#000000b8;color:#fff;font:600 2rem/1.62 Outfit,sans-serif}.gm .cap span:empty{display:none}.gm .cap em{font-style:normal;color:#ffd98a}
.gm .ctl{position:absolute;inset:auto 0 0;padding:9rem 4.6rem 3rem;background:linear-gradient(0deg,#000d,#0000);opacity:0;transition:opacity .25s;pointer-events:none;font-weight:600}.gm .vid.on .ctl{opacity:1}.gm .vid.on .cap{bottom:11rem}
.gm .ctl h2{font-size:2rem}.gm .ctl p{opacity:.8;margin-top:.3rem}.gm .ctl>div{display:flex;align-items:center;gap:1.4rem;margin-top:1.4rem;font-variant-numeric:tabular-nums}.gm .ctl svg{width:2rem;height:2rem;flex:none}
.gm .trk_{flex:1;height:.55rem;border-radius:1rem;background:#ffffff40;position:relative;overflow:hidden}.gm .trk_ i{position:absolute;inset:0;background:#fff;transform-origin:left;transform:scaleX(0)}.gm .trk_ b{position:absolute;top:0;bottom:0;width:.18rem;background:#000a}
.gm .wt{position:absolute;inset:0;display:grid;place-items:center;pointer-events:none;opacity:0;transition:opacity .2s;font-weight:600;font-size:1.4rem}.gm .vid.wait .wt{opacity:1}
.gm .tl{position:absolute;inset:0;background:center/cover;animation:tlin 1s var(--e) backwards}@keyframes tlin{from{opacity:.2}}.gm .tl::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,var(--k) 0,color-mix(in srgb,var(--k) 84%,transparent) 34%,color-mix(in srgb,var(--k) 12%,transparent) 72%)}.gm .tl.all::after{background:color-mix(in srgb,var(--k) 72%,transparent)}
.gm .tx{position:absolute;left:5.6rem;top:0;bottom:0;width:min(44rem,56%);display:flex;flex-direction:column;justify-content:center;gap:1.5rem;animation:gin .5s var(--e) backwards}.gm .tx h3{font-size:1.3rem;opacity:.85}.gm .tx h1{font-size:4.2rem;text-wrap:balance}.gm .tx>p{font-size:1.85rem;line-height:1.38;text-wrap:pretty}
.gm .vs{align-items:center;text-align:center;gap:2rem}.gm .vs blockquote{margin:0;max-width:62rem;font:600 3.5rem/1.24 Outfit,sans-serif;letter-spacing:-.025em;text-wrap:balance}.gm .vs p{font-size:1.5rem;font-weight:600;color:#ffd98a}
.gm .tp{width:27rem;height:15.2rem;border-radius:1.4rem;background:center/cover;box-shadow:0 1.2rem 2.6rem #0006}
.gm .an.two.tri{grid-template-columns:repeat(3,minmax(0,21rem))}
.gm .two_{display:grid;grid-template-columns:repeat(2,minmax(0,27rem));gap:1.3rem;text-align:left}.gm .two_>div{padding:1.7rem 2rem;border-radius:1.7rem;background:#fff;color:var(--k)}.gm .two_ h3{opacity:.65}.gm .two_ p{font:650 1.75rem/1.28 Outfit,sans-serif;letter-spacing:-.015em;margin-top:.5rem;text-wrap:balance}
@media(max-width:860px){.gm .tx{left:1.3rem;right:1.3rem;width:auto}.gm .tx h1{font-size:2.6rem}.gm .tx>p{font-size:1.3rem}.gm .cap span{font-size:1.2rem}.gm .cap{padding:0 5%;bottom:1.4rem}.gm .ctl{padding:5rem 1.3rem 1.4rem}.gm .vid.on .cap{bottom:7.6rem}.gm .vs blockquote{font-size:2rem}.gm .two_,.gm .an.two.tri{grid-template-columns:minmax(0,1fr)}.gm .tp{width:18rem;height:10.1rem}}`;
  const clock = s => `${s / 60 | 0}:${String(s % 60 | 0).padStart(2, '0')}`, full = t => /[.?!]$/.test(t) ? t : t + '.';
  /* Every sentence a story says after its film, so a test can check that each has been recorded. */
  const lines = () => [...Object.values(AFTER), ...TALES.flatMap(t => [t.n, ...t.lesson.map(l => full(l[0]) + ' ' + l[1]), t.verse[0], t.do, t.talk, ...t.quiz.flatMap(q => [q[1], ...q[2], `Yes! ${full(q[2][0])}`])])];
  const pic = (t, s) => `/img/tale-${t.id}-${s}.jpg`;

  function open(c, id, x) {
    const t = TALES.find(x => x.id === id), { H, bt, ic } = c, esc = H.esc, place = 'at-' + id, bg = (s, all) => `<div class="tl ${all ? 'all' : ''}" style="background-image:url(${s ? pic(t, s) : `/img/play-${id}.jpg`})"></div>`;
    let off = null; const clear = () => { off?.(); off = null; }, show = (h, a, back) => { clear(); x.set(h, a); x.leave(back); };
    const ear = f => bt('again', ic('say'), 'rd', 'aria-label="Hear it again"');

    function cover() {
      x.playing(0); const at = H.keep(place) || 0, r = H.record(id), n = at > 5 && at < t.len - 5;
      show(`<div class="cov" style="background-image:url(/img/play-${id}.jpg)"></div><div class="int"><h3>${esc(t.tag)}</h3><h1>${esc(t.n)}</h1><p>${esc(t.d)}.</p>${H.goal() ? `<h3>${H.goal()}</h3>` : r.n ? `<h3>Watched ${r.n} ${r.n === 1 ? 'time' : 'times'}</h3>` : ''}<div class="rw_">${n ? bt('on', `Carry on from ${clock(at)}`, 'go', 'data-f') + bt('go', 'From the start') : bt('go', `Watch, ${Math.max(1, Math.round(t.len / 60))} minutes`, 'go', 'data-f')}${bt('learn', 'The lesson')}</div><div class="rw_">${bt('cc', `Words on screen: ${H.set().cc === 0 ? 'off' : 'on'}`)}${bt('voice', ic('say') + `<span>Voice: ${H.set().say ? 'on' : 'off'}</span>`)}</div></div>`, {
        go: () => film(0), on: () => film(at), learn: () => lesson(0), cc() { H.set({ cc: H.set().cc === 0 ? 1 : 0 }); cover(); c.focus('cc'); }, voice() { H.set({ say: H.set().say ? 0 : 1 }); cover(); c.focus('voice'); }
      }, null); c.say(t.n);
    }

    function film(from) {
      c.hush(); show(`<div class="vid wait"><video src="/film/${id}.mp4" preload="auto" playsinline></video><div class="cap" aria-live="off"><span></span></div><div class="wt">One moment…</div><div class="ctl"><h2>${esc(t.n)}</h2><p>OK to pause. Left and right to move.</p><div><i data-ic></i><span data-at></span><div class="trk_"><i></i>${t.cuts.slice(1).map(s => `<b style="left:${s / t.len * 100}%"></b>`).join('')}</div><span>${clock(t.len)}</span></div></div><button class="pp_" data-g="pp" data-f aria-label="Pause or play"></button></div>`, { pp: () => toggle() }, () => { keep(); cover(); });
      const box = c.$('.vid'), v = c.$('video'), cap = c.$('.cap span'), bar = c.$('.trk_ i'), at = c.$('[data-at]'), icon = c.$('[data-ic]'), words = H.set().cc !== 0; let hide = 0, said = -1, over = 0, kept = 0;
      const len = () => v.duration || t.len, keep = () => { if (!over && v.currentTime > 0) H.keep(place, Math.round(v.currentTime * 10) / 10); };
      const draw = () => { bar.style.transform = `scaleX(${Math.min(1, v.currentTime / len())})`; at.textContent = clock(v.currentTime); icon.innerHTML = v.paused ? '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M7 4.500v15l12-7.500z"/></svg>' : '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M6.500 5h4v14h-4zM13.500 5h4v14h-4z"/></svg>'; };
      const peek = () => { box.classList.add('on'); draw(); clearTimeout(hide); if (!v.paused) hide = setTimeout(() => box.classList.remove('on'), 2600); };
      const start = () => { const p = v.play(); p?.catch(e => { if (e.name === 'NotAllowedError') { box.classList.remove('wait'); peek(); } }); };
      const toggle = () => { if (v.paused) start(); else { v.pause(); keep(); } peek(); }, move = d => { v.currentTime = Math.max(0, Math.min(len() - .5, v.currentTime + d)); peek(); };
      const words_ = () => { const i = t.caps.findIndex(l => v.currentTime >= l[0] - .05 && v.currentTime < l[1] + .35); if (i === said) return; said = i; cap.innerHTML = i < 0 || !words ? '' : (t.caps[i][2] ? `<em>${esc(t.caps[i][2])}:</em> ` : '') + esc(t.caps[i][3]); };
      const ev = {
        timeupdate() { words_(); if (!v.paused) H.awake(); if (box.classList.contains('on')) draw(); if (Math.abs(v.currentTime - kept) > 5) { kept = v.currentTime; keep(); } },
        playing() { box.classList.remove('wait'); x.playing(1); peek(); }, pause() { x.playing(0); peek(); }, waiting() { box.classList.add('wait'); }, seeked() { said = -2; words_(); if (v.readyState > 2) box.classList.remove('wait'); },
        loadedmetadata() { if (from) v.currentTime = from; }, ended() { over = 1; H.keep(place, .1); lesson(0, 1); },
        error() { if (!over) broken(); }
      }; for (const k in ev) v.addEventListener(k, ev[k]);
      const key = e => { if (['MediaPlayPause', 'MediaPlay', 'MediaPause', ' '].includes(e.key)) { e.preventDefault(); e.stopImmediatePropagation(); if (!e.repeat) toggle(); } else if (e.key === 'MediaFastForward') move(10); else if (e.key === 'MediaRewind') move(-10); }, gone = () => { if (document.hidden && !v.paused) { v.pause(); keep(); } };
      window.addEventListener('keydown', key, true); document.addEventListener('visibilitychange', gone);
      off = () => { over = 1; clearTimeout(hide); for (const k in ev) v.removeEventListener(k, ev[k]); window.removeEventListener('keydown', key, true); document.removeEventListener('visibilitychange', gone); v.pause(); v.removeAttribute('src'); v.load(); x.playing(0); }; // lets the TV's decoder go at once
      const keep_ = keep; x.leave(() => { keep_(); cover(); }); c.arrows(k => k === 'l' ? move(-10) : k === 'r' ? move(10) : peek()); start();
    }
    const broken = () => { show(`${bg()}<div class="tx"><h1>The film did not start</h1><p>Check that this TV is online, then try again.</p><div class="rw_">${bt('go', 'Try again', 'go', 'data-f')}${bt('learn', 'The lesson')}</div></div>`, { go: () => film(H.keep(place) || 0), learn: () => lesson(0) }, cover); };

    function lesson(i, fresh) {
      const [h, p, s] = t.lesson[i], hear = always => c.run(async () => { if (fresh) await c.talk(AFTER.learn, 0, 0, always); await c.talk(full(h) + ' ' + p, 0, 0, always); });
      show(`${bg(s)}<div class="tx"><h3>What we learned, ${i + 1} of ${t.lesson.length}</h3><h1>${esc(h)}</h1><p>${esc(p)}</p><div class="rw_">${bt('go', 'Next', 'go', 'data-f')}${ear()}</div></div>`, { go: () => i + 1 < t.lesson.length ? lesson(i + 1) : verse(), again: () => hear(1) }, i ? () => lesson(i - 1) : cover); hear(0);
    }
    function verse() {
      const hear = always => c.run(() => c.talk(t.verse[0], 0, 0, always));
      show(`${bg(t.lesson.at(-1)[2], 1)}<div class="gbd gin vs"><h3>Say it together</h3><blockquote>“${esc(t.verse[0])}”</blockquote><p>${esc(t.verse[1])}</p><div class="rw_">${bt('go', 'Next', 'go', 'data-f')}${ear()}</div></div>`, { go: ask, again: () => hear(1) }, () => lesson(t.lesson.length - 1)); hear(0);
    }
    function ask() {
      clear(); x.playing(1); const lv = H.age < 7 ? 1 : 2, l = lv === 1 ? t.quiz.filter(q => q[0] === 1) : [t.quiz[0], ...t.quiz.filter(q => q[0] === 2)], res = []; let i = 0; x.leave(verse);
      const go = () => { const [, q, o, s] = l[i]; c.quiz({ q, h: q, a: o[0], o: c.mix([...o]), wide: 1, k: 'tri', see: `<div class="tp" style="background-image:url(${pic(t, s)})"></div>`, say: H.age < 8 ? [q, ...o] : q, good: `Yes! ${full(o[0])}`, no: AFTER.no, at: i, n: l.length, res, next() { if (++i < l.length) go(); else end(res.filter(Boolean).length, l.length, lv); } }); }; go();
    }
    function end(right, of, lv) {
      const share = right / of, s = share >= .85 ? 3 : share >= .6 ? 2 : share >= .4 ? 1 : 0, got = H.finish(id, lv, s), at = TALES.indexOf(t), next = [...TALES.slice(at + 1), ...TALES.slice(0, at)].find(n => H.may(n.id)); // not one a parent turned off
      show(`<div class="fld"></div><div class="gbd gin" style="gap:1.6rem"><div class="str">${[1, 2, 3].map(i => c.toy('star', i > s ? 'no' : '').replace('style="', `style="animation-delay:${i * .18}s;`)).join('')}</div><h1>${s > 1 ? 'Well done!' : 'The end'}</h1><div class="two_"><div><h3>Try this today</h3><p>${esc(t.do)}</p></div><div><h3>Talk about it together</h3><p>${esc(t.talk)}</p></div></div>${got ? `<h3 style="font-size:1.25rem">${got}</h3>` : ''}<div class="rw_">${bt('out', 'Finish', 'go', 'data-f')}${next ? bt('next', `Next: ${esc(next.n)}`) : ''}${bt('go', 'Watch again')}</div></div>`, { out: H.exit, next: () => H.go(next.id), go: () => film(0) }, null);
      x.playing(0); c.fx(s ? 'win' : 'end'); if (s > 1) c.cheer(10); c.run(async () => { await c.sleep(1200); for (const w of [s > 1 && AFTER.done, AFTER.do, t.do, AFTER.talk, t.talk]) if (w) { await c.talk(w); await c.sleep(250); } });
    }
    x.stop(clear); cover();
  }
  return { TALES, AFTER, css, lines, open };
})();
