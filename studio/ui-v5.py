import sys
BAD=[]
f='index.html';s=open(f,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    if s.count(a)!=n: BAD.append((a[:110],s.count(a)))
    s=s.replace(a,b)
# focus returns to the card you opened
r("const shut=()=>{const p=$('.det .pic');ov=null;morph(()=>p,cardPic)};","const shut=()=>{const p=$('.det .pic');ov=null;morph(()=>p,()=>{const e=$$('main .card').find(b=>b.dataset.a==='title|'+from0);if(e&&document.activeElement!==e)e.focus({preventScroll:true});return cardPic()})};")
r("if(n==='title'&&!was){","if(n==='title'&&!was){from0=x[0];")
r("const morph=","let from0='';const morph=")
r("header .me{padding:.2rem}.me .av{width:2.7rem}","header .me{padding:.2rem}.me .av{width:2.7rem;height:2.7rem}")
# family account
r("let photo={};const pkey","S.acct=S.acct||{plan:'Family',tvs:[{n:'Living room',here:1},{n:'Kids’ room'}],code:''};\nlet photo={};const pkey")
r("${B('addkid','Add a child')}`;","${B('addkid','Add a child')}<button class=\"kid ac\" ${at('sel|acct')} aria-pressed=\"${sel==='acct'}\"><span><b>Family account</b><small>${S.acct.plan} plan, ${S.acct.tvs.length} ${S.acct.tvs.length===1?'TV':'TVs'}</small></span></button>`;\n  if(sel==='acct')return h+`</aside><div>${acct()}</div></div>`;")
r("const pset=()=>","""const PLANS=[['Free','One TV',['1 TV, 1 child','Time limits and PIN','4 looks']],['Family','For most homes',['3 TVs, 5 children','Rewards and phone approvals','Every look and your own photo']],['Family Plus','For bigger homes',['6 TVs, unlimited children','Weekly viewing summary','New looks first']]];
const acct=()=>{const a=S.acct;return `<h1>Family account</h1><p class="mute" style="margin-top:.7rem">Preview with sample details. Nothing here signs in or takes payment.</p>
 <div class="plans">${PLANS.map(([n,d,l])=>`<button class="plan" ${at('plan|'+n)} aria-pressed="${a.plan===n}"><b>${n}</b><small>${a.plan===n?'Your plan':d}</small><ul>${l.map(x=>`<li>${ic('check')}<span>${x}</span></li>`).join('')}</ul></button>`).join('')}</div>
 <div class="cols"><div class="pn"><h2>Your TVs</h2>${a.tvs.map((t,i)=>`<div class="li"><div><h3>${esc(t.n)}</h3><span class="mute">${t.here?'This TV':'Limits and looks stay in step'}</span></div>${t.here?'':`<div class="set">${B('untv|'+i,'Remove')}</div>`}</div>`).join('')}</div>
 <div class="pn"><h2>Use your phone</h2><p class="mute">Approve requests, give time and pause the TV from anywhere.</p>${a.code?`<div class="code" aria-label="Pairing code ${a.code}">${a.code}</div><p class="mute sm">Sample code. The phone app is not built yet.</p>`:`<div>${B('pair','Show pairing code')}</div>`}</div></div>`};
const pset=()=>""")
r(" sel(id){sel=id},"," sel(id){sel=id},plan(n){S.acct.plan=n;toast(n+' plan selected')},untv(i){const[t]=S.acct.tvs.splice(+i,1);toast(t.n+' removed')},pair(){S.acct.code=Math.random().toString(36).slice(2,8).toUpperCase().padEnd(6,'7')},")
r("/* restraint: one highlight","""main .ac{margin-top:1.2rem;padding-left:1.2rem}.plans{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.2rem;margin-top:2rem}
.plan{display:grid;align-content:start;gap:.2rem;padding:1.6rem;border:0;border-radius:1.6rem;background:color-mix(in srgb,var(--glass) 78%,transparent);text-align:left;cursor:pointer;transition:transform .5s var(--e),background .2s,box-shadow .3s}.plan b{font-size:1.35rem;font-weight:600}.plan small{font-size:.95rem;color:var(--mute)}.plan ul{list-style:none;margin:1.3rem 0 0;padding:0;display:grid;gap:.6rem}.plan li{display:flex;gap:.7rem;line-height:1.35}.plan svg{width:1.15rem;height:1.15rem;flex:none;margin-top:.1rem}
.plan[aria-pressed=true]{box-shadow:inset 0 0 0 .16rem var(--ink)}.plan:focus{background:var(--ink);color:var(--bg);transform:scale(1.04);box-shadow:0 1.6rem 3rem -.3rem #000a}.plan:focus small{color:inherit}.code{font-size:2.6rem;font-weight:600;letter-spacing:.22em;font-variant-numeric:tabular-nums}
/* restraint: one highlight""")
r("}.pb{grid-template-columns:1fr}","}.plans{grid-template-columns:1fr}.pb{grid-template-columns:1fr}")
if BAD:
    print(*BAD,sep='\n');raise SystemExit(1)
open(f,'w',encoding='utf-8').write(s)
E=s.rindex('<script>')+8
open(sys.argv[1],'w',encoding='utf-8').write(s[E:s.rindex('</script>')])
