// Draws the pictures for Play with the studio's own renderer, in Chrome. node studio/play.cjs [out folder] [name ...]
const {spawn}=require('node:child_process'),fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const out=path.resolve(process.argv[2]||'.'),only=process.argv.slice(3),w=ms=>new Promise(r=>setTimeout(r,ms)),prof=fs.mkdtempSync(path.join(os.tmpdir(),'vela-studio-'));
const page=path.join(prof,'s.html');fs.writeFileSync(page,fs.readFileSync(path.join(__dirname,'index.html'),'utf8')+'<script>'+fs.readFileSync(path.join(__dirname,'play.js'),'utf8')+'</script>');
const ch=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=9447','--user-data-dir='+prof,'--no-first-run','--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','about:blank'],{stdio:'ignore'});
(async()=>{let v;for(let i=0;i<60&&!v;i++){await w(250);v=await fetch('http://127.0.0.1:9447/json').then(r=>r.json()).catch(()=>0)}
 const ws=new WebSocket(v.find(x=>x.type==='page').webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const wait={};ws.onmessage=m=>{const d=JSON.parse(m.data);wait[d.id]?.(d.result)};
 const send=(method,params={})=>new Promise(r=>{wait[++id]=r;ws.send(JSON.stringify({id,method,params}))}),ev=async e=>{const r=await send('Runtime.evaluate',{expression:`(async()=>{try{${e}}catch(e){return 'ERR '+String(e.message||e).slice(0,900)}})()`,awaitPromise:true,returnByValue:true});return r.exceptionDetails?'ERR '+r.exceptionDetails.exception?.description:r.result.value};
 await send('Page.enable');await send('Page.navigate',{url:'file:///'+page.replace(/\\/g,'/')});await w(1200);
 const toys=await ev('return TOYS'),covers=await ev("return Object.keys(SCN).filter(k=>k.startsWith('play-'))");if(!Array.isArray(toys))throw new Error(toys);
 for(const k of [...toys,...covers]){if(only.length&&!only.includes(k))continue;const t=Date.now(),r=await ev(k.startsWith('play-')?`const b=await draw('${k}');return await new Promise(r=>{const f=new FileReader;f.onload=()=>r(f.result);f.readAsDataURL(b)})`:`return await toy('${k}')`);if(!r||r.startsWith('ERR')){console.log(k,r);continue}
  fs.writeFileSync(path.join(out,k+(k.startsWith('play-')?'.jpg':'.png')),Buffer.from(r.split(',')[1],'base64'));console.log(k,Date.now()-t+'ms')}
 fs.writeFileSync(path.join(out,'toys.json'),JSON.stringify(toys))
})().catch(e=>console.log('FAILED',e.message)).finally(()=>{ch.kill();setTimeout(()=>{fs.rmSync(prof,{recursive:true,force:true,maxRetries:5});process.exit()},800)});
