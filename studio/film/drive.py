"""Lists or fetches the glTF files of Quaternius' Ultimate Animated Animals (CC0). Stops at 100 MB."""
import re,sys,urllib.request,os,html
ROOT='1uJ3N5HfB7jKTseJUNQr3N4YaN0UuEtHk'
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60)
def ls(i):
    t=get('https://drive.google.com/embeddedfolderview?id='+i).read().decode()
    return [(a or b,html.unescape(n)) for a,b,n in re.findall(r'href="https://drive\.google\.com/(?:drive/folders/([\w-]+)|file/d/([\w-]+))[^"]*".*?flip-entry-title">([^<]*)',t,re.S)]
top=dict((n,i) for i,n in ls(ROOT)); out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit','drive'); tot=0
for i,n in ls(top['glTF'])+[(top['License.txt'],'License.txt')]:
    p=os.path.join(out,os.path.basename(n))
    if not os.path.exists(p):
        os.makedirs(out,exist_ok=True)
        d=get('https://drive.google.com/uc?export=download&id='+i).read()
        if d[:15].lower().startswith(b'<!doctype html'): print('skipped',n,re.sub(rb'<[^>]*>',b' ',d)[-400:]); continue
        tot+=len(d)
        if tot>100e6: sys.exit('stopped at 100 MB')
        open(p,'wb').write(d)
    print(n,os.path.getsize(p))
