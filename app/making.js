/* Four more games for Play: Spelling Bee, Turn the Pieces, Colouring Book and Dress Up. app/games.js opens them with the same helpers the lessons use.
   Clothes: img/wear*.webp, made by studio/film/wear.py and wearpack.py. Everything the voice says here is listed by lines() and recorded by studio/voice.py. */
window.VelaMaking = (() => {
  const LIST = [
    ['bee', 'Spelling Bee', 'learn', 'Hear the word, then spell it from nothing but dashes', 'Spelling', '#d99a2b', '#3d2404'],
    ['turn', 'Turn the Pieces', 'learn', 'Every piece is in its place. Turn each one until it fits', 'Puzzles', '#3f8ea8', '#08293a'],
    ['colour', 'Colouring Book', 'learn', 'Choose a colour, move to a shape and drop it in', 'Colouring', '#c9698f', '#3c1026'],
    ['dress', 'Dress Up', 'learn', 'Choose an outfit, then open the curtains', 'Fashion', '#9a5cc0', '#2a1040']
  ];

  /* ---------- Spelling Bee ---------- */
  const BEE = [
    `mum|My mum sings to me.
run|We run in the park.
big|That is a big dog.
red|The bus is red.
sit|Please sit down.
hop|Rabbits hop.
wet|My coat is wet.
fun|This game is fun.
bag|Put it in the bag.
pig|The pig is pink.
ten|I can count to ten.
hug|Give me a hug.
mud|My boots are in the mud.
top|I am at the top.
jam|I like jam on toast.
zip|Pull up your zip.`,
    `cash|We paid with cash.
fish|The fish can swim.
jump|How high can you jump?
milk|I drink milk.
help|Can you help me?
ship|The ship is at sea.
hand|Hold my hand.
frog|The frog is green.
nest|The bird made a nest.
lamp|Turn on the lamp.
ring|She wears a gold ring.
best|You are the best.
soft|The pillow is soft.
clap|Let us all clap.
chin|Milk ran down my chin.
tent|We slept in a tent.`,
    `happy|I am happy today.
water|Plants need water.
green|The grass is green.
train|The train is fast.
cloud|A cloud hid the sun.
house|This is my house.
bread|We bake bread.
smile|You have a lovely smile.
clean|My hands are clean.
small|The ant is small.
night|Stars shine at night.
plant|I will plant a seed.
music|We dance to music.
story|Tell me a story.
grass|The cow eats grass.
sheep|The sheep are asleep.`,
    `garden|Flowers grow in the garden.
purple|Her favourite colour is purple.
winter|It is cold in winter.
family|I love my family.
monkey|The monkey climbed the tree.
pencil|I draw with a pencil.
market|We buy fruit at the market.
window|Look out of the window.
kitchen|Dinner is cooking in the kitchen.
rainbow|There is a rainbow in the sky.
morning|We eat breakfast in the morning.
picture|I painted a picture.
brother|My brother is taller than me.
holiday|We are going on holiday.
thunder|Thunder is very loud.
chicken|The chicken laid an egg.`,
    `elephant|The elephant has a long trunk.
chocolate|This cake is made with chocolate.
adventure|Every book is an adventure.
dangerous|It is dangerous to play near the road.
neighbour|Our neighbour has a new puppy.
surprise|The party was a surprise.
medicine|The doctor gave me medicine.
calendar|Mark the day on the calendar.
lightning|We saw lightning before the thunder.
restaurant|We ate at a restaurant.
library|I borrowed this book from the library.
vegetable|A carrot is a vegetable.
measure|Use a ruler to measure it.
rhythm|Clap to the rhythm of the drum.
scissors|Cut the paper with scissors.
bicycle|I ride my bicycle to school.`
  ].map(t => t.split('\n').map(l => l.split('|')));
  const ABC = [...'abcdefghijklmnopqrstuvwxyz'], BEE_SAY = ['Spell the word you hear.', 'Some letters are right. Try the others.', 'Here is the word. Copy it.', 'Not quite. Listen once more.'];
  function bee(c) {
    const L = c.L, N = c.young ? 4 : 6, words = c.some(BEE[L - 1], N), res = [], letterwise = L < 3; let i = 0;
    const go = () => {
      const [w, line] = words[i], got = Array(w.length).fill(''), fixed = Array(w.length).fill(0); let miss = 0;
      const at = () => got.findIndex(x => !x), key = x => c.all('.kb button').find(b => b.dataset.g === 'k|' + x);
      const show = () => { const n = at(); c.all('.dsh i').forEach((e, j) => { e.textContent = got[j]; e.className = (fixed[j] ? 'ok ' : '') + (j === n ? 'c' : ''); }); };
      const done = ok => {
        c.lock(); res[i] = ok && !miss; if (ok) { c.award(miss ? 4 : 10, !miss); c.fx('good'); c.cheer(8); } fixed.fill(1); show();
        c.run(async () => { await c.sleep(350); c.all('.dsh i').forEach((e, j) => e.animate([{ transform: 'none' }, { transform: 'translateY(-16px)' }, { transform: 'none' }], { duration: 380, delay: j * 70 })); await c.talk(w + '.', 900, 0, 1); await c.sleep(500); if (++i < N) go(); else { const r = res.filter(Boolean).length; c.finish(r, N, `${r} of ${N} spelled right first time`); } });
      };
      const hint = () => BEE_SAY[miss > 1 ? 2 : fixed.some(Boolean) ? 1 : 3], wrong = () => { miss++; c.fx('no'); c.note(hint()); if (miss > 1) { c.all('.dsh i').forEach((e, j) => e.dataset.x = w[j]); } };
      const check = () => {
        if (got.join('') === w) return done(1);
        got.forEach((x, j) => { if (x === w[j]) fixed[j] = 1; else { const e = c.all('.dsh i')[j]; e.classList.add('no'); } });
        wrong(); c.lock(); c.run(async () => { await c.sleep(750); got.forEach((x, j) => { if (!fixed[j]) got[j] = ''; }); show(); c.free(); c.hear(miss < 2 && !fixed.some(Boolean) ? [hint(), w + '.'] : hint()); });
      };
      c.page(`${c.top(c.dots(N, i, res), c.ear())}<div class="gbd" style="gap:2.6rem"><button class="hr" data-g="again" aria-label="Hear the word again">${c.ic('sound')}<span>Hear it again</span></button><div class="dsh" aria-label="${w.length} letters">${[...w].map(() => '<i></i>').join('')}</div><div class="fx" role="status"></div><div class="kb">${ABC.map((x, j) => `<button class="gtl" data-g="k|${x}" ${j ? '' : 'data-f'}>${x}</button>`).join('')}<button class="gtl rb" data-g="rub" aria-label="Rubber">${c.ic('undo')}</button></div></div>`, {
        again() { c.hear([`Spell ${w}.`, line]); },
        k(x, b) {
          const n = at(); if (n < 0) return;
          if (letterwise && x !== w[n]) { wrong(); b.classList.remove('n'); b.offsetWidth; b.classList.add('n'); if (miss > 1) key(w[n])?.focus(); return; }
          got[n] = x; if (letterwise) fixed[n] = 1; c.fx('n' + n % 10); show(); c.all('.dsh i')[n].animate([{ transform: 'scale(.5)' }, { transform: 'scale(1.18)' }, { transform: 'none' }], { duration: 260 });
          if (at() < 0) { letterwise ? done(1) : check(); } else c.hear(`letter ${x}`);
        },
        rub() { for (let j = got.length - 1; j >= 0; j--) if (got[j] && !fixed[j]) { got[j] = ''; break; } show(); }
      });
      show(); c.hear([i ? null : BEE_SAY[0], `Spell ${w}.`, line].filter(Boolean));
    }; go();
  }

  /* ---------- Turn the Pieces. [picture, middle across, middle down, share of its width] ---------- */
  const PICS = [
    [['dino', .57, .5, .5], ['rust', .63, .5, .46], ['play-things', .66, .6, .56], ['play-read', .74, .55, .48], ['up', .6, .5, .6], ['play-robot', .6, .6, .52], ['play-clock', .69, .5, .42]],
    [['up', .55, .52, .72], ['dino', .5, .52, .7], ['play-climb', .66, .55, .56], ['final', .6, .5, .75], ['play-story', .72, .5, .54], ['play-world', .67, .5, .42], ['play-dance', .69, .5, .56], ['pot', .5, .55, .7]],
    [['keeper', .62, .5, .8], ['ring', .66, .5, .76], ['pot', .5, .55, .72], ['loud', .6, .5, .8], ['final', .55, .5, .85], ['play-robot', .58, .55, .66], ['line', .5, .5, .8]],
    [['loud', .5, .5, .84], ['keeper', .55, .5, .84], ['line', .5, .5, .84], ['whale', .62, .5, .7], ['ring', .6, .5, .84], ['fox', .55, .5, .84], ['noon', .5, .5, .84]],
    [['rosace', .67, .5, .6], ['marbling', .5, .5, .88], ['impasto', .5, .5, .88], ['kintsugi', .5, .5, .88], ['loud', .5, .5, .88], ['ribbon', .5, .5, .88], ['line', .5, .5, .88]]
  ], GRID = [[3, 2, 16], [4, 3, 11.8], [5, 4, 9], [6, 4, 9], [8, 5, 7.2]], TURN_SAY = ['Turn each piece until the picture is right.', 'The picture is finished!'];
  /* How different each piece looks when turned, from 0 (the same). A piece of plain sky fits every way round, so it is never counted as wrong. */
  const turns = (img, box, C, R) => {
    const Z = 24, k = document.createElement('canvas'); k.width = C * Z; k.height = R * Z; const g = k.getContext('2d', { willReadFrequently: true }); g.drawImage(img, ...box, 0, 0, k.width, k.height); const d = g.getImageData(0, 0, k.width, k.height).data;
    return Array.from({ length: C * R }, (_, n) => { const ox = n % C * Z, oy = (n / C | 0) * Z, px = (x, y, q) => d[((oy + y) * k.width + ox + x) * 4 + q]; return [0, 1, 2, 3].map(r => { let s = 0; for (let y = 0; y < Z; y++) for (let x = 0; x < Z; x++) { const [a, b] = [[x, y], [y, Z - 1 - x], [Z - 1 - x, Z - 1 - y], [Z - 1 - y, x]][r]; for (let q = 0; q < 3; q++) s += Math.abs(px(x, y, q) - px(a, b, q)); } return s / (Z * Z * 3); }); });
  };
  function turn(c) {
    const L = c.L, [C, R, Z] = GRID[L - 1], N = [3, 3, 2, 2, 1][L - 1], bag = c.some(PICS[L - 1], N); let i = 0, used = 0, least = 0, shares = 0;
    const go = async () => {
      const [f, cx, cy, sw] = bag[i], img = new Image; img.src = `/img/${f}.jpg`; c.page(`${c.top(c.dots(N, i, []))}<div class="gbd"><h2>${i ? '' : TURN_SAY[0]}</h2></div>`, {}); const p = c.live(); try { await img.decode(); } catch { } if (!c.live(p)) return;
      const W = img.naturalWidth || 1600, H = img.naturalHeight || 900; let w = sw * W, h = w * R / C; if (h > H) { h = H; w = h * C / R; } const x = Math.max(0, Math.min(W - w, cx * W - w / 2)), y = Math.max(0, Math.min(H - h, cy * H - h / 2)), look = turns(img, [x, y, w, h], C, R), max = Math.max(...look.flat());
      const seen = max * .13, rot = look.map(d => { const o = [1, 2, 3].filter(r => d[r] > Math.max(6, seen)); return o.length ? c.pick(o) : 0; }), fits = (n, r) => !r || look[n][r] < Math.max(4, seen * .6), first = rot.map(r => (4 - r) % 4), par = first.reduce((a, b) => a + b, 0) || 1, spun = rot.map(() => 0); let n_ = 0, over = 0;
      const S = Z * C / w, bg = (n) => `background-image:url(/img/${f}.jpg);background-size:${W * S}rem auto;background-position:${-(x * S + n % C * Z)}rem ${-(y * S + (n / C | 0) * Z)}rem`, start = rot.findIndex(Boolean);
      const ask = () => c.hear(TURN_SAY[0]), whole = c.U(`<span class="tnw" style="background-image:url(/img/${f}.jpg);background-size:${W * S}rem auto;background-position:${-x * S}rem ${-y * S}rem"></span>`);
      c.page(`${c.top(c.dots(N, i, []), c.ear())}<div class="gbd" style="inset:5.4rem 3rem 1.6rem;gap:1rem"><div class="tnr"><div class="tn" style="grid-template-columns:repeat(${C},${Z}rem)">${rot.map((r, n) => `<button data-g="t|${n}" ${n === start ? 'data-f' : ''} aria-label="Piece ${n + 1}"><i style="width:${Z}rem;height:${Z}rem;${bg(n)};transform:rotate(${r * 90}deg)"></i></button>`).join('')}</div><div class="tns">${L < 4 ? `<span class="tnp" style="width:${L < 2 ? 15 : 13}rem;aspect-ratio:${C}/${R};background-image:url(/img/${f}.jpg);background-size:${W / w * 100}% auto;background-position:${W > w ? x / (W - w) * 100 : 0}% ${H > h ? y / (H - h) * 100 : 0}%"></span>` : c.bt('peek', c.ic('eye') + 'Look')}</div></div></div>`, {
        again: ask,
        peek() { const e = c.$('.tn'); if (!e || e.classList.contains('pk')) return; e.insertAdjacentHTML('beforeend', whole); e.classList.add('pk'); setTimeout(() => { if (!over) e.querySelector('.tnw')?.remove(); e.classList.remove('pk'); }, 1800); },
        t(k, b) {
          if (over) return; const n = +k; rot[n]++; spun[n]++; n_++; b.firstChild.style.transform = `rotate(${rot[n] * 90}deg)`; const good = fits(n, rot[n] % 4); c.fx(good && L < 4 ? 'n' + (rot.filter((r, j) => fits(j, r % 4)).length % 10) : 'tick');
          if (good && L < 4 && spun[n]) b.animate([{ transform: 'none' }, { transform: 'scale(1.09)' }, { transform: 'none' }], { duration: 260 });
          if (!rot.every((r, j) => fits(j, r % 4))) return;
          over = 1; used += n_; least += par; shares += Math.min(1, par / n_); c.lock(); c.all('.tn i').forEach((e, j) => { e.style.transform = `rotate(${Math.round(rot[j] / 4) * 360}deg)`; }); c.award(n_ <= par + 1 ? 10 + C * R : 5 + C * R / 2 | 0, n_ <= par + 1);
          c.run(async () => { await c.sleep(260); c.$('.tn').insertAdjacentHTML('beforeend', whole); c.$('.tnw').animate([{ opacity: 0 }, { opacity: 1 }], { duration: 300 }); c.fx('good'); c.cheer(10); await c.talk(TURN_SAY[1], 1700); await c.sleep(300); if (++i < N) go(); else c.finish(Math.round(shares / N * 20), 20, `${N === 1 ? 'One picture' : N + ' pictures'} in ${used} turns. The fewest possible was ${least}`); });
        }
      }); if (!i) c.say(TURN_SAY[0]);
    }; go();
  }

  /* ---------- Colouring Book. A page is a list of shapes from back to front: [across, down, shape] can be coloured, a single string is only drawn. The page is 800 by 600. ---------- */
  const O = (x, y, a, b = a, t = '') => `<ellipse cx="${x}" cy="${y}" rx="${a}" ry="${b}" ${t}/>`, P = (d, t = '') => `<path d="${d}" ${t}/>`, Q = (x, y, w, h, r = 0, t = '') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" ${t}/>`, FLIP = 'transform="matrix(-1 0 0 1 800 0)"', ink = s => `<g fill="#23262e" stroke="none">${s}</g>`, line = s => `<g fill="none">${s}</g>`, clip = (id, s) => `<clipPath id="ck${id}">${s}</clipPath>`, by = id => `clip-path="url(#ck${id})"`;
  const both = (x, y, d) => [[x, y, P(d)], [800 - x, y, P(d, FLIP)]], sky = (x, y) => [x, y, Q(0, 0, 800, 600)], cloud = (x, y, s = 1) => [x + 70 * s, y + 5, P(`M${x} ${y + 30 * s}a${30 * s} ${30 * s} 0 0 1 ${8 * s} ${-58 * s}a${42 * s} ${42 * s} 0 0 1 ${78 * s} ${-12 * s}a${34 * s} ${34 * s} 0 0 1 ${54 * s} ${70 * s}z`)], star = (x, y, r) => [x, y, P('M' + Array.from({ length: 10 }, (_, i) => { const a = i * Math.PI / 5 - Math.PI / 2, k = i % 2 ? r * .46 : r; return (x + Math.cos(a) * k).toFixed(1) + ' ' + (y + Math.sin(a) * k).toFixed(1); }).join('L') + 'z')], petals = (x, y, r, n = 7) => [x, y - r * .98, `<g>${Array.from({ length: n }, (_, i) => O(x, y - r, r * .46, r * .6, `transform="rotate(${i * 360 / n} ${x} ${y})"`)).join('')}</g>`];
  const FISH = O(400, 300, 220, 130), BALL = 'M400 40C530 40 590 135 568 240C550 320 470 365 452 412H348C330 365 250 320 232 240C210 135 270 40 400 40z', DOME = 'M195 400C195 230 320 165 420 165C530 165 645 235 645 400z';
  const PAGES = [
    ['fish', 'Fish', [sky(660, 80), [330, 560, P('M0 520Q200 480 400 520T800 510V600H0z')], [103, 480, P('M75 522C45 440 115 420 80 340C165 395 120 450 135 518z')], [707, 470, P('M680 512C650 440 715 410 690 330C770 390 730 440 745 512z')], [680, 300, P('M590 300C650 195 740 180 755 205C730 270 730 330 755 395C740 420 650 405 590 300z')], [440, 150, P('M330 200C350 100 480 80 525 125C510 165 525 195 550 225z')], [430, 452, P('M350 405C365 485 440 510 485 485C470 455 485 425 505 395z')], clip('f', FISH), [352, 330, FISH], [222, 330, P('M0 0H290Q345 300 290 600H0z', by('f'))], [428, 300, P('M370 0H440Q485 300 440 600H370Q415 300 370 0z', by('f'))], [566, 300, P('M520 0H568Q612 300 568 600H520Q564 300 520 0z', by('f'))], line(FISH + P('M190 345Q225 372 258 350')), `<g fill="#fff">${O(262, 262, 27)}</g>` + ink(O(256, 264, 13)), [120, 235, O(120, 235, 32)], [172, 150, O(172, 150, 24)], [92, 130, O(92, 130, 18)]]],
    ['wings', 'Butterfly', [sky(90, 70), [90, 555, P('M0 520Q400 460 800 520V600H0z')], ...both(165, 260, 'M392 285C330 110 120 60 100 185C90 295 250 335 392 303z'), ...[1, 0].map(l => [l ? 235 : 565, 195, O(l ? 235 : 565, 195, 62, 46)]), ...both(210, 500, 'M392 312C265 325 160 385 190 480C235 560 370 475 397 345z'), ...[1, 0].map(l => [l ? 285 : 515, 420, O(l ? 285 : 515, 420, 44, 40)]), line(P('M388 180C375 130 345 110 320 115M412 180C425 130 455 110 480 115')), [400, 345, O(400, 335, 24, 118)], [400, 205, O(400, 205, 36)], ink(O(388, 200, 5) + O(412, 200, 5)) + line(P('M390 216Q400 225 410 216'))]],
    ['house', 'House', [sky(300, 60), [685, 105, O(685, 105, 62)], cloud(60, 110), [670, 500, P('M0 430Q400 330 800 430V600H0z')], [142, 455, Q(120, 395, 44, 125, 6)], [142, 330, O(142, 325, 95, 88)], [537, 172, Q(512, 140, 50, 100)], [270, 440, Q(245, 285, 330, 240)], [410, 220, P('M200 292L410 130L620 292z')], [317, 362, Q(280, 328, 74, 70, 6)], [503, 362, Q(466, 328, 74, 70, 6)], line(P('M317 328V398M280 363H354M503 328V398M466 363H540')), [412, 455, P('M366 525V405a46 46 0 0 1 92 0V525z')], ink(O(444, 462, 6)), [420, 570, P('M366 525H458Q490 570 560 600H300Q370 570 366 525z')]]],
    ['rocket', 'Rocket', [sky(560, 60), [130, 130, O(130, 130, 64)], line(O(110, 112, 13) + O(152, 142, 17) + O(116, 162, 8)), [662, 480, O(662, 455, 88)], [662, 440, P('M548 470C590 400 730 380 778 412C790 440 640 500 560 492C548 488 544 480 548 470zM590 465C640 470 720 445 745 424C700 420 620 435 590 465z', 'fill-rule="evenodd"')], star(610, 190, 36), star(150, 330, 32), star(215, 520, 28), [400, 565, P('M348 470C325 540 380 560 400 594C420 560 475 540 452 470z')], [400, 502, P('M374 470C368 510 388 520 400 542C412 520 432 510 426 470z')], [275, 445, P('M322 325C255 365 232 430 240 510L332 440z')], [525, 445, P('M322 325C255 365 232 430 240 510L332 440z', FLIP)], [400, 380, P('M400 50C492 145 502 300 480 432H320C298 300 308 145 400 50z')], [400, 160, P('M400 50C448 100 474 160 482 215H318C326 160 352 100 400 50z')], [400, 285, O(400, 285, 48)], line(O(400, 285, 34)), [400, 452, P('M335 432H465L450 472H350z')]]],
    ['tortoise', 'Tortoise', [sky(180, 80), [690, 95, O(690, 95, 55)], [100, 550, P('M0 480Q400 440 800 480V600H0z')], [282, 465, Q(238, 400, 88, 100, 32)], [562, 465, Q(518, 400, 88, 100, 32)], [165, 420, P('M205 395C160 385 130 410 125 440C160 450 190 440 215 420z')], [700, 385, P('M630 372C640 285 755 270 770 345C778 410 705 432 632 420z')], ink(O(728, 330, 9)) + line(P('M728 378Q750 380 762 365')), clip('t', P(DOME)), [285, 265, P('M100 100H360V250L320 320H100z', by('t'))], [420, 208, P('M360 100H480V250H360z', by('t'))], [560, 265, P('M480 100H800V320H520L480 250z', by('t'))], [268, 352, P('M100 320H320L360 390V420H100z', by('t'))], [575, 352, P('M800 320H520L480 390V420H800z', by('t'))], [420, 320, P('M360 250H480L520 320L480 390H360L320 320z')], line(P(DOME)), [420, 404, Q(182, 385, 476, 38, 19)]]],
    ['flowers', 'Flowers', [sky(90, 80), [90, 550, Q(0, 500, 800, 100)], line(`<g stroke-width="11">${P('M400 400V230M385 400C370 340 300 330 240 300M415 400C430 340 500 330 560 300')}</g>`), [330, 362, P('M392 395C330 400 285 380 275 345C330 325 385 350 392 395z')], [470, 362, P('M392 395C330 400 285 380 275 345C330 325 385 350 392 395z', FLIP)], petals(225, 245, 66), [225, 245, O(225, 245, 32)], petals(575, 245, 66), [575, 245, O(575, 245, 32)], petals(400, 165, 78, 8), [400, 165, O(400, 165, 38)], [400, 520, P('M300 430H500L472 565H328z')], [400, 412, Q(282, 390, 236, 45, 12)], [400, 475, P('M308 462L340 488L370 462L400 488L430 462L460 488L492 462L488 482L460 508L430 482L400 508L370 482L340 508L312 482z')]]],
    ['owl', 'Owl', [sky(110, 330), [135, 120, O(135, 120, 72)], star(650, 110, 38), star(705, 300, 28), star(560, 55, 22), [640, 522, Q(-10, 498, 820, 46, 20)], [90, 460, P('M110 500C50 490 30 440 45 410C100 415 130 455 110 500z')], [715, 575, P('M690 542C680 590 720 612 755 605C755 565 735 542 690 542z')], ...both(300, 150, 'M272 225L275 95L385 165z'), [400, 175, O(400, 330, 152, 180)], [400, 425, O(400, 400, 98, 105)], line(P('M345 385q18 22 36 0q18 22 36 0q18 22 36 0M360 435q14 20 28 0q14 20 28 0q14 20 28 0')), ...both(255, 400, 'M262 270C205 350 210 450 285 492C305 420 300 340 262 270z'), [288, 255, O(338, 252, 64)], [512, 255, O(462, 252, 64)], `<g fill="#fff">${O(342, 254, 38) + O(458, 254, 38)}</g>` + ink(O(348, 256, 21) + O(452, 256, 21)) + `<g fill="#fff" stroke="none">${O(355, 248, 7) + O(459, 248, 7)}</g>`, [400, 303, P('M378 285H422L400 332z')], [358, 508, P('M330 500a14 16 0 0 1 28 0a14 16 0 0 1 28 0l-4 18h-48z')], [442, 508, P('M330 500a14 16 0 0 1 28 0a14 16 0 0 1 28 0l-4 18h-48z', FLIP)]]],
    ['balloon', 'Hot-air balloon', [sky(690, 330), [690, 110, O(690, 110, 60)], cloud(55, 190), cloud(610, 230, .8), [130, 545, P('M0 500Q180 420 380 520L380 600H0z')], [650, 550, P('M260 600Q520 440 800 510V600z')], clip('b', P(BALL)), [275, 215, P('M0 0H400V600H0z', by('b'))], [525, 215, P('M400 0H800V600H400z', by('b'))], [330, 240, P('M400 30A115 205 0 0 0 400 440z', by('b'))], [470, 240, P('M400 30A115 205 0 0 1 400 440z', by('b'))], [400, 200, O(400, 235, 45, 205, by('b'))], line(P(BALL) + P('M356 420L364 470M444 420L436 470')), [400, 412, Q(344, 400, 112, 24, 8)], [400, 500, Q(354, 468, 92, 72, 12)], line(P('M354 492H446M120 320q14 -16 28 0q14 -16 28 0M190 360q10 -12 20 0q10 -12 20 0'))]]
  ];
  const PENS = ['#e8412f', '#ff8a2b', '#ffd23c', '#a6d84a', '#3fa653', '#2fb5b0', '#59b7ee', '#2f63c8', '#7a4fc0', '#d667c0', '#f7a3bd', '#ffffff', '#f3cfa6', '#a9693a', '#8b939e', '#2b2e37'], PEN = 'Red|Orange|Yellow|Lime|Green|Teal|Sky blue|Blue|Purple|Magenta|Pink|White|Peach|Brown|Grey|Black'.split('|'), COLOUR_SAY = ['Choose a picture.', 'Choose a colour, then drop it on the picture.', 'What a beautiful picture!'];
  const art = (p, fill) => { let n = 0; return `<svg viewBox="0 0 800 600" stroke="#23262e" stroke-width="6" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">${p[2].map(s => typeof s === 'string' ? s : `<g data-n="${n}" fill="${fill[n++] || '#fff'}">${s[2]}</g>`).join('')}</svg>`; };
  function colour(c) {
    const H = c.H, all = () => H.keep('book') || {}, shapes = p => p[2].filter(s => typeof s !== 'string');
    const shelf = (last = 0) => { const b = all(); c.leave(); c.page(`${c.top()}<div class="gbd" style="gap:1.6rem"><h2>${COLOUR_SAY[0]}</h2><div class="bks">${PAGES.map((p, j) => `<button class="bk_" data-g="pg|${j}" ${j === last ? 'data-f' : ''} aria-label="${p[1]}">${art(p, b[p[0]] || {})}<b>${p[1]}</b></button>`).join('')}</div></div>`, { pg: j => page(+j) }); c.say(COLOUR_SAY[0]); };
    const page = j => {
      const p = PAGES[j], S = shapes(p), saved = all(), fill = { ...saved[p[0]] }; let pen = 0, last = 0, full = S.every((_, n) => fill[n]); const save = () => H.keep('book', { ...all(), [p[0]]: fill });
      c.leave(() => shelf(j));
      c.page(`<div class="gbd pnt cbk"><div class="pal">${PENS.map((x, k) => `<button class="ink" data-g="pen|${k}" style="background:${x}" aria-pressed="${!k}" aria-label="${PEN[k]}" ${k ? '' : 'data-f'}></button>`).join('')}</div><div class="sht">${art(p, fill)}${S.map((s, n) => `<button class="spt ${fill[n] ? 'in' : ''}" data-g="dab|${n}" style="left:${s[0] / 8}%;top:${s[1] / 6}%" aria-label="Shape ${n + 1}"><i></i></button>`).join('')}</div><div class="pal one">${c.bt('undo', c.ic('undo') + 'Undo')}${c.bt('clear', 'Start again')}${c.bt('back', 'Pictures')}${c.bt('out', 'Finish', 'go')}</div></div>`, {
        pen(k, b) { pen = +k; c.all('.ink').forEach(x => x.setAttribute('aria-pressed', x === b)); c.$('.sht').style.setProperty('--ink', PENS[pen]); c.hear(PEN[pen] + '.'); c.all('.spt')[last]?.focus({ preventScroll: true }); },
        dab(n, b) {
          const e = c.$(`.sht [data-n="${n}"]`), was = fill[n]; last = +n; past.push([n, was]); fill[n] = PENS[pen]; b.classList.add('in'); e.setAttribute('fill', PENS[pen]); c.fx('drop'); b.firstChild.animate([{ transform: 'translateY(-1.6em) scale(1.3)' }, { transform: 'none' }], { duration: 260, easing: 'cubic-bezier(.5,0,.8,.5)' }); save();
          if (!full && S.every((_, k) => fill[k])) { full = 1; H.finish('colour', 0, 0); c.fx('win'); c.cheer(14); c.$('.sht svg').animate([{ transform: 'none' }, { transform: 'scale(1.02) rotate(-.7deg)' }, { transform: 'scale(1.02) rotate(.7deg)' }, { transform: 'none' }], { duration: 1300 }); c.say(COLOUR_SAY[2]); }
        },
        undo() { const l = past.pop(); if (!l) return; l[1] ? fill[l[0]] = l[1] : delete fill[l[0]]; c.$(`.sht [data-n="${l[0]}"]`).setAttribute('fill', l[1] || '#fff'); save(); }, clear() { c.fx('whoosh'); past.length = full = 0; for (const n in fill) delete fill[n]; c.all('.sht [data-n]').forEach(e => e.setAttribute('fill', '#fff')); save(); }, back: () => shelf(j), out() { H.exit(); }
      }); const past = []; c.$('.sht').style.setProperty('--ink', PENS[0]); if (!Object.keys(fill).length) c.say(COLOUR_SAY[1]);
    }; shelf();
  }

  /* ---------- Dress Up. Two people, w and m. Everything is drawn on its own person in the same steps, so an outfit is a pile of pictures.
     img/wear-<w|m>-<id>.webp holds two pictures side by side (standing, posing); …-w.webp the eight steps of the walk; wear-<w|m>.webp small ones of everything. ---------- */
  const WEAR = { // for each person: what there is, in studio/film/wear.py's names
    skin: ['Model', 's1|Model one,s2|Model two,s3|Model three,s4|Model four', 's1|Model five,s2|Model six,s3|Model seven,s4|Model eight'],
    all: ['Outfits', 'sun|Sunny dress,ball|Ball gown,dots1|Dotty dress,royal|Patterned gown,rose|Red evening dress,dung|Dungarees', 'suit|Grey suit,bluesuit|Blue suit,kaftan|White kaftan,kaftanp|Patterned kaftan,dung|Dungarees'],
    top: ['Tops', 'tee|Star T-shirt,stripe|Stripy top,print|Patterned top,dotty|Dotty top,shirt|Pink shirt,blouse|Stripy blouse,knit|Heart jumper,jacket|Red jacket', 'tee|Star T-shirt,stripe|Stripy top,redtop|Red stripy top,print|Patterned top,shirt|Blue shirt,knit|Green jumper,jacket|Jacket'],
    low: ['Bottoms', 'jeans|Jeans,shorts|Shorts,legs|Spotty leggings,pleat|Tartan skirt,denim|Denim skirt,wrap|Patterned skirt,tutu|Tutu', 'jeans|Jeans,dark|Dark trousers,sand|Sandy trousers,track|Tracksuit trousers,shorts|Shorts'],
    feet: ['Shoes', 'run|Pink trainers,white|White trainers,brown|Brown shoes,smart|Gold shoes,redshoe|Red shoes', 'run|Blue trainers,white|White trainers,brown|Brown shoes,smart|Smart shoes'],
    hat: ['Hats', 'straw|Sun hat,crown|Crown,beanie|Bobble hat,cap|Cap,wreath|Flower crown,scarfh|Head wrap,fedora|Felt hat', 'cap|Cap,news|Flat cap,fedora|Felt hat,beanie|Bobble hat,straw|Sun hat,tall|Top hat,crown|Crown'],
    gem: ['Jewellery', 'pearl|Pearl necklace,bead|Bead necklace,heart|Heart necklace,bangle|Bangles,medal|Gold medal', ''],
    more: ['Extras', 'shades|Sunglasses,specs|Glasses,scarf|Scarf,bag|Shoulder bag,wings|Butterfly wings', 'shades|Sunglasses,specs|Glasses,scarf|Scarf,bag|Shoulder bag,medal|Gold medal'],
    hair: ['Hair', 'long|Long hair,afro|Afro,puffs|Two puffs,braids|Side fringe,bob|Bob,blonde|Blonde bob,curls|Red curls', 'crop|Short hair,afro|Afro,wavy|Wavy hair,side|Side parting']
  }, ITEMS = Object.entries(WEAR).flatMap(([k, [, ...who]]) => who.flatMap((l, i) => l.split(',').filter(Boolean).map(x => { const [id, n] = x.split('|'); return { id, n, k, w: 'wm'[i] }; }))), item = (w, id) => ITEMS.find(x => x.w === w && x.id === id), of = (w, k) => ITEMS.filter(x => x.w === w && x.k === k), DRESS_SAY = ['Choose what to wear.', 'Are you ready?', 'Reveal!', 'What a wonderful look!'];
  const START = { w: { w: 'w', skin: 's3', hair: 'puffs', top: 'tee', low: 'jeans', feet: 'run' }, m: { w: 'm', skin: 's3', hair: 'crop', top: 'tee', low: 'jeans', feet: 'run' } }, COLS = 8;
  /* From the back to the front. A shirt is always tucked in, and any top is tucked into a skirt. */
  const layers = o => { const tuck = o.top === 'shirt' || ['pleat', 'denim', 'wrap', 'tutu'].includes(o.low), pair = tuck ? [o.top, o.low] : [o.low, o.top], back = o.more === 'wings'; return [back && o.more, o.skin, o.feet, ...(o.all ? [o.all] : pair), o.gem, !back && o.more, o.hair, o.hat].filter(Boolean); };
  function dress(c) {
    const H = c.H, ok = o => o && START[o.w] && Object.entries(o).every(([k, x]) => k === 'w' || !x || item(o.w, x)?.k === k) && o.skin && o.hair, o = { ...(ok(H.keep('outfit')) ? H.keep('outfit') : START.w) }, got = new Map, files = () => layers(o).map(x => o.w + '-' + x); let tab = 'skin', turn_ = 0;
    const pic = f => { let p = got.get(f); if (!p) { const i = new Image; i.src = `/img/wear-${f}.webp`; got.set(f, p = i.decode().then(() => i, () => null)); if (got.size > 26) got.delete(got.keys().next().value); } return p; };
    const thumb = x => { const l = ITEMS.filter(y => y.w === x.w), n = l.indexOf(x), R = Math.ceil(l.length / COLS); return `<i class="wth" style="background-image:url(/img/wear-${x.w}.webp);background-size:${COLS * 100}% ${R * 100}%;background-position:${n % COLS / (COLS - 1) * 100}% ${(n / COLS | 0) / (R - 1) * 100}%"></i>`; };
    const paint = async () => { const me = ++turn_, l = await Promise.all(files().map(pic)), k = c.$('.dol'); if (me !== turn_ || !k) return; const g = k.getContext('2d'); g.clearRect(0, 0, k.width, k.height); for (const i of l) if (i) g.drawImage(i, 21, 58, 498, 830, 0, 0, k.width, k.height); };
    const room = (f = '') => {
      c.leave(); c.page(`${c.top()}<div class="gbd wrd"><div class="mir"><canvas class="dol" width="540" height="900" role="img" aria-label="${c.esc(layers(o).map(x => item(o.w, x).n).join(', '))}"></canvas></div><div class="wdr"><div class="tbs">${Object.entries(WEAR).filter(([k]) => k === 'skin' || of(o.w, k).length).map(([k, [n]]) => `<button class="bt sm" data-g="tab|${k}" aria-pressed="${k === tab}">${n}</button>`).join('')}</div><div class="wgs">${(tab === 'skin' ? ITEMS.filter(x => x.k === 'skin') : of(o.w, tab)).map((x, j) => `<button class="wg" data-g="put|${x.w}-${x.id}" aria-pressed="${o.w === x.w && o[x.k] === x.id}" aria-label="${x.n}" ${!f && !j ? 'data-f' : ''}>${thumb(x)}<b>${x.n}</b></button>`).join('')}</div><div class="rw_">${c.bt('show', 'Reveal', 'go')}${c.bt('any', 'Surprise me')}${c.bt('none', 'Start again')}</div></div></div>`, {
        tab(k) { tab = k; room('tab|' + k); }, any() { for (const k in WEAR) if (k !== 'skin') o[k] = c.pick(of(o.w, k))?.id || ''; if (c.rnd(2)) o.all = ''; for (const k of ['hat', 'gem', 'more']) if (!c.rnd(3)) o[k] = ''; c.fx('spark'); room('any'); }, none() { for (const k in o) if (!['w', 'skin', 'hair'].includes(k)) o[k] = ''; c.fx('whoosh'); room('none'); },
        put(f) { const [w, id] = f.split('-'), x = item(w, id); if (w !== o.w) { const p = { ...o }; for (const k in o) delete o[k]; Object.assign(o, START[w], { skin: id }); for (const k in p) if (!['w', 'skin', 'hair'].includes(k) && (!p[k] || item(w, p[k])?.k === k)) o[k] = p[k]; if (p.all) { o.all = item(w, p.all) ? p.all : of(w, 'all')[0].id; o.top = o.low = ''; } c.fx('spark'); room('put|' + f); return void c.hear(x.n + '.'); } const was = o[x.k] === id, must = ['skin', 'hair'].includes(x.k); o[x.k] = was && !must ? '' : id; if (o[x.k] && x.k === 'all') o.top = o.low = ''; if (o[x.k] && (x.k === 'top' || x.k === 'low')) { if (o.all) { o.all = ''; if (x.k === 'top') o.low ||= 'jeans'; else o.top ||= 'tee'; } } c.fx(was ? 'flip' : 'pop'); c.all('.wg').forEach(b => b.setAttribute('aria-pressed', b.dataset.g === 'put|' + o.w + '-' + o[x.k])); H.keep('outfit', o); paint(); if (!was) c.hear(x.n + '.'); },
        show
      }); H.keep('outfit', o); if (f) c.focus(f); paint(); if (!f) c.say(DRESS_SAY[0]);
    };
    /* The curtains, the walk to the front, and a pose. The outfit is drawn once into one long strip; after that only its position changes, eight steps a cycle. */
    const show = () => {
      c.hush(); c.leave(() => { c.tune('tune-day'); room('show'); });
      c.page(`<div class="stgx"><div class="spl a"></div><div class="spl b"></div><div class="cat"><div class="wlk"><canvas width="2880" height="600"></canvas></div><canvas class="pse" width="540" height="900"></canvas></div><div class="flh"></div><div class="crt l"></div><div class="crt r"></div><h1 class="rdy">Are you ready?</h1></div><div class="aft"></div>`, { again: show, back() { c.tune('tune-day'); room('show'); }, out() { H.exit(); } });
      c.run(async () => {
        const l = files(), [walk, still] = await Promise.all([Promise.all(l.map(f => pic(f + '-w'))), Promise.all(l.map(pic)), c.talk(DRESS_SAY[1], 1500)]);
        const a = c.$('.wlk canvas'), g = a.getContext('2d'), p = c.$('.pse'), q = p.getContext('2d'); for (const i of walk) if (i) g.drawImage(i, 0, 0); for (const i of still) if (i) q.drawImage(i, 540, 0, 540, 900, 0, 0, 540, 900); for (const f of l) got.delete(f + '-w');
        c.$('.rdy').textContent = 'Reveal!'; c.fx('record'); await c.talk(DRESS_SAY[2], 700); c.tune('tune-funk', .4); c.$('.stgx').classList.add('open'); await c.sleep(900);
        const T = 5200, slow = matchMedia('(prefers-reduced-motion:reduce)').matches, B = 640; if (!slow) { a.animate([{ transform: 'none' }, { transform: 'translateX(-100%)' }], { duration: B * 1.6, iterations: Infinity, easing: 'steps(8,end)' }); c.$('.cat').animate([{ transform: c.U('translateY(-9.5rem) scale(.42)') }, { transform: 'none' }], { duration: T, easing: 'cubic-bezier(.3,.1,.6,1)', fill: 'both' }); await c.sleep(T); }
        c.$('.stgx').classList.add('pos'); c.fx('good'); const fl = c.$('.flh'); for (let k = 0; k < 3; k++) c.after_(k * 620, () => fl.animate([{ opacity: .4 }, { opacity: 0 }], { duration: 420 })); c.cheer(14); await c.talk(DRESS_SAY[3], 1500); H.finish('dress', 0, 0);
        c.put('.aft', `${c.bt('back', 'Change the outfit', 'go')}${c.bt('again', 'Walk again')}${c.bt('out', 'Finish')}`); c.focus('back');
      });
    }; room();
  }

  const lines = () => [...BEE.flat().flatMap(([w, s]) => [`Spell ${w}.`, w + '.', s]), ...BEE_SAY, ...TURN_SAY, ...COLOUR_SAY, ...PEN.map(x => x + '.'), ...DRESS_SAY, ...new Set(ITEMS.map(x => x.n + '.'))];
  const css = `
.gm .hr{display:inline-flex;align-items:center;gap:.9rem;min-height:4.6rem;padding:.6rem 2.2rem;border-radius:9rem;background:#fff;color:#16324a;font:650 1.6rem/1 Outfit,sans-serif;transition:transform .18s var(--e)}.gm .hr svg{width:2.2rem;height:2.2rem}.gm .hr:focus{transform:scale(1.07);box-shadow:0 0 0 .22rem #fff,0 0 0 .62rem #ff8a3c}
.gm .dsh{display:flex;gap:1.1rem;justify-content:center;min-height:7rem}.gm .dsh i{position:relative;width:4.3rem;height:6.6rem;font:750 4.6rem/6rem Outfit,sans-serif;font-style:normal;text-align:center;transition:color .2s}.gm .dsh i::before{content:"";position:absolute;inset:auto 0 0;height:.55rem;border-radius:1rem;background:#16324a55}.gm .dsh i.c::before{background:#ff8a3c}.gm .dsh i.ok{color:#1f8f55}.gm .dsh i.ok::before{background:#2fa866}.gm .dsh i.no{color:#d23b2a;animation:gshk .34s}.gm .dsh i:empty::after{content:attr(data-x);opacity:.28}
.gm .kb{display:grid;grid-template-columns:repeat(9,5rem);gap:.75rem}.gm .kb .gtl{width:5rem;height:4.7rem}.gm .kb .rb{display:grid;place-items:center}.gm .kb .gtl svg{width:2rem;height:2rem}
.gm .tnr{display:flex;align-items:center;gap:2.4rem}.gm .tn{position:relative;display:grid;gap:0;border-radius:.4rem;box-shadow:0 1.2rem 2.4rem #0005}.gm .tn button{display:block;position:relative;overflow:hidden;box-shadow:inset 0 0 0 1px #fff}.gm .tn i{display:block;transition:transform .2s var(--e)}.gm .tn button::after{content:"";position:absolute;inset:0;box-shadow:inset 0 0 0 .1rem #ffffffb0}.gm .tn button:focus{z-index:2}.gm .tn button:focus::after{box-shadow:inset 0 0 0 .3rem #fff,inset 0 0 0 .5rem #ff8a3c}.gm .tnw{position:absolute;inset:0;z-index:3}.gm .tnp{display:block;border-radius:.8rem;box-shadow:0 0 0 .3rem #fff,0 .8rem 1.6rem #0004}
.gm .bks{display:grid;grid-template-columns:repeat(4,16.4rem);gap:1.3rem 1.5rem}.gm .bk_{border-radius:1.2rem;background:#fff;color:#23262e;overflow:hidden;font-weight:600;transition:transform .18s var(--e)}.gm .bk_ svg{display:block;width:100%;height:12.3rem}.gm .bk_ b{display:block;padding:.45rem}.gm .bk_:focus{transform:scale(1.07);box-shadow:0 0 0 .22rem var(--k),0 0 0 .55rem #fff}
.gm:has(.cbk,.wrd,.stgx) .gd{display:none}.gm .cbk .pal{align-content:center}.gm .cbk .pal.one{gap:.8rem}.gm .sht{position:relative;width:56rem;height:42rem;border-radius:1.2rem;overflow:hidden;background:#fff;box-shadow:0 1.2rem 2.4rem #0005}.gm .sht svg{display:block;width:100%;height:100%}.gm .spt{position:absolute;width:2.6rem;height:2.6rem;margin:-1.3rem;display:grid;place-items:center}.gm .spt i{width:.95rem;height:.95rem;border-radius:50%;background:#fff;box-shadow:0 0 0 .14rem #23262e88;opacity:.75}.gm .spt.in i{opacity:.35}.gm .spt:focus i{width:2.3rem;height:2.3rem;margin-top:-.6rem;border-radius:50% 0 50% 50%;rotate:-45deg;background:var(--ink);opacity:1;box-shadow:0 0 0 .22rem #fff,0 0 0 .42rem #23262e}.gm .cbk .bt svg{width:1.2rem;height:1.2rem}
.gm .wrd{flex-direction:row;gap:3rem;inset:5.6rem 3.4rem 1.8rem}.gm .mir{height:100%;aspect-ratio:.6;border-radius:12rem 12rem 2rem 2rem;background:radial-gradient(70% 50% at 50% 40%,#ffffffd0,#ffffff70);box-shadow:inset 0 0 0 .3rem #fffc;position:relative;flex:none}.gm .dol{position:absolute;inset:0;width:100%;height:100%}.gm .wdr{display:grid;gap:1.6rem;justify-items:start;text-align:left}.gm .tbs{display:flex;gap:.5rem}.gm .tbs .bt.sm{padding:.3rem .95rem}.gm .wgs{display:grid;grid-template-columns:repeat(4,11.4rem);grid-auto-rows:11.6rem;gap:1rem;min-height:24.2rem}
.gm .wg{border-radius:1.4rem;background:#ffffffc4;color:#2a1040;display:grid;justify-items:center;align-content:center;gap:.3rem;font-weight:600;font-size:1.02rem;line-height:1.15;transition:transform .18s var(--e)}.gm .wth{width:8.4rem;height:8.4rem}.gm .wg[aria-pressed=true]{background:#ffe08a}.gm .wg:focus{transform:scale(1.07);background:#fff;box-shadow:0 0 0 .22rem #fff,0 0 0 .6rem #ff8a3c}.gm .wg[aria-pressed=true]:focus{background:#ffe08a}
.gm .stgx{position:absolute;inset:0;overflow:hidden;background:#1a0b2a url(/img/play-bgstage.jpg) center/cover}.gm .crt{position:absolute;top:-2%;bottom:-2%;width:50.5%;background:url(/img/velvet.jpg) 0 0/200% 100%;transition:transform 1.5s cubic-bezier(.6,0,.3,1);z-index:3}.gm .crt.l{left:0}.gm .crt.r{right:0;background-position:100% 0}.gm .open .crt.l{transform:translateX(-86%)}.gm .open .crt.r{transform:translateX(86%)}.gm .stgx .rdy{position:absolute;inset:0;display:grid;place-items:center;font-size:6.4rem;color:#ffe9b0;z-index:4;transition:opacity .5s;text-shadow:0 .3rem 1.4rem #0008}.gm .open .rdy{opacity:0}
.gm .cat{position:absolute;left:50%;bottom:.8rem;width:24.6rem;height:41rem;margin-left:-12.3rem;transform-origin:50% 96%;transform:translateY(-9.5rem) scale(.42);will-change:transform}.gm .cat>*{position:absolute;inset:0}.gm .wlk{overflow:hidden}.gm .wlk canvas{height:100%;width:800%;will-change:transform}.gm .pse{width:100%;height:100%;opacity:0}.gm .pos .pse{opacity:1}.gm .pos .wlk{opacity:0}.gm .pos .cat{transform:none}
.gm .spl{position:absolute;top:-12%;left:50%;width:26rem;height:120%;margin-left:-13rem;background:linear-gradient(#fff6d638,#fff6d600 88%);clip-path:polygon(44% 0,56% 0,100% 100%,0 100%);transform-origin:50% 0}.gm .spl.a{animation:gspl 3.4s ease-in-out infinite alternate}.gm .spl.b{animation:gspl 3.4s ease-in-out -3.4s infinite alternate-reverse}@keyframes gspl{from{transform:rotate(-24deg)}to{transform:rotate(-7deg)}}.gm .spl.b{scale:-1 1}.gm .flh{position:absolute;inset:0;background:#fff;opacity:0;z-index:2}.gm .aft{position:absolute;right:3.6rem;bottom:3rem;display:grid;gap:.8rem;z-index:5}
.gm .aft .bt,.gm.lt .aft .bt{background:#ffffff33;color:#fff}.gm .aft .bt.go,.gm.lt .aft .bt.go,.gm .aft .bt:focus{background:#fff;color:#2a1040}`;
  return { LIST, WEAR, ITEMS, PAGES, BEE, PICS, layers, lines, css, FREE: ['colour', 'dress'], AGES: { bee: [5, 6, 7, 9, 11], turn: [3, 5, 7, 9, 11], colour: [3, 9], dress: [3, 11] }, play: { bee, turn, colour, dress } };
})();
