# Adds the hooks that let app/live.js run index.html against the account server. Already applied; kept as history.
import sys
BAD=[]
f='index.html';s=open(f,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    if s.count(a)!=n: BAD.append((a[:110],s.count(a)))
    s=s.replace(a,b)
r("const $=q=>document.querySelector(q)","/* Set only when the account server sends this page; otherwise this is the stand-alone preview. */\nconst LIVE=window.VelaLive,PHONE=LIVE?.phone,HOME=PHONE?'parents':'home';\nconst $=q=>document.querySelector(q)")
r("let S;try{S=JSON.parse(localStorage.getItem('vela1'))}catch(e){}","let S;if(LIVE)S=LIVE.blank();else try{S=JSON.parse(localStorage.getItem('vela1'))}catch(e){}")
r("const save=()=>{try{","const save=()=>{if(LIVE)return LIVE.save();try{")
r("""${at('who','aria-label="Switch profile"')}""","""${at('who',`aria-label="${PHONE?'Family account':'Switch profile'}"`)}""")
r("k?['mytime','My time','time']:['parents','Parents','shield']];","k?['mytime','My time','time']:['parents',PHONE?'Family':'Parents','shield']].filter(n=>!PHONE||['look','parents'].includes(n[0]));if(PHONE)N.reverse();")
r("go(x){if(x==='parents'&&!open){","go(x){if(x==='parents'&&!open&&!PHONE){")
r("who(){ov={m:'who'}}","who(){if(PHONE){v='parents';sel='acct'}else ov={m:'who'}}")
r("else if(v!=='home'){v='home';open=0}else return;render()}","else if(v!==HOME){v=HOME;open=0}else return;render()}")
r("if(!full&&!ov&&Date.now()-idle>3e5)","if(!PHONE&&!full&&!ov&&Date.now()-idle>3e5)")
r("if(S.day!==day()){","if(S.day!==day()&&LIVE)LIVE.newDay();else if(S.day!==day()){")
r("else if(ov.first===ov.p){S.pin=ov.p;","else if(ov.first===ov.p){if(LIVE){const o=ov,p=ov.p;ov.p='';LIVE.setPin(p).then(()=>{if(ov===o)ov=null;toast('PIN changed on every TV');render()},e=>{o.first='';o.h='Choose a new PIN';o.e=e.message;if(ov===o)render()});return}S.pin=ov.p;")
r("  if(ov.p===S.pin){bad=0;","  if(LIVE){const o=ov;if(o.w)return;o.w=1;LIVE.unlock(o.p).then(()=>{if(ov!==o)return;ov=null;o.cb();render()},e=>{o.w=0;o.p='';o.e=e.message;if(ov===o)render()});return}\n  if(ov.p===S.pin){bad=0;")
r("f(){S.kids=S.kids.filter(x=>x!==k);","f(){S.kids=S.kids.filter(x=>x.id!==k.id);")
r("const acct=()=>{const a=S.acct;","const acct=()=>{if(LIVE)return LIVE.acct();const a=S.acct;")
r("const pset=()=>`","const pset=()=>LIVE?`<div class=\"pn\"><h2>Parent PIN</h2><p class=\"mute\">One PIN for every TV. Changing it here changes it everywhere.</p><div>${B('newpin','Change parent PIN')}</div></div>`:`")
r("""<p class="mute sm">Earlier days are sample data.</p>""","""${LIVE?'':'<p class="mute sm">Earlier days are sample data.</p>'}""")
r("""Add a child to set limits and rewards.</p>${pset()}""","""Add a child to set limits and rewards.</p>${PHONE&&!S.acct.tvs.length?`<p style="margin:0 0 1rem">Then link your TV under Family account.</p>`:''}${pset()}""")
r("\nrender();\n}\n</script>","""
if(LIVE)LIVE.boot({get S(){return S},set S(x){S=x},A,LOOKS,PLANS,photo,byId,left,dur,at,B,ic,esc,toast,render,v:()=>v,asking:()=>ov?.m==='pin',
 home(m){v=HOME;open=0;q='';drop();ov=m?{m}:null},sure(o){ov={m:'sure',...o}}});
else render();
}
</script>""")
r("/* restraint: one highlight","""#gate{position:fixed;inset:0;z-index:15;display:none;overflow:auto;padding:max(2rem,6vh) 1.5rem}#gate.on{display:grid;place-items:center}#gate>*{animation:pop .5s var(--e)}
#gate form{width:min(100%,24rem);display:grid;gap:.5rem}#gate h1{font-size:clamp(1.9rem,2.5rem,8vw);margin-bottom:.4rem}#gate p{color:var(--mute);line-height:1.5}#gate label{font-weight:500;margin-top:.9rem}#gate small{font-size:.92rem;color:var(--mute)}
#gate input{width:100%;min-height:3.2rem;padding:.4rem 1.1rem;font-size:max(16px,1.05rem);border:0;border-radius:1rem;background:var(--fill);color:var(--ink)}#gate input:focus{outline:.16rem solid var(--ink);outline-offset:.15rem}#gate .up{text-transform:uppercase;letter-spacing:.18em;font-weight:600}
#gate .err{color:#ff8a80;min-height:1.5em;margin-top:.5rem}#gate .b{justify-content:center;min-height:3.1rem}#gate .b.go{background:var(--ink);color:var(--bg)}#gate .b.go:disabled{opacity:.5}#gate .b:not(.go){background:none;color:var(--mute)}#gate .b:not(.go):focus{color:var(--ink);transform:none;box-shadow:inset 0 0 0 .14rem var(--ink)}
.link{text-align:center;display:grid;gap:1.4rem;justify-items:center;max-width:44rem}.link p{font-size:1.25rem}.link b{color:var(--ink);font-weight:600}#gate .link h1{font-size:3.2rem}.link .code{font-size:6rem;letter-spacing:.12em;margin:.8rem 0;color:var(--ink)}
/* restraint: one highlight""")
if BAD:
    print(*BAD,sep='\n');raise SystemExit(1)
open(f,'w',encoding='utf-8').write(s)
E=s.rindex('<script>')+8
open(sys.argv[1],'w',encoding='utf-8').write(s[E:s.rindex('</script>')])
p='studio/pack.py';t=open(p,encoding='utf-8').read()
a='b="\\nrender();\\n}\\n</script>"';assert t.count(a)==1
t=t.replace(a,'b="\\nelse render();\\n}\\n</script>"').replace('s=s.replace(b,"\\nrender();','s=s.replace(b,"\\nelse render();')
open(p,'w',encoding='utf-8').write(t)
