"""Makes the films' people with MPFB (MakeHuman) and dresses them in simulated cloth. go.sh people.py <name> [test]  ->  kit/cast/<name>.blend"""
import bpy,sys,os,math,glob,random
from mathutils import Vector,Matrix,noise
import numpy as np
D=os.path.dirname(os.path.abspath(__file__)); K=D+'/kit/'; DATA=glob.glob(K+'user/extensions/.user/user_default/mpfb/data')[0].replace('\\','/')+'/'
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
from bl_ext.user_default.mpfb.services.faceservice import FaceService
C=bpy.context
sys.path.insert(0,D)
import beasts
def rgb(h,a=1):
    f=lambda v:((v+.055)/1.055)**2.4 if v>.04045 else v/12.92
    return tuple(f(int(h[i:i+2],16)/255) for i in(1,3,5))+(a,)
# ------------------------------------------------------------------ materials
def nodes(m): m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); b=t.nodes.new('ShaderNodeBsdfPrincipled'); t.links.new(b.outputs[0],o.inputs[0]); return t,b
def img(t,p,col=True,space=None):
    n=t.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(p,check_existing=True)
    if not col: n.image.colorspace_settings.name='Non-Color'
    return n
def skin(m,a,b,mix,tint,tone='#b87a55',flat=.55,sat=1.05):
    t,p=nodes(m); L=t.links.new; ia=img(t,a); ib=img(t,b); mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[0].default_value=mix; L(ia.outputs[0],mx.inputs[6]); L(ib.outputs[0],mx.inputs[7])
    ti=t.nodes.new('ShaderNodeMix'); ti.data_type='RGBA'; ti.blend_type='MULTIPLY'; ti.inputs[0].default_value=1; L(mx.outputs[2],ti.inputs[6]); ti.inputs[7].default_value=rgb(tint); h=t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; fl=t.nodes.new('ShaderNodeMix'); fl.data_type='RGBA'; fl.inputs[0].default_value=flat; L(ti.outputs[2],fl.inputs[6]); fl.inputs[7].default_value=rgb(tone); L(fl.outputs[2],h.inputs['Color']); L(h.outputs[0],p.inputs['Base Color'])
    p.inputs['Subsurface Weight'].default_value=.3; p.inputs['Subsurface Radius'].default_value=(1,.35,.18); p.inputs['Subsurface Scale'].default_value=.012; p.inputs['Roughness'].default_value=.5; p.inputs['Specular IOR Level'].default_value=.35
    n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=260; bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.06; bu.inputs['Distance'].default_value=.002; L(n.outputs[0],bu.inputs['Height']); L(bu.outputs[0],p.inputs['Normal'])
def cloth_mat(name,col,col2=None,kind='rough_linen',scale=5,stripes=0,sheen=.18):
    m=bpy.data.materials.new(name); t,p=nodes(m); L=t.links.new; at=t.nodes.new('ShaderNodeAttribute'); at.attribute_name='rest'; mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; L(at.outputs['Vector'],mp.inputs[0])
    d=img(t,K+f'ph/t/{kind}_c.jpg'); no=img(t,K+f'ph/t/{kind}_d.jpg',False)
    for x in(d,no): x.projection='BOX'; x.projection_blend=.3; L(mp.outputs[0],x.inputs[0])
    bw=t.nodes.new('ShaderNodeRGBToBW'); L(d.outputs[0],bw.inputs[0]); r=t.nodes.new('ShaderNodeMapRange'); L(bw.outputs[0],r.inputs[0]); r.inputs[1].default_value=.1; r.inputs[2].default_value=.7; r.inputs[3].default_value=.78; r.inputs[4].default_value=1.1
    base=t.nodes.new('ShaderNodeMix'); base.data_type='RGBA'; base.inputs[6].default_value=rgb(col); base.inputs[7].default_value=rgb(col2 or col)
    if stripes:
        s=t.nodes.new('ShaderNodeSeparateXYZ'); L(at.outputs['Vector'],s.inputs[0]); w=t.nodes.new('ShaderNodeMath'); w.operation='MULTIPLY'; w.inputs[1].default_value=stripes; L(s.outputs[0],w.inputs[0]); f=t.nodes.new('ShaderNodeMath'); f.operation='FRACT'; L(w.outputs[0],f.inputs[0]); cr=t.nodes.new('ShaderNodeValToRGB'); e=cr.color_ramp; e.interpolation='CONSTANT'; e.elements[0].color=(0,0,0,1); e.elements[1].position=.58; e.elements[1].color=(1,1,1,1); x=e.elements.new(.78); x.color=(0,0,0,1); x=e.elements.new(.84); x.color=(1,1,1,1); x=e.elements.new(.90); x.color=(0,0,0,1); L(f.outputs[0],cr.inputs[0]); L(cr.outputs[0],base.inputs[0])
    else:
        w=t.nodes.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=4; L(at.outputs['Vector'],w.inputs[0]); L(w.outputs[0],base.inputs[0])
    mu=t.nodes.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; L(base.outputs[2],mu.inputs[6]); L(r.outputs[0],mu.inputs[7]); L(mu.outputs[2],p.inputs['Base Color'])
    b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.45; b.inputs['Distance'].default_value=.004; L(no.outputs[0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal']); p.inputs['Roughness'].default_value=.85; p.inputs['Sheen Weight'].default_value=sheen; p.inputs['Sheen Roughness'].default_value=.4; p.inputs['Specular IOR Level'].default_value=.2; return m
# ------------------------------------------------------------------ mesh helpers
def act(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); C.view_layer.objects.active=o
def mesh(name,v,f,uv=None):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new(name,me); C.collection.objects.link(o)
    if uv:
        l=me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            us=[uv[v] for v in p.vertices]; wrap=max(u[0] for u in us)-min(u[0] for u in us)>.5
            for li,u in zip(p.loop_indices,us): l.data[li].uv=(u[0]+(1 if wrap and u[0]<.5 else 0),u[1])
    for p in me.polygons: p.use_smooth=True
    return o
def apply_all(o):
    act(o)
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
def frozen(o,name):                             # a plain copy of what is seen now
    dg=C.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n=bpy.data.objects.new(name,me); C.collection.objects.link(n); n.matrix_world=o.matrix_world.copy(); return n
def sim(objs,frames):
    s=C.scene; s.frame_start=1; s.frame_end=frames
    for f in range(1,frames+1): s.frame_set(f)
def ring(cx,cy,z,rx,ry,n,a0=0): return [(cx+rx*math.sin(a0+2*math.pi*i/n),cy-ry*math.cos(a0+2*math.pi*i/n),z) for i in range(n)]
# ------------------------------------------------------------------ people
MID=dict(caucasian=.6,african=.25,asian=.15)
W_=dict(gender=0,age=.42,skin=('young_caucasian_female','young_african_female',.3)); M_=dict(gender=1,age=.5,muscle=.6,skin=('young_caucasian_male','young_african_male',.3),hair=None,locks=.05,beard=.45,brow='eyebrow012',scarf=None)
BASE=dict(gender=0,age=.45,muscle=.5,weight=.45,height=.5,proportions=.6,tint='#f3cda8',tone='#b9795a',flat=.55,hair='long01',locks=0,haircol='#22130b',brow='eyebrow006',iris='#5a3318',robe=('#e9dcc4','#d6c3a2'),mantle=None,scarf=None,beard=0,beardcol=None,belt='#8a5a2c',eye=1.25,targets={},
 girth=1,hem=.06,wide=1,sleeve=.80,flare=.5,arm=1,weave=5,stripes=0,cloth='rough_linen',capehem=.35,capearm=.75,open=.075,wool=0,capestripes=0,veil=.26,scarfstripes=0,band=None,seed=1,head=1.17,smile=.55,race=MID)
OLD=dict(age=.86,skin=('old_caucasian_male','old_african_male',.3),haircol='#d9d4cb',beard=1.3,flat=.35)
KID=dict(age=.24,beard=0,head=1.12,eye=1.0)
CAST={
 'mary':dict(W_,robe=('#f1e6d2','#dccbb0'),scarf=('#4a82bb','#356da6'),mantle=('#4a82bb','#356da6'),belt='#caa24e',seed=2),
 'joseph':dict(M_,robe=('#a9713f','#8d5a30'),mantle=('#5d6b46','#4a5838'),belt='#4d2f18',beard=.55,seed=3),
 'shep1':dict(M_,robe=('#c9b48c','#b39b70'),mantle=('#7d4a34','#643826'),wool=1,scarf=('#e4d9c2','#cdbf9f'),band='#5a3a20',beard=.5,seed=5),
 'shep2':dict(M_,age=.8,robe=('#8f9a86','#75806d'),stripes=0,mantle=('#d8c8a8','#8a4a34'),capestripes=9,scarf=('#a94f3b','#8f3e2d'),band='#2c1c12',haircol='#8a7c6c',beard=1.0,seed=6,skin=('middleage_caucasian_male','middleage_african_male',.35),flat=.4),
 'shepboy':dict(M_,**{**KID,'robe':('#d8a860','#c08e48'),'belt':'#5a3a20','capehem':.5,'mantle':('#6f7f8c','#586876'),'wool':1,'locks':.055,'seed':7}),
 'noah':dict(M_,**{**OLD,'robe':('#c7a77a','#b08e60'),'mantle':('#8a3f33','#6f2f26'),'belt':'#5a3a20','seed':8,'locks':.058}),
 'noahwife':dict(W_,age=.75,skin=('middleage_caucasian_female','middleage_african_female',.3),haircol='#a59a8c',robe=('#7f9a86','#688470'),scarf=('#ecdcc0','#d8c4a0'),belt='#c08a4a',girth=1.12,seed=9),
 'shem':dict(M_,robe=('#5f86a0','#4c7088'),belt='#d8b070',beard=.35,seed=10), 'japheth':dict(M_,age=.42,robe=('#cf8a4a','#b87436'),belt='#3f2a1a',beard=.12,haircol='#4a2a16',locks=.06,seed=11),
 'wife2':dict(W_,robe=('#c9705a','#b05a46'),scarf=('#e9c98a','#d4b070'),belt='#7a3a2a',seed=12),
 'david':dict(M_,**{**KID,'age':.27,'robe':('#e6d2a8','#d0b888'),'mantle':('#b0482f','#943823'),'capehem':.62,'hem':.34,'belt':'#6b4020','haircol':'#6a3416','locks':.065,'sleeve':.35,'flare':.7,'seed':13,'smile':.4,'capearm':.35,'girth':.92}),
 'goliath':dict(M_,muscle=1,weight=.72,height=.85,proportions=.4,robe=('#6a3428','#54271d'),belt='#3a2416',beard=.8,haircol='#140d09',locks=.05,girth=1.42,arm=1.35,hem=.42,sleeve=.25,flare=.4,head=1.0,eye=.4,seed=14,smile=0,wide=.9),
 'saul':dict(M_,age=.7,skin=('middleage_caucasian_male','middleage_african_male',.3),robe=('#6a3f7a','#553164'),mantle=('#b8892f','#96691c'),belt='#d8b050',beard=.7,haircol='#4a3a2e',locks=.07,girth=1.08,seed=15),
 'soldier':dict(M_,robe=('#8f4a34','#763a28'),belt='#3a2416',beard=.4,hem=.42,sleeve=.35,flare=.4,seed=16), 'soldier2':dict(M_,robe=('#c2a878','#a88e60'),belt='#3a2416',beard=.6,hem=.42,sleeve=.35,flare=.4,haircol='#3a2214',seed=17),
 'angel':dict(W_,robe=('#fff6e2','#f6e6c4'),belt='#e8c25a',haircol='#c08a3c',flare=1.5,wide=1.2,hem=-.12,seed=18,tone='#cf9670',smile=.5),
 'angel2':dict(M_,age=.4,beard=0,robe=('#fdf0dc','#f0dcb8'),belt='#e8c25a',haircol='#6a3c1a',locks=.075,flare=1.5,wide=1.2,hem=-.12,seed=19,smile=.5,flat=.6),
 'keeper':dict(M_,age=.68,skin=('middleage_caucasian_male','middleage_african_male',.3),robe=('#d9c7a0','#c2ad82'),mantle=('#3f5f5a','#2f4b47'),scarf=('#b8683c','#9c5228'),band='#3a2416',beard=.8,haircol='#5a4a3c',girth=1.25,seed=20),
 'wise1':dict(M_,**{**OLD,'robe':('#7a2f4a','#62213a'),'mantle':('#d8a93c','#b98a26'),'belt':'#e8c860','scarf':('#7a2f4a','#62213a'),'band':'#e8c25a','seed':21}),
 'wise2':dict(M_,robe=('#2f6f78','#22565e'),mantle=('#274a86','#1c386c'),belt='#e8c860',scarf=('#e8dcc0','#d2c09a'),band='#e8c25a',beard=.6,haircol='#0f0a08',skin=('young_caucasian_male','young_african_male',.85),tone='#6a412c',seed=22),
 'wise3':dict(M_,age=.65,skin=('middleage_caucasian_male','middleage_african_male',.45),robe=('#c96a2e','#ad5520'),mantle=('#5a2f70','#472258'),belt='#e8c860',scarf=('#5a2f70','#472258'),band='#e8c25a',beard=.6,haircol='#2a1a10',seed=23),
 'adam':dict(M_,robe=('#6f8f4a','#58763a'),belt=None,beard=.25,sleeve=.2,flare=.6,hem=.42,seed=24), 'eve':dict(W_,robe=('#7f9a52','#66803e'),belt=None,sleeve=.2,flare=.6,hem=.36,haircol='#2a160c',hairout=1,seed=25),
 'neigh':dict(M_,robe=('#b0a890','#968e76'),mantle=('#7a5a86','#63476e'),belt='#4a3020',beard=.35,girth=1.1,seed=26)}

def tex(name): return [p for p in glob.glob(DATA+f'skins/{name}/*') if p.lower().endswith(('.png','.jpg')) and 'norm' not in p.lower() and 'spec' not in p.lower()][0]
def make(name):
    P={**BASE,**CAST[name]}
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    mac=dict(gender=P['gender'],age=P['age'],muscle=P['muscle'],weight=P['weight'],proportions=P['proportions'],height=P['height'],cupsize=.45,firmness=.6,race=P['race'])
    body=HumanService.create_human(macro_detail_dict=mac); body.name=name+'.body'
    e=P['eye']; T={'l-eye-scale-incr':e,'r-eye-scale-incr':e,'l-eye-height2-incr':.35*e,'r-eye-height2-incr':.35*e,'head-round':.45,'head-scale-depth-decr':.15,'nose-scale-horiz-decr':.45,'nose-scale-vert-decr':.35,'nose-volume-decr':.3,'mouth-dimples-in':.3,**P['targets']}
    for t,w in T.items(): TargetService.load_target(body,TargetService.target_full_path(t.split('/')[-1]),weight=w)
    low=min(v.co.z for v in body.data.vertices)
    rig=HumanService.add_builtin_rig(body,'default_no_toes'); rig.name=name
    def add(kind,f,typ,mt='MAKESKIN'):
        p=glob.glob(DATA+f'{kind}/{f}/*.mhclo')+glob.glob(DATA+f'{kind}/{f}*.mhclo'); return HumanService.add_mhclo_asset(p[0],body,asset_type=typ,subdiv_levels=0,material_type=mt)
    eyes=add('eyes','high-poly','Eyes'); brow=add('eyebrows',P['brow'],'Eyebrows'); lash=add('eyelashes','eyelashes02','Eyelashes'); teeth=add('teeth','teeth_base','Teeth'); tong=add('tongue','tongue01','Tongue')
    hair=add('hair',P['hair'],'Hair') if P['hair'] else None
    return P,body,rig,dict(eyes=eyes,brow=brow,lash=lash,teeth=teeth,tongue=tong,hair=hair)

FACE=['eye-left-closure','eye-right-closure','eye-left-opened-up','eye-right-opened-up','eyebrows-left-up','eyebrows-right-up','eyebrows-left-inner-up','eyebrows-right-inner-up','eyebrows-left-down','eyebrows-right-down','mouth-corner-puller','mouth-open','mouth-depression','mouth-pursing','mouth-part-later']
def hairmat(o,col,rough=.42,boost=1):
    for m in o.data.materials:
        t=m.node_tree; p=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED'][0]; im=[n for n in t.nodes if n.type=='TEX_IMAGE' and 'diffuse' in n.name.lower()][0]; L=t.links.new
        bw=t.nodes.new('ShaderNodeRGBToBW'); L(im.outputs[0],bw.inputs[0]); r=t.nodes.new('ShaderNodeMapRange'); L(bw.outputs[0],r.inputs[0]); r.inputs[2].default_value=.45; r.inputs[3].default_value=.45; r.inputs[4].default_value=1.9; mu=t.nodes.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; mu.inputs[6].default_value=rgb(col); L(r.outputs[0],mu.inputs[7]); L(mu.outputs[2],p.inputs['Base Color'])
        for l in list(p.inputs['Alpha'].links): t.links.remove(l)
        ab=t.nodes.new('ShaderNodeMath'); ab.operation='MULTIPLY'; ab.use_clamp=True; ab.inputs[1].default_value=boost; L(im.outputs[1],ab.inputs[0]); L(ab.outputs[0],p.inputs['Alpha']); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=0; p.inputs['Specular IOR Level'].default_value=.4; m.surface_render_method='DITHERED'; m.use_backface_culling=False
def eyemat(o,iris):
    m=o.data.materials[0]; t=m.node_tree; p=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED'][0]; p.inputs['Roughness'].default_value=.06; p.inputs['Metallic'].default_value=0; p.inputs['Specular IOR Level'].default_value=.6; p.inputs['Coat Weight'].default_value=1; p.inputs['Coat Roughness'].default_value=.02
def lerp(zs,vs,z): return np.interp(z,zs[::-1],vs[::-1])
def prof(P3,zs,rx,ry,cy,top,hem,fold=None):
    """A soft tube whose width changes with height: the body of a robe, a cloak or a veil"""
    x,y,z=P3[...,0],P3[...,1],P3[...,2]; a=lerp(zs,rx,z); b=lerp(zs,ry,z); c=lerp(zs,cy,z); y=y-c; th=np.arctan2(x,-y); q=np.sqrt((x/a)**2+(y/b)**2)
    if fold is not None: q=q/(1+fold(th,z))
    d=(q-1)*np.minimum(a,b); return np.maximum(np.maximum(d,z-top),hem-z)
def cap(P3,a,b,ra,rb,mirror=False):
    q=P3-np.array(a,np.float32)
    if mirror: q=np.stack([np.abs(P3[...,0])-a[0],P3[...,1]-a[1],P3[...,2]-a[2]],-1)
    d=np.array(b,float)-np.array(a,float); t=np.clip((q@d)/(d@d+1e-9),0,1); return np.linalg.norm(q-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def grid(lo,hi,vox): n=((np.array(hi)-lo)/vox).astype(int)+1; return np.stack(np.meshgrid(*[lo[i]+np.arange(n[i],dtype=np.float32)*vox for i in range(3)],indexing='ij'),-1).astype(np.float32)
def surf(name,f,lo,vox):
    import openvdb as vdb
    G=vdb.FloatGrid(1.0); G.copyFromArray(np.clip(f,-.1,.1).astype(np.float32)); G.transform=vdb.createLinearTransform(vox); v,q=G.convertToQuads(0.0); v=np.asarray(v)+np.array(lo); o=mesh(name,v.tolist(),np.asarray(q)[:,::-1].tolist())
    act(o); m=o.modifiers.new('s','SMOOTH'); m.factor=.5; m.iterations=5; bpy.ops.object.modifier_apply(modifier='s')
    r=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); co=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',co); r.data.foreach_set('vector',co); return o
smin=beasts.smin
def smax(a,b,k): return -smin(-a,-b,k)
def folds(P,seed,hip,hem,amp=1):
    def f(th,z):
        t=np.clip((hip+.12-z)/(hip+.12-hem),0,1); up=np.clip((z-hip-.12)/.25,0,1); w=.35*np.sin(z*3+seed)
        return amp*((.02+.095*t)*np.sin(7*th+w+seed)*(.6+.4*np.sin(3*th+seed*2))+(.010+.034*t)*np.sin(15*th+seed*3+2*w)+(.03*up)*np.sin(9*th+seed+z*9))
    return f
def dress(P,body,rig):
    B={b.name:(np.array(b.head_local),np.array(b.tail_local)) for b in rig.data.bones}; J=lambda n:B[n][0]; g=P['girth']; out=[]; name=rig.name; act(body); TargetService.bake_targets(body); seed=P['seed']
    ref=frozen(body,'ref'); neck,hip,sh,el,wr=J('neck01'),J('root'),J('upperarm01.L'),J('lowerarm01.L'),J('wrist.L'); W=sh[0]; hem=P['hem']; vox=.0095*max(1,neck[2]/1.4); waist=hip[2]+.15*neck[2]/1.31; hy=J('spine04')[1]
    cy0=neck[1]; Z=[neck[2]+.035,neck[2]-.0,sh[2]+.03,sh[2]-.06,sh[2]-.16,waist+.05,waist,waist-.07,hip[2]-.08,hip[2]-.35,hem]; bel=1 if P['belt'] else 1.13
    RX=[.075,.10,W*.86,W*1.02,W*1.0,.158*g*bel,.148*g*bel,.168*g,.20*g,.235*g*P['wide'],.29*g*P['wide']]; RY=[.075,.095,.12,.135*g,.145*g,.135*g*bel,.128*g*bel,.145*g,.165*g,.20*g*P['wide'],.245*g*P['wide']]; CY=[cy0,cy0+.005,cy0+.01,cy0+.0,hy-.02,hy-.005,hy,hy,hip[1]-.03,hip[1]-.03,hip[1]-.02]
    gn={x.index:x.name for x in body.vertex_groups}; tors=[]
    for v in body.data.vertices:
        t=sum(x.weight for x in v.groups if gn[x.group].startswith(('spine','root','pelvis','breast','upperleg','lowerleg'))); 
        if t>.6 and any(gn[x.group]=='body' for x in v.groups): tors.append(tuple(v.co))
    tors=np.array(tors)
    for i,z in enumerate(Z):
        if not hem<z<sh[2]-.02: continue
        q=tors[np.abs(tors[:,2]-z)<.055]
        if len(q): RX[i]=max(RX[i],np.abs(q[:,0]).max()*1.03+.014); f0,b0=q[:,1].min(),q[:,1].max(); CY[i]=(f0+b0)/2; RY[i]=max(RY[i] if z<hip[2] else 0,(b0-f0)/2*1.05+.016)
    fo=folds(P,seed,hip[2],hem); lo=np.array([-(wr[0]+.16),-.42,hem-.03],np.float32)*1.0; lo[1]=min(lo[1],wr[1]-.15); hi=np.array([-lo[0],.42,neck[2]+.09]); G=grid(lo,hi,vox)
    body_=prof(G,Z,RX,RY,CY,neck[2]+.03,hem,fo); d=body_; L=P['sleeve']; wend=el+(wr-el)*L; fl=P['flare']; ax=(wend-el)/np.linalg.norm(wend-el)
    ang=np.sin((np.abs(G[...,0])*70+G[...,2]*46)+seed)*.0035+np.sin(G[...,2]*95-G[...,1]*60)*.0025
    arm=smin(cap(G,sh-np.array([.02,0,.01]),el,.082*P['arm'],.066*P['arm'],True),cap(G,el,wend,.064*P['arm'],.060+.035*fl,True),.03)+ang; d=smin(d,arm,.05)
    d=smax(d,-cap(G,wend-ax*(.05 if L>.5 else .012),wend+ax*.12,.060*P['arm']+.022*fl-.021,.062*P['arm']+.05*fl-.010,True),.008)
    d=smax(d,-cap(G,[0,neck[1]-.02,neck[2]+.075],[0,neck[1]-.10,neck[2]-.035],.066,.03),.012)
    robe=surf(name+'.robe',d,lo,vox)
    bd=np.empty(len(ref.data.vertices)*3,np.float32); bco=np.empty(len(body.data.vertices)*3,np.float32); body.data.vertices.foreach_get('co',bco)
    def weigh(o,mode):
        act(o); dt=o.modifiers.new('dt','DATA_TRANSFER'); dt.object=ref; dt.use_vert_data=True; dt.data_types_verts={'VGROUP_WEIGHTS'}; dt.vert_mapping='POLYINTERP_NEAREST'; dt.layers_vgroup_select_src='ALL'; bpy.ops.object.datalayout_transfer(modifier='dt'); bpy.ops.object.modifier_apply(modifier='dt')
        keep={b.name for b in rig.data.bones if b.use_deform}; bad=('wrist','finger','meta','foot','toe')
        for gr in list(o.vertex_groups):
            if gr.name not in keep or (mode!='robe' and gr.name.startswith(('upperleg','lowerleg','pelvis'))): o.vertex_groups.remove(gr)
        n=len(o.data.vertices); names=[x.name for x in o.vertex_groups]; M=np.zeros((n,len(names)))
        for v in o.data.vertices:
            for x in v.groups: M[v.index,x.group]=x.weight
        def ix(q):
            if q not in names: names.append(q); o.vertex_groups.new(name=q); nonlocal_M.append(1)
            return names.index(q)
        nonlocal_M=[]; want=['root','upperleg01.L','upperleg01.R','upperleg02.L','upperleg02.R','lowerleg01.L','lowerleg01.R','lowerleg02.L','lowerleg02.R','head','neck01','neck02','neck03','spine01','spine02','lowerarm02.L','lowerarm02.R']
        for q in want: ix(q)
        M=np.concatenate([M,np.zeros((n,len(names)-M.shape[1]))],1); co=np.empty(n*3,np.float32); o.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); x,y,z=co.T; S=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
        for i,q in enumerate(names):
            if q.startswith(bad):
                sd=q[-2:]; M[:,names.index('lowerarm02'+sd) if q.startswith(('wrist','finger','meta')) else names.index('lowerleg02'+sd)]+=M[:,i]; M[:,i]=0
        M/=M.sum(1,keepdims=True)+1e-9
        if mode in('robe','mantle'):
            knee=J('lowerleg01.L')[2]; leg=S(hip[2]+.06,hip[2]-.20,z)*(np.abs(x)<.45)
            armw=sum(M[:,names.index(q)] for q in names if 'arm' in q); leg=leg*(1-np.clip(armw*1.5,0,1)); lf=S(-.075,.075,x); low=S(knee+.12,knee-.14,z)*.8; k=1 if mode=='robe' else .55
            T=np.zeros_like(M); 
            for sd,w in(('.L',lf),('.R',1-lf)): T[:,names.index('upperleg01'+sd)]=w*(1-low)*.4; T[:,names.index('upperleg02'+sd)]=w*(1-low)*.6; T[:,names.index('lowerleg01'+sd)]=w*low
            R=np.zeros_like(M); R[:,names.index('root')]=1; T=T*(.86*k)+R*(1-.86*k); M=M*(1-leg[:,None])+T*leg[:,None]
        if mode=='scarf':
            chin=J('head')[2]-.005; T=np.zeros_like(M); T[:,names.index('head')]=1; w=S(chin-.07,chin+.05,z); N=np.zeros_like(M); N[:,names.index('neck03')]=.3; N[:,names.index('spine01')]=.7; low=M.copy()*.5+N*.5; M=low*(1-w[:,None])+T*w[:,None]
        M[M<.01]=0; M/=M.sum(1,keepdims=True)+1e-9
        for gr in o.vertex_groups: gr.remove(range(n))
        for i,q in enumerate(names):
            gr=o.vertex_groups[q]
            for j in np.where(M[:,i]>0)[0]: gr.add([int(j)],float(M[j,i]),'REPLACE')
        act(o); bpy.ops.object.mode_set(mode='WEIGHT_PAINT'); bpy.ops.object.vertex_group_smooth(group_select_mode='ALL',factor=.5,repeat=8); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL',lock_active=False)
        o.parent=rig; am=o.modifiers.new('rig','ARMATURE'); am.object=rig; out.append(o)
    robe.data.materials.append(cloth_mat(name+'.robe',*P['robe'],scale=P['weave'],stripes=P['stripes'],kind=P['cloth'])); weigh(robe,'robe')
    # what the robe hides is not drawn
    c3=bco.reshape(-1,3); q=c3[:,None,None,:].astype(np.float32); dd=prof(q,Z,RX,RY,CY,neck[2]+.005,hem,None)[:,0,0]; da=smin(cap(q,sh,el,.07*P['arm'],.055*P['arm'],True),cap(q,el,wend-ax*.045,.052*P['arm'],.05,True),.03)[:,0,0]; hide=np.minimum(dd,da)<np.where(c3[:,2]>neck[2]-.07,-.03,-.014)
    hide|=(c3[:,2]<sh[2]-.035)&(c3[:,2]>max(hem+.06,J('lowerleg01.L')[2]*.6))&(np.abs(c3[:,0])<W*.95)      # never the body through a robe
    sg=body.vertex_groups.new(name='shown'); sg.add([int(i) for i in np.where(~hide)[0]],1,'REPLACE'); mm=body.modifiers.new('m','MASK'); mm.vertex_group='shown'
    if P['belt']:
        zz=[waist+.034,waist+.02,waist,waist-.02,waist-.034]; bx=[lerp(Z,RX,np.array(v)) for v in zz]; by=[lerp(Z,RY,np.array(v)) for v in zz]; e=[.006,.017,.021,.017,.006]; lo2=np.array([-.36,-.4,waist-.4],np.float32); G2=grid(lo2,np.array([.36,.4,waist+.06]),.0065); w=lambda th,z:.012*np.sin(th*2+z*60)+.006*np.sin(th*9+z*120)
        x=prof(G2,zz,[a+c for a,c in zip(bx,e)],[a+c for a,c in zip(by,e)],[float(lerp(Z,CY,np.array(v))) for v in zz],waist+.032,waist-.032,w); fy=float(lerp(Z,CY,np.array(waist)))-float(by[2])-.016
        for dx,ln in((-.028,.30),(.02,.25)): x=smin(x,cap(G2,[dx,fy,waist-.01],[dx*1.6,fy-.035*g,waist-ln],.011,.017),.012)
        x=smin(x,cap(G2,[-.02,fy,waist],[.02,fy,waist],.021,.021),.01); o=surf(name+'.sash',x,lo2,.0065); o.data.materials.append(cloth_mat(o.name,P['belt'],P['belt'],scale=8)); weigh(o,'sash')
    if P['mantle']:
        h2=P['capehem']; f2=folds(P,seed+2,hip[2],h2,.9); off=.034; Zm=[z for z in Z if z>h2+.05]+[h2]; n=len(Zm)-1; rx=[a+off+(.03 if i>4 else 0)+(.05 if i in(5,6) and P['belt'] else 0) for i,a in enumerate(RX[:n])]+[RX[n]+off+.05]; ry=[a+off+(.03 if i>4 else 0) for i,a in enumerate(RY[:n])]+[RY[n]+off+.04]; cy=CY[:n]+[CY[n]+.02]
        G3=grid(lo,hi,vox); q=prof(G3,Zm,rx,ry,cy,neck[2]+.05,h2-.2,f2); q=smin(q,cap(G3,sh-np.array([.03,0,0]),sh+(el-sh)*P['capearm'],.105,.098,True)+ang,.06); shell=smax(smax(q,-(q+.02),.004),h2+.012*np.sin(G3[...,0]*22)-G3[...,2],.012)
        A3=np.stack([np.abs(G3[...,0]),G3[...,1],G3[...,2]],-1)-sh; ua=(el-sh)/np.linalg.norm(el-sh); al=A3@ua; past=np.maximum(np.linalg.norm(el-sh)*P['capearm']-al+.006*np.sin(np.arctan2(A3[...,1],A3[...,2])*4+seed),np.linalg.norm(A3-al[...,None]*ua,axis=-1)-.15); shell=smax(shell,-past,.008); gap=P['open']*(1+1.3*np.clip((neck[2]-G3[...,2])/(neck[2]-h2),0,1))+.008*np.sin(G3[...,2]*14); front=np.where(G3[...,1]<cy0-.02,gap-np.abs(G3[...,0]),-1.0); shell=smax(shell,front,.01); shell=smax(shell,-cap(G3,[0,neck[1]-.01,neck[2]+.09],[0,neck[1]-.08,neck[2]-.0],.075,.05),.012)
        o=surf(name+'.mantle',shell,lo,vox); o.data.materials.append(cloth_mat(o.name,*P['mantle'],scale=5,kind='wool_boucle' if P['wool'] else 'rough_linen',stripes=P['capestripes'])); weigh(o,'mantle')
    hv=c3[(c3[:,2]>J('head')[2]-.0)&(~hide)]; bodyv=set(v.index for v in body.data.vertices if any(body.vertex_groups[x.group].name=='body' for x in v.groups)); hv=np.array([c3[i] for i in bodyv if c3[i,2]>J('head')[2]+.05]); top=hv[:,2].max(); mid=hv.mean(0); hx=np.abs(hv[:,0]).max(); fy=hv[:,1].min(); byy=hv[:,1].max(); eyeZ=J('eye.L')[2]; cyh=(fy+byy)/2+.012; P['headdims']=(top,hx,fy,byy,eyeZ)
    if P['scarf']:
        lo4=np.array([-.36,-.34,neck[2]-P['veil']-.05],np.float32); hi4=np.array([.36,.42,top+.09]); G4=grid(lo4,hi4,.0075); x,y,z=G4[...,0],G4[...,1],G4[...,2]
        cen=np.array([0,cyh,eyeZ+.02]); e=np.array([hx+.026,(byy-fy)/2+.022,top-cen[2]+.024]); hd=(np.linalg.norm((G4-cen)/e,axis=-1)-1)*e.min()
        zz=[eyeZ+.06,eyeZ,eyeZ-.09,neck[2]+.01,neck[2]-.05,neck[2]-.12,neck[2]-P['veil']]; f4=lambda th,zv:(.05*np.sin(6*th+1+seed)+.03*np.sin(11*th+seed))*np.clip((eyeZ-.02-zv)/.16,0,1)
        dr=prof(G4,zz,[hx+.02,hx+.03,hx+.034,W*.62,W*1.02,W*1.10,W*1.08],[.10,.108,.112,.125,.165,.18,.17],[cyh+.01,cyh+.012,cyh+.022,cy0+.03,cy0+.02,cy0+.02,cy0+.03],eyeZ+.07,neck[2]-P['veil'],f4); q=smin(hd,dr,.05); shell=smax(q,-(q+.011),.004)
        face=(np.linalg.norm((G4-np.array([0,fy-.03,eyeZ-.028]))/np.array([hx*.80,.125,.118]),axis=-1)-1)*.075; slit=smax(np.abs(x)-(.045+.10*np.clip((eyeZ-.10-z)/.25,0,1)),np.maximum(y-(fy+.10),z-(eyeZ-.06)),.02); shell=smax(shell,-smin(face,slit,.04),.012); shell=np.maximum(shell,neck[2]-P['veil']+.02+.02*np.sin(x*14+1)+(.16*np.clip((-.02-y)/.12,0,1))-z)
        o=surf(name+'.scarf',shell,lo4,.0075); o.data.materials.append(cloth_mat(o.name,*P['scarf'],scale=6,stripes=P['scarfstripes'])); weigh(o,'scarf')
        if P['band']:
            r=(np.linalg.norm((G4-cen)/(e+.006),axis=-1)-1)*e.min(); tilt=z-(eyeZ+.062)-(y-cyh)*.12; o=surf(name+'.band',np.sqrt(r**2+tilt**2)-.0105-.002*np.sin(np.arctan2(x,y)*40+z*200),lo4,.0075); o.data.materials.append(cloth_mat(o.name,P['band'],P['band'],scale=9)); weigh(o,'scarf')
    if P['beard'] or P['locks']: hairs(P,body,rig,ref,B,out)
    bpy.data.objects.remove(ref); return out
def hairs(P,body,rig,ref,B,out):
    """Beards and short hair: soft pointed locks, like the lion's mane"""
    rng=np.random.default_rng(P['seed']+3); from mathutils.kdtree import KDTree
    vs=body.data.vertices; gi=lambda n:body.vertex_groups[n].index; has=lambda v,g:any(x.group==g and x.weight>.3 for x in v.groups); lip=np.array([v.co for v in vs if has(v,gi('lips'))]); m=lip.mean(0); lw=np.abs(lip[:,0]).max(); top,hx,fy,byy,eyeZ=P['headdims']; bi=gi('body'); sc=gi('scalp'); V=[];F=[];col=[]; src=[]; tang=lambda n,d:(d-n*d.dot(n)).normalized(); c0=np.array(rgb(P['beardcol'] or P['haircol'])[:3]); h0=np.array(rgb(P['haircol'])[:3]); wts=[]
    chin=B['jaw'][1][2]; pts=[]
    for p in body.data.polygons:
        q=[vs[i] for i in p.vertices]
        if not all(has(v,bi) for v in q): continue
        c=np.array(p.center); n=np.array(p.normal)
        if c[2]<m[2]-.11: continue
        if P['beard'] and c[2]<m[2]+.075 and c[1]<byy-.10 and n[2]<.75:
            dx=abs(c[0]); line=m[2]+.016+.05*max(0,(dx-lw*1.35)/.03) ; line=min(line,eyeZ-.012)
            if c[2]<line and not(dx<lw*1.02 and abs(c[2]-m[2])<.0125 and c[1]<m[1]+.03) and not(dx<.007 and c[2]>m[2]) and c[2]>m[2]-.10: pts.append((c,n,p.area,'b'))
        if P['locks'] and all(has(v,sc) for v in q) and not(P['scarf'] and (c[1]-fy)/(byy-fy)>.22): pts.append((c,n,p.area,'h'))
    A=np.array([p[2] for p in pts]); L=P['beard']
    for (c,n,ar,k) in pts:
        cnt=ar/(.8e-5 if k=='b' else 1.9e-5); cnt=int(cnt)+(rng.random()<cnt%1)
        for _ in range(cnt):
            o=c+rng.standard_normal(3)*.0035-n*.003; nn=Vector(n)
            if k=='b': ln=(.020+.030*L+.075*L*max(0,min(1,(m[2]+.005-c[2])/.05))*(1-min(1,abs(c[0])/.075)**2))*(.8+.4*rng.random()); ln=min(ln,.018) if c[2]>m[2]+.004 and abs(c[0])<lw*1.2 else ln; fl=(tang(nn,Vector((c[0]*2.0,-.05,-1.0)))+nn*.30+Vector(rng.standard_normal(3)*.10)).normalized() if not(c[2]>m[2]+.003 and abs(c[0])<lw*1.3) else (nn*.45+Vector((np.sign(c[0])*.9,0,-.5))+Vector(rng.standard_normal(3)*.1)).normalized(); rad=.0042+.0018*L; cc=c0; gr=.022
            else: back=(c[1]-fy)/(byy-fy); ln=P['locks']*(.8+.4*rng.random())*(.62 if back<.38 else 1); fl=(tang(nn,Vector((c[0]*9+(.35 if back<.38 else 0),.35 if back<.38 else -.75+back*1.3,-.1 if back<.38 else -.35-.5*back)))+nn*.33+Vector(rng.standard_normal(3)*.16)).normalized(); rad=.0062; cc=h0; gr=.3*ln
            sd=fl.cross(nn).normalized(); up=sd.cross(fl).normalized(); b=len(V); nseg=6; sh=.7+.6*rng.random(); wob=rng.random()*6
            for j in range(nseg):
                t=j/(nseg-1); rr=rad*(.55+.6*math.sin(math.pi*min(1,.15+t*.75)))*(1-t**2.5)+.0004; q=Vector(o)+fl*ln*t+Vector((0,0,-1))*gr*t*t+sd*.004*math.sin(t*5+wob)*(ln/.05)**.5
                for a in range(5): th=a*math.tau/5; V.append(tuple(q+sd*math.cos(th)*rr+up*math.sin(th)*rr*.6)); col.append(np.clip(cc*(.55+.75*t)*sh,0,1)); wts.append(1); src.append(o)
            for j in range(nseg-1):
                for a in range(5): F.append((b+j*5+a,b+j*5+(a+1)%5,b+(j+1)*5+(a+1)%5,b+(j+1)*5+a))
    o=mesh(rig.name+'.hair',V,F); ca=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.concatenate([np.array(col),np.ones((len(V),1))],1).astype(np.float32).ravel()); o.data.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(V,np.float32).ravel())
    o.data.materials.append(beasts.coat(rig.name+'.hairm','fur',.72)); w=np.array(wts); 
    for nm,ix in(('head',np.where(w==1)[0]),('jaw',np.where(w==0)[0])): 
        if len(ix): o.vertex_groups.new(name=nm).add([int(i) for i in ix],1,'REPLACE')
    o.parent=rig; am=o.modifiers.new('rig','ARMATURE'); am.object=rig; out.append(o); P['src']=np.array(src); P['hairob']=o; print('locks',len(V)//30)
def person(name):
    P,body,rig,parts=make(name); a,b,mx=P['skin']; bm=bpy.data.materials.new(name+'.skin'); skin(bm,tex(a),tex(b),mx,P['tint'],P['tone'],P['flat']); body.data.materials.clear(); body.data.materials.append(bm)
    if parts['hair']: hairmat(parts['hair'],P['haircol'])
    hairmat(parts['brow'],P.get('browcol',P['haircol']),.6,3.5); hairmat(parts['lash'],'#120a06'); eyemat(parts['eyes'],P['iris'])
    for n in parts['teeth'].data.materials[0].node_tree.nodes:
        if n.type=='MIX_RGB': n.inputs[0].default_value=1
    if P.get('hairout') and parts['hair']:                              # long hair lies over the robe, not inside it
        nz=rig.data.bones['neck01'].head_local.z; H_=parts['hair']; bz=rig.data.bones['spine02'].head_local.y
        def push(c): k=max(0,min(1,(nz+.09-c.z)/.14)); k=k*k*(3-2*k); c.y+=k*(.062 if c.y>bz-.02 else -.05); c.x*=1+.12*k
        for g in ([k.data for k in H_.data.shape_keys.key_blocks] if H_.data.shape_keys else [H_.data.vertices]): [push(v.co) for v in g]
    clothes=dress(P,body,rig)
    act(body); TargetService.bake_targets(body)
    for f in FACE: TargetService.load_target(body,D+'/kit/user/extensions/user_default/mpfb/data/targets/expression/units/caucasian/'+f+'.target.gz',weight=0,name=f)
    FaceService.interpolate_targets(body)
    if P.get('hairob'):                                                # the beard moves with the mouth
        from mathutils.kdtree import KDTree
        h=P['hairob']; n=len(body.data.vertices); kb=body.data.shape_keys.key_blocks; ge=lambda k:(lambda a:(k.data.foreach_get('co',a),a.reshape(-1,3))[1])(np.empty(n*3,np.float32)); b0=ge(kb[0]); kd=KDTree(n); [kd.insert(c,i) for i,c in enumerate(b0)]; kd.balance(); near=np.array([kd.find(q)[1] for q in P['src'][::30]]).repeat(30); H=np.empty(len(h.data.vertices)*3,np.float32); h.data.vertices.foreach_get('co',H); h.shape_key_add(name='Basis',from_mix=False)
        for f in FACE:
            dl=(ge(kb[f])-b0)[near]
            if np.abs(dl).max()>1e-4: q=h.shape_key_add(name=f,from_mix=False); q.data.foreach_set('co',(H.reshape(-1,3)+dl).ravel()); q.value=0
    s=body.modifiers.new('sub','SUBSURF'); s.levels=0; s.render_levels=1
    for k,w in(('mouth-corner-puller',P['smile']),('eye-left-opened-up',.0)): body.data.shape_keys.key_blocks[k].value=w
    for o in [body]+[c for c in rig.children if c.type=='MESH' and c!=body]:      # every part follows the face of the body
        ks=o.data.shape_keys
        if o!=body and ks:
            for k in ks.key_blocks:
                if k.name in FACE: d=k.driver_add('value').driver; d.type='SUM'; v=d.variables.new(); v.targets[0].id_type='KEY'; v.targets[0].id=body.data.shape_keys; v.targets[0].data_path=f'key_blocks["{k.name}"].value'
    rig.pose.bones['head'].scale=(P['head'],)*3; rig['cast']=name; return P,body,rig,parts,clothes
def studio(rig,cam=(0,-2.2,1.25),look=(0,0,1.0),lens=60,out='t.png',size=(900,1100)):
    s=C.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.32,.42,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
    for n,l,e,sz,c in[('k',(-1.6,-2,2.4),120,1.2,(1,.86,.7)),('r',(1.6,1.4,2.3),160,1,(.7,.82,1)),('f',(2,-1.8,1.2),30,2,(1,.9,.85))]:
        d=bpy.data.lights.new(n,'AREA'); d.energy=e; d.size=sz; d.color=c; o=bpy.data.objects.new(n,d); C.collection.objects.link(o); o.location=l; o.rotation_euler=(Vector(look)-Vector(l)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=20)
    cd=bpy.data.cameras.new('c'); cd.lens=lens; co=bpy.data.objects.new('c',cd); C.collection.objects.link(co); co.location=cam; co.rotation_euler=(Vector(look)-Vector(cam)).to_track_quat('-Z','Y').to_euler(); s.camera=co
    s.render.engine='BLENDER_EEVEE_NEXT'; s.eevee.taa_render_samples=24; s.eevee.use_raytracing=True; s.render.resolution_x,s.render.resolution_y=size; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.render.filepath=out; bpy.ops.render.render(write_still=True)
def baby():
    """A sleeping baby wrapped in soft cloth"""
    CAST['baby']=dict(W_,age=.0,hair=None,flat=.6,tone='#c98a68',eye=.4,smile=.25,brow='eyebrow006'); P,body,rig,parts=make('baby'); a,b,mx=P['skin']; bm=bpy.data.materials.new('baby.skin'); skin(bm,tex(a),tex(b),mx,P['tint'],P['tone'],P['flat']); body.data.materials.clear(); body.data.materials.append(bm); hairmat(parts['brow'],'#3a2416',.6,2); hairmat(parts['lash'],'#120a06'); eyemat(parts['eyes'],P['iris']); act(body); TargetService.bake_targets(body)
    B={b.name:np.array(b.head_local) for b in rig.data.bones}; hd=B['head']; ref=[v.co for v in body.data.vertices if v.co.z>hd[2]+.02 and any(body.vertex_groups[x.group].name=='body' for x in v.groups)]; H=np.array(ref); top=H[:,2].max(); cz=(top+hd[2])/2+.01; r=np.abs(H[:,0]).max(); fy,by=H[:,1].min(),H[:,1].max(); cy=(fy+by)/2; ft=B['foot.L'][2]; ln=top-ft; lo=np.array([-.30*ln-.05,-.30*ln-.08,ft-.03],np.float32); hi=np.array([.30*ln+.05,.30*ln+.08,top+.06]); G=grid(lo,hi,.006*max(.6,ln)); x,y,z=G[...,0],G[...,1],G[...,2]
    q=smin(cap(G,[0,cy+.01,hd[2]-.10*ln],[0,cy+.0,ft+.16*ln],.165*ln,.10*ln),(np.linalg.norm((G-np.array([0,cy+.01,cz]))/np.array([r+.022,(by-fy)/2+.026,(top-hd[2])/2+.045]),axis=-1)-1)*r,.06*ln); band=.006*np.abs(np.sin((z*1.0+x*.7)*38/ln*.62))+.004*np.sin((z-x*.8)*30/ln); q=q-band*np.clip((hd[2]-.02-z)/.05,0,1); face=(np.linalg.norm((G-np.array([0,fy-.03*ln,cz-.080*ln]))/np.array([r*.84,(by-fy)*.42,(top-hd[2])*.46]),axis=-1)-1)*r*.6; o=surf('baby.wrap',smax(q,-face,.014),lo,.006*max(.6,ln)); o.data.materials.append(cloth_mat('baby.wrap','#f6efe0','#e6dac2',scale=9)); o.parent=rig; o.vertex_groups.new(name='head').add([v.index for v in o.data.vertices if v.co.z>hd[2]],1,'REPLACE')
    for f in FACE: TargetService.load_target(body,D+'/kit/user/extensions/user_default/mpfb/data/targets/expression/units/caucasian/'+f+'.target.gz',weight=0,name=f)
    FaceService.interpolate_targets(body)
    for ob in [body]+[c for c in rig.children if c.type=='MESH']:
        if ob.data.shape_keys:
            for k,w in(('eye-left-closure',1),('eye-right-closure',1),('mouth-corner-puller',.3)):
                if k in ob.data.shape_keys.key_blocks: ob.data.shape_keys.key_blocks[k].value=w
    sg=body.vertex_groups.new(name='shown'); sg.add([v.index for v in body.data.vertices if v.co.z>hd[2]-.02*ln and v.co.y<cy+.01],1,'REPLACE'); body.modifiers.new('m','MASK').vertex_group='shown'; s=body.modifiers.new('sub','SUBSURF'); s.levels=0; s.render_levels=1; rig['cast']='baby'; rig['size']=float(ln); print('baby',ln); return P,body,rig,parts,[o]
if __name__=='__main__':
    import time; a=sys.argv[sys.argv.index('--')+1:]; os.makedirs(K+'cast',exist_ok=True); os.makedirs(D+'/out',exist_ok=True); t=time.time(); P,body,rig,parts,clothes=person(a[0]) if a[0]!='baby' else baby(); print('made in',round(time.time()-t)); C.scene.frame_set(1); C.scene.frame_end=1
    bpy.ops.wm.save_as_mainfile(filepath=K+f'cast/{a[0]}.blend')
    if len(a)>1:
        h=rig.data.bones['head'].head_local; t=time.time(); studio(rig,cam=(.5,-h.z*2.1,h.z*.85),look=(0,0,h.z*.6),out=D+f'/out/{a[0]}_a.png'); print('drawn in',round(time.time()-t)); h=rig.data.bones['head'].head_local; studio(rig,cam=(.35,-1.0,h.z+.12),look=(0,-.05,h.z+.07),lens=75,out=D+f'/out/{a[0]}_b.png',size=(900,900))
