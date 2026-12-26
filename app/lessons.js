/* The lessons inside Play: arithmetic, letters, spelling, reading and naming things. Each new level follows the same path: watch it happen with real things, do it yourself, then answer.
   app/games.js opens these with its own helpers (c). lines() lists every sentence they say, so studio/voice.py can record them. */
window.VelaLessons = (() => {
  /* ---------- Sixty things: name | group | what it is for, as a question | a riddle ---------- */
  const THINGS = Object.fromEntries(`sun|sky|What keeps us warm in the day?|I am very hot and very far away. When I go down, night begins.
egg|food|What does a hen lay?|I have a shell, but I am not a snail. Crack me before you cook me.
cup|kitchen|What do you drink from?|I have a handle and hold your tea.
hat|clothes|What do you wear on your head?|I sit on your head and keep the sun away.
key|home|What opens a lock?|I am small and made of metal. Turn me, and a door opens.
bee|animal|What makes honey?|I buzz from flower to flower, and I make something sweet.
car|transport|What do people drive on the road?|I have four wheels and a driver, and I sleep in a garage.
bus|transport|What carries many people around town?|I am long, I stop often, and many people ride in me at once.
star|sky|What twinkles at night?|There are too many of us to count, and you see us only in the dark.
fish|animal|What swims and has fins?|I breathe under water and never need a towel.
ball|toy|What do you kick or throw?|I am round, I bounce, and I love to play.
moon|sky|What lights up the night sky?|Some nights I am round, and some nights I am only a thin slice.
boat|transport|What floats on the water?|I carry people over the water and I have a sail.
tree|nature|What has a trunk and branches?|I begin as a seed, and birds build homes in my arms.
cake|food|What do we eat at a birthday?|I am sweet, and sometimes I wear candles.
drum|toy|What do you tap to make a beat?|Hit me with sticks, and I will give you a beat.
duck|animal|What says quack?|I can walk, swim and fly, and I say quack.
apple|food|Which fruit is crunchy and grows on a tree?|I am a crunchy fruit, and I can be red or green.
house|home|What do people live in?|I have a roof, walls and windows, and a family lives inside me.
heart|shape|Which shape means love?|I am the shape that people draw when they mean love.
snail|animal|What is slow and carries a shell?|I am never in a hurry, and I carry my house on my back.
flower|nature|What has petals?|I have petals and a sweet smell, and bees visit me.
rocket|transport|What flies into space?|Three, two, one, and I am off to the stars.
mushroom|nature|What grows on the forest floor and has a cap?|I have a cap, but no head. I grow where it is damp.
balloon|toy|What floats when you let go of the string?|Fill me with air, but keep me away from anything sharp.
umbrella|clothes|What keeps you dry in the rain?|I open when it rains, and I close when it stops.
snowman|toy|What do you build out of snow?|I am made in winter, and I disappear when it gets warm.
candle|home|What has a wick and gives a small light?|I am tall when I am young, and short when I am old.
robot|toy|What is a machine that can move by itself?|I am made of metal and I follow instructions.
gem|nature|What is a sparkling stone?|I am a stone that shines, and people find me deep in the ground.
cat|animal|What says meow?|I have whiskers and soft paws, and I love to chase mice.
dog|animal|What barks and wags its tail?|I wag my tail when you come home, and I bark at the door.
pig|animal|What says oink?|I am pink, I say oink, and I love mud.
cow|animal|What gives us milk?|I eat grass all day, and I give you milk.
rabbit|animal|What has long ears and hops?|I have long ears, I hop, and I love carrots.
bed|furniture|What do you sleep in?|I have a pillow and a blanket, and you visit me every night.
box|home|What can you pack things in?|I have a lid and four sides, and I can hold your toys.
bag|clothes|What do you carry your books to school in?|I ride on your back, and I carry your books.
pen|school|What do you write with?|I am full of ink, and words come out of me.
pan|kitchen|What do you fry an egg in?|I have a long handle, and I get very hot on the cooker.
sock|clothes|What goes on your foot before your shoe?|I come in a pair, and one of us always gets lost.
shoe|clothes|What do you wear on your foot to go outside?|I have a tongue, but I cannot talk. I have laces too.
chair|furniture|What do you sit on?|I have four legs and a back, but I cannot walk.
table|furniture|What do we put our plates on?|I have four legs, and your dinner sits on me.
lamp|furniture|What do you switch on when it is dark?|Press my switch, and I chase the dark away.
clock|home|What tells you the time?|I have a face and two hands, but I cannot wave.
book|school|What do you read?|I have many pages, and a story lives inside me.
spoon|kitchen|What do you eat soup with?|I am round at one end, and I help you eat your soup.
door|home|What do you open to go into a room?|Knock on me first, then push me open.
phone|home|What do you use to call someone far away?|I ring, and then you can talk to someone far away.
banana|food|Which fruit is long and yellow?|I am a long, yellow fruit. Peel me before you eat me.
orange|food|Which fruit is round and full of juice?|I am a fruit and a colour, both at once.
carrot|food|Which vegetable is orange and grows under the ground?|I am orange, I grow under the ground, and rabbits love me.
bread|food|What do you make a sandwich with?|I am baked in an oven, and I hold your sandwich together.
milk|food|What do we get from a cow?|I am white, and you pour me on your breakfast.
train|transport|What runs on rails?|I run on rails, and I stop at every station.
plane|transport|What has wings and carries people?|I have wings, but no feathers.
bell|school|What rings when school begins?|I am made of metal, and I say ding dong.
leaf|nature|What grows on a tree and falls in autumn?|I am green in spring, and I fall down in autumn.
jug|kitchen|What do you pour water from?|I have a handle and a lip, and I fill up your cup.`.split('\n').map(l => { const [w, g, use, rid] = l.split('|'); return [w, { w, g, use, rid }]; }));
  const WORDS = Object.keys(THINGS), an = w => (/^[aeiou]/.test(w) ? 'an ' : 'a ') + w;
  const GROUPS = { animal: 'animals', food: 'things to eat', kitchen: 'things in a kitchen', clothes: 'things you wear or carry', transport: 'things that take you places', furniture: 'furniture', nature: 'things that grow or are found outside' };
  /* How each capital is written, one press of an arrow for each part: direction, then the line. The box is 60 wide and 100 high. */
  const INK = { A: 'd M30 0L0 100|d M30 0L60 100|r M12 62H48', B: 'd M5 0V100|r M5 0H30|d A24 24 0 0 1 30 48|l H5|r H32|d A26 26 0 0 1 32 100|l H5', C: 'l M52 23A26 50 0 0 0 4 50|r A26 50 0 0 0 52 77', D: 'd M5 0V100|r M5 0H22|d A34 50 0 0 1 22 100|l H5', E: 'd M5 0V100|r M5 0H54|r M5 48H46|r M5 100H54', F: 'd M5 0V100|r M5 0H54|r M5 48H46', G: 'l M52 23A26 50 0 0 0 4 50|r A26 50 0 0 0 54 74|u V54|l H34', H: 'd M5 0V100|d M55 0V100|r M5 50H55', I: 'd M30 0V100', J: 'd M42 0V74|l A19 25 0 0 1 4 78', K: 'd M6 0V100|l M52 0L6 58|d M22 42L56 100', L: 'd M8 0V100|r H54', M: 'd M4 0V100|d M4 0L30 62|u L56 0|d V100', N: 'd M5 0V100|d M5 0L55 100|u V0', O: 'l M30 0A26 50 0 0 0 4 50|d A26 50 0 0 0 30 100|r A26 50 0 0 0 56 50|u A26 50 0 0 0 30 0', P: 'd M5 0V100|r M5 0H30|d A26 26 0 0 1 30 52|l H5', Q: 'l M30 0A26 50 0 0 0 4 50|d A26 50 0 0 0 30 100|r A26 50 0 0 0 56 50|u A26 50 0 0 0 30 0|d M36 72L58 102', R: 'd M5 0V100|r M5 0H30|d A26 26 0 0 1 30 52|l H5|d M26 52L56 100', S: 'l M52 18C46 2 34 0 28 0C14 0 6 10 6 24|d C6 46 54 50 54 74|l C54 92 42 100 30 100C16 100 8 94 4 80', T: 'r M2 0H58|d M30 0V100', U: 'd M6 0V66|r A24 34 0 0 0 54 66|u V0', V: 'd M2 0L30 100|u L58 0', W: 'd M0 0L15 100|u L30 30|d L45 100|u L60 0', X: 'd M4 0L56 100|d M56 0L4 100', Y: 'd M2 0L30 48|u L58 0|d M30 48V100', Z: 'r M4 0H56|d L4 100|r H56' };
  /* The order letters are usually taught in, because the first six already make many words. */
  const ORDER = 's a t p i n m d g o c k e u r h b f l j v w x y z q'.split(' '), FOR = { a: 'apple', b: 'ball', c: 'cat', d: 'dog', e: 'egg', f: 'fish', g: 'gem', h: 'hat', i: 'igloo', j: 'jug', k: 'key', l: 'leaf', m: 'moon', n: 'nest', o: 'orange', p: 'pig', q: 'queen', r: 'robot', s: 'sun', t: 'tree', u: 'umbrella', v: 'van', w: 'web', x: 'box', y: 'yo-yo', z: 'zebra' };
  const PHON = { a: 'æ', b: 'bə', c: 'k', d: 'də', e: 'ɛ', f: 'fː', g: 'ɡə', h: 'hə', i: 'ɪ', j: 'dʒə', k: 'k', l: 'lː', m: 'mː', n: 'nː', o: 'ɒ', p: 'pə', q: 'kwə', r: 'ɹə', s: 'sː', t: 'tə', u: 'ʌ', v: 'vː', w: 'wə', x: 'ks', y: 'jə', z: 'zː' };
  const DIRW = { u: 'up', d: 'down', l: 'back', r: 'across' };
  const TRICKY = `because|I wear a coat because it is cold.
friend|My friend lives next door.
people|Many people came to the party.
school|We walk to school together.
beautiful|What a beautiful sunset.
different|These two socks are different.
favourite|Blue is my favourite colour.
through|The train goes through a tunnel.
enough|Do we have enough chairs?
island|The boat reached the island.
answer|I know the answer.
believe|I believe you.
library|We borrow books from the library.
neighbour|Our neighbour has a new puppy.
knife|Cut the bread with a knife.
castle|The king lived in a castle.
weigh|How much does an elephant weigh?
science|We grew beans in science.
minute|Wait for one minute.
laugh|That joke made me laugh.`.split('\n').map(l => l.split('|'));
  const PLACES = { on: 'on', in: 'in', under: 'under', next: 'next to' }, SCENES = 'cat on box|dog in box|ball under table|cup on table|duck in boat|cat under chair|book on table|pig in bed|shoe under bed|hat on chair|robot in car|egg in pan|star on tree|snail on mushroom|bag next door|rabbit next tree|lamp on table|dog next house|bee on flower|cake on table|fish in jug|sock in bag|cow in car|bell on door'.split('|').map(s => s.split(' '));
  const scene = ([a, p, b]) => `The ${a} is ${PLACES[p]} the ${b}.`;
  const CLOZE = `The rabbit eats a ___.|carrot|chair|clock
We sleep in a ___.|bed|bus|bell
The bee sat on a ___.|flower|phone|spoon
Please open the ___.|door|moon|bread
I drink water from a ___.|cup|shoe|key
The ___ gives us milk.|cow|car|cat
We went to town on the ___.|bus|bed|leaf
At night I can see the ___.|moon|sun|bread
She reads a good ___ every night.|book|carrot|boat
Put your foot in the ___.|shoe|jug|lamp
He turned the ___ and the door opened.|key|egg|star
The plane flew above the ___.|house|spoon|sock
Grandma baked a ___ for my birthday.|cake|drum|gem
The dog hid under the ___ when it heard thunder.|table|egg|apple
It started to rain, so I opened my ___.|umbrella|orange|candle
The leaves fell off the ___ in autumn.|tree|train|pan`.split('\n').map(l => l.split('|'));
  /* Stories: level | title | pictures | sentences | question | answer | wrong | wrong */
  const STORIES = `1|The Red Hat|cat hat box|The cat has a red hat. The hat is too big. The cat puts it in a box. Now the cat has a bed!|What did the cat use the hat for?|A bed|A boat|A cake
1|Duck and the Boat|duck boat fish|Duck has a little boat. A fish jumps in. The boat is too full. Splash! They both laugh.|Who jumped into the boat?|A fish|A dog|A cow
1|Where Is My Sock?|dog sock bed|Dan has one sock. He looks on the chair. He looks in the bag. The dog has it under the bed!|Where was the sock?|Under the bed|In the bag|On the chair
1|The Big Egg|egg duck house|Pam sees a big egg. Tap, tap, tap! The egg cracks. Out comes a duck. The duck goes home with Pam.|What came out of the egg?|A duck|A frog|A star
2|The Slow Snail|snail rabbit flower|Snail wanted to see the red flower. Rabbit ran there in one minute and fell asleep. Snail walked all day and did not stop. When Rabbit woke up, Snail was already there, smelling the flower.|Why did Snail get there while Rabbit slept?|Snail kept going|Snail took the bus|Rabbit got lost
2|The Moon Cake|robot cake moon|Robot baked a round, yellow cake. The moon looked down and thought it was a baby moon. Every night the moon came closer to say hello. So Robot baked a second cake, just for the moon.|Why did the moon come closer?|It thought the cake was a baby moon|It was hungry|It wanted to play football
2|The Lost Key|key bee tree|Tola could not find the key to the garden. She looked in every pocket. Then she saw something shine in the tree. A bee was sitting on the key, keeping it safe. Tola said thank you, and gave the bee a flower.|What did Tola give the bee?|A flower|A key|A cake
2|Rain at the Picnic|umbrella bread cow|We sat on the grass with bread and juice. Suddenly, dark clouds covered the sun. Dad opened the big umbrella, and we all squeezed under it. Even a cow came to share. It was the best picnic we ever had.|How did they stay dry?|They squeezed under an umbrella|They went home|They sat in a car
3|The Lighthouse Keeper|lamp boat star|Every evening, Amara climbed the ninety steps of the lighthouse to light the great lamp. One stormy night the lamp would not start, and she could hear a ship somewhere in the dark. She grabbed every mirror she owned and placed them around one small candle. The light bounced from mirror to mirror and shone across the waves. In the morning, the captain brought her the biggest mirror he could find.|How did Amara make the small light stronger?|She used mirrors to spread it|She lit a fire on the beach|She borrowed the ship’s lamp
3|The Quiet Drum|drum tree bird|In the market there was a drum that made no sound. People laughed at it and walked past. A boy bought it with his last coin because it looked lonely. At home he turned it over and found a family of mice asleep inside. He waited until spring, when the mice moved out, and then the drum had the finest voice in town.|Why was the drum silent?|Mice were sleeping inside it|Its skin was broken|The boy had no sticks
3|The Paper Rocket|rocket moon pen|Kemi drew a rocket on a sheet of paper and wrote her name on the side. She folded it, ran up the hill, and let the wind take it. A week later a letter came from a town forty miles away. A girl there had found the rocket on her roof and had drawn a moon for it to land on. They have been writing to each other ever since.|What did the girl add?|A moon for the rocket to land on|A stamp|Her own rocket
3|Two Wells|jug tree sun|Two villages shared one well, and every summer they argued about the water. An old woman asked each village to dig where the fig trees grew greenest. Both groups laughed, but both of them dug. By the end of the week there were two new wells and nothing left to argue about. The old woman only smiled, for roots always know where water hides.|Why did she choose the greenest trees?|Green trees grow where there is water|The ground was soft there|The trees gave shade`.split('\n').map(l => { const [lv, t, pics, s, q, a, ...x] = l.split('|'); return { lv: +lv, t, pics: pics.split(' ').filter(p => WORDS.includes(p)), s: s.match(/[^.!?]+[.!?]+/g).map(x => x.trim()), q, a, x }; });
  const MEAN = `enormous|very big|very old|very loud|The enormous whale swam past.
ancient|very old|very new|very cold|They found an ancient coin.
furious|very angry|very happy|very tired|The king was furious.
fragile|easy to break|easy to lift|hard to see|Careful, that glass is fragile.
silent|making no sound|full of light|moving fast|The forest was silent.
brave|not giving in to fear|not telling the truth|not feeling well|The brave girl spoke up.
rapid|fast|round|rare|The river made a rapid turn.
delicious|tasting very good|looking very bright|costing a lot|The soup was delicious.
curious|wanting to know more|wanting to sleep|wanting to win|The curious cat opened the box.
vanish|to disappear|to shout|to grow|The rabbit seemed to vanish.
generous|happy to share|quick to forget|slow to speak|Our generous neighbour gave us mangoes.
reluctant|not really wanting to|not able to hear|not very far|He was reluctant to leave.
abundant|more than enough|almost none|badly made|Fish were abundant in the lake.
conceal|to hide|to open|to carry|She tried to conceal the present.
weary|very tired|very clean|very clever|The weary travellers sat down.
persuade|to get someone to agree|to follow someone|to copy someone|I will persuade her to come.`.split('\n').map(l => l.split('|'));

  /* ---------- What the voice says around the lessons ---------- */
  const SAY = {
    go: ['Watch this.', 'Now you try.', 'Your turn.', 'Let’s look again.', 'Let’s count together.', 'How many can you see?', 'How many altogether?', 'How many are left?', 'How many in each group?', 'What is the answer?', 'Which number is missing?', 'Count them one by one.', 'Put them together.', 'Now count them all.', 'Take some away.', 'Count what is left.', 'First, fill up the ten.', 'Then add the rest.', 'Hop back along the line.', 'Hop forward along the line.', 'Ten ones make one ten.', 'Add the ones first.', 'Now add the tens.', 'Every group has the same number.', 'Count in groups.', 'Share them out, one at a time.', 'Everybody gets the same.', 'All the parts are the same size.', 'The whole bar is the total.', 'Take away the part we know.', 'Ten equal parts. Each part is ten percent.', 'Which part is coloured?', 'Press OK to put one in.', 'Press OK to take one away.', 'Press OK to make a group.', 'Press OK to share one.', 'Choose Done when you are ready.', 'That is too many.', 'Not enough yet.', 'plus', 'take away', 'times', 'equals'],
    abc: ['Watch how we write it.', 'Now write it with the arrows.', 'Find the letter', 'Which letter makes this sound?', 'Which small letter matches?', 'What does it start with?', 'Which letter comes next?', 'Which letter is missing?', 'You wrote it!', 'It says', ...Object.values(DIRW)],
    spell: ['Build the word.', 'Which letter is missing?', 'Listen, then spell it.', 'Say the sounds, then the word.'],
    read: ['Read the word. Which picture is it?', 'Which word goes with the picture?', 'Read the sentence. Which picture is right?', 'Which word fits?', 'Read the story.', 'What does this word mean?', 'Let’s read it together.'],
    things: ['Can you find it?', 'Listen to the riddle.', 'What is it called?', 'Which one belongs with these?'],
    yes: ['Yes!', 'That’s it!', 'Exactly.', 'Well spotted.', 'Right!', 'Lovely work.', 'You did it!', 'Super!'],
    no: ['Not that one. Try again.', 'Nearly. Have another look.', 'Good try. Let me show you.', 'Now you know.'],
    end: ['Brilliant', 'Well done', 'Nice work', 'Good try', 'You reached a new level!', 'New family high score!', 'Your best score yet!']
  };
  const FR = [[1, 2, 'one half'], [1, 3, 'one third'], [2, 3, 'two thirds'], [1, 4, 'one quarter'], [3, 4, 'three quarters'], [1, 5, 'one fifth'], [2, 5, 'two fifths'], [3, 5, 'three fifths'], [4, 5, 'four fifths'], [1, 6, 'one sixth'], [5, 6, 'five sixths'], [3, 8, 'three eighths'], [5, 8, 'five eighths'], [7, 8, 'seven eighths']];
  const eq = { '+': (a, b) => `${a} plus ${b} equals ${a + b}.`, '−': (a, b) => `${a} take away ${b} leaves ${a - b}.`, '×': (a, b) => `${a} times ${b} equals ${a * b}.`, '÷': (a, b) => `${a} divided by ${b} equals ${a / b}.` }, ask = { '+': 'plus', '−': 'take away', '×': 'times', '÷': 'divided by' }, whatIs = (a, s, b) => `What is ${a} ${ask[s]} ${b}?`;
  /* Every line to record: [pack, text, phonemes or nothing, voice] */
  function lines(W, LIST) {
    const o = [], add = (p, t, ph, v) => o.push([p, t, ph, v]), R = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
    for (const n of R(0, 120)) add('core', String(n)); for (const n of [125, 144, 150, 160, 180, 200, 500, 1000]) add('core', String(n));
    for (const k of ['yes', 'no', 'end']) SAY[k].forEach(t => add('core', /\w$/.test(t) ? t + '.' : t)); for (const g of LIST) add('core', g.n + '.'); ['Your turn.', 'Get ready.', 'Everyone wins!', 'It is a tie!', 'We have a winner!', 'Time is up.'].forEach(t => add('core', t));
    SAY.go.forEach(t => add('math', t));
    for (const a of R(1, 19)) for (const b of R(1, 20 - a)) { add('math', eq['+'](a, b)); add('math', whatIs(a, '+', b)); }
    for (const a of R(2, 20)) for (const b of R(1, a - 1)) { add('math', eq['−'](a, b)); add('math', whatIs(a, '−', b)); }
    for (const a of R(2, 12)) for (const b of R(2, 12)) { add('math', eq['×'](a, b)); add('math', whatIs(a, '×', b)); add('math', eq['÷'](a * b, b)); add('math', whatIs(a * b, '÷', b)); }
    for (const a of R(2, 6)) for (const b of R(2, 6)) { add('math', `${a} groups of ${b}.`); add('math', `${b} each.`); }
    for (const [, , t] of FR) { add('math', t + '.'); }
    for (const w of WORDS) { add('words', w + '.'); add('words', `Where is the ${w}?`); add('words', THINGS[w].use); add('words', THINGS[w].rid); add('words', `It is ${an(w)}.`); }
    Object.values(GROUPS).forEach(g => add('words', `These are ${g}.`)); SAY.things.concat(SAY.spell).forEach(t => add('words', t)); TRICKY.forEach(([w, s]) => { add('words', w + '.'); add('words', s); });
    for (const l of 'abcdefghijklmnopqrstuvwxyz') { add('words', `letter ${l}`, null, 0); add('words', `sound ${l}`, PHON[l]); if (WORDS.includes(FOR[l])) add('words', l === 'x' ? 'X is at the end of box.' : `${l.toUpperCase()} is for ${FOR[l]}.`); }
    SAY.abc.forEach(t => add('words', t));
    SAY.read.forEach(t => add('read', t)); SCENES.forEach(s => add('read', scene(s))); CLOZE.forEach(([s, a]) => add('read', s.replace('___', a))); STORIES.forEach(s => { add('read', s.t + '.', null, 1); s.s.forEach(x => add('read', x, null, 1)); add('read', s.q); add('read', s.a + '.'); }); MEAN.forEach(([w, m, , , s]) => { add('read', w + '.'); add('read', s); add('read', `${w} means ${m}.`); });
    for (const h of R(1, 12)) { const N = ['', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve'], nx = h % 12 + 1; add('time', `${h} o’clock.`); add('time', `Half past ${N[h]}.`); add('time', `Quarter past ${N[h]}.`); add('time', `Quarter to ${N[nx]}.`); for (const m of R(1, 11)) add('time', `${N[h]} ${m === 1 ? 'oh five' : m * 5}.`); }
    ['What time is it?', 'The short hand shows the hour.', 'The long hand shows the minutes.', 'Count in fives.', 'Which one comes next?', 'Which number comes next?', 'Look for the part that repeats.', 'Which one does not belong?', 'Bring the robot to the gem.', 'Pay with coins.', 'Pay for both.', 'Give the change.', 'Watch and listen.', 'Not quite. Listen once more.', 'It doubles each time.', 'It goes up by one more each time.', 'These are square numbers.', 'Each number is the two before it, added together.', 'These are prime numbers.'].forEach(t => add('time', t));
    for (const n of R(2, 9)) { add('time', `It goes up by ${n} each time.`); add('time', `It goes down by ${n} each time.`); } for (const m of [2, 3]) for (const p of R(1, 3)) add('time', `Times ${m}, then add ${p}.`); for (const n of R(2, 30)) add('time', `It costs ${n}.`); for (const n of [20, 50]) add('time', `You get ${n}.`);
    for (const m of [10, 15, 20, 25, 35, 45, 50, 70]) add('time', `What time will it be in ${m} minutes?`); for (const g of ['animals', 'things to ride in', 'things to eat', 'square numbers', 'prime numbers', ...W.kinds.split('\n').map(l => l.split('|')[0]), ...R(2, 10).map(n => `in the ${n} times table`)]) add('time', `The others are ${g}.`);
    W.quiz.trim().split('\n').forEach(l => { const [, q, , , , , f] = l.split('|'); add('quiz', q); add('quiz', f); });
    Object.values(W.talk).forEach(t => t.split('|').forEach(x => add('family', x))); W.know.split('\n').forEach(l => add('family', l.split('|')[0])); W.dance.split('|').forEach(x => add('family', x + '.')); Object.values(W.five).forEach(t => t.split('|').forEach(x => add('family', 'Five ' + x + '.'))); W.story.open.split('|').concat(W.story.link.split('|'), 'And in the end…').forEach(x => add('family', x, null, 1));
    ['Everyone else, close your eyes while the answer is chosen.', 'Everyone else, close your eyes. When they are closed, show the card.', 'Freeze!', 'Eyes open! Now everyone guesses.', 'Up the ladder!', 'Down the slide!', 'Name five things. The others count.', 'Act it out. No words and no sounds.', 'Draw it on paper. No letters or numbers.', 'Describe it without saying any word on the card.', 'What should this story be called?', ...[45, 35, 30].map(t => `Name five things in ${t} seconds. The others count.`)].forEach(x => add('family', x));
    (window.VelaMaking?.lines() || []).forEach(t => add('making', t));
    const seen = new Set; return o.filter(([, t]) => !seen.has(norm(t)) && seen.add(norm(t)));
  }
  const norm = t => String(t).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9%]+/g, ' ').trim();

  /* ---------- Look ---------- */
  const css = `
.gm .stg{position:relative;isolation:isolate;width:78rem;height:24rem;border-radius:2rem;background:#ffffffa8;box-shadow:inset 0 0 0 .18rem #ffffffb0}.gm .stg>*{position:absolute;left:0;top:0;will-change:transform}.gm .stg .ty{width:var(--s,6rem);transition:transform .42s var(--e),opacity .3s}
.gm .mat{border-radius:2rem;background:#ffffff8c;box-shadow:inset 0 0 0 .22rem #fff}.gm .mat.drk{background:#1b3a5226;box-shadow:inset 0 0 0 .18rem #fff9}.gm .tag{min-width:3.4rem;height:3.4rem;padding:0 .8rem;border-radius:9rem;background:#fff;color:#16324a;display:grid;place-items:center;font:700 2.1rem/1 Outfit,sans-serif;box-shadow:0 .25rem .7rem #0003;box-sizing:border-box}
.gm .eqn{display:flex;gap:1rem;align-items:center;justify-content:center;font:700 4.6rem/1 Outfit,sans-serif;letter-spacing:-.02em;min-height:5rem;font-variant-numeric:tabular-nums}.gm .eqn i{font-style:normal;opacity:.18;transition:opacity .25s,transform .3s var(--e);transform:scale(.8)}.gm .eqn i.on{opacity:1;transform:none}.gm .eqn i.q{min-width:5.4rem;height:5.4rem;padding:0 .7rem;box-sizing:border-box;border-radius:1.2rem;box-shadow:inset 0 0 0 .22rem currentColor;display:grid;place-items:center;opacity:1;transform:none}
.gm .les{position:absolute;inset:5.6rem 3rem 2rem;display:flex;flex-direction:column;align-items:center;justify-content:space-between;text-align:center}.gm .les>h2{min-height:3.1rem}.gm .les .an{position:relative;z-index:2}
.gm .cel{width:4.5rem;height:4.5rem;border-radius:.9rem;background:#ffffff80;box-shadow:inset 0 0 0 .14rem #fff}.gm .rod{width:1.9rem;height:19rem;border-radius:.6rem;background:repeating-linear-gradient(0deg,#e2452f 0 1.75rem,#b8321f 1.75rem 1.9rem);transition:transform .5s var(--e),opacity .3s}.gm .rod.blu{background:repeating-linear-gradient(0deg,#2f7fd0 0 1.75rem,#1e5a99 1.75rem 1.9rem)}.gm .one{width:1.9rem;height:1.9rem;border-radius:.5rem;background:#ff8a5c;box-shadow:inset 0 0 0 .14rem #fff6;transition:transform .45s var(--e),opacity .3s}.gm .one.blu{background:#5aa9ee}
.gm .lin{height:.4rem;background:#16324a;border-radius:1rem}.gm .num{width:3.4rem;text-align:center;font:650 1.8rem/1 Outfit,sans-serif;color:#16324a}.gm .num.on{color:#e2452f;font-weight:800}
.gm .wd{display:flex;flex-wrap:wrap;gap:.2em .32em;justify-content:center;font:650 3rem/1.35 Outfit,sans-serif;letter-spacing:-.01em;max-width:62rem}.gm .wd span{border-radius:.3em;padding:0 .12em;transition:background .15s}.gm .wd span.on{background:#ffd25e}.gm .wd.s{font-size:2.05rem;font-weight:550}
.gm .scn_{position:relative;width:17rem;height:14rem;border-radius:1.4rem;background:linear-gradient(#e8f6fb 66%,#cfe9b8 66%);overflow:hidden;display:block}.gm .o.pc{padding:0;overflow:hidden}.gm .scn_ .ty{position:absolute;left:0;top:0;width:8rem}
.gm .ltr{font:700 13rem/1 Outfit,sans-serif}.gm .ink_{width:16rem;height:25rem;overflow:visible}.gm .ink_ path{fill:none;stroke-width:13;stroke-linecap:round;stroke-linejoin:round}.gm .ink_ .g{stroke:#ffffffb0}.gm .ink_ .w{stroke:var(--pen,#e2452f)}
.gm .gd{position:absolute;left:1.6rem;bottom:1.2rem;width:9rem;transform-origin:50% 100%;pointer-events:none}.gm .gd.tk{animation:gtk .5s ease-in-out infinite alternate}@keyframes gtk{to{transform:translateY(-.5rem) scale(1.03,.98) rotate(2deg)}}`;

  /* ---------- Moving things about: every movement is one transform, which even a small TV chip does without effort ---------- */
  function stage(c, el) {
    const at = new Map; const put = (e, x, y, k = 1) => { at.set(e, [x, y, k]); e.style.transform = c.U(`translate(${x}rem,${y}rem) scale(${k})`); };
    const make = (h, x, y, k) => { const d = document.createElement('template'); d.innerHTML = c.U(h.trim()); const e = d.content.firstChild; el.append(e); put(e, x, y, k); return e; };
    return {
      put, make, el, add(t, x, y, s = 6) { const e = make(c.toy(t), x, y); e.style.setProperty('--s', c.U(s + 'rem')); return e; },
      pop(e) { const [x, y, k] = at.get(e), T = (s, d = 0) => c.U(`translate(${x}rem,${y - d}rem) scale(${s * k})`); e.animate([{ transform: T(1) }, { transform: T(1.22, 1.1), offset: .4 }, { transform: T(1) }], { duration: 330, easing: 'ease-out' }); },
      drop(e) { const [x, y, k] = at.get(e); e.animate([{ transform: c.U(`translate(${x}rem,${y - 7}rem) scale(${k})`), opacity: 0 }, { transform: c.U(`translate(${x}rem,${y}rem) scale(${k * 1.06},${k * .92})`), opacity: 1, offset: .7 }, { transform: c.U(`translate(${x}rem,${y}rem) scale(${k})`) }], { duration: 380, easing: 'ease-in' }); },
      hop(e, x, y, h = 5, ms = 420) { const [a, b, k] = at.get(e); e.style.transition = 'none'; put(e, x, y, k); e.animate([{ transform: c.U(`translate(${a}rem,${b}rem)`) }, { transform: c.U(`translate(${(a + x) / 2}rem,${Math.min(b, y) - h}rem)`), easing: 'ease-in' }, { transform: c.U(`translate(${x}rem,${y}rem)`) }], { duration: ms, easing: 'ease-out' }); },
      away(e) { const [x, y] = at.get(e); put(e, x + 9, y - 15, .4); e.style.opacity = 0; }
    };
  }
  /* The biggest size at which n things fit a space, and how many go in each row. */
  const fit = (n, W, H, cap) => { let b = [0, 1]; for (let k = 1; k <= n; k++) { const z = Math.min(cap, W / k - .3, H / Math.ceil(n / k) - .3); if (z > b[0] + .01) b = [z, k]; } return b; };
  const block = (n, W, H, cap) => { const [s, k] = fit(n, W, H, cap), rows = Math.ceil(n / k); return { s, at: Array.from({ length: n }, (_, i) => { const y = i / k | 0, m = Math.min(k, n - y * k); return [(W - m * (s + .3)) / 2 + i % k * (s + .3) + .15, (H - rows * (s + .3)) / 2 + y * (s + .3) + .15]; }) }; };
  const row = (n, W, s, gap = .5) => { const per = n <= 10 ? n : Math.ceil(n / 2), g = Math.min(s + gap, W / per); return Array.from({ length: n }, (_, i) => { const r = i / per | 0, m = Math.min(per, n - r * per); return [(W - g * m) / 2 + (g - s) / 2 + g * (i % per), r * (s + .4)]; }); };

  /* ---------- The demonstrations. Each plays on an empty stage and ends with the finished picture. ---------- */
  const eqn = (...x) => `<div class="eqn">${x.map(v => `<i class="${v === '?' ? 'q' : ''}">${v}</i>`).join('')}</div>`;
  const DEMO = {
    async count(c, S, { n, t }) { const z = n < 6 ? 12 : 7, p = row(n, 74, z, n < 6 ? 2 : .5), e = []; for (let i = 0; i < n; i++) { const x = S.add(t, p[i][0] + 2, n < 6 ? 6 : 9, z); S.drop(x); e.push(x); c.fx('n' + Math.min(i, 9)); await c.talk(String(i + 1), 520); } return e; },
    async add(c, S, { a, b, t }) {
      const s = Math.min(9, 72 / (a + b) - .4, 32 / Math.max(a, b) - .4), L = row(a, 32, s, .3), R = row(b, 32, s, .3), y = 12.5 - s / 2; S.make('<div class="mat" style="width:34rem;height:12rem"></div>', 2, 6.5); S.make('<div class="mat" style="width:34rem;height:12rem"></div>', 42, 6.5); const e = [];
      const g = async (n, P, x, k) => { const T = S.make('<span class="tag">0</span>', x + 15, 1.6); for (let i = 0; i < n; i++) { const o = S.add(t, x + 1 + P[i][0], y + P[i][1], s); S.drop(o); e.push(o); T.textContent = i + 1; c.fx('n' + i); await c.sleep(230); } c.lit(k); await c.talk(String(n), 450); };
      await g(a, L, 2, 0); c.lit(1); await c.talk('plus', 300); await g(b, R, 42, 2); await c.talk('Put them together.', 700, 1);
      S.el.querySelectorAll('.mat,.tag').forEach(x => x.style.opacity = 0); const A = row(a + b, 70, s, .3).map(p => [p[0], 0]); c.fx('whoosh'); e.forEach((o, i) => S.put(o, 4 + A[i][0], y + A[i][1])); await c.sleep(600);
      for (let i = 0; i < e.length; i++) { S.pop(e[i]); c.fx('n' + Math.min(i, 9)); await c.talk(String(i + 1), 330); } c.lit(3); c.lit(4); c.fx('good'); await c.talk(eq['+'](a, b), 1500, 1); return e;
    },
    async sub(c, S, { a, b, t }) {
      const s = Math.min(9, 72 / a - .4), P = row(a, 72, s, .3), e = P.map(p => S.add(t, 3 + p[0], 12 - s / 2, s)); e.forEach(o => S.drop(o)); c.lit(0); await c.talk(String(a), 700); c.lit(1); await c.talk('take away', 500); c.lit(2); await c.talk(String(b), 500);
      for (let i = 0; i < b; i++) { S.away(e.pop()); c.fx('whoosh'); await c.talk(String(i + 1), 560); } await c.talk('Count what is left.', 700, 1); for (let i = 0; i < e.length; i++) { S.pop(e[i]); c.fx('n' + Math.min(i, 9)); await c.talk(String(i + 1), 340); } c.lit(3); c.lit(4); c.fx('good'); await c.talk(eq['−'](a, b), 1500, 1); return e;
    },
    async ten(c, S, { a, b }) { // two ten frames: fill the first one up
      const cell = i => [(i < 10 ? 10 : 42) + i % 5 * 5, 6 + (i % 10 / 5 | 0) * 5]; for (let i = 0; i < 20; i++) S.make('<div class="cel"></div>', ...cell(i)); const put = (t, i, x, y) => { const e = S.add(t, x ?? cell(i)[0] + .1, y ?? cell(i)[1] + .1, 4.3); return e; };
      for (let i = 0; i < a; i++) { S.drop(put('apple', i)); c.fx('n' + i % 10); await c.sleep(90); } c.lit(0); await c.talk(String(a), 500); c.lit(1); await c.talk('plus', 300); const w = []; for (let i = 0; i < b; i++) { w.push(put('orange', 0, 39 - b * 2.2 + i * 4.5, 18.4)); S.drop(w[i]); } c.lit(2); await c.talk(String(b), 600);
      await c.talk('First, fill up the ten.', 900, 1); let i = a; for (const e of w) { if (i === 10) { c.fx('good'); await c.talk('Then add the rest.', 900, 1); } S.put(e, cell(i)[0] + .1, cell(i)[1] + .1); c.fx('n' + i % 10); await c.talk(String(++i), 480); } c.lit(3); c.lit(4); c.fx('good'); await c.talk(eq['+'](a, b), 1500, 1);
    },
    async line(c, S, { a, b, up }) { // a rabbit hops along the number line
      const N = 20, x = n => 3.5 + n * 3.5; S.make(`<div class="lin" style="width:${N * 3.5}rem"></div>`, 3.7, 17); const no = Array.from({ length: N + 1 }, (_, n) => S.make(`<span class="num">${n}</span>`, x(n) - 1.5, 18.6)); const r = S.add('rabbit', x(a) - 2.6, 11, 5.6), on = n => no.forEach((e, i) => e.classList.toggle('on', i === n)); on(a); c.lit(0); await c.talk(String(a), 700); c.lit(1); c.lit(2);
      await c.talk(up ? 'Hop forward along the line.' : 'Hop back along the line.', 900, 1); let n = a; for (let i = 1; i <= b; i++) { n += up ? 1 : -1; S.hop(r, x(n) - 2.6, 11); c.fx('boing'); const T = S.make(`<span class="tag" style="transform-origin:50% 50%">${i}</span>`, x(n) - 1.7 + (up ? -1.7 : 1.7), 5.6, .72); S.drop(T); await c.talk(String(i), 560); on(n); } c.lit(3); c.lit(4); c.fx('good'); await c.talk(eq[up ? '+' : '−'](a, b), 1500, 1);
    },
    async tens(c, S, { a, b }) { // rods of ten and single ones
      const ta = a / 10 | 0, oa = a % 10, tb = b / 10 | 0, ob = b % 10, rod = (x, y, k) => S.make(`<div class="rod ${k}"></div>`, x, y), one = (x, y, k) => S.make(`<div class="one ${k}"></div>`, x, y); S.make('<div class="mat" style="width:44rem;height:22.5rem"></div>', 1, 1); S.make('<div class="mat" style="width:29rem;height:22.5rem"></div>', 47.5, 1);
      const R = [], O = []; for (let i = 0; i < ta; i++) R.push(rod(3 + i * 2.6, 2.6, '')); for (let i = 0; i < oa; i++) O.push(one(50, 18.6 - i * 2.1, '')); c.lit(0); await c.talk(String(a), 900); for (let i = 0; i < tb; i++) R.push(rod(30 + i * 2.6, 2.6, 'blu')); for (let i = 0; i < ob; i++) O.push(one(56, 18.6 - i * 2.1, 'blu')); c.lit(1); await c.talk('plus', 350); c.lit(2); await c.talk(String(b), 900);
      await c.talk('Add the ones first.', 800, 1); O.forEach((e, i) => S.put(e, i < 10 ? 53 : 59, 20.6 - i % 10 * 2.0)); c.fx('whoosh'); await c.talk(String(oa + ob), 900);
      if (oa + ob >= 10) { await c.talk('Ten ones make one ten.', 1000, 1); O.slice(0, 10).forEach(e => { e.style.opacity = 0; }); const n = rod(53, 2.6, ''); c.fx('good'); await c.sleep(450); S.put(n, 3 + ta * 2.6, 2.6); R.splice(ta, 0, n); await c.sleep(500); O.slice(10).forEach((e, i) => S.put(e, 53, 20.6 - i * 2)); }
      await c.talk('Now add the tens.', 800, 1); R.forEach((e, i) => S.put(e, 3 + i * 2.6 + (i > 4 ? 1 : 0), 2.6)); c.fx('whoosh'); await c.sleep(500); for (let i = 0; i < R.length; i++) { c.fx('n' + i % 10); await c.talk(String((i + 1) * 10), 380); } c.lit(3); c.lit(4); c.fx('good'); await c.talk([String(a), 'plus', String(b), 'equals', String(a + b)], 1600, 1);
    },
    async groups(c, S, { a, b, t }) { // a groups of b
      const per = a > 5 ? Math.ceil(a / 2) : a, w = Math.min(25, 76 / per), h = a > 5 ? 11 : 21, B = block(b, w - 2.4, h - 1.4, 8);
      for (let g = 0; g < a; g++) { const x = (78 - w * per) / 2 + g % per * w, y = (g / per | 0) * (h + 1) + (a > 5 ? .5 : 1.5); S.make(`<div class="mat" style="width:${w - 1}rem;height:${h}rem"></div>`, x, y); for (const [u, v] of B.at) S.drop(S.add(t, x + .7 + u, y + .7 + v, B.s)); c.fx('n' + Math.min(g, 9)); if (!g) { await c.talk(`${a} groups of ${b}.`, 1200, 1); await c.talk('Count in groups.', 600, 1); } await c.talk(String((g + 1) * b), 620); } [0, 1, 2, 3, 4].forEach(c.lit); c.fx('good'); await c.talk(eq['×'](a, b), 1500, 1);
    },
    async share(c, S, { a, b, t }) { // a things for b plates
      const w = 76 / b, each = a / b, B = block(each, w - 2.6, 11.6, 6), P = block(a, 74, 9.6, B.s), e = P.at.map(p => S.add(t, 2 + p[0], .4 + p[1], B.s)), k_ = P.s / B.s; e.forEach((x, i) => { x.style.transformOrigin = '0 0'; S.put(x, 2 + P.at[i][0], .4 + P.at[i][1], k_); }); for (let g = 0; g < b; g++) S.make(`<div class="mat" style="width:${w - 1.4}rem;height:12.6rem;z-index:-1"></div>`, 1 + g * w, 10.7); c.lit(0); await c.talk(String(a), 800); c.lit(1); c.lit(2); await c.talk('Share them out, one at a time.', 1100, 1);
      for (let i = 0; i < a; i++) { const g = i % b, k = i / b | 0; S.put(e[a - 1 - i], 1.6 + g * w + B.at[k][0], 11.2 + B.at[k][1], 1); c.fx('n' + k % 10); await c.sleep(Math.max(130, 330 - a * 8)); } await c.talk('Everybody gets the same.', 900, 1); c.lit(3); c.lit(4); c.fx('good'); await c.talk(eq['÷'](a, b), 1500, 1);
    },
    async part(c, S, { n, d }) { const e = S.make(pie(d, 0), 27, 0); await c.talk('All the parts are the same size.', 1000, 1); for (let i = 1; i <= n; i++) { e.querySelectorAll('path')[i - 1].setAttribute('fill', '#ff8a3c'); c.fx('n' + i); await c.talk(String(i), 420); } c.fx('good'); await c.talk(FR.find(f => f[0] === n && f[1] === d)[2] + '.', 1000, 1); },
    async miss(c, S, { a, b }) { [0, 1, 3, 4].forEach(c.lit); // a × ? = b drawn as one long bar cut into equal parts
      const n = b / a, w = 70 / a; const T = S.make(`<div class="mat" style="width:70rem;height:6rem;display:grid;place-items:center;font:700 3rem Outfit,sans-serif;color:#16324a">${b}</div>`, 4, 2); S.drop(T); await c.talk('The whole bar is the total.', 1000, 1); for (let i = 0; i < a; i++) { S.drop(S.make(`<div class="mat" style="width:${w - .4}rem;height:6rem;background:#ffd25e;display:grid;place-items:center;font:700 2.4rem Outfit,sans-serif;color:#16324a">?</div>`, 4 + i * w, 9)); c.fx('n' + i); await c.sleep(170); } await c.talk('All the parts are the same size.', 900, 1); S.el.querySelectorAll('.mat').forEach((e, i) => { if (i) e.textContent = n; }); c.fx('good'); await c.talk(eq['÷'](b, a), 1500, 1);
    }
  };
  const pie = (d, n) => `<svg viewBox="-52 -52 104 104" style="width:24rem;height:24rem">${Array.from({ length: d }, (_, i) => { const p = k => { const a = k / d * 2 * Math.PI - Math.PI / 2; return `${(Math.cos(a) * 48).toFixed(2)} ${(Math.sin(a) * 48).toFixed(2)}`; }; return `<path d="M0 0L${p(i)}A48 48 0 ${d < 2 ? 1 : 0} 1 ${p(i + 1)}Z" fill="${i < n ? '#ff8a3c' : '#fff4dc'}" stroke="#16324a" stroke-width="1.600" stroke-linejoin="round"/>`; }).join('')}</svg>`;

  /* ---------- Count On ---------- */
  const COUNT = ['Counting to 5', 'Counting to 10', 'Putting together', 'Taking away', 'Adding past ten', 'Hopping back', 'Tens and ones', 'Equal groups', 'Fair shares', 'Times tables', 'Fractions', 'Missing numbers'];
  function count(c) {
    const { between: r, pick, choices, near, mix } = c, T = () => pick('apple egg star duck fish cake ball bee car flower carrot orange shoe cat snail balloon'.split(' ')), L = c.L;
    /* A question: what the child sees, the sum, the choices, and which demonstration explains it. */
    const Q = () => {
      const t = T(), one = (a, s, b, ans, d, o, x = {}) => ({ a, s, b, ans, t, d, o, say: whatIs(a, s, b), k: a + s + b, ...x });
      if (L < 3) { const n = L < 2 ? r(1, 5) : r(3, 10); return { n, t, ans: n, d: 'count', o: choices(n, near(n, 2, 1), 3).sort((a, b) => a - b), say: 'How many can you see?', k: 'c' + n + t }; }
      if (L === 3) { const a = r(1, 6), b = r(1, Math.min(5, 10 - a)); return one(a, '+', b, a + b, 'add', choices(a + b, near(a + b, 2, 1), 3)); }
      if (L === 4) { const a = r(3, 10), b = r(1, Math.min(5, a - 1)); return one(a, '−', b, a - b, 'sub', choices(a - b, near(a - b, 2, 0), 3)); }
      if (L === 5) { const a = r(6, 9), b = r(11 - a, 9); return one(a, '+', b, a + b, 'ten', choices(a + b, [a + b + 1, a + b - 1, a + b - 10 || 10, 10], 4)); }
      if (L === 6) { const a = r(9, 20), b = r(2, Math.min(9, a - 1)); return one(a, '−', b, a - b, 'line', choices(a - b, near(a - b, 3), 4)); }
      if (L === 7) { const a = r(12, 58), b = r(11, 39), n = a + b; return one(a, '+', b, n, 'tens', choices(n, [n + 10, n - 10, n + 1, n - 1], 4), { say: [String(a), 'plus', String(b)] }); }
      if (L === 8) { const a = r(2, 5), b = pick([2, 3, 4, 5, 6]); return one(a, '×', b, a * b, 'groups', choices(a * b, [a * (b + 1), a * (b - 1), a + b, a * b + 1], 4)); }
      if (L === 9) { const b = r(2, 4), q = r(2, 6); return one(b * q, '÷', b, q, 'share', choices(q, near(q, 3, 1), 4)); }
      if (L === 10) { const a = r(3, 12), b = r(3, 12); if (r(0, 1)) return one(a * b, '÷', b, a, a * b <= 30 && b < 6 ? 'share' : 'miss', choices(a, near(a, 3, 1), 4)); return one(a, '×', b, a * b, a < 7 && b < 10 ? 'groups' : '', choices(a * b, [a * (b + 1), a * (b - 1), (a + 1) * b, a * b + 10], 4)); }
      if (L === 11) { const f = pick(FR); return { n: f[0], den: f[1], ans: f[0] + '/' + f[1], d: 'part', o: choices(f[0] + '/' + f[1], [f[1] - f[0] + '/' + f[1], f[0] + '/' + (f[1] + 1), f[1] + '/' + (f[0] + f[1]), f[0] + 1 + '/' + f[1]], 4), say: 'Which part is coloured?', k: f + '' }; }
      const a = r(3, 9), n = r(3, 9); return { a, b: a * n, ans: n, d: 'miss', o: choices(n, near(n, 3, 1), 4), say: 'Which number is missing?', eq: [a, '×', '?', '=', a * n], k: a + 'm' + n };
    };
    const sum = q => q.eq || (q.s ? [q.a, q.s, q.b, '=', '?'] : null), arg = q => ({ a: q.a, b: q.b, n: q.n, d: q.den, t: q.t });
    const see = (S, q) => { // the still picture for a question, so there is always something to count
      if (q.d === 'count') { const z = q.n < 6 ? 12 : 7, p = row(q.n, 74, z, q.n < 6 ? 2 : .5); p.forEach(([x]) => S.add(q.t, x + 2, q.n < 6 ? 6 : 9, z)); } else if (L === 3) { const s = Math.min(9, 32 / Math.max(q.a, q.b) - .4), A = row(q.a, 32, s, .3), B = row(q.b, 32, s, .3), y = 12.5 - s / 2; [2, 42].forEach(x => S.make('<div class="mat" style="width:34rem;height:12rem"></div>', x, 6.5)); A.forEach(p => S.add(q.t, 3 + p[0], y, s)); B.forEach(p => S.add(q.t, 43 + p[0], y, s)); }
      else if (L === 4) { const s = Math.min(9, 72 / q.a - .4), P = row(q.a, 72, s, .3); P.forEach((p, i) => { const e = S.add(q.t, 3 + p[0], 12 - s / 2, s); if (i >= q.a - q.b) e.style.opacity = .28; }); } else if (q.d === 'part') S.make(pie(q.den, q.n), 27, 0);
    };
    const small = q => L > 4 && q.d !== 'part';
    c.lesson({ names: COUNT, Q, watch: async (S, q) => { await DEMO[q.d](c, S, arg(q)); }, see, sum, small, canWatch: q => !!q.d, did: q => q.s && (q.s !== '+' || q.a + q.b <= 20) && (q.s !== '−' || q.a <= 20) ? eq[q.s](q.a, q.b) : L < 3 ? String(q.ans) : q.den ? FR.find(f => f[0] + '/' + f[1] === q.ans)[2] + '.' : null, hands: L <= 4 || L === 8 || L === 9 ? hands : null });
    /* Doing it: put in, take out, make groups or share, one press at a time. */
    function hands(done) {
      const q = Q(), t = q.t, mode = L < 3 ? 'put' : L === 3 ? 'more' : L === 4 ? 'less' : L === 8 ? 'group' : 'share', goal = mode === 'put' ? q.n : q.b, goalG = mode === 'group' ? q.a : goal, name = goal === 1 ? t : t === 'fish' ? 'fish' : t + (t === 'box' ? 'es' : 's');
      const title = { put: `Put ${q.n} ${q.n === 1 ? t : name} in`, more: `There ${q.a === 1 ? 'is' : 'are'} ${q.a}. Put in ${q.b} more`, less: `There are ${q.a}. Take ${q.b} away`, group: `Make ${q.a} groups of ${q.b}`, share: `Share ${q.a} between ${q.b}` }[mode], tell = { put: 'Press OK to put one in.', more: 'Press OK to put one in.', less: 'Press OK to take one away.', group: 'Press OK to make a group.', share: 'Press OK to share one.' }[mode];
      let n = 0; const it = [], S = c.scene(title, sum(q), `${c.bt('act', { put: 'Put one in', more: 'Put one in', less: 'Take one away', group: 'Make a group', share: 'Share one' }[mode], 'go', 'data-f')}${mode === 'share' ? '' : c.bt('un', 'Undo')}${c.bt('ok', 'Done')}`, {
        act() {
          if (mode === 'less') { if (!it.length) return; S.away(it.pop()); n++; c.fx('whoosh'); } else if (mode === 'share') { if (n >= q.a) return; place(n++); c.fx('n' + ((n - 1) / q.b | 0) % 10); if (n === q.a) c.focus('ok'); }
          else if (mode === 'group') { if (n >= 6) return; const w = 12.6, x = 1 + n * w; const m = S.make(`<div class="mat" style="width:${w - .8}rem;height:15rem"></div>`, x, 5); S.drop(m); const g = [m]; for (let i = 0; i < q.b; i++) { const e = S.add(t, x + .7 + i % 2 * 5.3, 6 + (i / 2 | 0) * 4.7, 4.5); S.drop(e); g.push(e); } it.push(g); n++; c.fx('n' + n); }
          else { if (n >= (L < 2 ? 5 : 10)) return; const all = (mode === 'more' ? q.a : 0) + n; const e = S.add(t, spot(all)[0], spot(all)[1], L < 2 ? 12 : 6); S.drop(e); it.push(e); n++; c.fx('n' + Math.min(9, all)); }
          c.talk(String(mode === 'group' ? n * q.b : mode === 'more' ? q.a + n : mode === 'share' ? n : n));
        },
        un() { if (!n) return; if (mode === 'less') { const i = it.length, e = S.add(t, spot(i)[0], spot(i)[1], 6); S.drop(e); it.push(e); } else if (mode === 'group') it.pop().forEach(e => e.remove()); else it.pop().remove(); n--; c.fx('tap'); },
        ok() { const want = mode === 'share' ? q.a : goalG; if (n !== want) { c.fx('no'); const m = n > want ? 'That is too many.' : 'Not enough yet.'; c.note(m); c.talk(m, 0, 1); c.focus(n > want && mode !== 'less' ? 'un' : 'act'); return; } c.fx('good'); c.lock(); c.run(async () => { c.note(''); [0, 1, 2, 3, 4].forEach(c.lit); const l = mode === 'put' ? null : eq[q.s](q.a, q.b); c.fill(q.ans); if (l) await c.talk(l, 1500, 1); await c.talk(pick(SAY.yes), 700, 1); done(); }); }
      });
      const spot = i => L < 2 ? [4 + i * 14.4, 6] : [4 + i % 10 * 7, 10 + (i / 10 | 0) * 6]; const w = 76 / q.b, place = i => { const g = i % q.b, k = i / q.b | 0, cl = Math.max(1, Math.floor((w - 2) / 4.2)); S.put(it[q.a - 1 - i], 2 + g * w + k % cl * 4.2, 11.4 + (k / cl | 0) * 4.2); };
      if (mode === 'more') for (let i = 0; i < q.a; i++) S.add(t, ...spot(i), 6); if (mode === 'less') for (let i = 0; i < q.a; i++) it.push(S.add(t, ...spot(i), 6)); if (mode === 'share') { for (let g = 0; g < q.b; g++) S.make(`<div class="mat" style="width:${w - 1.4}rem;height:12.8rem"></div>`, 1 + g * w, 10.6); row(q.a, 74, 4, .2).forEach(p => it.push(S.add(t, 2 + p[0], p[1], 4))); }
      c.say(tell);
    }
  }

  /* ---------- Letter Land ---------- */
  const ABC = ['Meet the letters', 'Find the letter', 'Big and small', 'First sounds', 'Alphabet order'];
  function abc(c) {
    const { pick, mix, some, range } = c, AZ = [...'abcdefghijklmnopqrstuvwxyz'], L = c.L, N = 6, res = []; let i = 0;
    const inkOf = l => INK[l.toUpperCase()].split('|').map(s => [s[0], s.slice(2)]);
    const svg = l => `<svg class="ink_" viewBox="-10 -10 80 122"><path class="g" d="${inkOf(l).map(s => s[1]).join('')}"/></svg>`, starts = P => { let p = ''; return P.map(([, d]) => { const m = d[0] === 'M' ? '' : p; const all = (m ? `M${m}` : '') + d; const t = document.createElementNS('http://www.w3.org/2000/svg', 'path'); t.setAttribute('d', all); const e = t.getPointAtLength(t.getTotalLength()); p = `${e.x} ${e.y}`; return all; }); };
    const stroke = (el, d, ms) => { const p = document.createElementNS('http://www.w3.org/2000/svg', 'path'); p.setAttribute('class', 'w'); p.setAttribute('d', d); el.append(p); const n = p.getTotalLength(); p.style.strokeDasharray = n + ' ' + n; p.animate([{ strokeDashoffset: n }, { strokeDashoffset: 0 }], { duration: ms, fill: 'forwards', easing: 'ease-in-out' }); };
    const ask = (h, say, see, o, a, show, then) => c.quiz({ h, say, see, o, a, show, at: i, n: N, res, wide: 0, did: then, next() { if (++i < N) go(); else end(); } }), end = () => { const r = res.filter(Boolean).length; c.finish(r, N, `${r} of ${N} letters right first time`); };
    /* Level 1: three new letters each round, in teaching order. See it written, hear it, write it with the arrows, then find it. */
    const set3 = (() => { const n = c.H.record('abc').n % 9 * 3; return range(3).map(k => ORDER[(n + k) % 26]); })();
    const meet = k => {
      const l = set3[k], P = inkOf(l), D = starts(P), w = FOR[l], has = WORDS.includes(w); let at = 0;
      const S = c.page(`<div class="les"><h2 data-cap>Watch how we write it.</h2><div style="display:flex;gap:5rem;align-items:center">${svg(l)}<div class="ltr">${l.toUpperCase()}${l}</div>${has ? c.toy(w, 'xl') : ''}</div><div class="an" style="align-items:center;min-height:5rem">${c.bt('skip', 'Skip')}</div></div>`, { skip: () => write() });
      const ink = () => c.$('.ink_');
      c.run(async () => { await c.talk(`letter ${l}`, 800); for (let j = 0; j < D.length; j++) { stroke(ink(), D[j], 520); c.fx('n' + j); await c.sleep(620); } await c.talk('It says', 500); await c.talk(`sound ${l}`, 700); if (has) await c.talk(l === 'x' ? 'X is at the end of box.' : `${l.toUpperCase()} is for ${w}.`, 1500); await c.sleep(300); write(); });
      const write = () => {
        c.page(`<div class="les"><h2 data-cap>Now write it with the arrows.</h2><div style="display:flex;gap:5rem;align-items:center">${svg(l)}<div class="pds" style="transform:scale(.8)">${'ulrd'.split('').map(q => `<button class="pdx p${q}" style="--p:#fff" data-g="hit|${q}" aria-label="${DIRW[q]}">${c.ic(q)}</button>`).join('')}</div>${has ? c.toy(w, 'xl') : ''}</div><div class="fx"></div></div>`, { hit: k => hit(k) });
        at = 0; const hint = () => { c.all('.pdx').forEach(b => b.classList.toggle('lit', b.classList.contains('p' + P[at]?.[0]))); c.$('.gm .pds,.pds').dataset.seq = P.slice(at).map(x => x[0]).join(''); }; const hit = k => { if (at >= P.length) return; if (k !== P[at][0]) { c.fx('no'); c.talk(DIRW[P[at][0]], 0, 1); return; } stroke(ink(), D[at], 260); c.fx('n' + at++); hint(); if (at === P.length) { c.arrows(null); c.fx('good'); c.award(5); c.run(async () => { await c.sleep(420); c.cheer(8); await c.talk('You wrote it!', 900, 1); if (k3 < 2) { k3++; meet(k3); } else go(); }); } }; let k3 = k; hint(); c.arrows(hit); c.say('Now write it with the arrows.');
      };
    };
    const go = () => {
      const pool = L === 1 ? set3 : AZ, l = L === 1 ? set3[i % 3] : pick(pool.filter(x => x !== last)), others = L === 1 ? mix([...set3.filter(x => x !== l), pick(AZ.filter(x => !set3.includes(x)))]) : some(AZ.filter(x => x !== l), 3); last = l;
      if (L < 3) if (L < 3 && !c.H.set().say) return i % 2 && WORDS.includes(FOR[l]) && l !== 'x' ? ask('What does it start with?', `sound ${l}`, c.toy(FOR[l], 'xl'), mix([l, ...others]), l, x => `<span style="font-size:5rem">${x}</span>`, `letter ${l}`) : ask(`Find the letter ${L < 2 ? l : l.toUpperCase()}`, `letter ${l}`, '', mix([l, ...others]), l, x => `<span style="font-size:5rem">${L < 2 ? x.toUpperCase() : x}</span>`, `letter ${l}`);
      if (L < 3) return ask(i % 2 && L < 2 ? 'Which letter makes this sound?' : 'Find the letter', i % 2 && L < 2 ? ['Which letter makes this sound?', `sound ${l}`] : ['Find the letter', `letter ${l}`], '', mix([l, ...others]), l, x => `<span style="font-size:5rem">${L < 2 ? x.toUpperCase() : pick([x, x])}</span>`, [`letter ${l}`, `sound ${l}`]);
      if (L === 3) return ask('Which small letter matches?', 'Which small letter matches?', `<div class="ltr">${l.toUpperCase()}</div>`, mix([l, ...(({ b: ['d', 'p', 'q'], d: ['b', 'p', 'a'], p: ['q', 'b', 'd'], q: ['p', 'g', 'b'], n: ['m', 'u', 'h'], u: ['n', 'v', 'w'], i: ['l', 'j', 't'] })[l] || others)]), l, x => `<span style="font-size:5rem">${x}</span>`, `letter ${l}`);
      if (L === 4) { const w = pick(WORDS.filter(x => !['phone', 'shoe', 'chair', 'egg', 'orange', 'umbrella', 'gem', 'train', 'tree'].includes(x) || L > 4)), a = w[0], same = { c: 'k', k: 'c' }; return ask('What does it start with?', [w + '.', 'What does it start with?'], c.toy(w, 'xl'), mix([a, ...some(AZ.filter(x => x !== a && x !== same[a]), 3)]), a, x => `<span style="font-size:4.6rem">${x}</span>`, [`sound ${a}`, w + '.']); }
      const s = 1 + c.rnd(21), run = AZ.slice(s, s + 4), gap = i % 2 ? 3 : 1 + c.rnd(2), a = run[gap]; ask(gap === 3 ? 'Which letter comes next?' : 'Which letter is missing?', gap === 3 ? 'Which letter comes next?' : 'Which letter is missing?', `<div class="sq">${run.map((x, j) => j === gap ? '<span class="qm">?</span>' : `<span class="nm gnm">${x.toUpperCase()}</span>`).join('')}</div>`, mix([a, ...some(AZ.filter(x => !run.includes(x)), 3)]), a, x => x.toUpperCase(), run.map(x => `letter ${x}`));
    }; let last = ''; L === 1 ? meet(0) : go();
  }

  /* ---------- Spell It ---------- */
  const SPELL = ['Copy the word', 'Three-letter words', 'The missing sound', 'Four letters', 'Five letters', 'Longer words', 'Listen and spell', 'Tricky words'];
  const CVC = WORDS.filter(w => /^[^aeiou][aeiou][^aeiouwy]$/.test(w));
  function spell(c) {
    const L = c.L, N = c.young ? 4 : 5, { some, mix, pick } = c, by = (a, b) => WORDS.filter(w => w.length >= a && w.length <= b), words = L < 4 ? some(CVC, N) : L === 4 ? some(by(4, 4), N) : L === 5 ? some(by(5, 5), N) : L === 6 ? some(by(6, 9), N) : L === 7 ? some(by(4, 6), N) : some(TRICKY.map(t => t[0]), N), res = []; let i = 0;
    const go = () => {
      const w = words[i], tr = L === 8 && TRICKY.find(t => t[0] === w), gap = L === 3 ? 1 : -1, need = L === 3 ? [w[1]] : [...w], extra = L === 1 ? 0 : L === 3 ? 3 : Math.min(4, L < 3 ? 1 : 3), pool = L === 3 ? 'aeiou' : 'abcdefghiklmnoprstuwy', tray = mix([...need, ...some([...pool].filter(x => !need.includes(x)), extra)]); let at = 0, miss = 0;
      const S = c.page(`${c.top(c.dots(N, i, res), c.ear())}<div class="gbd">${L < 7 ? c.toy(w, 'xl') : `<button class="o" data-g="again" style="border-radius:50%;min-height:9rem;min-width:9rem">${c.ic('sound')}</button>`}${tr ? `<h2 style="font-size:1.7rem">${tr[1].replace(new RegExp('\\b' + w + '\\b', 'i'), '_____')}</h2>` : ''}<div class="sl_">${[...w].map((x, j) => `<i class="${L === 3 && j !== 1 ? 'f' : j === (gap < 0 ? 0 : gap) ? 'c' : ''}">${L === 3 && j !== 1 ? x : L === 1 ? `<s style="text-decoration:none;opacity:.3">${x}</s>` : ''}</i>`).join('')}</div><div class="an" style="gap:.9rem">${tray.map((x, j) => `<button class="gtl" data-g="let|${x}" ${j ? '' : 'data-f'}>${x}</button>`).join('')}</div></div>`, {
        again: () => c.hear(tr ? [w + '.', tr[1]] : w + '.'),
        let(x, b) {
          if (x !== need[at]) { miss++; c.fx('no'); b.classList.remove('n'); b.offsetWidth; b.classList.add('n'); if (miss > 1) { if (w.length === 3) c.talk(`sound ${need[at]}`, 0, 1); c.all('.gtl').find(e => e.textContent === need[at] && !e.disabled)?.focus(); } return; }
          const sl = c.all('.sl_ i'), s = gap < 0 ? at : gap; sl[s].textContent = x; sl[s].className = 'f'; c.fx('n' + at); at++; c.talk(w.length === 3 && L < 4 ? `sound ${x}` : `letter ${x}`, 0, 1);
          if (at < need.length) { sl[at].className = 'c'; const l = c.all('.gtl'), k = l.indexOf(b); b.disabled = true; [...l.slice(k + 1), ...l.slice(0, k).reverse()].find(e => !e.disabled)?.focus(); return; }
          c.lock(); res[i] = miss < 2; c.award(miss ? 5 : 10, !miss); c.run(async () => { await c.sleep(520); if (w.length === 3) for (const e of c.all('.sl_ i')) { e.animate([{ transform: 'none' }, { transform: 'translateY(-14px)' }, { transform: 'none' }], { duration: 360 }); await c.talk(`sound ${e.textContent}`, 380); } c.fx('good'); c.cheer(8); await c.talk(w + '.', 800, 1); await c.sleep(250); if (++i < N) go(); else { const r = res.filter(Boolean).length; c.finish(r, N, `${r} of ${N} words spelled well`); } });
        }
      }); c.say(tr ? [w + '.', tr[1]] : [i ? null : 'Build the word.', w + '.'].filter(Boolean));
    }; go();
  }

  /* ---------- Read It ---------- */
  const READ = ['Words and pictures', 'Pictures and words', 'Little sentences', 'First stories', 'The word that fits', 'Longer stories', 'What words mean', 'Big stories'];
  const words = (t, k = '') => `<div class="wd ${k}">${t.split(' ').map(w => `<span>${w}</span>`).join('')}</div>`;
  /* Where each thing begins and ends inside its picture, in hundredths from the top, so that one can stand on another. */
  const EDGE = '0889 1486 1983 1586 1390 0374 2785 1988 0987 1873 1287 1190 0692 1095 0390 0688 1685 0387 0893 1384 1987 0990 1196 1093 0792 0883 0290 0591 0987 1977 0993 1694 1493 0793 0594 3291 3289 2387 1580 2469 1486 3280 1097 3491 1591 1286 0992 1285 0494 0890 2377 0886 0485 2482 0989 1489 3173 0686 1487 1385'.split(' ').map(x => [+x.slice(0, 2) / 100, +x.slice(2) / 100]), edge = w => EDGE[WORDS.indexOf(w)], FLOOR = 12.9;
  const pic = (c, [a, p, b]) => {
    if (p === 'swap') return pic(c, [b, 'on', a]); const Z = 8, stand = (w, k, foot = FLOOR) => foot - edge(w)[1] * Z * k, f = (w, x, y, k) => c.toy(w).replace('style="', `style="transform:translate(${x.toFixed(2)}rem,${y.toFixed(2)}rem) scale(${k});transform-origin:0 0;`), mid = k => (17 - Z * k) / 2, low = { table: .16, bed: .3, chair: .5, boat: .62, pan: .3, box: .12 }[b] || .06;
    if (p === 'on') { const y = stand(b, 1), [t, e] = edge(b), top = y + (t + (e - t) * low) * Z; return `<span class="scn_">${f(b, mid(1), y, 1)}${f(a, mid(.78), top - edge(a)[1] * Z * .78, .78)}</span>`; }
    if (p === 'in') { const y = stand(b, 1.15), t = y + edge(b)[0] * Z * 1.15; return `<span class="scn_">${f(a, mid(.8), t + 2.1 - edge(a)[1] * Z * .8 + 1.2, .8)}${f(b, mid(1.15), y, 1.15)}</span>`; }
    if (p === 'under') return `<span class="scn_">${f(b, mid(1.5), stand(b, 1.5, 12.6), 1.5)}${f(a, mid(.55), stand(a, .55, 13.3), .55)}</span>`;
    return `<span class="scn_">${f(a, .5, stand(a, .9), .9)}${f(b, 8.6, stand(b, 1), 1)}</span>`;
  };
  function read(c) {
    const L = c.L, { pick, mix, some } = c, res = []; let i = 0;
    /* Lights up each word as the voice reaches it. */
    const along = async (t, el) => { const s = [...el.querySelectorAll('span')], n = t.length, d = c.length(t) || n * 62; let at = 0; const p = c.talk(t, d, 1, 1); for (const e of s) { s.forEach(x => x.classList.remove('on')); e.classList.add('on'); at = (e.textContent.length + 1) / n * d * .97; await c.sleep(at); } s.forEach(x => x.classList.remove('on')); await p; };
    const story = () => {
      const lv = L === 4 ? 1 : L === 6 ? 2 : 3, all = STORIES.filter(s => s.lv === lv), n = c.H.record('read').n, s = all[n % all.length], N = s.s.length; let k = 0;
      const pg = () => { const t = s.s[k]; c.page(`${c.top(c.dots(N + 1, k, []), '')}<div class="gbd"><h3 style="font-size:1.4rem">${s.t}</h3><div style="display:flex;gap:2rem">${s.pics.map(p => c.toy(p, 'l')).join('')}</div>${words(t, lv > 2 ? 's' : '')}<div class="rw_">${c.bt('hear', 'Read it to me')}${c.bt('go', k < N - 1 ? 'Next' : 'The question', 'go', 'data-f')}</div></div>`, { hear() { c.run(() => along(t, c.$('.wd'))); }, go() { c.hush(); if (++k < N) pg(); else q(); } }); c.all('.gbd .ty').forEach((e, j) => e.animate([{ transform: 'none' }, { transform: 'translateY(-10px) rotate(-4deg)' }, { transform: 'none' }], { duration: 700, delay: j * 160, easing: 'ease-in-out' })); if (c.age < 7 && c.H.set().say) c.run(async () => { await c.sleep(500); await along(t, c.$('.wd')); }); };
      const q = () => c.quiz({ h: s.q, say: s.q, see: '', o: mix([s.a, ...s.x]), a: s.a, at: 0, n: 1, res, wide: 1, did: s.a + '.', next: () => c.finish(res[0] ? 1 : .6, 1, `You read “${s.t}”`) }); pg();
    };
    if (L === 4 || L === 6 || L === 8) return story();
    const N = 6, like = w => mix(WORDS.filter(x => x !== w)).sort((a, b) => (b[0] === w[0]) + (b.length === w.length) - (a[0] === w[0]) - (a.length === w.length)).slice(0, 3), short = WORDS.filter(w => w.length < 5), bag = L < 3 ? some(L < 2 ? CVC.concat(short) : WORDS, N) : L === 3 ? some(SCENES, N) : some(L === 5 ? CLOZE : MEAN, N);
    const next = () => { if (++i < N) go(); else { const r = res.filter(Boolean).length; c.finish(r, N, `${r} of ${N} read right first time`); } };
    const go = () => {
      const b = bag[i], base = { at: i, n: N, res, next };
      if (L === 1) return c.quiz({ ...base, h: '', say: i ? '' : 'Read the word. Which picture is it?', see: `<div class="wd" style="font-size:6.5rem"><span>${b}</span></div>`, o: mix([b, ...some(WORDS.filter(x => x !== b), 2)]), a: b, show: x => c.toy(x), did: b.length === 3 && CVC.includes(b) ? [...[...b].map(x => `sound ${x}`), b + '.'] : b + '.' });
      if (L === 2) return c.quiz({ ...base, h: '', say: i ? '' : 'Which word goes with the picture?', see: c.toy(b, 'xl'), o: mix([b, ...like(b)]), a: b, did: b + '.' });
      if (L === 3) { const [x, p, y] = b, no = p === 'on' ? [['table', 'chair', 'bed'].includes(y) ? 'under' : 'swap', 'next'] : p === 'next' ? ['on', 'swap'] : ['on', 'next']; return c.quiz({ ...base, h: '', say: i ? '' : 'Read the sentence. Which picture is right?', see: words(scene(b)), o: mix([p, ...no]), a: p, show: q => pic(c, [x, q, y]), k: 'pc', did: scene(b) }); }
      if (L === 5) return c.quiz({ ...base, h: '', say: i ? '' : 'Which word fits?', see: `<h2 style="font-size:3rem">${b[0].replace('___', '<u style="text-decoration:none;box-shadow:inset 0 -.18rem 0 currentColor;padding:0 2.4rem"></u>')}</h2>`, o: mix(b.slice(1)), a: b[1], did: b[0].replace('___', b[1]) });
      return c.quiz({ ...base, h: b[0], say: [b[0] + '.', b[4]], see: `<h3 style="font-size:1.7rem;font-weight:500">${b[4]}</h3>`, o: mix(b.slice(1, 4)), a: b[1], wide: 1, did: `${b[0]} means ${b[1]}.` });
    }; go();
  }

  /* ---------- What Is It? ---------- */
  const NAMES = ['Find it', 'Find it among many', 'What is it for?', 'What belongs?', 'What is it called?', 'Riddles'];
  function things(c) {
    const L = c.L, N = 6, { mix, some, pick } = c, bag = some(WORDS, N), res = []; let i = 0; const next = () => { if (++i < N) go(); else { const r = res.filter(Boolean).length; c.finish(r, N, `${r} of ${N} found right first time`); } };
    const go = () => {
      const w = bag[i], T = THINGS[w], base = { at: i, n: N, res, next, a: w, show: x => c.toy(x, 'l'), k: 'big' }, wrong = n => some(WORDS.filter(x => THINGS[x].g !== T.g), n);
      if (L < 3) return c.quiz({ ...base, h: `Where is the ${w}?`, say: `Where is the ${w}?`, see: '', o: mix([w, ...some(WORDS.filter(x => x !== w), L < 2 ? 2 : 7)]), k: L < 2 ? 'big' : 'grd', did: `It is ${an(w)}.` });
      if (L === 3) return c.quiz({ ...base, h: T.use, say: T.use, see: '', o: mix([w, ...wrong(3)]), did: `It is ${an(w)}.` });
      if (L === 4) { const g = pick(Object.keys(GROUPS)), m = mix(WORDS.filter(x => THINGS[x].g === g)), a = m.pop(); return c.quiz({ ...base, h: 'Which one belongs with these?', say: 'Which one belongs with these?', see: `<div class="sq">${m.slice(0, 3).map(x => c.toy(x, 'l')).join('')}</div>`, a, o: mix([a, ...some(WORDS.filter(x => THINGS[x].g !== g && !(g === 'food' && THINGS[x].g === 'nature')), 3)]), did: `These are ${GROUPS[g]}.` }); }
      if (L === 5) return c.quiz({ ...base, h: 'What is it called?', say: i ? '' : 'What is it called?', see: c.toy(w, 'xl'), show: null, k: '', o: mix([w, ...some(WORDS.filter(x => x !== w && x[0] === w[0]), 1), ...some(WORDS.filter(x => x[0] !== w[0]), 3)].slice(0, 4)), did: w + '.' });
      return c.quiz({ ...base, h: T.rid, say: T.rid, see: '', o: mix([w, ...wrong(3)]), did: `It is ${an(w)}.` });
    }; go();
  }
  return { THINGS, WORDS, SAY, INK, FR, lines, norm, css, stage, eqn, pie, NAMES: { count: COUNT, abc: ABC, spell: SPELL, read: READ, things: NAMES }, AGES: { count: [3, 4, 5, 5, 6, 6, 7, 7, 8, 9, 9, 10], abc: [3, 4, 5, 5, 6], spell: [4, 5, 5, 6, 7, 8, 9, 10], read: [5, 5, 6, 6, 7, 8, 9, 10], things: [3, 4, 4, 5, 6, 7] }, play: { count, abc, spell, read, things } };
})();
