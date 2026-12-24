import re
s=open('index.html',encoding='utf-8').read()
def cut(a,b,new):
    global s
    i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:80],s.count(a)); s=s.replace(a,b)
# ---------- head ----------
cut('<meta name="claude:search"','<meta name="viewport"','''<meta name="claude:search" content="An interactive smart TV home screen, driven by arrow keys, Enter and Esc like a remote. Browse cinematic rendered artwork, switch between seventeen full looks from glass shelf and billboard to ink wash, stained glass and kintsugi, and fine-tune each one. Includes child profiles, screen time limits, bedtimes, age ratings, tasks that earn minutes, and casting. Also known as a TV OS, TV launcher or parental controls prototype.">
''')
cut('<link rel="stylesheet"','<style>','''<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&family=Baloo+2:wght@500..800&family=Bodoni+Moda:opsz,wght@6..96,400..600&family=Cinzel:wght@400..600&family=Cormorant+Garamond:wght@400;500;600&family=DM+Serif+Display:ital@0;1&family=Figtree:wght@400..800&family=Instrument+Sans:wght@400..700&family=Nunito:wght@500..900&family=Outfit:wght@200..700&family=Shippori+Mincho:wght@500;700&family=Sora:wght@200..700&family=Space+Grotesk:wght@300..700&family=Unbounded:wght@300..800&display=swap">
''')
cut('<style>','</head>','''<style>
*{box-sizing:border-box;min-width:0}
html{height:100%;font-size:clamp(15px,1.22vw,46px);--e:cubic-bezier(.22,.8,.24,1);--pad:clamp(16px,4rem,9vw)}
html.big{font-size:clamp(17px,1.42vw,54px)}
body{height:100%;margin:0;overflow:hidden;background:var(--bg);color:var(--ink);font:1rem/1.5 var(--font);-webkit-font-smoothing:antialiased}
button,input{font:inherit;color:inherit}
h1,h2,h3,p{margin:0}
h1,h2{font-family:var(--disp);font-weight:var(--dw);line-height:1.08;letter-spacing:var(--tr);text-wrap:balance}
h1{font-size:clamp(2.1rem,3.3rem,9vw)}h2{font-size:1.4rem}h3{font-size:1rem;font-weight:600}
svg{display:block}.mute{color:var(--mute)}.sm{font-size:.88rem}
/* backdrop */
#scene{position:fixed;inset:0;overflow:hidden;background:var(--bg)}
#scene i{position:absolute;inset:0;background:center/cover no-repeat;opacity:0;transition:opacity .9s ease;will-change:opacity}
#scene i.on{opacity:1}
body.move #scene i.on{animation:drift 26s ease-out forwards}@keyframes drift{from{transform:scale(1.001)}to{transform:scale(1.07)}}
#scene::after{content:"";position:absolute;inset:0;transition:opacity .6s,background .6s}
#scene.art::after{background:linear-gradient(90deg,var(--bg) 0,color-mix(in srgb,var(--bg) 78%,transparent) 26%,transparent 62%),linear-gradient(0deg,var(--bg) 4%,color-mix(in srgb,var(--bg) 82%,transparent) 30%,transparent 62%)}
#scene.wall::after{background:linear-gradient(0deg,color-mix(in srgb,var(--bg) 82%,transparent),transparent 62%)}
#scene.page::after{background:color-mix(in srgb,var(--bg) var(--veil),transparent)}
#scene.none i{opacity:0}
/* frame */
#tv{position:relative;height:100%}
main{height:100%;overflow:hidden auto;padding:0 var(--pad) 4rem;position:relative;scrollbar-width:none}
main::-webkit-scrollbar,.track::-webkit-scrollbar,.chips::-webkit-scrollbar{display:none}
body.side main{padding-left:8.4rem}
main.home{overflow:hidden}
main.in>*:not(header):not(.stage){animation:rise .5s var(--e) backwards}main.in>*:nth-child(3){animation-delay:.05s}main.in>*:nth-child(n+4){animation-delay:.1s}
@keyframes rise{from{opacity:0;transform:translateY(1.4rem)}}
nav{position:fixed;z-index:4;display:flex}
nav button{display:flex;align-items:center;gap:.6rem;border:0;background:none;cursor:pointer;border-radius:9rem;min-height:44px;font-weight:500;color:var(--mute);transition:background .2s,color .2s,transform .25s var(--e)}
nav svg{width:1.35rem;height:1.35rem;flex:none}
nav [aria-current]{color:var(--ink)}
body.topn nav{top:1.5rem;left:50%;transform:translateX(-50%);padding:.25rem;gap:.1rem;border-radius:9rem;background:var(--glass);box-shadow:inset 0 0 0 1px var(--line)}
body.topn nav button{padding:.45rem 1.15rem}body.topn nav svg{display:none}
body.topn nav [aria-current]{background:var(--fill)}
body.side nav{inset:0 auto 0 0;flex-direction:column;justify-content:center;gap:.35rem;padding:0 1.5rem;width:6.6rem;transition:width .35s var(--e)}
body.side nav::before{content:"";position:absolute;inset:0 -9rem 0 0;background:linear-gradient(90deg,var(--bg) 40%,transparent);opacity:0;transition:opacity .35s;pointer-events:none}
body.side nav:focus-within{width:15rem}body.side nav:focus-within::before{opacity:1}
body.side nav button{position:relative;width:3.6rem;padding:0 1.1rem;height:3.3rem;overflow:hidden;white-space:nowrap;transition:width .35s var(--e),background .2s,color .2s}
body.side nav:focus-within button{width:11.5rem}
body.side nav [aria-current]::after{content:"";position:absolute;left:.35rem;top:50%;width:.22rem;height:1.1rem;margin-top:-.55rem;border-radius:1rem;background:var(--acc)}
#tv.lock nav{display:none}#tv.lock main{padding-inline:var(--pad)}
header{display:flex;align-items:center;gap:.9rem;padding:1.5rem 0;position:relative;z-index:3;min-height:6rem}
header .me{margin-right:auto}
.me{display:flex;align-items:center;gap:.7rem;min-height:44px;padding:.25rem .95rem .25rem .3rem;border:0;border-radius:9rem;background:none;cursor:pointer;font-weight:600}
.me .av{width:2.4rem;height:2.4rem}
.pill{display:inline-flex;align-items:center;gap:.5rem;min-height:2.3rem;padding:.3rem 1rem;border-radius:99px;background:var(--glass);box-shadow:inset 0 0 0 1px var(--line);font-weight:600;font-size:.92rem;font-variant-numeric:tabular-nums}
.clock{font-size:1.3rem;font-weight:500;font-variant-numeric:tabular-nums;margin-left:.4rem}.clock:empty{display:none}.clock svg{width:2.6rem;height:2.6rem}
/* controls */
.b{display:inline-flex;align-items:center;justify-content:center;gap:.55rem;min-height:max(44px,2.75rem);padding:.45rem 1.35rem;border:0;border-radius:var(--rb);background:var(--fill);cursor:pointer;font-weight:600;text-align:center;transition:transform .25s var(--e),background .2s,color .2s,box-shadow .25s}
.b.go{background:var(--acc);color:var(--ai)}.b[disabled]{opacity:.5;cursor:default}
.b[aria-pressed=true]{background:color-mix(in srgb,var(--ink) 88%,var(--bg));color:var(--bg)}
.set{display:flex;flex-wrap:wrap;gap:.55rem}
:focus{outline:none}
.b:focus,nav button:focus,.me:focus,.sw:focus{background:var(--ink);color:var(--bg);transform:scale(1.045);box-shadow:0 .7rem 1.8rem #0006;z-index:1}
.b.go:focus{background:var(--acc);color:var(--ai);box-shadow:0 0 0 .18rem var(--bg),0 0 0 .36rem var(--ink),0 .7rem 1.8rem #0006}
input[type=text]:focus,label:focus-within,.sws button:focus{outline:.18rem solid var(--ink);outline-offset:.2rem}
/* cards */
.card{position:relative;flex:none;width:calc(var(--card)*1rem);aspect-ratio:16/9;padding:0;border:0;background:var(--fill);cursor:pointer;border-radius:var(--r);transition:transform .38s var(--e),box-shadow .38s var(--e),opacity .3s;text-align:left;color:#fff}
.card .p{position:absolute;inset:0;border-radius:inherit;overflow:hidden;background:center/cover}
.card .p::after{content:"";position:absolute;inset:0;background:linear-gradient(0deg,#000b,#0000 58%);box-shadow:inset 0 0 0 1px #ffffff1c;border-radius:inherit}
.card .lt{position:absolute;z-index:1;left:.95rem;right:.95rem;bottom:.8rem;font-size:calc(var(--card)*.074rem);line-height:1.05;text-shadow:0 .1rem .7rem #0009}
.card .pr{position:absolute;z-index:1;left:.95rem;right:.95rem;bottom:.42rem;height:.2rem;border-radius:1rem;background:#fff5}.card .pr i{display:block;height:100%;border-radius:1rem;background:#fff}
.card .lk{position:absolute;z-index:1;right:.6rem;top:.6rem;padding:.15rem .7rem;border-radius:9rem;background:#000a;color:#fff;font-size:.85rem;font-weight:600}
.card:focus,.tile:focus,.look:focus{z-index:2}
body.flift .card:focus,body.flift .tile:focus,body.flift .look:focus{transform:scale(1.09);box-shadow:0 0 0 .16rem #fffc,0 1.5rem 3rem #0009}
body.foutline .card:focus,body.foutline .tile:focus,body.foutline .look:focus{box-shadow:0 0 0 .22rem var(--bg),0 0 0 .46rem var(--ink)}
body.fglow .card:focus,body.fglow .tile:focus,body.fglow .look:focus{transform:scale(1.05);box-shadow:0 0 0 .18rem var(--acc),0 0 3.4rem .5rem color-mix(in srgb,var(--acc) 62%,transparent)}
/* home stage */
.stage{position:absolute;inset:0;overflow:hidden}
#info{position:absolute;left:var(--pad);top:15vh;height:41vh;width:min(40rem,58%);display:flex;flex-direction:column;justify-content:flex-end;gap:1rem;transition:opacity .4s}
body.side #info{left:8.4rem}
#info>*{animation:rise .55s var(--e) backwards}#info>*:nth-child(2){animation-delay:.05s}#info>*:nth-child(3){animation-delay:.1s}
#info p{max-width:33rem;font-size:1.06rem}
.lt{display:block}
.big{font-size:4.1rem;line-height:1}
.meta{display:flex;flex-wrap:wrap;align-items:center;gap:.4rem 1rem;color:var(--mute);font-weight:500;font-size:.98rem!important}
.meta b{font-weight:600;color:var(--ink);padding:.05rem .5rem;border-radius:.3rem;box-shadow:inset 0 0 0 1px var(--mute);font-size:.88rem}
#rows{position:absolute;left:var(--pad);right:0;top:60vh;transform:translateY(calc(var(--y,0)*-1px));transition:transform .55s var(--e)}
body.side #rows{left:8.4rem}
.rw{padding-bottom:1.5rem;transition:opacity .4s}.rw>h2{font:600 1.08rem var(--font);letter-spacing:0;margin-bottom:.85rem}
.rw.past{opacity:0}.rw.next{opacity:.5}
.track{display:flex;gap:1.15rem;transform:translateX(calc(var(--x,0)*-1px));transition:transform .5s var(--e);width:max-content;padding-right:var(--pad)}
.tile{position:relative;flex:none;border:0;cursor:pointer;border-radius:var(--r);background:var(--glass);box-shadow:inset 0 0 0 1px var(--line);display:grid;place-items:center;align-content:center;gap:.55rem;width:9.6rem;height:6.4rem;font-weight:600;font-size:.95rem;overflow:hidden;transition:transform .38s var(--e),box-shadow .38s var(--e)}
.tile svg{width:1.9rem;height:1.9rem;stroke-width:1.4}
.dock .track{gap:1rem;padding:1.05rem 1.2rem;border-radius:calc(var(--r)*1.4 + .6rem);background:var(--glass);box-shadow:inset 0 0 0 1px var(--line);-webkit-backdrop-filter:blur(26px) saturate(1.5);backdrop-filter:blur(26px) saturate(1.5)}
.dock .tile{width:10.2rem;height:6.1rem;color:#fff;background:linear-gradient(150deg,var(--c1),var(--c2));box-shadow:inset 0 1px 0 #fff5}
.rib .track{gap:.7rem}
.rib .tile{width:12.4rem;height:17rem;color:#fff;background:center/cover;place-items:end start;align-content:end;padding:1.2rem;font-size:1.2rem;box-shadow:none}
.rib .tile::before{content:"";position:absolute;inset:0;background:linear-gradient(0deg,#000c,#0000 65%)}.rib .tile>*{position:relative}
.ribbon #rows{top:52vh}.ribbon #info{height:31vh}
.calmy #info{inset:0 0 40vh 0;height:auto;width:auto;align-items:center;justify-content:center;text-align:center;gap:.6rem}
.huge{font:var(--dw) clamp(4.5rem,10.5rem,26vw)/.95 var(--disp);letter-spacing:var(--tr);font-variant-numeric:tabular-nums}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,calc(var(--card)*1rem)),1fr));gap:1.2rem;margin-top:1.6rem}.grid .card,.grid .tile{width:auto}
.mos .card:nth-child(7n+1){grid-column:span 2;grid-row:span 2}.mos .card:nth-child(7n+1) .lt{font-size:calc(var(--card)*.15rem)}
/* panels */
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,24rem),1fr));gap:1.3rem;align-items:start;margin-top:1.4rem}
.pn{background:var(--glass);box-shadow:inset 0 0 0 1px var(--line);border-radius:calc(var(--r) + .35rem);padding:1.6rem;display:grid;gap:1.15rem;-webkit-backdrop-filter:blur(30px) saturate(1.3);backdrop-filter:blur(30px) saturate(1.3)}
.li{display:flex;align-items:center;gap:.9rem;justify-content:space-between}.li>div{flex:1}.li .set,.li .st{flex:none}
.li+.li{border-top:1px solid var(--line);padding-top:1.05rem}
.sw{width:calc(100% + 1.6rem);display:flex;justify-content:space-between;align-items:center;gap:1rem;min-height:max(44px,2.8rem);padding:.3rem .8rem;margin:-.25rem -.8rem;border:0;background:none;border-radius:var(--rb);text-align:left;cursor:pointer;transition:transform .25s var(--e),background .2s}
.sw:focus{transform:scale(1.015)}
.sw::after{content:"";flex:none;width:3rem;height:1.7rem;border-radius:9rem;background:radial-gradient(circle at .85rem 50%,#fff .6rem,#0000 .65rem) color-mix(in srgb,currentColor 32%,transparent)}
.sw[aria-checked=true]::after{background:radial-gradient(circle at 2.15rem 50%,var(--ai) .6rem,#0000 .65rem) var(--acc)}
.st{display:flex;align-items:center;gap:.4rem}.st b{min-width:5.4rem;text-align:center;font-variant-numeric:tabular-nums}.st .b{padding:0;width:max(44px,2.75rem)}
.ring{width:min(16rem,60vw);margin:.4rem auto;position:relative}.ring div{position:absolute;inset:0;display:grid;place-content:center;text-align:center}.ring b{font:var(--dw) 2.8rem/1.05 var(--disp);letter-spacing:var(--tr)}.ring circle{stroke-width:4.5}
.bars{display:flex;gap:.7rem;height:11rem;align-items:flex-end;text-align:center;font-size:.88rem;font-variant-numeric:tabular-nums}.bars div{flex:1}.bars i{display:block;background:color-mix(in srgb,var(--ink) 30%,transparent);border-radius:.35rem;margin:.35rem 0}.bars div:last-child i{background:var(--acc)}
/* looks */
.chips{display:flex;gap:.5rem;margin-top:1.3rem;overflow-x:auto;padding:.4rem;margin-inline:-.4rem;scrollbar-width:none}.chips .b{flex:none}
.looks{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,17rem),1fr));gap:1.3rem;margin-top:1.2rem}
.look{position:relative;padding:0;border:0;border-radius:.9rem;aspect-ratio:16/10;cursor:pointer;text-align:left;background:center/cover;transition:transform .38s var(--e),box-shadow .38s var(--e)}
.look::after{content:"";position:absolute;inset:0;border-radius:inherit;background:linear-gradient(0deg,var(--lb),color-mix(in srgb,var(--lb) 55%,transparent) 34%,transparent 66%);box-shadow:inset 0 0 0 1px #ffffff24}
.look span{position:absolute;z-index:1;left:1.2rem;right:1rem;bottom:1rem;font-size:1.75rem;line-height:1.1}.look small{display:block;font-size:.88rem;line-height:1.4;letter-spacing:0;font-weight:500;opacity:.88}
.look[aria-pressed=true]::before{content:"In use";position:absolute;z-index:1;right:.8rem;top:.8rem;background:#fff;color:#111;border-radius:9rem;padding:.15rem .8rem;font:600 .85rem var(--font)}
.sws button{width:max(44px,2.75rem);height:max(44px,2.75rem);border-radius:50%;border:.28rem solid transparent;background-clip:padding-box!important;cursor:pointer;box-shadow:inset 0 0 0 1px var(--line)}.sws [aria-pressed=true]{box-shadow:0 0 0 .16rem var(--ink)}
input[type=text]{width:100%;min-height:3.1rem;padding:.4rem 1.1rem;font-size:max(16px,1.05rem);border:0;border-radius:var(--rb);background:var(--fill);box-shadow:inset 0 0 0 1px var(--line)}
#q{font-size:max(18px,1.6rem);min-height:4.2rem;padding-inline:1.5rem;margin-top:1.4rem}
input::placeholder{color:var(--mute);opacity:1}
.file{position:relative;overflow:hidden}.file input{position:absolute;inset:0;opacity:0;cursor:pointer}
.who{display:flex;flex-wrap:wrap;justify-content:center;gap:1.4rem 3rem}.who button{border:0;background:none;cursor:pointer;display:grid;gap:1.1rem;justify-items:center;padding:.6rem;font-weight:500;font-size:1.25rem;color:var(--mute)}
.av{display:block;border-radius:50%;overflow:hidden;flex:none}.av svg{width:100%;height:100%}.who .av{width:9.5rem;height:9.5rem;transition:transform .35s var(--e),box-shadow .35s}
.who button:focus{color:var(--ink)}.who button:focus .av{transform:scale(1.1);box-shadow:0 0 0 .22rem var(--bg),0 0 0 .42rem var(--ink)}
/* overlays */
#ov{position:fixed;inset:0;z-index:10;display:none;place-items:center;overflow:auto;padding:1.2rem;background:color-mix(in srgb,var(--bg) 80%,transparent);-webkit-backdrop-filter:blur(34px);backdrop-filter:blur(34px)}
#ov.on{display:grid;animation:fade .3s}@keyframes fade{from{opacity:0}}
#ov.on>*{animation:pop .45s var(--e)}@keyframes pop{from{opacity:0;transform:scale(.97) translateY(1rem)}}
#ov.det{padding:0;background:var(--bg);display:block}#ov.det>*{animation:none}
.det .pic{position:fixed;inset:0;background:center/cover;animation:open .9s var(--e) both}@keyframes open{from{opacity:.3;transform:scale(1.06)}}
.det .pic::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,var(--bg) 4%,color-mix(in srgb,var(--bg) 70%,transparent) 32%,transparent 66%),linear-gradient(0deg,var(--bg),transparent 48%)}
.det .txt{position:relative;min-height:100%;display:flex;flex-direction:column;justify-content:flex-end;gap:1.25rem;padding:6rem var(--pad) 3rem;animation:rise .6s .08s var(--e) backwards}
.det .txt>p{max-width:36rem;font-size:1.15rem}.det .big{font-size:5.4rem;max-width:12em}
.det .more{margin-top:1.4rem}.det .more h2{font:600 1.05rem var(--font);letter-spacing:0;margin-bottom:.8rem}.det .more .set{gap:1.1rem}.det .card{--card:12.4}
.dlg{width:min(100%,34rem);background:var(--glass);border-radius:1.4rem;box-shadow:0 2rem 6rem #0008,inset 0 0 0 1px var(--line)}
.dlg .in{padding:2rem;display:grid;gap:1.3rem}
.pin{width:min(100%,23rem);text-align:center}.keys{display:grid;grid-template-columns:repeat(3,1fr);gap:.6rem}.keys .b{font-size:1.25rem;min-height:3.3rem;padding:0}
.dots{display:flex;justify-content:center;gap:1.1rem}.dots i{width:.95rem;height:.95rem;border-radius:50%;box-shadow:inset 0 0 0 .1rem var(--mute);transition:.2s}.dots .f{background:var(--ink);box-shadow:none;transform:scale(1.15)}
.full{position:fixed;inset:0;background:#000;color:#fff;z-index:6;overflow:hidden;animation:fade .6s}
.full .bg{background:center/cover}.full .bg,.full img,.full video{position:absolute;width:100%;height:100%;object-fit:contain}
.mv .bg{animation:pan 40s ease-in-out infinite alternate paused}.mv .bg.go{animation-play-state:running}@keyframes pan{to{transform:scale(1.16) translate(-3%,1.5%)}}
.ctl{position:absolute;inset:auto 0 0;padding:9rem var(--pad) 2.6rem;background:linear-gradient(#0000,#000c 70%);display:grid;gap:1.1rem;--ink:#fff;--bg:#111;--fill:#ffffff2e}
.ctl .lt{font-size:2.5rem}.trk{height:.32rem;background:#fff4;border-radius:1rem}.trk i{display:block;height:100%;background:#fff;border-radius:1rem}
.amb{position:absolute;left:var(--pad);bottom:3.4rem;text-shadow:0 .1rem 2rem #000c;font-size:1.25rem;--fill:#0006;--ink:#fff;--bg:#111}.amb b{display:block}
.amb::before{content:"";position:absolute;inset:-14rem -40rem -6rem -12rem;background:radial-gradient(closest-side,#0009,#0000);z-index:-1}
#toast{position:fixed;z-index:20;left:50%;bottom:2.4rem;transform:translate(-50%,8rem);background:var(--ink);color:var(--bg);padding:.8rem 1.6rem;border-radius:9rem;font-weight:600;transition:transform .5s var(--e);width:max-content;max-width:92vw;box-shadow:0 1rem 3rem #0007}#toast.on{transform:translate(-50%,0)}
#dim{position:fixed;inset:0;z-index:30;pointer-events:none;background:#5a2a0038;display:none}
.phone{position:absolute;inset:0;display:grid;place-items:center}.phone>div{height:84%;aspect-ratio:9/18.5;border-radius:2.6rem;border:.55rem solid #0b0b0d;box-shadow:0 0 0 .1rem #77777a,0 3rem 6rem #000b;overflow:hidden;background:#f3f1ee;color:#181818;display:grid;grid-template-rows:auto 1fr 1fr 1fr;gap:.7rem;padding:1.2rem}.phone i{border-radius:1rem;background:center/cover}
@media(max-width:860px){
 html{--pad:16px}
 body nav,body.topn nav,body.side nav,body.side nav:focus-within{inset:auto 0 0 0;transform:none;width:auto;flex-direction:row;justify-content:space-around;padding:.3rem .3rem;border-radius:0;gap:0;background:color-mix(in srgb,var(--bg) 92%,transparent);box-shadow:0 -1px 0 var(--line)}
 body.side nav::before,body.side nav [aria-current]::after{display:none}
 body nav button,body.topn nav button,body.side nav button,body.side nav:focus-within button{width:auto;flex:1;height:auto;flex-direction:column;padding:.5rem 0;gap:.15rem;font-size:13px;justify-content:center}
 body.topn nav svg{display:block}body.topn nav [aria-current]{background:none}
 main,body.side main{padding:0 16px 7rem}main.home{overflow:hidden auto}
 header{min-height:0;padding:.8rem 0}header .clock{display:none}
 #scene.art i{bottom:42%}#scene.art::after{background:linear-gradient(0deg,var(--bg) 42%,color-mix(in srgb,var(--bg) 55%,transparent) 56%,transparent 78%)}
 .stage{position:static;overflow:visible}#info,body.side #info,.calmy #info,.ribbon #info{position:static;width:auto;height:auto;min-height:44vh;padding-bottom:1.6rem}
 #rows,body.side #rows{position:static;transform:none}.rw.past,.rw.next{opacity:1}
 .track{width:auto;overflow-x:auto;transform:none;margin-inline:-16px;padding:.7rem 16px 1.1rem;scrollbar-width:none}.dock .track{margin-inline:0;padding:.9rem}.rib .tile{height:12rem;width:9rem}
 .big,.det .big{font-size:2.7rem}.mos .card:nth-child(7n+1){grid-column:auto;grid-row:auto}
 .pn{padding:1.15rem}.pn .li{flex-wrap:wrap}.pn .li>div:first-child:not(:last-child){flex:1 1 100%}
 .det .pic{bottom:30%}.det .pic::after{background:linear-gradient(0deg,var(--bg) 6%,transparent 75%)}.who .av{width:6.5rem;height:6.5rem}.who{gap:1rem}
}
body:not(.move) *,body:not(.move) *::before,body:not(.move) *::after{animation:none!important;transition:none!important}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
</style>
''')
r('<div id="scene"></div>','<div id="scene"><i></i><i></i></div>')
# ---------- art ----------
cut("let uid=0;","const byId=","""
/* ---------- Titles ----------
   Artwork lives in img/<id>.jpg (1600x900) and img/<id>-s.jpg (thumbnail). Made by studio/index.html. */
const pic=(k,s)=>`img/${k}${s?'-s':''}.jpg`,bgi=(k,s)=>`background-image:url(${pic(k,s)})`;
const T=[
 ['ring','Beyond the Ring',"font-family:Cinzel,serif;font-weight:500;letter-spacing:.02em",7,'Films',104,'A cargo pilot takes a wrong turn at Saturn and finds a city that was never on the map.'],
 ['keeper','The Last Keeper',"font-family:'Cormorant Garamond',serif;font-weight:600;letter-spacing:-.02em;font-size:1.12em",12,'Films',118,'One winter on a lighthouse, one stranger in a rowing boat, and a light that must not go out.'],
 ['whale','Song of the Blue',"font-family:Outfit,sans-serif;font-weight:300;letter-spacing:-.03em",0,'Discover',52,'Follow a mother whale and her calf across four thousand miles of open ocean.'],
 ['fox','Ember and the Wood',"font-family:'DM Serif Display',serif;font-style:italic",0,'Kids Club',24,'A small fox with a big plan tries to keep the forest warm through its first snow.'],
 ['rust','Rusty Makes Friends',"font-family:Nunito,sans-serif;font-weight:900;letter-spacing:-.03em",0,'Kids Club',18,'Rusty the kitchen robot learns that sharing the spanner is harder than it looks.'],
 ['dino','Dino Valley',"font-family:'Baloo 2',sans-serif;font-weight:800;letter-spacing:-.02em;font-size:1.1em",0,'Kids Club',22,'Longneck Lulu and her herd set out for the valley where the ferns never end.'],
 ['noon','Midnight Fare',"font-family:Archivo,sans-serif;font-weight:800;font-stretch:66%;text-transform:uppercase;font-size:1.22em",16,'Films',126,'A taxi driver, five passengers, and a single night that will not let any of them go home.'],
 ['line','Summit Line',"font-family:Sora,sans-serif;font-weight:200;letter-spacing:-.04em",7,'Discover',46,'The engineers who keep the world’s highest railways running through the storm season.'],
 ['dune','Red Rover',"font-family:Unbounded,sans-serif;font-weight:300;letter-spacing:-.04em;font-size:.9em",7,'Discover',58,'Two robots, one planet, and the team on Earth who refused to switch them off.'],
 ['pot','One Pot Sunday',"font-family:'Bodoni Moda',serif;font-weight:500;font-style:italic;letter-spacing:-.02em",0,'Series',32,'Slow dishes, big tables and the families who gather around them.'],
 ['up','Up, Up, Olu!',"font-family:'Baloo 2',sans-serif;font-weight:800;letter-spacing:-.03em;font-size:1.1em",0,'Kids Club',20,'Olu builds a balloon from bed sheets and visits a new country in every episode.'],
 ['final','Match Night Live',"font-family:Archivo,sans-serif;font-weight:900;font-stretch:122%;font-style:italic;letter-spacing:-.03em;font-size:.92em",0,'Sport',110,'The big match from the stadium, with build-up, commentary and every replay.'],
 ['loud','Loud Enough',"font-family:Unbounded,sans-serif;font-weight:800;letter-spacing:-.05em;font-size:.88em",12,'Music',74,'Backstage and front row on a debut tour that nobody thought would sell out.'],
 ['signal','Dead Signal',"font-family:'Space Grotesk',sans-serif;font-weight:300;letter-spacing:.1em;text-transform:uppercase;font-size:.88em",16,'Series',49,'A relay station stops answering. The rescue crew arrive to find it full of voices.']
].map(([id,t,f,age,app,len,d])=>({id,t,f,age,app,len,d}));
const lt=(t,c='')=>`<span class="${c}"><span class="lt" style="${esc(t.f)}">${t.t}</span></span>`;
""")
cut("const APPS={","const AV=","""const APPS={Films:['#d0503a','#6e1822','keeper'],Series:['#7b62d9','#2f2270','pot'],'Kids Club':['#f0963a','#b03c1c','rust'],Discover:['#2fa3a8','#0d4458','whale'],Sport:['#4aa866','#0f4a35','final'],Music:['#dc4a8c','#5c1650','loud']};
""")
cut("/* ---------- Looks","const ACC=","""/* ---------- Looks ---------- */
const F={i:"'Instrument Sans',system-ui,sans-serif",g:"Figtree,system-ui,sans-serif",s:"Sora,system-ui,sans-serif",o:"Outfit,system-ui,sans-serif",b:"'Bodoni Moda',Didot,serif",c:"'Cormorant Garamond',Georgia,serif",m:"'Shippori Mincho',serif",a:"Archivo,system-ui,sans-serif",z:"Cinzel,serif",sg:"'Space Grotesk',system-ui,sans-serif",d:"'DM Serif Display',serif",n:"Nunito,system-ui,sans-serif"},SANS=F.i;
/* n name, d line, g group, r corner, dw/tr display weight and tracking, lay layout, nav menu, L light look, veil how far the wallpaper recedes on inner pages */
const LOOKS=Object.fromEntries([
 ['marquee','Marquee','Big-screen billboard','TV style','#0b0a0b','#fafafa','#b5b1b1','#e8452f','#fff',.35,F.g,F.a,800,'-.03em','Cinema','Side'],
 ['frost','Frost','Clear glass and soft light','TV style','#1c2440','#ffffff','#ccd3e6','#ffffff','#1c2440',1.1,F.g,F.g,700,'-.03em','Shelf','Top'],
 ['ribbon','Ribbon','App ribbon, always in reach','TV style','#12101f','#fff','#c3bdd6','#ff6f6a','#2c0508',.5,F.o,F.o,500,'-.03em','Ribbon','Top'],
 ['atelier','Atelier','Pressed silk and serif','Refined','#121714','#f4eee2','#b7b9ab','#d9b98c','#251805',.3,F.i,F.b,400,'-.02em','Cinema','Top'],
 ['velvet','Velvet','Opening night','Refined','#1f0408','#fff1e2','#dcb0a4','#e6b566','#2e1602',.3,F.i,F.d,400,'-.01em','Shelf','Top'],
 ['gallery','Gallery','White walls, morning light','Refined','#f2f0ec','#171614','#5f5b54','#171614','#f7f5f1',0,F.i,F.i,500,'-.045em','Mosaic','Top',1],
 ['kintsugi','Kintsugi','Dark clay mended in gold','Refined','#0b1418','#f3ede0','#a9b4b5','#dba559','#241502',.5,F.i,F.c,500,'-.02em','Cinema','Side'],
 ['orbit','Orbit','Liquid metal flight deck','Futuristic','#07080c','#f0f5fb','#a4afbd','#a9dcff','#05202f',.9,F.s,F.s,300,'-.05em','Cinema','Side'],
 ['arcade','Pulse','Light tubes after dark','Futuristic','#0e0818','#fdf3fb','#c3b0ce','#ff5e8e','#30030f',.6,F.sg,F.sg,500,'-.04em','Ribbon','Side'],
 ['impasto','Impasto','Thick paint, full colour','Artistic','#0c1a44','#fff8e8','#bccbea','#ffb52e','#2d1900',.2,F.i,F.d,400,'-.02em','Ribbon','Top'],
 ['ink','Ink','Brush, mist and one red sun','Artistic','#ebe6db','#1b1a18','#615c53','#b3231a','#fff',.1,F.i,F.m,500,'-.03em','Calm','Side',1],
 ['marbling','Marbling','Swirled paper from the bookbinder','Artistic','#06222c','#fdf3e4','#a9c3c5','#f09b82','#35110a',.4,F.i,F.c,600,'-.02em','Shelf','Side'],
 ['rosace','Rosace','Stained glass at noon','Artistic','#0a0a1a','#fff6e2','#b9b6d4','#ffc04a','#2d1a00',.3,F.i,F.z,500,'0','Calm','Top'],
 ['sahel','Sahel','Dunes at last light','Nature','#25110f','#fff1e3','#e0b8a2','#ffa766','#381303',1,F.o,F.o,300,'-.035em','Cinema','Top'],
 ['deep','Deep Sea','Slow, cool and calm','Nature','#02202e','#eafbff','#9fcbd6','#7fe3e0','#012a2e',1.3,F.o,F.o,300,'-.035em','Shelf','Top'],
 ['aurora','Aurora','Northern lights','Nature','#04121a','#eefcf6','#a3c4bf','#6ff0b4','#012417',.8,F.s,F.s,300,'-.05em','Calm','Top'],
 ['story','Storybook','Soft clay, big buttons','Family','#dff0f7','#17334a','#456074','#d8472b','#fff',1.5,F.n,F.n,900,'-.03em','Shelf','Top',1]
].map(([k,n,d,g,bg,ink,mute,acc,ai,r,font,disp,dw,tr,lay,nav,L])=>[k,{n,d,g,bg,ink,mute,acc,ai,r,font,disp,dw,tr,lay,nav,L}]));
""")
r("Tech:[\"'Chakra Petch',sans-serif\",\"'Chakra Petch',sans-serif\"],Playful:[\"'Baloo 2',sans-serif\",\"'Baloo 2',sans-serif\"]","Tech:[F.sg,F.s],Playful:[F.n,F.n]")
r("nav:'Side',lay:'Cinema',bk:'Scene',clk:'Digital',big:0,move:1,dim:0}","nav:'Theme',lay:'Theme',bk:'Theme',wl:'Theme',clk:'Digital',big:0,move:1,dim:0,photo:0}")
r("if(!S||S.v!==1)S=fresh();","""if(!S||S.v!==1)S=fresh();
for(const p of [S.adult,...S.kids]){p.look={...mkLook('atelier'),...p.look};if(p.look.bk==='Scene')p.look.bk='Theme';if(!LOOKS[p.look.k])p.look.k='atelier'}
let photo={};const pkey=id=>'vela-photo-'+id;for(const id of ['adult',...S.kids.map(k=>k.id)])try{photo[id]=localStorage.getItem(pkey(id))}catch(e){}""")
r("let v='home'","let grp='All',v='home'")
# ---------- views ----------
cut("const card=t=>","const face=","""const card=t=>{const x=vis(t,K()),p=S.prog[S.me]?.[t.id];return `<button class="card" ${at('title|'+t.id,`data-t="${t.id}" aria-label="${esc(t.t)}, ${rate(t.age)}"`)}><span class="p" style="${bgi(t.id,1)}"></span>${lt(t,'lt')}${x===2?'<span class="lk">Ask to watch</span>':''}${p?`<span class="pr"><i style="width:${p*100}%"></i></span>`:''}</button>`};
const row=(h,ts)=>ts.length?`<section class="rw"><h2>${h}</h2><div class="track">${ts.map(card).join('')}</div></section>`:'';
const opt=(k)=>{const l=look(),t=LOOKS[l.k];return l[k]==='Theme'||l[k]===undefined?t[k]:l[k]};
""")
cut("const head=","const waits=","""const head=()=>`<header><button class="me" ${at('who','aria-label="Switch profile"')}>${av(me().a)}${esc(me().n)}</button>${K()?`<span class="pill"><span data-left>${dur(left(K())/60)}</span> left</span>`:S.req.length+waits().length?B('go|parents',S.req.length+waits().length+' to review'):''}<span class="clock">${clk()}</span></header>`;
""")
cut("const apps=","const ringSvg","""const appList=()=>Object.keys(APPS).filter(a=>!K()?.off.includes(a));
const apps=(kind='')=>`<section class="rw ${kind}">${kind==='dock'?'':'<h2>Apps</h2>'}<div class="track">${appList().map(a=>`<button class="tile" style="${kind==='rib'?bgi(APPS[a][2],1):`--c1:${APPS[a][0]};--c2:${APPS[a][1]}`}" ${at('app|'+a)}>${ic(a)}<span>${a}</span></button>`).join('')}</div></section>`;
const metaOf=t=>`<p class="meta"><b>${rate(t.age)}</b><span>${t.app}</span><span>${dur(t.len)}</span>${S.prog[S.me]?.[t.id]?`<span>${dur(t.len*(1-S.prog[S.me][t.id]))} left</span>`:''}</p>`;
const heroIn=t=>`<h1 class="big">${lt(t)}</h1>${metaOf(t)}<p>${t.d}</p>`;
const today=()=>new Date().toLocaleDateString([],{weekday:'long',day:'numeric',month:'long'});
const part=()=>{const h=new Date().getHours();return h<12?'Good morning':h<18?'Good afternoon':'Good evening'};
""")
cut(" home(){"," find(){","""home(){const k=K(),L=list(),lay=opt('lay'),p=S.prog[S.me]||{},cont=L.filter(t=>p[t.id]&&p[t.id]<.97);
  heroT=L.find(t=>vis(t,k)===1&&!p[t.id])||L[0];
  if(!L.length)return head()+`<h1>Nothing to show yet</h1><p style="margin-top:1rem">A parent has turned off every app for this profile.</p>`;
  const rest=L.filter(t=>!cont.includes(t)),A=row('Keep watching',cont),N=row(k?'Picked for '+esc(k.n):'New this week',rest.slice(0,7)),M=row(k?'More to explore':'For the whole family',k?rest.slice(7):T.filter(t=>!t.age)),D=row('Real stories',L.filter(t=>t.app==='Discover'||t.app==='Series'));
  const st=(c,info,rows)=>head()+`<div class="stage ${c}"><div id="info">${info}</div><div id="rows">${rows}</div></div>`;
  if(lay==='Mosaic')return head()+`<h1>${part()}${k?', '+esc(k.n):''}</h1><div class="grid mos">${L.map(card).join('')}</div>`;
  if(lay==='Calm')return st('calmy',`<div class="huge" data-clock>${now()}</div><p class="mute">${today()}</p>`,row(cont.length?'Keep watching':'Picked for you',cont.length?[...cont,...rest.slice(0,4)]:rest.slice(0,7))+apps());
  if(lay==='Ribbon')return st('ribbon',`<h1 class="big">${part()}${k?', '+esc(k.n):''}</h1><p class="meta">${today()}</p>`,apps('rib')+A+N+M);
  if(lay==='Shelf')return st('shelf',heroIn(heroT),apps('dock')+A+N+M+D);
  return st('cinema',heroIn(heroT),N+A+apps()+M+D)},
 app(){return head()+`<h1>${app}</h1><div class="grid">${list().filter(t=>t.app===app).map(card).join('')||'<p>Nothing in this app matches this profile’s age rating.</p>'}</div>`},
""")
r('<section><input type="text" id="q"','<input type="text" id="q"')
r('autocomplete="off"></section><section><div class="grid" id="res">${found()}</div></section>`','autocomplete="off"><div class="grid" id="res">${found()}</div>`')
cut("  return head()+`<h1>${k?'Make it yours'"," mytime(){","""  const G=['All',...new Set(Object.values(LOOKS).map(t=>t.g))];
  return head()+`<h1>${k?'Make it yours':'Choose a look'}</h1><p class="mute" style="margin-top:.5rem">Each profile keeps its own. This one belongs to ${esc(me().n)}.</p>
  <div class="chips">${G.map(g=>B('grp|'+g,g,'',`aria-pressed="${g===grp}"`)).join('')}</div>
  <div class="looks">${Object.entries(LOOKS).filter(([,t])=>grp==='All'||t.g===grp).map(([i,t])=>`<button class="look" ${at('theme|'+i)} data-w="${i}" aria-pressed="${l.k===i}" style="${bgi(i,1)};--lb:${t.bg};color:${t.ink}"><span style="font-family:${esc(t.disp)};font-weight:${t.dw};letter-spacing:${t.tr}">${t.n}<small style="font-family:${esc(t.font)}">${t.d}</small></span></button>`).join('')}</div>
  <div class="cols"><div class="pn"><h2>Home screen</h2>${f('Layout','lay',['Theme','Cinema','Shelf','Ribbon','Mosaic','Calm'])}${f('Menu','nav',['Theme','Top','Side'])}${f('Tile size','card',['Small','Medium','Large'])}${f('Selected item','foc',['Lift','Outline','Glow'])}</div>
  <div class="pn"><h2>Type and colour</h2><div><h3 style="margin-bottom:.5rem">Accent</h3><div class="set sws">${[-1,...ACC.keys()].map(i=>`<button ${at('acc|'+i)} aria-pressed="${l.acc===i}" aria-label="${i<0?'Accent from the look':'Accent '+(i+1)}" style="background:${i<0?LOOKS[l.k].acc:ACC[i][0]}"></button>`).join('')}</div></div>${f('Lettering','font',Object.keys(FONTS))}${f('Corners','r',['Theme','Sharp','Soft','Round'])}${sw('flag|big','Larger text',l.big)}</div>
  <div class="pn"><h2>Wallpaper</h2>${f('Behind the home screen','bk',['Theme','Artwork','Wallpaper','Plain'])}${f('Strength on other screens','wl',['Theme','Vivid','Soft'])}<div class="set"><label class="b file">Use your own photo<input type="file" id="wall" accept="image/*"></label>${l.photo?B('nophoto','Remove photo'):''}</div><p class="mute sm">Your photo stays in this browser.</p></div>
  <div class="pn"><h2>Atmosphere</h2>${f('Clock','clk',['Digital','Analogue','Hidden'])}${sw('flag|move','Motion',l.move)}${sw('flag|dim','Warm, dimmer screen after 8 pm',l.dim)}${B('ambient','Start ambient screen')}</div>
  <div class="pn"><h2>Saved looks</h2>${S.saved.map((s,i)=>`<div class="li"><div>${esc(s.n)}</div><div class="set">${B('use|'+i,'Use')}${B('unsave|'+i,'Remove')}</div></div>`).join('')||'<p>Save a mix you like, then use it on any profile.</p>'}<div class="set">${B('keep','Save this look','go')}${B('resetlook','Reset details')}</div></div></div>`},
""")
# ---------- render ----------
cut("function paint(){","let lastV;","""const hex=(h,a)=>`color-mix(in srgb,${h} ${a}%,transparent)`;
let bdN=0,bdK='',bdT;
function backdrop(src,mode){const s=$('#scene');s.className=mode;if(mode==='none'||src===bdK)return;bdK=src;const a=s.children,next=a[bdN^=1],im=new Image,go=()=>{if(bdK!==src)return;next.style.backgroundImage=`url("${src}")`;next.classList.add('on');a[bdN^1].classList.remove('on')};im.onload=go;im.src=src}
const wall=()=>look().photo&&photo[S.me]||pic(look().k);
function scenery(){const bk=look().bk,lay=opt('lay');if(v==='home'&&lay!=='Mosaic'){const m=bk==='Theme'?(lay==='Cinema'||lay==='Shelf'?'Artwork':'Wallpaper'):bk;if(m==='Artwork'&&heroT)return backdrop(pic(heroT.id),'art');return backdrop(wall(),m==='Plain'?'none':'wall')}backdrop(wall(),bk==='Plain'?'none':'page')}
function paint(){const l=look(),t=LOOKS[l.k],r=document.documentElement,f=FONTS[l.font]||[t.font,t.disp],a=ACC[l.acc]||[t.acc,t.ai],rr=({Sharp:0,Soft:.6,Round:1.5}[l.r]??t.r);
 for(const [k,x] of Object.entries({bg:t.bg,ink:t.ink,mute:t.mute,acc:a[0],ai:a[1],font:f[0],disp:f[1],dw:l.font==='Theme'?t.dw:500,tr:l.font==='Theme'?t.tr:'-.02em',r:rr+'rem',rb:rr>.75?'9rem':rr+'rem',fill:hex(t.ink,t.L?10:15),line:hex(t.ink,t.L?13:14),glass:t.L?hex('#ffffff',66):hex(`color-mix(in srgb,${t.bg} 90%,${t.ink})`,72),veil:({Vivid:42,Soft:86}[l.wl]??(t.L?52:62))+'%',card:{Small:13,Medium:16.4,Large:21}[l.card]}))r.style.setProperty('--'+k,x);
 r.style.colorScheme=t.L?'light':'dark';r.classList.toggle('big',!!l.big);
 document.body.className=[opt('nav')==='Top'?'topn':'side','f'+l.foc.toLowerCase(),l.move&&'move'].filter(Boolean).join(' ');
 scenery();
 $('#dim').style.display=l.dim&&(hr()>=20||hr()<6)?'block':'none'}
const small=()=>innerWidth<=860;let sec=0;
""")
r("if(w){full=null;v='mytime'}paint();save();","if(w){full=null;v='mytime'}if(S.prog[S.me]===undefined)S.prog[S.me]={};save();")
r("$('main').innerHTML=V[v]();","$('main').innerHTML=V[v]();const nv=lastV!==v+S.me;$('main').className=(v==='home'&&opt('lay')!=='Mosaic'?'home ':'')+(nv?'in':'');if(nv)sec=0;paint();")
r("const same=[...root.querySelectorAll('[data-a]')].find(e=>e.dataset.a===key&&key)","const same0=[...root.querySelectorAll('[data-a]')].filter(e=>e.dataset.a===key&&key),same=same0.find(e=>e.closest('.rw')===$$('.rw')[sec])||same0[0]")
r("$('main').querySelector('section button,.cols button,.looks button,input')","$('main').querySelector('.rw button,.grid button,input,.look[aria-pressed=true],.looks button,.cols button')")
r("tgt?.focus({preventScroll:lastV!==v+S.me||!!same});lastV=v+S.me}","tgt?.focus({preventScroll:nv||!!same});lastV=v+S.me}")
r('<div class="bg ${f.on?\'go\':\'\'}">${art(t)}</div><div class="ctl"><h2>${t.t}</h2>','<div class="bg ${f.on?\'go\':\'\'}" style="${bgi(t.id)}"></div><div class="ctl">${lt(t)}')
r('<div class="bg">${scene(LOOKS[look().k])}</div>','<div class="bg" style="${bgi(look().k)}"></div>')
r(".slice(0,3).map(art).join('')",".slice(0,3).map(t=>`<i style=\"${bgi(t.id,1)}\"></i>`).join('')")
r('<div class="bg go">${art(T[f.i%T.length])}</div><div class="amb"><b data-clock>${now()}</b>${new Date().toLocaleDateString([],{weekday:\'long\',day:\'numeric\',month:\'long\'})}<br><button class="b" style="background:#0007;margin-top:1rem"','<div class="bg go" style="${bgi(T[f.i%T.length].id)}"></div><div class="amb"><b class="huge" data-clock>${now()}</b>${today()}<br><button class="b" style="margin-top:1.2rem"')
r("e.classList.toggle('on',!!ov);","e.className=(ov?'on ':'')+(ov?.m==='title'?'det':'');")
i=s.index('e.innerHTML=`<div class="dlg"><div class="art">'); j=s.index("\n",i)
s=s[:i]+"""const more=list().filter(x=>x!==t&&(x.app===t.app||Math.abs(x.age-t.age)<5)).slice(0,5);e.innerHTML=`<div class="pic" style="${bgi(t.id)}"></div><div class="txt"><h1 class="big">${lt(t)}</h1>${metaOf(t)}<p>${t.d}</p><div class="set">${x===2?(asked?B('','Asked. Waiting for a parent','','disabled'):B('asktitle|'+t.id,'Ask a parent','go','data-first')):B('play|'+t.id,S.prog[S.me]?.[t.id]?'Resume':'Play','go','data-first')}${x===1&&S.prog[S.me]?.[t.id]?B('restart|'+t.id,'Start over'):''}${B('close','Back')}</div><div class="more"><h2>More like this</h2><div class="set">${more.map(card).join('')}</div></div></div>`}"""+s[j:]
r("play:start,","play:start,restart(id){S.prog[S.me][id]=0;start(id)},grp(g){grp=g},nophoto(){look().photo=0;delete photo[S.me];try{localStorage.removeItem(pkey(S.me))}catch(e){}},")
r("theme(k){look().k=k}","theme(k){Object.assign(look(),{k,lay:'Theme',nav:'Theme',photo:0})}")
r("if(t.id==='kname')render()});","""if(t.id==='kname')render();
 if(t.id==='wall'&&t.files[0]){const u=URL.createObjectURL(t.files[0]),im=new Image;im.onerror=()=>{URL.revokeObjectURL(u);toast('That photo could not be opened')};im.onload=()=>{const c=document.createElement('canvas'),z=Math.min(1,1600/im.width);c.width=im.width*z;c.height=im.height*z;c.getContext('2d').drawImage(im,0,0,c.width,c.height);URL.revokeObjectURL(u);const d=photo[S.me]=c.toDataURL('image/jpeg',.82);look().photo=1;if(look().bk!=='Artwork')look().bk='Wallpaper';try{localStorage.setItem(pkey(S.me),d);toast('Photo set as your wallpaper')}catch(e){toast('Photo set, but too large to remember')}render()};im.src=u}});""")
cut("document.addEventListener('focusin'","/* ---------- Remote","""document.addEventListener('focusin',e=>{const el=e.target,t=el.dataset?.t,s=el.closest?.('.rw');
 if(el.dataset?.w)backdrop(pic(el.dataset.w),'page');
 if(!s||v!=='home')return;const all=$$('.rw');sec=all.indexOf(s);s._f=el;
 if(!small()){$('.stage').scrollTop=$('.stage').scrollLeft=0;const tr=s.querySelector('.track'),pad=s.classList.contains('dock')?tr.firstElementChild.offsetLeft:0;$('#rows').style.setProperty('--y',s.offsetTop);const max=Math.max(0,tr.offsetWidth-$('#rows').offsetWidth);tr.style.setProperty('--x',Math.min(max,Math.max(0,el.offsetLeft-pad)))}
 all.forEach((x,i)=>x.className=x.className.replace(/ ?(past|next)/g,'')+(i<sec?' past':i>sec?' next':''));
 if(t&&heroT?.id!==t){heroT=byId(t);clearTimeout(bdT);bdT=setTimeout(()=>{if(v!=='home')return;if($('.cinema,.shelf'))$('#info').innerHTML=heroIn(heroT);scenery()},140)}});
let wt=0;addEventListener('wheel',e=>{if(small()||ov||full||v!=='home'||!$('.stage')||Date.now()-wt<320||Math.abs(e.deltaY)+Math.abs(e.deltaX)<12)return;wt=Date.now();if(!document.activeElement.closest?.('.rw'))$('.rw button')?.focus({preventScroll:true});move(Math.abs(e.deltaX)>Math.abs(e.deltaY)?(e.deltaX>0?'r':'l'):e.deltaY>0?'d':'u')},{passive:true});

""")
r(" const r=a.getBoundingClientRect(),hz="," const rs=a.closest('.rw'),dirs=$$('.rw'),toRow=s=>(s._f?.isConnected?s._f:s.querySelector('button')).focus({preventScroll:true});\n if(rs&&!small()&&!ov){const i=dirs.indexOf(rs),n={l:a.previousElementSibling,r:a.nextElementSibling}[dir];if(n){n.focus({preventScroll:true});return}if(dir==='r')return;const g=dir==='d'?dirs[i+1]:dir==='u'?dirs[i-1]:0;if(g){toRow(g);return}if(dir==='d')return;if(dir==='l'){if(document.body.classList.contains('side'))$('nav [aria-current]').focus();return}\n  (document.body.classList.contains('topn')?$('nav [aria-current]'):$('.me')).focus();return}\n if(!ov&&!small()&&dirs.length&&(inNav(a)||a.closest('header'))&&(dir==='d'&&!(inNav(a)&&document.body.classList.contains('side'))||dir==='r'&&inNav(a)&&document.body.classList.contains('side'))){toRow(dirs[sec]||dirs[0]);return}\n const r=a.getBoundingClientRect(),hz=")
r("!document.body.classList.contains('top')&&innerWidth>700","document.body.classList.contains('side')&&!small()")
r("t.closest('#hero')?'end':'center'","'center'")
s=s.replace('stroke-width="9"','stroke-width="4.5"')
open('index.html','w',encoding='utf-8').write(s)
