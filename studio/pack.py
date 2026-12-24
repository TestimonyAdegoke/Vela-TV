# Builds dist/: index.html plus thumbs.js and art.js, which carry the pictures in img/.
import base64,glob,json,os
os.makedirs('dist',exist_ok=True)
s=open('index.html',encoding='utf-8').read()
a="const pic=(k,s)=>`img/${k}${s?'-s':''}.jpg`"
assert s.count(a)==1
s=s.replace(a,"const pic=(k,s)=>(window.VA||{})[k+(s?'-s':'')]||(window.VA||{})[k+'-s']||`img/${k}${s?'-s':''}.jpg`")
i=s.rindex('<script>')
s=s[:i]+'<script src="thumbs.js"></script>\n'+s[i:]
b="\nelse render();\n}\n</script>"
assert s.count(b)==1
s=s.replace(b,"\nelse render();\naddEventListener('art',()=>{scenery();const p=$('.det .pic');if(p&&ov?.id)p.style.backgroundImage=`url(${pic(ov.id)})`});\n}\n</script>\n<script src=\"art.js\" async></script>")
open('dist/index.html','w',encoding='utf-8').write(s)
dec="window.VA=window.VA||{};for(const [k,v] of Object.entries(%s)){const b=atob(v),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);VA[k]=URL.createObjectURL(new Blob([u],{type:'image/jpeg'}))}%s"
f=lambda t:{os.path.basename(p)[:-4]:base64.b64encode(open(p,'rb').read()).decode() for p in sorted(glob.glob('img/*.jpg')) if p.endswith('-s.jpg')==t}
open('dist/thumbs.js','w').write(dec%(json.dumps(f(True),indent=0),''))
open('dist/art.js','w').write(dec%(json.dumps(f(False),indent=0),"dispatchEvent(new Event('art'))"))
