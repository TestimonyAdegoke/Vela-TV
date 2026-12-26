"""Packs what wear.py drew for Dress Up: python studio/film/wearpack.py <folder of w> <folder of m>
img/wear-<w|m>-<id>.webp: standing and posing, side by side; -w.webp: the eight steps of the walk; img/wear-<w|m>.webp: the small pictures, in the order of WEAR in app/making.js; img/play-dress.jpg: the cover."""
import sys,os,json,subprocess,glob
from multiprocessing import Pool
from PIL import Image,ImageFilter
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); I=R+'/img/'; F=dict(zip('wm',sys.argv[1:3])); S=190
L=json.loads(subprocess.check_output(['node','-e',"global.window={};require('./app/making.js');console.log(JSON.stringify([window.VelaMaking.ITEMS,window.VelaMaking.layers({w:'w',skin:'s3',hair:'puffs',all:'ball',feet:'smart',hat:'crown',gem:'pearl'}),window.VelaMaking.layers({w:'m',skin:'s4',hair:'crop',all:'kaftanp',feet:'brown',more:'shades'})]))"],cwd=R)); items,her,him=L
def pic(w,id,k): return Image.open(f'{F[w]}/{id}_{k}.png').convert('RGBA')
def pile(w,ids,k):
    c=pic(w,ids[0],k)
    for i in ids[1:]: c.alpha_composite(pic(w,i,k))
    return c
def square(p,box):
    x0,y0,x1,y1=box; n=max(x1-x0,y1-y0)*1.10; cx,cy=(x0+x1)/2,(y0+y1)/2; q=Image.new('RGBA',(int(n),int(n))); c=p.crop((int(cx-n/2),int(cy-n/2),int(cx-n/2)+int(n),int(cy-n/2)+int(n))); return c.resize((S,S),Image.LANCZOS)
def save(a):
    w,id=a; f=f'{I}wear-{w}-{id}'; a=Image.new('RGBA',(1080,900)); a.paste(pic(w,id,0),(0,0)); a.paste(pic(w,id,1),(540,0)); a.save(f+'.webp',quality=86,method=5)
    b=Image.new('RGBA',(2880,600)); [b.paste(pic(w,id,f'w{k}'),(360*k,0)) for k in range(8)]; b.save(f+'-w.webp',quality=80,method=5); return sum(os.path.getsize(f+e+'.webp') for e in('','-w'))
if __name__=='__main__':
    size=0
    if 'small' not in sys.argv:                                              # small: only the small pictures and the cover
        for f in glob.glob(I+'wear*.webp'): os.remove(f)
        with Pool(8) as p: size=sum(p.map(save,[(x['w'],x['id']) for x in items],1))
    for w in 'wm':
        mine=[x for x in items if x['w']==w]; A=Image.new('RGBA',(8*S,-(-len(mine)//8)*S))
        for n,x in enumerate(mine):
            id=x['id']
            if x['k']=='skin': t=pile(w,[id,'puffs' if w=='w' else 'crop','tee'],0); hd=pic(w,'crop' if w=='m' else 'puffs',0).getbbox(); box=(hd[0]-20,hd[1],hd[2]+20,hd[3]+70)
            elif x['k']=='hair' or id in('shades','specs'): h=id if x['k']=='hair' else 'puffs' if w=='w' else 'crop'; t=pile(w,['s3','tee',h]+([] if h==id else [id]),0); hd=pic(w,h,0).getbbox(); m=(hd[0]+hd[2])/2; y=hd[1]-4 if h==id else hd[1]+(45 if w=='w' else 0); z=150 if h==id else 105; box=(m-z/2,y,m+z/2,y+z); t.paste((0,0,0,0),(0,int(y+z+8),540,900))
            elif id=='scarf': t=pile(w,['tee',id],0); b=pic(w,id,0).getbbox(); box=(b[0]-6,b[1],b[2]+6,b[3])
            elif id=='bangle': t=pile(w,['s3',id],0); b=pic(w,id,0).crop((270,0,540,900)).getbbox(); m=270+(b[0]+b[2])/2; box=(m-45,b[1]-25,m+45,b[3]+50); k=Image.new('RGBA',t.size); k.paste(t.crop((int(m-28),b[1]-32,540,b[3]+57)),(int(m-28),b[1]-32)); t=k
            else: t=pic(w,id,0); box=t.getbbox()
            A.paste(square(t,box),(n%8*S,n//8*S))
        A.save(f'{I}wear-{w}.webp',quality=88,method=6)
    # the cover: the catwalk, a little out of focus, and two people in front
    bg=Image.open(I+'play-bgstage.jpg').convert('RGB').resize((1840,1035)).crop((60,60,1660,960)).filter(ImageFilter.GaussianBlur(5)); g=Image.new('L',(1600,1)); g.putdata([max(0,min(255,int(215*(1-(x-60)/760)))) for x in range(1600)]); bg.paste(Image.new('RGB',bg.size,(74,34,122)),(0,0),g.resize(bg.size))
    for ids,w,k,x,h in((him,'m',0,1010,820),(her,'w',1,760,850)): p=pile(w,ids,k).resize((int(h*.6),h),Image.LANCZOS); bg.paste(p,(x,900-h+10),p)
    bg.save(I+'play-dress.jpg',quality=86); bg.resize((640,360),Image.LANCZOS).save(I+'play-dress-s.jpg',quality=84); print(len(items),'items',round(size/1e6,1),'MB')
