// Draws the covers of Spelling Bee, Turn the Pieces and Colouring Book, and the catwalk of Dress Up, in Chrome, with the studio's own renderer.
//   node studio/dress.cjs [name ...]        bee, turn, colour, bgstage
const {spawn}=require('node:child_process'),fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const root=path.join(__dirname,'..'),rest=process.argv.slice(2),w=ms=>new Promise(r=>setTimeout(r,ms)),prof=fs.mkdtempSync(path.join(os.tmpdir(),'vela-dress-')),read=f=>fs.readFileSync(path.join(__dirname,f),'utf8'),port=9400+process.pid%90;
const page=path.join(prof,'s.html');fs.writeFileSync(page,read('index.html')+'<script>'+read('play.js')+'</script><script>'+read('dress.js')+'</script>');
const ch=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port='+port,'--user-data-dir='+prof,'--no-first-run','--use-angle=gl','--enable-gpu','--ignore-gpu-blocklist','about:blank'],{stdio:'ignore'});
(async()=>{let v;for(let i=0;i<60&&!v;i++){await w(250);v=await fetch(`http://127.0.0.1:${port}/json`).then(r=>r.json()).catch(()=>0)}
 const ws=new WebSocket(v.find(x=>x.type==='page').webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const wait={};ws.onmessage=m=>{const d=JSON.parse(m.data);wait[d.id]?.(d.result)};
 const send=(method,params={})=>new Promise(r=>{wait[++id]=r;ws.send(JSON.stringify({id,method,params}))}),ev=async e=>{const r=await send('Runtime.evaluate',{expression:`(async()=>{try{${e}}catch(e){return 'ERR '+String(e.message||e).slice(0,1500)}})()`,awaitPromise:true,returnByValue:true});return r.exceptionDetails?'ERR '+r.exceptionDetails.exception?.description:r.result.value};
 const put=(f,d)=>{if(typeof d!=='string'||d.startsWith('ERR')){console.log(f,d);return}fs.writeFileSync(f,Buffer.from(d.split(',')[1],'base64'))};
 await send('Page.enable');await send('Page.navigate',{url:'file:///'+page.replace(/\\/g,'/')});await w(1200);const t=Date.now();
 for(const k of rest.length?rest:['bee','turn','colour','bgstage']){const g=async(w,h,q)=>ev(`const b=await draw('play-${k}',${w},${h},2);return await new Promise(r=>{const f=new FileReader;f.onload=()=>r(f.result);f.readAsDataURL(b)})`);put(path.join(root,`img/play-${k}.jpg`),await g(1600,900));if(!k.startsWith('bg'))put(path.join(root,`img/play-${k}-s.jpg`),await g(640,360));}
 console.log('done',Math.round((Date.now()-t)/1000)+'s')
})().catch(e=>console.log('FAILED',e.message)).finally(()=>{ch.kill();setTimeout(()=>{fs.rmSync(prof,{recursive:true,force:true,maxRetries:5});process.exit()},800)});
