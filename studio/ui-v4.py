import re
BAD=[]
f='studio/index.html';s=open(f,encoding='utf-8').read()
if 'clear:`' not in s:
    s=s.replace("marquee:`vec3 render","clear:`vec3 render(vec2 p){vec3 c=mix(vec3(.010,.012,.018),vec3(.030,.036,.052),S(-1.,1.,p.y));vec2 q=p-vec2(.55,-2.35);float d=length(q)-2.25;c+=vec3(.62,.74,.95)*exp(-max(d,0.)*3.2)*.20*S(-2.2,.4,p.x);c+=vec3(1.,.80,.66)*exp(-max(d,0.)*11.)*.34*S(-1.5,.7,p.x);c+=vec3(1.,.95,.9)*exp(-abs(d)*120.)*.55*S(-1.3,.8,p.x);if(d<0.)c=mix(vec3(.010,.012,.018),c,exp(d*16.));return c;}`,\nmarquee:`vec3 render",1)
    open(f,'w',encoding='utf-8').write(s)
f='index.html';s=open(f,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    if s.count(a)!=n: BAD.append((a[:110],s.count(a)))
    s=s.replace(a,b)
def cut(a,b,new):
    global s
    i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
s=s.replace('&family=Figtree:wght@400..800','&family=Inter:opsz,wght@14..32,300..700')
s=s.replace('box-shadow:inset 0 0 0 1px var(--line);','').replace(';box-shadow:inset 0 0 0 1px var(--line)}','}')
r("seventeen full looks","eighteen full looks")
r("cubic-bezier(.22,.8,.24,1)","cubic-bezier(.32,.72,0,1)")
r("--pad:clamp(16px,4rem,9vw)","--pad:clamp(16px,4.6rem,9vw)")
# type: one precise family for interface text
r("""F={i:"'Instrument Sans',system-ui,sans-serif",g:"Figtree,system-ui,sans-serif\"""","""F={i:"Inter,system-ui,sans-serif",g:"Inter,system-ui,sans-serif\"""")
r("const LOOKS=Object.fromEntries([","const LOOKS=Object.fromEntries([\n ['clear','Clear','Quiet, dark and precise','TV style','#08090c','#f5f5f7','#a1a1a8','#f5f5f7','#08090c',.75,F.i,F.i,600,'-.035em','Cinema','Top'],")
r("look:mkLook('atelier')},saved","look:mkLook('clear')},saved")
r("let photo={};","if(!S.v4){S.v4=1;const l=S.adult.look;if(l.k==='atelier'&&l.lay==='Theme'&&l.nav==='Theme'&&l.acc===-1&&l.font==='Theme'&&!l.photo)l.k='clear'}\nlet photo={};")
r("v:1,me:'adult'","v:1,v4:1,me:'adult'")
# header: profile picture, time left, clock. Reviews move to a badge in the menu.
r("${av(me().a)}${esc(me().n)}</button>${K()","${av(me().a)}</button>${K()")
r(":S.req.length+waits().length?B('go|parents',S.req.length+waits().length+' to review'):''}",":''}")
r("${ic(c)}<span>${n}</span></button>`","${ic(c)}<span>${n}</span>${i==='parents'&&S.req.length+waits().length?`<sup aria-label=\"${S.req.length+waits().length} to review\">${S.req.length+waits().length}</sup>`:''}</button>`")
r('<p class="meta"><b>${rate(t.age)}</b><span>${t.app}</span><span>${dur(t.len)}</span>${S.prog[S.me]?.[t.id]?`<span>${dur(t.len*(1-S.prog[S.me][t.id]))} left</span>`:\'\'}</p>','<p class="meta"><span>${t.app}</span><span>${S.prog[S.me]?.[t.id]?dur(t.len*(1-S.prog[S.me][t.id]))+\' left\':dur(t.len)}</span><span>${rate(t.age)}</span></p>')
# looks: grouped gallery with names underneath
r("G=['All',...new Set(Object.values(LOOKS).map(t=>t.g))]","G=[...new Set(Object.values(LOOKS).map(t=>t.g))]")
i=s.index('  return top+`<div class="chips">');j=s.index(" mytime(){",i)
s=s[:i]+"""  return top+G.map(g=>`<h2 class="gh">${g}</h2><div class="looks">${Object.entries(LOOKS).filter(([,t])=>t.g===g).map(([i,t])=>`<button class="lk2" ${at('theme|'+i)} data-w="${i}" aria-pressed="${l.k===i}"><span class="look" style="${bgi(i,1)}"></span><b>${t.n}</b><small>${t.d}</small></button>`).join('')}</div>`).join('')},
"""+s[j:]
r(".look[aria-pressed=true],.looks button",".lk2[aria-pressed=true],.looks button")
r("grp(g){grp=g},","")
r("let grp='All',v='home'","let v='home'")
# player: icon controls
r("const ic=n=>","Object.assign(P,{play:'M8 5v14l11-7z',pause:'M9 5v14M15 5v14',rew:'M12 5a7.5 7.5 0 1 1-7.2 5.4M4 4.5v6h6',fwd:'M12 5a7.5 7.5 0 1 0 7.2 5.4M20 4.5v6h-6',x:'M6 6l12 12M18 6L6 18',check:'M5 12.5l4.5 4.5L19 7.5'});\nconst ic=n=>")
i=s.index('<div class="trk"><i style="width:${p*100}%"></i></div><div class="li">');j=s.index('</div></div></div>`}',i)
s=s[:i]+"""<div class="trk"><i style="width:${p*100}%"></i></div><div class="pb"><span data-pos>${dur(p*t.len)} of ${dur(t.len)}</span><div>${B('seek|-1',ic('rew'),'','aria-label="Back 1 minute"')}${B('toggle',ic(f.on?'pause':'play'),'','data-first aria-label="'+(f.on?'Pause':'Play')+'"')}${B('seek|1',ic('fwd'),'','aria-label="Forward 1 minute"')}</div><span>${K()?`<span data-left>${dur(left(K())/60)}</span> of screen time left`:''}${B('exit',ic('x'),'','aria-label="Stop"')}</span>"""+s[j+len('</div>'):]
# motion: tilt on arrival, and the card opens into its page
r("if(document.activeElement!==p)tick()","const q=document.activeElement;if(q!==p){tick();lean(q,d)}")
r("const navCur=()=>","""const calm=()=>!look().move||matchMedia('(prefers-reduced-motion:reduce)').matches;
const lean=(e,d)=>{if(calm()||small()||look().foc!=='Lift'||!e.matches('.card,.tile'))return;const a={l:'rotateY(-11deg)',r:'rotateY(11deg)',u:'rotateX(9deg)',d:'rotateX(-9deg)'}[d];e.animate([{transform:`perspective(48rem) ${a} scale(1)`},{transform:'perspective(48rem) scale(1.08)'}],{duration:620,easing:'cubic-bezier(.32,.72,0,1)'})};
const navCur=()=>""")
r("const act=s=>{","""const morph=(from,to)=>{const a=from();if(!a||!document.startViewTransition||calm()||document.hidden){render();return}a.style.viewTransitionName='hero';document.startViewTransition(()=>{a.style.viewTransitionName='';render();const b=to();if(b){b.style.viewTransitionName='hero';b.style.animation='none'}}).finished.finally(()=>{const b=to();if(b)b.style.viewTransitionName=''})};
const cardPic=()=>document.activeElement?.closest?.('.card')?.querySelector('.p');
const act=s=>{""")
r("if(!A[n](...x)||ov)render()};","const was=ov?.m;if(n==='title'&&!was){const p=cardPic();A.title(...x);morph(()=>p,()=>$('.det .pic'));return}if(n==='close'&&was==='title'){shut();return}if(!A[n](...x)||ov)render()};\nconst shut=()=>{const p=$('.det .pic');ov=null;morph(()=>p,cardPic)};")
r("function back(){if(ov)ov=null;","function back(){if(ov?.m==='title'){shut();return}if(ov)ov=null;")
# css layer
r("@media(max-width:860px){\n .fam","""/* restraint: one highlight at a time, borderless surfaces, quieter type */
h1{font-size:clamp(2rem,3rem,9vw)}h2{font-size:1.3rem}h3{font-weight:500}
.b{font-weight:500;border-radius:9rem}.b.go{background:color-mix(in srgb,var(--ink) 26%,transparent);color:var(--ink)}
.b.go:focus,.b:focus{background:var(--ink);color:var(--bg);box-shadow:0 .9rem 2.2rem #0005;transform:scale(1.06)}
.b[aria-pressed=true]{background:color-mix(in srgb,var(--ink) 30%,transparent);color:var(--ink)}.b[aria-pressed=true]:focus{background:var(--ink);color:var(--bg)}
.set:has(>[aria-pressed]){gap:.35rem}.set:has(>[aria-pressed]) .b:not([aria-pressed=true],:focus){background:none;color:var(--mute)}
nav button{font-weight:500}body.topn nav,.pill,.seg,.dock .track{-webkit-backdrop-filter:blur(30px) saturate(1.6);backdrop-filter:blur(30px) saturate(1.6)}
nav sup{display:grid;place-items:center;min-width:1.25rem;height:1.25rem;padding:0 .3rem;margin-left:-.2rem;border-radius:9rem;background:#ff453a;color:#fff;font-size:max(12px,.74rem);font-weight:600;line-height:1}
header .me{padding:.2rem}.me .av{width:2.7rem}.me:focus{background:none;transform:scale(1.08);box-shadow:0 0 0 .2rem var(--ink)}
header .clock{font-weight:500;font-size:1.15rem}header .pill{font-weight:500}
.meta{gap:.4rem 0}.meta span+span::before{content:"";display:inline-block;width:.22rem;height:.22rem;border-radius:50%;background:currentColor;margin:0 .75rem;vertical-align:middle}
#info{height:46vh}#info p{max-width:30rem;color:var(--mute)}#info .meta{color:var(--ink)}
#rows{top:66.5vh}.ribbon #rows{top:53vh}.rw{padding-bottom:3rem}.rw>h2{font-weight:500;font-size:1rem;color:var(--mute)}.rw.next{opacity:.32}
.track{gap:1.5rem}.rib .track{gap:1.1rem}.big{font-size:4.3rem}
.card .p::after{background:linear-gradient(0deg,#0009,#0000 46%);box-shadow:none}
.card::after,.tile::after{content:"";position:absolute;inset:0;border-radius:inherit;background:radial-gradient(120% 90% at 22% -12%,#fff6,#fff0 58%);opacity:0;transition:opacity .5s;pointer-events:none}
body.flift .card:focus::after,body.flift .tile:focus::after{opacity:1}
body.flift .card:focus,body.flift .tile:focus{transform:scale(1.08);box-shadow:0 2rem 3.4rem -.4rem #000b}
.card,.tile{transition-duration:.5s}.track:has(:focus)>:not(:focus){opacity:.82}
.dock .tile{background:color-mix(in srgb,var(--ink) 14%,transparent);color:var(--ink);box-shadow:none}.dock .tile:focus{background:var(--ink);color:var(--bg)}.tile{font-weight:500}
.pn{padding:1.8rem;gap:1.3rem;border-radius:1.6rem;background:color-mix(in srgb,var(--glass) 78%,transparent)}
.pn h2,.fam h2{font:600 1.15rem var(--font);letter-spacing:-.01em}.cols{gap:1.6rem;margin-top:2rem}
.seg{border-radius:9rem;padding:.25rem}.seg .b{min-height:max(44px,2.5rem)}.fam{gap:3.6rem}.kid{border-radius:1.6rem}.kid b{font-weight:600}.fam aside>.b{background:none;color:var(--mute);justify-self:start}.fam aside>.b:focus{background:var(--ink);color:var(--bg)}
.bars i{border-radius:.5rem}
.gh{font:500 1rem var(--font)!important;letter-spacing:0;color:var(--mute);margin:2.4rem 0 1rem}.looks{grid-template-columns:repeat(auto-fill,minmax(min(46%,13.4rem),1fr));gap:1.6rem 1.8rem;margin:0}
.lk2{display:grid;gap:.1rem;padding:0;border:0;background:none;text-align:left;cursor:pointer;align-content:start}.lk2 .look{display:block;margin-bottom:.75rem;border-radius:1rem;transition:transform .5s var(--e),box-shadow .5s}.lk2 .look::after{display:none}.lk2 b{font-weight:500}.lk2 small{font-size:.88rem;color:var(--mute);line-height:1.35}
.lk2 .look{position:relative;inset:auto}.lk2[aria-pressed=true] .look{box-shadow:0 0 0 .2rem var(--bg),0 0 0 .36rem var(--ink)}.lk2:focus .look{transform:scale(1.07);box-shadow:0 1.6rem 3rem -.3rem #000a}.lk2[aria-pressed=true]:focus .look{box-shadow:0 0 0 .2rem var(--bg),0 0 0 .36rem var(--ink),0 1.6rem 3rem #000a}
.pin{background:none;box-shadow:none}.pin .in{gap:1.6rem}.pin h2{font-size:1.6rem}.keys{gap:1rem 1.4rem;justify-items:center}.keys .b{width:4.7rem;height:4.7rem;font-size:1.7rem;font-weight:400}.keys .b:is([data-a=close],[data-a="d|x"]){background:none;font-size:1rem;color:var(--mute)}.keys .b:is([data-a=close],[data-a="d|x"]):focus{background:var(--ink);color:var(--bg)}
.who{gap:1.4rem 4rem}#ov.on:has(.who)>div{gap:3.4rem!important}
.det .txt{gap:1.1rem;padding-bottom:3.6rem}.det .txt>p{color:var(--mute);max-width:32rem;font-size:1.08rem}.det .txt>.meta{color:var(--ink)}.det .b.go{padding-inline:2.4rem}.det .more{margin-top:2.6rem}.det .more h2{font-weight:500;color:var(--mute);font-size:1rem}
.ctl{gap:1.4rem}.ctl .lt{font-size:2rem}.trk{height:.42rem}.pb{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:1rem;color:#fffc;font-variant-numeric:tabular-nums}.pb>div{display:flex;gap:1rem;align-items:center}.pb>span:last-child{display:flex;align-items:center;justify-content:flex-end;gap:.4rem 1.2rem}.pb .b{width:3.4rem;height:3.4rem;padding:0;background:none}.pb>div .b:nth-child(2){width:4.4rem;height:4.4rem;background:#fff3}.pb .b:focus{background:#fff;color:#111}.pb .b svg{width:1.5rem;height:1.5rem}.pb>div .b:nth-child(2) svg{width:1.9rem;height:1.9rem}
.castp{gap:6rem}.devs .tile{background:color-mix(in srgb,var(--ink) 9%,transparent)}
.brow{grid-template-columns:repeat(6,auto);justify-content:start;gap:.6rem}.brow .tile{height:max(44px,2.75rem);background:var(--fill)!important;color:var(--ink);padding:0 1.35rem;border-radius:9rem}.brow .tile::before,.brow .tile::after{display:none}.brow span{font-size:1rem}.brow .tile:focus{background:var(--ink)!important;color:var(--bg)}
::view-transition-group(hero){animation-duration:.62s;animation-timing-function:cubic-bezier(.32,.72,0,1)}::view-transition-old(hero),::view-transition-new(hero){height:100%;width:100%;object-fit:cover}::view-transition-old(root),::view-transition-new(root){animation-duration:.4s}
@media(max-width:860px){
 #rows,.ribbon #rows{top:auto}#info,.calmy #info,.ribbon #info{height:auto!important}.brow{grid-template-columns:repeat(3,auto)}.pb{grid-template-columns:1fr}.pb>*{justify-content:center!important;justify-self:center}.castp{gap:2.4rem}.big,.det .big{font-size:2.7rem}.fam{gap:1.4rem}nav sup{position:absolute;margin:-.2rem 0 0 2.2rem}
 .fam""")
if BAD:
    print(*BAD,sep='\n');raise SystemExit(1)
open(f,'w',encoding='utf-8').write(s)
E=s.rindex('<script>')+8
open('studio/_c.js','w',encoding='utf-8').write(s[E:s.rindex('</script>')])
