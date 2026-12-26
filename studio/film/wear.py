"""The Dress Up wardrobe: one woman and one man (the films' people), and clothes that are each drawn by themselves.
go.sh wear.py make w|m                       builds the model with everything it can wear -> kit/cast/d_w.blend
go.sh wear.py draw w|m <folder> [q] [id …]   draws items: 0 standing, 1 posing, w0-w7 the walk. q: quick, small, standing only
Then: python wearpack.py. The list of items here and WEAR in app/making.js must agree."""
import bpy,bmesh,sys,os,math,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, people as pe
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
C=bpy.context; K=pe.K; robe=pe.dress
MODEL=dict(
 w=dict(pe.W_,age=.46,head=1.10,eye=1.05,smile=.8,girth=.95,brow='eyebrow006',hair='long01',hairout=1,haircol='#3a2014',browcol='#1c0f09',race=dict(caucasian=.4,african=.45,asian=.15),seed=4),
 m=dict(pe.M_,age=.46,head=1.08,eye=.9,smile=.7,beard=0,locks=0,hair='short01',haircol='#17100c',browcol='#17100c',race=dict(caucasian=.4,african=.45,asian=.15),seed=5))
SKINS=[(.04,'#c98d6c','#f7d9bc'),(.3,'#b9795a','#f3cda8'),(.62,'#94603f','#f0c8a0'),(.92,'#6a412c','#f3cda8')]     # how much of each photograph, and two tones
# ------------------------------------------------------------------ cloth
H=lambda h:np.array(pe.rgb(h)[:3])
def pattern(k):
    """Prints made here, one metre of cloth or one repeat of it: colours, and how wide it is"""
    n=768; y,x=np.mgrid[0:n,0:n]/n; W=lambda m,a,b:np.where(m[...,None],a,b)
    if k=='ankara':
        x,y=x*2,y*2; cx,cy=np.floor(x),np.floor(y); u,v=x-cx-.5,y-cy-.5; r=np.hypot(u,v); a=np.arctan2(v,u); o=(cx+cy)%2>0; g=lambda p,q:W(o,H(q),H(p)); c=g('#123f8f','#e39a1c')
        for m,p,q in((r<.44+.035*np.cos(a*16),'#f6ead0','#f6ead0'),(r<.36,'#d2451e','#0f7f86'),(r<.25+.02*np.cos(a*8),'#f3b62a','#f6ead0'),(r<.13,'#123f8f','#123f8f')): c=W(m,g(p,q),c)
        return c,.27,'BOX'
    if k in('navy','redstripe'): return W(np.floor(y*8)%2>0,H('#f7f3ea'),H('#1d3768' if k=='navy' else '#c22f2f')),.34,'BOX'
    if k=='tartan':
        c=W((x*2)%1<.5,H('#8e1f27'),H('#5d1420')); c=W((y*2)%1<.5,c,c*.55); 
        for q in(x,y): c=W(np.abs((q*2)%1-.25)<.02,H('#e9c65a'),c); c=W(np.abs((q*2)%1-.75)<.03,H('#23402e'),c)
        return c,.22,'BOX'
    if k in('dots','spots'):
        r=np.minimum(np.hypot((x*2)%1-.5,(y*2)%1-.5),np.hypot((x*2+.5)%1-.5,(y*2+.5)%1-.5)); return W(r<.17,H('#fff8ee'),H('#c3262f' if k=='dots' else '#59358f')),.12 if k=='dots' else .09,'BOX'
    if k=='floral':
        c=np.broadcast_to(H('#f2bd2c'),(n,n,3)).copy(); rng=np.random.default_rng(5)
        for i in range(26):
            px,py=(i%5+.5*((i//5)%2))/5+rng.normal()*.02,(i//5)/5+rng.normal()*.02; u,v=(x-px+.5)%1-.5,(y-py+.5)%1-.5; r=np.hypot(u,v); a=np.arctan2(v,u)+rng.random()*3; R=.052+.02*rng.random(); c=W(r<R*(.7+.3*np.cos(a*5)),H(['#ffffff','#e8506a','#ffffff','#f0843a'][i%4]),c); c=W(r<R*.28,H('#7a3a10'),c)
        return c,.42,'BOX'
    u,v=x-.5,y-.5; r=np.hypot(u,v); a=np.arctan2(u,v)                     # one picture on the chest
    if k=='star': return W(r<.075*(1.0+.0*a)*np.cos(math.pi/5)*1.0/np.cos((a%(math.tau/5))-math.pi/5)*(.62+.38*np.abs(((a/(math.tau/5))%1)-.5)*2),H('#fff4d6'),H('#1f8f8a')),1,'FLAT'
    if k=='heart': q=u/.075; w=v/.075+.15; return W((q*q+w*w-1)**3-q*q*w**3<0,H('#fff1f3'),H('#d9567c')),1,'FLAT'
    raise KeyError(k)
PRINTS=('ankara','navy','redstripe','tartan','dots','spots','floral','star','heart')
def cloth(name,col,kind='cotton',rough=None,metal=0):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_fake_user=True; t,p=pe.nodes(m); L=t.links.new; at=t.nodes.new('ShaderNodeAttribute'); at.attribute_name='rest'
    if col in PRINTS:
        im=bpy.data.images.get(col)
        if not im:
            c,S,pr=pattern(col); n=len(c); im=bpy.data.images.new(col,n,n); q=np.where(c>.0031308,1.055*np.clip(c,1e-9,1)**(1/2.4)-.055,c*12.92); im.pixels.foreach_set(np.concatenate([q,np.ones((n,n,1))],2).astype(np.float32).ravel()); im.pack(); im['S']=S; im['pr']=pr
        mp=t.nodes.new('ShaderNodeMapping'); L(at.outputs['Vector'],mp.inputs[0]); i=t.nodes.new('ShaderNodeTexImage'); i.image=im
        if im['pr']=='BOX': u=t.nodes.new('ShaderNodeAttribute'); u.attribute_name='pat'; L(u.outputs['Vector'],mp.inputs[0]); mp.inputs['Scale'].default_value=(1/im['S'],)*3
        else: mp.inputs['Rotation'].default_value=(-math.pi/2,0,0); mp.inputs['Location'].default_value=(.5,.5-CHEST[0],0)
        L(mp.outputs[0],i.inputs[0]); L(i.outputs[0],p.inputs['Base Color'])
    else: p.inputs['Base Color'].default_value=pe.rgb(col)
    p.inputs['Roughness'].default_value=rough if rough is not None else .36 if kind=='satin' else .82; p.inputs['Metallic'].default_value=metal
    if kind in('cotton','satin'): p.inputs['Sheen Weight'].default_value=.2
    if kind in('cotton','knit'):
        n=t.nodes.new('ShaderNodeTexWave' if kind=='knit' else 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=38 if kind=='knit' else 9; L(at.outputs['Vector'],n.inputs[0]); b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.5 if kind=='knit' else .35; b.inputs['Distance'].default_value=.004 if kind=='knit' else .012; L(n.outputs[1 if kind=='knit' else 0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal'])
    return m
CHEST=[1.3]
def rest(o):
    if 'rest' in o.data.attributes: return
    a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); q=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',q); a.data.foreach_set('vector',q)
def bone(rig,o,to=None):
    if to: o.vertex_groups.new(name=to).add(range(len(o.data.vertices)),1,'REPLACE')
    o.parent=rig; m=o.modifiers.new('rig','ARMATURE'); m.object=rig; return o
def lay(o,cy=None):
    """Lays the print on the cloth before anything moves, so it bends with the cloth. cy: wrapped around a skirt"""
    me=o.data
    if 'pat' in me.attributes: return
    n=len(me.vertices); q=np.empty(n*3,np.float32); me.vertices.foreach_get('co',q); q=q.reshape(-1,3); a=me.attributes.new('pat','FLOAT_VECTOR','CORNER'); out=np.zeros((len(me.loops),3),np.float32)
    for p in me.polygons:
        v=list(p.vertices); c=q[v]; l=list(p.loop_indices)
        if cy is not None:
            h=np.arctan2(c[:,0],-(c[:,1]-cy)); h=np.where((h<0)&(h.max()-h.min()>3),h+math.tau,h); out[l,0]=h*.235; out[l,1]=c[:,2]
        else:
            nx,ny,nz=map(abs,p.normal); k=(0,2) if ny>.42 else (1,2) if nx>nz else (0,1); out[l,0]=c[:,k[0]]; out[l,1]=c[:,k[1]]
    a.data.foreach_set('vector',out.ravel())
def paint(o,m,cy=None): o.data.materials.clear(); o.data.materials.append(m); [setattr(f,'material_index',0) for f in o.data.polygons]; [setattr(f,'use_smooth',True) for f in o.data.polygons]; rest(o); lay(o,cy) if m.name[:2] in('c.','s.','wr') or m.name=='scarfm' else None; return o
def join(objs,name):
    pe.act(objs[0]); [o.select_set(True) for o in objs]; bpy.ops.object.join(); o=C.view_layer.objects.active; o.name=name; return o
# ------------------------------------------------------------------ the tailor
class Tailor:
    def __init__(s,who,P,body,rig):
        s.who,s.P,s.body,s.rig=who,P,body,rig; s.J=lambda n:np.array(rig.data.bones[n].head_local); s.co=np.empty(len(body.data.vertices)*3,np.float32); body.data.vertices.foreach_get('co',s.co); s.co=s.co.reshape(-1,3); gi=body.vertex_groups['body'].index; s.real=np.array([any(g.group==gi for g in v.groups) for v in body.data.vertices]); s.hip=s.J('root')[2]; s.wz=s.hip+.115*s.J('neck01')[2]; CHEST[0]=s.J('upperarm01.L')[2]-.17
        h=s.co[s.real&(s.co[:,2]>s.J('head')[2]+.05)]; s.top,s.hx,s.fy,s.by,s.eyeZ=h[:,2].max(),np.abs(h[:,0]).max(),h[:,1].min(),h[:,1].max(),s.J('eye.L')[2]; P['headdims']=(s.top,s.hx,s.fy,s.by,s.eyeZ); s.hy=(s.by-s.fy)/2; s.cy=(s.by+s.fy)/2+.004; s.suits={}
    def put(s,id,*objs,hide=None):
        """These things together are one item; hide: corners of the body that this item covers"""
        for o in objs: o['g']=id
        if hide is not None and len(hide): g=s.body.vertex_groups.new(name='cut.'+id); g.add([int(i) for i in hide],1,'REPLACE'); m=s.body.modifiers.new('cut.'+id,'MASK'); m.vertex_group=g.name; m.invert_vertex_group=True; m.show_viewport=False; m.show_render=False
    def suit(s,f,kind='Clothes'):
        """A ready-made suit: its upper and lower piece, and the corners of the body under each"""
        if f not in s.suits:
            had={g.name for g in s.body.vertex_groups}; hm={m.name for m in s.body.modifiers}; o=pe.HumanService.add_mhclo_asset(pe.glob.glob(pe.DATA+f'clothes/{f}/*.mhclo')[0],s.body,asset_type=kind,subdiv_levels=0,material_type='MAKESKIN'); new={g.index for g in s.body.vertex_groups if g.name not in had}; cov=[v.index for v in s.body.data.vertices if any(g.group in new for g in v.groups)]
            for m in [m for m in s.body.modifiers if m.name not in hm]: s.body.modifiers.remove(m)
            for m in o.data.materials: q=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; q.inputs['Metallic'].default_value=0; q.inputs['Roughness'].default_value=.78
            rest(o); s.suits[f]=(o,cov); o['raw']=1
        return s.suits[f]
    def piece(s,f,keep,name,side=None):
        o,cov=s.suit(f); n=o.copy(); n.data=o.data.copy(); n.name=name; C.collection.objects.link(n); n.parent=s.rig
        if 'raw' in n: del n['raw']
        b=bmesh.new(); b.from_mesh(n.data); b.verts.ensure_lookup_table(); k=np.full(len(b.verts),-1); zs=[]
        for v in b.verts:
            if k[v.index]>=0: continue
            q=[v]; k[v.index]=len(zs); z=[]
            while q:
                c=q.pop(); z.append(c.co.z)
                for e in c.link_edges:
                    w=e.other_vert(c)
                    if k[w.index]<0: k[w.index]=len(zs); q.append(w)
            zs.append((min(z)+max(z))/2)
        print('PIECE',f,name,[round(q,2) for q in zs][:14],flush=True)
        bmesh.ops.delete(b,geom=[v for v in b.verts if not (keep(zs[k[v.index]]) if side is None or len(zs)>1 and any(keep(q) for q in zs) else (v.co.z>s.hip-.02 or abs(v.co.x)>.27 if side=='up' else v.co.z<=s.hip+.10 and abs(v.co.x)<=.27))],context='VERTS'); b.to_mesh(n.data); b.free(); z=np.array([v.co.z for v in n.data.vertices]); lo,hi=z.min(),z.max(); return n,[i for i in cov if lo+.035<s.co[i,2]<hi-(.05 if side=='low' else .02) or (f.startswith('shoes') and s.co[i,2]<hi-.02)]
    def upper(s,f,id): return s.piece(f,lambda z:z>s.hip+.06,id,'up')
    def lower(s,f,id): return s.piece(f,lambda z:z<=s.hip+.06,id,'low')
    def cut(s,o,z,above=True):
        b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(0,0,z),plane_no=(0,0,1),clear_inner=above,clear_outer=not above); b.to_mesh(o.data); b.free()
    def tint(s,o,c):
        """A colour of its own; the photographed folds stay"""
        ms=[m.copy() for m in o.data.materials]; o.data.materials.clear(); [o.data.materials.append(m) for m in ms]
        for m in ms:
            t=m.node_tree; k=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED'][0].inputs['Base Color']; a=k.links[0].from_socket; g=t.nodes.new('ShaderNodeRGBToBW'); t.links.new(a,g.inputs[0]); r=t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.02; r.inputs[2].default_value=.22; r.inputs[3].default_value=.45; r.inputs[4].default_value=1.12; t.links.new(g.outputs[0],r.inputs[0]); x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[6].default_value=pe.rgb(c); t.links.new(r.outputs[0],x.inputs[7]); t.links.new(x.outputs[2],k)
        return o
    def smooth(s,o,n=1): q=o.modifiers.new('sub','SUBSURF'); q.levels=0; q.render_levels=n; return o
    # skirts and dresses
    def waist(s,z=None):
        c=s.co[s.real&(np.abs(s.co[:,2]-(z or s.wz))<.02)&(np.abs(s.co[:,0])<.26)]; return np.abs(c[:,0]).max()+.014,(c[:,1].max()-c[:,1].min())/2+.014,(c[:,1].max()+c[:,1].min())/2
    def skirt(s,id,mat,hem,flare,full=1,folds=13):
        wz=s.wz; rx,ry,cy=s.waist(); B=s.co[s.real&(np.abs(s.co[:,0])<.30)&(s.co[:,2]<wz+.02)]; R,N=72,360; th=np.linspace(0,math.tau,N,endpoint=False); V=[]; zs=np.linspace(wz+.01,hem,R); seed=s.P['seed']; ts=np.clip((wz-zs)/(wz-hem),0,1); kx,ky,cc=[],[],[]
        for z,t in zip(zs,ts):
            q=B[np.abs(B[:,2]-z)<.03]; f=(flare*1.5-1)*t**.85; ax,ay=rx*(1+f),ry*(1+f)
            if len(q) and t>.02: ax=max(ax,np.abs(q[:,0]).max()*1.05+.014); ay=max(ay,(q[:,1].max()-q[:,1].min())/2*1.08+.016); cc.append((q[:,1].max()+q[:,1].min())/2)
            else: cc.append(cc[-1] if cc else cy)
            kx.append(ax); ky.append(ay)
        def soft(a,up=True):
            a=np.maximum.accumulate(a) if up else np.array(a); q=np.pad(a,9,mode='edge'); q[:9]=a[0]; q=np.convolve(q,np.hanning(21)[1:-1]/np.hanning(21).sum(),'valid'); return np.maximum(q,a*.985) if up else q
        kx,ky,cc=soft(kx),soft(ky),soft(cc,False); u=np.clip(ts/.10,0,1); u=u*u*(3-2*u); kx=rx+(kx-rx)*u; ky=ry+(ky-ry)*u; cc=cy+(np.array(cc)-cy)*u
        for z,t,ax,ay,c0 in zip(zs,ts,kx,ky,cc):
            fo=(.010+.085*t)*full*min(1,t*3.2)*(np.sin(folds*th+seed+.5*math.sin(t*3))*(.7+.3*np.sin(4*th+seed*2))+.38*np.sin((folds*2+3)*th+seed*3+t)); V+=[(ax*(1+f)*math.sin(h),c0-ay*(1+f)*math.cos(h),z+.006*math.sin(7*h+seed)*t) for h,f in zip(th,fo)]
        k=pe.mesh(id+'.skirt',V,[(i*N+j,(i+1)*N+j,(i+1)*N+(j+1)%N,i*N+(j+1)%N) for i in range(R-1) for j in range(N)]); paint(k,mat,cy); so=k.modifiers.new('so','SOLIDIFY'); so.thickness=.004; X=np.array(V); S=lambda a,b,v:(lambda u:u*u*(3-2*u))(np.clip((v-a)/(b-a),0,1)); lf=S(-.13,.13,X[:,0]); leg=S(s.hip+.02,s.hip-.38,X[:,2])*.72; knee=s.J('lowerleg01.L')[2]; low=S(knee+.1,knee-.2,X[:,2])*.55
        for nm,wt in(('root',1-leg),('upperleg02.L',leg*lf*(1-low)),('upperleg02.R',leg*(1-lf)*(1-low)),('lowerleg01.L',leg*lf*low),('lowerleg01.R',leg*(1-lf)*low)):
            g=k.vertex_groups.new(name=nm)
            for i in np.where(wt>.002)[0]: g.add([int(i)],float(wt[i]),'REPLACE')
        bone(s.rig,k); k['hide']=[int(i) for i in np.where((np.abs(s.co[:,0])<.30)&(s.co[:,2]<wz+.01)&(s.co[:,2]>hem+.03))[0]]; return k
    def sash(s,id,mat,h=.024,at=None,out=0):
        rx,ry,cy=s.waist(at); rx+=out; ry+=out; N=180; th=np.linspace(0,math.tau,N,endpoint=False); V=[]
        for z,e in((h,-.006),(h-.001,.001),(h*.4,.004),(-h*.4,.005),(-h+.001,.004),(-h,-.004)): V+=[((rx+e)*math.sin(a),cy-(ry+e)*math.cos(a),(at or s.wz)+z) for a in th]
        d=pe.mesh(id+'.sash',V,[(i*N+j,(i+1)*N+j,(i+1)*N+(j+1)%N,i*N+(j+1)%N) for i in range(5) for j in range(N)]); paint(d,mat); d.vertex_groups.new(name='spine05').add(range(len(V)),.5,'REPLACE'); return bone(s.rig,d,'root') if False else (d.vertex_groups.new(name='root').add(range(len(V)),.5,'REPLACE'),bone(s.rig,d))[1]
    def gown(s,id,col,kind,hem,flare,sash,**k):
        o,hid=s.upper('female_casualsuit01',id); s.cut(o,s.wz-.012); m=cloth('c.'+id,col,kind); paint(o,m); s.smooth(o,2); q=s.skirt(id,m,hem,flare,**k); s.put(id,o,q,s.sash(id,cloth('s.'+id,sash,'satin')),hide=set(hid)|set(q['hide']))
    def flared(s,id,col,kind,hem,flare,layers=1,**k):
        m=cloth('c.'+id,col,kind); q=[s.skirt(id+str(i),m,hem+.05*i,flare*(1+.10*i),**k) for i in range(layers)]; s.put(id,*q,s.sash(id,m,.016),hide=set(q[0]['hide']))
    # small things
    def ball(s,at,r,m,to,sc=(1,1,1),seg=16):
        b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=seg,v_segments=max(6,seg//2),radius=r); me=bpy.data.meshes.new('ball'); b.to_mesh(me); b.free(); o=bpy.data.objects.new('ball',me); C.collection.objects.link(o); me.transform(Matrix.Translation(at)@Matrix.Diagonal((*sc,1))); return bone(s.rig,paint(o,m),to)
    def tube(s,pts,r,m,to,closed=False,n=10):
        P=[Vector(p) for p in pts]; V=[]; L=len(P)
        for i,p in enumerate(P):
            t=(P[(i+1)%L]-P[i-1] if closed else P[min(i+1,L-1)]-P[max(i-1,0)]).normalized(); a=t.cross(Vector((.13,.21,.97)) if abs(t.z)<.9 else Vector((1,0,0))).normalized(); b=t.cross(a); rr=r[i] if hasattr(r,'__len__') else r; V+=[tuple(p+a*math.cos(j*math.tau/n)*rr+b*math.sin(j*math.tau/n)*rr) for j in range(n)]
        F=[(i*n+j,i*n+(j+1)%n,((i+1)%L)*n+(j+1)%n,((i+1)%L)*n+j) for i in range(L if closed else L-1) for j in range(n)]; o=pe.mesh('tube',V,F); return bone(s.rig,paint(o,m),to)
    def turned(s,prof,m,to='head',wave=None,N=128,thick=.004):
        """A hat turned on a wheel around the head: (how much wider than the head, how high above the eyes)"""
        th=np.linspace(0,math.tau,N,endpoint=False); V=[]
        for i,(k,z) in enumerate(prof):
            for a in th: d=wave(a,i/(len(prof)-1),k) if wave else (0,0); V.append(((s.hx*k+d[0])*math.sin(a),s.cy-(s.hy*k+d[0])*math.cos(a),s.eyeZ+z+d[1]))
        o=pe.mesh('hat',V,[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(len(prof)-1) for j in range(N)]); paint(o,m); q=o.modifiers.new('so','SOLIDIFY'); q.thickness=thick; q.offset=0; return bone(s.rig,o,to)
    def front(s,x,z,gap=.012):
        if not hasattr(s,'bvh'):
            o,_=s.suit('female_casualsuit01' if s.who=='w' else 'male_casualsuit04'); s.bvh=[BVHTree.FromPolygons([tuple(c) for c in s.co],[tuple(p.vertices) for p in s.body.data.polygons if all(s.real[i] for i in p.vertices)]),BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])]
        ys=[h[0].y for h in (b.ray_cast(Vector((x,-2,z)),Vector((0,1,0))) for b in s.bvh) if h[0]]; return (x,(min(ys) if ys else 0)-gap,z)
    def neck(s,w,drop,n,gap=.012,up=.012):
        """A string that hangs from the sides of the neck over the chest"""
        n0=s.J('neck01'); z0=n0[2]+up; q=[s.front(w*math.sin(a),z0-drop*max(0,math.cos(a))**.8,gap) for a in np.linspace(-1.5,1.5,n)]; return [p if p[1]<n0[1]-.02 else (p[0]*.88,min(max(p[1],n0[1]-.02),n0[1]+.01) if p[1]>-gap*2 and False else n0[1]-.012,p[2]) for p in q]
    def hair(s,id,f,col):
        o=pe.HumanService.add_mhclo_asset((pe.glob.glob(pe.DATA+f'hair/{f}/*.mhclo'))[0],s.body,asset_type='Hair',subdiv_levels=0,material_type='MAKESKIN'); hairmat(o,col); o['g']=id
        return o
def afro(P,body,rig,size,puffs=()):
    """Thousands of small coils growing out of the scalp"""
    rng=np.random.default_rng(P['seed']+9); gi=body.vertex_groups['scalp'].index; vs=body.data.vertices; ok={v.index for v in vs if any(g.group==gi and g.weight>.3 for g in v.groups)}; V=[];F=[];col=[]; base=np.array(pe.rgb(P['haircol'])[:3])
    for p in body.data.polygons:
        if not all(i in ok for i in p.vertices): continue
        c=np.array(p.center); n=np.array(p.normal); k=p.area/1.5e-5; k=int(k)+(rng.random()<k%1)
        for _ in range(k):
            t=rng.random()**.6; o=c+rng.standard_normal(3)*.004+n*(t*size-.004)+rng.standard_normal(3)*.003; d=n+rng.standard_normal(3)*.8; d/=np.linalg.norm(d); a=np.cross(d,[.3,.5,.8]); a/=np.linalg.norm(a); e=np.cross(d,a); r=.0052+.002*rng.random(); b0=len(V); m=13; sh=(.45+.9*t)*(.8+.4*rng.random()); ph=rng.random()*6
            for j in range(m):
                w=j/(m-1)*math.tau*1.6+ph; q=o+(a*math.cos(w)+e*math.sin(w))*r+d*(j/(m-1)-.5)*.011; out=(a*math.cos(w)+e*math.sin(w))
                for x,y in((1,0),(0,1),(-1,0),(0,-1)): V.append(tuple(q+(out*x+d*y)*.0013)); col.append(np.clip(base*sh,0,1))
            F+=[(b0+j*4+x,b0+j*4+(x+1)%4,b0+(j+1)*4+(x+1)%4,b0+(j+1)*4+x) for j in range(m-1) for x in range(4)]
    for c0,R in puffs:                                                 # round puffs that stand on the head
        for _ in range(int(9500*(R/.07)**2)):
            d=rng.standard_normal(3); d/=np.linalg.norm(d); o=np.array(c0)+d*R*(.72+.28*rng.random()); a=np.cross(d,[.3,.5,.8]); a/=np.linalg.norm(a); e=np.cross(d,a); r=.0050+.002*rng.random(); b0=len(V); m=11; ph=rng.random()*6; sh=(.5+.9*max(0,(np.linalg.norm(o-np.array(c0))/R-.72)/.28))*(.8+.4*rng.random())
            for j in range(m):
                w=j/(m-1)*math.tau*1.5+ph; out=a*math.cos(w)+e*math.sin(w); q=o+out*r+d*(j/(m-1)-.5)*.010
                for x,y in((1,0),(0,1),(-1,0),(0,-1)): V.append(tuple(q+(out*x+d*y)*.0014)); col.append(np.clip(base*sh,0,1))
            F+=[(b0+j*4+x,b0+j*4+(x+1)%4,b0+(j+1)*4+(x+1)%4,b0+(j+1)*4+x) for j in range(m-1) for x in range(4)]
    o=pe.mesh(rig.name+'.hair',V,F); a=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([np.array(col),np.ones((len(V),1))],1).astype(np.float32).ravel()); m=bpy.data.materials.new('afro'); t,p=pe.nodes(m); q=t.nodes.new('ShaderNodeAttribute'); q.attribute_name='col'; t.links.new(q.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.6; o.data.materials.append(m); o.vertex_groups.new(name='head').add(range(len(V)),1,'REPLACE'); bone(rig,o); print('coils',len(V)//52); return o

_hm=pe.hairmat
def hairmat(o,*a,**k):
    _hm(o,*a,**k)
    for m in o.data.materials: p=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; p.inputs['Roughness'].default_value=.62; p.inputs['Specular IOR Level'].default_value=.16
# ------------------------------------------------------------------ what there is to wear
def extras(s):
    gold=cloth('gold','#e0a526',None,.25,1); pearl=cloth('pearl','#f4ece2',None,.2); black=cloth('black','#17171c',None,.35); B=[cloth('bead%d'%i,c,None,.3) for i,c in enumerate(('#d8372f','#f2b32a','#1f8f8a','#2f5fc4','#e87a2c'))]; Y=s.eyeZ; w=s.who=='w'
    head=lambda id,*o:s.put(id,*o)
    dome=lambda k,z0,z1,n=14:[(k*math.cos(a)**.55 if a<1.5 else .02,z0+(z1-z0)*math.sin(a)) for a in np.linspace(0,math.pi/2,n)]
    T=s.top-Y+.022
    straw=cloth('straw','#e3c078','knit',.8); head('straw',s.turned([(2.1,.045),(1.95,.052),(1.6,.066),(1.22,.074)]+dome(1.17,.078,T+.02),straw,wave=lambda a,t,k:(0,.010*math.sin(3*a+1)*max(0,k-1.2))),s.turned([(1.20,.080),(1.205,.095),(1.19,.118)],cloth('ribbon','#c2394a','satin')))
    head('crown',s.turned([(1.13,.070),(1.15,.074),(1.15,.090),(1.16,.10),(1.18,.115),(1.21,.135)],gold,wave=lambda a,t,k:(0,.045*max(0,t-.5)*2*abs(math.sin(a*4.5))**1.0)),*[s.ball((s.hx*1.18*math.sin(a),s.cy-s.hy*1.18*math.cos(a),Y+.085),.009,B[i%4],'head') for i,a in enumerate(np.linspace(0,math.tau,12,endpoint=False))])
    kn=lambda n:(lambda a,t,k:(.0022*math.sin(a*n),0)); bean=cloth('bean','#1f7f9a' if w else '#b8402f','knit'); head('beanie',s.turned(dome(1.15,.055,T+.02,20),bean,wave=kn(46)),s.turned([(1.13,.030),(1.19,.034),(1.20,.055),(1.19,.078),(1.13,.082)],cloth('beanb','#f3ead8','knit'),wave=kn(46)),s.ball((0,s.cy,s.top+.066),.036,cloth('pom','#f3ead8','knit'),'head'))
    capm=cloth('capm','#c9302f' if not w else '#e0568a'); vis=[]; 
    for i in range(9):
        for j in range(25): a=-1.15+2.3*j/24; e=.085*math.cos(a/1.15*1.45)**.6*i/8 if abs(a)<1.15 else 0; vis.append(((s.hx*1.14+e*.35)*math.sin(a),s.cy-(s.hy*1.14)*math.cos(a)-e,Y+.062-.018*(i/8)**2-.012*abs(math.sin(a))**2))
    v=pe.mesh('visor',vis,[(i*25+j,(i+1)*25+j,(i+1)*25+j+1,i*25+j+1) for i in range(8) for j in range(24)]); paint(v,cloth('visor','#f3ead8')); q=v.modifiers.new('so','SOLIDIFY'); q.thickness=.004; bone(s.rig,v,'head'); head('cap',s.turned(dome(1.14,.052,T+.008,18),capm),v,s.ball((0,s.cy,s.top+.032),.008,capm,'head'))
    if w:
        fl=[]; leaf=cloth('leaf','#3f7a3c'); fl.append(s.tube([(s.hx*1.13*math.sin(a),s.cy-s.hy*1.13*math.cos(a),Y+.075+.004*math.sin(9*a)) for a in np.linspace(0,math.tau,72,endpoint=False)],.007,leaf,'head',True))
        for i,a in enumerate(np.linspace(-1.9,1.9,11)):
            c=Vector((s.hx*1.19*math.sin(a),s.cy-s.hy*1.19*math.cos(a),Y+.077+.008*(i%2))); out=Vector((math.sin(a),-math.cos(a),0)); sd=Vector((math.cos(a),math.sin(a),0)); r=.015+.004*(i%3==0); m=cloth('petal%d'%(i%4),('#f7f2ea','#ee6f93','#f3b843','#b28ae0')[i%4])
            fl+=[s.ball(c+(sd*math.cos(k)+Vector((0,0,1))*math.sin(k))*r,r*.72,m,'head',seg=10) for k in np.linspace(0,math.tau,5,endpoint=False)]+[s.ball(c+out*.008,r*.5,cloth('pistil','#f2b32a'),'head',seg=10)]
        head('wreath',*fl); am=cloth('wrapm','ankara'); sw=lambda a,t,k:(.004*math.sin(5*a+t*14),.022*math.cos(a)*(1-t)+.010*t); head('scarfh',s.turned([(1.10,.050),(1.17,.054),(1.23,.085),(1.27,.12),(1.24,.155),(1.10,.185),(.80,.205),(.4,.215),(.03,.218)],am,wave=sw),s.ball((.0,s.fy-.004,Y+.155),.034,am,'head',(1.1,.8,1)),s.ball((-.045,s.fy+.002,Y+.185),.034,am,'head',(1.2,.6,1.5)),s.ball((.045,s.fy+.002,Y+.185),.034,am,'head',(1.2,.6,1.5)))
    else: tall=cloth('tall','#1d1b24','satin',.45); head('tall',s.turned([(1.62,.070),(1.55,.062),(1.3,.060),(1.16,.062),(1.13,.075),(1.10,.14),(1.13,.215),(1.17,.255),(1.14,.262),(.6,.264),(.02,.264)],tall),s.turned([(1.17,.070),(1.165,.09),(1.15,.108)],cloth('tallb','#a5283a','satin')))
    for id,f,c in((('fedora','fedora01','#8a6a4a'),) if w else (('fedora','fedora_cocked','#6b6f7c'),('news','jujube_newsboy_cap','#8d7a5e'))):
        o,_=s.suit(f); n=o.copy(); n.data=o.data.copy(); n.name=id; del n['raw']; C.collection.objects.link(n); s.tint(n,c); c0=Vector((0,s.cy,Y+.06)); n.data.transform(Matrix.Translation(c0)@Matrix.Scale(1.07,4)@Matrix.Translation(-c0)); s.put(id,n)
    # jewellery
    if w:
        s.put('pearl',*[s.ball(p,.0085,pearl,'spine01',seg=12) for p in s.neck(.074,.055,25)]); b=[(p,i) for q,(dr,n) in enumerate(((.10,27),(.145,33),(.19,39))) for i,p in enumerate(s.neck(.074+.005*q,dr-.03,n))]; s.put('bead',*[s.ball(p,.0085,B[i%5],'spine01',seg=10) for p,i in b])
        z=s.neck(.074,.125,41); c=z[20]; a=np.linspace(0,math.tau,40,endpoint=False); hv=[(.0021*16*math.sin(t)**3,.0021*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))) for t in a]; V=[(c[0]+x*k,c[1]-d,c[2]-.03+y*k) for k,d in((.9,-.004),(1,.002),(.86,.010),(.4,.014)) for x,y in hv]; o=pe.mesh('heart',V,[(i*40+j,i*40+(j+1)%40,(i+1)*40+(j+1)%40,(i+1)*40+j) for i in range(3) for j in range(40)]+[tuple(range(120,160))]); s.put('heart',s.tube(z,.0024,gold,'spine01'),bone(s.rig,paint(o,cloth('ruby','#c4183c',None,.12)),'spine01'))
        g=[]
        for sd in 'LR':
            e,wr=s.J('lowerarm01.'+sd),s.J('wrist.'+sd); d=Vector(wr-e).normalized(); u=d.cross(Vector((0,1,0))).normalized(); v=d.cross(u)
            for i in range(4): c=Vector(wr)-d*(.045+.015*i); g.append(s.tube([c+(u*math.cos(t)*.036+v*math.sin(t)*.034) for t in np.linspace(0,math.tau,40,endpoint=False)],.0055,(gold,B[2],B[0],B[1])[i],'lowerarm02.'+sd,True))
        s.put('bangle',*g)
    z=[p for p in s.neck(.085,.27,41)]; z=[s.front(.072*math.copysign(1-t,x),s.J('neck01')[2]+.004-.25*t) for x,t in [(-1,t) for t in np.linspace(0,1,20)]+[(1,t) for t in np.linspace(1,0,20)[1:]]]; c=min(z,key=lambda p:p[2]); disc=[(c[0]+r*math.sin(t),c[1]-d,c[2]-.034+r*math.cos(t)) for r,d in((.036,-.004),(.038,.0),(.036,.006),(.030,.006),(.029,.003),(.001,.003)) for t in np.linspace(0,math.tau,48,endpoint=False)]; s.put('medal',s.tube(z,.0075,cloth('ribb','#2456b8','satin'),'spine01'),bone(s.rig,paint(pe.mesh('disc',disc,[(i*48+j,i*48+(j+1)%48,(i+1)*48+(j+1)%48,(i+1)*48+j) for i in range(5) for j in range(48)]),gold),'spine01'))
    # glasses
    E=[s.J('eye.'+q) for q in 'LR']
    for id,fr,lens,rx,rz in(('specs',cloth('frame','#8a2f1c' if w else '#1b1d24',None,.25),None,.0285,.0235),('shades',black if not w else cloth('framep','#c23a72',None,.2),cloth('lens','#101018',None,.06),.0290,.0245)):
        o=[]; y=s.fy+.004
        for e in E:
            x0=e[0]*1.04; ring=[(x0+rx*np.sign(math.cos(t))*abs(math.cos(t))**.8,y+.010*abs((x0+rx*math.cos(t))/.05)**2*.6,e[2]-.003+rz*np.sign(math.sin(t))*abs(math.sin(t))**.8) for t in np.linspace(0,math.tau,48,endpoint=False)]; o.append(s.tube(ring,.0038 if not lens else .0032,fr,'head',True)); sg=np.sign(e[0]); o.append(s.tube([(x0+sg*rx,y+.012,e[2]+.006),(sg*s.hx*.99,s.fy+.05,e[2]+.006),(sg*(s.hx+.002),s.cy+.02,e[2]+.002)],.0024,fr,'head'))
            if lens: o.append(bone(s.rig,paint(pe.mesh('lens',ring,[tuple(range(48))]),lens),'head'))
        o.append(s.tube([(-.012,y,E[0][2]+.004),(0,y-.003,E[0][2]+.007),(.012,y,E[0][2]+.004)],.0026,fr,'head')); s.put(id,*o)
    # a scarf, a bag across the body, wings
    nz=s.J('neck01')[2]; nk=s.J('neck01'); lo=np.array([-.24,-.30,nz-.50],np.float32); G=pe.grid(lo,np.array([.24,.20,nz+.16]),.0065); x,y,zz=G[...,0],G[...,1]-(nk[1]-.012),G[...,2]; wob=.006*np.sin(9*np.arctan2(x,-y)+zz*70); d=1
    for z0,r,k in((nz-.030,.108,.032),(nz+.004,.096,.029)): q=np.sqrt((np.hypot(x/1.12,y)-r)**2+(zz-z0+.22*y)**2)-k+wob; d=q if isinstance(d,int) else pe.smin(d,q,.012)
    a,b=s.front(.045,nz-.03,.03),s.front(.07,nz-.38,.02); m_=s.front(.055,nz-.20,.022); X=np.stack([G[...,0],G[...,1],zz],-1)
    for p,q in((a,m_),(m_,b)):
        p,q=np.array(p),np.array(q); v=q-p; t=np.clip(((X-p)@v)/(v@v),0,1); e=X-p-t[...,None]*v; d=pe.smin(d,np.sqrt((e[...,0]/2.6)**2+(e[...,1]*1.1)**2+(e[...,2]/2.6*0+(np.maximum(0,np.abs(e[...,2])))*.7)**2)-.015+.003*np.sin(G[...,0]*160),.015)
    o=pe.surf('scarf',d,lo,.0065); paint(o,cloth('scarfm','redstripe' if w else '#2f6b5a','knit')); s.put('scarf',bone(s.rig,o,'spine01'))
    rx,ry,cy=s.waist(); bx=rx+.075; bz=s.hip-.02; bagm=cloth('bagm','#17867e' if w else '#8a5427',None,.45); b=bmesh.new(); bmesh.ops.create_cube(b,size=1); bmesh.ops.scale(b,vec=(.075,.20,.15),verts=b.verts); bmesh.ops.bevel(b,geom=b.edges[:],offset=.022,segments=4,affect='EDGES'); bmesh.ops.translate(b,vec=(bx,cy-.06,bz),verts=b.verts); me=bpy.data.meshes.new('bag'); b.to_mesh(me); b.free(); o=bpy.data.objects.new('bag',me); C.collection.objects.link(o); paint(o,bagm); bone(s.rig,o,'root')
    sh=s.J('upperarm01.R'); st=[s.front(sh[0]*.62+(bx-.02-sh[0]*.62)*t,(sh[2]+.03)+(bz+.06-sh[2]-.03)*t,.014) for t in np.linspace(.06,.80,26)]; st+=[(bx-.012,cy-.10,bz+.075)]; o2=s.tube(st,.0075,bagm,'spine04'); s.put('bag',o,o2,s.ball((bx,cy-.165,bz+.01),.012,gold,'root'))
    if w:
        wm=bpy.data.materials.new('wing'); t,p=pe.nodes(wm); at=t.nodes.new('ShaderNodeAttribute'); at.attribute_name='col'; t.links.new(at.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.3; p.inputs['Coat Weight'].default_value=.6; V=[];F=[];col=[]; z0=s.J('spine02')[2]; yb=s.co[s.real&(np.abs(s.co[:,2]-z0)<.05)&(np.abs(s.co[:,0])<.1)][:,1].max()+.03
        for sg in(1,-1):
            for an,L,wd in((.72,.62,.62),(-.50,.44,.60)):
                b0=len(V); n,m=30,48
                for i in range(n+1):
                    for j in range(m):
                        a=j*math.tau/m; r=i/n; u=.5+.5*math.cos(a); rr=L*r*(.52+.48*math.cos(a)) ; px=L*.52*(1+math.cos(a)*r)*1.0; pz=L*wd*.55*math.sin(a)*r*(.45+.75*u); X_=px*math.cos(an)-pz*math.sin(an); Z_=px*math.sin(an)+pz*math.cos(an); V.append((sg*(X_+.01),yb+.10*X_**1+.02,z0+Z_)); vein=abs(math.sin(a*7))<.10; e=r>.88; dot=.70<r<.80 and abs(math.sin(a*8))>.75; col.append(H('#2a1238') if e or vein and r>.25 else H('#fff2c8') if dot else H('#f2882a')*(1-r)+H('#d23b8a')*r if an>0 else H('#f6c23c')*(1-r)+H('#e0569a')*r)
                F+=[(b0+i*m+j,b0+i*m+(j+1)%m,b0+(i+1)*m+(j+1)%m,b0+(i+1)*m+j) for i in range(n) for j in range(m)]
        o=pe.mesh('wings',V,F); a=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([np.array(col),np.ones((len(V),1))],1).astype(np.float32).ravel()); o.data.materials.append(wm); s.put('wings',bone(s.rig,o,'spine02'))
def wardrobe(s):
    w=s.who=='w'; hem=.05; mid=s.J('lowerleg01.L')[2]-.06; TEE='female_casualsuit01' if w else 'male_casualsuit04'; LS='male_casualsuit02'
    def top(id,f,col=None,kind='cotton',tint=None):
        o,h=s.upper(f,id); (paint(o,cloth('c.'+id,col,kind)),s.smooth(o)) if col else tint and s.tint(o,tint); s.put(id,o,*([s.sash(id,cloth('belt','#4a2d1c',None,.45),.021,s.hip+.066,.006)] if id=='shirt' else []),hide=h)
    def low(id,f,tint=None,col=None,kind='cotton',cut=None):
        o,h=s.lower(f,id)
        if cut: s.cut(o,cut); h=[i for i in h if s.co[i,2]>cut+.04]; o.modifiers.new('so','SOLIDIFY').thickness=.006
        if col: paint(o,cloth('c.'+id,col,kind)); s.smooth(o)
        elif tint: s.tint(o,tint)
        s.put(id,o,hide=h)
    def shoe(id,f,tint=None,socks=True):
        o,h=s.piece(f,(lambda z:True) if socks else (lambda z:z<.10),id)
        if tint: s.tint(o,tint)
        s.put(id,o,hide=h)
    top('tee',TEE,'star'); top('stripe',TEE,'navy'); top('print',TEE,'ankara'); top('shirt','male_casualsuit01',tint='#7fb0dc' if not w else '#e79bb0'); top('jacket','male_casualsuit05',tint='#b8443a' if w else None)
    knee=s.J('lowerleg01.L')[2]
    if w:
        top('knit',LS,'heart','knit'); top('blouse','female_elegantsuit01'); top('dotty',TEE,'dots')
        low('jeans',TEE); low('shorts',TEE,'#5f8fd0',cut=knee+.05); low('legs','female_sportsuit01',col='spots'); s.flared('tutu','#ee9cb8','cotton',mid+.12,2.0,3,full=1.5,folds=21); s.flared('pleat','tartan','cotton',mid+.06,1.45,folds=24,full=.8); s.flared('wrap','ankara','cotton',hem+.08,1.25,full=.7); s.flared('denim','#34578c','cotton',mid+.02,1.2,full=.35)
        s.gown('sun','floral','cotton',mid,1.5,'#fff3dc'); s.gown('ball','#1f4db0','satin',hem,1.85,'#e2b84a'); s.gown('dots1','dots','cotton',mid+.04,1.5,'#f7efe2'); s.gown('royal','ankara','cotton',hem,1.4,'#c8401c'); s.gown('rose','#b3264e','satin',hem+.12,1.45,'#7c1434')
    else:
        top('knit',LS,'#2f6b5a','knit'); top('redtop',TEE,'redstripe')
        low('jeans',TEE); low('dark','male_casualsuit01'); low('sand','male_casualsuit01','#d9bd8c'); low('shorts','male_casualsuit01','#c04a35',cut=knee+.05); low('track',TEE,col='#23262f')
        a,h=s.upper('male_elegantsuit01','suit'); b,h2=s.lower('male_elegantsuit01','suitl'); s.put('suit',a,b,hide=set(h)|set(h2)); a,_=s.upper('male_elegantsuit01','bluesuit'); b,_=s.lower('male_elegantsuit01','bluesuitl'); b=s.tint(b,'#2f56a0')
        mt=[m.copy() for m in a.data.materials]; a.data.materials.clear(); [a.data.materials.append(m) for m in mt]
        for m in mt:                                                     # only the grey cloth turns blue: shirt and tie stay
            t=m.node_tree; k=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED'][0].inputs['Base Color']; q=k.links[0].from_socket; g=t.nodes.new('ShaderNodeRGBToBW'); t.links.new(q,g.inputs[0]); r=t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.07; r.inputs[2].default_value=.13; r.inputs[3].default_value=1; r.inputs[4].default_value=0; t.links.new(g.outputs[0],r.inputs[0]); x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='ADD'; x.inputs[7].default_value=(.008,.045,.20,1); t.links.new(r.outputs[0],x.inputs[0]); t.links.new(q,x.inputs[6]); t.links.new(x.outputs[2],k)
        s.put('bluesuit',a,b,hide=set(h)|set(h2))
    a,h=s.piece('male_worksuit01',lambda z:True,'dung'); s.put('dung',a,hide=h)
    shoe('run','shoes06',None if not w else '#e0568a'); shoe('white','shoes05'); shoe('brown','shoes01'); shoe('smart','shoes03',None if not w else '#c9992e',socks=not w)
    if w: shoe('redshoe','shoes03','#c22a34',socks=False)
    extras(s); print('extras done',flush=True)
    if w:
        for id,f,c in(('bob','toigo_curled_under_bob_with_bangs','#6b3218'),('braids','elvs_double_mh_braid','#17100c'),('blonde','toigo_blunt_bob','#d9a94e'),('curls','cortu_strawberry_cloud_hair','#a83a1c')): s.hair(id,f,c)
        s.P['haircol']='#17100c'; afro(s.P,s.body,s.rig,.062)['g']='afro'; afro(s.P,s.body,s.rig,.010,[((sg*s.hx*.92,s.cy-.005,s.top+.030),.062) for sg in(1,-1)])['g']='puffs'
    else:
        for id,f,c in(('wavy','short02','#5a3018'),('side','short04','#2a1a12')): s.hair(id,f,c)
        s.P['haircol']='#17100c'; afro(s.P,s.body,s.rig,.034)['g']='afro'
    if not w:                                                             # a kaftan is the films' robe, in a wax print
        had=set(bpy.data.objects); hm={m.name for m in s.body.modifiers}; P=dict(s.P,robe=('#f3ecdb','#e6dcc4'),mantle=None,scarf=None,belt=None,beard=0,locks=0,sleeve=.86,flare=.45,wide=.80,hem=.10,girth=.96,band=None); r=robe(P,s.body,s.rig)[0]; print('kaftan',flush=True)
        for m in [m for m in s.body.modifiers if m.name not in hm]: g=s.body.vertex_groups[m.vertex_group].index; hid=[v.index for v in s.body.data.vertices if not any(x.group==g for x in v.groups)]; s.body.modifiers.remove(m)
        s.body.vertex_groups.remove(s.body.vertex_groups['shown']); q=r.copy(); q.data=r.data.copy(); C.collection.objects.link(q); paint(q,cloth('c.kaftanp','ankara'))
        hid=set(hid)|{int(i) for i in np.where((np.abs(s.co[:,0])<.30)&(s.co[:,2]>.11)&(s.co[:,2]<s.wz))[0]}; s.put('kaftan',r,s.tube([s.front(0,s.J('neck01')[2]-.03-.25*t,.050) for t in np.linspace(0,1,24)],.007,cloth('trim','#c9992e','satin'),'spine01'),hide=hid); s.put('kaftanp',q,hide=hid)
def vest(s):
    """The plain vest and shorts that the model always wears, as part of the body picture"""
    x,y,z=s.co.T; sh=s.J('upperarm01.L'); W=sh[0]*.93; f=np.minimum(np.minimum(z-(s.hip-.19),(sh[2]+.055-.060*np.exp(-(x/.070)**2))-z),(W-np.abs(x))*1.0); f=np.where(z<s.hip,np.minimum(z-(s.hip-.19),.30-np.abs(x)),f); a=s.body.data.attributes.new('vest','FLOAT','POINT'); a.data.foreach_set('value',f.astype(np.float32))
def vested(m):
    t=m.node_tree; p=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED'][0]; k=p.inputs['Base Color']; a=k.links[0].from_socket; at=t.nodes.new('ShaderNodeAttribute'); at.attribute_name='vest'; r=t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=-.0008; r.inputs[2].default_value=.0008; t.links.new(at.outputs[2],r.inputs[0]); x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[7].default_value=pe.rgb('#d9d6e2'); t.links.new(r.outputs[0],x.inputs[0]); t.links.new(a,x.inputs[6]); t.links.new(x.outputs[2],k)
def dress(P,body,rig):
    pe.act(body); pe.TargetService.bake_targets(body); global S_; S_=Tailor(rig.name[2:],P,body,rig); vest(S_); wardrobe(S_); return []
pe.dress=dress; pe.hairmat=hairmat; pe.CAST.update({'d_'+k:v for k,v in MODEL.items()})
def make(who):
    P,body,rig,parts,_=pe.person('d_'+who); print('person done',flush=True); parts['hair']['g']='long' if who=='w' else 'crop'; sx='female' if who=='w' else 'male'
    for o,_ in S_.suits.values(): bpy.data.objects.remove(o)
    for i,(mx,tone,tint) in enumerate(SKINS):
        m=bpy.data.materials.new(f'skin{i+1}'); pe.skin(m,pe.tex(f'young_caucasian_{sx}'),pe.tex(f'young_african_{sx}'),mx,tint,tone,.55); vested(m); me=bpy.data.meshes.new(m.name); me.materials.append(m); o=bpy.data.objects.new(m.name,me); C.collection.objects.link(o); o['skin']=i+1
    for k in ('body','eyes','brow','lash','teeth','tongue'): (body if k=='body' else parts[k])['me']=1
    bpy.ops.wm.save_as_mainfile(filepath=K+f'cast/d_{who}.blend'); print('ITEMS',who,sorted({o['g'] for o in bpy.data.objects if 'g' in o}))
# ------------------------------------------------------------------ pictures
def draw(who,out,quick,only):
    bpy.ops.wm.read_factory_settings(use_empty=True); import rig as R; from bpy_extras.object_utils import world_to_camera_view as wc
    p=R.Person('d_'+who,seed=4); p.idle=0; s=C.scene; obs=list(p.col.objects); body=p.body; h=p.k; skins={o['skin']:o.data.materials[0] for o in obs if 'skin' in o}; items={}
    for o in obs:
        if 'g' in o: items.setdefault(o['g'],[]).append(o)
        o.hide_render=True
    for i in skins: items[f's{i}']=[]
    ids=only or sorted(items); w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.86,.88,1,1); b.inputs[1].default_value=.6; at=Vector((0,0,1.02))
    for l,e,sz,c in[((-1.7,-2.8,2.7),120,1.8,(1,.94,.87)),((1.9,1.5,2.7),95,1.6,(.88,.92,1)),((-2,1.4,2.2),45,1.6,(1,.9,.85)),((1.9,-2.4,1.5),55,2.2,(1,.95,.93))]: d=bpy.data.lights.new('l','AREA'); d.energy=e; d.size=sz; d.color=c; o=bpy.data.objects.new('l',d); C.collection.objects.link(o); o.location=l; o.rotation_euler=(at-Vector(l)).to_track_quat('-Z','Y').to_euler()
    cd=bpy.data.cameras.new('c'); cd.lens=85; cam=bpy.data.objects.new('c',cd); C.collection.objects.link(cam); cam.location=(0,-5.2,1.25); cam.rotation_euler=(Vector((0,0,1.0))-cam.location).to_track_quat('-Z','Y').to_euler(); s.camera=cam; r=s.render; r.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=10 if quick else 28; s.cycles.use_denoising=True; r.film_transparent=True; r.image_settings.color_mode='RGBA'; r.threads_mode='FIXED'; r.threads=6; r.use_persistent_data=True; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Punchy'; s.view_settings.exposure=.3; os.makedirs(out,exist_ok=True)
    def still():
        p.walks=False; p.pose(0,'stand',lh=(.255*h,-.05*h,.72*h),rh=(-.255*h,-.05*h,.72*h),smile=1.0,grip=.3,lgrip=.3); p.pose(1,'stand',rh=(-.235*h,-.06*h,.99*h),rp=(-1,.5,0),lh=(.40*h,-.16*h,1.60*h),lp=(1,.3,-.6),lgrip=.02,grip=.35,smile=1.2,hips=(.02,0,0)); p.run(32); return [('0',4),('1',30)]
    def walk():
        for q in [p.rig]+obs:
            for z in (q,q.data and getattr(q.data,'shape_keys',None)):
                if z and z.animation_data and z.animation_data.action: z.animation_data.action=None
        p.tr={n:R.Track(v) for n,v in p.REST.items() if v is not None}; p.tr['lgrip']=R.Track(.35); p.pose(0,'stand',lh=(.27*h,-.06*h,.73*h),rh=(-.27*h,-.06*h,.73*h),smile=1.0); p.walk([(0,0),(0,-4*p.stride)],0,4); p.run(60); return [(f'w{k}',25+3*k) for k in range(8)]
    for stage in ((still,) if quick else (still,walk)):
        fr=stage(); 
        for z in(p.rig,):
            for i in range(3): z.driver_remove('location',i) if False else None
        ac=p.rig.animation_data.action
        for f in list(ac.fcurves):
            if f.data_path=='location': ac.fcurves.remove(f)
        p.rig.location=(0,0,0); kb=body.data.shape_keys                  # nobody blinks in a photograph
        for f in list(kb.animation_data.action.fcurves):
            if 'closure' in f.data_path: kb.animation_data.action.fcurves.remove(f)
        for q in kb.key_blocks:
            if 'closure' in q.name: q.value=0
        for id in ids:
            on=items[id]; me=not on
            for o in obs: o.hide_render=not('me' in o or o in on)
            for o in obs:
                if 'me' in o: o.is_holdout=not me
            for m in body.modifiers:
                if m.name.startswith('cut.'): m.show_render=m.show_viewport=m.name=='cut.'+id
            if me: body.data.materials[0]=skins[int(id[1:])]
            for nm,f in fr[:1] if quick else fr:
                fn=f'{out}/{id}_{nm}.png'
                if os.path.exists(fn) and not only: continue
                s.frame_set(f); small=quick or nm[0]=='w'; r.resolution_x,r.resolution_y=(360,600) if small else (540,900); r.use_border=False
                if on:
                    dg=C.evaluated_depsgraph_get(); q=[]
                    for o in on: e=o.evaluated_get(dg); q+=[wc(s,cam,e.matrix_world@Vector(c)) for c in e.bound_box]
                    r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x=max(0,min(c.x for c in q)-.03),min(1,max(c.x for c in q)+.03); r.border_min_y,r.border_max_y=max(0,min(c.y for c in q)-.03),min(1,max(c.y for c in q)+.03)
                r.filepath=fn; bpy.ops.render.render(write_still=True)
            print('DREW',id,flush=True)
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]
    if a[0]=='make': make(a[1])
    else: q='q' in a[3:4]; draw(a[1],a[2],q,a[4 if q else 3:])
