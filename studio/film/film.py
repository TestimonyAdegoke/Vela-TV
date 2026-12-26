"""Draws the films. go.sh film.py <story> <shot> [frames=1,40,80] [w=960] [s=16]   without frames, the whole shot goes to out/<story>/<shot>/"""
import bpy,sys,os,json,math,time,random,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); K=D+'/kit/'; sys.path.insert(0,D)
from mathutils import Vector as V
import rig as R, sets as S
TIME=json.load(open(K+'time.json',encoding='utf8')); C=bpy.context
class Shot:
    """What a scene is given: how long it lasts and when each line is spoken"""
    def __init__(s,story,sid):
        s.story,s.id=story,sid; q=[x for x in TIME[story]['shots'] if x['id']==sid][0]; s.n=q['frames']; s.T=s.n/24; s.lines=q['lines']; s.cast=[]; s.look={}
    def at(s,i,f=0): l=s.lines[i]; return l['at']+l['len']*f          # the moment a line starts, or part-way through it
    def says(s,p,i): p.say(s.lines[i]['at'],s.lines[i]['file'])
    def person(s,name,pos=(0,0),face=0,**k): p=R.Person(name,pos,face,seed=k.pop('seed',len(s.cast)*3+1),**k); s.cast.append(p); return p
    def beast(s,name,pos=(0,0),face=0,**k): p=R.Beast(name,pos,face,seed=k.pop('seed',len(s.cast)*3+2),**k); s.cast.append(p); return p
    def grade(s,**k): s.look.update(k)
def air(col,near,far,amt):
    """Haze between us and far things, inside every surface, so edges stay clean against the sky"""
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.startswith('beam') or m.get('noair'): continue
        t=m.node_tree; o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL']; 
        if not o or not o[0].inputs[0].links: continue
        l=o[0].inputs[0].links[0]; src=l.from_socket; al=None
        if src.node.type=='BSDF_PRINCIPLED':
            q=src.node.inputs['Alpha']; al=q.links[0].from_socket if q.links else None
            if al is None and q.default_value<1: continue
            if src.node.inputs['Emission Strength'].default_value>3: continue
        cd=t.nodes.new('ShaderNodeCameraData'); mr=t.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; t.links.new(cd.outputs['View Distance'],mr.inputs[0]); mr.inputs[1].default_value=near-(far-near)*.25; mr.inputs[2].default_value=far; mr.inputs[4].default_value=amt; f=mr.outputs[0]
        if al: mu=t.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; t.links.new(f,mu.inputs[0]); t.links.new(al,mu.inputs[1]); f=mu.outputs[0]
        e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=S.rgb(col); mx=t.nodes.new('ShaderNodeMixShader'); t.links.new(f,mx.inputs[0]); t.links.new(src,mx.inputs[1]); t.links.new(e.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o[0].inputs[0])
def setup(sh,w,samples):
    s=C.scene; s.render.engine='BLENDER_EEVEE_NEXT'; e=s.eevee; e.taa_render_samples=samples; e.use_raytracing=sh.look.get('ray',True); e.ray_tracing_options.resolution_scale='2'; e.use_shadows=True; e.shadow_ray_count=1; e.shadow_step_count=4; e.shadow_resolution_scale=.7; e.fast_gi_method='GLOBAL_ILLUMINATION'
    e.volumetric_tile_size='8'; e.volumetric_samples=48; s.render.resolution_x=w; s.render.resolution_y=round(w*9/16); s.render.fps=24; s.frame_start=1; s.frame_end=sh.n; s.view_settings.view_transform='AgX'; s.view_settings.look=sh.look.get('look','AgX - Medium High Contrast'); s.view_settings.exposure=sh.look.get('exposure',0); s.render.use_persistent_data=True; s.render.film_transparent=False
    air(*sh.look['fog']) if sh.look.get('fog') else None; s.use_nodes=True; t=s.node_tree; t.nodes.clear(); L=t.links.new; rl=t.nodes.new('CompositorNodeRLayers'); out=rl.outputs['Image']
    g=t.nodes.new('CompositorNodeGlare'); g.glare_type='BLOOM'; g.quality='MEDIUM'
    for n,v in(('Threshold',sh.look.get('bloom_at',1.1)),('Strength',sh.look.get('bloom',.35)),('Size',.62),('Smoothness',.4)):
        if n in g.inputs: g.inputs[n].default_value=v
    L(out,g.inputs[0]); out=g.outputs[0]
    if sh.look.get('vignette',.28):
        el=t.nodes.new('CompositorNodeEllipseMask'); 
        try: el.inputs['Size'].default_value=(1.05,1.0)
        except Exception: el.mask_width=1.05; el.mask_height=1.0
        bl=t.nodes.new('CompositorNodeBlur'); 
        try: bl.inputs['Size'].default_value=(w*.22,w*.22)
        except Exception: bl.size_x=bl.size_y=int(w*.22)
        bl.filter_type='FAST_GAUSS'; L(el.outputs[0],bl.inputs[0]); mr=t.nodes.new('CompositorNodeMapRange'); mr.inputs[3].default_value=1-sh.look.get('vignette',.28); mr.inputs[4].default_value=1; L(bl.outputs[0],mr.inputs[0]); mx=t.nodes.new('CompositorNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; L(out,mx.inputs[1]); L(mr.outputs[0],mx.inputs[2]); out=mx.outputs[0]
    co=t.nodes.new('CompositorNodeComposite'); L(out,co.inputs[0]); s.render.compositor_device='GPU'; s.render.image_settings.file_format='PNG'
def reveal(sh):
    if 'reveal' in sh.look:
        p,t=sh.look['reveal']; f=int(t*24)
        for o in list(p.col.objects)+[i[0] for i in p.items]:
            for fr,h in((1,True),(f,True),(f+1,False)): o.hide_render=h; o.keyframe_insert('hide_render',frame=fr)
def topple(sh):                                      # someone falls over, with all they carry: p.tilt(t) in degrees, about the heels
    for p in sh.cast:
        fn=getattr(p,'tilt',None)
        if not fn: continue
        e=bpy.data.objects.new('tilt',None); C.scene.collection.objects.link(e); L=np.empty((sh.n,3),np.float32); Q=np.empty((sh.n,3),np.float32); pv=getattr(p,'pivot',V((0,.14,0)))*p.scale
        for i in range(sh.n):
            pos,h=p.world[i][0],p.world[i][1]; Rz=S.Matrix.Rotation(h,3,'Z'); a=V(pos)+Rz@pv; M=Rz@S.Matrix.Rotation(math.radians(fn(i/24)),3,'X')@Rz.transposed(); L[i]=a-M@a; Q[i]=M.to_euler()
        R.bake(e,'location',L); R.bake(e,'rotation_euler',Q)
        for o in [p.rig]+[q[0] for q in p.items]: o.parent=e
def between(sh):                                     # something held in both hands
    for p in sh.cast:
        ob=getattr(p,'between',None)
        if ob is None: continue
        L=np.empty((sh.n,3),np.float32); Q=np.empty((sh.n,3),np.float32)
        for i in range(sh.n):
            q=[]
            for sd in 'LR': W,G,pos,h=p.hands[sd][i]; f=(p.H['finger3-1.'+sd]-p.H['wrist.'+sd]); q.append(pos+S.Matrix.Rotation(h,3,'Z')@((W+G@f)*p.scale))
            L[i]=(q[0]+q[1])/2+V((0,0,.03)); Q[i]=(0,0,h)
        R.bake(ob,'location',L); R.bake(ob,'rotation_euler',Q)
def main():
    a=sys.argv[sys.argv.index('--')+1:]; story,sid=a[:2]; o=dict(x.split('=') for x in a[2:]); t0=time.time(); bpy.ops.wm.read_homefile(use_empty=True)
    if C.scene.world is None: C.scene.world=bpy.data.worlds.new('w')
    mod=__import__(story); sh=Shot(story,sid); random.seed(sum(map(ord,sid))); getattr(mod,getattr(mod,'NAMES',{}).get(sid,sid))(sh); print('SET',round(time.time()-t0,1)); [p.run(sh.n) for p in sh.cast]; reveal(sh); between(sh); topple(sh); [q(sh) for q in sh.look.get('after',())]; print('BUILT',round(time.time()-t0,1)); w=int(o.get('w',1920)); setup(sh,w,int(o.get('s',24)))
    if 'save' in o: bpy.ops.wm.save_as_mainfile(filepath=D+f'/out/{story}_{sid}.blend')
    s=C.scene; t1=time.time()
    if 'frames' in o:
        fs=[max(1,min(sh.n,int(float(f)*sh.n) if '.' in f else int(f))) for f in o['frames'].split(',')]
        for f in fs: s.frame_set(f); s.render.filepath=D+f'/out/still/{story}_{sid}_{fs.index(f)}.jpg'; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=90; bpy.ops.render.render(write_still=True)
        print('STILLS',round((time.time()-t1)/len(fs),2),'s each')
    else:
        import msvcrt; claim=open(D+f'/out/claim_{story}_{sid}','w')      # the claim goes when this program ends, however it ends
        try: msvcrt.locking(claim.fileno(),msvcrt.LK_NBLCK,1)
        except OSError: print('BUSY: another run is drawing this scene'); os._exit(0)
        os.makedirs(D+f'/out/{story}/{sid}',exist_ok=True); s.frame_start=int(o.get('a',1)); s.frame_end=int(o.get('b',sh.n)); s.render.filepath=D+f'/out/{story}/{sid}/'; s.render.use_overwrite=False; s.render.image_settings.compression=15; bpy.ops.render.render(animation=True); print('DRAWN',s.frame_end-s.frame_start+1,'frames',round((time.time()-t1)/(s.frame_end-s.frame_start+1),2),'s each')
if __name__=='__main__': main()
