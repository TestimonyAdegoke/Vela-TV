# Adds real Android apps: used when the page runs inside the Android TV app, and on the phone once a TV has listed its apps. Already applied.
def ed(f,rs):
    s=open(f,encoding='utf-8').read(); bad=[]
    for a,b in rs:
        if s.count(a)!=1: bad.append((f,a[:110],s.count(a)))
        s=s.replace(a,b)
    if bad: print(*bad,sep='\n'); raise SystemExit(1)
    return s
h=ed('index.html',[
("const LIVE=window.VelaLive,","const NATIVE=window.VelaNative; // the Android app's bridge, see android/\nconst LIVE=window.VelaLive,"),
("left=k=>Math.max(0,lim(k)*60-k.used);","left=k=>Math.max(0,lim(k)*60-k.used-(NATIVE?NATIVE.pending(k.id):0));"),
("const list=()=>T.filter(","const list=()=>NATIVE?[]:T.filter("),
("/* ---------- Views ---------- */","""/* ---------- Real apps ---------- */
let must=0,here=[];const loadApps=()=>{if(NATIVE)here=JSON.parse(NATIVE.apps())};loadApps();
const catalog=()=>[...new Map(Object.values(S.tvapps||{}).flatMap(t=>t.apps).map(a=>[a.p,a])).values()].sort((a,b)=>a.n.localeCompare(b.n));
const real=()=>!!NATIVE||Object.keys(S.tvapps||{}).length>0;
const appName=p=>here.concat(catalog()).find(a=>a.p===p)?.n||'That app';
const wants=r=>r.t==='app'?appName(r.v):byId(r.v)?.t;
const mayOpen=a=>{const k=K();return !k||k.apps.includes(a.p)?1:k.show?2:0};
const recent=()=>{try{return JSON.parse(localStorage.getItem('vela-recent'))||{}}catch(e){return {}}};
const appCard=a=>`<button class="card ap ${a.b?'':'plain'}" ${at('open|'+a.p,`aria-label="${esc(a.n)}"`)}><span class="p" style="background-image:url(/native/icon/${a.p})"></span>${a.b?'':`<span class="lt">${esc(a.n)}</span>`}${mayOpen(a)===2?'<span class="lk">Ask to use</span>':''}</button>`;
const appRow=(h,as)=>as.length?`<section class="rw"><h2>${h}</h2><div class="track">${as.map(appCard).join('')}</div></section>`:'';
const homeApps=()=>{const k=K(),as=here.filter(mayOpen),lay=opt('lay'),rc=(recent()[S.me]||[]).map(p=>as.find(a=>a.p===p)).filter(a=>a&&mayOpen(a)===1);
 if(!as.length)return head()+`<h1>${k?'No apps yet, '+esc(k.n):'No apps found'}</h1><p style="margin-top:1rem">${k?'A parent can choose apps for you under What they watch.':'Apps you install on this TV appear here.'}</p>`;
 if(lay==='Mosaic')return head()+`<h1>${part()}${k?', '+esc(k.n):''}</h1><div class="grid">${as.map(appCard).join('')}</div>`;
 const g=c=>as.filter(a=>a.c===c),tools=k?'':`<section class="rw dock"><h2 style="display:none">This TV</h2><div class="track">${[['tvset','TV settings','settings'],['go|parents','Parents','shield'],['ambient','Ambient','home']].map(([a,l,i])=>`<button class="tile" ${at(a)}>${ic(i)}<span>${l}</span></button>`).join('')}</div></section>`;
 const rows=(rc.length>1?appRow('Recent',rc.slice(0,5)):'')+appRow(k?esc(k.n)+'’s apps':'Your apps',g('watch'))+appRow('Games',g('game'))+appRow('Music',g('music'))+tools;
 return lay==='Calm'?st('calmy',`<div class="huge" data-clock>${now()}</div><p class="mute">${today()}</p>`,rows):st('ribbon apps',`<h1 class="big">${part()}${k?', '+esc(k.n):''}</h1><p class="meta">${today()}</p>`,rows)};
const guardPanel=()=>{const g=JSON.parse(NATIVE.status());return `<div class="pn"><h2>This TV</h2><div class="li"><div><h3>App protection</h3><span class="mute">${g.guard?'On. Time limits and app choices apply in every app.':'Off. Children can use other apps without limits.'}</span></div><div class="set">${g.guard?B('tvset|guard','Settings'):B('guardon','Turn on','go')}</div></div><div class="li"><div><h3>Home screen</h3><span class="mute">${g.home?'The Home button opens Vela.':'The Home button opens another home screen.'}</span></div><div class="set">${B('tvset|home',g.home?'Change':'Use Vela')}</div></div></div>`};
const realApps=k=>{const c=catalog();return `<div class="pn wide"><h2>Apps ${esc(k.n)} can open</h2><p class="mute">Everything is off until you allow it. Age ratings inside an app, such as Netflix, are set in that app’s own children’s profile.</p><div class="two">${c.map(a=>sw('rapp|'+a.p,esc(a.n),k.apps.includes(a.p))).join('')||'<p>Your TV has not listed its apps yet.</p>'}</div></div><div class="pn"><h2>Also allow</h2>${sw('kf|show','Show other apps as “Ask to use”',k.show)}${sw('kf|cast','Casting from phones',k.cast)}${sw('kf|canLook','Let '+esc(k.n)+' change the look',k.canLook)}</div>`};

/* ---------- Views ---------- */"""),
("home(){const k=K(),L=list(),","home(){if(NATIVE)return homeApps();const k=K(),L=list(),"),
("&&opt('lay')!=='Mosaic'&&list().length>0;","&&opt('lay')!=='Mosaic'&&(NATIVE?here.some(mayOpen):list().length>0);"),
("art=m==='Artwork'&&lay!=='Mosaic';","art=m==='Artwork'&&lay!=='Mosaic'&&!!heroT;"),
(" find(){return head()"," find(){if(NATIVE)return head()+`<h1>Search</h1><input type=\"text\" id=\"q\" value=\"${esc(q)}\" placeholder=\"App name\" aria-label=\"Search apps\" autocomplete=\"off\"><div class=\"grid\" id=\"res\">${found()}</div>`;return head()"),
("const found=()=>{const s=q.toLowerCase();","const found=()=>{const s=q.toLowerCase();if(NATIVE)return here.filter(a=>mayOpen(a)&&a.n.toLowerCase().includes(s)).map(appCard).join('')||'<p>No apps match.</p>';"),
("  const dv={Phone:","  if(NATIVE)return head()+`<div class=\"castp\"><div><h1>Cast to this TV</h1><p class=\"mute\" style=\"margin:.7rem 0 1.6rem;max-width:32rem\">Open an app on your phone, such as YouTube or Google Photos, choose its Cast button and pick this TV. Both need the same Wi-Fi.</p><p class=\"mute\" style=\"max-width:32rem\">${k?'Casting uses your screen time, the same as watching.':'Children can cast only when you allow it, and it uses their screen time.'}</p></div><div class=\"tvset\" aria-hidden=\"true\"><div style=\"background-image:url(${wall()})\"><span>${ic('cast')}Ready to receive</span></div></div></div>`;\n  const dv={Phone:"),
("wants to watch ${byId(r.v).t}`}</h3><span class=\"mute\">${r.t==='time'?'Screen time':'Rated '+rate(byId(r.v).age)}","wants to ${r.t==='app'?'use':'watch'} ${esc(wants(r))}`}</h3><span class=\"mute\">${r.t==='time'?'Screen time':r.t==='app'?'App':'Rated '+rate(byId(r.v).age)}"),
("if(tab==='What they watch')h+=","if(tab==='What they watch'&&real())h+=realApps(k);else if(tab==='What they watch')h+="),
("Change parent PIN')}</div></div>`:`","Change parent PIN')}</div></div>${NATIVE?guardPanel():''}`:`"),
("function render(){const k=K(),w=why(k);","function render(){if(must&&!ov){v=HOME;open=0;ov={m:'who'}}const k=K(),w=why(k);"),
("${K()?'<p class=\"mute\">Leaving a child’s profile needs the parent PIN.</p>':''}<div>${B('close','Back')}</div></div>`;","${must?'<p class=\"mute\">Choose your profile to start. Parents need their PIN.</p>':K()?'<p class=\"mute\">Leaving a child’s profile needs the parent PIN.</p>':''}${must?'':`<div>${B('close','Back')}</div>`}</div>`;\n if(ov.m==='askapp'){const asked=S.req.some(r=>r.k===S.me&&r.v===ov.p);e.innerHTML=`<div class=\"dlg\" style=\"max-width:30rem\"><div class=\"in\"><h2>${esc(appName(ov.p))}</h2><p>${asked?'You have asked. A parent will see it on their phone.':'This app needs a parent’s OK.'}</p><div class=\"set\">${asked||!K()?'':B('askapp|'+ov.p,'Ask a parent','go','data-first')}${B('close','Back')}</div></div></div>`}"),
("go(x){if(x==='parents'&&!open&&!PHONE){","go(x){if(x==='parents'&&LIVE&&!LIVE.linked()){LIVE.pair();return 1}if(x==='parents'&&!open&&!PHONE){"),
("be(id){if(id===S.me){ov=null;return}const f=()=>{S.me=id;v='home';open=0;q='';full=null};if(K()){pin(f);return 1}f();ov=null},","be(id){if(id===S.me&&!must){ov=null;return}const f=()=>{must=0;S.me=id;v='home';open=0;q='';full=null};if(must?id==='adult':K()){pin(f,'Enter the parent PIN',1);return 1}ov=null;f()},\n open(p){const a=here.find(a=>a.p===p);if(!a||why(K()))return;if(mayOpen(a)!==1){ov={m:'askapp',p};return}const r=recent();r[S.me]=[p,...(r[S.me]||[]).filter(x=>x!==p)].slice(0,8);try{localStorage.setItem('vela-recent',JSON.stringify(r))}catch(e){}save();if(!NATIVE.open(p))toast(a.n+' could not be opened')},\n askapp(p){S.req.push({id:'r'+Date.now(),k:S.me,t:'app',v:p});ov=null;toast('Your parent will see this')},rapp(p){const k=cur();k.apps=k.apps.includes(p)?k.apps.filter(x=>x!==p):[...k.apps,p]},\n tvset(x){if(!K()&&!must)NATIVE.settings(x||'main')},\n guardon(){ov={m:'sure',h:'Turn on app protection',b:'Vela uses Android’s Accessibility service to see which app is open. That is how it counts a child’s screen time and closes apps you have not allowed. It does not read what is on the screen or what anyone types, and it does not share it. On the next screen, choose Vela and turn it on.',y:'Continue',f(){NATIVE.settings('guard')}}},"),
("const pin=(cb,h='Enter the parent PIN')=>{ov={m:'pin',p:'',h,cb};render()};","const pin=(cb,h='Enter the parent PIN',away=0)=>{ov={m:'pin',p:'',h,cb,away};render()};"),
("LIVE.unlock(o.p).then(","LIVE.unlock(o.p,o.away).then("),
("if(r.t==='time')give(k,r.v,1);else{","if(r.t==='time')give(k,r.v,1);else if(r.t==='app'){if(!k.apps.includes(r.v))k.apps.push(r.v)}else{"),
("if(LIVE)LIVE.boot({","if(LIVE)LIVE.boot({NATIVE,loadApps,here:()=>here,must(x){if(x!==undefined)must=x;return must},resume(){idle=Date.now();if(full?.m==='amb')drop()},backed(){const s=v+!!ov+!!full;back();return s!==v+!!ov+!!full||!!K()||!!must},ask(p){if(K()&&!why(K()))ov={m:'askapp',p}},pin,openParents(){open=1;v='parents'},appName,"),
("/* restraint: one highlight",""".ap .p::after{background:none!important}.ap.plain .p::after{background:linear-gradient(0deg,#000b,#0000 60%)!important}.ribbon.apps #info{height:36vh}.ribbon.apps #rows{top:56vh}
#gate .set{justify-content:center}
/* restraint: one highlight"""),
])
l=ed('app/live.js',[
("let X, shadow,","const N = window.VelaNative; let X, shadow,"),
("doc = V.clone(doc); const known","doc = V.fix(V.clone(doc)); const known"),
("req: X ? doc.req.filter(r => r.t === 'time' || X.byId(r.v)) : doc.req, acct };","tvapps: doc.tvapps, req: X ? doc.req.filter(r => r.t !== 'title' || X.byId(r.v)) : doc.req, acct };"),
("saved: S.saved, prog: S.prog }); };","saved: S.saved, prog: S.prog, tvapps: S.tvapps }); };"),
("const keep = () => { if (tv && linked) try","const keep = () => { if (N) { N.record(linked ? JSON.stringify(shadow) : ''); N.profile(X.must() ? 'none' : X.S.me); } if (tv && linked) try"),
("S.req, S.acct, S.kids","S.req, S.acct, S.tvapps, S.kids"),
("async function unlock(pin) { gen++; await api('unlock', { pin }); unlocked = 1; }","""// away: only choosing a profile, which must still work when the internet is down. The Android app then checks the last PIN that worked.
  async function unlock(pin, away) {
    gen++; try { await api('unlock', { pin }); } catch (e) {
      if (e.code !== 'offline' || !away || !N) throw e; const r = N.checkPin(pin); if (r === 'ok') return;
      throw new Error(r === 'no' ? 'That PIN is not right.' : r === 'slow' ? 'Too many tries. Wait a few minutes.' : e.message);
    } unlocked = 1; N?.learnPin(pin);
  }
  /* What this TV has installed, for the parent's phone. */
  function report() {
    if (!N || !linked) return; const id = X.S.acct.tvs.find(t => t.here)?.id; if (!id) return;
    const d = { apps: X.here().map(a => ({ p: a.p, n: a.n })), guard: JSON.parse(N.status()).guard }, was = X.S.tvapps[id];
    if (JSON.stringify(was) !== JSON.stringify(d) && !out.some(g => g.d)) { out.push({ id: uid(), d: 1, ops: [['device', d]] }); sync(); }
  }"""),
("else if (force || before !== steady(X.S) || X.v() === 'parents') draw();","else if (force || before !== steady(X.S) || X.v() === 'parents') draw(); report();"),
("gate.addEventListener('keydown', e => { e.stopPropagation();","gate.addEventListener('keydown', e => { e.stopPropagation(); const s = { ArrowUp: -1, ArrowLeft: -1, ArrowDown: 1, ArrowRight: 1 }[e.key], bs = [...gate.querySelectorAll('button,input')]; if (s && e.target.tagName !== 'INPUT') { e.preventDefault(); bs[Math.max(0, Math.min(bs.length - 1, bs.indexOf(e.target) + s))]?.focus(); }"),
("""role="status">${X.esc(note)}</p></div>`);""","""role="status">${X.esc(note)}</p>${N ? '<div class="set"><button class="b" type="button" data-skip>Use without an account</button><button class="b" type="button" data-set>TV settings</button></div>' : ''}</div>`), wire = () => {
      gate.querySelector('[data-skip]')?.addEventListener('click', () => { asked++; localStorage.setItem('vela-skip', 1); X.must(0); hide(); keep(); X.home(); X.render(); });
      gate.querySelector('[data-set]')?.addEventListener('click', () => N.settings('main')); gate.querySelector('button')?.focus();
    };"""),
("face('', 'Getting a code');","face('', 'Getting a code'); wire();"),
("face(code, 'Waiting for your phone');","face(code, 'Waiting for your phone'); wire();"),
("if (live()) face('', e.message);","if (live()) { face('', e.message); wire(); }"),
("await begin('who'); return; }","await begin(N ? '' : 'who'); if (N) { localStorage.removeItem('vela-skip'); X.pin(X.openParents, 'Enter the parent PIN to finish'); } return; }"),
("rev = r.rev; keep(); X.home(first); X.render(); listen();","rev = r.rev; keep(); X.home(first); X.render(); listen(); report();"),
("X.S = blank(); X.home(); X.render(); tv ?","X.must(0); X.S = blank(); keep(); X.home(); X.render(); tv ?"),
("Object.assign(X.A, actions); X.home(); X.render();","Object.assign(X.A, actions); if (N) native(); X.home(); X.render();"),
("shadow = shared(); X.home(); X.render(); listen(); sync(); return;","shadow = shared(); who(); X.home(); X.render(); listen(); sync(); report(); return;"),
("try { await begin(); } catch (e) { if (e.code === 'auth') return","if (N && localStorage.getItem('vela-skip')) { keep(); return; } try { await begin(); } catch (e) { if (N || e.code === 'auth') return"),
("  /* ---------- Family account page ---------- */","""  /* ---------- Called by the Android app ---------- */
  const who = () => { if (N?.needsWho() && linked && X.S.kids.length) X.must(1); };
  const native = () => { window.VelaTV = {
    back: () => { if (gate.className) return false; return X.backed(); },
    home: () => { if (!gate.className) { X.home(); X.render(); } },
    who: () => { who(); if (X.must()) { X.home(); X.render(); keep(); } },
    resume: () => { X.resume(); X.loadApps(); who(); if (linked) sync(); if (!gate.className) X.render(); report(); },
    blocked: (why, p) => { if (gate.className) return; X.home(); if (why === 'app') X.ask(p); X.render(); }
  }; };

  /* ---------- Family account page ---------- */"""),
("t.on ? 'On now' : 'Off or offline'}</span>","t.on ? 'On now' : 'Off or offline'}${X.S.tvapps[t.id] && !X.S.tvapps[t.id].guard ? '. App protection is off' : ''}</span>"),
("return { mode, tv,","return { linked: () => linked, pair: pairing, mode, tv,"),
])
open('index.html','w',encoding='utf-8').write(h);open('app/live.js','w',encoding='utf-8').write(l)
