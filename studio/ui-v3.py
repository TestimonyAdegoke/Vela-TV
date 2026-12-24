f='studio/index.html';s=open(f,encoding='utf-8').read()
s=s.replace("float w=fbm(p.xy*1.1+vec2(fbm(p.yz*1.3),fbm(p.xz*1.4+4.))*1.6)","float w=fb3(p.xy*.8+vec2(fb3(p.yz*.9),fb3(p.xz*1.+4.))*1.5)");open(f,'w',encoding='utf-8').write(s)
f='index.html';s=open(f,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:90],s.count(a)); s=s.replace(a,b)
def cut(a,b,new):
    global s
    i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
# --- backdrop class shared with the preview
i=s.index('<style>');j=s.index('</style>');css=s[i:j].replace('#scene','.scn');s=s[:i]+css+s[j:]
r('<div id="scene">','<div id="scene" class="scn">')
r("s.className=mode;","s.className='scn '+mode;")
# --- avatars
cut("const AV=","/* ---------- Looks","const AV=['Orb','Fox','Bear','Rabbit','Owl','Cat'];\nconst av=n=>`<span class=\"av\" style=\"${bgi('av'+'abcdef'[n%6],1)}\"></span>`;\n\n")
r('aria-label="Picture ${i+1}"','aria-label="${c}"')
r('.av{display:block;border-radius:50%;overflow:hidden;flex:none}.av svg{width:100%;height:100%}','.av{display:block;border-radius:50%;flex:none;background:center/cover;aspect-ratio:1;box-shadow:inset 0 0 0 1px #ffffff2e}')
r('.who .av{width:9.5rem;height:9.5rem;','.who .av{width:12rem;height:12rem;')
r('style="padding:0;background:none;overflow:hidden">${av(i)}','style="padding:0;background:none">${av(i)}')
# --- stage helper and app page
r("const st=(c,info,rows)=>head()+`<div class=\"stage ${c}\"><div id=\"info\">${info}</div><div id=\"rows\">${rows}</div></div>`;","")
r("const V={","const st=(c,info,rows)=>head()+`<div class=\"stage ${c}\"><div id=\"info\">${info}</div><div id=\"rows\">${rows}</div></div>`;\nconst staged=()=>v==='app'&&list().some(t=>t.app===app)||v==='home'&&opt('lay')!=='Mosaic'&&list().length>0;\nconst V={")
cut(" app(){"," find(){",""" app(){const L=list().filter(t=>t.app===app);if(!L.length)return head()+`<h1>${app}</h1><p style="margin-top:1rem">Nothing in this app matches this profile’s age rating.</p>`;heroT=L[0];const o=list().filter(t=>t.app!==app);return st('cinema',heroIn(heroT),row(app,L)+row('You might also like',o.slice(0,8)))},
""")
r("if(v==='home'&&lay!=='Mosaic'){const m=bk==='Theme'?","if(staged()){const m=v==='app'?'Artwork':bk==='Theme'?")
r("$('main').className=(v==='home'&&opt('lay')!=='Mosaic'?'home ':'')","$('main').className=(staged()?'home ':'')")
r("if(!s||v!=='home')return;const all","if(!s||!staged())return;const all")
r("if(v!=='home')return;if($('.cinema","if(!staged())return;if($('.cinema")
r("if(small()||ov||full||v!=='home'||!$('.stage')","if(small()||ov||full||!staged()")
r("const lastDUMMY","",0)
r("const nv=lastV!==v+S.me","const nv=lastV!==v+S.me+(v==='app'?app:'')")
s=s.replace("lastV=v+S.me}","lastV=v+S.me+(v==='app'?app:'');sizeMini();$('main').onscroll()}")
# --- search
r('placeholder="Title or type, such as ocean or sport" aria-label="Search" autocomplete="off">','placeholder="Title or type, such as ocean or sport" aria-label="Search" autocomplete="off"><div class="brow">${appList().map(a=>`<button class="tile" style="${bgi(APPS[a][2],1)}" ${at(\'app|\'+a)}><span>${a}</span></button>`).join(\'\')}</div>')
# --- cast
cut("  return head()+`<h1>Cast to this TV</h1>"," look(){","""  const dv={Phone:'M8 2.5h8a1.5 1.5 0 0 1 1.5 1.5v16a1.5 1.5 0 0 1-1.5 1.5H8A1.5 1.5 0 0 1 6.5 20V4A1.5 1.5 0 0 1 8 2.5M11 18.8h2',Tablet:'M4 4h16a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1M18.5 11.5v1',Laptop:'M5 5h14v10H5zM2.5 18.5h19'};
  return head()+`<div class="castp"><div><h1>Cast to this TV</h1><p class="mute" style="margin:.7rem 0 1.6rem;max-width:30rem">${k?'Casting uses your screen time, the same as watching.':'Bring a photo, a video or a whole screen up here.'}</p>
  <label class="b go file" style="min-height:3.4rem;padding-inline:2rem">Choose a photo or video<input type="file" id="file" accept="image/*,video/*"></label><p class="mute sm" style="margin-top:.8rem">The file stays on this device.</p>
  <h2 style="margin:2.2rem 0 1rem">Nearby screens</h2><div class="devs">${[['Family phone','Phone'],['Kitchen tablet','Tablet'],['Work laptop','Laptop']].map(([n,d])=>`<button class="tile" ${at('mirror|'+n)}><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${dv[d]}"/></svg><span>${n}</span></button>`).join('')}</div><p class="mute sm" style="margin-top:1rem">Sample devices. Live mirroring needs the version installed on a TV.</p></div>
  <div class="tvset" aria-hidden="true"><div style="background-image:url(${wall()})"><span>${ic('cast')}Ready to receive</span></div></div></div>`},
""")
# --- look page
cut("  const G=['All'"," mytime(){","""  const G=['All',...new Set(Object.values(LOOKS).map(t=>t.g))],P={
  Home:`${f('Layout','lay',['Theme','Cinema','Shelf','Ribbon','Mosaic','Calm'])}${f('Menu','nav',['Theme','Top','Side'])}${f('Tile size','card',['Small','Medium','Large'])}${f('Selected item','foc',['Lift','Outline','Glow'])}`,
  Style:`<div><h3 style="margin-bottom:.5rem">Accent colour</h3><div class="set sws">${[-1,...ACC.keys()].map(i=>`<button ${at('acc|'+i)} aria-pressed="${l.acc===i}" aria-label="${i<0?'Accent from the look':'Accent '+(i+1)}" style="background:${i<0?LOOKS[l.k].acc:ACC[i][0]}"></button>`).join('')}</div></div>${f('Lettering','font',Object.keys(FONTS))}${f('Corners','r',['Theme','Sharp','Soft','Round'])}${sw('flag|big','Larger text',l.big)}`,
  Wallpaper:`${f('Behind the home screen','bk',['Theme','Artwork','Wallpaper','Plain'])}${f('Strength on other screens','wl',['Theme','Vivid','Soft'])}<div class="set"><label class="b file">Use your own photo<input type="file" id="wall" accept="image/*"></label>${l.photo?B('nophoto','Remove photo'):''}</div><p class="mute sm">Your photo stays in this browser.</p>`,
  Atmosphere:`${f('Clock','clk',['Digital','Analogue','Hidden'])}${sw('flag|move','Motion',l.move)}${sw('flag|snd','Soft sounds when moving',l.snd)}${sw('flag|dim','Warm, dimmer screen after 8 pm',l.dim)}<div>${B('ambient','Start ambient screen')}</div>`,
  Saved:`${S.saved.map((s,i)=>`<div class="li"><div>${esc(s.n)}<br><span class="mute sm">${LOOKS[s.l.k]?.n||''}</span></div><div class="set">${B('use|'+i,'Use')}${B('unsave|'+i,'Remove')}</div></div>`).join('')||'<p>Save a mix you like, then use it on any profile.</p>'}<div class="set">${B('keep','Save this look','go')}${B('resetlook','Reset details')}</div>`};
  const top=head()+`<div class="hd"><h1>${k?'Make it yours':'Choose a look'}</h1><div class="seg">${['Looks',...Object.keys(P)].map(x=>B('ltab|'+x,x,'',`aria-pressed="${x===ltab}"`)).join('')}</div></div>`;
  if(ltab!=='Looks')return top+`<div class="tune"><div class="pn">${P[ltab]}</div><div class="mini" inert aria-hidden="true"><div>${mini()}</div></div></div>`;
  return top+`<div class="chips">${G.map(g=>B('grp|'+g,g,'',`aria-pressed="${g===grp}"`)).join('')}</div>
  <div class="looks">${Object.entries(LOOKS).filter(([,t])=>grp==='All'||t.g===grp).map(([i,t])=>`<button class="look" ${at('theme|'+i)} data-w="${i}" aria-pressed="${l.k===i}" style="${bgi(i,1)};--lb:${t.bg};color:${t.ink}"><span style="font-family:${esc(t.disp)};font-weight:${t.dw};letter-spacing:${t.tr}">${t.n}<small style="font-family:${esc(t.font)}">${t.d}</small></span></button>`).join('')}</div>`},
""")
r("const V={","""let ltab='Looks';
/* A live miniature of the home screen, shown while customising */
const mini=()=>{const h=V.home(),lay=opt('lay'),bk=look().bk,m=bk==='Theme'?(lay==='Cinema'||lay==='Shelf'?'Artwork':'Wallpaper'):bk,art=m==='Artwork'&&lay!=='Mosaic';return `<div class="scn ${m==='Plain'?'none':art?'art':lay==='Mosaic'?'page':'wall'}"><i class="on" style="background-image:url(${art?pic(heroT.id):wall()})"></i></div><nav>${$('nav').innerHTML.replace(/ aria-current="page"/,'').replace('<button','<button aria-current="page"')}</nav><main class="${lay==='Mosaic'?'':'home'}">${h}</main>`};
const sizeMini=()=>{const m=$('.mini');if(!m)return;const z=m.clientWidth/innerWidth;m.firstElementChild.style.transform=`scale(${z})`;m.style.height=innerHeight*z+'px';$$('.mini .rw').forEach((x,i)=>{if(i)x.className+=' next'})};
addEventListener('resize',()=>sizeMini());
const V={""")
r("grp(g){grp=g}","grp(g){grp=g},ltab(x){ltab=x}")
# --- parents
cut("  let h=head()+`<h1>Parents</h1>`","  if(tab==='Today'){","""  const wait=n?`<div class="pn"><h2>Waiting for you</h2>${S.req.map(r=>`<div class="li">${av(S.kids.find(k=>k.id===r.k).a)}<div><h3>${nm(r.k)} ${r.t==='time'?`asked for ${r.v} more minutes`:`wants to watch ${byId(r.v).t}`}</h3><span class="mute">${r.t==='time'?'Screen time':'Rated '+rate(byId(r.v).age)}</span></div><div class="set">${B('yes|'+r.id,'Approve','go')}${B('no|'+r.id,'Not now')}</div></div>`).join('')}${W.map(({k,t})=>`<div class="li">${av(k.a)}<div><h3>${esc(k.n)} finished: ${esc(t.t)}</h3><span class="mute">Earns ${t.m} minutes</span></div><div class="set">${B('tyes|'+t.id,`Give ${t.m} min`,'go')}${B('tno|'+t.id,'Not yet')}</div></div>`).join('')}</div>`:'';
  let h=head()+`<div class="fam"><aside>${S.kids.map(x=>`<button class="kid" ${at('sel|'+x.id)} aria-pressed="${x===k}">${av(x.a)}<span><b>${esc(x.n)}</b><small>${x.paused?'Paused':bed(x)?'Bedtime':dur(left(x)/60)+' left'}</small><i><u style="width:${Math.min(100,left(x)/Math.max(60,lim(x)*60)*100)}%"></u></i></span></button>`).join('')}${B('addkid','Add a child')}`;
  if(!k)return h+`</aside><div><h1>Parents</h1><p style="margin:1rem 0">Add a child to set limits and rewards.</p>${pset()}</div></div>`;
  h+=`</aside><div><div class="hd"><h1>${esc(k.n)}</h1><div class="seg">${['Today','Time limits','What they watch','Rewards','Settings'].map(t=>B('tab|'+t,t,'',`aria-pressed="${t===tab}"`)).join('')}</div></div><div class="cols">${tab==='Today'&&n?`<div class="wide">${wait}</div>`:''}`;
""")
r("return h+'</div>'+(tab==='Settings'?'':'')}","return h+'</div></div></div>'}")
cut("  if(tab==='Time limits')","  if(tab==='What they watch')","""  const span=(a,m)=>`<div class="lvl" aria-hidden="true"><i style="width:${m/480*100}%"></i></div>`;
  if(tab==='Time limits')h+=`<div class="pn"><h2>Daily screen time</h2><div>${step('wk','Monday to Friday',dur(k.wk))}${span('wk',k.wk)}</div><div>${step('we','Weekend',dur(k.we))}${span('we',k.we)}</div></div><div class="pn"><h2>Bedtime</h2>${step('bed','TV turns off at',hhmm(k.bed))}<div><div class="day" aria-hidden="true" style="--b:${(k.bed-6)/24*100}%"></div><div class="ends"><span>${hhmm(6)}</span><span>${hhmm(6)}</span></div></div><p class="mute">The TV is available in the bright part and off in the shaded part. Extra time you give after bedtime still works.</p></div>`;
""")
r('<div class="pn"><h2>Apps</h2>${Object.keys(APPS)','<div class="pn"><h2>Apps</h2><div class="two">${Object.keys(APPS)')
r("sw('kapp|'+a,a,!k.off.includes(a))).join('')}</div>","sw('kapp|'+a,a,!k.off.includes(a))).join('')}</div></div>")
i=s.index('<div class="pn"><h2>Individual titles</h2>');j=s.index("`;\n",i)
s=s[:i]+"""<div class="pn wide"><h2>Individual titles</h2><p class="mute">Select a title to switch between following the rating, blocked and allowed.</p><div class="tls">${T.map(t=>{const s=k.blocked.includes(t.id)?'Blocked':k.ok.includes(t.id)?'Allowed':'By rating',on=s==='Allowed'||s==='By rating'&&!k.off.includes(t.app)&&t.age<=k.max;return `<button class="tl ${on?'':'no'}" ${at('ktitle|'+t.id,`aria-label="${esc(t.t)}: ${s}. Change"`)}><span style="${bgi(t.id,1)}"></span><b>${t.t}</b><small>${rate(t.age)}, ${s==='By rating'?(on?'can watch':'not allowed'):s.toLowerCase()}</small></button>`}).join('')}</div></div>"""+s[j:]
# --- sounds
r("dim:0,photo:0})","dim:0,photo:0,snd:0})")
r("function back(){","""let ac;const tick=(f=620,g=.035)=>{if(!look().snd)return;try{ac=ac||new AudioContext;const o=ac.createOscillator(),a=ac.createGain(),n=ac.currentTime;o.frequency.setValueAtTime(f,n);o.frequency.exponentialRampToValueAtTime(f*.7,n+.07);a.gain.setValueAtTime(g,n);a.gain.exponentialRampToValueAtTime(.0001,n+.09);o.connect(a).connect(ac.destination);o.start();o.stop(n+.1)}catch(e){}};
$('main').onscroll=()=>document.body.classList.toggle('scr',$('main').scrollTop>60&&!staged());
function back(){""")
r("e.preventDefault();move(d)});","e.preventDefault();const p=document.activeElement;move(d);if(document.activeElement!==p)tick()});")
r("const act=s=>{if(!s)return;","const act=s=>{if(!s)return;tick(880,.05);")
r("document.body.className=[","document.body.className=[$('main').scrollTop>60&&!staged()&&'scr',")
# --- css
r("@media(max-width:860px){","""body.scr nav:not(:focus-within):not(.mini nav){transform:translate(-50%,-6rem)}body.topn nav{transition:transform .45s var(--e)}body.side.scr nav:not(:focus-within):not(.mini nav){transform:none}
.hd{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:1rem 2rem}
.seg{display:flex;gap:.2rem;padding:.3rem;border-radius:calc(var(--rb) + .3rem);background:var(--glass);box-shadow:inset 0 0 0 1px var(--line);overflow-x:auto;scrollbar-width:none;max-width:100%}
.seg .b{background:none;color:var(--mute);padding-inline:1.15rem;flex:none}.seg .b[aria-pressed=true]{background:var(--fill);color:var(--ink)}.seg .b:focus{background:var(--ink);color:var(--bg);transform:none}
.fam{display:grid;grid-template-columns:17.5rem minmax(0,1fr);gap:2.6rem;align-items:start}.fam aside{display:grid;gap:.7rem;position:sticky;top:1.5rem}
.kid{display:flex;align-items:center;gap:1rem;padding:.9rem 1.1rem .9rem .9rem;border:0;border-radius:calc(var(--r) + .35rem);background:none;text-align:left;cursor:pointer;transition:transform .3s var(--e),background .2s}
.kid .av{width:4rem}.kid>span:last-child{flex:1;display:grid}.kid b{font-size:1.15rem;font-weight:600}.kid small{font-size:.9rem;color:var(--mute)}
.kid i,.lvl{display:block;height:.28rem;border-radius:1rem;background:color-mix(in srgb,currentColor 18%,transparent);margin-top:.5rem;overflow:hidden}.kid u,.lvl i{display:block;height:100%;border-radius:1rem;background:var(--acc)}
.kid[aria-pressed=true]{background:var(--glass);box-shadow:inset 0 0 0 1px var(--line)}.kid:focus{background:var(--ink);color:var(--bg);transform:scale(1.03);box-shadow:0 1rem 2.4rem #0006}.kid:focus small{color:inherit}
.lvl{height:.5rem;margin-top:.9rem}.lvl i{transition:width .4s var(--e)}.wide{grid-column:1/-1}.two{display:grid;grid-template-columns:1fr 1fr;gap:.7rem 3rem}
.li>.av{width:2.9rem;flex:none}
.day{height:2.6rem;border-radius:calc(var(--r)*.5 + .25rem);background:linear-gradient(90deg,var(--acc) var(--b),color-mix(in srgb,var(--ink) 12%,transparent) var(--b))}.ends{display:flex;justify-content:space-between;font-size:.88rem;color:var(--mute);margin-top:.4rem}
.tls{display:grid;grid-template-columns:repeat(auto-fill,minmax(10.5rem,1fr));gap:1.2rem}.tl{display:grid;gap:.15rem;padding:0;border:0;background:none;text-align:left;cursor:pointer;transition:transform .3s var(--e)}.tl span{aspect-ratio:16/9;border-radius:var(--r);background:center/cover;margin-bottom:.4rem;transition:filter .3s,opacity .3s,box-shadow .3s}.tl b{font-weight:600;font-size:.95rem}.tl small{font-size:.88rem;color:var(--mute)}.tl.no span{filter:grayscale(1);opacity:.4}.tl:focus{transform:scale(1.05)}.tl:focus span{box-shadow:0 0 0 .18rem var(--bg),0 0 0 .38rem var(--ink)}
.brow{display:grid;grid-template-columns:repeat(6,1fr);gap:1rem;margin-top:1.4rem}.brow .tile{width:auto;height:5rem;color:#fff;background:center/cover;box-shadow:none}.brow .tile::before{content:"";position:absolute;inset:0;background:#0008}.brow span{position:relative;font-size:1.05rem}
.castp{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.05fr);gap:4rem;align-items:center;min-height:70vh}.devs{display:grid;grid-template-columns:repeat(3,1fr);gap:1rem}.devs .tile{width:auto;height:8.4rem}.devs svg{width:3rem;height:3rem;stroke-width:1}
.tvset{position:relative;padding:.45rem;border-radius:.7rem;background:linear-gradient(#3a3a3d,#0c0c0d 12%);box-shadow:0 3rem 5rem -1rem #000a,0 0 0 1px #0008}.tvset>div{aspect-ratio:16/9;border-radius:.3rem;background:center/cover;display:grid;place-items:end start}.tvset span{display:flex;align-items:center;gap:.7rem;margin:1.4rem;padding:.55rem 1.2rem;border-radius:9rem;background:#000a;color:#fff;font-weight:600}.tvset svg{width:1.4rem}.tvset::after{content:"";position:absolute;left:18%;right:18%;top:100%;height:1.5rem;background:linear-gradient(90deg,#1b1b1d,#1b1b1d) 0 0/.5rem 100% no-repeat,linear-gradient(#1b1b1d,#1b1b1d) 100% 0/.5rem 100% no-repeat}
.tune{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.35fr);gap:2.4rem;margin-top:1.8rem;align-items:start}
.mini{position:relative;overflow:hidden;border-radius:.9rem;box-shadow:0 0 0 .4rem #0b0b0c,0 0 0 .46rem #55555a,0 2.5rem 5rem #0009}.mini>div{position:absolute;left:0;top:0;width:100vw;height:100vh;transform-origin:0 0;background:var(--bg)}.mini *{animation:none!important}.mini main{transform:none!important}
@media(max-width:860px){
 .fam,.castp,.tune{grid-template-columns:minmax(0,1fr);gap:1.4rem}.fam aside{position:static}.mini{order:-1;width:62%;margin:auto}.brow{grid-template-columns:repeat(3,1fr)}.two{grid-template-columns:1fr}.devs .tile{height:7rem}body.scr nav:not(.mini nav),body.side.scr nav:not(.mini nav){transform:none!important}""")
r(".who .av{width:6.5rem;height:6.5rem}",".who .av{width:6.4rem;height:6.4rem}")
open(f,'w',encoding='utf-8').write(s)
