"""Sculpts the films' animals from soft blended shapes, with bones. go.sh beasts.py <name>... [test]  ->  kit/cast/<name>.blend"""
import bpy,sys,os,math,numpy as np,openvdb as vdb
from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__)); K=D+'/kit/'; C=bpy.context
sys.path.insert(0,D)
def hexc(h): v=np.array([int(h[i:i+2],16)/255 for i in(1,3,5)]); return np.where(v>.04045,((v+.055)/1.055)**2.4,v/12.92)
# +y is behind the animal; it looks toward -y. A part: bone, a, b, ra, rb, colour, k (how softly it joins), s (flatness across x), pair
class S:
    def __init__(s): s.p=[]; s.b={}; s.eyes=[]; s.x=[]
    def bone(s,n,a,b,par=None): s.b[n]=(tuple(a),tuple(b),par)
    def cap(s,bone,a,b,ra,rb,col,k=.04,sx=1,pair=False,cut=False): s.p.append(dict(bone=bone,a=np.array(a,float),b=np.array(b,float),ra=ra,rb=rb,col=hexc(col),k=k,sx=sx,pair=pair,cut=cut))
def dist(p,P):
    q=P.copy()
    if p['pair']: q=np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1)
    a,b=p['a'],p['b']; c=(a+b)/2; sx=p['sx']; q=q-a; ab=b-a; q0=q.copy(); q0[...,0]=q[...,0]/sx if sx!=1 else q[...,0]; d=np.array([ab[0]/sx if sx!=1 else ab[0],ab[1],ab[2]]); L=max(1e-9,d@d); t=np.clip((q0@d)/L,0,1); r=p['ra']+(p['rb']-p['ra'])*t
    return (np.linalg.norm(q0-t[...,None]*d,axis=-1)-r)*min(1,sx)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def build(s,name,vox=.012):
    lo=np.min([np.minimum(p['a']-max(p['ra'],p['rb'])*1.2,p['b']-max(p['ra'],p['rb'])*1.2) for p in s.p],0)-.05; hi=np.max([np.maximum(p['a']+max(p['ra'],p['rb'])*1.2,p['b']+max(p['ra'],p['rb'])*1.2) for p in s.p],0)+.05
    m=max(abs(lo[0]),hi[0]); lo[0]=-m-.03; hi[0]=m+.03; n=((hi-lo)/vox).astype(int)+1; print(name,n,n.prod()/1e6)
    g=[lo[i]+np.arange(n[i],dtype=np.float32)*vox for i in range(3)]; f=None; P=np.stack(np.meshgrid(*g,indexing='ij'),-1).astype(np.float32)
    for p in s.p:
        if p['cut']: f=-smin(-f,dist(p,P),p['k'])
        else: d=dist(p,P).astype(np.float32); f=d if f is None else smin(f,d,p['k'])
    G=vdb.FloatGrid(1.0); G.copyFromArray(np.clip(f,-.1,.1).astype(np.float32)); G.transform=vdb.createLinearTransform(vox); v,q=G.convertToQuads(0.0); v=np.asarray(v)+lo; q=np.asarray(q)
    me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],q[:,::-1].tolist()); me.update(); o=bpy.data.objects.new(name,me); C.collection.objects.link(o)
    for x in me.polygons: x.use_smooth=True
    # colour and bones by closeness to each part
    par=[p for p in s.p if not p['cut']]; ds=np.stack([dist(p,v) for p in par],1); w=np.exp(-np.maximum(ds,0)/.014-0*ds); w/=w.sum(1,keepdims=True)+1e-9; col=w@np.stack([p['col'] for p in par]); ca=me.color_attributes.new('col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.concatenate([col,np.ones((len(v),1))],1).astype(np.float32).ravel())
    w=np.exp(-np.maximum(ds,-.05)/.022); w/=w.sum(1,keepdims=True)+1e-9
    for sweep in range(1): pass
    slot=getattr(s,'slot',None); vg={}
    for i,p in enumerate(par):
        names=[p['bone']+'.L',p['bone']+'.R'] if p['pair'] else [p['bone']]
        for j,nm in enumerate(names):
            ww=w[:,i]*(1 if not p['pair'] else ((v[:,0]>=0) if j==0 else (v[:,0]<0))); vg[nm]=vg.get(nm,0)+ww
    if slot:                                         # a mouth that really opens: above the slot is head, below it is jaw, and the inside is dark
        at,sf,su,cut=slot; q=(v-at)@sf; z=np.clip(q/.03,0,1); low=((v-at)@su)<0; tot=vg['head']+vg['jaw']; vg['jaw']=(1-z)*vg['jaw']+z*np.where(low,tot,0); vg['head']=tot-vg['jaw']
        i=dist(cut,v)<.0065; col[i]=hexc('#4a1c1a'); ca.data.foreach_set('color',np.concatenate([col,np.ones((len(v),1))],1).astype(np.float32).ravel())
    for nm,ww in vg.items():
        gr=o.vertex_groups.new(name=nm)
        for i in np.where(ww>.02)[0]: gr.add([int(i)],float(ww[i]),'REPLACE')
    act(o); 
    bpy.ops.object.mode_set(mode='WEIGHT_PAINT'); bpy.ops.object.vertex_group_smooth(group_select_mode='ALL',factor=.5,repeat=max(3,int(.05/vox))); bpy.ops.object.mode_set(mode='OBJECT')
    sm=o.modifiers.new('s','SMOOTH'); sm.factor=.5; sm.iterations=3; bpy.ops.object.modifier_apply(modifier='s')
    rs=me.attributes.new('rest','FLOAT_VECTOR','POINT'); rs.data.foreach_set('vector',v.astype(np.float32).ravel()); ar=bpy.data.armatures.new(name+'.rig'); r=bpy.data.objects.new(name,ar); r.name=name; o.name=name+'.body'; C.collection.objects.link(r); act(r); bpy.ops.object.mode_set(mode='EDIT')
    for nm,(a,b,pr) in s.b.items():
        for sd in(['.L','.R'] if a[0]>.001 or nm in s.x else ['']):
            e=ar.edit_bones.new(nm+sd); m=-1 if sd=='.R' else 1; e.head=(a[0]*m,a[1],a[2]); e.tail=(b[0]*m,b[1],b[2]); e.roll=0
            if pr: e.parent=ar.edit_bones.get(pr+sd) or ar.edit_bones.get(pr)
    bpy.ops.object.mode_set(mode='OBJECT'); o.parent=r; am=o.modifiers.new('rig','ARMATURE'); am.object=r; return o,r
def act(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); C.view_layer.objects.active=o
def coat(name,kind,rough=.75):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; L=t.links.new; p=t.nodes['Principled BSDF']; a=t.nodes.new('ShaderNodeVertexColor'); a.layer_name='col'; tc=t.nodes.new('ShaderNodeAttribute'); tc.attribute_name='rest'
    n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=6; n.inputs['Detail'].default_value=6; L(tc.outputs['Vector'],n.inputs[0]); r=t.nodes.new('ShaderNodeMapRange'); L(n.outputs[0],r.inputs[0]); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=.78; r.inputs[4].default_value=1.14
    mu=t.nodes.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; L(a.outputs[0],mu.inputs[6]); L(r.outputs[0],mu.inputs[7]); out=mu.outputs[2]
    if kind=='zebra':
        w=t.nodes.new('ShaderNodeTexWave'); w.bands_direction='Y'; w.inputs['Scale'].default_value=3.4; w.inputs['Distortion'].default_value=2.2; w.inputs['Detail'].default_value=1; w.inputs['Detail Scale'].default_value=1.3; L(tc.outputs['Vector'],w.inputs[0]); c=t.nodes.new('ShaderNodeValToRGB'); c.color_ramp.elements[0].position=.42; c.color_ramp.elements[1].position=.5; c.color_ramp.elements[0].color=(.02,.017,.015,1); L(w.outputs[0],c.inputs[0]); m2=t.nodes.new('ShaderNodeMix'); m2.data_type='RGBA'; m2.blend_type='MULTIPLY'; m2.inputs[0].default_value=1; L(out,m2.inputs[6]); L(c.outputs[0],m2.inputs[7]); out=m2.outputs[2]
    if kind=='giraffe':
        w=t.nodes.new('ShaderNodeTexVoronoi'); w.feature='DISTANCE_TO_EDGE'; w.inputs['Scale'].default_value=4.2; L(tc.outputs['Vector'],w.inputs[0]); c=t.nodes.new('ShaderNodeValToRGB'); c.color_ramp.elements[0].position=.045; c.color_ramp.elements[1].position=.085; c.color_ramp.elements[0].color=(1,1,1,1); c.color_ramp.elements[1].color=(.42,.2,.09,1); L(w.outputs[0],c.inputs[0]); m2=t.nodes.new('ShaderNodeMix'); m2.data_type='RGBA'; m2.blend_type='MULTIPLY'; L(a.outputs[0],m2.inputs[6]); L(c.outputs[0],m2.inputs[7]); s=t.nodes.new('ShaderNodeSeparateColor'); L(a.outputs[0],s.inputs[0]); g=t.nodes.new('ShaderNodeMapRange'); L(s.outputs[0],g.inputs[0]); g.inputs[1].default_value=.5; g.inputs[2].default_value=.62; L(g.outputs[0],m2.inputs[0]); out=m2.outputs[2]
    L(out,p.inputs['Base Color']); p.inputs['Roughness'].default_value=rough; p.inputs['Sheen Weight'].default_value=.35; p.inputs['Sheen Roughness'].default_value=.45; p.inputs['Specular IOR Level'].default_value=.25
    bn=t.nodes.new('ShaderNodeTexNoise'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,.22,.6); L(tc.outputs['Vector'],mp.inputs[0]); L(mp.outputs[0],bn.inputs[0]); bn.inputs['Scale'].default_value={'wool':60,'hide':26}.get(kind,170); bn.inputs['Detail'].default_value=3; b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value={'hide':.35}.get(kind,.3); b.inputs['Distance'].default_value=.012; L(bn.outputs[0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal']); return m
def solid(name,h,rough=.4,coatw=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*hexc(h),1); p.inputs['Roughness'].default_value=rough; p.inputs['Coat Weight'].default_value=coatw; p.inputs['Coat Roughness'].default_value=.02; return m
def stick(o,rig,bone):
    g=o.vertex_groups.new(name=bone); g.add(range(len(o.data.vertices)),1,'REPLACE'); o.parent=rig; a=o.modifiers.new('rig','ARMATURE'); a.object=rig
def ball(name,c,r,mat,rig,bone,sc=(1,1,1),seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r,location=c,scale=sc); o=C.object; o.name=name; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); bpy.ops.object.shade_smooth(); o.data.materials.append(mat); stick(o,rig,bone); return o
def eyes(s,name,rig,iris='#3a1f0e'):
    for (x,y,z),r in s.eyes:
        for sd,m in(('L',1),('R',-1)):
            ball(f'{name}.eye{sd}',(x*m,y,z),r,solid('eye','#0c0705',.08,1),rig,'head'); d=Vector((x*.55*m,-abs(x)*.75,x*.25)).normalized(); c=Vector((x*m,y,z))+d*r*.42; ball(f'{name}.iris{sd}',c,r*.72,solid('iris',iris,.1,1),rig,'head'); ball(f'{name}.pupil{sd}',c+d*r*.36,r*.42,solid('pupil','#030202',.05,1),rig,'head')
            ball(f'{name}.lid{sd}',(x*m*.985,y+r*.10,z+r*.22),r*1.05,s.lid,rig,'head')
def leg(s,front,x,y,top,h,r,col,foot,fc,k=.05,thick=1.0,hoof=True,back=0):
    """h: where the belly starts; the leg bends the way a real one does"""
    n='f' if front else 'h'; kn=h*.52; an=h*.13
    if front: a=(x*.95,y,top); e=(x,y+.03,h*.98); w=(x,y-.0,kn); t=(x,y+.01,an); g=(x,y-.02,.0)
    else: a=(x*.9,y,top); e=(x,y-.07*h/.5,h*.95); w=(x,y+.09*h/.5,kn*.98); t=(x,y+.03*h/.5,an); g=(x,y+.0*h,.0)
    if r>.12 and not front: e=(x,y-.02,h*.98); w=(x,y+.035,kn*.98); t=(x,y+.015,an); g=(x,y-.01,.0); k*=1.6      # an elephant stands on pillars
    s.x+= [n+'1',n+'2',n+'3']
    s.bone(n+'1',a,w if False else e,'chest' if front else 'hips'); s.bone(n+'2',e,w,n+'1'); s.bone(n+'3',w,t,n+'2'); s.bone(n+'4',t,(g[0],g[1]-.03,.01),n+'3'); s.x.append(n+'4')
    s.cap(n+'1',a,e,r*2.1*thick,r*1.45*thick,col,k,1,True); s.cap(n+'2',e,w,r*1.35*thick,r*.92,col,k*.5,1,True); s.cap(n+'3',w,t,r*.95,r*.74,col if thick>1.3 else fc,k*.4,1,True)
    s.cap(n+'4',t,(g[0],g[1]-.01,r*.6),r*.86,r*.98 if hoof else r*1.1,foot,k*.3,1,True)
def quad(h,L,depth,width,leg_h,neck,head,col,belly,legc,hoof,r,tail,hump=0,mane=None,ear=(.09,.035),earz=1,thick=1,hoofed=True,muzzle=None,k=.07,face=None,nose='#1c1412',jaw=.55):
    """neck=(length, angle up in degrees, radius at chest, radius at head); head=(length, skull radius, muzzle radius, angle down)"""
    s=S(); y0=-L/2; y1=L/2; bz=h-depth/2; face=face or col; muzzle=muzzle or face
    s.bone('hips',(0,0,bz),(0,y1,bz)); s.bone('chest',(0,0,bz),(0,y0,bz+.02),'hips')
    s.cap('chest',(0,y0+depth*.32,bz),(0,-.02,bz-.02),depth*.5,depth*.5,col,k,width/depth); s.cap('hips',(0,.0,bz-.01),(0,y1-depth*.36,bz+.02),depth*.49,depth*.47,col,k,width/depth*.98); s.cap('chest',(0,y0*.5,bz-depth*.2),(0,y1*.45,bz-depth*.18),depth*.32,depth*.3,belly,k,width/depth*1.05)
    leg(s,True,width*.33,y0+depth*.34,bz,leg_h,r,legc,hoof,legc,k*.7,thick,hoofed); leg(s,False,width*.33,y1-depth*.30,bz+.02,leg_h,r*1.05,legc,hoof,legc,k*.7,thick*1.08,hoofed)
    nl,na,nr0,nr1=neck; a=math.radians(na); n0=np.array((0,y0+depth*.22,bz+depth*.18)); n1=n0+np.array((0,-math.cos(a),math.sin(a)))*nl*.5; n2=n0+np.array((0,-math.cos(a+.12),math.sin(a+.12)))*nl
    s.bone('neck1',n0,n1,'chest'); s.bone('neck2',n1,n2,'neck1'); s.cap('neck1',n0,n1,nr0,(nr0+nr1)/2,col,k,.8); s.cap('neck2',n1,n2,(nr0+nr1)/2,nr1,col,k*.8,.85)
    hl,sr,mr,hd=head; d=math.radians(hd); f=np.array((0,-math.cos(d),-math.sin(d))); u=np.array((0,-math.sin(d),math.cos(d))); c=n2+f*sr*.35+u*sr*.2; m=c+f*(hl-sr*.6)
    s.bone('head',n2,m,'neck2'); s.cap('head',c,c+f*hl*.18,sr,sr*.92,face,k*.6,.92); s.cap('head',c+f*hl*.2-u*sr*.12,m-u*mr*.05,sr*.76,mr,face,k*.6,.88); s.cap('head',m-f*mr*.5-u*mr*.1,m+f*mr*.12-u*mr*.15,mr*1.02,mr*.98,muzzle,k*.3,1.02)
    s.cap('jaw',c+f*hl*.1-u*sr*.5,m-f*mr*.25-u*mr*.72,sr*.55,mr*.62,muzzle if jaw>1 else face,k*.35,.85); s.bone('jaw',c-u*sr*.4,m-u*mr*.6,'head')
    nx=mr*.42; s.cap('head',(nx,*(m+f*mr*.82+u*mr*.28)[1:]),(nx,*(m+f*mr*.86+u*mr*.12)[1:]),mr*.2,mr*.16,nose,.008,1,True)
    ex=sr*.80; e=c+f*hl*.13+u*sr*.30; s.eyes.append(((ex,e[1],e[2]),sr*.235)); s.cap('head',(ex*.93,e[1]+.004,e[2]+sr*.16),(ex*.93,e[1]-sr*.2,e[2]+sr*.17),sr*.14,sr*.1,face,.03,1,True)
    s.x+=['ear']; el,er=ear; eb=c-f*sr*.35+u*sr*.72; et=np.array((sr*.55+el*(.75 if earz<.6 else .38),*(eb-f*el*.18+u*el*earz)[1:])); s.bone('ear',(sr*.55,eb[1],eb[2]),et,'head'); mid=(np.array((sr*.55,*eb[1:]))+et)/2; s.cap('ear',(sr*.55,*eb[1:]),mid,er*.6,er,face,.02,1,True); s.cap('ear',mid,et,er,er*.35,face,.02,1,True)
    s.cap('ear',(mid+np.array((sr*.55,*eb[1:])))/2+f*er*.95,mid*.45+et*.55+f*er*.75,er*.45,er*.4,'#c99a86' if col!='#4a4038' else '#6b5048',.012,1,True,True)
    tl,tr,tc,tuft=tail; t0=np.array((0,y1-depth*.02,bz+depth*.28)); t1=t0+np.array((0,tl*.28,-tl*.42)); t2=t0+np.array((0,tl*.3,-tl)); s.bone('tail1',t0,t1,'hips'); s.bone('tail2',t1,t2,'tail1'); s.cap('tail1',t0-np.array((0,.05,0)),t1,tr*1.2,tr,col,.04); s.cap('tail2',t1,t2,tr,tr*.8,tc,.03)
    if tuft: s.cap('tail2',t2,t2-np.array((0,-.01,tl*.22)),tuft,tuft*.45,tc,.03)
    if hump: s.cap('hips',(0,.02,h+hump*.2),(0,.05,h+hump*.35),hump,hump*.7,col,.14,.8)
    if mane:
        for i in range(9): q=i/8; p=n0*(1-q)+(n2+u*sr*.55)*q; back=np.array((0,math.sin(a),math.cos(a)))*(nr0*(1-q)+nr1*q)*.95; s.cap('neck1' if q<.5 else 'neck2',p+back,p+back*1.28,.022+.01*(1-q),.014,mane,.018,.8)
        s.cap('head',c-f*sr*.2+u*sr*.95,c+f*sr*.55+u*sr*.92,.024,.012,mane,.02)
    s.c,s.f,s.u,s.m,s.n0,s.n2,s.sr,s.mr=c,f,u,m,n0,n2,sr,mr; return s
def wool(s,o,amt=.042,sc=13):                       # a curly fleece: little round lumps pushed out where the coat is pale
    from mathutils import noise
    c=np.empty(len(o.data.vertices)*4,np.float32); o.data.color_attributes['col'].data.foreach_get('color',c); c=c.reshape(-1,4)[:,:3].mean(1); me=o.data; ns=[v.normal.copy() for v in me.vertices]
    for v,n,w in zip(me.vertices,ns,c):
        k=max(0,min(1,(w-.42)/.16))
        if k: d=noise.voronoi(v.co*sc,distance_metric='DISTANCE')[0]; v.co+=n*(amt*k*(1.05-1.5*min(.9,d[0])))
def make(name):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kind='fur'; vox=.011; iris='#4a2a12'; extra=None
    if name in('sheep','lamb'): s=quad(.72,.95,.40,.36,.32,(.26,48,.13,.10),(.22,.085,.05,38),'#efe6d6','#e8dcc8','#cbb79e','#3a2d25',.030,(.2,.035,'#efe6d6',0),ear=(.11,.03),earz=.12,face='#cdb8a0',muzzle='#c2a68c'); s.cap('head',s.c-s.f*.02+s.u*.045,s.c-s.f*.06+s.u*.06,.075,.08,'#efe6d6',.03); kind='wool'
    elif name=='blacksheep': s=quad(.72,.95,.40,.36,.32,(.26,48,.13,.10),(.22,.085,.05,38),'#efe6d6','#e8dcc8','#2c2420','#1a1512',.030,(.2,.035,'#efe6d6',0),ear=(.11,.03),earz=.12,face='#2e2622',muzzle='#26201c'); s.cap('head',s.c-s.f*.02+s.u*.045,s.c-s.f*.06+s.u*.06,.075,.08,'#efe6d6',.03); kind='wool'
    elif name=='goat': s=quad(.74,.92,.34,.28,.38,(.34,58,.10,.07),(.24,.075,.046,35),'#8a6040','#d8c4a4','#5a3d28','#241a14',.026,(.14,.025,'#5a3d28',.02),ear=(.14,.032),earz=.05,face='#8a6040',muzzle='#d8c4a4')
    elif name=='donkey': s=quad(1.18,1.35,.48,.42,.62,(.52,46,.17,.115),(.40,.125,.082,48),'#8d8378','#d9cfc0','#a0968a','#2a2420',.044,(.5,.03,'#5a5048',.05),mane='#3a302a',ear=(.27,.05),earz=1,face='#8d8378',muzzle='#e2d9cb'); vox=.013
    elif name=='horse': s=quad(1.5,1.75,.60,.50,.80,(.72,50,.21,.13),(.50,.14,.09,52),'#7a4524','#6d3c1e','#4a2814','#1a1310',.050,(.62,.05,'#1c120d',.08),mane='#1c120d',ear=(.15,.04),earz=1.1,face='#7a4524',muzzle='#3a2114'); vox=.015
    elif name=='zebra': s=quad(1.3,1.5,.54,.46,.68,(.58,50,.19,.12),(.44,.13,.085,50),'#f4efe6','#fbf7f0','#f4efe6','#1a1613',.046,(.5,.03,'#f4efe6',.05),mane='#efe9df',ear=(.17,.05),earz=1.1,face='#f4efe6',muzzle='#2c2522'); vox=.014; kind='zebra'
    elif name=='cow': s=quad(1.38,1.75,.72,.62,.58,(.42,22,.24,.17),(.46,.165,.115,46),'#a8683c','#c79468','#8d5430','#241a16',.062,(.75,.03,'#5e3620',.055),ear=(.2,.055),earz=.05,face='#a8683c',muzzle='#e6cdb4'); vox=.015; extra='horn'
    elif name=='camel': s=quad(1.7,1.55,.66,.54,.98,(.95,34,.17,.11),(.44,.125,.085,22),'#c1935c','#b3844e','#ba8b54','#5a4430',.052,(.5,.03,'#8a6238',.045),hump=.24,ear=(.08,.035),earz=.8,face='#c69a64',muzzle='#d6b080'); vox=.015
    elif name in('lion','lioness','cub'): 
        s=quad(.98,1.45,.46,.40,.46,(.28,30,.18,.16),(.30,.165,.098,18),'#cf9a55','#e3c08a','#cf9a55','#c08a48',.052,(.72,.028,'#cf9a55' if name=='lioness' else '#5a3216',.05),ear=(.10,.052),earz=.8,thick=1.25,hoofed=False,face='#d6a35e',muzzle='#efdcb8',nose='#6e3a30'); iris='#a8701c'; vox=.013
        c,f,u,m,sr,mr=s.c,s.f,s.u,s.m,s.sr,s.mr; X=np.array((1.,0,0)); s.cap('head',c+f*.09+u*.03,m+f*mr*.45+u*mr*.42,.075,.044,'#d6a35e',.04)
        z=[p for p in s.p if p['bone']=='head' and p['k']==.07*.3][0]; z['ra']=mr*.9; z['rb']=mr*.72
        s.cap('head',m+f*mr*.2-u*mr*.12+X*mr*.42,m+f*mr*.62-u*mr*.2+X*mr*.36,mr*.52,mr*.44,'#f4e6c8',.014,1,True); s.cap('jaw',m+f*mr*.1-u*mr*1.05,m+f*mr*.45-u*mr*1.0,mr*.5,mr*.40,'#f4e6c8',.03,1.25)
        z=[p for p in s.p if p['bone']=='head' and p['pair'] and abs(p['ra']-sr*.14)<1e-6][0]; e=c+f*.148+u*sr*.36; s.eyes=[((sr*.52,e[1],e[2]),.036)]; z['a']=e+X*sr*.40+u*.040-f*.012; z['b']=e+X*sr*.74+u*.034-f*.03; z['ra']=.026; z['rb']=.02
        at=m-f*mr*.35-u*mr*.66; cut=dict(bone='jaw',a=at,b=m+f*mr*1.5-u*mr*.60,ra=.010,rb=.010,col=None,k=.006,sx=11,pair=False,cut=True); s.p.append(cut); s.slot=(at,f,u,cut); vox=.0095; s.face=True
        if name=='lion': extra='mane'
    elif name=='elephant': s=quad(2.5,2.5,1.35,1.15,1.05,(.35,20,.55,.46),(.62,.42,.26,42),'#8c8580','#968e88','#857e79','#d6cabb',.165,(1.0,.05,'#6a635f',.05),ear=(.12,.1),earz=.2,thick=1.0,hoofed=False,k=.16,nose='#7a736e'); vox=.03; kind='hide'; extra='trunk'
    elif name=='giraffe': s=quad(2.6,1.55,.78,.60,1.62,(1.95,66,.26,.115),(.50,.13,.085,30),'#ecc890','#f1dcb4','#efd5a4','#5a4332',.066,(.8,.035,'#5a3c22',.06),mane='#8a4e24',ear=(.17,.045),earz=.25,face='#ecc890',muzzle='#d8b890'); vox=.019; kind='giraffe'; extra='osc'
    elif name=='dog': s=quad(.56,.72,.25,.21,.30,(.20,52,.09,.07),(.21,.082,.044,15),'#b98a58','#ead9bd','#d8bd94','#8a6a48',.024,(.3,.026,'#ead9bd',.03),ear=(.1,.04),earz=.35,hoofed=False,face='#b98a58',muzzle='#ead9bd'); vox=.009
    elif name=='pig': s=quad(.62,1.0,.44,.38,.24,(.16,12,.18,.15),(.30,.135,.08,18),'#e6a898','#e9b4a4','#dd9c8c','#7a5048',.04,(.12,.014,'#e6a898',0),ear=(.12,.05),earz=.5,face='#e6a898',muzzle='#dc9284')
    if extra=='trunk':
        s.p=[p for p in s.p if p['bone']!='ear']; base=s.m+s.f*s.mr*.1; pts=[base]; ang=math.radians(62)
        for i in range(6): pts.append(pts[-1]+np.array((0,-math.cos(ang),-math.sin(ang)))*.245); ang+=.16 if i<4 else -.62
        for i in range(6): s.bone(f'trunk{i+1}',pts[i],pts[i+1],'head' if i==0 else f'trunk{i}'); s.cap(f'trunk{i+1}',pts[i],pts[i+1],.2-.024*i,.176-.024*i,'#8c8580',.09)
        e=s.c-s.f*.18; s.b['ear']=((.30,e[1],e[2]+.1),(1.0,e[1]+.35,e[2]-.05),'head')
        for i in range(9): 
            a=-1.25+i*.3; q=np.array((.36+.50*math.cos(a*.6),e[1]+.16+.18*math.cos(a),e[2]-.02+.56*math.sin(a))); s.cap('ear',(.34,e[1]+.05,e[2]+.16*math.sin(a)),q,.05,.062,'#8a827d',.07,1,True)
    o,r=build(s,name,vox); s.lid=o_m=coat(name+'.coat',kind); o.data.materials.append(o_m); lid=solid(name+'.lid','#%02x%02x%02x'%tuple(int(255*(x**(1/2.2))) for x in s.p[[i for i,p in enumerate(s.p) if p['bone']=='head'][0]]['col']),.7); s.lid=lid; eyes(s,name,r,iris)
    if kind=='wool': wool(s,o)
    def horn(pts,rad,col,nm):
        for m in(1,-1):
            cu=bpy.data.curves.new(nm,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=1; cu.bevel_resolution=4; sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1); sp.use_endpoint_u=True; sp.order_u=3
            for i,p in enumerate(pts): sp.points[i].co=(p[0]*m,p[1],p[2],1); sp.points[i].radius=rad*(1-.86*i/(len(pts)-1))
            h=bpy.data.objects.new(nm,cu); C.collection.objects.link(h); act(h); bpy.ops.object.convert(target='MESH'); h=C.object; h.data.materials.append(solid(nm,col,.4)); bpy.ops.object.shade_smooth(); stick(h,r,'head')
    c,f,u=s.c,s.f,s.u
    if extra=='horn': b=c-f*.05+u*.13; horn([(.10,b[1],b[2]),(.2,b[1]-.0,b[2]+.02),(.29,b[1]-.05,b[2]+.12),(.27,b[1]-.09,b[2]+.24)],.034,'#e4d6bc','horn')
    if name=='goat': b=c-f*.02+u*.065; horn([(.03,b[1],b[2]),(.045,b[1]+.02,b[2]+.09),(.07,b[1]+.09,b[2]+.16),(.09,b[1]+.17,b[2]+.15)],.018,'#8a7a64','horn')
    if extra=='osc':
        b=c-f*.05+u*.11
        for m in(1,-1): ball('osc',(.055*m,b[1],b[2]+.09),.032,solid('oscm','#3a2418',.8),r,'head'); 
        horn([(.05,b[1],b[2]-.02),(.053,b[1],b[2]+.04),(.055,b[1],b[2]+.09)],.024,'#d8b07a','oscs')
    if extra=='trunk': b=s.m-s.u*s.mr*.5; horn([(.17,b[1],b[2]),(.2,b[1]-.16,b[2]-.22),(.2,b[1]-.42,b[2]-.3),(.17,b[1]-.62,b[2]-.16)],.062,'#f2e8d4','tusk')
    if getattr(s,'face',0):                              # nose, the line below it, whisker spots, tongue and two small teeth
        mr,m=s.mr,s.m; X=np.array((1.,0,0)); P=lambda a,b,x=0: tuple(m+f*mr*a+u*mr*b+X*mr*x); dk=solid('nose','#4a2420',.35,.4); tilt=math.atan2(f[2],-f[1])
        n=ball('nose',P(.86,.30),mr*.40,dk,r,'head',(1.15,.62,.62)); ball('nose2',P(.98,.10),mr*.20,dk,r,'head',(.9,.7,1.0)); horn([P(1.02,.06,.0),P(1.08,-.2,.0),P(1.0,-.48,.0)],mr*.05,'#4a2420','lip')
        for x,a,b in((.30,1.0,-.12),(.46,.92,-.02),(.44,.94,-.26),(.62,.78,-.14)):
            for q in(1,-1): ball('spot',P(a,b,x*q),mr*.045,dk,r,'head',seg=8)
        ball('tongue',P(.25,-.74),mr*.42,solid('tongue','#c9605c',.35,.3),r,'jaw',(1,1.3,.18))
        for q in(1,-1): ball('tooth',P(.62,-.56,.34*q),mr*.10,solid('tooth','#f6efdf',.3,.3),r,'head',(.7,.7,1.7),12)
    if extra=='mane': lionmane(s,o,r)
    return s,o,r
def lionmane(s,o,r):
    """Locks of hair: many soft pointed tufts laid round the neck and head"""
    rng=np.random.default_rng(5); V=[];F=[];cols=[]; W={'head':[],'neck2':[],'neck1':[],'chest':[]}
    from mathutils.bvhtree import BVHTree
    bv=BVHTree.FromObject(o,C.evaluated_depsgraph_get()); path=[(s.c+s.f*.0+s.u*.0,'head',.8),(s.n2+(s.n0-s.n2)*.05,'head',.95),(s.n2+(s.n0-s.n2)*.35,'neck2',1.05),(s.n2+(s.n0-s.n2)*.7,'neck1',1.1),(s.n0+np.array((0,.02,-.05)),'chest',1.05)]
    for ri,(c,bone,ln) in enumerate(path):
        ax=Vector((s.n2-s.n0) if ri else s.f).normalized(); e1=Vector((1,0,0)); e2=ax.cross(e1).normalized()
        for i in range(62):
            a=2*math.pi*(i+rng.random()*.8)/62; d=(e1*math.cos(a)+e2*math.sin(a)).normalized(); h=bv.ray_cast(Vector(c)+d*1.2+ax*(rng.random()-.5)*.08,-d)
            if h[0] is None: continue
            p=h[0]-d*.015; L=(.2+.09*rng.random())*ln*(1.15 if d.z<-.2 else 1); fl=(d*.75-ax*.95+Vector((0,0,-.45))+Vector(rng.standard_normal(3)*.14)).normalized() if ri else (d*.95-ax*.5+Vector((0,0,-.1))+Vector(rng.standard_normal(3)*.12)).normalized(); side=fl.cross(d).normalized(); up=side.cross(fl).normalized(); b=len(V); n=7
            for j in range(n):
                t=j/(n-1); rr=.034*(math.sin(math.pi*min(1,.25+t*.8))**.8)*(1-t**3)+.002; q=p+fl*L*t+Vector((0,0,-1))*L*.38*t*t+side*.02*math.sin(t*5+i)
                for m in range(6): th=m*math.pi/3; V.append(tuple(q+side*math.cos(th)*rr+up*math.sin(th)*rr*.55)); cols.append(np.array(hexc('#7a431c'))*(1-t)*(.75+.5*rng.random())+hexc('#b8742e')*t if ri<2 else np.array(hexc('#4c2810'))*(1-t)+hexc('#8a4e20')*t); W[bone].append(len(V)-1)
            for j in range(n-1):
                for m in range(6): F.append((b+j*6+m,b+j*6+(m+1)%6,b+(j+1)*6+(m+1)%6,b+(j+1)*6+m))
    me=bpy.data.meshes.new('mane'); me.from_pydata(V,[],F); m=bpy.data.objects.new(r.name+'.mane',me); C.collection.objects.link(m)
    for p in me.polygons: p.use_smooth=True
    ca=me.color_attributes.new('col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.concatenate([np.array(cols),np.ones((len(V),1))],1).astype(np.float32).ravel()); me.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(V,np.float32).ravel()); me.materials.append(coat('mane','fur',.6))
    for b,ix in W.items(): m.vertex_groups.new(name=b).add(ix,1,'REPLACE')
    m.parent=r; x=m.modifiers.new('rig','ARMATURE'); x.object=r
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]; test='test' in a; os.makedirs(K+'cast',exist_ok=True); os.makedirs(D+'/out',exist_ok=True)
    for n in a:
        if n=='test': continue
        s,o,r=make(n); bpy.ops.wm.save_as_mainfile(filepath=K+f'cast/{n}.blend')
        if test:
            import people; H=max(v.co.z for v in o.data.vertices); people.studio(r,cam=(H*1.5,-H*1.9-.6,H*.75),look=(0,-.1*H,H*.5),lens=52,out=D+f'/out/b_{n}.png',size=(640,560))
