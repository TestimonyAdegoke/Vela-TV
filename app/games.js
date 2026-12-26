/* Play: eighteen learning games and ten family games, made for a remote control. Everything runs on the TV and needs no internet, except Close Up, which shows
   paintings from the frame's collection. index.html opens a game with VelaGames.open(element, id, host) and tells it who is playing; a game reports a finished
   round with host.finish(level, stars). Pictures: img/play-*.jpg and img/toys.webp, made by studio/play.js. Words: app/words.js.
   Lessons in arithmetic, letters, spelling, reading and naming things: app/lessons.js. Spelling Bee, Turn the Pieces, Colouring Book and Dress Up: app/making.js. Voices, music and effects: voice/, recorded by studio/voice.py. */
window.VelaGames = (() => {
  /* ---------- What there is ---------- */
  const LIST = [
    ['count', 'Count On', 'learn', 'See how numbers work, then do it yourself', 'Numbers', '#e9b04a', '#4a2c06'],
    ['abc', 'Letter Land', 'learn', 'Meet each letter, write it and hear its sound', 'Letters', '#e0a94a', '#4a2c06'],
    ['spell', 'Spell It', 'learn', 'Build the word, letter by letter', 'Spelling', '#5f9fb2', '#0b2c38'],
    ['read', 'Read It', 'learn', 'From first words to whole stories', 'Reading', '#5fa394', '#0c332c'],
    ['things', 'What Is It?', 'learn', 'Find, name and guess things from the real world', 'The world around us', '#8a74c4', '#231640'],
    ['pairs', 'Perfect Pairs', 'learn', 'Remember where the matching toys are', 'Memory', '#8461c4', '#1f1238'],
    ['next', 'What Comes Next', 'learn', 'Find the pattern and finish it', 'Logic', '#2f9791', '#04302f'],
    ['clock', 'Tell the Time', 'learn', 'Read a clock, from o’clock to minutes', 'Time', '#d9826a', '#47170c'],
    ['robot', 'Robot Path', 'learn', 'Give a robot its steps. A first taste of coding', 'Coding', '#3c5f98', '#0b1a35'],
    ['world', 'Big World', 'learn', 'Questions about animals, places and science', 'Knowledge', '#2b7f9a', '#04283a'],
    ['odd', 'Odd One Out', 'learn', 'Three belong together. Find the one that does not', 'Sorting', '#5b8c5a', '#0f2a17'],
    ['echo', 'Play It Back', 'learn', 'Hear a little tune, then play it with the arrows', 'Music', '#b0568f', '#33102b'],
    ['shop', 'Corner Shop', 'learn', 'Pay with coins and give the right change', 'Money', '#cf7f45', '#3f1c08'],
    ['paint', 'Paint Box', 'learn', 'Paint a picture with colours and stickers', 'Drawing', '#4b86b8', '#0c2440'],
    ['climb', 'Slides and Ladders', 'family', 'Roll, climb and slide to the top', '1 to 6 players', '#3f8f7c', '#07302a'],
    ['dance', 'Freeze Dance', 'family', 'Dance, and stand still when the music stops', '2 to 6 players', '#7c55c9', '#1d0f42'],
    ['know', 'Know Me Best', 'family', 'Guess what the others would choose', '2 to 6 players', '#d0657c', '#430f20'],
    ['five', 'Name Five', 'family', 'Five things, before the time is up', '2 to 6 players', '#3d78b5', '#081f3d'],
    ['story', 'Story Time', 'family', 'Tell one story together, a piece at a time', '1 to 6 players', '#5a5fae', '#13143c'],
    ['quiz', 'Quiz Night', 'family', 'Everyone gets questions for their own age', '2 to 6 players', '#8a3b86', '#260a2c'],
    ['act', 'Act It Out', 'family', 'Act, draw or describe while the family guesses', '3 to 6 players', '#c9503f', '#3f0d0a'],
    ['four', 'Four in a Row', 'family', 'Drop a disc, line up four', '1 or 2 players', '#d9a441', '#432a05'],
    ['close', 'Close Up', 'family', 'Know a famous painting from a tiny piece', '1 to 6 players', '#5f7466', '#14201a'],
    ['talk', 'Table Talk', 'family', 'Questions worth talking about', 'Everyone', '#4f9d84', '#062b22'],
    ...window.VelaMaking.LIST
  ].map(([id, n, g, d, tag, c, dk]) => ({ id, n, g, d, tag, c, dk, free: ['paint', ...window.VelaMaking.FREE].includes(id) })), BIBLE = window.VelaStories, TALES = (BIBLE?.TALES || []).map(({ id, n, d, tag, c, dk }) => ({ id, n, g: 'bible', d, tag, c, dk })), byId = i => LIST.find(x => x.id === i) || TALES.find(x => x.id === i); // Bible stories: app/stories.js
  /* The ages each game suits, one for each level it can start at. */
  const LES = window.VelaLessons, MADE = window.VelaMaking, AGES = { ...LES.AGES, ...MADE.AGES, pairs: [3, 5, 7, 9, 12], next: [4, 5, 7, 9, 11], clock: [5, 6, 7, 8, 10], robot: [5, 6, 8, 9, 11], world: [4, 6, 8, 10, 13], odd: [3, 5, 7, 9, 11], echo: [4, 5, 7, 9, 12], shop: [5, 6, 7, 8, 9], paint: [3, 9], climb: [3, 12], dance: [3, 14], talk: [4, 17], story: [4, 12], four: [6, 17], act: [6, 17], know: [6, 17], five: [6, 17], quiz: [6, 17], close: [7, 17], ...Object.fromEntries(TALES.map(t => [t.id, [3, 7]])) };
  const max = g => LES.NAMES[g]?.length || 5, level = (g, age) => clamp(AGES[g].filter(a => a <= (age > 17 ? 7 : age)).length, 1, max(g)), far = (g, age) => { const a = AGES[g], lo = a[0], hi = a.at(-1) + 2; return -(age < lo ? (lo - age) * 3 : age > hi ? age - hi : 0); };
  const skill = (g, l) => LES.NAMES[g]?.[l - 1] || SKILL[l];
  const TOYS = LES.WORDS, FIRST = 'sun egg cup hat key bee car bus star fish ball moon boat tree cake drum duck apple house heart snail flower rocket mushroom balloon umbrella snowman candle robot gem'.split(' ');
  const SKILL = ['', 'Starting out', 'Getting going', 'Confident', 'Strong', 'Expert'];

  /* ---------- Small helpers ---------- */
  const rnd = n => Math.random() * n | 0, pick = l => l[rnd(l.length)], mix = l => l.map(x => [Math.random(), x]).sort((a, b) => a[0] - b[0]).map(x => x[1]), between = (a, b) => a + rnd(b - a + 1);
  const some = (l, n) => mix(l).slice(0, n), range = n => Array.from({ length: n }, (_, i) => i), clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const toy = (k, c = '') => { const i = TOYS.indexOf(k); return `<i class="ty ${c} ${i > 29 ? 'b2' : ''}" role="img" aria-label="${k}" style="background-position:${i % 6 * 20}% ${(i % 30 / 6 | 0) * 25}%"></i>`; };
  /* The right answer among wrong ones, never twice the same. */
  const choices = (right, wrong, n) => mix([right, ...some([...new Set(wrong)].filter(x => x !== right), n - 1)]);
  const near = (x, n, min = 0) => { const s = new Set; for (let d = 1; s.size < n + 3; d++) { if (x - d >= min) s.add(x - d); s.add(x + d); } return [...s]; };
  const IC = { mus: 'M9 18a2.500 2.500 0 1 1-1.500-2.300V6l10-2v10.700M17.500 17a2.500 2.500 0 1 1-1.500-2.300', eye: 'M2.500 12S6 5.500 12 5.500 21.500 12 21.500 12 18 18.500 12 18.500 2.500 12 2.500 12zM12 9.500a2.500 2.500 0 1 0 0 5 2.500 2.500 0 0 0 0-5z', sound: 'M4 9.500v5h3.500L12 18.500v-13L7.500 9.500zM15.500 9a4 4 0 0 1 0 6M18 6.500a7.500 7.500 0 0 1 0 11', mute: 'M4 9.500v5h3.500L12 18.500v-13L7.500 9.500zM16 9.500l5 5M21 9.500l-5 5', say: 'M4 5h16v11H11l-5 4v-4H4zM8 9.500h8M8 12.500h5', u: 'M12 19V5M6 11l6-6 6 6', d: 'M12 5v14M6 13l6 6 6-6', l: 'M19 12H5M11 6l-6 6 6 6', r: 'M5 12h14M13 6l6 6-6 6', undo: 'M9 7H16a4.500 4.500 0 0 1 0 9.500H6M9 7l3.500-3.500M9 7l3.500 3.500', check: 'M5 12.500l4.500 4.500L19 7.500', x: 'M6 6l12 12M18 6L6 18', star: 'M12 3.500l2.600 5.500 6 .8-4.400 4.200 1.100 6L12 17.100 6.700 20l1.100-6L3.400 9.800l6-.8z' };
  const ic = (n, fill) => `<svg viewBox="0 0 24 24" fill="${fill ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${IC[n]}"/></svg>`;

  /* ---------- Look. Sizes are written in rem and turned into --u, a share of the screen, so a page that fits on one TV fits on all. ---------- */
  const U = s => String(s).replace(/(-?\d*\.?\d+)rem\b/g, 'calc($1*var(--u))');
  const css = `
.gm{--c:#888;--k:#111;--u:min(1.15vw,2.045vh);position:fixed;inset:0;overflow:hidden;color:#fff;background:var(--k);font:500 1.15rem/1.4 Outfit,system-ui,sans-serif;z-index:6}
.gm h1,.gm h2,.gm h3,.gm p{margin:0;letter-spacing:-.01em;text-shadow:none}.gm h1{font:700 4.6rem/1 Outfit,sans-serif;letter-spacing:-.035em}.gm h2{font:600 2.5rem/1.15 Outfit,sans-serif;letter-spacing:-.025em;text-wrap:balance}.gm h3{font:600 1.05rem/1.3 Outfit,sans-serif}
.gm .cov{position:absolute;inset:0;background:center/cover}.gm .cov::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,var(--k) 0,color-mix(in srgb,var(--k) 86%,transparent) 26%,color-mix(in srgb,var(--k) 20%,transparent) 56%,transparent 72%)}
.gm .fld{position:absolute;inset:0;background:radial-gradient(120% 100% at 50% -10%,color-mix(in srgb,var(--c) 78%,#fff 6%),color-mix(in srgb,var(--c) 58%,var(--k)) 48%,var(--k) 118%)}
.gm button{font:inherit;color:inherit;border:0;cursor:pointer;background:none;padding:0}
.gm .bt{display:inline-flex;align-items:center;justify-content:center;gap:.6rem;min-height:3.3rem;padding:.5rem 1.7rem;border-radius:9rem;background:#ffffff26;font-weight:600;transition:transform .18s var(--e)}.gm .bt.go{background:#fff;color:var(--k)}.gm .bt svg{width:1.35rem;height:1.35rem}.gm .bt.rd{padding:0;width:3.3rem}
.gm button:focus{outline:0}.gm .bt:focus{background:#fff;color:var(--k);transform:scale(1.07);box-shadow:0 0 0 .2rem var(--k),0 0 0 .42rem #fff}
.gm .bt[aria-pressed=true]{background:#ffffff59}.gm .bt[aria-pressed=true]:focus{background:#fff}.gm button[disabled]{opacity:.34;cursor:default}
.gm .rw_{display:flex;flex-wrap:wrap;gap:.8rem;align-items:center}
.gm .int{position:absolute;left:5.6rem;top:0;bottom:0;width:min(38rem,48%);display:flex;flex-direction:column;justify-content:center;gap:1.5rem;animation:gin .4s var(--e) backwards}.gm .int>p{font-size:1.45rem;opacity:.92;max-width:30rem}.gm .int .lv{display:flex;align-items:center;gap:1rem;font-weight:600}
.gm .lvs{display:flex;gap:.38rem}.gm .lvs i{width:2.1rem;height:.5rem;border-radius:1rem;background:#ffffff38}.gm .lvs i.on{background:#fff}
.gm .gtop{position:absolute;inset:0 0 auto;height:6.2rem;display:flex;align-items:center;gap:1rem;padding:0 4.6rem}.gm .gtop b{font-weight:600;font-size:1.25rem}.gm .gtop .sp{flex:1}.gm .gtop .pl{font-weight:600;padding:.4rem 1.1rem;border-radius:9rem;background:#0003;font-variant-numeric:tabular-nums}
.gm .dts{display:flex;gap:.55rem}.gm .dts i{width:.85rem;height:.85rem;border-radius:50%;background:#ffffff3a}.gm .dts i.y{background:#fff}.gm .dts i.n{background:#ffffff75}.gm .dts i.c{box-shadow:0 0 0 .2rem #fff;background:none}
.gm .gbd{position:absolute;inset:6.2rem 4.6rem 3rem;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2.3rem;text-align:center}.gm .gbd.gin>*{animation:gin .32s var(--e) backwards}.gm .gbd.gin>*:nth-child(2){animation-delay:.05s}.gm .gbd.gin>*:nth-child(3){animation-delay:.1s}
@keyframes gin{from{opacity:0;transform:translateY(1.1rem)}}@keyframes gpop{0%{transform:scale(.4);opacity:0}65%{transform:scale(1.14)}100%{transform:none}}@keyframes gshk{20%,60%{transform:translateX(-.6rem)}40%,80%{transform:translateX(.6rem)}}
.gm .ty{display:inline-block;width:6rem;aspect-ratio:1;background:url(/img/toys.webp) 0 0/600% 500%;flex:none}.gm .ty.b2{background-image:url(/img/toysb.webp)}.gm .ty.xl{width:17rem}.gm .ty.l{width:9.5rem}.gm .ty.m{width:6.6rem}.gm .ty.s{width:4.2rem}
.gm .an{display:flex;gap:1.3rem;justify-content:center;flex-wrap:wrap}.gm .an.two{display:grid;grid-template-columns:repeat(2,minmax(0,25rem));gap:1.1rem 1.3rem}
.gm .o{min-width:9.5rem;min-height:6.2rem;padding:.8rem 1.8rem;border-radius:1.5rem;background:#fff;color:var(--k);font-weight:650;font-size:2.5rem;line-height:1.12;letter-spacing:-.02em;display:grid;place-items:center;transition:transform .18s var(--e),opacity .2s;font-variant-numeric:tabular-nums}.gm .an.two .o{font-size:1.55rem;min-height:5.1rem;padding:.7rem 1.4rem}.gm .o .ty{width:6.4rem}
.gm .o:focus{transform:scale(1.09);box-shadow:0 0 0 .25rem var(--k),0 0 0 .55rem #fff}.gm .an.two .o:focus{transform:scale(1.045)}.gm .o.y{background:#35b46d;color:#fff;animation:gyes .4s var(--e)}.gm .o.n{animation:gshk .34s;opacity:.36}@keyframes gyes{45%{transform:scale(1.15)}}
.gm .gbd h3>.av{margin:0 auto .2rem}.gm .fx{min-height:2.1rem;font-size:1.35rem;font-weight:600}.gm .many{display:flex;flex-wrap:wrap;gap:.3rem .7rem;justify-content:center;align-items:center;max-width:58rem}.gm .gbig{font:700 6.8rem/1 Outfit,sans-serif;letter-spacing:-.03em;font-variant-numeric:tabular-nums}.gm .gbig em{font-style:normal;opacity:.55}
.gm .sl_{display:flex;gap:.75rem;justify-content:center}.gm .sl_ i{font:700 3.3rem/1 Outfit,sans-serif;font-style:normal;width:4.6rem;height:5.5rem;border-radius:1.1rem;display:grid;place-items:center;background:#0003;box-shadow:inset 0 0 0 .16rem #ffffff40}.gm .sl_ i.f{background:#fff;color:var(--k);box-shadow:none;animation:gpop .26s var(--e)}.gm .sl_ i.c{box-shadow:inset 0 0 0 .22rem #fff}
.gm .gtl{width:5rem;height:5rem;border-radius:1.2rem;background:#fff;color:var(--k);font:700 2.7rem/1 Outfit,sans-serif;transition:transform .18s var(--e)}.gm .gtl:focus{transform:scale(1.13);box-shadow:0 0 0 .22rem var(--k),0 0 0 .48rem #fff}.gm .gtl.n{animation:gshk .34s}.gm .gtl[disabled]{opacity:.16}
.gm .cds{display:grid;gap:1rem;justify-content:center}.gm .cd{width:var(--w);height:var(--w);position:relative;border-radius:1.4rem;transition:transform .18s var(--e)}.gm .cd>*{position:absolute;inset:0;border-radius:inherit;display:grid;place-items:center;transition:transform .2s,opacity .12s}.gm .cd .bk{background:color-mix(in srgb,var(--c) 60%,#fff);box-shadow:inset 0 0 0 .3rem #ffffff66}.gm .cd .bk::after{content:"";width:34%;aspect-ratio:1;border-radius:50%;box-shadow:inset 0 0 0 .28rem #fffc}.gm .cd .ft{background:#fff;opacity:0;transform:scaleX(.1)}.gm .cd.up .ft{opacity:1;transform:none}.gm .cd.up .bk{opacity:0;transform:scaleX(.1)}.gm .cd .ty{width:82%}
.gm .cd:focus{transform:scale(1.07);box-shadow:0 0 0 .2rem var(--k),0 0 0 .5rem #fff}.gm .cd.ok .ft{background:#d8f6e2}
.gm .sq{display:flex;gap:1rem;align-items:center;justify-content:center;flex-wrap:wrap}.gm .sq>*{animation:gpop .3s var(--e) backwards}.gm .sq .gnm{min-width:6.6rem;height:6.6rem;padding:0 1rem;border-radius:1.3rem;background:#ffffff24;display:grid;place-items:center;font:700 3rem/1 Outfit,sans-serif}.gm .sq .qm{width:6.6rem;height:6.6rem;border-radius:1.3rem;box-shadow:inset 0 0 0 .2rem #fff;display:grid;place-items:center;font:700 3.2rem/1 Outfit,sans-serif}
.gm .clk{width:21rem;height:21rem;filter:none}.gm .gbd:has(.two) .clk{width:18rem;height:18rem}
.gm .rob{display:grid;grid-template-columns:auto 24rem;gap:4rem;align-items:center;text-align:left}.gm .gr{position:relative;display:grid;gap:.4rem;padding:.8rem;border-radius:1.6rem;background:#0003}.gm .gr>i:not(.ty){width:var(--z);height:var(--z);border-radius:.9rem;background:#ffffff24}.gm .gr>i.w:not(.ty){background:repeating-linear-gradient(0deg,#e39a6a 0 1.5rem,#a85d34 1.5rem 1.7rem);box-shadow:inset 0 .3rem 0 #ffffff1c}.gm .gr>.ty{position:absolute;left:.8rem;top:.8rem;width:var(--z);transition:transform .32s var(--e),opacity .2s}
.gm .cmds{display:flex;flex-wrap:wrap;gap:.45rem;min-height:3.2rem}.gm .cmds i{width:3.1rem;height:3.1rem;border-radius:.8rem;display:grid;place-items:center;background:#0003;box-shadow:inset 0 0 0 .13rem #ffffff33;position:relative;font-style:normal}.gm .cmds i.f{background:#fff;color:var(--k);box-shadow:none}.gm .cmds i.now{background:#ffd25e}.gm .cmds svg{width:1.5rem;height:1.5rem}.gm .cmds b{position:absolute;right:-.35rem;top:-.45rem;background:var(--k);color:#fff;border-radius:9rem;font-size:.95rem;padding:.02rem .45rem}
.gm .pad{display:grid;grid-template-columns:repeat(3,4.4rem);gap:.6rem}.gm .pad .bt{min-height:4.4rem;width:4.4rem;padding:0;border-radius:1.2rem}.gm .pad .bt svg{width:2rem;height:2rem}
.gm .av{width:3.4rem;height:3.4rem}.gm .who_{display:flex;flex-wrap:wrap;gap:1rem 1.3rem}.gm .pp{display:grid;justify-items:center;gap:.5rem;font-weight:600;width:7.4rem;opacity:.5;transition:transform .18s var(--e),opacity .2s;font-size:1.05rem}.gm .pp .av{width:5.4rem;height:5.4rem}.gm .pp small{opacity:.8;font-weight:500;font-size:.92rem}.gm .pp[aria-pressed=true],.gm .pp.on{opacity:1}.gm .pp[aria-pressed=true] .av{box-shadow:0 0 0 .22rem var(--k),0 0 0 .42rem #fff}.gm .pp:focus{transform:scale(1.09);opacity:1}.gm .pp:focus .av{box-shadow:0 0 0 .22rem var(--k),0 0 0 .52rem #fff}.gm .gu{display:grid!important;place-items:center;font:700 2.2rem/1 Outfit,sans-serif;background:#ffffff30!important;color:#fff}
.gm .scs{display:flex;gap:1.3rem;align-items:center}.gm .scs>span{display:flex;align-items:center;gap:.55rem;font-weight:600;opacity:.6;font-variant-numeric:tabular-nums}.gm .scs>span .av{width:2.5rem;height:2.5rem}.gm .scs>.on{opacity:1}.gm .scs>.on .av{box-shadow:0 0 0 .18rem var(--k),0 0 0 .34rem #fff}
.gm .pds{display:grid;grid-template-columns:repeat(3,8.6rem);grid-template-rows:repeat(3,8.6rem);gap:.8rem}.gm .pdx{border-radius:2rem;background:var(--p);color:#1b1b26;opacity:.5;display:grid;place-items:center;transition:transform .12s,opacity .12s}.gm .pdx svg{width:3rem;height:3rem}.gm .pdx.lit{opacity:1;transform:scale(1.1);box-shadow:0 0 0 .4rem #fff}.gm .pu{grid-area:1/2}.gm .pl_,.gm .pdx.pl{grid-area:2/1;padding:0;font-size:inherit}.gm .pdx.pr{grid-area:2/3}.gm .pdx.pd{grid-area:3/2}
.gm .shp{display:flex;gap:3rem}.gm .shp>div{position:relative}.gm .prc{position:absolute;right:-1.6rem;bottom:0;background:#fff;color:var(--k);border-radius:.8rem;padding:.2rem .9rem;font:700 2.1rem/1.2 Outfit,sans-serif}.gm .coin{width:4.6rem;height:4.6rem;border-radius:50%;display:grid;place-items:center;font:700 1.9rem/1 Outfit,sans-serif;color:#4b2a05;background:radial-gradient(circle at 35% 28%,#ffe9a8,#eeb23a 62%,#c98818);box-shadow:inset 0 0 0 .3rem #fff5,0 .3rem .5rem #0004}.gm .coin.c1,.gm .coin.c2{background:radial-gradient(circle at 35% 28%,#ffd9b8,#cf7f45 62%,#a55a27)}.gm .coin.c10,.gm .coin.c20{background:radial-gradient(circle at 35% 28%,#fff,#c3ccd6 62%,#8f9bab)}.gm .try{display:flex;flex-wrap:wrap;gap:.4rem;min-height:5rem;min-width:32rem;max-width:60rem;padding:.7rem 1.4rem;border-radius:1.4rem;background:#0003;align-items:center;justify-content:center}.gm .try .coin{animation:gpop .25s var(--e)}.gm .cnb{border-radius:50%;transition:transform .18s var(--e)}.gm .cnb .coin{width:5.6rem;height:5.6rem}.gm .cnb:focus{transform:scale(1.13);box-shadow:0 0 0 .2rem var(--k),0 0 0 .5rem #fff}
.gm .pnt{flex-direction:row;inset:2rem 2.4rem;gap:2rem}.gm .pal{display:grid;grid-template-columns:repeat(2,3.9rem);gap:.55rem}.gm .pal.one{grid-template-columns:9.4rem}.gm .pal .bt{padding:.5rem}.gm .ink{width:3.9rem;height:3.55rem;border-radius:1rem;display:grid;place-items:center;transition:transform .16s var(--e)}.gm .ink.stk{background:#ffffff26}.gm .ink .ty{width:3.1rem}.gm .ink[aria-pressed=true]{box-shadow:0 0 0 .16rem var(--k),0 0 0 .34rem #ffd25e}.gm .ink:focus{transform:scale(1.14);box-shadow:0 0 0 .16rem var(--k),0 0 0 .42rem #fff}.gm .pge{display:grid;grid-template-columns:repeat(16,3.5rem);background:#fdfaf3;border-radius:1rem;overflow:hidden;box-shadow:0 1.2rem 2.4rem #0005}.gm .pge button{width:3.5rem;height:3.9rem;display:grid;place-items:center;box-shadow:inset 0 0 0 1px #0000000d;position:relative}.gm .pge .ty{width:3.4rem}.gm .pge button:focus{box-shadow:inset 0 0 0 .22rem #111,inset 0 0 0 .4rem #fff}
.gm .clb{display:grid;grid-template-columns:auto 15rem;gap:3rem;align-items:center;padding-left:5rem}.gm .brd{position:relative;border-radius:1.4rem;background:#0003}.gm .brd>i{position:absolute;font:600 1.05rem/1 Outfit,sans-serif;font-style:normal;padding:.5rem;text-align:left;background:#ffffff2e;box-shadow:inset 0 0 0 1px #ffffff1f;box-sizing:border-box}.gm .brd>i.k{background:#ffffff17}.gm .brd>i.z{background:#ffd25e;color:#3d2a00}.gm .brd svg{position:absolute;inset:0;width:100%;height:100%}.gm .tok{position:absolute;left:0;top:0;transition:transform .26s var(--e)}.gm .tok .av{width:3.4rem;height:3.4rem;box-shadow:0 0 0 .16rem #fff,0 .3rem .6rem #0006}.gm .tok .gu{background:#5a46a8!important;font-size:1.4rem}.gm .tok.on{z-index:2}.gm .tok.on .av{box-shadow:0 0 0 .28rem #ffd25e,0 .3rem .6rem #0006}.gm .sid{display:grid;gap:1.6rem;justify-items:center}.gm .die{width:8rem;height:8rem;border-radius:1.8rem;background:#fff;display:grid;grid-template-columns:repeat(3,1fr);padding:1.1rem;box-sizing:border-box;place-items:center;box-shadow:0 .8rem 1.6rem #0005}.gm .die i{width:1.5rem;height:1.5rem;border-radius:50%}.gm .die i.y{background:#e2452f}
.gm .bop{display:flex;gap:2rem}.gm .bop .ty{width:13rem;animation:gbop 1s ease-in-out infinite}@keyframes gbop{0%,50%,100%{transform:none}25%{transform:translateY(-1.6rem) rotate(-9deg)}75%{transform:translateY(-1.6rem) rotate(9deg)}}.gm .pp.on[aria-pressed=true]{opacity:.45}
.gm .cwd{gap:1rem;width:min(44rem,54%)}.gm .cwd h1{font-size:3.6rem}.gm .cwd .pp{width:6.6rem}.gm .cwd .pp .av{width:4.2rem;height:4.2rem}.gm .bt.sm{min-height:2.7rem;padding:.3rem 1.2rem;font-size:1.02rem}.gm .turn .av{width:11rem;height:11rem}.gm .turn .gu{font-size:4.4rem}.gm .crd{background:#fff;color:var(--k);border-radius:2.2rem;padding:3rem 3.6rem;max-width:56rem;min-width:30rem;font:650 3rem/1.18 Outfit,sans-serif;letter-spacing:-.025em;text-wrap:balance;animation:gin .35s var(--e)}
.gm .tm{font:700 9rem/1 Outfit,sans-serif;font-variant-numeric:tabular-nums;letter-spacing:-.04em}.gm .bar{width:34rem;max-width:80vw;height:.7rem;border-radius:1rem;background:#ffffff30;overflow:hidden}.gm .bar i{display:block;height:100%;background:#fff;border-radius:1rem;transform-origin:left;transition:transform 1s linear}
.gm .str{display:flex;gap:1.2rem;justify-content:center}.gm .str .ty{width:9rem;animation:gpop .5s var(--e) backwards}.gm .str .ty.no{filter:grayscale(1) brightness(.6);opacity:.35;animation:none}
.gm .pod{display:flex;gap:2.4rem;align-items:flex-end;justify-content:center}.gm .pod>div{display:grid;justify-items:center;gap:.5rem;font-weight:600;font-size:1.25rem;animation:gin .5s var(--e) backwards}.gm .pod .av{width:7rem;height:7rem}.gm .pod>.w .av{width:11rem;height:11rem;box-shadow:0 0 0 .3rem var(--k),0 0 0 .6rem #ffd25e}.gm .pod b{font-size:1.7rem}.gm .pod>.w .gu{font-size:4rem}
.gm .fb{display:grid;grid-template-columns:repeat(7,4.3rem);gap:.7rem;padding:1rem;border-radius:1.8rem;background:#1f4fa6;box-shadow:inset 0 .2rem 0 #ffffff2e,0 1.4rem 2.6rem #0005;position:relative}.gm .fb button{display:grid;gap:.7rem;border-radius:1.2rem}.gm .fb i{width:4.3rem;height:4.3rem;border-radius:50%;background:#0b2350}.gm .fb i.a{background:radial-gradient(circle at 36% 30%,#ff8d74,#e23b2b 62%)}.gm .fb i.b{background:radial-gradient(circle at 36% 30%,#ffe58a,#f2b01c 62%)}.gm .fb i.new{animation:gdrop .34s cubic-bezier(.5,0,.9,.6)}.gm .fb i.win{box-shadow:0 0 0 .35rem #fff}@keyframes gdrop{from{transform:translateY(calc(var(--n)*-5rem))}}.gm .fb button:focus{background:#ffffff2b;box-shadow:0 0 0 .3rem #fff}.gm .hang{height:4.4rem;display:grid;place-items:center}
.gm .crop{width:37rem;height:20.8rem;border-radius:1.4rem;overflow:hidden;background:#0004;position:relative;box-shadow:0 1.4rem 3rem #0006}.gm .crop img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:transform .9s var(--e)}
.gm .ths{display:grid;grid-template-columns:repeat(4,13rem);gap:1.1rem}.gm .th{border-radius:1rem;overflow:hidden;aspect-ratio:4/3;background:#0004;transition:transform .18s var(--e)}.gm .th img{width:100%;height:100%;object-fit:cover;display:block}.gm .th:focus{transform:scale(1.08);box-shadow:0 0 0 .22rem var(--k),0 0 0 .5rem #fff}.gm .th.n{opacity:.28}.gm .th.y{box-shadow:0 0 0 .4rem #35b46d}
${LES.css}
${MADE.css}
${BIBLE?.css || ''}
.gm .pic{background:center/cover}.gm .pts{display:flex;align-items:center;gap:.5rem}.gm .pts svg{width:1.2rem;height:1.2rem;color:#ff9d1e}.gm .pts b{min-width:2ch;text-align:right}.gm .pts em{font-style:normal;opacity:.75;font-size:.95rem}.gm .gtop>.av{width:2.6rem;height:2.6rem}
.gm .plus{position:absolute;right:12rem;top:4.6rem;font:750 2rem/1 Outfit,sans-serif;color:#ff8a00;pointer-events:none;z-index:4}.gm .cf{position:absolute;left:50%;top:40%;width:3rem;pointer-events:none;z-index:4}
.gm .an.big .o{min-width:15rem;min-height:13rem}.gm .an.grd{display:grid;grid-template-columns:repeat(4,auto);gap:1.1rem}.gm .an.grd .o{min-height:9.5rem;min-width:12rem;padding:.6rem}.gm .an.grd .o .ty{width:8rem}
.gm .frc{display:inline-grid;justify-items:center;font-size:2rem;line-height:1.05}.gm .frc b{border-bottom:.2rem solid;padding:0 .4rem}
.gm.lt{color:#16324a}.gm.lt .gtop .pl{background:#ffffffc9}.gm.lt .bt{background:#ffffffd6}.gm.lt .bt.go{background:#16324a;color:#fff}.gm.lt .bt:focus{background:#16324a;color:#fff;box-shadow:0 0 0 .2rem #fff,0 0 0 .5rem #ff8a3c}.gm.lt .bt[aria-pressed=true]{background:#ffd98a}.gm.lt .bt[aria-pressed=true]:focus{background:#16324a}
.gm.lt :is(.o,.gtl,.cd,.cnb,.pdx):focus{box-shadow:0 0 0 .22rem #fff,0 0 0 .62rem #ff8a3c}.gm.lt .o{color:#16324a}.gm.lt .o.y{color:#fff}.gm.lt .dts i{background:#16324a2b}.gm.lt .dts i.y{background:#2fa866}.gm.lt .dts i.n{background:#16324a70}.gm.lt .dts i.c{background:none;box-shadow:0 0 0 .2rem #16324a}
.gm.lt .sl_ i{background:#fff9;box-shadow:inset 0 0 0 .16rem #16324a38}.gm.lt .sl_ i.c{box-shadow:inset 0 0 0 .24rem #ff8a3c}.gm.lt .sl_ i.f{background:#fff;color:#16324a}.gm.lt .sq .gnm{background:#ffffffd6}.gm.lt .sq .qm{box-shadow:inset 0 0 0 .22rem #16324a;background:#ffffff70}.gm.lt .gr,.gm.lt .try{background:#16324a2e}.gm.lt .cmds i{background:#ffffff8c;box-shadow:inset 0 0 0 .13rem #16324a30}.gm.lt .cmds i.f{background:#16324a;color:#fff}.gm.lt .cmds i.now{background:#ff8a3c}.gm.lt .pad .bt{background:#fff}
.gm .hof{position:absolute;right:4.6rem;bottom:3.4rem;min-width:17rem;padding:1.1rem 1.4rem;border-radius:1.5rem;background:#fffffff0;color:#16324a;display:grid;gap:.6rem;animation:gin .5s .15s var(--e) backwards}.gm .hof h3{opacity:.7}.gm .hof p{display:flex;align-items:center;gap:.7rem;font-weight:600}.gm .hof .av{width:2.3rem;height:2.3rem}.gm .hof p b{margin-left:auto;padding-left:1.4rem;font-variant-numeric:tabular-nums}.gm .me_{display:flex;align-items:center;gap:.8rem;font-weight:600}.gm .me_ .av{width:2.8rem;height:2.8rem}
.gm .tot{font:750 5rem/1 Outfit,sans-serif;font-variant-numeric:tabular-nums;letter-spacing:-.03em}.gm .rec{display:inline-flex;align-items:center;gap:.7rem;padding:.6rem 1.6rem;border-radius:9rem;background:#ffd25e;color:#4a2c00;font-weight:700;font-size:1.3rem;animation:gpop .5s .35s var(--e) backwards}.gm .rec svg{width:1.5rem;height:1.5rem}
@media(max-width:860px){.gm .hof{display:none}.gm{--u:16px}.gm h1{font-size:2.9rem}.gm h2{font-size:1.7rem}.gm .int{left:1.3rem;right:1.3rem;width:auto}.gm .gtop{padding:0 1.1rem;height:4.6rem}.gm .gbd{inset:4.6rem 1.1rem 1.2rem;gap:1.4rem;overflow:auto;justify-content:safe center}.gm .an.two{grid-template-columns:minmax(0,1fr)}.gm .o{min-width:5.4rem;min-height:4.4rem;font-size:1.8rem;padding:.5rem 1rem}.gm .gbig{font-size:4rem}.gm .rob{grid-template-columns:1fr;gap:1.2rem}.gm .fb{grid-template-columns:repeat(7,2.55rem);gap:.35rem;padding:.6rem}.gm .fb i{width:2.55rem;height:2.55rem}.gm .fb button{gap:.35rem}.gm .crop{width:100%;height:auto;aspect-ratio:16/9;flex:none}.gm .ths{grid-template-columns:1fr 1fr}.gm .crd{min-width:0;padding:1.7rem;font-size:1.7rem}.gm .ty.xl{width:10rem}.gm .clk{width:14rem;height:14rem}.gm .sl_ i{width:2.5rem;height:3.2rem;font-size:1.8rem}.gm .sl_{gap:.35rem}.gm .cov::after{background:linear-gradient(0deg,var(--k) 20%,color-mix(in srgb,var(--k) 55%,transparent))}.gm .cds{gap:.5rem}.gm .cd{width:min(var(--w),21vw);height:min(var(--w),21vw)}}
@media(prefers-reduced-motion:reduce){.gm *{animation:none!important}}`;

  /* ---------- Sound: a few soft notes, made here ---------- */
  let ac; const wake = () => { ac = ac || new AudioContext; if (ac.state === 'suspended') ac.resume(); return ac; }, note = (f, at = 0, len = .22, g = .07, type = 'triangle') => { wake(); const t = ac.currentTime + at, o = ac.createOscillator(), a = ac.createGain(); o.type = type; o.frequency.value = f; a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(g, t + .012); a.gain.exponentialRampToValueAtTime(.0001, t + len); o.connect(a).connect(ac.destination); o.start(t); o.stop(t + len + .02); };
  const SND = { yes: () => [523, 659, 784].forEach((f, i) => note(f, i * .07)), no: () => note(196, 0, .25, .06, 'sine'), tap: () => note(700, 0, .07, .035), win: () => [523, 659, 784, 1047, 1319].forEach((f, i) => note(f, i * .1, .4)), tick: () => note(880, 0, .05, .03), end: () => [440, 330].forEach((f, i) => note(f, i * .2, .45, .08)), drop: () => note(240, .22, .12, .07, 'sine') };

  /* Recordings: voice/list.json says where each one is inside its pack. A pack is fetched when something in it is first needed. */
  const norm = LES.norm, BOX = { map: null, list: null, packs: {}, bufs: new Map };
  const listed = () => BOX.list ??= fetch('/voice/list.json').then(r => r.ok ? r.json() : Promise.reject(r.status)).then(j => { const m = new Map; for (const p in j) for (const k in j[p]) m.set(p === 'fx' || p.startsWith('tune') ? '#' + k : k, [p, ...j[p][k]]); return BOX.map = m; }).catch(() => { BOX.list = null; return new Map; });
  const clip = async k => {
    if (BOX.bufs.has(k)) { const b = BOX.bufs.get(k); if (k[0] !== '#') { BOX.bufs.delete(k); BOX.bufs.set(k, b); } return b; }
    const e = (BOX.map || await listed()).get(k); if (!e) return null;
    try { const all = await (BOX.packs[e[0]] ??= fetch('/voice/' + e[0] + '.bin').then(r => r.ok ? r.arrayBuffer() : Promise.reject(r.status))), b = await wake().decodeAudioData(all.slice(e[1], e[1] + e[2])); BOX.bufs.set(k, b); const v = [...BOX.bufs.keys()].filter(x => x[0] !== '#'); if (v.length > 40) BOX.bufs.delete(v[0]); return b; } catch { delete BOX.packs[e[0]]; return null; }
  };
  const start_ = (b, gain, loop, at = 0) => { const c = wake(), n = c.createBufferSource(), g = c.createGain(); n.buffer = b; g.gain.value = gain; if (loop) { n.loop = true; n.loopEnd = loop; } n.connect(g).connect(c.destination); n.start(0, at); return { n, g, stop(s = .06) { try { g.gain.setTargetAtTime(0, c.currentTime, s / 3); n.stop(c.currentTime + s); } catch { } } }; };

  /* ---------- One open game ---------- */
  function open(el, id, H) {
    const G = byId(id), esc = H.esc, W = window.VelaWords; let on = 1, arrows = null, timers = [], every = 0, busy = 0, MAX = max(id), L = clamp(H.level(id), 1, MAX), playing = 0, leave = null, pts = 0, streak = 0, page_ = 0;
    const learn = G.g === 'learn', young = H.age < 6;
    if (!document.getElementById('gmcss')) { const s = document.createElement('style'); s.id = 'gmcss'; s.textContent = U(css); document.head.append(s); }
    el.innerHTML = `<div class="gm" style="--c:${G.c};--k:${G.dk}"></div>`; const root = el.firstElementChild;
    const $ = q => root.querySelector(q), all = q => [...root.querySelectorAll(q)], wait = (ms, f) => timers.push(setTimeout(() => { if (on) f(); }, ms)), still = () => { page_++; timers.forEach(clearTimeout); timers = []; }, quiet = () => { still(); clearInterval(every); busy = 0; arrows = null; };
    /* A game may take the arrows for itself while it waits for them. */
    const keys = e => { const k = { ArrowUp: 'u', ArrowDown: 'd', ArrowLeft: 'l', ArrowRight: 'r' }[e.key]; if (!k || !arrows) return; e.preventDefault(); e.stopImmediatePropagation(); H.awake(); if (!e.repeat) arrows(k); }; window.addEventListener('keydown', keys, true);
    const scenery = { count: 'field', abc: 'room', spell: 'room', read: 'room', things: 'field', pairs: 'sea', next: 'field', clock: 'room', robot: 'night', world: 'sea', odd: 'field', echo: 'night', shop: 'room', bee: 'room', turn: 'sea', colour: 'room', dress: 'room' }[id], dark = scenery === 'night';
    /* Sound effects, music and the voice. The music steps back while the voice speaks. */
    for (const p of ['toys.webp', 'toysb.webp', scenery && `play-bg${scenery}.jpg`]) if (p) { const m = new Image; m.src = '/img/' + p; m.decode().catch(() => { }); } // on the first page, so nothing appears late in a question
    const ready = {}; for (const k of ['tap', 'tick', 'yes', 'no', 'good', 'win', 'record', 'whoosh', 'boing', 'drop', 'pop', 'flip', 'coin', 'end', 'up', 'down', 'spark', ...range(10).map(i => 'n' + i)]) clip('#' + k).then(b => ready[k] = b);
    const snd = k => { if (H.set().snd) try { ready[k] ? start_(ready[k], .5) : SND[k]?.(); } catch { } }, fx = snd;
    let song = null, tuneNow = '', saying = null, vt = 0; const LOUD = .16, tune = async (k, loud = LOUD, any) => { if (tuneNow === k) return; hushTune(); tuneNow = k; if (!k || !H.set().snd || !any && !H.set().mus) { return; } const b = await clip('#' + k); if (on && b && tuneNow === k) { song = start_(b, 0, BOX.map.get('#' + k)[3] / 1000, any ? rnd(4) * 4 : 0); song.loud = loud; song.g.gain.setTargetAtTime(loud, ac.currentTime, .25); } }, hushTune = () => { song?.stop(.35); song = null; tuneNow = ''; };
    const duck = d => { if (song) song.g.gain.setTargetAtTime(d ? song.loud * .32 : song.loud, ac.currentTime, .12); $('.gd')?.classList.toggle('tk', !!d); };
    const hush = () => { vt++; saying?.stop(); saying = null; duck(0); H.hush(); }, soon = (p, ms) => Promise.race([p, new Promise(ok => setTimeout(() => ok(null), ms))]);
    /* Says one recording or several in a row. Something that was never recorded is left out of a row; alone, the TV's own voice says it. */
    const speak = async t => {
      hush(); const me = vt, l = [t].flat().filter(Boolean).map(String); await soon(listed(), 3000);
      for (const x of l) { const b = await soon(clip(norm(x)), 3000); if (me !== vt || !on) return; if (!b) { (window.VelaMissed ??= new Set).add(x); if (l.length > 1) continue; H.speak(x); await new Promise(ok => setTimeout(ok, 300 + x.length * 60)); continue; } saying = start_(b, 1); duck(1); await new Promise(ok => setTimeout(ok, b.duration * 1000 + 30)); if (me !== vt) return; }
      saying = null; duck(0);
    };
    const say = (t, always) => { if (always || H.set().say) return speak(t); }, hear = t => say(t, 1);
    /* For lessons: each step waits for the one before, and a new page ends them all. */
    const after = (p, v) => p === page_ && on ? v : new Promise(() => { }), sleep = ms => new Promise(ok => wait(ms, ok)), run = f => { still(); f(); };
    const talk = async (t, ms = 0, cap = 0, always = 0) => { const p = page_; if (cap && typeof t === 'string' && /[.?!]$/.test(t)) put('[data-cap]', esc(t[0].toUpperCase() + t.slice(1))); if (always || H.set().say) await Promise.all([speak(t), sleep(ms)]); else await sleep(cap ? Math.max(ms, Math.min(1500, 500 + String(t).length * 32)) : ms); return after(p); };
    /* Points: ten for each right answer and more at higher levels; right answers in a row are worth more each time. */
    const award = (n, first = 1) => { streak = first ? streak + 1 : 0; const w = n + (first ? L + Math.min(streak - 1, 5) * 2 : 0); pts += w; const e = $('[data-pts]'); if (e) { e.textContent = pts; e.animate([{ transform: 'scale(1.5)' }, { transform: 'none' }], { duration: 300 }); const s = $('[data-row]'); if (s) s.textContent = streak > 2 ? streak + ' in a row' : ''; root.insertAdjacentHTML('beforeend', U(`<span class="plus">+${w}</span>`)); const p = root.lastElementChild; p.animate([{ transform: 'translateY(26px)', opacity: 0 }, { opacity: 1, transform: 'none', offset: .3 }, { opacity: 0, transform: 'translateY(-14px)' }], { duration: 1100, fill: 'forwards' }).onfinish = () => p.remove(); } };
    const cheer = (n = 8) => { if (matchMedia('(prefers-reduced-motion:reduce)').matches) return; fx('spark'); for (let i = 0; i < n; i++) { root.insertAdjacentHTML('beforeend', toy(pick(['star', 'heart', 'star', 'balloon', 'gem']), 'cf')); const e = root.lastElementChild, a = (i + Math.random() * .6) / n * 2 * Math.PI, d = 20 + rnd(16); e.style.width = U(1.8 + Math.random() * 2 + 'rem'); e.animate([{ transform: 'scale(.3)', opacity: 0 }, { opacity: 1, offset: .15 }, { transform: U(`translate(${Math.cos(a) * d}rem,${Math.sin(a) * d * .55}rem) rotate(${rnd(240) - 120}deg)`), opacity: 0 }], { duration: 900 + rnd(400), easing: 'cubic-bezier(.15,.7,.4,1)', fill: 'forwards' }).onfinish = () => e.remove(); } };
    let acts = {}; const set = (html, a = {}, first = '[data-f]') => { quiet(); acts = a; root.classList.toggle('lt', html.includes('fld pic') && !dark); root.innerHTML = U(html); ($(first) || $('button:not([disabled])'))?.focus({ preventScroll: true }); };
    const put = (e, f) => { const n = typeof e === 'string' ? $(e) : e; if (n) n.innerHTML = U(f); };
    const click = e => { const b = e.target.closest('[data-g]'); if (!b || b.disabled || busy) return; const [n, ...x] = b.dataset.g.split('|'); if (n !== 'ans') snd('tap'); acts[n]?.(x.join('|'), b); }; root.addEventListener('click', click);
    const bt = (g, l, c = '', x = '') => `<button class="bt ${c}" data-g="${esc(g)}" ${x}>${l}</button>`, fld = scenery ? `<div class="fld pic" style="background-image:url(/img/play-bg${scenery}.jpg)"></div>` : '<div class="fld"></div>', guide = () => learn && H.age < 9 ? `<span class="gd">${toy('dog', 'm')}</span>` : '';
    const sounds = () => bt('snd', ic(H.set().snd ? 'sound' : 'mute'), 'rd', `aria-label="Sound ${H.set().snd ? 'on' : 'off'}"`) + bt('mus', ic('mus') + `<span>Music: ${H.set().mus ? 'on' : 'off'}</span>`) + bt('say', ic('say') + `<span>Voice: ${H.set().say ? 'on' : 'off'}</span>`);
    const ear = () => bt('again', ic('say'), 'rd', 'aria-label="Hear it again"'), hof = () => { const l = H.tops(id).slice(0, 3); return l.length ? `<div class="hof"><h3>Family records</h3>${l.map(p => `<p>${p.av}<span>${esc(p.n)}</span><b>${p.s ? p.s : p.w + (p.w === 1 ? ' win' : ' wins')}</b></p>`).join('')}</div>` : ''; };
    const top = (mid = '', right = '') => `<div class="gtop">${learn ? H.me.av : ''}<b>${learn ? esc(H.me.n) : G.n}</b>${mid}<span class="sp"></span>${right}${learn && !G.free ? `<span class="pl pts" aria-label="Score">${ic('star', 1)}<b data-pts>${pts}</b><em data-row>${streak > 2 ? streak + ' in a row' : ''}</em></span>` : ''}${H.left()}</div>`;
    const dots = (n, at, res) => `<div class="dts" aria-label="Question ${at + 1} of ${n}">${range(n).map(i => `<i class="${i === at ? 'c' : res[i] === undefined ? '' : res[i] ? 'y' : 'n'}"></i>`).join('')}</div>`;
    const wins = p => p.n === 'Parents' ? 'win' : 'wins', face = p => p.av || `<span class="av gu">${esc(/^Guest \d/.test(p.n) ? p.n.slice(6) : p.n[0])}</span>`;

    /* First page of a learning game */
    function start() {
      playing = 0; leave = null; const r = H.record(id);
      set(`<div class="cov" style="background-image:url(/img/play-${id}.jpg)"></div><div class="int"><h1>${G.n}</h1><p>${G.d}.</p>${G.free ? '' : `<div class="me_">${H.me.av}<span>${esc(H.me.n)} is playing${H.tops(id).find(p => p.id === H.me.id)?.s ? `. Best score: ${H.tops(id).find(p => p.id === H.me.id).s}` : ''}</span></div>`}${G.free ? '' : `<div class="lv">${bt('lv|-1', '−', 'rd', `aria-label="Easier" ${L < 2 ? 'disabled' : ''}`)}<div><div class="lvs">${range(MAX).map(i => `<i style="width:${12 / MAX}rem" class="${i < L ? 'on' : ''}"></i>`).join('')}</div><h3 style="margin-top:.5rem">Level ${L}: ${skill(id, L)}</h3></div>${bt('lv|1', '+', 'rd', `aria-label="Harder" ${L >= MAX ? 'disabled' : ''}`)}</div>`}${G.free ? '' : H.goal() ? `<h3>${H.goal()}</h3>` : r.n ? `<h3>Played ${r.n} ${r.n === 1 ? 'time' : 'times'}</h3>` : ''}<div class="rw_">${bt('go', 'Start', 'go', 'data-f')}${id === 'count' ? bt('how', ic('eye') + 'Show me how') : ''}${sounds()}</div></div>${hof()}`,
        { go: play, how() { again_ = 1; play(); }, lv(d) { L = clamp(L + +d, 1, MAX); start(); const b = $(`[data-g="lv|${d}"]`); if (b && !b.disabled) b.focus(); }, ...toggles(start) });
      hushTune(); say(G.n + '.');
    }
    let again_ = 0; const toggles = again => ({ mus() { H.set({ mus: H.set().mus ? 0 : 1 }); again(); $('[data-g=mus]')?.focus(); }, snd() { H.set({ snd: H.set().snd ? 0 : 1 }); again(); $('[data-g=snd]')?.focus(); snd('yes'); }, say() { H.set({ say: H.set().say ? 0 : 1 }); again(); $('[data-g=say]')?.focus(); } });
    const play = () => { playing = 1; leave = start; pts = streak = 0; if (id !== 'echo') tune({ night: 'tune-night', sea: 'tune-calm', room: 'tune-calm' }[scenery] || 'tune-day'); LES.play[id] || MADE.play[id] ? (LES.play[id] || MADE.play[id])(kit()) : ({ clock: ask, next: ask, world: ask, odd: ask, pairs, robot, echo, shop, paint })[id](); };

    /* End of a learning round */
    function finish(right, of, line) {
      const share = right / of, s = share >= .85 ? 3 : share >= .6 ? 2 : share >= .4 ? 1 : 0, was = L; if (s === 3 && L < MAX) L++; else if (!s && L > 1) L--;
      const got = H.finish(id, L, s), words = [['Good try', 'Let’s take it a little easier.'], ['Nice work', 'Every round makes you better.'], ['Well done', 'You are getting good at this.'], ['Brilliant', 'You got almost everything.']][s], rec = H.score(id, [{ id: H.me.id, s: pts }]), my = rec.people[0] || { was: 0 }, top_ = my.top && my.had, news = !pts ? '' : top_ ? 'New family high score!' : my.best && my.was ? 'Your best score yet!' : '', hold = rec.holder;
      set(`${fld}<div class="gbd gin" style="gap:1.5rem"><div class="str">${[1, 2, 3].map(i => toy('star', i > s ? 'no' : '').replace('style="', `style="animation-delay:${i * .18}s;`)).join('')}</div><h1>${words[0]}</h1><div class="tot"><span data-n>0</span> <span style="font-size:.42em;letter-spacing:0">points</span></div>${news ? `<div class="rec">${ic('star', 1)}${news}</div>` : pts && !my.had ? '<h3 style="font-size:1.25rem">The first score on the board. Can anyone beat it?</h3>' : pts && hold?.s ? `<h3 style="font-size:1.25rem">${hold.id === H.me.id ? `Your best is ${hold.s}` : `${my.was ? `Your best is ${Math.max(my.was, pts)}. ` : ''}${esc(hold.n)} ${hold.n === 'Parents' ? 'hold' : 'holds'} the family record: ${hold.s}`}</h3>` : ''}<p style="font-size:1.4rem">${line}. ${L > was ? `Level ${L} is open: ${skill(id, L)}.` : words[1]}</p>${got ? `<h3 style="font-size:1.25rem">${got}</h3>` : ''}<div class="rw_">${bt('go', 'Play again', 'go', 'data-f')}${bt('out', 'Finish')}</div></div>`, { go: play, out: H.exit });
      playing = 0; leave = null; hushTune(); snd(news ? 'record' : s ? 'win' : 'end'); if (s > 1 || news) cheer(news ? 14 : 8); let k = 0; const up = () => { k = Math.min(pts, k + Math.max(1, pts / 18)); put('[data-n]', String(Math.round(k))); if (k < pts) wait(45, up); }; up();
      wait(1500, () => say([words[0] + '.', news, L > was ? 'You reached a new level!' : '']));
    }

    /* ---------- Question games: Count On, Tell the Time, What Comes Next, Big World ---------- */
    const CHEER = LES.SAY.yes;
    /* One question. q: h title, say, see picture, o choices, a answer, show, wide, k layout, did what to say after, f a fact to show, at, n, res, next */
    function quiz_(q) {
      let miss = 0; const base = { big: '', grd: '', pc: '' }[q.k] === undefined, o = young && base && !q.wide && q.o.length > 3 ? mix([q.a, ...some(q.o.filter(x => x !== q.a), 2)]) : q.o, F = q.f || (q.wide && typeof q.did === 'string' ? q.did : '');
      set(`${fld}${top(dots(q.n, q.at, q.res), ear())}<div class="gbd gin">${q.see || ''}${q.h ? `<h2>${esc(q.h)}</h2>` : ''}<div class="an ${q.wide || !q.show && o.length > 3 && o.some(x => String(x).length > 11) ? 'two' : ''} ${q.k || ''}">${o.map((x, j) => `<button class="o ${q.k === 'pc' ? 'pc' : ''}" data-g="ans|${j}" ${j ? '' : 'data-f'} ${q.show ? `aria-label="Choice ${j + 1}"` : ''}>${q.show ? q.show(x) : esc(x)}</button>`).join('')}</div><div class="fx" role="status"></div></div>${guide()}`, {
        again() { hear(q.say || q.h || 'What is the answer?'); },
        ans(j, b) {
          const good = o[j] === q.a;
          if (!good) { miss++; b.classList.add('n'); b.disabled = true; snd('no'); if (miss < 2 && o.length > 2) { const w = q.no || 'Not that one. Try again.'; put('.fx', w); say(w); all('.o:not([disabled])')[0]?.focus(); return; } streak = 0; }
          else { b.classList.add('y'); snd('yes'); award(miss ? 4 : 10, !miss); if (!miss) cheer(5); }
          busy = 1; q.res[q.at] = good && !miss; if (!good) { const y = all('.o')[o.indexOf(q.a)]; y.classList.add('y'); y.focus(); }
          const word = good ? q.good || pick(CHEER) : 'Now you know.'; put('.fx', esc(F || word)); const on_ = H.set().say, v = F || q.did || word;
          run(async () => { await sleep(260); await talk(v, on_ ? 500 : F ? 1000 + F.length * 48 : good ? 650 : 1600); await sleep(on_ ? 350 : 50); q.next(); });
        }
      }); say(q.say || q.h);
    }
    function ask() {
      const N = young ? 5 : 8, qs = { clock: times, next: patterns, world: facts, odd: odds }[id](N), res = []; let i = 0;
      const go = () => { const q = qs[i]; quiz_({ ...q, h: q.q, see: q.see || '', say: q.say || q.q, at: i, n: N, res, next() { if (++i < N) go(); else { const r = res.filter(Boolean).length; finish(r, N, `${r} of ${N} right first time`); } } }); }; go();
    }

    /* ---------- What the lessons in app/lessons.js use ---------- */
    const kit = () => {
      let ans = null; const lit = i => { const e = all('.eqn i')[i]; if (!e) return; e.classList.add('on'); if (i === 4 && e.classList.contains('q') && ans !== null) e.textContent = ans; }, fill = v => { const e = $('.eqn .q'); if (e) e.textContent = v; };
      const page = (h, a) => set(`${fld}${h}${guide()}`, a, '[data-f]'), focus = g => all('[data-g]').find(b => b.dataset.g === g)?.focus();
      const c = { H, L, U, young, age: H.age, rnd, pick, mix, between, choices, near, some, range, toy, fx, talk, hear, say, hush, sleep, run, lit, fill, bt, ic, ear, top, dots, page, focus, $, all, cheer, finish, award, quiz: quiz_, arrows: f => { arrows = f; }, lock: () => { busy = 1; }, free: () => { busy = 0; }, live: p => p === undefined ? page_ : on && p === page_, leave: f => { leave = f || start; }, after_: wait, tune, put, esc, note: m => put('.fx', esc(m)), length: t => BOX.map?.get(norm(t))?.[3] || 0 };
      /* An empty stage with a sum under it. */
      c.scene = (title, sum, buttons, a, x = {}) => { page(`${top(x.mid || '', x.right || '')}<div class="les"><h2 ${title ? '' : 'data-cap'}>${title || ''}</h2>${x.flat ? '' : '<div class="stg"></div>'}${sum ? LES.eqn(...sum) : ''}<div class="fx" role="status"></div><div class="an ${x.k || ''}" style="align-items:center;min-height:3.6rem">${buttons}</div></div>`, a); return x.flat ? null : LES.stage(c, $('.stg')); };
      /* Watch, do, answer. The demonstration comes first the first time a level is played, and again whenever a question goes wrong twice or the child asks. */
      c.lesson = l => {
        const N = young ? 5 : 8, res = [], seen = H.keep('saw') || [], fresh = again_ || !seen.includes(id + L); again_ = 0; let i = 0; const used = new Set, Q = () => { let q; for (let t = 0; t < 40; t++) { q = l.Q(); if (!used.has(q.k)) break; } used.add(q.k); return q; };
        const demo = (q, then) => { ans = q.ans; let over = 0; const go = () => { if (!over) { over = 1; hush(); then(); } }, S = c.scene('', l.sum(q), bt('skip', 'Skip'), { skip: go }); run(async () => { await talk('Watch this.', 500, 1); await l.watch(S, q); fill(q.ans); await sleep(1100); go(); }); };
        const doIt = n => { if (!l.hands || !n) return go(); l.hands(() => { award(5, 0); doIt(n - 1); }); }, begin = () => { H.keep('saw', [...new Set([...(H.keep('saw') || []), id + L])]); doIt(fresh ? 2 : young ? 1 : 0); };
        const frac = x => String(x).includes('/') ? `<span class="frc"><b>${x.split('/')[0]}</b><span>${x.split('/')[1]}</span></span>` : esc(x);
        const go = (q = Q(), helped = 0) => {
          let miss = 0; ans = null; const flat = l.small(q), o = helped ? q.o : q.o = young && q.o.length > 3 ? mix([q.ans, ...some(q.o.filter(x => x !== q.ans), 2)]) : q.o, title = L < 3 || L > 10 ? q.say : L === 3 ? 'How many altogether?' : L === 4 ? 'How many are left?' : 'What is the answer?';
          const S = c.scene(title, l.sum(q), o.map((x, j) => `<button class="o" data-g="ans|${j}" ${j ? '' : 'data-f'}>${frac(x)}</button>`).join(''), {
            again() { hear(q.say); }, hint() { demo(q, () => go(q, 1)); },
            ans(j, b) {
              if (o[j] !== q.ans) { miss++; streak = 0; b.classList.add('n'); b.disabled = true; snd('no'); if (miss < 2 && o.length > 2) { put('.fx', 'Nearly. Have another look.'); say('Nearly. Have another look.'); all('.o:not([disabled])')[0]?.focus(); return; } busy = 1; res[i] = false; put('.fx', 'Good try. Let me show you.'); run(async () => { await talk('Good try. Let me show you.', 900); if (q.d) demo(q, next); else { fill(q.ans); await sleep(1200); next(); } }); return; }
              b.classList.add('y'); snd('yes'); busy = 1; res[i] = !miss; award(helped ? 5 : miss ? 4 : 10, !miss && !helped); if (!miss) cheer(6); all('.eqn i').forEach(e => e.classList.add('on')); fill(q.ans); const w = pick(CHEER); put('.fx', w); run(async () => { await sleep(240); await talk(l.did(q) || w, 700); await sleep(300); next(); });
            }
          }, { mid: dots(N, i, res), right: ear() + (l.canWatch(q) ? bt('hint', ic('eye') + 'Show me') : ''), flat, k: 'ans_' }); all('.eqn i').forEach(e => e.classList.add('on')); if (flat && $('.eqn')) $('.eqn').style.fontSize = U('8rem'); if (!flat) l.see(S, q); say(q.say);
        }, next = () => { if (++i < N) go(); else { const r = res.filter(Boolean).length; finish(r, N, `${r} of ${N} right first time`); } };
        const first = Q(); fresh && l.canWatch(first) ? demo(first, begin) : begin();
      };
      return c;
    };
    const uniq = (n, make) => { const seen = new Set, l = []; for (let i = 0; i < n * 30 && l.length < n; i++) { const q = make(l.length, i > n * 15); const k = q.k ?? q.q + (q.see || ''); if (seen.has(k) && i < n * 25) continue; seen.add(k); l.push(q); } return l; };
    const many = (n, t, c) => `<div class="many">${range(n).map(() => toy(t, c)).join('')}</div>`;
    /* Clocks */
    const clock = (h, m) => { const tick = range(60).map(i => `<path d="M100 ${i % 5 ? 11 : 9}V${i % 5 ? 14 : 19}" stroke="#23303c" stroke-width="${i % 5 ? 1 : 3}" stroke-linecap="round" transform="rotate(${i * 6} 100 100)"/>`).join(''), no = range(12).map(i => { const a = (i + 1) * Math.PI / 6; return `<text x="${100 + Math.sin(a) * 68}" y="${100 - Math.cos(a) * 68 + 6.500}" text-anchor="middle" font-family="Outfit" font-weight="600" font-size="18" fill="#23303c">${i + 1}</text>`; }).join(''); return `<svg class="clk" viewBox="0 0 200 200" role="img" aria-label="A clock"><circle cx="100" cy="100" r="98" fill="#1f7f8c"/><circle cx="100" cy="100" r="92" fill="#fffaf0"/>${tick}${no}<path d="M100 104V58" stroke="#23303c" stroke-width="8" stroke-linecap="round" transform="rotate(${(h % 12) * 30 + m / 2} 100 100)"/><path d="M100 106V32" stroke="#e2452f" stroke-width="5" stroke-linecap="round" transform="rotate(${m * 6} 100 100)"/><circle cx="100" cy="100" r="6" fill="#e2452f"/></svg>`; };
    const NUM = ['', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve'], hr = h => (h + 11) % 12 + 1;
    const told = (h, m) => m === 0 ? `${hr(h)} o’clock` : m === 30 ? `Half past ${NUM[hr(h)]}` : m === 15 ? `Quarter past ${NUM[hr(h)]}` : m === 45 ? `Quarter to ${NUM[hr(h + 1)]}` : `${hr(h)}:${String(m).padStart(2, '0')}`, digi = (h, m) => `${hr(h)}:${String(m).padStart(2, '0')}`;
    const times = N => uniq(N, i => {
      const h = between(1, 12), m = L === 1 ? 0 : L === 2 ? (i % 2 ? 0 : 30) : L === 3 ? pick([0, 15, 30, 45]) : 5 * between(0, 11), T = L < 4 ? told : digi;
      if (L < 5) { const a = T(h, m); return { q: 'What time is it?', k: a, a, o: choices(a, L === 1 ? range(12).map(x => T(x + 1, 0)) : L < 4 ? [T(h + 1, m), T(h - 1 + 12, m), T(h, (m + 30) % 60), T(h, L === 2 ? 0 : (m + 15) % 60), T(m / 5 || 12, h * 5 % 60 - h * 5 % 15)] : [digi(h + 1, m), digi(h, (m + 30) % 60), digi(h, (m + 5) % 60), digi(m / 5 || 12, h * 5 % 60)], L === 1 ? 3 : 4), see: clock(h, m), did: `${m % 15 ? `${NUM[hr(h)]} ${m === 5 ? 'oh five' : m}` : told(h, m)}.` }; }
      const add = pick([10, 15, 20, 25, 35, 45, 50, 70]), t = h * 60 + m + add, a = digi(t / 60 | 0, t % 60); return { q: `What time will it be in ${add} minutes?`, k: a + add, a, o: choices(a, [10, -10, 60, -60, 5].map(d => { const u = t + d + 720; return digi(u / 60 | 0, u % 60); }), 4), see: clock(h, m) };
    });
    /* Patterns */
    const patterns = N => uniq(N, i => {
      if (L < 3) { const [a, b, c] = some(TOYS, 3), P = L === 1 ? pick(['ab', 'aab']) : pick(['abc', 'abb', 'aabb', 'abac', 'abcb']), full = P.repeat(4), n = Math.min(7, P.length * 2 + (L === 1 ? 1 : between(0, P.length - 1))), M = { a, b, c }, ans = M[full[n]], used = [...new Set([...P])].map(x => M[x]); return { q: 'Which one comes next?', k: P + a + b, a: ans, o: choices(ans, [...used, ...some(TOYS, 3)], L === 1 ? 3 : 4), show: x => toy(x), see: `<div class="sq">${[...full.slice(0, n)].map(x => toy(M[x], 'm')).join('')}<span class="qm">?</span></div>` }; }
      let s, why; const a = between(1, 9), d = between(2, 9);
      if (L === 3) { if (rnd(3)) { s = range(6).map(j => a + j * d); why = `It goes up by ${d} each time.`; } else { const b = a + 6 * d; s = range(6).map(j => b - j * d); why = `It goes down by ${d} each time.`; } }
      else if (L === 4) { const k = i % 3; if (k === 0) { s = range(6).map(j => (a % 4 + 1) * 2 ** j); why = 'It doubles each time.'; } else if (k === 1) { s = [a]; for (let j = 1; j < 6; j++) s.push(s[j - 1] + j); why = 'It goes up by one more each time.'; } else { const e = between(1, d - 1) || 1; s = [a + 5]; for (let j = 1; j < 6; j++) s.push(s[j - 1] + (j % 2 ? d + 1 : -e)); why = `Up ${d + 1}, then down ${e}.`; } }
      else { const k = i % 4; if (k === 0) { const o = between(1, 6); s = range(6).map(j => (j + o) ** 2); why = 'These are square numbers.'; } else if (k === 1) { s = [between(1, 4), between(2, 6)]; while (s.length < 6) s.push(s.at(-1) + s.at(-2)); why = 'Each number is the two before it, added together.'; } else if (k === 2) { const m = pick([2, 3]), p = between(1, 3); s = [between(1, 4)]; while (s.length < 5) s.push(s.at(-1) * m + p); why = `Times ${m}, then add ${p}.`; } else { const o = between(0, 4); s = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37].slice(o, o + 6); why = 'These are prime numbers.'; } }
      const ans = s.pop(), g = Math.abs(ans - s.at(-1)) || 1; return { q: 'Which number comes next?', k: s.join(), a: ans, f: why, o: choices(ans, [ans + 1, ans - 1, ans + g, ans + 2, s.at(-1) + 1, ans + 10].filter(x => x >= 0 && x !== s.at(-1)), 4), say: [...s, 'Which number comes next?'], see: `<div class="sq">${s.map(x => `<span class="gnm">${x}</span>`).join('')}<span class="qm">?</span></div>` };
    });
    /* Questions about the world. Ones asked lately on this TV wait their turn. */
    const BANK = () => W.quiz.trim().split('\n').map((l, i) => { const [lv, q, a, ...x] = l.split('|'); return { i, lv: +lv, q, a, x: x.slice(0, 3), f: x[3] }; });
    const bank = (n, lv) => { const B = BANK(), old = H.seen(), lvs = [lv].flat(), own = B.filter(q => lvs.includes(q.lv)), fresh = own.filter(q => !old.includes(q.i)), l = [...mix(fresh), ...mix(own.filter(q => old.includes(q.i)))].slice(0, n); H.seen(l.map(q => q.i)); return l.map(q => ({ ...q, o: mix([q.a, ...q.x]), wide: 1 })); };
    const facts = N => bank(N, [1, [1, 2], 2, [2, 3], 3][L - 1]);

    /* ---------- Perfect Pairs ---------- */
    function pairs() {
      const [cols, rows] = [[3, 2], [4, 2], [4, 3], [5, 4], [6, 4]][L - 1], P = cols * rows / 2, cards = mix(some(TOYS, P).flatMap(t => [t, t])); let up = [], found = 0, tries = 0;
      set(`${fld}${top('', '<span class="pl" data-tries>0 tries</span>')}<div class="gbd"><div class="cds" style="grid-template-columns:repeat(${cols},auto);--w:${rows > 3 ? 8 : rows > 2 ? 10 : 13}rem">${cards.map((t, i) => `<button class="cd" data-g="flip|${i}" ${i ? '' : 'data-f'} aria-label="Card ${i + 1}"><span class="bk"></span><span class="ft">${toy(t)}</span></button>`).join('')}</div></div>`, {
        flip(i, b) {
          if (b.classList.contains('up')) return; b.classList.add('up'); up.push(b); snd('flip'); if (H.set().say && H.age < 8) say(cards[i] + '.'); if (up.length < 2) return; tries++; put('[data-tries]', tries + (tries === 1 ? ' try' : ' tries')); const [x, y] = up, same = cards[x.dataset.g.slice(5)] === cards[y.dataset.g.slice(5)]; up = []; busy = 1;
          timers.push(setTimeout(() => { if (!on) return; busy = 0; if (!same) { x.classList.remove('up'); y.classList.remove('up'); return; } snd('yes'); award(10, tries - found < 3 + found * 2); x.classList.add('ok'); y.classList.add('ok'); if (++found === P) { busy = 1; timers.push(setTimeout(() => { if (on) { const s = tries <= P * 1.7 ? 1 : tries <= P * 2.4 ? .7 : tries <= P * 4 ? .5 : .3; finish(s, 1, `All ${P} pairs in ${tries} tries`); } }, 700)); } }, same ? 260 : 1000));
        }
      });
    }

    /* ---------- Robot Path. Each step is one square; from level 4 there are fewer places than squares, so a step must be repeated. ---------- */
    const DIR = { u: [0, -1], d: [0, 1], l: [-1, 0], r: [1, 0] };
    const way = (w, h, wall, a, b) => { const seen = new Map([[a, '']]), q = [a]; for (const p of q) { if (p === b) return seen.get(p); for (const k in DIR) { const x = p % w + DIR[k][0], y = (p / w | 0) + DIR[k][1], n = y * w + x; if (x < 0 || y < 0 || x >= w || y >= h || wall.has(n) || seen.has(n)) continue; seen.set(n, seen.get(p) + k); q.push(n); } } };
    const legs = s => s.replace(/(.)\1*/g, 'x').length;
    const maze = () => { const [w, h, walls, min, turns] = [[4, 3, 1, 3, 1], [5, 4, 4, 5, 2], [6, 5, 8, 7, 3], [6, 5, 9, 8, 3], [7, 5, 12, 10, 4]][L - 1]; let best; for (let t = 0; t < 400; t++) { const c = mix(range(w * h)), a = c.pop(), b = c.pop(), wall = new Set(c.slice(0, walls)), s = way(w, h, wall, a, b); if (!s) continue; const m = { w, h, wall, a, b, s, ok: s.length >= min && legs(s) >= turns }; if (m.ok) return m; if (!best || s.length > best.s.length) best = m; } return best; };
    function robot() {
      const N = 3, res = []; let i = 0;
      const go = () => {
        const M = maze(), rep = L > 3, room = rep ? legs(M.s) + 1 : M.s.length + 2, z = M.w > 6 ? 5.6 : M.w > 5 ? 6.3 : 7.4; let prog = [], tried = 0;
        const move = (n, t) => { const b = $('.gr .bot'); b.dataset.p = n; b.style.transform = U(`translate(${n % M.w * (z + .4)}rem,${(n / M.w | 0) * (z + .4)}rem)`); if (t) $('.gr .bot').style.opacity = t; };
        const draw = now => put('.cmds', range(room).map(j => { const c = prog[j]; return `<i class="${c ? 'f' : ''} ${j === now ? 'now' : ''}">${c ? ic(c.d) + (c.n > 1 ? `<b>${c.n}</b>` : '') : ''}</i>`; }).join(''));
        const msg = t => put('.fx', t);
        set(`${fld}${top(dots(N, i, res))}<div class="gbd gin"><div class="rob"><div class="gr" style="grid-template-columns:repeat(${M.w},auto);--z:${z}rem">${range(M.w * M.h).map(n => `<i class="${M.wall.has(n) ? 'w' : ''}"></i>`).join('')}${toy('gem').replace('style="', `data-p="${M.b}" style="transform:translate(${M.b % M.w * (z + .4)}rem,${(M.b / M.w | 0) * (z + .4)}rem) scale(.72);`)}${toy('robot', 'bot')}</div><div style="display:grid;gap:1.5rem"><h2 style="font-size:1.9rem">Bring the robot to the gem</h2><div class="cmds"></div><div class="pad"><span></span>${bt('add|u', ic('u'), '', 'aria-label="Up"')}${bt('undo', ic('undo'), '', 'aria-label="Take back"')}${bt('add|l', ic('l'), '', 'aria-label="Left"')}${bt('add|d', ic('d'), '', 'aria-label="Down"')}${bt('add|r', ic('r'), '', 'aria-label="Right" data-f')}</div><div class="rw_">${bt('run', 'Go', 'go')}${rep ? '' : ''}</div><div class="fx" role="status" style="text-align:left;font-size:1.1rem">${rep ? 'The same arrow again adds to its number.' : 'Choose the steps, then Go.'}</div></div></div></div>`, {
          add(d) { const l = prog.at(-1); if (rep && l?.d === d && l.n < 9) l.n++; else if (prog.length < room) prog.push({ d, n: 1 }); else { snd('no'); msg('There is no more room. Take a step back.'); return; } draw(); },
          undo() { const l = prog.at(-1); if (l?.n > 1) l.n--; else prog.pop(); draw(); },
          run() {
            if (!prog.length) { msg('Choose some steps first.'); return; } busy = 1; let p = M.a; const steps = prog.flatMap((c, j) => range(c.n).map(() => [c.d, j])); let k = 0;
            const step = () => {
              if (!on) return; if (p === M.b) { snd('win'); draw(); res[i] = !tried; award(tried ? 8 : 20, !tried); cheer(8); msg('It made it!'); timers.push(setTimeout(() => { if (!on) return; if (++i < N) go(); else { const r = res.filter(Boolean).length; finish(r + (N - r) * .45, N, `${r} of ${N} right on the first run`); } }, 1300)); return; }
              const s = steps[k++]; if (!s) return stop('It stopped before the gem. Change the steps and try again.'); draw(s[1]); const x = p % M.w + DIR[s[0]][0], y = (p / M.w | 0) + DIR[s[0]][1], n = y * M.w + x;
              if (x < 0 || y < 0 || x >= M.w || y >= M.h) return stop('That would fall off the edge.'); if (M.wall.has(n)) return stop('Bump! There is a wall there.'); p = n; move(p); snd('tick'); timers.push(setTimeout(step, 380));
            }, stop = t => { tried++; snd('no'); msg(t); timers.push(setTimeout(() => { if (!on) return; busy = 0; move(M.a); draw(); }, 1100)); }; step();
          }
        }); move(M.a); draw(); if (!i) say('Bring the robot to the gem.');
      }; go();
    }

    /* ---------- Family games: who is playing ---------- */
    let team = null, guests = [];
    const lvName = ['', 'Easy', 'Medium', 'Hard'];
    function players(min, max, then, more = '', extra = {}) {
      playing = 0; leave = null; const P = [...H.people, ...guests]; team ??= H.team()?.filter(i => P.some(p => p.id === i)) ?? null; if (team && !team.length) team = null; team ??= P.slice(0, Math.min(max, Math.max(min, H.people.length))).map(p => p.id); team = team.filter(i => P.some(p => p.id === i)).slice(0, max); const again = () => { const a = document.activeElement?.dataset?.g; players(min, max, then, typeof more === 'function' ? more : more, extra); if (a) all('[data-g]').find(b => b.dataset.g === a)?.focus(); };
      const lev = id === 'quiz' || id === 'act' || id === 'five', n = team.length, crowd = P.length > 3;
      set(`<div class="cov" style="background-image:url(/img/play-${id}.jpg)"></div><div class="int ${crowd ? 'cwd' : ''}"><h1>${G.n}</h1><p>${G.d}.</p>${crowd ? '' : '<h3>Who is playing?</h3>'}<div class="who_">${P.map(p => `<button class="pp" data-g="who|${p.id}" aria-pressed="${team.includes(p.id)}">${face(p)}<span>${esc(p.n)}</span></button>`).join('')}${P.length < 8 ? `<button class="pp" data-g="guest"><span class="av gu">+</span><span>Guest</span></button>` : ''}</div>${lev && n ? `<div class="rw_">${P.filter(p => team.includes(p.id)).map(p => bt('lev|' + p.id, `${esc(p.n)}: ${lvName[p.lv]}`, 'sm')).join('')}</div>` : ''}${typeof more === 'function' ? more() : more}<div class="rw_">${bt('go', n < min ? `Choose ${min === max ? min : 'at least ' + min}` : 'Start', 'go', n < min ? 'disabled' : 'data-f')}${sounds()}</div></div>${hof()}`, {
        who(i) { if (team.includes(i)) team = team.filter(x => x !== i); else { if (team.length >= max) team.shift(); team.push(i); } again(); },
        guest() { const g = { id: 'g' + (guests.length + 1), n: 'Guest ' + (guests.length + 1), lv: 2 }; guests.push(g); if (team.length >= max) team.shift(); team.push(g.id); again(); },
        lev(i) { const p = P.find(p => p.id === i); p.lv = p.lv % 3 + 1; again(); }, go() { H.team(team.filter(i => !/^g\d/.test(i))); playing = 1; leave = () => players(min, max, then, more, extra); then(team.map(i => P.find(p => p.id === i))); }, ...toggles(again), ...Object.fromEntries(Object.entries(extra).map(([k, f]) => [k, x => { f(x); again(); }]))
      });
    }
    const board = (ps, sc, now) => `<div class="scs">${ps.map((p, i) => `<span class="${i === now ? 'on' : ''}">${face(p)}${sc[i]}</span>`).join('')}</div>`;
    function podium(ps, sc, unit = 'points') {
      const o = ps.map((p, i) => ({ p, s: sc[i] })).sort((a, b) => b.s - a.s), m = o[0].s, w = o.filter(x => x.s === m), t = !m ? 'What a round' : w.length > 1 ? 'A tie!' : `${esc(w[0].p.n)} ${wins(w[0].p)}!`; H.finish(id, 0, 0); hushTune(); const real = p => H.people.some(x => x.id === p.id), had = H.tops(id)[0]?.s || 0, R = H.score(id, ps.map((p, i) => ({ id: p.id, s: id === 'climb' || id === 'four' || !real(p) ? 0 : sc[i], w: ps.length > 1 && m && sc[i] === m ? 1 : 0 }))).people, hi = had && R.some((x, i) => x && x.top && sc[i] === m), wins_ = p => R[ps.indexOf(p)]?.wins || 0;
      set(`${fld}<div class="gbd gin"><h1>${t}</h1>${hi ? `<div class="rec">${ic('star', 1)}New family high score!</div>` : had ? `<h3>The family record is ${had}</h3>` : ''}<div class="pod">${o.map((x, i) => `<div class="${x.s === m && m ? 'w' : ''}" style="animation-delay:${.15 + i * .1}s">${face(x.p)}<span>${esc(x.p.n)}</span><b>${id === 'climb' ? '' : x.s}</b>${wins_(x.p) ? `<small style="font-weight:500;opacity:.8">${wins_(x.p)} ${wins_(x.p) === 1 ? 'win' : 'wins'} so far</small>` : ''}</div>`).join('')}</div><div class="rw_">${bt('go', 'Play again', 'go', 'data-f')}${bt('out', 'Finish')}</div></div>`, { go() { family(); }, out: H.exit }); playing = 0; leave = null; snd(hi ? 'record' : 'win'); if (m) cheer(12); wait(900, () => say([hi ? 'New family high score!' : !m ? '' : w.length > 1 ? 'It is a tie!' : 'We have a winner!']));
    }
    const turn = (p, line, then, label = 'Ready') => { set(`${fld}<div class="gbd gin"><div class="turn">${face(p)}</div><h1>${esc(p.n)}</h1><p style="font-size:1.5rem">${line}</p>${bt('go', label, 'go', 'data-f')}</div>`, { go: then }); wait(150, () => say(BOX.map?.has(norm(line)) ? line : 'Your turn.')); };

    /* ---------- Quiz Night: each question suits the player's age; a wrong answer passes it on for half the points ---------- */
    let rounds = 4;
    const quiz = () => players(2, 6, ps => {
      const packs = ps.map(p => bank(rounds, p.lv)), sc = ps.map(() => 0), N = ps.length * rounds; let i = 0; const asked = new Set;
      const next = () => { if (i >= N) return podium(ps, sc); const me = i % ps.length, q = packs[me].find(q => !asked.has(q.i)) || packs[me].shift(); if (!q) { i++; return next(); } asked.add(q.i); packs[me] = packs[me].filter(x => x !== q); turn(ps[me], `Question ${(i / ps.length | 0) + 1} of ${rounds}`, () => one(q, me, me)); };
      const one = (q, me, now) => {
        const steal = now !== me;
        set(`${fld}${top('', board(ps, sc, now))}<div class="gbd gin"><h3 style="font-size:1.3rem">${esc(ps[now].n)}${steal ? ', can you take it for 5?' : ', for 10 points'}</h3><h2>${esc(q.q)}</h2><div class="an two">${q.o.map((x, j) => `<button class="o ${q.out?.includes(x) ? 'n' : ''}" ${q.out?.includes(x) ? 'disabled style="animation:none"' : ''} data-g="ans|${j}">${esc(x)}</button>`).join('')}</div><div class="fx" role="status"></div></div>`, {
          ans(j, b) {
            const good = q.o[j] === q.a; busy = 1; b.classList.add(good ? 'y' : 'n'); snd(good ? 'yes' : 'no');
            if (good) sc[now] += steal ? 5 : 10; else if (!steal) { put('.fx', `Not quite. Over to ${esc(ps[(me + 1) % ps.length].n)}.`); q.out = [q.o[j]]; timers.push(setTimeout(() => { if (on) one(q, me, (me + 1) % ps.length); }, 1500)); return; }
            all('.o')[q.o.indexOf(q.a)].classList.add('y'); put('.scs', board(ps, sc, now).replace(/^<div class="scs">|<\/div>$/g, '')); put('.fx', esc(q.f)); say(q.f); busy = 0; acts = { go() { i++; next(); } }; $('.an').insertAdjacentHTML('afterend', bt('go', 'Next', 'go')); all('.o').forEach(o => o.tabIndex = -1); all('.o').forEach(o => delete o.dataset.g); $('[data-g=go]').focus();
          }
        }); say(q.q);
      }; next();
    }, () => `<div class="rw_"><h3>Questions each</h3>${[3, 4, 6].map(n => bt('rounds|' + n, n, '', `aria-pressed="${rounds === n}"`)).join('')}</div>`, { rounds(n) { rounds = +n; } });

    /* ---------- Act It Out ---------- */
    let how = 'Surprise', secs = 60;
    const act = () => players(3, 6, ps => {
      const sc = ps.map(() => 0), used = new Set, N = ps.length * 2; let i = 0;
      const next = () => {
        if (i >= N) return podium(ps, sc); const me = i % ps.length, p = ps[me], mode = how === 'Surprise' ? pick(['Act', 'Draw', 'Describe']) : how, L_ = W.act[p.lv].split('|'), w = pick(L_.filter(x => !used.has(x))) || pick(L_); used.add(w);
        const tell = { Act: 'Act it out. No words and no sounds.', Draw: 'Draw it on paper. No letters or numbers.', Describe: 'Describe it without saying any word on the card.' }[mode];
        turn(p, 'Everyone else, close your eyes. When they are closed, show the card.', () => {
          set(`${fld}<div class="gbd"><h3 style="font-size:1.3rem">Only ${esc(p.n)} may look</h3><div class="crd">${esc(w)}</div><p style="font-size:1.5rem">${tell}</p>${bt('go', 'Hide it and start', 'go', 'data-f')}</div>`, {
            go() {
              let t = secs; set(`${fld}${top('', board(ps, sc, me))}<div class="gbd"><h2>${mode === 'Act' ? 'Watch' : mode === 'Draw' ? 'Look at what' : 'Listen to'} ${esc(p.n)}${mode === 'Draw' ? ' draws' : ''}</h2><div class="tm">${t}</div><div class="bar"><i></i></div>${bt('got', 'Someone got it!', 'go', 'data-f')}</div>`, { got: () => end(1) });
              requestAnimationFrame(() => requestAnimationFrame(() => { const b = $('.bar i'); if (b) b.style.transform = `scaleX(${(t - 1) / secs})`; }));
              every = setInterval(() => { t--; put('.tm', t); const b = $('.bar i'); if (b) b.style.transform = `scaleX(${Math.max(0, t - 1) / secs})`; if (t <= 5 && t > 0) snd('tick'); if (t <= 0) end(0); }, 1000);
            }
          }, '[data-f]');
        }, 'Show the card');
        const end = ok => {
          snd(ok ? 'yes' : 'end'); const on_ = () => { i++; next(); };
          set(`${fld}<div class="gbd gin"><h3 style="font-size:1.3rem">It was</h3><div class="crd">${esc(w)}</div>${ok ? `<h2 style="font-size:1.8rem">Who guessed it?</h2><div class="who_">${ps.map((x, j) => j === me ? '' : `<button class="pp on" data-g="by|${j}">${face(x)}<span>${esc(x.n)}</span></button>`).join('')}</div>` : `<p style="font-size:1.4rem">Time is up. A hard one!</p>${bt('go', 'Next', 'go', 'data-f')}`}</div>`, { by(j) { sc[j]++; sc[me]++; on_(); }, go: on_ });
        };
      }; next();
    }, () => `<div class="rw_">${['Surprise', 'Act', 'Draw', 'Describe'].map(x => bt('how|' + x, x, '', `aria-pressed="${how === x}"`)).join('')}</div><div class="rw_">${[45, 60, 90].map(x => bt('secs|' + x, x + ' seconds', '', `aria-pressed="${secs === x}"`)).join('')}</div>`, { how(x) { how = x; }, secs(x) { secs = +x; } });

    /* ---------- Four in a Row ---------- */
    const LINES = (() => { const l = []; for (let r = 0; r < 6; r++) for (let c = 0; c < 7; c++) for (const [x, y] of [[1, 0], [0, 1], [1, 1], [1, -1]]) { const e = range(4).map(k => [c + x * k, r + y * k]); if (e.every(([a, b]) => a >= 0 && a < 7 && b >= 0 && b < 6)) l.push(e.map(([a, b]) => b * 7 + a)); } return l; })();
    const spot = (B, c) => { for (let r = 5; r >= 0; r--) if (!B[r * 7 + c]) return r * 7 + c; return -1; }, won = (B, w) => LINES.find(l => l.every(x => B[x] === w)), ORDER = [3, 2, 4, 1, 5, 0, 6];
    const worth = B => { let s = 0; for (const l of LINES) { let a = 0, b = 0; for (const x of l) if (B[x] === 1) a++; else if (B[x] === 2) b++; if (a && b) continue; s += [0, 1, 6, 30, 1e5][b] - [0, 1, 6, 30, 1e5][a]; } return s; };
    const think = (B, d, w, lo, hi) => { if (won(B, 3 - w)) return w === 2 ? -1e6 - d : 1e6 + d; if (!d) return worth(B); let any = 0; for (const c of ORDER) { const p = spot(B, c); if (p < 0) continue; any = 1; B[p] = w; const v = think(B, d - 1, 3 - w, lo, hi); B[p] = 0; if (w === 2) lo = Math.max(lo, v); else hi = Math.min(hi, v); if (lo >= hi) break; } return any ? (w === 2 ? lo : hi) : 0; };
    let smart = 2;
    const four = () => players(1, 2, ps => {
      const solo = ps.length < 2, V = [ps[0], ps[1] || { n: 'Vela', id: 'v' }], sc = [0, 0]; let first = 0;
      const game = () => {
        const B = Array(42).fill(0); let who = first, over = 0; first = 1 - first;
        set(`${fld}${top('', '<span data-sc></span>')}<div class="gbd" style="gap:1rem"><h2 data-t style="font-size:2rem"></h2><div class="fb">${range(7).map(c => `<button data-g="drop|${c}" ${c === 3 ? 'data-f' : ''} aria-label="Column ${c + 1}">${range(6).map(r => `<i data-i="${r * 7 + c}"></i>`).join('')}</button>`).join('')}</div><div class="rw_" data-e style="min-height:3.3rem"></div></div>`, { drop(c) { put_(+c); }, go: game, out: () => podium(V, sc) });
        const tell = t => { put('[data-t]', t ?? `${esc(V[who].n)}, ${who ? 'yellow' : 'red'}`); $('[data-sc]').innerHTML = board(V, sc, who); };
        const put_ = c => { if (over) return; const p = spot(B, c); if (p < 0) { snd('no'); return; } B[p] = who + 1; const e = $(`[data-i="${p}"]`); e.style.setProperty('--n', (p / 7 | 0) + 1); e.className = (who ? 'b' : 'a') + ' new'; snd('drop'); const w = won(B, who + 1);
          if (w || B.every(Boolean)) { over = 1; if (w) { sc[who]++; w.forEach(x => $(`[data-i="${x}"]`).classList.add('win')); } busy = 1; timers.push(setTimeout(() => { if (!on) return; busy = 0; tell(w ? `${esc(V[who].n)} ${wins(V[who])} this one!` : 'The board is full. A draw!'); snd(w && !(solo && who) ? 'win' : 'end'); put('[data-e]', bt('go', 'Another game', 'go') + bt('out', 'Finish')); $('[data-g=go]').focus(); }, 500)); return; }
          who = 1 - who; tell(); if (solo && who) bot(); };
        const bot = () => { busy = 1; timers.push(setTimeout(() => { if (!on) return; const d = [0, 1, 3, 5][smart]; let best = -Infinity, m = []; for (const c of ORDER) { const p = spot(B, c); if (p < 0) continue; B[p] = 2; const v = think(B, d - 1, 1, -Infinity, Infinity) + (smart < 2 ? rnd(40) : 0); B[p] = 0; if (v > best) { best = v; m = [c]; } else if (v === best) m.push(c); } busy = 0; put_(m[0]); }, 600)); };
        tell(); if (solo && who) bot();
      }; game();
    }, () => team.length < 2 ? `<div class="rw_"><h3>Vela plays</h3>${[1, 2, 3].map(x => bt('smart|' + x, ['', 'Gently', 'Well', 'To win'][x], '', `aria-pressed="${smart === x}"`)).join('')}</div>` : '', { smart(x) { smart = +x; } });

    /* ---------- Close Up ---------- */
    const close = () => players(1, 6, async ps => {
      set(`${fld}<div class="gbd"><h2>Hanging the pictures…</h2></div>`); const pool = await H.art(); if (!on) return; const load = src => new Promise(ok => { const m = new Image; m.onload = () => ok(1); m.onerror = () => ok(0); m.src = src; });
      const N = Math.max(6, ps.length * 2) - (Math.max(6, ps.length * 2) % ps.length), sc = ps.map(() => 0), deck = mix(pool); let i = 0;
      const next = async () => {
        if (i >= N) return podium(ps, sc); const me = i % ps.length; let four = []; while (four.length < 4 && deck.length) { const l = deck.splice(0, 4 - four.length), ok = await Promise.all(l.map(w => load(w.small))); if (!on) return; four.push(...l.filter((_, k) => ok[k])); }
        const w = four[0]; if (four.length < 4 || !await load(w.src)) { if (!on) return; set(`${fld}<div class="gbd gin"><h1>No pictures</h1><p style="font-size:1.4rem">The paintings come over the internet, and could not be reached. The other games work without it.</p>${bt('out', 'Back', 'go', 'data-f')}</div>`, { out: H.exit }); return; } if (!on) return;
        const o = mix(four), x = between(22, 78), y = between(22, 78); let pts = 5;
        set(`${fld}${top('', board(ps, sc, me))}<div class="gbd" style="gap:1.4rem"><h2 style="font-size:1.8rem">${ps.length > 1 ? esc(ps[me].n) + ', which' : 'Which'} painting is this from? <span data-p style="opacity:.8">5 points</span></h2><div class="crop"><img src="${esc(w.src)}" alt="A small piece of a painting" style="transform-origin:${x}% ${y}%;transform:scale(7)"></div><div class="ths">${o.map((a, j) => `<button class="th" data-g="ans|${j}" ${j ? '' : 'data-f'} aria-label="Painting ${j + 1}"><img src="${esc(a.small)}" alt=""></button>`).join('')}</div><div class="fx" role="status" style="font-size:1.15rem"></div></div>`, {
          ans(j, b) {
            clearInterval(every); const good = o[j] === w; if (!good && pts > 2 && all('.th.n').length < 1) { b.classList.add('n'); b.disabled = true; pts = Math.max(1, pts - 2); put('[data-p]', pts + ' points'); snd('no'); all('.th:not([disabled])')[0]?.focus(); zoom(); return; }
            snd(good ? 'yes' : 'no'); b.classList.add(good ? 'y' : 'n'); if (good) sc[me] += pts; all('.th')[o.indexOf(w)].classList.add('y'); $('.crop img').style.transform = 'none'; put('.fx', `<b>${esc(w.t)}</b>${w.by ? ', ' + esc(w.by) : ''}`); acts = { go() { i++; next(); } }; all('.th').forEach(t => delete t.dataset.g); $('.fx').insertAdjacentHTML('beforebegin', bt('go', 'Next', 'go')); $('[data-g=go]').focus();
          }
        });
        const zoom = () => { every = setInterval(() => { if (pts <= 1) { clearInterval(every); return; } pts--; put('[data-p]', pts + (pts === 1 ? ' point' : ' points')); $('.crop img').style.transform = `scale(${[0, 1.8, 2.8, 4, 5.4, 7][pts]})`; }, 6000); }; zoom();
      }; next();
    });

    /* ---------- Table Talk ---------- */
    let kindOf = 'All';
    const table = () => {
      playing = 0; leave = null; const K = Object.keys(W.talk), again = () => { table(); $(`[data-g="kind|${kindOf}"]`)?.focus(); };
      set(`<div class="cov" style="background-image:url(/img/play-talk.jpg)"></div><div class="int"><h1>Table Talk</h1><p>One question at a time. Everyone answers, nobody has to be quick, and there is no wrong answer.</p><div class="rw_">${['All', ...K].map(k => bt('kind|' + k, k, '', `aria-pressed="${k === kindOf}"`)).join('')}</div><div class="rw_">${bt('go', 'Start', 'go', 'data-f')}${sounds()}</div></div>`, {
        kind(k) { kindOf = k; again(); }, ...toggles(table), go() {
          playing = 1; leave = table; const deck = mix((kindOf === 'All' ? K : [kindOf]).flatMap(k => W.talk[k].split('|'))), P = mix(H.people); let i = 0;
          const one = () => { if (i >= deck.length) { table(); return; } const p = P.length > 1 ? P[i % P.length] : 0; set(`${fld}${top()}<div class="gbd"><div class="crd" style="padding:4rem 4.4rem">${esc(deck[i])}</div>${p ? `<p style="font-size:1.4rem">${esc(p.n)} goes first</p>` : ''}<div class="rw_">${bt('go', 'Next question', 'go', 'data-f')}${ear()}${bt('out', 'Finish')}</div></div>`, { go() { i++; one(); }, again() { say(deck[i], 1); }, out() { H.finish(id, 0, 0); H.exit(); } }); say(deck[i]); }; one();
        }
      });
    };
    /* ---------- Odd One Out ---------- */
    const KIN = { animals: ['bee', 'fish', 'duck', 'snail'], 'things to ride in': ['car', 'bus', 'boat', 'rocket'], 'things to eat': ['egg', 'cake', 'apple', 'mushroom'] };
    const odds = N => uniq(N, i => {
      const q = 'Which one does not belong?', ks = Object.keys(KIN);
      if (L === 1) { const [a, b] = some(TOYS, 2); return { q, k: a + b, a: b, o: mix([a, a + ' ', a + '  ', b]), show: x => toy(x.trim()) }; }
      if (L === 2) { const [a, b] = some(ks, 2), x = pick(KIN[b]); return { q, k: a + x, a: x, o: mix([...some(KIN[a], 3), x]), show: x => toy(x), f: `The others are ${a}.` }; }
      if (L === 3 || L === 4 && i % 2) { const [a, b] = some(W.kinds.split('\n'), 2).map(l => l.split('|')), x = pick(b.slice(1)); return { q, k: a[0] + x, a: x, o: mix([...some(a.slice(1), 3), x]), wide: 1, f: `The others are ${a[0]}.` }; }
      const n = pick(L === 4 ? [2, 3, 5, 10] : [6, 7, 8, 9]), k = rnd(L === 4 ? 1 : 3), T = [[`in the ${n} times table`, x => x % n === 0], ['square numbers', x => Number.isInteger(Math.sqrt(x))], ['prime numbers', x => x > 1 && !range(x).slice(2).some(d => x % d === 0)]][k], top_ = k ? 90 : n * 12, all_ = range(top_).slice(2), yes = some(all_.filter(T[1]), 3), no = pick(all_.filter(x => !T[1](x)));
      return { q, k: yes.join() + no, a: no, o: mix([...yes, no]), f: `The others are ${T[0]}.` };
    });

    /* ---------- Play It Back: a tune on four pads, played with the arrows themselves ---------- */
    const TUNE = { u: [659, '#ffd25e'], l: [392, '#ff7d6b'], r: [523, '#6fd3ff'], d: [330, '#83e08f'] };
    function echo() {
      const N = 5, len = [2, 2, 3, 4, 5][L - 1], gap = [620, 520, 440, 370, 300][L - 1], res = [], seq = []; let i = 0, miss = 0;
      while (seq.length < len) seq.push(pick('ulrd'));
      set(`${fld}${top('<span data-d></span>')}<div class="gbd"><h2 data-t></h2><div class="pds">${'ulrd'.split('').map(k => `<button class="pdx p${k}" style="--p:${TUNE[k][1]}" data-g="hit|${k}" ${k === 'u' ? 'data-f' : ''} aria-label="${{ u: 'Up', l: 'Left', r: 'Right', d: 'Down' }[k]}">${ic(k)}</button>`).join('')}</div><div class="fx" role="status"></div></div>`, { hit(k) { hit(k); } });
      const lit = (k, ms = 260) => { const b = $('.p' + k); if (!b) return; if (H.set().snd) note(TUNE[k][0], 0, .34, .09); b.classList.add('lit'); timers.push(setTimeout(() => b.classList.remove('lit'), ms)); };
      let at = 0;
      const show = () => { arrows = null; busy = 1; at = 0; put('[data-d]', dots(N, i, res)); put('[data-t]', 'Watch and listen'); if (!i && !miss) say('Watch and listen.'); $('.pds').dataset.seq = ''; seq.forEach((k, j) => timers.push(setTimeout(() => { if (on) lit(k, gap * .7); }, 700 + j * gap)));
        timers.push(setTimeout(() => { if (!on) return; busy = 0; put('[data-t]', 'Your turn'); $('.pds').dataset.seq = seq.join(''); arrows = hit; }, 800 + seq.length * gap)); };
      const hit = k => {
        if (busy) return; if (k !== seq[at]) { busy = 1; arrows = null; snd('no'); if (miss++) { while (res.length < N) res.push(0); timers.push(setTimeout(end, 900)); put('.fx', 'So close!'); return; } put('.fx', 'Not quite. Listen once more.'); timers.push(setTimeout(show, 1000)); return; }
        lit(k); $('.pds').dataset.seq = seq.slice(++at).join(''); if (at < seq.length) return; busy = 1; arrows = null; res[i++] = 1; award(10 + seq.length); put('.fx', pick(CHEER)); if (i >= N) { timers.push(setTimeout(end, 800)); return; } seq.push(pick('ulrd')); timers.push(setTimeout(() => { if (on) { put('.fx', ''); show(); } }, 900));
      };
      const end = () => { if (!on) return; const r = res.filter(Boolean).length; finish(r / N * (miss ? .84 : 1), 1, `You remembered ${r ? seq.length - (r < N ? 1 : 0) : 0} notes in a row`); }; show();
    }

    /* ---------- Corner Shop: pay with coins ---------- */
    const coin = v => `<span class="coin c${v}">${v}</span>`;
    function shop() {
      const N = 6, res = [], KIT = [[1, 2], [1, 2, 5], [1, 2, 5, 10], [1, 2, 5, 10, 20], [1, 2, 5, 10, 20]][L - 1], hi = [5, 10, 20, 24, 30][L - 1]; let i = 0;
      const go = () => {
        const two = L === 4, back = L === 5, t = some(TOYS, 2), a = between(back ? 8 : 2, hi), b = two ? between(3, 20) : 0, note_ = back ? (a < 20 && rnd(2) ? 20 : 50) : 0, need = back ? note_ - a : a + b; let tray = [], miss = 0;
        const q = back ? `It costs ${a}. You get ${note_}. Give the change.` : two ? 'Pay for both.' : `It costs ${a}. Pay with coins.`, aloud = back ? [`It costs ${a}.`, `You get ${note_}.`, 'Give the change.'] : two ? 'Pay for both.' : [`It costs ${a}.`, 'Pay with coins.'];
        const draw = () => { const n = tray.reduce((x, y) => x + y, 0); put('.try', tray.map(coin).join('') || '<span style="opacity:.6">Your coins land here</span>'); put('[data-n]', L < 4 && n ? String(n) : ''); };
        set(`${fld}${top(dots(N, i, res), ear())}<div class="gbd gin"><div class="shp" data-need="${need}"><div>${toy(t[0], 'l')}<b class="prc">${a}</b></div>${two ? `<div>${toy(t[1], 'l')}<b class="prc">${b}</b></div>` : ''}</div><h2>${q}</h2><div class="try"></div><div class="an" style="align-items:center">${KIT.map((v, j) => `<button class="cnb" data-g="add|${v}" ${j ? '' : 'data-f'} aria-label="${v}">${coin(v)}</button>`).join('')}${bt('undo', ic('undo'), 'rd', 'aria-label="Take one back"')}${bt('pay', 'Pay <span data-n></span>', 'go')}</div><div class="fx" role="status"></div></div>`, {
          again() { hear(aloud); }, add(v) { if (tray.length < 14) { tray.push(+v); snd('coin'); } draw(); const n = tray.reduce((x, y) => x + y, 0); if (L < 4) say(String(n)); }, undo() { tray.pop(); draw(); },
          pay() { const n = tray.reduce((x, y) => x + y, 0); if (!n) { put('.fx', 'Choose some coins first.'); return; } if (n !== need) { miss++; snd('no'); put('.fx', miss > 1 ? `That makes ${n}. It should be ${need}.` : n > need ? `That makes ${n}. Too much.` : `That makes ${n}. Not enough yet.`); return; } snd('coin'); snd('yes'); busy = 1; res[i] = !miss; award(miss ? 4 : 10, !miss); if (!miss) cheer(6); put('.fx', pick(CHEER)); timers.push(setTimeout(() => { if (!on) return; if (++i < N) go(); else { const r = res.filter(Boolean).length; finish(r, N, `${r} of ${N} paid right first time`); } }, 1100)); }
        }); draw(); say(aloud);
      }; go();
    }

    /* ---------- Paint Box: colours and stickers on a grid. The last picture is kept on this TV for each person. ---------- */
    const INK = ['#ffffff', '#23262e', '#e8412f', '#ff8a2b', '#ffd23c', '#49b356', '#2f9fd0', '#3f55c8', '#9a55c9', '#f58ab5', '#9b6238', '#f3cfa6'], STICK = ['sun', 'flower', 'tree', 'house', 'heart', 'star', 'fish', 'duck'];
    function paint() {
      const C = 16, R = 9; let px = H.keep('paint') || [], pen = '#e8412f'; if (px.length !== C * R) px = Array(C * R).fill(0);
      const cell = v => !v ? '' : v[0] === '#' ? '' : toy(v), look = (b, v) => { b.style.background = v && v[0] === '#' ? v : ''; b.innerHTML = cell(v); };
      set(`${fld}<div class="gbd pnt"><div class="pal">${INK.map(c => `<button class="ink" data-g="pen|${c}" style="background:${c}" aria-pressed="${c === pen}" aria-label="Colour"></button>`).join('')}${STICK.map(t => `<button class="ink stk" data-g="pen|${t}" aria-label="${t} sticker">${toy(t)}</button>`).join('')}</div><div class="pge">${px.map((v, i) => `<button data-g="dab|${i}" ${i === 72 ? 'data-f' : ''} aria-label="Square ${i + 1}"></button>`).join('')}</div><div class="pal one">${bt('rub', 'Rubber', '', 'aria-pressed="false"')}${bt('clear', 'New page')}${bt('out', 'Finish', 'go')}</div></div>`, {
        pen(c, b) { pen = c; all('.ink,[data-g=rub]').forEach(x => x.setAttribute('aria-pressed', x === b)); }, rub(_, b) { this.pen(0, b); },
        dab(i, b) { px[i] = px[i] === pen ? 0 : pen; look(b, px[i]); H.keep('paint', px); }, clear() { snd('whoosh'); px.fill(0); all('.pge button').forEach(b => look(b, 0)); H.keep('paint', px); }, out() { H.finish(id, 0, 0); H.exit(); }
      }); all('.pge button').forEach((b, i) => look(b, px[i]));
    }

    /* ---------- Slides and Ladders ---------- */
    const climb = () => players(1, 6, ps0 => {
      const ps = ps0.length > 1 ? ps0 : [...ps0, { n: 'Vela', id: 'v' }], solo = ps0.length < 2, C = 8, R = 5, E = C * R, Z = 5.6, at = ps.map(() => 0), xy = n => { const r = (n - 1) / C | 0, c = (n - 1) % C; return [r % 2 ? C - 1 - c : c, R - 1 - r]; }, mid = n => xy(n).map(v => (v + .5) * 10), segs = [], turn3 = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]), cross = ([a, b], [c, d]) => turn3(a, b, c) * turn3(a, b, d) < 0 && turn3(c, d, a) * turn3(c, d, b) < 0, apart = ([a, b], [c, d]) => range(6).every(i => range(6).every(j => Math.hypot(a[0] + (b[0] - a[0]) * i / 5 - c[0] - (d[0] - c[0]) * j / 5, a[1] + (b[1] - a[1]) * i / 5 - c[1] - (d[1] - c[1]) * j / 5) > 6));
      const jumps = {}; for (const up of [1, 0, 1, 0, 1, 0, 1]) for (let t = 0; t < 200; t++) { const lo = between(2, E - C - 1), hi = lo + between(C - 2, C * 2 + 2), used = Object.entries(jumps).flat().map(Number); if (hi >= E || xy(lo)[1] === xy(hi)[1] || used.includes(lo) || used.includes(hi) || Math.abs(xy(lo)[0] - xy(hi)[0]) > 2) continue; const sg = [mid(lo), mid(hi)]; if (segs.some(x => cross(sg, x) || !apart(sg, x))) continue; segs.push(sg); jumps[up ? lo : hi] = up ? hi : lo; break; }
      const lad = Object.entries(jumps).map(([a, b]) => { const [x, y] = mid(+a), [u, v] = mid(b), d = Math.hypot(u - x, v - y), nx = -(v - y) / d * 1.5, ny = (u - x) / d * 1.5; if (b > a) return `<g stroke="#ffd98a" stroke-width=".8" stroke-linecap="round"><path d="M${x + nx} ${y + ny}L${u + nx} ${v + ny}M${x - nx} ${y - ny}L${u - nx} ${v - ny}"/>${range(d / 3 | 0).map(k => { const f = (k + .7) / (d / 3), p = x + (u - x) * f, q = y + (v - y) * f; return `<path d="M${p + nx} ${q + ny}L${p - nx} ${q - ny}"/>`; }).join('')}</g>`; const w = `M${x} ${y}Q${(x + u) / 2 + nx * 4} ${(y + v) / 2 + ny * 4} ${u} ${v}`; return `<path d="${w}" fill="none" stroke="#e2452f" stroke-width="4" stroke-linecap="round"/><path d="${w}" fill="none" stroke="#ff9a86" stroke-width="1.8" stroke-linecap="round"/>`; }).join('');
      const PIP = [[], [4], [0, 8], [0, 4, 8], [0, 2, 6, 8], [0, 2, 4, 6, 8], [0, 2, 3, 5, 6, 8]], die = n => `<span class="die">${range(9).map(k => `<i class="${PIP[n].includes(k) ? 'y' : ''}"></i>`).join('')}</span>`; let me = 0;
      set(`${fld}${top()}<div class="gbd"><div class="clb"><div class="brd" style="width:${C * Z}rem;height:${R * Z}rem">${range(E).map(k => { const [x, y] = xy(k + 1); return `<i class="${(x + y) % 2 ? 'k' : ''} ${k + 1 === E ? 'z' : ''}" style="left:${x * Z}rem;top:${y * Z}rem;width:${Z}rem;height:${Z}rem">${k + 1}</i>`; }).join('')}<svg viewBox="0 0 ${C * 10} ${R * 10}">${lad}</svg>${ps.map((p, j) => `<span class="tok" data-k="${j}">${face(p)}</span>`).join('')}</div><div class="sid"><h2 data-t></h2><div data-die>${die(6)}</div>${bt('roll', 'Roll', 'go', 'data-f')}<div class="fx" role="status"></div></div></div></div>`, { roll });
      const place = j => { const same = ps.map((_, k) => k).filter(k => at[k] === at[j]), t = $(`[data-k="${j}"]`); let [x, y] = at[j] ? xy(at[j]) : [-.72, R - 1]; const o = same.indexOf(j) * .16; t.style.transform = U(`translate(${(x + .16 + o) * Z}rem,${(y + .16 - o * .6) * Z}rem)`); };
      const whose = () => { put('[data-t]', `${esc(ps[me].n)}, roll`); ps.forEach((_, j) => $(`[data-k="${j}"]`).classList.toggle('on', j === me)); if (solo && me) { put('[data-t]', 'Vela rolls'); busy = 1; timers.push(setTimeout(() => { if (on) { busy = 0; roll(); } }, 900)); } };
      function roll() {
        busy = 1; const n = between(1, 6); let k = 0; put('.fx', ''); const spin = () => { if (!on) return; if (k++ < 7) { put('[data-die]', die(between(1, 6))); snd('tick'); timers.push(setTimeout(spin, 80)); return; } put('[data-die]', die(n)); let left = n; const step = () => { if (!on) return; if (left-- && at[me] < E) { at[me]++; place(me); snd('n' + (n - left - 1) % 10); timers.push(setTimeout(step, 270)); return; } const j = jumps[at[me]]; if (j) { put('.fx', j > at[me] ? 'Up the ladder!' : 'Down the slide!'); snd(j > at[me] ? 'up' : 'down'); say(j > at[me] ? 'Up the ladder!' : 'Down the slide!'); at[me] = j; place(me); }
          timers.push(setTimeout(() => { if (!on) return; if (at[me] >= E) return podium(ps, at); me = (me + 1) % ps.length; busy = 0; whose(); }, j ? 1000 : 450)); }; timers.push(setTimeout(step, 250)); }; spin();
      } ps.forEach((_, j) => place(j)); whose();
    });

    /* ---------- Freeze Dance: the music is made here, and stops when nobody expects it ---------- */
    const dance = () => players(2, 6, ps => {
      const sc = ps.map(() => 0), N = 8, moves = mix(W.dance.split('|')); let i = 0;
      const go = () => {
        if (i >= N) return podium(ps, sc); const beat = 60000 / between(108, 126) / 2;
        set(`${fld}${top(dots(N, i, []))}<div class="gbd"><div class="bop">${some(['robot', 'duck', 'snowman', 'star', 'flower', 'fish', 'bee', 'rocket'], 3).map((t, k) => toy(t, 'xl').replace('style="', `style="animation-duration:${beat * 4}ms;animation-delay:${-k * beat}ms;`)).join('')}</div><h1>${moves[i % moves.length]}</h1><p style="font-size:1.5rem">Freeze when the music stops</p></div>`);
        tuneNow = ''; song?.stop(); song = null; tune(pick(['tune-dance', 'tune-party', 'tune-funk']), .55, 1); say(moves[i % moves.length] + '.');
        timers.push(setTimeout(() => { if (!on) return; const p = ps.map((x, j) => `<button class="pp on" data-g="mv|${j}" aria-pressed="false">${face(x)}<span>${esc(x.n)}</span></button>`).join(''), out = new Set; set(`<div class="fld" style="background:linear-gradient(#bfe9ff,#4d9fd0)"></div><div class="gbd gin"><h1 style="font-size:8rem">Freeze!</h1><p style="font-size:1.5rem">Did anyone move? Choose them.</p><div class="who_">${p}</div>${bt('go', 'Everyone else stood still', 'go', 'data-f')}</div>`, { mv(j, b) { out.has(j) ? out.delete(j) : out.add(j); b.setAttribute('aria-pressed', out.has(j)); }, go() { ps.forEach((_, j) => { if (!out.has(String(j))) sc[j]++; }); i++; go(); } }); song?.stop(.02); song = null; tuneNow = ''; snd('end'); say('Freeze!'); }, between(6000, 17000)));
      }; go();
    });

    /* ---------- Know Me Best: one person answers in secret, the others guess ---------- */
    const know = () => players(2, 6, ps => {
      const sc = ps.map(() => 0), Q = mix(W.know.split('\n').map(l => l.split('|'))), N = ps.length * (ps.length > 4 ? 1 : 2); let i = 0;
      const four_ = (head, q, a) => { set(`${fld}<div class="gbd gin"><h3 style="font-size:1.4rem">${head}</h3><h2>${esc(q[0])}</h2><div class="an two">${q.slice(1).map((x, j) => `<button class="o" data-g="ans|${j}" ${j ? '' : 'data-f'}>${esc(x)}</button>`).join('')}</div></div>`, { ans: j => a(+j) }); };
      const next = () => {
        if (i >= N) return podium(ps, sc); const me = i % ps.length, q = Q[i % Q.length], others = ps.map((_, j) => j).filter(j => j !== me), g = [];
        turn(ps[me], 'Everyone else, close your eyes while the answer is chosen.', () => four_(`${esc(ps[me].n)}, choose your own answer`, q, ans => {
          const ask_ = k => { if (k < others.length) { const o = others[k]; four_(`${face(ps[o])}<br>${esc(ps[o].n)}, what did ${esc(ps[me].n)} choose?`, q, x => { g[k] = x; ask_(k + 1); }); return; }
            const ok = others.filter((_, k) => g[k] === ans); ok.forEach(o => sc[o]++); if (ok.length) sc[me]++; snd(ok.length ? 'win' : 'end'); set(`${fld}<div class="gbd gin"><h3 style="font-size:1.4rem">${esc(ps[me].n)} chose</h3><div class="crd">${esc(q[ans + 1])}</div><h2>${ok.length ? ok.map(o => esc(ps[o].n)).join(' and ') + ' knew it!' : 'Nobody guessed. Ask why!'}</h2>${bt('go', 'Next', 'go', 'data-f')}</div>`, { go() { i++; next(); } }); };
          set(`${fld}<div class="gbd gin"><h1>Eyes open!</h1><p style="font-size:1.5rem">The answer is hidden. Now everyone guesses.</p>${bt('go', 'Start guessing', 'go', 'data-f')}</div>`, { go: () => ask_(0) }); say('Eyes open! Now everyone guesses.');
        }), 'Eyes are closed');
      }; next();
    });

    /* ---------- Name Five ---------- */
    const five = () => players(2, 6, ps => {
      const sc = ps.map(() => 0), N = ps.length * 3, used = new Set; let i = 0;
      const next = () => {
        if (i >= N) return podium(ps, sc); const me = i % ps.length, p = ps[me], l = W.five[p.lv].split('|'), w = pick(l.filter(x => !used.has(x))) || pick(l), T = [0, 45, 35, 30][p.lv]; used.add(w);
        const count = () => { clearInterval(every); set(`${fld}<div class="gbd gin"><h2>How many did ${esc(p.n)} name?</h2><div class="an">${range(6).map(n => `<button class="o" data-g="n|${n}" ${n === 5 ? 'data-f' : ''}>${n}</button>`).join('')}</div></div>`, { n(x) { sc[me] += +x; snd(+x > 4 ? 'win' : 'yes'); i++; next(); } }); };
        turn(p, `Name five things in ${T} seconds. The others count.`, () => { let t = T; set(`${fld}${top('', board(ps, sc, me))}<div class="gbd"><div class="crd">Five ${esc(w)}</div><div class="tm">${t}</div><div class="bar"><i></i></div>${bt('done', 'Done', 'go', 'data-f')}</div>`, { done: count }); say('Five ' + w + '.'); every = setInterval(() => { t--; put('.tm', t); const b = $('.bar i'); if (b) b.style.transform = `scaleX(${Math.max(0, t) / T})`; if (t <= 5 && t > 0) snd('tick'); if (t <= 0) { snd('end'); count(); } }, 1000); });
      }; next();
    });

    /* ---------- Story Time: one story, told in turns ---------- */
    const story = () => players(1, 6, ps => {
      const N = Math.max(6, ps.length * 2), T = some(FIRST, N), first = pick(W.story.open.split('|')), links = mix(W.story.link.split('|')); let i = 0; const used = [];
      const go = () => {
        if (i >= N) { set(`${fld}<div class="gbd gin"><div class="many">${used.map(t => toy(t, 'm')).join('')}</div><h1>The end</h1><p style="font-size:1.5rem">What should this story be called?</p><div class="rw_">${bt('go', 'Another story', 'go', 'data-f')}${bt('out', 'Finish')}</div></div>`, { go: () => family(), out: H.exit }); H.finish(id, 0, 0); playing = 0; leave = null; snd('win'); say('What should this story be called?'); return; }
        const p = ps[i % ps.length], t = T[i], l = !i ? first : i === N - 1 ? 'And in the end…' : links[i % links.length]; used.push(t);
        set(`${fld}${top(dots(N, i, []))}<div class="gbd gin">${toy(t, 'xl')}<div class="crd">${esc(l)}</div><p style="font-size:1.5rem">${ps.length > 1 ? esc(p.n) + ', carry' : 'Carry'} on the story. It must have ${/^[aeiou]/.test(t) ? 'an' : 'a'} <b>${t}</b> in it.</p>${bt('go', i < N - 1 ? 'Pass it on' : 'The end', 'go', 'data-f')}</div>`, { go() { i++; go(); } }); say(l);
      }; go();
    });

    const family = () => ({ quiz, act, four, close, talk: table, climb, dance, know, five, story })[id]();

    let ended = null; const tale = () => BIBLE.open(kit(), id, { set, playing: n => { playing = n; }, leave: f => { leave = f; }, stop: f => { ended = f; } });
    G.g === 'learn' ? start() : G.g === 'bible' ? tale() : family();
    return {
      id, kind: G.g, playing: () => !!playing,
      /* Back: from a game to its first page, and from there out. */
      back() { if (!leave) return false; const f = leave; leave = null; hush(); hushTune(); f(); return true; },
      stop() { on = 0; ended?.(); quiet(); hush(); hushTune(); BOX.packs = {}; for (const k of [...BOX.bufs.keys()]) if (k[0] !== '#' || k.startsWith('#tune')) BOX.bufs.delete(k); root.removeEventListener('click', click); window.removeEventListener('keydown', keys, true); el.innerHTML = ''; }
    };
  }
  return { LIST, TALES, byId, SKILL, TOYS, open, level, max, skill, far, from: g => AGES[g][0] };
})();
