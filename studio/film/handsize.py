"""How large right hands are on screen in each scene: go.sh handsize.py <story> [shots…]. Used to choose what to redraw after a change to hands"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,json,random
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as wv
import film,sets as S
a=sys.argv[sys.argv.index('--')+1:]; st=a[0]; T=json.load(open(film.D+'/kit/time.json',encoding='utf8'))[st]['shots']
for sid in a[1:] or [s['id'] for s in T]:
    try:
        bpy.ops.wm.read_homefile(use_empty=True); bpy.context.scene.world=bpy.data.worlds.new('w'); mod=__import__(st); sh=film.Shot(st,sid); random.seed(sum(map(ord,sid))); getattr(mod,getattr(mod,'NAMES',{}).get(sid,sid))(sh); [p.run(sh.n) for p in sh.cast]
        c=bpy.context.scene; best=(0,'',0); seen=0; k=range(1,sh.n+1,max(1,sh.n//14))
        for f in k:
            c.frame_set(f); top=0
            for p in sh.cast:
                if not getattr(p,'hands',None) or not p.hands.get('R'): continue
                W,G,pos,h=p.hands['R'][min(f-1,len(p.hands['R'])-1)]; w=pos+S.Matrix.Rotation(h,3,'Z')@(W*p.scale); q=wv(c,c.camera,w)
                if -.05<q.x<1.05 and -.05<q.y<1.05 and q.z>0:
                    px=1920*c.camera.data.lens/c.camera.data.sensor_width*.17*p.scale/q.z
                    if px>top: top=px
                    if px>best[0]: best=(px,p.name if hasattr(p,'name') else '?',f)
            seen+=top>45
        print('SIZE',st,sid,sh.n,round(best[0]),best[1],best[2],f'{seen}/{len(k)}')
    except Exception as e: print('SIZE',st,sid,'FAILED',repr(e)[:160])
