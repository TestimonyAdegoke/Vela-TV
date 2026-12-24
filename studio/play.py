# Packs what studio/play.cjs drew: covers and their small copies as img/play-<name>.jpg, and the 60 toys on two sheets, img/toys.webp and img/toysb.webp (each 6 across, 5 down).
import sys,json,os
from PIL import Image
d,out=sys.argv[1],os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'img')
t=json.load(open(os.path.join(d,'toys.json')));C=320
for n in range(0,len(t),30):
    s=Image.new('RGBA',(6*C,5*C))
    for i,k in enumerate(t[n:n+30]):
        im=Image.open(os.path.join(d,k+'.png'));s.paste(im.resize((C-8,C-8),Image.LANCZOS),(i%6*C+4,i//6*C+4))
    s.save(os.path.join(out,'toysb.webp' if n else 'toys.webp'),quality=84,method=6,alpha_quality=88)
for f in os.listdir(d):
    if f.startswith('play-') and f.endswith('.jpg'):
        im=Image.open(os.path.join(d,f)).convert('RGB');im.save(os.path.join(out,f),quality=84,optimize=True)
        if not f.startswith('play-bg'): im.resize((640,360),Image.LANCZOS).save(os.path.join(out,f[:-4]+'-s.jpg'),quality=84,optimize=True)
