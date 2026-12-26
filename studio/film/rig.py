"""Moves people and animals: feet that stay where they are put, hands that reach for a point, faces that blink and speak."""
import bpy,math,random,os,json,numpy as np
from mathutils import Vector,Matrix,Quaternion,Euler,noise
FPS=24; D=os.path.dirname(os.path.abspath(__file__)); K=D+'/kit/'; Z=Vector((0,0,1)); V=Vector
def ease(u): return u*u*u*(u*(u*6-15)+10)
class Track:                                        # values at moments, joined smoothly
    def __init__(s,v): s.k=[(0,v)]
    def key(s,t,v): s.k=[q for q in s.k if q[0]!=t]+[(t,v)]; s.k.sort(key=lambda q:q[0])
    def at(s,t):
        k=s.k
        if t<=k[0][0]: return k[0][1]
        for a,b in zip(k,k[1:]):
            if t<=b[0]:
                u=ease((t-a[0])/(b[0]-a[0])); x,y=a[1],b[1]
                return x+(y-x)*u if not isinstance(x,(tuple,list)) else tuple(p+(q-p)*u for p,q in zip(x,y))
        return k[-1][1]
def wob(t,seed,f=.5): return noise.noise(V((t*f,seed*7.31,seed*1.7)))
def bring(name):
    """Adds a character from kit/cast to the scene and gives back its skeleton"""
    with bpy.data.libraries.load(K+f'cast/{name}.blend') as (a,b): b.objects=[o for o in a.objects if o not in('k','r','f','c','Plane')]
    rig=None; col=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(col)
    for o in b.objects:
        if o: 
            col.objects.link(o)
            if o.type=='ARMATURE': rig=o
    return rig,col
def bake(idb,path,arr,group=None):                  # one curve for each number, written in one go
    ad=idb.animation_data or idb.animation_data_create(); ac=ad.action
    if ac is None: ac=ad.action=bpy.data.actions.new(idb.name)
    if arr.ndim==1: arr=arr[:,None]; single=True
    else: single=False
    n=len(arr); fr=np.arange(1,n+1,dtype=np.float32)
    for i in range(arr.shape[1]):
        a=arr[:,i]
        if single: fc=ac.fcurve_ensure_for_datablock(idb,path) if hasattr(ac,'fcurve_ensure_for_datablock') else ac.fcurves.new(path)
        else: fc=ac.fcurve_ensure_for_datablock(idb,path,index=i) if hasattr(ac,'fcurve_ensure_for_datablock') else ac.fcurves.new(path,index=i)
        if np.ptp(a)<1e-6: fr2,a2=fr[:1],a[:1]
        else: fr2,a2=fr,a
        fc.keyframe_points.add(len(a2)); co=np.empty(len(a2)*2,np.float32); co[0::2]=fr2; co[1::2]=a2; fc.keyframe_points.foreach_set('co',co); fc.keyframe_points.foreach_set('interpolation',np.full(len(a2),1,np.int32)); fc.update()
class Path:
    """A smooth way along the ground through some points"""
    def __init__(s,pts):
        P=[V((*p[:2],0)) for p in pts]; s.p=[]
        if len(P)==1: P=P+[P[0]+V((0,-.001,0))]
        for i in range(len(P)-1):
            a,b=P[i],P[i+1]; p=P[i-1] if i else a*2-b; q=P[i+2] if i+2<len(P) else b*2-a
            for j in range(24):
                u=j/24; s.p.append(.5*((2*a)+(b-p)*u+(2*p-5*a+4*b-q)*u*u+(3*a-p-3*b+q)*u**3))
        s.p.append(P[-1]); s.d=[0]
        for a,b in zip(s.p,s.p[1:]): s.d.append(s.d[-1]+(b-a).length)
        s.len=s.d[-1]
    def at(s,d):
        if d<=0: return s.p[0]+(s.p[1]-s.p[0]).normalized()*d
        if d>=s.len: return s.p[-1]+(s.p[-1]-s.p[-2]).normalized()*(d-s.len)
        i=int(np.searchsorted(s.d,d))-1; i=max(0,min(i,len(s.p)-2)); u=(d-s.d[i])/max(1e-9,s.d[i+1]-s.d[i]); return s.p[i].lerp(s.p[i+1],u)
    def head(s,d): a=s.at(d+.12)-s.at(d-.12); return math.atan2(a.x,-a.y)      # 0 looks toward -y
def frame3(a,n): a=a.normalized(); n=(n-a*n.dot(a)).normalized(); return Matrix((a,n,a.cross(n))).transposed()
class Base:
    def __init__(s,name,pos=(0,0),face=0,scale=1,ground=None,seed=None):
        s.name=name; s.rig,s.col=bring(name); s.scale=scale; s.ground=ground or (lambda x,y:0); s.seed=seed if seed is not None else random.randrange(999); s.path=Path([pos]); s.dist=Track(0.0); s.face=Track(float(face)); s.walks=False; s.follow=True; s.tr={}; s.fix=None; s.lift=Track(0.0); s.move=Track((0.,0.,0.))
        s.rest={b.name:b.matrix_local.to_3x3() for b in s.rig.data.bones}; s.H={b.name:b.head_local.copy() for b in s.rig.data.bones}; s.T={b.name:b.tail_local.copy() for b in s.rig.data.bones}; s.par={b.name:(b.parent.name if b.parent else None) for b in s.rig.data.bones}; s.items=[]
    def walk(s,pts,t0,t1,ease_in=.0,ease_out=.0,start=0):
        """Walks through the points between two moments"""
        s.path=Path(pts); s.walks=True; n=40; s.dist=Track(start*s.path.len)
        w=[]; 
        for i in range(n+1):
            u=i/n; v=1
            if ease_in and u<ease_in: v=ease(u/ease_in)
            if ease_out and u>1-ease_out: v=min(v,ease((1-u)/ease_out))
            w.append(max(v,.0))
        c=np.concatenate([[0],np.cumsum([(a+b)/2 for a,b in zip(w,w[1:])])]); c/=c[-1]; s.curve=(t0,t1,c*(1-start)*s.path.len+start*s.path.len); return s
    def d(s,t):
        if not s.walks: return 0
        t0,t1,c=s.curve; return float(np.interp((t-t0)/(t1-t0)*(len(c)-1),np.arange(len(c)),c))
    def key(s,t,**k):
        for n,v in k.items():
            if n in('face','lift','move'): getattr(s,n).key(t,v)
            else: s.tr[n].key(t,v)
        return s
    def place(s,t):
        if s.fix: p,h=s.fix(t); return V(p),h+math.radians(s.face.at(t)),0
        d=s.d(t); p=s.path.at(d) if s.walks else s.path.p[0]; h=(s.path.head(d) if s.walks else 0)+math.radians(s.face.at(t)); m=s.move.at(t); return V((p.x+m[0],p.y+m[1],s.ground(p.x+m[0],p.y+m[1])+m[2])),h,d
    def foot(s,d,stride,phase,duty,fwd,side):
        """Where a foot is, in the world: still while it is down, then a step"""
        q=d/stride-phase; k=math.floor(q); u=q-k
        def spot(kk): dd=(kk+phase+duty/2)*stride; p=s.path.at(dd); h=s.path.head(dd)+math.radians(0); f=V((math.sin(h),-math.cos(h),0)); r=V((math.cos(h),math.sin(h),0)); w=p+f*fwd+r*side; return V((w.x,w.y,s.ground(w.x,w.y))),h
        a,h=spot(k)
        if u<duty: return a,0,u/duty,h
        b,_=spot(k+1); v=(u-duty)/(1-duty); return a.lerp(b,ease(v)*.7+v*.3),math.sin(math.pi*v),1+v,h
    def solve(s,G,P,a,b,c,S,target,pole,rn=None):
        """Bends a limb (a then b) so its end c reaches the target"""
        L1=(s.H[b]-s.H[a]).length; L2=(s.H[c]-s.H[b]).length; t=target-S; l=max(abs(L1-L2)+.002,min(t.length,(L1+L2)*.9995)); t=t.normalized(); x=(L1*L1-L2*L2+l*l)/(2*l); h=math.sqrt(max(0,L1*L1-x*x)); p=(pole-t*pole.dot(t)).normalized(); E=S+t*x+p*h; W=S+t*l
        d1=s.H[b]-s.H[a]; d2=s.H[c]-s.H[b]; n0=rn or d1.cross(d2); n1=t.cross(p)*(1 if rn is None else 1); n1=(E-S).cross(W-E) if h>1e-3 else n1
        if rn is not None and n1.dot(n1)<1e-12: n1=t.cross(p)
        G[a]=frame3(E-S,n1)@frame3(d1,n0).transposed(); G[b]=frame3(W-E,n1)@frame3(d2,n0).transposed(); P[a]=S; P[b]=E; P[c]=W; return E,W
    def flush(s,rows,roots):
        """rows: for each frame, bone -> turn from rest; written as keys"""
        n=len(rows); s.rig.rotation_mode='XYZ'
        for b in rows[0][0]:
            q=np.empty((n,4),np.float32); last=None; R=s.rest[b]; p=s.par[b]; pb=s.rig.pose.bones[b]; pb.rotation_mode='QUATERNION'
            for i,(G,_) in enumerate(rows):
                pp=p
                while pp and pp not in G: pp=s.par[pp]
                g=(G[pp].transposed() if pp else Matrix.Identity(3))@G[b]; x=(R.transposed()@g@R).to_quaternion()
                if last and last.dot(x)<0: x=-x
                last=x; q[i]=x
            bake(s.rig,f'pose.bones["{b}"].rotation_quaternion',q)
        for b in roots:
            a=np.array([tuple(s.rest[b].transposed()@r[1][b]) for r in rows],np.float32); bake(s.rig,f'pose.bones["{b}"].location',a)
class Person(Base):
    """Points for hands are in the person's own space: x to their left, -y in front, z up, in metres."""
    REST=dict(lh=(.30,-.06,.72),rh=(-.30,-.06,.72),lp=(.7,.7,-.4),rp=(-.7,.7,-.4),head=(0.,0.,0.),spine=(0.,0.,0.),hips=(0.,0.,0.),turn=0.,crouch=0.,kneel=0.,sit=0.,smile=.45,brow=0.,frown=0.,wide=0.,open=0.,shut=0.,grip=.35,lgrip=None,sad=0.,look=None,lw=0.,rw=0.,knee1=0.,astride=0.)
    def __init__(s,name,pos=(0,0),face=0,**k):
        super().__init__(name,pos,face,**k); h=s.H['head'].z/1.416; s.k=h; s.tr={n:Track(v) for n,v in s.REST.items() if v is not None}; s.tr['lgrip']=Track(.35)
        for n in('lh','rh'): v=s.REST[n]; s.tr[n]=Track(tuple(q*h for q in v))
        s.lookat=[]; s.speech=[]; s.stride=1.15*h; s.lag=.0; s.body=[o for o in s.col.objects if o.name.split('.')[1:2]==['body']][0]; s.headscale=s.rig.pose.bones['head'].scale[0]; s.idle=1; s.hold={}
    def look(s,t,target,dur=.6):                     # a point in the world, a person, or None to look ahead
        s.lookat.append((t,target,dur)); return s
    def pose(s,t,name,**o):
        P=dict(stand={},pray=dict(lh=(.045,-.25,1.08),rh=(-.045,-.25,1.08),head=(16.,0.,0.),lp=(1,.3,-.8),rp=(-1,.3,-.8),grip=.0,lgrip=.0),cradle=dict(lh=(-.10,-.27,1.00),rh=(.12,-.26,.96),lp=(1,.2,-.7),rp=(-1,.2,-.7),head=(24.,8.,0.)),chest=dict(lh=(.14,-.22,1.00),rh=(-.11,-.21,1.13),lp=(1,.2,-.8),rp=(-1,.2,-.8)),
         open=dict(lh=(.42,-.32,1.08),rh=(-.42,-.32,1.08),grip=.1,lgrip=.1),praise=dict(lh=(.38,-.22,1.72),rh=(-.38,-.22,1.72),grip=.05,lgrip=.05,head=(-18.,0.,0.),lp=(1,.3,-.5),rp=(-1,.3,-.5)),point=dict(rh=(-.22,-.62,1.32),grip=.7),staff=dict(rh=(-.34,-.34,1.12),grip=1.),rein=dict(lh=(.38,-.12,1.0),lgrip=1.,rh=(-.32,-.10,.78)),
         kneel=dict(kneel=1.),down=dict(kneel=0.,sit=0.,crouch=0.),sit=dict(sit=1.),hipshands=dict(lh=(.24,-.05,.98),rh=(-.24,-.05,.98),lp=(1,.5,0),rp=(-1,.5,0)))[name]
        for n,v in {**P,**o}.items():
            if n in('lh','rh') and n in P and n not in o: v=tuple(q*s.k for q in v)
            s.tr[n].key(t,v)
        return s
    def say(s,t,file,loud=1): s.speech.append((t,file,loud)); return s
    def run(s,n,others=()):
        rows=[]; Ls=(s.H['lowerleg01.L']-s.H['upperleg01.L']).length+(s.H['foot.L']-s.H['lowerleg01.L']).length; Lth=(s.H['lowerleg01.L']-s.H['upperleg01.L']).length; ank=s.H['foot.L'].z; loc=np.empty((n,3)); rot=np.empty((n,3)); hipz=s.H['root'].z; X=V((1,0,0)); face={k:np.zeros(n,np.float32) for k in('blink','smile','open','brow','frown','wide','inner','sadm')}; env=s.voice(n); rnd=random.Random(s.seed); bl=[]; t=rnd.random()*3+.4
        while t<n/FPS: bl.append(t); t+=1.6+rnd.random()*3.4 if rnd.random()>.12 else .3
        s.world=[]; s.hands=dict(L=[],R=[],chest=[],head=[])
        for i in range(n):
            t=i/FPS; g={k:v.at(t) for k,v in s.tr.items()}; pos,head,d=s.place(t); v=(s.d(t+.04)-s.d(t-.04))/.08; go=min(1,abs(v)/.35) if s.walks else 0; head+=math.radians(g['turn']); Rw=Matrix.Rotation(head,3,'Z'); inv=Rw.transposed(); sc=s.scale; G={};P={}; stride=s.stride*sc*max(.55,min(1.7,.55+.42*abs(v)/sc)) if False else s.stride*sc
            ph=d/stride*2*math.pi; run=min(1,max(0,(abs(v)/sc-1.7)/1.2)); br=math.sin(t*1.55+s.seed)*s.idle; kn,sit,k1=g['kneel'],g['sit'],g['knee1']
            drop=(hipz-(Lth+.075))*kn+(hipz-g_sit(s))*max(sit,g['astride'])+(hipz-(Lth+.06))*k1+g['crouch']; bob=go*(-.022*math.cos(2*ph)-.012)*(1+run); sway=V((.018*math.sin(ph)*go+.010*wob(t,s.seed,.23)*s.idle*(1-go),0,0)); hp=V(g['hips']); off=V((0,0,-drop+bob))+sway+hp
            lean=math.radians(4*go+9*run); sp=[math.radians(a) for a in g['spine']]; tw=.10*math.sin(ph)*go; G['root']=(Matrix.Rotation(-tw*.6,3,'Z')@Matrix.Rotation(lean*.5+ (math.radians(5)*kn),3,'X')); rootp=s.H['root']+off; P['root']=rootp
            for j,b in enumerate(('spine05','spine04','spine03','spine02','spine01')): f=(j+1)/5; G[b]=Matrix.Rotation(sp[2]*f+tw*f*.9,3,'Z')@Matrix.Rotation(sp[1]*f+.012*wob(t+9,s.seed,.3)*s.idle,3,'Y')@Matrix.Rotation(sp[0]*f+lean*(.5+.5*f)+.010*br*f,3,'X')
            chain=['root','spine05','spine04','spine03','spine02','spine01','neck01']
            def at(b):                               # where a joint is now
                if b in P: return P[b]
                p=s.par[b]; q=p
                while q not in G: q=s.par[q]
                P[b]=at(p)+G[q]@(s.H[b]-s.H[p]); return P[b]
            # looking
            hd=[math.radians(a) for a in g['head']]; want=None
            for (t0,tg,du) in s.lookat:
                if t>=t0:
                    if tg is None: w=None
                    else: q=V(tg(t) if callable(tg) else tg); e=inv@((q-pos)/sc); c=e-(at('head')+V((0,-.05,.10))); w=(math.atan2(c.x,-c.y),math.atan2(c.z,math.hypot(c.x,c.y)))
                    u=ease(min(1,(t-t0)/du)); w=w or (0,0); want=(want or (0,0)); want=tuple(a+(b-a)*u for a,b in zip(want,w))
            yaw,pit=want or (0,0); yaw=max(-1.25,min(1.25,yaw)); pit=max(-.7,min(.6,pit)); G['spine01']=Matrix.Rotation(yaw*.18,3,'Z')@G['spine01']; yaw+=hd[1]+.03*wob(t+3,s.seed,.4)*s.idle; pit-=hd[0]-.02*wob(t+5,s.seed,.35)*s.idle; b0=G['spine01']
            talk=env[i]; nod=.05*talk*math.sin(t*5.1)+.03*talk
            for j,b in enumerate(('neck01','neck02','neck03','head')): f=(j+1)/4; G[b]=(Matrix.Rotation(yaw*f*.92,3,'Z')@Matrix.Rotation(hd[2]*f,3,'Y')@Matrix.Rotation(-pit*f+nod*f-(sp[0]*.75 if g['kneel']<.01 else sp[0]*.75)*(1-0)*f*0,3,'X')).lerp(b0,.0) if False else Matrix.Rotation(yaw*f*.92,3,'Z')@Matrix.Rotation(hd[2]*f+.02*wob(t+1,s.seed,.3)*s.idle,3,'Y')@Matrix.Rotation((-pit+nod)*f+sp[0]*.35*(1-f)+lean*.5*(1-f),3,'X')
            for q in('spine01','neck01','head'): at(q)
            # arms
            a,b=V(g['lh']),V(g['rh']); palm=ease(max(0,min(1,(.20-(a.x-b.x)/s.k)/.08)))*max(0,min(1,(.12-abs(a.z-b.z)/s.k)/.06))*max(0,min(1,(min(a.z,b.z)/s.k-.90)/.08))   # hands that meet are laid palm to palm
            if palm>0: a.x=max(a.x,a.x+(.048*s.k-a.x)*palm); b.x=min(b.x,b.x+(-.048*s.k-b.x)*palm); g['lh'],g['rh']=a,b
            for sd,nm,m in(('L','l',1),('R','r',-1)):
                sh=.10*max(0,g[nm+'h'][2]/s.k-1.25)/.4; G['clavicle.'+sd]=Matrix.Rotation(-m*sh*2.2,3,'Y')@G['spine01']; S=at('upperarm01.'+sd); h=V(g[nm+'h']); chest=G['spine02']; base=V((0,s.H['spine02'].y,s.H['spine02'].z)); tg=s.hold.get(nm)
                if tg: w=tg(t); T=inv@((w-pos)/sc)
                else:
                    T=at('spine02')+chest@(h-base) if h.z>.55*s.k or kn+sit>.2 else at('spine02')+chest@(h-base); swing=math.sin(ph+(math.pi if m>0 else 0))*go*(.20+.12*run)*(1 if h.z<.85*s.k else .12); T=T+V((0,-swing,abs(swing)*.18+.16*run*(h.z<.85*s.k)))+V((.012*wob(t,s.seed+m,.4),.012*wob(t+7,s.seed+m,.4),.010*br+.012*talk*math.sin(t*4+m)))*s.idle
                E,W=s.solve(G,P,'upperarm01.'+sd,'lowerarm01.'+sd,'wrist.'+sd,S,T,V(g[nm+'p'])); G['wrist.'+sd]=Matrix.Rotation(math.radians(g[nm+'w']),3,(W-E).normalized())@G['lowerarm01.'+sd]
                if palm>.01 and not tg: G['wrist.'+sd]=G['wrist.'+sd].to_quaternion().slerp((G['spine01']@s.upright(sd,m)).to_quaternion(),palm).to_matrix()
            # legs
            for sd,m in(('L',1),('R',-1)):
                S=at('upperleg01.'+sd); side=.095*s.k
                if s.walks and go>.0 or (s.walks and kn+sit+k1<.01):
                    w,up,u,h=s.foot(d,stride,0 if m>0 else .5,.60-.18*run,0,m*side*sc); e=inv@((w-pos)/sc); T=V((e.x,e.y+s.H['foot.L'].y,e.z+ank+up*(.10+.16*run))); fp=(-.35 if u<=.2 else 0)*(1-u/.2 if u<=.2 else 0)+(.55*max(0,(u-.72)/.28) if u<=1 else .55*max(0,1-(u-1)*1.6)-.30*max(0,(u-1.6)/.4)); fw=h-head
                else: T=V((m*side,s.H['foot.L'].y,ank)); fp=0; fw=m*.12
                kt=V((m*side*1.25,s.H['foot.L'].y+Lth*.98,.075)); st=V((m*side*1.3,-.40*s.k,ank)); kn_=max(kn,k1 if m<0 else 0); T=T.lerp(kt,kn_).lerp(st,sit)
                if g['astride']: T=T.lerp(V((m*.36*s.k,-.10,ank+.02)),g['astride'])
                if k1 and m>0: T=T.lerp(V((m*side,-.30*s.k,ank)),k1)
                s.solve(G,P,'upperleg01.'+sd,'lowerleg01.'+sd,'foot.'+sd,S,T,V((m*(.12+1.6*g['astride']),-1,.4*kn_)),rn=V((1,0,0))*1.0); G['foot.'+sd]=Matrix.Rotation(fw,3,'Z')@Matrix.Rotation(fp+1.25*kn_,3,'X')
            for sd,gr in(('L',g['lgrip']),('R',g['grip'])):
                m=1 if sd=='L' else -1; hd_=(s.H['wrist.'+sd]-s.H['lowerarm01.'+sd]).normalized(); ax=(s.H['finger2-1.'+sd]-s.H['finger5-1.'+sd]).normalized(); GW=G['wrist.'+sd]
                for f in(2,3,4,5):
                    acc=0
                    for j in(1,2,3): acc+=gr*(1.15 if j>1 else .95)+.06*(f-2)*gr; G[f'finger{f}-{j}.{sd}']=GW@Matrix.Rotation(-acc*m if True else acc,3,ax*m)
                for j in(1,2,3): G[f'finger1-{j}.{sd}']=GW@Matrix.Rotation(gr*.22*j*m,3,hd_)
            [s.hands[q].append((P['wrist.'+q].copy(),G['wrist.'+q].copy(),pos+V((0,0,s.lift.at(t))),head)) for q in 'LR']; [s.hands[a].append((P[b].copy(),G[b].copy(),pos+V((0,0,s.lift.at(t))),head)) for a,b in(('chest','spine01'),('head','head'))]; at('spine01'); rows.append((G,{'root':off})); loc[i]=pos+V((0,0,s.lift.at(t))); rot[i]=(0,0,head); s.world.append((pos.copy(),head))
            b=max([max(0,1-abs(t-x)/.085) for x in bl]+[g['shut']]); face['blink'][i]=max(ease(b),.2*(1-min(1,g['wide']))); face['open'][i]=max(g['open'],talk*.55); face['smile'][i]=g['smile']*(1-.35*talk); face['brow'][i]=1.5*g['brow']+.5*talk*max(0,math.sin(t*2.3+s.seed)); face['frown'][i]=g['frown']; face['wide'][i]=g['wide']; face['inner'][i]=2*(1-min(1,g['frown']))+1.2*g['sad']+.6*g['brow']; face['sadm'][i]=g['sad']*.6
        s.flush(rows,['root']); s.rig.scale=(s.scale,)*3; bake(s.rig,'location',loc.astype(np.float32)); bake(s.rig,'rotation_euler',rot.astype(np.float32)); kb=s.body.data.shape_keys
        for nm,ks in dict(blink=('eye-left-closure','eye-right-closure'),smile=('mouth-corner-puller',),open=('mouth-open',),brow=('eyebrows-left-up','eyebrows-right-up'),frown=('eyebrows-left-down','eyebrows-right-down'),wide=('eye-left-opened-up','eye-right-opened-up'),inner=('eyebrows-left-inner-up','eyebrows-right-inner-up'),sadm=('mouth-depression',)).items():
            for k in ks:
                if k in kb.key_blocks: [setattr(c.data.shape_keys.key_blocks[k],'slider_max',4) for c in list(s.rig.children) if c.type=='MESH' and c.data.shape_keys and k in c.data.shape_keys.key_blocks]; bake(kb,f'key_blocks["{k}"].value',np.clip(face[nm],0,3.5))
        s.carry(n)
        return s
    def upright(s,sd,m):
        h=(s.H['finger3-1.'+sd]-s.H['wrist.'+sd]).normalized(); a=s.H['finger2-1.'+sd]-s.H['finger5-1.'+sd]; a=(a-h*a.dot(h)).normalized(); th=V((-m*.10,-.42,.90)).normalized(); ta=V((0,1,0)); ta=(ta-th*ta.dot(th)).normalized()
        f=lambda x,y:Matrix((x,y,x.cross(y))).transposed(); return f(th,ta)@f(h,a).transposed()
    def voice(s,n):
        e=np.zeros(n+2)
        if s.speech:
            import wave
            for t,f,l in s.speech:
                a=np.load(K+'say/'+f.replace('.flac','.npy')); i0=int(t*FPS)
                for j,x in enumerate(a):
                    if 0<=i0+j<n: e[i0+j]=max(e[i0+j],x*l)
        return e
    def give(s,ob,side='R',up=False,loc=(0,0,0),rot=(0,0,0),sway=.05,fn=None):
        """Puts a thing in a hand. Its own z runs across the fist, from the little finger to the thumb, and its y along the fingers. up: it stays upright, like a staff"""
        s.items.append((ob,side,up,V(loc),Euler([math.radians(a) for a in rot]).to_matrix(),sway,fn)); return ob
    def carry(s,n):
        for ob,sd,up,loc,rot,sway,fn in s.items:
            if sd in('chest','head'):                # wings, crowns and helmets
                L=np.empty((n,3),np.float32); Q=np.empty((n,4),np.float32); last=None; b={'chest':'spine01','head':'head'}[sd]
                for i in range(n):
                    W,G,pos,h=s.hands[sd][i]; T=Matrix.Rotation(h,3,'Z')@G; q=(T@(fn(i/24) if fn else Matrix.Identity(3))@rot).to_quaternion(); q=-q if last and last.dot(q)<0 else q; last=q; k=s.headscale if sd=='head' else 1; L[i]=pos+Matrix.Rotation(h,3,'Z')@(W*s.scale)+T@((loc-s.H[b])*k*s.scale); Q[i]=q
                ob.rotation_mode='QUATERNION'; ob.scale=(s.scale*(s.headscale if sd=='head' else 1)*ob.get('sz',1),)*3; bake(ob,'location',L); bake(ob,'rotation_quaternion',Q); continue
            H=s.H; w=H['wrist.'+sd]; y=(H['finger3-1.'+sd]-w).normalized(); z=(H['finger2-1.'+sd]-H['finger5-1.'+sd]); z=(z-y*z.dot(y)).normalized(); F=Matrix((y.cross(z),y,z)).transposed(); L=np.empty((n,3),np.float32); Q=np.empty((n,4),np.float32); last=None
            for i in range(n):
                W,G,pos,h=s.hands[sd][i]; Rw=Matrix.Rotation(h,3,'Z'); T=Rw@G@F; p=pos+Rw@(W*s.scale)+T@(V((-.02 if sd=='R' else .02,.075,0))*s.scale*s.k)
                if up: T=Matrix.Rotation(h,3,'Z')@Matrix.Rotation(sway*math.sin(i/24*2+s.seed)*.4+sway,3,'X')
                q=(T@rot).to_quaternion(); q=-q if last and last.dot(q)<0 else q; last=q; L[i]=p+T@(loc*s.scale); Q[i]=q
            ob.rotation_mode='QUATERNION'; ob.scale=(s.scale*ob.get('sz',1),)*3; bake(ob,'location',L); bake(ob,'rotation_quaternion',Q)
def g_sit(s): return .43*s.k
class Beast(Base):
    REST=dict(head=(0.,0.,0.),neck=0.,tail=0.,ear=0.,jaw=0.,shut=0.,hips=(0.,0.,0.),sit=0.,lie=0.,trunk=0.)
    GAIT=dict(walk=((0,.5,.75,.25),.64),trot=((0,.5,.5,0),.48),run=((0,.12,.55,.67),.34))
    def __init__(s,name,pos=(0,0),face=0,gait='walk',**k):
        super().__init__(name,pos,face,**k); s.tr={n:Track(v) for n,v in s.REST.items()}; s.gait=gait; s.lookat=[]; h=s.H['f1.L'].z; s.stride=h*(1.35 if gait=='walk' else 1.9 if gait=='trot' else 2.6); s.eyes=[o for o in s.col.objects if '.lid' in o.name]; s.graze=0
    def look(s,t,target,dur=.8): s.lookat.append((t,target,dur)); return s
    def run(s,n):
        rows=[]; loc=np.empty((n,3)); rot=np.empty((n,3)); ph0,duty=s.GAIT[s.gait]; s.world=[]; X=V((1,0,0)); has=s.H
        for i in range(n):
            t=i/FPS; g={k:v.at(t) for k,v in s.tr.items()}; pos,head,d=s.place(t); v=(s.d(t+.04)-s.d(t-.04))/.08 if s.walks else 0; go=min(1,abs(v)/.25); Rw=Matrix.Rotation(head,3,'Z'); inv=Rw.transposed(); sc=s.scale; st=s.stride*sc; ph=d/st*2*math.pi; G={};P={}; Hz=has['f1.L'].z
            f=V((math.sin(head),-math.cos(head),0)); y0,y1=has['f4.L'].y,has['h4.L'].y; gz=s.ground(pos.x,pos.y); zf=s.ground(*(pos-f*y0*sc)[:2]); zb=s.ground(*(pos-f*y1*sc)[:2]); slope=math.atan2(zf-zb,(y1-y0)*sc); mid=(zf+zb)/2; br=math.sin(t*1.7+s.seed)
            leap=(.05*math.sin(2*ph) if s.gait=='run' else 0)*go; bob=Hz*(.012*math.cos(2*ph)*go)+Hz*leap; pitch=-slope+(.09*math.sin(ph+.8)*go if s.gait=='run' else .012*math.sin(2*ph)*go); lie=g['lie']; off=V((0,0,bob-Hz*.62*lie-Hz*.03*(s.gait=='run')))+V(g['hips'])+V((0,0,.004*br*Hz)); G['hips']=Matrix.Rotation(pitch,3,'X')@Matrix.Rotation(.02*math.sin(ph)*go,3,'Y'); G['chest']=Matrix.Rotation(.03*math.sin(ph)*go,3,'Z')@G['hips']; P['hips']=has['hips']+off
            def at(b):
                if b in P: return P[b]
                p=s.par[b]; q=p
                while q not in G: q=s.par[q]
                P[b]=at(p)+G[q]@(has[b]-has[p]); return P[b]
            hd=[math.radians(a) for a in g['head']]; want=(0,0)
            for (t0,tg,du) in s.lookat:
                if t>=t0:
                    if tg is None: w=(0,0)
                    else: q=V(tg(t) if callable(tg) else tg); e=inv@((q-pos)/sc)-at('head'); w=(math.atan2(e.x,-e.y),math.atan2(e.z,math.hypot(e.x,e.y))*.6)
                    u=ease(min(1,(t-t0)/du)); want=tuple(a+(b-a)*u for a,b in zip(want,w))
            yaw=max(-1,min(1,want[0]))+hd[1]+.10*wob(t,s.seed,.25); pit=max(-.6,min(.5,want[1]))-hd[0]+.05*wob(t+4,s.seed,.3)+.035*math.sin(2*ph+.6)*go; nk=math.radians(g['neck'])
            G['neck1']=Matrix.Rotation(yaw*.3,3,'Z')@Matrix.Rotation(nk*.6-pit*.25,3,'X')@G['chest']; G['neck2']=Matrix.Rotation(yaw*.6,3,'Z')@Matrix.Rotation(nk-pit*.5,3,'X')@G['chest']; G['head']=Matrix.Rotation(yaw,3,'Z')@Matrix.Rotation(hd[2],3,'Y')@Matrix.Rotation(nk*.55-pit,3,'X'); G['jaw']=G['head']@Matrix.Rotation(math.radians(g['jaw']),3,'X')
            for m,sd in((1,'L'),(-1,'R')):
                fl=max(0,1-abs(((t*.7+s.seed*.37+m*.2)%3.1)-.2)/.14)
                if 'ear.'+sd in has: G['ear.'+sd]=G['head']@Matrix.Rotation(m*(.10*math.sin(t*1.3+s.seed)+.35*fl*(.3 if s.name=='elephant' else 1))+ (m*.28*math.sin(t*1.9+s.seed) if s.name=='elephant' else 0),3,'Z')@Matrix.Rotation(math.radians(g['ear']),3,'X')
            tw=.30*math.sin(t*2.1+s.seed)*(.5+.5*math.sin(t*.6+s.seed)); G['tail1']=G['hips']@Matrix.Rotation(tw,3,'Y')@Matrix.Rotation(math.radians(g['tail']),3,'X'); G['tail2']=G['hips']@Matrix.Rotation(tw*1.9,3,'Y')@Matrix.Rotation(math.radians(g['tail'])*1.5,3,'X')
            for j in range(1,7):
                if f'trunk{j}' in has: G[f'trunk{j}']=G['head']@Matrix.Rotation((.05*math.sin(t*1.2+j*.6+s.seed)+math.radians(g['trunk'])*.28)*j,3,'X')@Matrix.Rotation(.035*math.sin(t*.9+j*.5+s.seed)*j,3,'Y')
            for li,(k,m) in enumerate((('f',1),('f',-1),('h',1),('h',-1))):
                sd='.L' if m>0 else '.R'; a,b,c,e4=[f'{k}{j}{sd}' for j in(1,2,3,4)]; S=at(a); rf=has[e4]
                if s.walks: w,up,u,h=s.foot(d,st,ph0[li],duty,-rf.y*sc,rf.x*sc); q=inv@((w-pos)/sc); T=V((q.x,q.y,q.z+rf.z+up*Hz*(.13 if s.gait=='walk' else .22))); toe=.5*max(0,(u-.75)/.25) if u<=1 else .9*max(0,1-(u-1)*1.1)
                else: w=V((rf.x,rf.y,0)); q=s.ground(*(pos+Rw@(w*sc))[:2]); T=V((rf.x,rf.y,rf.z+(q-pos.z)/sc)); toe=0
                T.z+=0 if s.walks else 0
                if lie: T=T.lerp(V((rf.x*1.1,rf.y+(-Hz*.30 if k=='f' else -Hz*.28),rf.z)),lie)
                x=(T.y-rf.y-off.y); sw=max(-.7,min(.7,-x/Hz*(.55 if k=='f' else .75)))+(-.55 if k=='f' else -.9)*lie*(1 if k=='f' else 1); G[a]=Matrix.Rotation(-sw if False else sw*-1,3,'X')@G['chest' if k=='f' else 'hips']; E=S+G[a]@(has[b]-has[a]); s.solve(G,P,b,c,e4,E,T,V((0,-1 if k=='f' else 1,.05)),rn=V((1,0,0))); G[e4]=Matrix.Rotation(toe*(.25 if s.name=='elephant' else 1),3,'X')
            rows.append((G,{'hips':G['hips'].transposed()@off if False else off})); loc[i]=V((pos.x,pos.y,mid if s.follow else pos.z))+V((0,0,s.lift.at(t))); rot[i]=(0,0,head); s.world.append((V(loc[i]),head)); 
            if s.follow and not s.walks: pass
        s.flush(rows,['hips']); s.rig.scale=(s.scale,)*3; bake(s.rig,'location',loc.astype(np.float32)); bake(s.rig,'rotation_euler',rot.astype(np.float32)); return s
