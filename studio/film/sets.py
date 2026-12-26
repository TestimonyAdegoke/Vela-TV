"""Places, light and things for the films."""
import bpy,math,random,os,numpy as np
from mathutils import Vector,Matrix,Euler,noise
import rig as R, people as Pp, beasts as Bb
D=os.path.dirname(os.path.abspath(__file__)); K=D+'/kit/'; V=Vector; C=bpy.context; rgb=Pp.rgb
rnd=random.Random(1)
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mesh(name,v,f,mat=None,smooth=True,uv=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v],[],f); me.update(); o=link(bpy.data.objects.new(name,me))
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if uv:
        l=me.uv_layers.new(name='UVMap'); [setattr(l.data[li],'uv',uv[vi]) for p in me.polygons for li,vi in zip(p.loop_indices,p.vertices)]
    if mat: me.materials.append(mat)
    return o
# ------------------------------------------------------------------ materials
_m={}
def N(t,k,**i):
    n=t.nodes.new('ShaderNode'+k)
    for a,b in i.items():
        if a.startswith('_'): setattr(n,a[1:],b)
    return n
def pbr(tex,scale=1,tint='#ffffff',mix=None,rough=None,bump=.6,sat=1,obj=True,dark=1,tex2=None,m2=.5):
    """A photographed surface wrapped from every side; tex2 comes through in patches"""
    key=(tex,scale,tint,str(mix),rough,bump,sat,obj,dark,tex2,m2)
    if key in _m: return _m[key]
    m=bpy.data.materials.new(tex); m.use_nodes=True; t=m.node_tree; L=t.links.new; p=t.nodes['Principled BSDF']; tc=N(t,'TexCoord'); mp=N(t,'Mapping'); mp.inputs['Scale'].default_value=(1/scale,)*3
    if obj: L(tc.outputs['Object'],mp.inputs[0])
    else: g=N(t,'NewGeometry'); L(g.outputs['Position'],mp.inputs[0])
    def layer(tx):
        out=[]
        for s,col in(('c',True),('d',False),('r',False)):
            f=K+f'ph/t/{tx}_{s}.jpg'
            if not os.path.exists(f): out.append(None); continue
            n=N(t,'TexImage',_projection='BOX',_projection_blend=.25); n.image=bpy.data.images.load(f,check_existing=True); n.image.colorspace_settings.name='sRGB' if col else 'Non-Color'; L(mp.outputs[0],n.inputs[0]); out.append(n.outputs[0])
        return out
    a=layer(tex); col,hgt,ro=a
    if tex2:
        b=layer(tex2); ns=N(t,'TexNoise'); ns.inputs['Scale'].default_value=.35/scale*2; ns.inputs['Detail'].default_value=5; L(tc.outputs['Object'] if obj else g.outputs['Position'],ns.inputs[0]); mr=N(t,'MapRange'); L(ns.outputs[0],mr.inputs[0]); mr.inputs[1].default_value=m2-.07; mr.inputs[2].default_value=m2+.07
        def mixer(x,y,ty='RGBA'):
            q=N(t,'Mix',_data_type=ty); L(mr.outputs[0],q.inputs[0]); i=(6,7,2) if ty=='RGBA' else (2,3,0); L(x,q.inputs[i[0]]); L(y,q.inputs[i[1]]); return q.outputs[i[2]]
        col=mixer(col,b[0]); hgt=mixer(hgt,b[1],'FLOAT') if hgt and b[1] else hgt
    h=N(t,'HueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=dark; L(col,h.inputs['Color']); mu=N(t,'Mix',_data_type='RGBA',_blend_type='MULTIPLY'); mu.inputs[0].default_value=1; L(h.outputs[0],mu.inputs[6]); mu.inputs[7].default_value=rgb(tint); out=mu.outputs[2]
    if mix: q=N(t,'Mix',_data_type='RGBA'); q.inputs[0].default_value=mix[1]; L(out,q.inputs[6]); q.inputs[7].default_value=rgb(mix[0]); out=q.outputs[2]
    L(out,p.inputs['Base Color'])
    if rough is not None: p.inputs['Roughness'].default_value=rough
    elif ro: L(ro,p.inputs['Roughness'])
    if hgt: b=N(t,'Bump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.03*scale; L(hgt,b.inputs['Height']); L(b.outputs[0],p.inputs['Normal'])
    p.inputs['Specular IOR Level'].default_value=.3; _m[key]=m; return m
def flat(h,rough=.7,emit=0,metal=0,sheen=0,name='flat',sss=0,alpha=1,coat=0):
    key=('f',h,rough,emit,metal,sheen,alpha,coat)
    if key in _m: return _m[key]
    m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=rgb(h); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal; p.inputs['Sheen Weight'].default_value=sheen; p.inputs['Coat Weight'].default_value=coat
    if emit: p.inputs['Emission Color'].default_value=rgb(h); p.inputs['Emission Strength'].default_value=emit
    if alpha<1: p.inputs['Alpha'].default_value=alpha; m.surface_render_method='BLENDED'
    _m[key]=m; return m
WOOD=lambda s=1.2,t='#d8b48c':pbr('weathered_brown_planks',s,t); BEAM=lambda t='#b98f63':pbr('bark_brown_02',.7,t); MUD=lambda t='#f0d2a4':pbr('clay_plaster',2.2,t,mix=('#c99f6b',.35)); STONE=lambda t='#ecd6b0':pbr('sandstone_blocks_05',1.6,t)
# ------------------------------------------------------------------ shapes
def box(sx,sy,sz,loc=(0,0,0),mat=None,rot=0,bev=.02,wob=0,name='box',seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name=name; o.scale=(sx,sy,sz); bpy.ops.object.transform_apply(scale=True)
    if wob:
        b=o.modifiers.new('s','SUBSURF'); b.subdivision_type='SIMPLE'; b.levels=b.render_levels=4; bpy.ops.object.modifier_apply(modifier='s')
        for v in o.data.vertices: v.co+=noise.noise_vector(v.co*1.1+V((loc[0],loc[1],0)))*wob
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=seg; m.limit_method='ANGLE'
    o.location=loc; o.rotation_euler=(0,0,rot) if not isinstance(rot,(tuple,list)) else rot; bpy.ops.object.shade_smooth_by_angle(angle=.7)
    if mat: o.data.materials.append(mat)
    return o
def pole(a,b,r,mat,r2=None,seg=14,bend=0,name='pole'):
    a,b=V(a),V(b); d=b-a; n=6; vs=[];fs=[]; q=d.to_track_quat('Z','Y'); 
    for i in range(n+1):
        t=i/n; rr=r+((r2 or r)-r)*t; c=a+d*t+q@V((math.sin(t*3.1)*bend,0,0))
        for j in range(seg): th=2*math.pi*j/seg; vs.append(c+q@V((math.cos(th)*rr*(1+.08*math.sin(th*3+i)),math.sin(th)*rr,0)))
    fs=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(n) for j in range(seg)]+[tuple(range(seg))[::-1],tuple(n*seg+j for j in range(seg))]; return mesh(name,vs,fs,mat)
def lathe(prof,mat,loc=(0,0,0),seg=40,name='pot',scale=1): # prof: (radius,height) from the bottom
    v=[];f=[]; n=len(prof)
    for r,z in prof:
        for j in range(seg): a=2*math.pi*j/seg; v.append((math.cos(a)*r*scale,math.sin(a)*r*scale,z*scale))
    f=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(n-1) for j in range(seg)]; o=mesh(name,v,f,mat); o.location=loc; return o
_lib=None
def prop(name,loc=(0,0,0),scale=1,rot=0,tint=None):
    """A thing from polyhaven.com"""
    if name not in bpy.data.objects or bpy.data.objects[name].get('src')!=1:
        with bpy.data.libraries.load(K+'cast/props.blend') as (a,b): b.objects=[n for n in a.objects if n==name] or [n for n in sorted(a.objects) if n.startswith(name+'.')][:1]
        if not b.objects: raise KeyError(name)
        s=b.objects[0]; s['src']=1; s.name=name
    s=bpy.data.objects[name]; o=s.copy(); o['src']=0; link(o); o.location=loc; o.scale=(scale,)*3 if not isinstance(scale,tuple) else scale; o.rotation_euler=(0,0,rot) if not isinstance(rot,(tuple,list)) else rot; return o
def scatter(src,pts,name='sc'):
    """The same thing in many places: pts are (x,y,z,size,turn)"""
    v=[];f=[]
    for x,y,z,s,a in pts:
        b=len(v); c,q=math.cos(a)*.5*s,math.sin(a)*.5*s; v+=[(x-c+q,y-q-c,z),(x+c+q,y+q-c,z),(x+c-q,y+q+c,z),(x-c-q,y-q+c,z)]; f.append((b,b+1,b+2,b+3))
    o=mesh(name,v,f,smooth=False); o.instance_type='FACES'; o.use_instance_faces_scale=True; o.instance_faces_scale=1; o.show_instancer_for_render=False; src=src if isinstance(src,bpy.types.Object) else prop(src); src.parent=o; src.location=(0,0,0); src.matrix_parent_inverse=Matrix.Identity(4); return o
def spread(n,area,h,seed=1,size=(.7,1.3),keep=None,ang=None):
    r=random.Random(seed); out=[]; tr=0
    while len(out)<n and tr<n*20:
        tr+=1; x=r.uniform(area[0],area[1]); y=r.uniform(area[2],area[3])
        if keep and not keep(x,y): continue
        out.append((x,y,h(x,y)-.02,r.uniform(*size),r.random()*6.28 if ang is None else ang))
    return out
def terrain(h,area,mat,step=.5,name='land'):
    x0,x1,y0,y1=area; nx=int((x1-x0)/step)+1; ny=int((y1-y0)/step)+1; v=[(x0+i*step,y0+j*step,h(x0+i*step,y0+j*step)) for j in range(ny) for i in range(nx)]; return mesh(name,v,[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)],mat)
def rolling(amp=1,f=.05,flat_r=6,seed=0,c=(0,0),rise=0):
    """Hills that leave a level place in the middle"""
    def h(x,y):
        d=math.hypot(x-c[0],y-c[1]); k=min(1,max(0,(d-flat_r)/(flat_r*2+4))); k=k*k*(3-2*k); return amp*k*(noise.noise(V((x*f,y*f,seed)))+.45*noise.noise(V((x*f*2.3,y*f*2.3,seed+4)))+.4)+.05*noise.noise(V((x*.7,y*.7,seed)))+rise*k
    return h
def ridge(dist,height,col,seed=0,width=None,rough=1,y=None,snow=False,mat=None,arc=1.0):
    """Far hills, one behind another"""
    v=[];f=[]; n=160; w=width or dist*3.4
    for i in range(n):
        x=(i/(n-1)-.5)*w; top=height*(.55+.5*noise.noise(V((x*3.2/dist,seed,0)))+.22*rough*noise.noise(V((x*9/dist,seed+3,0)))+.08*rough*noise.noise(V((x*26/dist,seed+5,0)))); yy=dist-abs(x)*.12*arc
        v.append((x,yy-.5,-.4*dist))
        for j in range(8): t=j/7; v.append((x+noise.noise(V((x*.05,j,seed)))*dist*.01,yy+t*height*1.2+noise.noise(V((x*8/dist,t*3,seed)))*height*.25*(1-t),top*t**.8))
    f=[(i*9+j,(i+1)*9+j,(i+1)*9+j+1,i*9+j+1) for i in range(n-1) for j in range(8)]; return mesh('ridge',v,f,mat or flat(col,1))
def grass_tuft(cols=('#6f8f3a','#a9b85a'),n=26,h=.32,seed=1):
    r=random.Random(seed); v=[];f=[];c=[]; a0,b0=[np.array(rgb(x)) for x in cols]
    for i in range(n):
        a=r.random()*6.28; d=r.random()**.7*.2; x,y=math.cos(a)*d,math.sin(a)*d; H=h*r.uniform(.55,1.15); lean=r.uniform(.1,.5)*H; w=.009; dx,dy=math.cos(a+r.uniform(-1,1)),math.sin(a+r.uniform(-1,1)); b=len(v)
        for j in range(4): t=j/3; ww=w*(1-t*.92); v+=[(x+dx*lean*t*t-dy*ww,y+dy*lean*t*t+dx*ww,H*t),(x+dx*lean*t*t+dy*ww,y+dy*lean*t*t-dx*ww,H*t)]; k=a0*(.45+.55*t)*(1-t)+b0*t; c+=[k,k]
        for j in range(3): f.append((b+j*2,b+j*2+1,b+j*2+3,b+j*2+2))
    o=mesh('tuft',v,f,vcol('grass',.6)); ca=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); q=np.array(c,np.float32); q[:,3]=1; ca.data.foreach_set('color',q.ravel()); return o
def vcol(name,rough=.6,sss=0,emit=0):
    if name in _m: return _m[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; p=t.nodes['Principled BSDF']; a=N(t,'VertexColor',_layer_name='col'); t.links.new(a.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=rough; p.inputs['Specular IOR Level'].default_value=.2
    if emit: t.links.new(a.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=emit
    _m[name]=m; return m
def flower(col='#e8506a',mid='#f6c94a',seed=1,h=.28):
    r=random.Random(seed); v=[];f=[];c=[]; g=np.array(rgb('#5d8038')); P=np.array(rgb(col)); M=np.array(rgb(mid))
    def add(vs,fs,cl): b=len(v); v.extend(vs); f.extend([tuple(b+i for i in x) for x in fs]); c.extend([cl]*len(vs))
    for s in range(3):
        ox,oy=r.uniform(-.1,.1),r.uniform(-.1,.1); H=h*r.uniform(.7,1.2); tx,ty=ox+r.uniform(-.05,.05),oy+r.uniform(-.05,.05); add([(ox-.004,oy,0),(ox+.004,oy,0),(tx+.003,ty,H),(tx-.003,ty,H)],[(0,1,2,3)],g); np_=7
        for i in range(np_):
            a=6.283*i/np_+r.random()*.2; R_=.045; d=V((math.cos(a),math.sin(a),.35)); q=V((-math.sin(a),math.cos(a),0)); o=V((tx,ty,H)); add([o,o+d*R_*.55+q*.015,o+d*R_,o+d*R_*.55-q*.015],[(0,1,2,3)],P*r.uniform(.8,1.15))
        add([V((tx,ty,H+.004))+V((math.cos(6.283*i/6)*.012,math.sin(6.283*i/6)*.012,.006)) for i in range(6)],[(0,1,2,3,4,5)],M)
    o=mesh('flower',v,f,vcol('flower',.55)); ca=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); q=np.array(c,np.float32); q[:,3]=1; ca.data.foreach_set('color',q.ravel()); return o
def straw(n,area,z=0,seed=2,ln=.22,col=('#d9b45c','#b98a38'),height=.0,name='hay',mound=None):
    r=random.Random(seed); v=[];f=[];c=[]; a0,b0=[np.array(rgb(x)) for x in col]
    for i in range(n):
        x=r.uniform(area[0],area[1]); y=r.uniform(area[2],area[3]); zz=z+(mound(x,y) if mound else 0)+r.random()*height; a=r.random()*6.28; e=r.uniform(-.35,.45); L=ln*r.uniform(.5,1.2); d=V((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)))*L; s=V((-math.sin(a),math.cos(a),0))*.0032; u=V((0,0,.004)); p=V((x,y,zz)); b=len(v); m=p+d*.5+V((0,0,.02*r.random())); v+=[p-s,p+s,p+u,m-s,m+s,m+u,p+d-s*.6,p+d+s*.6,p+d+u*.6]; f+=[(b,b+1,b+4,b+3),(b+1,b+2,b+5,b+4),(b+2,b,b+3,b+5),(b+3,b+4,b+7,b+6),(b+4,b+5,b+8,b+7),(b+5,b+3,b+6,b+8)]; k=a0+(b0-a0)*r.random(); c+=[k*r.uniform(.8,1.1)]*9
    o=mesh(name,v,f,vcol('straw',.55)); ca=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); q=np.array(c,np.float32); q[:,3]=1; ca.data.foreach_set('color',q.ravel()); return o
# ------------------------------------------------------------------ light and sky
def sky(ramp,stars=0,sun=None,strength=1,glow=None,clouds=0,cloudcol='#ffffff',seed=0,light=None):
    """ramp: colours from the horizon up; sun: (direction, colour, size, strength) drawn in the sky"""
    w=bpy.data.worlds.new('sky'); C.scene.world=w; w.use_nodes=True; t=w.node_tree; L=t.links.new; bg=t.nodes['Background']; tc=N(t,'TexCoord'); sp=N(t,'SeparateXYZ'); L(tc.outputs['Generated'],sp.inputs[0]); cr=N(t,'ValToRGB'); e=cr.color_ramp; e.interpolation='EASE'
    while len(e.elements)<len(ramp): e.elements.new(.5)
    for el,(p,c) in zip(e.elements,ramp): el.position=p; el.color=rgb(c)
    mr=N(t,'MapRange'); L(sp.outputs[2],mr.inputs[0]); mr.inputs[1].default_value=-.05; mr.inputs[2].default_value=1; L(mr.outputs[0],cr.inputs[0]); out=cr.outputs[0]
    def add(a,b,fac=1,mode='ADD'):
        m=N(t,'Mix',_data_type='RGBA',_blend_type=mode); 
        if isinstance(fac,(int,float)): m.inputs[0].default_value=fac
        else: L(fac,m.inputs[0])
        L(a,m.inputs[6]); L(b,m.inputs[7]) if not isinstance(b,tuple) else setattr(m.inputs[7],'default_value',b); return m.outputs[2]
    if stars:
        up=N(t,'MapRange'); L(sp.outputs[2],up.inputs[0]); up.inputs[1].default_value=.02; up.inputs[2].default_value=.3
        for sc,th,br in((95,.022,1.0),(48,.018,2.4),(170,.03,.35)):
            vo=N(t,'TexVoronoi'); vo.inputs['Scale'].default_value=sc; L(tc.outputs['Generated'],vo.inputs[0]); m=N(t,'MapRange'); L(vo.outputs['Distance'],m.inputs[0]); m.inputs[1].default_value=th*2.2; m.inputs[2].default_value=th*.3; m.inputs[3].default_value=0; m.inputs[4].default_value=br*stars
            tw=N(t,'SeparateColor'); L(vo.outputs['Color'],tw.inputs[0]); q=N(t,'Math',_operation='MULTIPLY'); L(m.outputs[0],q.inputs[0]); pw=N(t,'Math',_operation='POWER'); L(tw.outputs[0],pw.inputs[0]); pw.inputs[1].default_value=2.5; L(pw.outputs[0],q.inputs[1]); q2=N(t,'Math',_operation='MULTIPLY'); L(q.outputs[0],q2.inputs[0]); L(up.outputs[0],q2.inputs[1]); out=add(out,(.95,.95,1.1,1),q2.outputs[0]); m2=out.node; m2.clamp_factor=False
        nb=N(t,'TexNoise'); nb.inputs['Scale'].default_value=2.2; nb.inputs['Detail'].default_value=8; mpp=N(t,'Mapping'); mpp.inputs['Rotation'].default_value=(.5,.7,0); mpp.inputs['Scale'].default_value=(1,1,3.2); L(tc.outputs['Generated'],mpp.inputs[0]); L(mpp.outputs[0],nb.inputs[0]); m=N(t,'MapRange'); L(nb.outputs[0],m.inputs[0]); m.inputs[1].default_value=.52; m.inputs[2].default_value=.8; m.inputs[4].default_value=.10*stars; out=add(out,rgb('#8a7ae0'),m.outputs[0])
    if clouds:
        mp=N(t,'Mapping'); mp.inputs['Scale'].default_value=(1,1,2.6); mp.inputs['Location'].default_value=(seed,seed*.7,0); L(tc.outputs['Generated'],mp.inputs[0]); nb=N(t,'TexNoise'); nb.inputs['Scale'].default_value=2.6; nb.inputs['Detail'].default_value=9; nb.inputs['Roughness'].default_value=.56; nb.inputs['Distortion'].default_value=.25; L(mp.outputs[0],nb.inputs[0]); m=N(t,'MapRange',_interpolation_type='SMOOTHSTEP'); L(nb.outputs[0],m.inputs[0]); m.inputs[1].default_value=.60-.16*clouds; m.inputs[2].default_value=.84-.14*clouds; m.inputs[4].default_value=min(1,.55+.45*clouds); hz=N(t,'MapRange'); L(sp.outputs[2],hz.inputs[0]); hz.inputs[1].default_value=0; hz.inputs[2].default_value=.12; q=N(t,'Math',_operation='MULTIPLY'); L(m.outputs[0],q.inputs[0]); L(hz.outputs[0],q.inputs[1])
        nb2=N(t,'TexNoise'); nb2.inputs['Scale'].default_value=5; nb2.inputs['Detail'].default_value=6; L(mp.outputs[0],nb2.inputs[0]); sh=N(t,'Mix',_data_type='RGBA'); L(nb2.outputs[0],sh.inputs[0]); a=np.array(rgb(cloudcol)); sh.inputs[6].default_value=tuple(a*.55)[:3]+(1,); sh.inputs[7].default_value=tuple(a*1.15)[:3]+(1,); out=add(out,sh.outputs[2],q.outputs[0],'MIX'); w['cloud']=mp.name
    if sun:
        d,cl,size,st=sun; d=V(d).normalized(); vm=N(t,'VectorMath',_operation='DOT_PRODUCT'); L(tc.outputs['Generated'],vm.inputs[0]); vm.inputs[1].default_value=d; c=math.cos(math.radians(size)); m=N(t,'MapRange'); L(vm.outputs['Value'],m.inputs[0]); m.inputs[1].default_value=c-(1-c)*.12; m.inputs[2].default_value=c; m.inputs[4].default_value=st; x=out; out=add(x,rgb(cl),m.outputs[0]); out.node.clamp_factor=False
        for wd,k in((9,.5),(28,.28),(60,.10)):
            pw=N(t,'MapRange',_interpolation_type='SMOOTHERSTEP'); L(vm.outputs['Value'],pw.inputs[0]); pw.inputs[1].default_value=math.cos(math.radians(wd)); pw.inputs[2].default_value=1; pw.inputs[4].default_value=k*(glow if glow is not None else 1); out=add(out,rgb(cl),pw.outputs[0]); out.node.clamp_factor=False
    L(out,bg.inputs[0]); bg.inputs[1].default_value=strength
    if light is not None:                            # what the camera sees and what lights the scene can differ
        b2=N(t,'Background'); L(out,b2.inputs[0]); b2.inputs[1].default_value=light; lp=N(t,'LightPath'); mx=N(t,'MixShader'); L(lp.outputs['Is Camera Ray'],mx.inputs[0]); L(b2.outputs[0],mx.inputs[1]); L(bg.outputs[0],mx.inputs[2]); L(mx.outputs[0],t.nodes['World Output'].inputs[0])
    return w
def lamp(kind,loc,energy,col='#ffffff',size=.5,look=None,name='lamp',spot=60,blend=.6,spread=None,shadow=True):
    d=bpy.data.lights.new(name,kind); d.energy=energy; d.color=rgb(col)[:3]; o=link(bpy.data.objects.new(name,d)); o.location=loc; d.use_shadow=shadow
    if kind=='SUN': d.angle=math.radians(size)
    elif kind=='AREA': d.size=size
    else: d.shadow_soft_size=size
    if kind=='SPOT': d.spot_size=math.radians(spot); d.spot_blend=blend
    if look is not None: o.rotation_euler=(V(look)-V(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def sunlight(frm,energy,col='#ffffff',size=1.5): return lamp('SUN',V(frm)*10,energy,col,size,look=(0,0,0),name='sun')
def vary(o,path,fn,n): R.bake(o,path,np.array([fn(i/24) for i in range(n)],np.float32))
def flicker(l,n,base,amt=.18,seed=0): vary(l.data,'energy',lambda t:base*(1+amt*(noise.noise(V((t*7,seed,0)))+.6*noise.noise(V((t*17,seed,2))))),n)
def flame(loc,s=1,n=None,seed=0):
    prof=[(0,0),(.35,.12),(.5,.35),(.42,.65),(.22,1.0),(.0,1.45)]; o=lathe([(r*.05*s,z*.08*s) for r,z in prof],flat('#ffb347',.5,emit=18),loc,20,'flame'); i=lathe([(r*.026*s,z*.05*s) for r,z in prof],flat('#fff2c0',.5,emit=40),loc,16,'core'); i.parent=o; i.location=(0,0,0)
    if n: vary(o,'scale',lambda t:(1+.12*noise.noise(V((t*6,seed,0))),1+.12*noise.noise(V((t*6,seed+5,0))),1+.30*noise.noise(V((t*8,seed,3)))),n)
    return o
def beam(a,b,r0,r1,col,strength=.25,name='beam'):
    """A soft shaft of light"""
    a,b=V(a),V(b); q=(b-a).to_track_quat('Z','Y'); L_=(b-a).length; v=[];f=[];s=40;m=16; uv=[]
    for i in range(m+1):
        t=i/m; r=r0+(r1-r0)*t
        for j in range(s): th=2*math.pi*j/s; v.append(a+q@V((math.cos(th)*r,math.sin(th)*r,L_*t))); uv.append((j/s,t))
    f=[(i*s+j,i*s+(j+1)%s,(i+1)*s+(j+1)%s,(i+1)*s+j) for i in range(m) for j in range(s)]; key=('beam',col,strength); mt=_m.get(key)
    if not mt:
        mt=bpy.data.materials.new('beam'); mt.use_nodes=True; t=mt.node_tree; t.nodes.clear(); L=t.links.new; o=N(t,'OutputMaterial'); e=N(t,'Emission'); e.inputs[0].default_value=rgb(col); tr=N(t,'BsdfTransparent'); ad=N(t,'AddShader'); L(e.outputs[0],ad.inputs[0]); L(tr.outputs[0],ad.inputs[1]); L(ad.outputs[0],o.inputs[0]); lw=N(t,'LayerWeight'); lw.inputs[0].default_value=.5; iv=N(t,'Math',_operation='SUBTRACT'); iv.inputs[0].default_value=1; L(lw.outputs['Facing'],iv.inputs[1]); p=N(t,'Math',_operation='POWER'); L(iv.outputs[0],p.inputs[0]); p.inputs[1].default_value=2.2; uvn=N(t,'UVMap'); sx=N(t,'SeparateXYZ'); L(uvn.outputs[0],sx.inputs[0]); fd=N(t,'ValToRGB'); fd.color_ramp.elements[0].color=(.8,.8,.8,1); fd.color_ramp.elements[1].color=(0,0,0,1); L(sx.outputs[1],fd.inputs[0]); q1=N(t,'Math',_operation='MULTIPLY'); L(p.outputs[0],q1.inputs[0]); L(fd.outputs[0],q1.inputs[1]); q2=N(t,'Math',_operation='MULTIPLY',_name='gain'); L(q1.outputs[0],q2.inputs[0]); q2.inputs[1].default_value=strength; L(q2.outputs[0],e.inputs[1]); mt.surface_render_method='BLENDED'; mt.use_backface_culling=True; _m[key]=mt
    o=mesh(name,v,f,mt,uv=uv); o.visible_shadow=False; return o
def motes(n,area,size=.006,col='#ffe9b0',emit=6,frames=200,speed=.05,seed=3,down=0,name='mote'):
    """Dust, sparks, snow or falling leaves, drifting"""
    r=random.Random(seed); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); s=bpy.context.object; s.data.materials.append(flat(col,.5,emit=emit)); s.name=name; mdl=s; pts=[(r.uniform(area[0],area[1]),r.uniform(area[2],area[3]),r.uniform(area[4],area[5]),size*r.uniform(.4,1.3),0) for _ in range(n)]; gs=[]
    for g in range(4):
        q=mdl if g==0 else mdl.copy(); 
        if g: link(q)
        o=scatter(q,pts[g::4],name); gs.append(o); vary(o,'location',lambda t,g=g:(speed*t*math.sin(g*2.1)+.12*math.sin(t*.35+g*1.7),speed*t*math.cos(g*1.7)+.1*math.sin(t*.28+g),(-down*t if down else .06*math.sin(t*.4+g*2))),frames)
    return gs
# ------------------------------------------------------------------ buildings
def house(x,y,w=4,d=4,h=2.8,turn=0,lit=0,door=True,seed=0,awning=None,roof='flat',tint='#f0d2a4',win=1):
    """A mud-brick house with rounded edges, beams, a doorway and small windows that can glow; its front looks toward -y"""
    r=random.Random(seed); g=bpy.data.objects.new('house',None); link(g); g.location=(x,y,0); g.rotation_euler=(0,0,turn); wall=MUD(tint); parts=[]; o=box(w,d,h,(0,0,h/2),wall,bev=.10,wob=.05,seg=4); parts.append(o); dark=flat('#120b07',1); glow=flat('#ffb45a',.8,emit=lit*5) if lit else dark
    cut=[]
    def hole(cx,cz,cw,ch,mat):
        parts.append(box(cw+.16,.10,ch+.14,(cx,-d/2-.02,cz),MUD('#e2c08e'),bev=.04)); parts.append(box(cw,.14,ch,(cx,-d/2-.025,cz),mat,bev=.03)); parts.append(box(cw+.34,.16,.11,(cx,-d/2-.05,cz+ch/2+.09),BEAM(),bev=.03))
    dx=r.uniform(-.2,.2)*w if door is True else (door or 0)
    if door is not False: hole(dx,.98,.98,1.96,glow if lit else dark); parts.append(box(.5,.07,1.86,(dx-.62,-d/2-.22,.96),WOOD(.9,'#9a6b43'),rot=(0,0,-1.0),bev=.015)) if r.random()<.7 else None
    for i in range(win):
        wx=dx+(w*.34 if dx<0 else -w*.34)+(i*.0); hole(wx,h*.62,.46,.52,glow)
        for k in(-1,0,1): parts.append(pole((wx+k*.13,-d/2-.11,h*.62-.26),(wx+k*.13,-d/2-.11,h*.62+.26),.018,BEAM('#7a5636')))
    parts.append(box(w+.12,d+.12,.30,(0,0,h+.05),MUD('#e6c592'),bev=.09,wob=.04)); parts.append(box(w-.35,d-.35,.12,(0,0,h+.16),MUD('#c9a670'),bev=.02))
    for i in range(int(w/.62)): bx=-w/2+.35+i*.62; parts.append(pole((bx,-d/2-.28,h-.28),(bx,-d/2+.2,h-.28),.055,BEAM('#a27a50')))
    if awning:
        zc=2.35; v=[];uv=[];n=14
        for i in range(n+1):
            for j in range(9): u=i/n; q=j/8; v.append((dx-1.2+2.4*u,-d/2-.05-1.5*q,zc-.45*q-.14*math.sin(math.pi*q)*(1)-.05*math.sin(u*9+q*4))); uv.append((u,q))
        a=mesh('awn',v,[(i*9+j,(i+1)*9+j,(i+1)*9+j+1,i*9+j+1) for i in range(n) for j in range(8)],Pp.cloth_mat('awning',*awning,scale=2)); a.data.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(v,np.float32).ravel()); s=a.modifiers.new('s','SOLIDIFY'); s.thickness=.015; parts.append(a); parts+=[pole((dx+m*1.2,-d/2-1.55,0),(dx+m*1.2,-d/2-1.55,1.95),.035,BEAM()) for m in(-1,1)]
    for p in parts:
        if p: p.parent=g
    if lit: q=lamp('POINT',(dx,-d/2-.55,1.2),lit*26,'#ffa04a',.25); q.parent=g; q.data.use_shadow=False
    return g
def jar(loc,s=1,tint='#c9764a',tex=True): return lathe([(.0,0),(.10,0),(.13,.02),(.20,.16),(.225,.28),(.20,.40),(.12,.50),(.085,.54),(.10,.60),(.112,.61),(.10,.60),(.075,.54),(.06,.45)],pbr('clay_plaster',.8,tint,mix=(tint,.5)),loc,scale=s,name='jar')
def lantern(loc,s=1,n=None,energy=30,hang=0,seed=0):
    """A little clay oil lamp, or one that hangs"""
    x,y,z=loc; o=lathe([(0,0),(.05,0),(.085,.02),(.095,.045),(.07,.07),(.03,.078),(.0,.078)],pbr('clay_plaster',.5,'#c07a4a',mix=('#a8643a',.4)),loc,scale=s,name='oil'); f=flame((x+.085*s,y,z+.06*s),.9*s,n,seed); pole((x+.05*s,y,z+.04*s),(x+.095*s,y,z+.06*s),.016*s,pbr('clay_plaster',.5,'#c07a4a',mix=('#a8643a',.4))); l=lamp('POINT',(x+.09*s,y,z+.20*s),energy,'#ff9a45',.06)
    if n: flicker(l,n,energy,seed=seed)
    return l
def palm(x,y,h=6,seed=0,z=0,s=1):
    r=random.Random(seed); lean=V((r.uniform(-.6,.6),r.uniform(-.5,.5),0)); n=18; vs=[];fs=[]; tr=pbr('palm_tree_bark',.8,'#d2b48c')
    for i in range(n+1):
        t=i/n; c=V((x,y,z))+lean*t*t+V((0,0,h*t)); rr=(.17-.06*t+.05*max(0,.12-t)*8)*s*(1.09 if i%2 else 1)
        for j in range(12): a=2*math.pi*j/12; vs.append(c+V((math.cos(a)*rr,math.sin(a)*rr,0)))
    mesh('trunk',vs,[(i*12+j,i*12+(j+1)%12,(i+1)*12+(j+1)%12,(i+1)*12+j) for i in range(n) for j in range(12)],tr); top=V((x,y,z+h))+lean; v=[];f=[];c=[]
    for i in range(20):
        a=2.399*i; up=.9-1.3*(i/20); L_=r.uniform(1.9,2.5)*s; d=V((math.cos(a),math.sin(a),0)); sd=V((-math.sin(a),math.cos(a),0)); prev=None
        for k in range(26):
            t=k/25; p=top+d*L_*t*(1-.15*t)+V((0,0,up*L_*t*.8-1.25*L_*t*t)); w=.42*s*math.sin(math.pi*min(1,.12+t*.86))**.7
            for m in(-1,1): b=len(v); q=p+sd*m*w+d*.16*s+V((0,0,-.35*w)); v+=[p,p+d*.10*s,q+d*.05*s,q]; f.append((b,b+1,b+2,b+3)); g=np.array(rgb('#5f7f34'))*(.6+.6*r.random())*(1-.3*t); c+=[g,g,g*1.35,g*1.35]
    o=mesh('fronds',v,f,vcol('palmleaf',.5)); ca=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); q=np.array(c,np.float32); q[:,3]=1; ca.data.foreach_set('color',q.ravel()); return o
def tree(x,y,h=3.4,seed=0,z=0,leaf=('#6f8450','#a3b07a'),fruit=None,wide=1.25,dens=1):
    """An olive tree: a twisting trunk and thousands of small leaves"""
    r=random.Random(seed); bark=pbr('bark_brown_02',.9,'#c8b094'); tips=[]
    def limb(p,d,L_,rad,lv):
        q=p+d*L_; pole(p,q,rad,bark,rad*.68,10 if lv<2 else 6,bend=.06*L_)
        if lv>=3 or rad<.02: tips.append(q); return
        for i in range(3 if lv else 4): a=r.random()*6.28; e=V((math.cos(a),math.sin(a),r.uniform(.1,.9)))*(.85 if lv else .75); limb(p+d*L_*r.uniform(.75,1),(d*.55+e).normalized(),L_*r.uniform(.6,.8),rad*.62,lv+1); 
        if lv>=1: tips.append(q)
    b0=V((x,y,z-.1)); limb(b0,V((r.uniform(-.2,.2),r.uniform(-.2,.2),1)).normalized(),h*.36,.05*h,0); v=[];f=[];c=[]; A,B_=[np.array(rgb(q)) for q in leaf]
    for t in tips:
        cl=r.random()
        for i in range(int(190*dens)):
            o=V((r.gauss(0,1),r.gauss(0,1),r.gauss(0,.75)))*h*.085*wide; p=t+o; a=r.random()*6.28; d=V((math.cos(a),math.sin(a),r.uniform(-.6,.5))).normalized(); s=d.cross(V((r.gauss(0,1),r.gauss(0,1),1))).normalized(); L_=h*.04*r.uniform(.7,1.3); b=len(v); v+=[p,p+d*L_*.5+s*L_*.22,p+d*L_,p+d*L_*.5-s*L_*.22]; f.append((b,b+1,b+2,b+3)); k=A+(B_-A)*(r.random()*.7+.3*cl); k=k*(.62+.5*max(0,min(1,.5+o.z/(h*.12)))); c+=[k]*4
    o=mesh('leaves',v,f,vcol('leaf',.5)); ca=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); q=np.array(c,np.float32); q[:,3]=1; ca.data.foreach_set('color',q.ravel())
    if fruit:
        for t in tips[::2]:
            for k in range(2): bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=h*.017,location=t+V((r.gauss(0,.05),r.gauss(0,.05),-.05))*h); s=bpy.context.object; s.data.materials.append(flat(fruit,.3,coat=.4)); bpy.ops.object.shade_smooth()
    return o
def cuts(*segs):
    """Joins camera moves with a clean cut between them; each is (start, end, [(where, looking at, lens), ...])"""
    out=[]
    for a,b,k in segs:
        for i,q in enumerate(k): out.append((a+(b-a-.042)*i/max(1,len(k)-1),)+tuple(q))
        if len(k)==1: out.append((b-.042,)+tuple(k[0]))
    return out
def camera(keys,n,lens=40,fstop=2.8,shake=.012,seed=2,dof=True,focus=None):
    """keys: (seconds, where, looking at[, lens])"""
    c=bpy.data.cameras.new('cam'); o=link(bpy.data.objects.new('cam',c)); C.scene.camera=o; tp,tl,te=R.Track(tuple(map(float,keys[0][1]))),R.Track(tuple(map(float,keys[0][2]))),R.Track(float(keys[0][3] if len(keys[0])>3 else lens))
    for k in keys: tp.key(k[0],tuple(map(float,k[1]))); tl.key(k[0],tuple(map(float,k[2]))); te.key(k[0],float(k[3] if len(k)>3 else te.k[-1][1]))
    P=[];Q=[];F=[];E=[]; last=None
    for i in range(n):
        t=i/24; p=V(tp.at(t))+V((noise.noise(V((t*.45,seed,0))),noise.noise(V((t*.45,seed,5))),noise.noise(V((t*.45,seed,9)))))*shake; l=V(tl.at(t))+V((noise.noise(V((t*.4,seed+3,0))),0,noise.noise(V((t*.4,seed+3,5)))))*shake*.6; q=(l-p).to_track_quat('-Z','Y')
        if last and last.dot(q)<0: q=-q
        last=q; P.append(tuple(p)); Q.append(tuple(q)); fo=focus(t) if callable(focus) else focus; F.append(((V(fo) if fo is not None else l)-p).length); E.append(te.at(t))
    o.rotation_mode='QUATERNION'; R.bake(o,'location',np.array(P,np.float32)); R.bake(o,'rotation_quaternion',np.array(Q,np.float32)); R.bake(c,'lens',np.array(E,np.float32)); c.dof.use_dof=dof; c.dof.aperture_fstop=fstop; R.bake(c,'dof.focus_distance',np.array(F,np.float32)); c.clip_end=2000; c.clip_start=.05; o['p0']=P[0]; return o
def linear(keys):                                    # a camera move that never stops looks calmer: gives a straight glide
    return keys

def wings(p,open_=lambda t:0,size=1,glow=.6):
    """Two wings of long feathers on someone's back. open_(t): 0 at rest, 1 raised"""
    out=[]
    for m in(1,-1):
        v=[];f=[];c=[]; r=random.Random(4); W0=np.array(rgb('#fffaf0')); G0=np.array(rgb('#f0cf8a'))
        arm=[V((0,0,0)),V((.26,.10,.34)),V((.62,.13,.52)),V((1.0,.12,.40)),V((1.28,.10,.12))]
        def on(t): q=t*(len(arm)-1); i=min(len(arm)-2,int(q)); u=q-i; return arm[i].lerp(arm[i+1],u)
        for layer,(cnt,L0,L1,wd,back) in enumerate(((22,.50,1.15,.085,.0),(24,.34,.62,.075,-.022),(26,.20,.34,.06,-.042),(24,.10,.18,.05,-.055))):
            for i in range(cnt):
                t=(i+.5)/cnt; p0=on(t); ln=(L0+(L1-L0)*math.sin(math.pi*min(1,.18+t*.72))**1.2)*r.uniform(.95,1.05); a=math.radians(-96+74*t**1.5); d=V((math.cos(a),.03,math.sin(a))); s_=V((-d.z,0,d.x)); b=len(v); nn=9
                for j in range(nn):
                    q=j/(nn-1); w=wd*(.35+.65*math.sin(math.pi*min(1,.10+q*.78))**.6)*(1 if q<.86 else math.sqrt(max(0,1-((q-.86)/.14)**2))+.02); cur=V((0,.05*math.sin(q*2.4),0))-s_*0+d.cross(V((0,1,0)))*(-.10*ln*q*q); base=p0+d*ln*q+cur+V((0,back-.004*(i%2),0))
                    for k,yy in((-1,.010),(-.12,-.004),(.12,-.004),(1,.010)): v.append(base+s_*w*.5*k+V((0,yy,0))); g=W0*(1-.35*layer/3)+G0*(.35*layer/3); g=g*(.80+.2*q)*(.86 if abs(k)<.2 else 1); c.append(g)
                for j in range(nn-1):
                    for k in range(3): f.append((b+j*4+k,b+j*4+k+1,b+(j+1)*4+k+1,b+(j+1)*4+k))
        mt=vcol('feather',.5,emit=glow); o=mesh('wing',[(x.x*m*size,x.y*size,x.z*size) for x in v],f if m>0 else [q[::-1] for q in f],mt); ca=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); q=np.array(c,np.float32); q[:,3]=1; ca.data.foreach_set('color',q.ravel()); o.modifiers.new('s','SOLIDIFY').thickness=.003
        p.give(o,'chest',loc=(m*.05,.13,p.H['spine01'].z+.05),fn=lambda t,m=m:Matrix.Rotation(-m*(.62-.75*open_(t)-.05*math.sin(t*1.6+p.seed)),3,'Z')@Matrix.Rotation(-m*(.10+.50*open_(t)+.05*math.sin(t*1.6+p.seed+.6)-.25),3,'Y')); out.append(o)
    return out
def baby(loc,size=.52,head=90,tilt=74,roll=-35):
    """The sleeping baby, lying with its head toward -x (head=90), a little raised, and turned to the camera"""
    r,_=R.bring('baby'); r.rotation_mode='XYZ'; r.scale=(size/r['size'],)*3; r.location=loc; r.rotation_euler=(Matrix.Rotation(math.radians(head),3,'Z')@Matrix.Rotation(math.radians(-tilt),3,'X')@Matrix.Rotation(math.radians(roll),3,'Z')).to_euler(); r['sz']=size/r['size']; return r
def star(d,dist=300,size=9,col='#fff1c4',gain=60):
    """The bright star: a point of light with four long rays"""
    p=V(d).normalized()*dist; g=bpy.data.objects.new('star',None); link(g); g.location=p; g.rotation_euler=(-p).to_track_quat('Z','Y').to_euler(); m=flat(col,.5,emit=gain); bpy.ops.mesh.primitive_uv_sphere_add(radius=size*.10); o=bpy.context.object; o.data.materials.append(m); o.parent=g; o.visible_shadow=False
    for a,l,w in((0,1.0,.05),(math.pi/2,.55,.045),(math.pi/4,.26,.03),(-math.pi/4,.26,.03)):
        c,s=math.sin(a),math.cos(a); v=[(c*l*size*1.6,s*l*size*1.6,0),(s*w*size,-c*w*size,0),(-c*l*size*1.6,-s*l*size*1.6,0),(-s*w*size,c*w*size,0)]; q=mesh('ray',v,[(0,1,2,3)],flat(col,.5,emit=gain*.35),False); q.parent=g; q.visible_shadow=False
    return g
def fire(loc,n,s=1,energy=140,seed=1):
    x,y,z=loc; r=random.Random(seed)
    for i in range(6): a=i*1.05; pole((x+math.cos(a)*.34*s,y+math.sin(a)*.34*s,z+.02),(x+math.cos(a+3)*.06*s,y+math.sin(a+3)*.06*s,z+.24*s),.045*s,BEAM('#6a4a34'),.035*s)
    for i in range(12): a=i*.524; prop('stone_01',(x+math.cos(a)*.50*s,y+math.sin(a)*.50*s,z-.03),r.uniform(.6,1.0)*s,a)
    for i in range(7): a=i*2.4; flame((x+math.cos(a)*.10*s*(i>0),y+math.sin(a)*.10*s*(i>0),z+.10*s),(4.4 if i==0 else 2.8)*s,n,seed+i)
    l=lamp('POINT',(x,y,z+.55*s),energy,'#ff9040',.22); flicker(l,n,energy,.25,seed); motes(26,(x-.3,x+.3,y-.3,y+.3,z+.3,z+2.2),.005,'#ff9a40',25,n,.1,down=-.0); return l
def manger(loc,turn=0,hay=True):
    x,y,z=loc; g=bpy.data.objects.new('manger',None); link(g); g.location=loc; g.rotation_euler=(0,0,turn); w=WOOD(.7,'#a87a4e'); P=[]
    for m in(-1,1):
        for k in range(3): t=k/2; P.append(box(1.05,.03,.14,(0,m*(.16+.13*t),.46+.135*k),w,rot=(m*-.72,0,0),bev=.008))
        P.append(pole((m*.42,-.30,0),(m*.42,.24,.86),.028,BEAM('#8a6240'))); P.append(pole((m*.42,.30,0),(m*.42,-.24,.86),.028,BEAM('#8a6240'))); P.append(box(.03,.46,.30,(m*.50,0,.58),w,bev=.01))
    if hay: P.append(straw(1500,(-.48,.48,-.25,.25),.58,3,.20,mound=lambda a,b:.12-.10*(a*a*4)*0+.9*b*b)); P.append(straw(260,(-.56,.56,-.34,.34),.70,4,.24)); P.append(box(.98,.36,.12,(0,0,.60),flat('#b98a3a',1),bev=.05))
    for p in P: p.parent=g
    return g
def haystack(loc,r=1,h=.8,seed=1):
    n=int(2600*r*r); f=lambda x,y:h*max(0,1-((x-loc[0])**2+(y-loc[1])**2)/(r*r))**.6; bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=loc); o=bpy.context.object; o.scale=(r*.93,r*.93,h*.95); o.data.materials.append(flat('#b98d42',1)); return straw(n,(loc[0]-r,loc[0]+r,loc[1]-r,loc[1]+r),loc[2],seed,.26,mound=f)
def blanket(p,w,l,cols,z,y=0,drop=.42,stripes=8):
    """A cloth over an animal's back, moving with its hips"""
    v=[];n=20;m=14
    for i in range(n+1):
        a=(i/n-.5)*2
        for j in range(m+1): q=abs(a); x=a*w*(1 if q<.6 else 1); zz=z-(max(0,q-.35)/.65)**1.5*drop; xx=math.copysign(min(q*1.6,1)*w*(.92+.08*q),a); v.append((xx,y+(j/m-.5)*l,zz+.006*math.sin(j*2+i)))
    o=mesh('rug',v,[(i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j) for i in range(n) for j in range(m)],Pp.cloth_mat('rug',*cols,scale=3,stripes=stripes)); o.data.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(v,np.float32).ravel()); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.02; s.offset=1; o.parent=p.rig; o.vertex_groups.new(name='hips').add(range(len(v)),1,'REPLACE'); a=o.modifiers.new('a','ARMATURE'); a.object=p.rig; return o

# ---------------------------------------------------------------- water, weather and wings
def water(col='#1d5a78',deep='#0b2b45',rough=.10,name='water'):
    m=flat(col,rough,name=name+col); t=m.node_tree; p=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED'][0]; lw=N(t,'LayerWeight'); lw.inputs[0].default_value=.35; mx=N(t,'Mix',_data_type='RGBA'); mx.inputs[6].default_value=rgb(deep); mx.inputs[7].default_value=rgb(col); t.links.new(lw.outputs['Facing'],mx.inputs[0]); t.links.new(mx.outputs[2],p.inputs['Base Color']); return m
def sea(n,wave=1.0,wind=12,chop=1.0,level=0,size=60,rep=5,col='#2a7390',deep='#0c3350',res=11,speed=1.0,seed=0,mat=None,y0=None):
    """Real rolling water"""
    bpy.ops.mesh.primitive_plane_add(size=1); o=bpy.context.object; o.name='sea'; m=o.modifiers.new('o','OCEAN'); m.geometry_mode='GENERATE'; m.repeat_x=m.repeat_y=rep; m.spatial_size=size; m.resolution=res; m.viewport_resolution=res; m.wave_scale=wave; m.wind_velocity=wind; m.choppiness=chop; m.random_seed=seed; m.wave_alignment=.2; m.wave_scale_min=.02; m.size=1
    o.location=(-size*rep/2,(-size*rep/2+size*.8) if y0 is None else y0,level); o.data.materials.append(mat or water(col,deep)); vary(o,'modifiers["o"].time',lambda t:2+t*speed,n); [setattr(p,'use_smooth',True) for p in o.data.polygons]; return o
def rain(n,area,height=9,count=2600,speed=15,slant=.10,seed=4,start=0,col='#cfe0f5',ln=.42,w=.0035):
    r=random.Random(seed); v=[];f=[]
    for i in range(count):
        x=r.uniform(area[0],area[1]); y=r.uniform(area[2],area[3]); z=r.uniform(0,height); l=ln*r.uniform(.6,1.3)
        for k in(0,1): b=len(v); zz=z+k*height; v+=[(x-w+slant*zz,y,zz),(x+w+slant*zz,y,zz),(x+slant*(zz+l),y,zz+l)]; f.append((b,b+1,b+2))
    o=mesh('rain',v,f,flat(col,.3,emit=.55,alpha=.5),False); o.visible_shadow=False
    def z(t): return -((speed*t)%height)
    L=np.array([(slant*z(i/24),0,z(i/24)+(60 if i/24<start else 0)) for i in range(n)],np.float32); R.bake(o,'location',L); return o
def fade(m,fn,n):                                    # a value inside a material that changes with time
    q=m.node_tree.nodes['fade']; R.bake(m.node_tree,'nodes["fade"].outputs[0].default_value',np.array([fn(i/24) for i in range(n)],np.float32))
def rainbow(n,loc,r=60,w=9,show=lambda t:.5,turn=0):
    cols=['#e8463c','#f08a34','#f6d84a','#62c05a','#4a9ae0','#5a5ad0','#9a58c8']; seg=120; k=28; v=[];f=[];c=[]
    for i in range(seg+1):
        a=math.pi*i/seg
        for j in range(k+1):
            q=j/k; R_=r+w*(q-.5); v.append((math.cos(a)*R_,0,math.sin(a)*R_)); u=(1-q)*(len(cols)-1); a0=int(min(len(cols)-2,u)); u-=a0; x=[p+(s-p)*u for p,s in zip(rgb(cols[a0]),rgb(cols[a0+1]))]; c.append(x[:3]+[math.sin(math.pi*q)**.7])
    f=[(i*(k+1)+j,(i+1)*(k+1)+j,(i+1)*(k+1)+j+1,i*(k+1)+j+1) for i in range(seg) for j in range(k)]
    m=bpy.data.materials.new('beam.rainbow'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); L=t.links.new; at=N(t,'Attribute'); at.attribute_name='col'; e=N(t,'Emission'); L(at.outputs['Color'],e.inputs[0]); e.inputs[1].default_value=1.5; tr=N(t,'BsdfTransparent'); mx=N(t,'MixShader'); va=N(t,'Value'); va.name='fade'; mu=N(t,'Math'); mu.operation='MULTIPLY'; L(at.outputs['Alpha'],mu.inputs[0]); L(va.outputs[0],mu.inputs[1]); L(mu.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); o_=N(t,'OutputMaterial'); L(mx.outputs[0],o_.inputs[0]); m.surface_render_method='BLENDED'
    o=mesh('rainbow',v,f,m,False); ca=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.array(c,np.float32).ravel()); o.location=loc; o.rotation_euler=(0,0,turn); o.visible_shadow=False; fade(m,show,n); return o
def bird(n,path,size=.3,col=('#ffffff','#e6e2da'),flap=3.2,seed=0,beak='#e0a050',sprig=False,glide=0,face=None):
    """path(t) gives where it is; it faces the way it flies"""
    g=bpy.data.objects.new('bird',None); link(g); W=flat(col[0],.7); W2=flat(col[1],.7); pr=[(0,-.50),(.05,-.44),(.10,-.30),(.155,-.08),(.165,.10),(.13,.26),(.095,.34),(.10,.42),(.085,.50),(.045,.56),(0,.575)]
    b=lathe(pr,W,seg=20,name='birdbody'); b.rotation_euler=(math.pi/2,0,0); parts=[b]; k=lathe([(0,.10),(.012,.07),(.024,.0),(0,-.01)],flat(beak,.5),seg=10,name='beak'); k.rotation_euler=(math.pi/2,0,0); k.location=(0,-.57,-.005); parts.append(k)
    for m in(-1,1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.014,location=(m*.072,-.485,.035)); e=bpy.context.object; e.data.materials.append(flat('#0a0806',.1)); parts.append(e)
    def feathers(lst,mat):
        v=[];f=[]
        for (x,y,z),(dx,dy),ln,wd in lst:
            d=V((dx,dy,0)).normalized(); s=V((-d.y,d.x,0)); q0=len(v)
            for j in range(7): u=j/6; w=wd*(.45+.55*math.sin(math.pi*min(1,.2+u*.6)))*(1-u**6*.9); p=V((x,y,z))+d*ln*u; v+=[tuple(p-s*w),tuple(p+V((0,0,.012*(1-u)))),tuple(p+s*w)]
            for j in range(6):
                for a in(0,1): f.append((q0+j*3+a,q0+j*3+a+1,q0+j*3+a+4,q0+j*3+a+3))
        o=mesh('feathers',v,f,mat); o.modifiers.new('s','SOLIDIFY').thickness=.006; return o
    tail=feathers([((0,.42,.0),(math.sin(a),math.cos(a)),.36,.045) for a in np.linspace(-.42,.42,7)],W2); parts.append(tail)
    for p in parts: p.parent=g
    A=[];rs=random.Random(seed); ph=rs.random()*6
    for m in(-1,1):
        L1=[((m*(.05+.036*i),.13+.0*i,-.004*(i%2)),(m*(.10+.030*i),1.0),.30+.006*i,.036) for i in range(13)]; L2=[((m*(.05+.05*i),-.02,.012),(m*.12,1),.20,.034) for i in range(9)]; inn=feathers(L1+L2,W); T=[((m*(.02+.022*i),.10-.004*i,0),(m*(.30+.16*i),1.0-.075*i),.34+.018*i-.0012*i*i,.034) for i in range(12)]; out=feathers(T,W2); arm=mesh('arm',[(m*a,y,z) for a,y,z in((.02,-.08,.0),(.50,-.03,.0),(.50,.16,.0),(.02,.20,.0),(.02,.05,.045),(.50,.05,.022))],[(0,1,5,4),(4,5,2,3),(0,3,2,1)],W); hand=mesh('hand',[(0,-.03,0),(m*.30,.05,0),(m*.28,.11,0),(0,.16,0),(0,.05,.02)],[(0,1,4),(1,2,4),(2,3,4),(0,3,2,1)],W)
        a=bpy.data.objects.new('w',None); link(a); a.parent=g; a.location=(m*.07,-.12,.07); h=bpy.data.objects.new('w2',None); link(h); h.parent=a; h.location=(m*.50,0,0); inn.parent=arm.parent=a; out.parent=hand.parent=h; A.append((m,a,h))
    P=[V(path(i/24)) for i in range(n+2)]; rot=np.empty((n,3)); prev=0
    fl=[]
    for i in range(n):
        d=P[i+1]-P[i]; sp=d.length*24
        if face is not None and sp<.35*size/.3: hd=face
        elif sp>.02: hd=math.atan2(d.x,-d.y)
        else: hd=prev
        while hd-prev>math.pi: hd-=2*math.pi
        while hd-prev<-math.pi: hd+=2*math.pi
        hd=prev+(hd-prev)*(.25 if i else 1); prev=hd; sit=max(0,1-sp/(.8*size/.3)); rot[i]=(-max(-.7,min(.7,math.atan2(d.z,math.hypot(d.x,d.y)+1e-4)))*.6*(1-sit)-.62*sit,0,hd); fl.append(min(1,sp/(1.2*size/.3)))
    for q in(rot[:,0],): q[:]=np.convolve(np.pad(q,6,'edge'),np.ones(13)/13,'valid')
    fl=list(np.convolve(np.pad(fl,4,'edge'),np.ones(9)/9,'valid'))
    R.bake(g,'location',np.array([tuple(p) for p in P[:n]],np.float32)); R.bake(g,'rotation_euler',rot.astype(np.float32)); g.scale=(size,)*3
    for m,a,h in A:
        aa=np.zeros((n,3),np.float32); hh=np.zeros((n,3),np.float32)
        for i in range(n):
            t=i/24; q=ph+t*flap*2*math.pi; amp=.75*(1 if not glide else max(0,math.sin(t*1.1+ph))**.5); f=fl[i]; up=(.15+amp*math.sin(q))*f; up2=(.05+amp*.8*math.sin(q-1.1))*f; fold=1-f; aa[i]=(0,-m*(up-.25*fold),-m*.10*f+m*1.30*fold); hh[i]=(0,-m*up2,m*.12*fold)
        R.bake(a,'rotation_euler',aa); R.bake(h,'rotation_euler',hh)
    if sprig:
        s=pole((0,-.66,-.01),(.16,-.70,-.05),.006,flat('#5a6a34',.8)); s.parent=g; s2=pole((0,-.66,-.01),(-.13,-.68,.0),.006,flat('#5a6a34',.8)); s2.parent=g
        for i in range(9): x=-.13+.035*i; o=mesh('leaf',[(x,-.69,-.02),(x+.03,-.75,.01),(x+.05,-.84,-.02),(x+.0,-.76,.0)],[(0,1,2,3)],flat('#7fae4a',.6)); o.modifiers.new('s','SOLIDIFY').thickness=.006; o.parent=g
    return g

def sky_shift(ra,rb,fn,n,st=None):
    """The sky changes colour while we watch: fn(t) goes from 0 (ra) to 1 (rb)"""
    t=C.scene.world.node_tree; cr=[q for q in t.nodes if q.type=='VALTORGB'][0]
    for i,(a,b) in enumerate(zip(ra,rb)): A=np.array(rgb(a[1])); B_=np.array(rgb(b[1])); R.bake(t,f'nodes["{cr.name}"].color_ramp.elements[{i}].color',np.array([A+(B_-A)*fn(k/24) for k in range(n)],np.float32))
    if st: R.bake(t,'nodes["Background"].inputs[1].default_value',np.array([st(k/24) for k in range(n)],np.float32))
def grow(o,t0,t1,n,axis=None):
    """Something springs up between two moments"""
    s=tuple(o.scale); f=lambda t:max(.001,min(1,(t-t0)/(t1-t0)))
    def e(t): x=f(t); return max(.001,1-(1-x)**3*math.cos(x*4.2))
    R.bake(o,'scale',np.array([[c*e(i/24) for c in s] for i in range(n)],np.float32)); return o
def fish(n,path,size=.3,col=('#f08a30','#fff0dc'),seed=0,stripe=True,tall=1.0,whale=False):
    g=bpy.data.objects.new('fish',None); link(g); m=bpy.data.materials.new('fish'); m.use_nodes=True; t=m.node_tree; L=t.links.new; p=t.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=.35; at=N(t,'Attribute'); at.attribute_name='col'; L(at.outputs['Color'],p.inputs['Base Color'])
    pr=[(0,-.5),(.05,-.485),(.10,-.44),(.155,-.32),(.185,-.15),(.18,.02),(.14,.2),(.08,.36),(.045,.45),(.05,.50),(0,.52)] if not whale else [(0,-.5),(.07,-.49),(.115,-.45),(.145,-.36),(.155,-.2),(.145,-.02),(.11,.16),(.065,.33),(.035,.44),(.03,.48),(0,.5)]
    P=[]; N_=26; sg=24; v=[];f=[];c=[]; ys=np.linspace(-.5,.52,N_); rr=np.interp(ys,[q[1] for q in pr],[q[0] for q in pr]); A,B_=np.array(rgb(col[0])),np.array(rgb(col[1]))
    for i,y in enumerate(ys):
        for j in range(sg):
            a=2*math.pi*j/sg; z=math.sin(a); x=math.cos(a); v.append((x*rr[i]*(.55 if not whale else .95),y,z*rr[i]*tall*(1 if not whale else (.9 if z>0 else 1.0)))); k=max(0,min(1,(-z*1.0+(.05 if whale else -.25))*3)); q=A*(1-k)+B_*k
            if stripe and not whale and any(abs(y-b)<.045 for b in(-.24,.06,.34)): q=np.array(rgb('#ffffff'))
            c.append(q)
    f=[(i*sg+j,i*sg+(j+1)%sg,(i+1)*sg+(j+1)%sg,(i+1)*sg+j) for i in range(N_-1) for j in range(sg)]
    def fin(pts,cc):
        b=len(v); [v.append(q) for q in pts]; c.extend([np.array(rgb(cc))]*len(pts)); f.append(tuple(range(b,b+len(pts))))
    if whale:
        for m_ in(-1,1): fin([(m_*.02,.46,0),(m_*.10,.50,.01),(m_*.22,.62,.02),(m_*.12,.585,.01),(m_*.0,.56,0)],col[0]); fin([(m_*.12,-.26,-.06),(m_*.24,-.16,-.10),(m_*.30,-.03,-.13),(m_*.20,-.09,-.10),(m_*.12,-.16,-.07)],col[0])
        fin([(0,.12,.10),(0,.20,.145),(0,.23,.09)],col[0])
    else:
        fin([(0,.44,.0),(0,.62,.17*tall),(0,.70,.20*tall),(0,.60,.0),(0,.70,-.20*tall),(0,.62,-.17*tall)],col[0]); fin([(0,-.22,.17*tall),(0,-.02,.30*tall),(0,.20,.24*tall),(0,.26,.10*tall)],col[0]); fin([(0,-.05,-.16*tall),(0,.10,-.27*tall),(0,.22,-.10*tall)],col[0]); [fin([(m_*.09,-.14,-.03),(m_*.20,.02,-.09),(m_*.10,.04,-.05)],col[0]) for m_ in(-1,1)]
    o=mesh('fish',v,f,m); ca=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); q=np.array(c,np.float32); q[:,3]=1; ca.data.foreach_set('color',q.ravel()); o.parent=g
    for m_ in(-1,1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.030 if not whale else .010,location=(m_*(.062 if not whale else .118),-.385,.035 if not whale else -.02)); e=bpy.context.object; e.data.materials.append(flat('#101010',.08)); e.parent=g
    co=np.array(v,np.float32); o.shape_key_add(name='Basis'); ph=random.Random(seed).random()*6
    for nm,fn in(('a',lambda y:np.clip((y+.15)/.8,0,1)**1.5*.20),('b',lambda y:np.sin((y+.5)*4.2)*.045)):
        k=o.shape_key_add(name=nm); k.slider_min=-1; w=co.copy(); w[:,2 if whale else 0]+=fn(co[:,1]); k.data.foreach_set('co',w.ravel()); sp=(.35 if whale else 2.2); R.bake(o.data.shape_keys,f'key_blocks["{nm}"].value',np.array([math.sin(i/24*sp*6.28+ph+(1.3 if nm=='b' else 0)) for i in range(n)],np.float32))
    P=[V(path(i/24)) for i in range(n+1)]; rot=[]; hd=None
    for i in range(n):
        d=P[i+1]-P[i]; h=math.atan2(d.x,-d.y); hd=h if hd is None else hd+((h-hd+math.pi)%(2*math.pi)-math.pi)*.3; rot.append((-math.atan2(d.z,math.hypot(d.x,d.y)+1e-5)*.7,0,hd))
    R.bake(g,'location',np.array([tuple(p) for p in P[:n]],np.float32)); R.bake(g,'rotation_euler',np.array(rot,np.float32)); g.scale=(size,)*3; return g
def coral(loc,s=1,col='#e8607a',seed=0,n=5):
    r=random.Random(seed); m=pbr('bark_brown_02',.5,col,mix=(col,.8))
    def br(p,d,l,rad,lv):
        q=p+d*l; pole(p,q,rad,m,rad*.8,8)
        if lv<3:
            for i in range(2+(lv==0)): br(q,(d+V((r.uniform(-.8,.8),r.uniform(-.8,.8),r.uniform(.0,.5)))).normalized(),l*.8,rad*.78,lv+1)
        else: bpy.ops.mesh.primitive_uv_sphere_add(radius=rad*1.25,location=q,segments=10,ring_count=6); bpy.context.object.data.materials.append(m)
    for i in range(n): br(V(loc)+V((r.uniform(-.1,.1),r.uniform(-.1,.1),-.05))*s,V((r.uniform(-.6,.6),r.uniform(-.6,.6),1)).normalized(),.22*s,.045*s,0)
