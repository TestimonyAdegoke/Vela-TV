"""David and Goliath: one function for each shot"""
from christmas import *
from noah import meadow,dress,GRASS,ease3,CLEAR,GOLD,GREY,peak
from sets import *
import sets as S, rig as R
N=S.N
BRZ=lambda c='#b5803c':flat(c,.32,metal=.9)
G=1.62                                               # how big Goliath is beside everyone else
def ell(o,sx,sy): 
    for v in o.data.vertices: v.co.x*=sx; v.co.y*=sy
    return o
def helmet(p,col='#b5803c',crest=None,size=1,wear=True):
    h=p.H['head']; z=p.H['eye.L'].z-h.z if 'eye.L' in p.H else .11; r=.118*size
    o=lathe([(r*1.02,-.015),(r*1.06,.0),(r*1.02,.02),(r*.98,.05),(r*.84,.092),(r*.56,.125),(r*.25,.142),(0,.147)],BRZ(col),seg=40,name='helm'); ell(o,.88,1.10); P=[o]
    a=lathe([(r*1.09,-.02),(r*1.12,.0),(r*1.09,.02)],BRZ('#d8a850'),seg=40,name='rim'); ell(a,.88,1.10); P.append(a)
    if crest:
        v=[];f=[]
        for i in range(17): t=i/16; q=math.pi*(.02+.96*t); y=-math.cos(q)*r*1.05; zz=math.sin(q)*.145; k=.055*math.sin(q)**.5+.012; v+=[(-.012,y,zz),(.012,y,zz),(.016,y*1.3,zz+k),(-.016,y*1.3,zz+k)]
        for i in range(16): b=i*4; f+=[(b,b+4,b+5,b+1),(b+1,b+5,b+6,b+2),(b+2,b+6,b+7,b+3),(b+3,b+7,b+4,b)]
        P.append(mesh('crest',v,f,flat(crest,.9)))
    for m in(-1,1): P.append(box(.012,.055,.10,(m*r*.90,-.045,-.055),BRZ(col),bev=.008))
    for q in P[1:]: q.parent=o
    if wear: p.give(o,'head',loc=(0,h.y-.012,h.z+z+.045))
    return o
def plate(p,col='#a8743a',w=1.0,skirt=True):
    H=p.H; z0=H['spine04'].z-.02; z1=H['neck01'].z-.045; h=z1-z0; y=H['spine02'].y-.01; W=.175*w; o=lathe([(W*1.06,0),(W*1.06,h*.25),(W*1.13,h*.55),(W*1.10,h*.78),(W*.80,h*.95),(W*.52,h*1.0)],BRZ(col),seg=44,name='plate'); ell(o,1.02,.86); o.modifiers.new('s','SOLIDIFY').thickness=.012; Q=[]
    for i in range(3): rr=W*(1.075,1.10,1.145)[i]; zq=h*(.02,.28,.52)[i]; a=lathe([(rr-.012,zq-.010),(rr+.010,zq),(rr-.012,zq+.010)],BRZ('#d8a850'),seg=44,name='trim'); ell(a,1.02,.86); Q.append(a)
    if skirt:
        for i in range(16): a=i/16*6.283; b=box(.058*w,.012,.17,(math.cos(a)*W*1.09,math.sin(a)*W*.95,-.075),flat('#6a4326',.7),rot=(0,0,a+math.pi/2),bev=.004); s_=box(.03*w,.016,.03,(math.cos(a)*W*1.125,math.sin(a)*W*.98,-.12),BRZ('#d8a850'),rot=(0,0,a+math.pi/2),bev=.004); Q+=[b,s_]
    for q in Q: q.parent=o
    p.give(o,'chest',loc=(0,y,z0)); return o
def spear(p,side='R',L=1.15,up=.95,th=.016):
    st=pole((0,0,-L),(0,0,up),th,BEAM('#a87c50'),th*.9); t=lathe([(th*.9,0),(th*1.5,.02),(.028,.07),(.02,.15),(0,.24)],flat('#c8ccd2',.25,metal=.95),(0,0,up)); ell(t,1,.35); t.parent=st; p.give(st,side,up=True); return st
def shield(p,side='L',r=.30,col='#8a3a2c',up=True):
    o=lathe([(0,.07),(r*.22,.062),(r*.24,.045),(r*.6,.035),(r*.93,.0),(r,-.004),(r*1.02,-.015),(r*.98,-.02),(0,.02)],flat(col,.55),seg=48,name='shield'); q=lathe([(r*.92,.004),(r*1.03,.004),(r*1.04,-.012),(r*.95,-.018)],BRZ(),seg=48); q.parent=o; b=lathe([(0,.10),(r*.12,.085),(r*.22,.055),(r*.24,.045)],BRZ(),seg=32); b.parent=o
    for i in range(12): a=i*.5236; bpy.ops.mesh.primitive_uv_sphere_add(radius=r*.035,location=(math.cos(a)*r*.75,math.sin(a)*r*.75,.022),segments=10,ring_count=6); e=bpy.context.object; e.data.materials.append(BRZ()); e.parent=o
    g=bpy.data.objects.new('sh',None); link(g); o.parent=g; o.rotation_euler=(math.pi/2,0,0); o.location=(0,-.10,0); p.give(g,side,up=True,sway=.0); return g
def guard(s,nm,pos,face,h,arm=True,crest='#b03a2c',col='#8a3a2c',**k):
    p=s.person(nm,pos,face,ground=h,**k); helmet(p,crest=crest); plate(p,'#a87038',1.24); p.pose(0,'staff',lh=(.27,-.30,1.02),lgrip=1.); 
    if arm: spear(p); shield(p,col=col)
    return p
def crowd(pts,cols,seed=1,spears=True):
    """An army far away: simple standing figures"""
    r=random.Random(seed); kinds=[]
    for i,c in enumerate(cols):
        b=lathe([(.24,0),(.20,.35),(.17,.75),(.155,.95),(.20,1.25),(.17,1.40),(.07,1.47),(.06,1.50)],flat(c,.9),seg=14,name='man'); Q=[lathe([(0,1.46),(.07,1.50),(.095,1.60),(.08,1.70),(0,1.75)],flat('#9a6a4a',.7),seg=12),lathe([(.11,1.62),(.10,1.70),(.06,1.78),(0,1.81)],BRZ('#b08040'),seg=14)]
        for m in(-1,1): Q.append(pole((m*.19,0,1.36),(m*.27,-.14,.98),.055,flat(c,.9),.045,seg=8))
        if spears: Q.append(pole((-.29,-.17,0),(-.29,-.17,2.25),.016,flat('#7a5636',.8),seg=6)); q=lathe([(0,.05),(.27,.03),(.29,0),(0,0)],flat(('#8a3a2c','#3a5a7a','#a8782c')[i%3],.6),(.24,-.24,1.02),seg=20); q.rotation_euler=(math.pi/2,0,0); Q.append(q)
        bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in Q+[b]]; bpy.context.view_layer.objects.active=b; bpy.ops.object.join(); kinds.append(bpy.context.object)
    for i,k in enumerate(kinds): scatter(k,[p for j,p in enumerate(pts) if j%len(kinds)==i],'army')
def rank(x0,x1,y,h,n,face,seed=1,rows=3,gap=1.3):
    r=random.Random(seed); return [(x0+(x1-x0)*(i+.5*(j%2))/n+r.uniform(-.2,.2),y+j*gap+r.uniform(-.25,.25),h(x0+(x1-x0)*(i+.5*(j%2))/n,y+j*gap)-.03,r.uniform(.94,1.06),face+r.uniform(-.2,.2)) for j in range(rows) for i in range(n)]
def tent(x,y,z,s=1,col=('#c9b48c','#8f3e2d'),turn=0):
    g=lathe([(1.7,0),(1.62,.9),(1.75,1.0),(.12,2.6),(.05,2.75),(0,2.8)],None,seg=48); g.data.materials.append(S.Pp.cloth_mat('tent',*col,scale=3,stripes=1.6)); g.data.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([c for v in g.data.vertices for c in(math.atan2(v.co.y,v.co.x)*1.6,v.co.z*.0,v.co.z)],np.float32)); g.location=(x,y,z-.05); g.scale=(s,)*3; pole((x,y,z+2.7*s),(x,y,z+3.3*s),.025,BEAM(),.02); f=box(.55*s,.02,.30*s,(x+.29*s,y,z+3.12*s),flat(col[1],.8),bev=0); return g
def valley_h(x,y):                                   # two hills with a wide valley between; ours is near
    d=y-16; return 5.4*max(0,min(1,(abs(d)-7)/13))**1.4*(1+.12*noise.noise(V((x*.06,y*.06,2))))+.4*noise.noise(V((x*.08,y*.08,5)))+.03*noise.noise(V((x,y,1)))
def field(s,ramp=DAY,sun=(-.5,-.45,.55),armies=True,g=700,area=(-24,24,4,30),far=True,sc='#fff0d0',se=4.8,cl=.8,cc='#ffffff'):
    h=valley_h; terrain(h,(-70,70,-14,80),pbr('aerial_grass_rock',6,'#d6cf94',tex2='dry_ground_rocks',m2=.48),.7); sky(ramp,sun=(sun,'#fff2d0',2,24),clouds=cl,cloudcol=cc); sunlight(sun,se,sc,1); ridges(('#a8a890','#96a0a4','#8c9cb4'),4,(95,130,170),(13,24,36)); scatter(grass_tuft(('#7a8240','#c8bc6c'),24,.28,3),spread(g,area,h,4,(.5,1.3))); scatter('namaqualand_boulder_02',spread(16,(-30,30,0,34),h,6,(.3,.8))); scatter('stone_01',spread(90,(-16,16,4,26),h,8,(.4,1.4)))
    if armies and far: crowd(rank(-24,24,33,h,24,0,2,3,1.5),('#4a3a52','#5a4038','#3f4452'),3); [tent(x,41+abs(x)*.05,h(x,41),1.5,('#8a8078','#4a3a52')) for x in(-20,-11,-2,8,17)]
    return h
# ------------------------------------------------------------------
def harp(p):
    m=WOOD(.6,'#c08a50'); g=bpy.data.objects.new('harp',None); link(g); Q=[]
    pts=[V((math.sin(a)*.15*(1+.35*max(0,math.cos(a))),0,-.17*math.cos(a)+.02+.08*max(0,-math.cos(a)))) for a in np.linspace(-2.5,2.5,17)]
    for a,b in zip(pts,pts[1:]): Q.append(pole(a,b,.017,m,.017,seg=8))
    Q.append(pole((-.15,0,.20),(.15,0,.20),.014,m)); Q.append(box(.20,.05,.07,(0,0,-.12),m,bev=.015)); [Q.append(pole((x,0,-.09),(x*1.5,0,.20),.0018,flat('#f4ead0',.4),seg=5)) for x in np.linspace(-.07,.07,7)]
    for q in Q: q.parent=g
    return g
def strum(p,s,x=0): p.hold['r']=None
def flock(s,h,L):
    for i,(nm,x,y,f,l,sc) in enumerate(L): q=s.beast(nm,(x,y),f,ground=h,scale=sc); q.key(0,lie=float(l),neck=0. if l else 38.); q.key(3+i*.7,neck=0. if l else 38.); q.key(4+i*.7,neck=0.) if i%2 else 0
FL=[('sheep',-2.6,1.4,60,0,1),('sheep',2.4,1.7,-70,1,1),('lamb',1.35,-.35,-60,1,.62),('sheep',-3.8,3.2,140,0,1),('blacksheep',3.9,3.4,20,0,1),('sheep',.6,4.0,100,1,1),('sheep',5.6,1.6,-30,0,1),('lamb',-1.5,.0,70,0,.62)]
def sing(s,h,pos=(0,.35),face=0,mouth=True):
    d=s.person('david',pos,face,ground=h); prop('boulder_01',(pos[0],pos[1]+.12,h(*pos)-.42),.62,1); d.pose(0,'sit',lh=(.20,-.27,.92),lp=(1,.2,-.5),rh=(-.02,-.36,1.0),smile=.95,lgrip=.8,grip=.3); hp=harp(d); d.give(hp,'chest',loc=(.10,-.27,1.02),rot=(8,0,12))
    t=.0
    while t<s.T: d.key(t,rh=(-.03,-.37,1.05)); d.key(t+.30,rh=(.06,-.36,.96)); d.key(t+.62,rh=(-.05,-.37,.98)); t+=.95+.25*math.sin(t*3)
    if mouth: [d.key(1.0+i*.34,open=(.05,.42,.2,.5)[i%4]) for i in range(int((s.T-1.2)/.34))]
    return d
def sheep(s):
    h=meadow(s,MORN,2.0,9,12,(-.5,-.4,.5),4.8,'#ffe6be',rs=('#9ab09a','#93a8ac','#9cb0c4')); dress(h,(-15,15,-7,13),900,lambda x,y:math.hypot(x,y-.35)>.7); tree(-4.6,4.6,4.6,3,h(-4.6,4.6)); tree(8,8,4.4,7,h(8,8)); house(13,24,5,4,3,-.4,0,seed=4); house(18,26,5,4,3.6,-.2,0,seed=6); flock(s,h,FL); d=sing(s,h,face=-14); d.look(0,(2,-5,2)); d.look(4,(1.35,-.35,.4),1); d.look(7,(1,-6,3),1)
    [bird(s.n,lambda t,i=i:(-8+1.6*t+i*1.2,10+i*.5,5.4+.4*math.sin(t+i)),.26,('#ffffff','#e6e2da'),3.2,i) for i in range(4)]; motes(50,(-4,4,-3,4,.3,3),.004,'#fff0c8',3,s.n); camera([(0,(-5.4,-7.4,2.6),(.6,2.5,1.4),30),(s.T,(1.3,-3.7,1.35),(.0,.5,1.05),36)],s.n,fstop=3.5,focus=head(d,1.0)); s.grade(fog=('#e8e0cc',18,150,.55),bloom=.28,exposure=-.05)
def lion(s):
    h=meadow(s,GOLD,1.8,9,14,(-.6,.35,.32),4.6,'#ffc890',rs=('#b89a90','#a49098','#9a90ac')); lamp('AREA',(3,-7,4),420,'#ffe0c4',5,look=(0,0,1)); dress(h,(-14,14,-6,12),800,lambda x,y:abs(y)>1.0,cols=('#7f8a3c','#d8c870')); tree(-6,5,4.6,3,h(-6,5)); rocks(h,(-16,16,2,14),12,5,lambda x,y:abs(x)>5)
    l=s.beast('lion',ground=h); T=s.T; l.walk([(5.6,.8),(3.2,.3),(1.9,.05)],0,3.2); l.key(0,neck=22.); l.key(3.4,neck=6.); l.key(3.9,jaw=0.,head=(0.,0.,0.)); l.key(4.3,jaw=34.,head=(-16.,0.,0.)); l.key(5.2,jaw=30.,head=(-14.,0.,0.)); l.key(5.6,jaw=0.,head=(4.,0.,0.)); l.key(6.6,neck=26.,hips=(0.,.0,0.)); l.key(7.4,neck=30.,hips=(.0,.45,0.))
    d=s.person('david',(-1.25,.15),62,ground=h); st=staff(d,'R',.9,.75,True); d.look(0,head(l,.8)); d.pose(0,'staff',lh=(.34,.02,.95),smile=.1,brow=.4,wide=.3); d.pose(3.6,'staff',lh=(.40,-.10,1.05),frown=.6,smile=0.,wide=0.); d.pose(5.6,'staff',rh=(-.26,-.50,1.40),lh=(.46,-.26,1.20),frown=.9,smile=0.,open=.5,spine=(8.,0.,0.),crouch=.05); d.pose(7.6,'staff',lh=(.30,.0,.95),frown=0.,smile=.8,open=0.); lm=s.beast('lamb',(-2.15,-.15),75,scale=.62,ground=h); lm.look(0,head(l,.8)); lm.key(3.8,hips=(0.,0.,0.)); lm.key(4.4,hips=(0.,.16,-.03)); s.beast('sheep',(-3.6,1.5),70,ground=h).look(0,head(l,.8)); s.beast('sheep',(-4.2,.2),80,ground=h)
    camera(cuts((0,4.0,[((-2.6,-5.8,1.5),(.6,.3,.95),34),((-1.9,-5.2,1.35),(.35,.2,.95),36)]),(4.0,5.4,[((-.45,-1.35,1.05),(1.5,.05,.85),40),((-.35,-1.25,1.05),(1.5,.05,.88),42)]),(5.4,T,[((1.9,-2.7,1.0),(-1.15,.1,1.15),36),((1.3,-2.6,1.05),(-1.25,.1,1.15),38)])),s.n,fstop=3,focus=lambda t:(-.6,.1,1) if t<4 else (1.4,0,.9) if t<5.4 else (-1.2,.1,1.2)); s.grade(fog=('#e8b890',16,130,.58),bloom=.35,exposure=.1)
def bread(s):
    h=meadow(s,MORN,1.6,16,9,(.5,-.5,.5),4.8,'#ffe6be'); house(-1.4,3.8,5,4,3,0,0,seed=3,awning=('#b8683e','#ecd8b0')); house(4.6,6.0,4.6,4,3.5,-.15,0,seed=9); tree(3.2,1.8,3.8,3,h(3.2,1.8)); dress(h,(-12,12,-6,9),500,lambda x,y:not(-5<x<8 and 1.2<y<9) and math.hypot(x+.3,y)>1.4); [jar((-3.4+i*.4,1.65,0),.8+.2*i,c) for i,c in enumerate(('#c9764a','#a85a38','#d08a58'))]
    f=s.person('shep2',(-.95,.25),72,ground=h); d=s.person('david',ground=h); d.walk([(.18,.10),(.9,-1.4),(2.6,-3.6)],4.9,s.T+.6); d.key(0,turn=-102.); d.key(4.6,turn=-102.); d.key(5.5,turn=0.); d.look(0,head(f,1.5)); d.look(5.0,None,.8); f.look(0,head(d,1.1)); b=prop('wicker_basket_01',(0,0,0),.72); b['sz']=.72
    bun=[]
    for i in range(6): bpy.ops.mesh.primitive_uv_sphere_add(radius=.075,location=(.09*math.cos(i*1.05),.09*math.sin(i*1.05),.20+.02*(i%2))); q=bpy.context.object; q.scale=(1,1,.62); q.data.materials.append(flat('#c98a42',.75)); q.parent=b; bun.append(q)
    f.pose(0,'stand',lh=(.17,-.34,.96),rh=(-.17,-.34,.96),smile=.8); f.pose(1.5,'stand',lh=(.17,-.50,1.0),rh=(-.17,-.50,1.0),smile=.9); f.pose(3.4,'stand',lh=(.17,-.44,.98),rh=(-.17,-.44,.98),smile=.9); f.pose(4.6,'open',lh=(.44,-.30,1.25),rh=(-.28,-.10,.80),smile=1.)
    d.pose(0,'stand',lh=(.17,-.30,.86),rh=(-.17,-.30,.86),smile=.8); d.pose(2.2,'stand',lh=(.17,-.40,.98),rh=(-.17,-.40,.98)); d.pose(4.2,'stand',lh=(.17,-.32,.92),rh=(-.17,-.32,.92),smile=1.)
    def hand(sh):                                    # the basket goes from father to son
        L=[];o=b
        for i in range(sh.n):
            q=[]
            for p in(f,d): q.append(sum((p.hands[sd][i][2]+Matrix.Rotation(p.hands[sd][i][3],3,'Z')@(p.hands[sd][i][0]*p.scale) for sd in 'LR'),V((0,0,0)))/2)
            u=ease3((i/24-2.6)/.8); L.append(tuple(q[0].lerp(q[1],u)+V((0,0,-.12))))
        R.bake(b,'location',np.array(L,np.float32))
    b.scale=(.72,)*3; s.grade(after=[hand]); camera([(0,(2.4,-5.2,1.7),(-.4,.6,1.2),34),(4.4,(1.6,-4.0,1.5),(-.35,.3,1.15),36),(s.T,(1.9,-4.9,1.6),(.5,.0,1.1),34)],s.n,fstop=3.5,focus=(-.3,.2,1.2)); s.grade(fog=('#e8e0cc',18,150,.55),bloom=.25,exposure=-.05)
def valley(s):
    h=field(s); crowd(rank(-17,17,-1.8,h,17,math.pi,5,2,1.3)+rank(-17,17,-4.6,h,17,math.pi,6,1),('#8f4a34','#c2a878','#5f86a0'),4)
    for i,(nm,x) in enumerate((('soldier',-2.4),('soldier2',-1.1),('soldier',.35),('soldier2',1.7),('soldier',3.0))): g=guard(s,nm,(x,1.2+.25*(i%2)),180,h,crest=('#b03a2c','#2f5f9a')[i%2]); g.look(0,(0,30,4)); g.pose(3+.3*i,'staff',lh=(.10,-.34,1.12),lgrip=1.,spine=(-5.,0.,0.),crouch=.04)
    camera([(0,(5.5,-9.0,10.5),(0,15,2.2),28),(s.T,(1.6,-4.6,7.9),(0,16,1.8),30)],s.n,fstop=8,dof=False); s.grade(fog=('#d6dce0',24,170,.55),bloom=.2,exposure=-.05)
def gol(s,pos,face,h,**k):
    g=s.person('goliath',pos,face,ground=h,scale=G,**k); helmet(g,'#a8743a','#1f1a20',1.10); plate(g,'#a06a34',1.42); spear(g,'R',1.05,1.0,.026); shield(g,'L',.36,'#3a2a34'); g.pose(0,'staff',lh=(.34,-.26,1.02),lgrip=1.,frown=.9,smile=0.); return g
def giant(s):
    h=field(s); g=gol(s,(0,0),0,h); pl=[q[0] for q in g.items if q[0].name.startswith('plate')][0]
    for q in [pl,*pl.children]:                                         # wider at the front, so his belt stays under it while he shouts
        if q.location.length<.01: ell(q,1.08,1.26)
        else: q.location.x*=1.08; q.location.y*=1.26
    g.walk([(0,26),(0,20),(0,14.5)],0,5.6); s.says(g,1); g.look(0,(0,0,2)); a=s.at(1); g.pose(a-.4,'staff',lh=(.34,-.26,1.02),frown=.9,smile=0.); g.pose(a+.3,'staff',lh=(.62,-.20,1.35),grip=1.,frown=1.,smile=0.,spine=(-5.,0.,0.)); g.pose(a+2.2,'staff',lh=(.46,-.34,1.10),grip=1.,frown=1.,spine=(-2.,0.,0.),smile=0.); g.pose(a+3.8,'staff',lh=(.36,-.26,1.02),grip=1.,frown=1.,spine=(-2.,0.,0.),smile=.3)
    k=lamp('AREA',(3,7.5,4),180,'#ffe4c4',3,look=(0,14,2.4)); camera(cuts((0,a-.15,[((-2.6,8.4,.75),(.1,18,2.2),30),((-2.0,9.0,.6),(.1,16,2.3),30)]),(a-.15,s.T,[((-1.35,10.6,1.75),(.05,14.5,2.72),36),((-1.1,10.9,1.8),(.05,14.5,2.78),38)])),s.n,fstop=4,focus=head(g,2.4)); s.grade(fog=('#d6dce0',20,160,.55),bloom=.2,exposure=-.05)
def afraid(s):
    h=field(s,GOLD,(-.6,.35,.32),sc='#ffc48c',se=4.4,cc='#ffd0a8'); lamp('AREA',(-3,8,5),420,'#ffe0c8',5,look=(0,1,3)); crowd(rank(-15,15,-4.4,h,14,math.pi,6,1),('#8f4a34','#c2a878','#5f86a0'),4); G_=[]
    for i,(nm,x,f) in enumerate((('soldier',-1.9,160),('soldier2',-.75,186),('soldier',.45,172),('soldier2',1.65,200))):
        g=guard(s,nm,(x,.8+.3*(i%2)),f+18*(1 if i%2 else -1),h,crest=('#b03a2c','#2f5f9a')[i%2]); g.look(0,(0,30,4)); g.look(1.4+.5*i,(x+(-1 if i%2 else 1),.8,h(0,1)+1.4),.5); g.pose(0,'staff',lh=(.06,-.34,1.18),lgrip=1.,sad=1.,smile=0.,wide=.7,crouch=.07,spine=(8.,0.,0.),knee1=0.)
        for j in range(int(s.T*7)): g.key(j/7,hips=(.008*(-1)**j,0.,0.))
        g.look(4.0+.3*i,(3.0,-1.2,h(0,0)+1.3),.6)
    d=s.person('david',ground=h); d.walk([(4.6,-2.4),(3.2,-1.2),(2.75,-.5)],1.5,5.2); d.pose(0,'stand',lh=(.17,-.32,.92),rh=(-.17,-.32,.92),wide=.4,brow=.6); d.look(3.6,(0,30,5),1); b=prop('wicker_basket_01',(0,0,0),.62); b['sz']=.62; d.give(b,'chest',loc=(0,-.36,.80)); camera([(0,(-2.6,5.4,h(0,5)+1.7),(-.2,.8,h(0,1)+1.05),32),(s.T,(-1.2,5.0,h(0,5)+1.7),(.75,.6,h(0,1)+1.0),33)],s.n,fstop=4,focus=(0,.8,h(0,1)+1.2)); s.grade(fog=('#e8b890',20,150,.55),bloom=.35,exposure=.05)
def go(s):
    h=field(s,GOLD,(-.6,.35,.32),sc='#ffc48c',se=4.4,cc='#ffd0a8'); lamp('AREA',(1.6,-3.2,h(0,0)+2.6),110,'#ffe6d0',2,look=(0,0,h(0,0)+1.2)); d=s.person('david',(0,0),10,ground=h); s.says(d,0); d.look(0,(-1.2,-2.6,h(0,0)+1.5)); d.pose(0,'stand',lh=(.24,-.05,.80),smile=.2,brow=.3); d.pose(s.at(0,.35),'stand',rh=(-.05,-.22,1.10),smile=.5,brow=.4); d.look(s.at(0,.5),(-1.5,-3,h(0,0)+3.0),.6)
    for i,(nm,x) in enumerate((('soldier',-1.35),('soldier2',1.35))): g=guard(s,nm,(x,1.2),(-1 if i==0 else 1)*-28,h); g.look(0,head(d,1.3)); g.pose(0,'staff',wide=.8,brow=.8,open=.25,smile=0.)
    z=h(0,0); camera([(0,(-.55,-1.95,max(z+1.42,h(-.55,-1.95)+.55)),(.05,.2,z+1.14),36),(s.T,(-.45,-1.75,z+1.28),(.03,.1,z+1.20),44)],s.n,fstop=2.4,focus=head(d,1.2)); s.grade(fog=('#e8b890',20,150,.55),bloom=.35,exposure=.05)
def camp(s):
    box(14,14,.2,(0,0,-.1),pbr('aerial_sand',4,'#d8b88c'),bev=0); sky(DAY); c=S.Pp.cloth_mat('wall','#c98a4a','#8f3e2d',scale=3,stripes=1.3)
    v=[];f=[]
    for i in range(90):
        a=math.radians(360*i/89)
        for j in range(12): z=j/11*3.4; r=4.4+.10*math.sin(i*.9)+.05*math.sin(i*2.3); v.append((math.cos(a)*r,math.sin(a)*r-.4,z))
    f=[(i*12+j,(i+1)*12+j,(i+1)*12+j+1,i*12+j+1) for i in range(89) for j in range(11)]; o=mesh('wall',v,f,c); o.data.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([(i/89*27,0,j/11*3.4) for i in range(90) for j in range(12)],np.float32).ravel()); rf=lathe([(4.7,3.3),(2.4,4.3),(.1,5.2)],None,seg=60); rf.data.materials.append(S.Pp.cloth_mat('roof','#d8a868','#a8542f',scale=3,stripes=0)); rf.location=(0,-.4,0); pole((-2.4,2.0,0),(-2.4,2.0,4.4),.07,BEAM()); pole((2.4,2.0,0),(2.4,2.0,4.4),.07,BEAM())
    x=[(a*5-2.5,b*3.4-1.7,.012+.005*math.sin(a*30)) for a in np.linspace(0,1,40) for b in np.linspace(0,1,28)]; r=mesh('rug',x,[(i*28+j,(i+1)*28+j,(i+1)*28+j+1,i*28+j+1) for i in range(39) for j in range(27)],S.Pp.cloth_mat('rug2','#7a2f4a','#e2b85c',scale=2,stripes=2.6)); r.data.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(x,np.float32).ravel())
    w=WOOD(.7,'#a8703c'); gd=BRZ('#e0b050'); box(.95,.85,.12,(1.35,1.55,.48),w,bev=.03); box(.95,.12,1.5,(1.35,2.0,.95),w,bev=.04); box(.80,.06,1.1,(1.35,1.92,1.05),flat('#8a2f3f',.9),bev=.03); [box(.12,.85,.10,(1.35+m*.46,1.55,.88),w,bev=.03) for m in(-1,1)]; [pole((1.35+m*.42,1.55+k*.36,0),(1.35+m*.42,1.55+k*.36,.88),.045,w) for m in(-1,1) for k in(-1,1)]; [lathe([(0,.10),(.05,.06),(.06,0),(.04,-.05),(0,-.06)],gd,(1.35+m*.46,2.0,1.76)) for m in(-1,1)]
    for xx,yy in((-2.4,1.75),(2.4,1.75)): lantern((xx,yy,2.1),1.5,s.n,70,hang=1,seed=int(xx+5))
    prop('treasure_chest',(-1.7,2.6,0),.9,.3); [spear_(q) for q in((3.0,1.3),(3.15,1.0))]; lamp('AREA',(-2.0,-3.6,3.0),120,'#ffe0bc',2.2,look=(0,.4,1.1)); lamp('AREA',(3,-3,2.4),60,'#a8c0ff',2,look=(0,.4,1)); lamp('POINT',(0,.5,3.2),50,'#ffc080',.6)
def spear_(q): pole((q[0],q[1],0),(q[0]+.15,q[1]+.3,2.2),.016,BEAM())
def crown(p):
    r=.108; o=lathe([(r,0),(r*1.02,.01),(r,.045),(r*.98,.045),(r*.98,0)],BRZ('#f0c050'),seg=40); ell(o,.86,1.08)
    for i in range(10): a=i*.6283; q=lathe([(.016,0),(.010,.03),(0,.05)],BRZ('#f0c050'),(math.cos(a)*r*.86,math.sin(a)*r*1.08,.042),seg=8); q.parent=o; bpy.ops.mesh.primitive_uv_sphere_add(radius=.010,location=(math.cos(a)*r*.88,math.sin(a)*r*1.11,.024),segments=10,ring_count=6); e=bpy.context.object; e.data.materials.append(flat(('#c02840','#2a70c0')[i%2],.1)); e.parent=o
    z=p.H['eye.L'].z if 'eye.L' in p.H else p.H['head'].z+.11; p.give(o,'head',loc=(0,p.H['head'].y-.012,z+.075)); return o
def king(s):
    camp(s); k=s.person('saul',(1.35,1.30),-38); crown(k); k.pose(0,'sit',lh=(.40,-.30,.96),rh=(-.40,-.30,.96),wide=.6,brow=.9,smile=.1); s.says(k,0); d=s.person('david',(-.35,-.45),142); s.says(d,1); k.look(0,head(d,1.15)); d.look(0,head(k,1.25)); k.pose(s.at(0,.2),'sit',lh=(.30,-.50,1.10),rh=(-.40,-.30,.96),wide=.6,brow=.9,smile=.2); k.pose(s.at(1),'sit',lh=(.40,-.30,.96),rh=(-.14,-.30,1.16),brow=.4,smile=.3); d.pose(0,'stand',smile=.4); a=s.at(1); d.pose(a+.2,'stand',rh=(-.24,-.36,1.02),lh=(.30,-.05,.80),brow=.4,smile=.4); d.pose(a+1.8,'stand',rh=(-.05,-.22,1.08),smile=.5,brow=.4); d.look(a+1.4,(1.0,2.5,3.4),.7); d.look(a+3.0,head(k,1.25),.6); guard(s,'soldier',(-1.7,1.45),-10,None).look(0,head(d,1.1))
    camera(cuts((0,a-.2,[((.95,-2.9,1.6),(.75,.9,1.12),36),((1.0,-2.5,1.52),(.85,.9,1.15),38)]),(a-.2,s.T,[((1.15,.55,1.50),(-.35,-.45,1.17),40),((1.0,.40,1.45),(-.35,-.45,1.18),44)])),s.n,fstop=2.8,focus=lambda t:(1.3,1.1,1.2) if t<a-.2 else (-.35,-.45,1.2)); s.grade(bloom=.35,bloom_at=1.05,exposure=.35)
def armour(s):
    camp(s); off=s.at(0,.70); k=s.person('saul',(1.30,1.25),-40); crown(k); g=guard(s,'soldier',(-1.7,1.45),-10,None); d=s.person('david',(0,-.15),-6); hm=helmet(d,'#c08a40','#b03a2c',1.42); pl=plate(d,'#b07a3c',1.55); hm2=[q for q in d.items if q[0] is hm][0][3]; hm2.z-=.055; pl2=[q for q in d.items if q[0] is pl][0][3]; pl2.z-=.03
    sw=box(.055,.022,1.0,(0,0,.5),flat('#c8ccd2',.2,metal=1),bev=.01); q=box(.26,.05,.05,(0,0,.0),BRZ(),bev=.01); q.parent=sw; h2=pole((0,0,-.2),(0,0,0),.02,flat('#4a2f1c',.7)); h2.parent=sw; d.give(sw,'R',up=True,rot=(180,0,0)); d.pose(0,'stand',rh=(-.30,-.24,.98),grip=1.,lh=(.40,-.12,.90),smile=.2,wide=.6,brow=.8,crouch=.05)
    for i in range(8): d.key(.6+i*.62,spine=(4.,9.*(-1)**i,0.),head=(6.,0.,8.*(-1)**i),hips=(.03*(-1)**i,0.,0.))
    d.key(off,spine=(0.,0.,0.),head=(0.,0.,0.),hips=(0.,0.,0.),crouch=0.); d.pose(off+.05,'stand',lh=(.30,-.05,.78),rh=(-.30,-.05,.78),grip=.3,smile=.9,wide=0.,brow=.3); d.look(off+.2,head(k,1.2),.5); k.look(0,head(d,1.2)); k.pose(0,'stand',lh=(.10,-.24,.98),rh=(-.08,-.24,.98),smile=.4); k.pose(off+.2,'open',brow=.7,smile=.5); g.look(0,head(d,1.2)); g.pose(1.2,'staff',smile=1.)
    def hide(sh):
        f=int(off*24)
        def rec(o):
            for fr,v in((1,False),(f,False),(f+1,True)): o.hide_render=v; o.keyframe_insert('hide_render',frame=fr)
            [rec(c) for c in o.children]
        [rec(o) for o in(hm,pl,sw)]
    def lay(o,loc,rot):                                             # the same armour again, set down on the rug
        def cp(q,p):
            c=q.copy(); c.animation_data_clear(); link(c); c.parent=p; [cp(x,c) for x in q.children]; return c
        c=cp(o,None); c.constraints.clear(); c.matrix_basis=Matrix.LocRotScale(V(loc),Euler([math.radians(v) for v in rot]),o.scale); return c
    fl=[lay(hm,(-.50,.42,.10),(0,0,28)),lay(pl,(-.86,.10,.165),(0,0,14)),lay(sw,(-.62,-.32,.03),(90,0,-68))]
    def show(sh):
        f=int(off*24)
        def rec(o):
            for fr,v in((1,True),(f,True),(f+1,False)): o.hide_render=v; o.keyframe_insert('hide_render',frame=fr)
            [rec(c) for c in o.children]
        [rec(o) for o in fl]
    s.grade(after=[hide,show]); camera(cuts((0,off,[((-.9,-3.4,1.35),(.05,.1,1.05),36),((-.6,-2.7,1.30),(.05,.0,1.05),38)]),(off,s.T,[((.75,-3.9,1.55),(.02,.1,.86),35),((.65,-3.65,1.52),(.02,.1,.87),36)])),s.n,fstop=3,focus=(0,-.2,1.1)); s.grade(bloom=.35,bloom_at=1.05,exposure=.35)
def stream(n,loc,size):
    w=water('#5fb0bc','#245a68',.05); t=w.node_tree; p=[q for q in t.nodes if q.type=='BSDF_PRINCIPLED'][0]; tc=N(t,'TexCoord'); mp=N(t,'Mapping'); mp.name='flow'; mp.inputs['Scale'].default_value=(1.6,4,1); no=N(t,'TexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=5; bu=N(t,'Bump'); bu.inputs['Strength'].default_value=.55; bu.inputs['Distance'].default_value=.05; L=t.links.new; L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],no.inputs[0]); L(no.outputs[0],bu.inputs['Height']); L(bu.outputs[0],p.inputs['Normal'])
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc); o=bpy.context.object; o.scale=(size[0],size[1],1); bpy.ops.object.transform_apply(location=False,scale=True); o.data.materials.append(w); R.bake(t,'nodes["flow"].inputs[1].default_value',np.array([(-i/24*1.1,.15*math.sin(i/30),i/24*.25) for i in range(n)],np.float32)); return o
def stones(s):
    bed=lambda x,y:-.42*math.exp(-((y-1.3-.35*math.sin(x*.6))/.75)**2)+.05*noise.noise(V((x*.8,y*.8,3)))+max(0,y-3)*.10; terrain(bed,(-14,14,-7,24),pbr('sandy_gravel_02',2.4,'#dcc8a4',tex2='leafy_grass',m2=.52),.16); sky(CLEAR,clouds=.7); sunlight((.5,-.35,.65),4.6,'#fff0d4',1); stream(s.n,(0,1.4,-.13),(30,3.2)); tree(-4.4,4.2,4.2,3,bed(-4.4,4.2)); tree(5,5,4.2,6,bed(5,5)); scatter(grass_tuft(('#5a7a34','#b2c468'),26,.30,3),spread(500,(-9,9,-5,9),bed,4,(.5,1.4),lambda x,y:abs(y-1.3)>1.0 and math.hypot(x,y)>.8 and not(-1.2<x<4.4 and -3.4<y<0))); scatter('stone_01',spread(260,(-7,7,.3,2.4),bed,7,(.4,1.8))); scatter('namaqualand_boulder_02',spread(9,(-9,9,2.4,6),bed,3,(.18,.4))); ridges(('#9ab09a','#93a8ac','#9cb0c4'),3)
    c1=s.at(0,.52); T0=[s.at(0,.56+.092*i) for i in range(5)]; d=s.person('david',(.0,.22),176,ground=bed); d.pose(0,'kneel',lh=(.16,-.40,.95),rh=(-.14,-.55,.80),smile=.7); d.look(0,(0,1.0,-.1)); d.pose(1.6,'kneel',rh=(-.10,-.62,.52),lh=(.18,-.34,.98),spine=(30.,0.,0.),smile=.7); d.pose(2.8,'kneel',rh=(-.06,-.38,1.02),lh=(.06,-.36,.98),spine=(8.,0.,0.),smile=.9)
    st=box(1.3,.8,.22,(3.0,-1.55,.06),pbr('rock_face_03',1.1,'#e8dcc4',bump=.5),rot=.15,bev=.07,wob=.10,seg=5)
    dep=bpy.context.evaluated_depsgraph_get(); dep.update(); 
    for i in range(5):
        x,y=3.0-.24+.12*i,-1.64+.05*math.sin(i*2.1); hit=bpy.context.scene.ray_cast(dep,V((x,y,2)),V((0,0,-1))); z=hit[1].z if hit[0] else .1; bpy.ops.mesh.primitive_uv_sphere_add(radius=.034+.004*(i%3),location=(x,y,z+.022)); o=bpy.context.object; o.scale=(1.15,.95,.70); bpy.ops.object.shade_smooth(); o.data.materials.append(flat(('#b8b2a8','#8e8a88','#cdbfa6','#7f8d96','#a8948a')[i],.62)); o.rotation_euler=(0,0,i); t0=T0[i]; vary(o,'location',lambda t,x=x,y=y,z=z,t0=t0:(x,y,z+.022+(.30*max(0,1-(t-t0+.16)/.16)**1 if t<t0 else .02*abs(math.sin((t-t0)*18))*math.exp(-(t-t0)*9))+(3 if t<t0-.16 else 0)),s.n)
    camera(cuts((0,c1,[((-1.9,2.9,1.0),(.0,.35,.55),36),((-1.4,2.75,.85),(.0,.4,.55),40)]),(c1,s.T,[((2.75,-2.55,.72),(3.0,-1.60,.10),58),((2.82,-2.45,.68),(3.0,-1.60,.10),62)])),s.n,fstop=3,focus=lambda t:(0,.3,.8) if t<c1 else (3,-1.6,.12)); s.grade(fog=('#d8ecf0',18,150,.5),bloom=.28,exposure=-.05)
def duel(s,gy=20,dy=11,**k):
    h=field(s,far=True,**k); crowd(rank(-20,20,-.5,h,20,math.pi,5,2,1.3),('#8f4a34','#c2a878','#5f86a0'),4); g=gol(s,(0,gy),0,h); d=s.person('david',(0,dy),180,ground=h); return h,g,d
def sling_(length=.42):
    g=bpy.data.objects.new('sling',None); link(g); c=flat('#5a3a20',.8); [setattr(pole((0,m*.006,0),(length,m*.03,0),.006,c,seg=6),'parent',g) for m in(-1,1)]; b=lathe([(0,-.03),(.045,-.02),(.05,.0),(.045,.004),(0,-.018)],c); b.parent=g; b.location=(length,0,0); return g
def meet(s):
    h,g,d=duel(s,16.8,12.2); s.says(g,0); g.look(0,head(d,1.0)); d.look(0,head(g,2.4)); staff(d,'R',.85,.55,True); d.pose(0,'staff'); sl=sling_(); d.give(sl,'L',up=True,rot=(0,90,0)); a=s.at(0); g.pose(0,'staff',lh=(.36,-.12,1.0),smile=.9,frown=.4,spine=(-6.,0.,0.),open=.3); [g.key(.2+i*.26,spine=((-9. if i%2 else -3.),0.,0.)) for i in range(5)]; g.pose(s.at(0,.35),'staff',lh=(.52,-.42,1.12),smile=.5,frown=.8,spine=(10.,0.,0.)); g.pose(s.at(0,.95),'staff',lh=(.40,-.12,1.05),smile=.9,frown=.7,spine=(-4.,0.,0.)); camera([(0,(1.15,9.6,.75),(-.1,15.2,1.95),30),(s.T,(.85,10.1,.70),(-.1,15.4,2.05),32)],s.n,fstop=5,focus=head(g,2.3)); s.grade(fog=('#d6dce0',20,160,.55),bloom=.2,exposure=-.05)
def name(s):
    h,g,d=duel(s,17.4,12.2); d.look(0,head(g,2.4)); s.says(d,0); staff(d,'R',.85,.55,True); d.pose(0,'staff',lh=(.34,-.05,.85),smile=.2,brow=.3); a=s.at(0,.48); d.pose(a-.1,'staff',lh=(.34,-.30,1.00),brow=.3,smile=.2); d.pose(a+.7,'staff',lh=(.26,-.24,1.58),lgrip=.6,brow=.6,smile=.5); d.look(a+.3,(.3,15,6.5),.6); d.look(a+1.7,head(g,2.4),.5); z=h(0,12); lamp('AREA',(1.6,14.4,z+2.8),80,'#ffeed8',1.6,look=(0,12.2,z+1.2)); camera([(0,(-1.15,14.6,z+.95),(.0,12.1,z+1.22),40),(s.T,(-.8,14.0,z+.90),(.0,12.1,z+1.27),44)],s.n,fstop=2.6,focus=head(d,1.2)); s.grade(fog=('#d6dce0',20,160,.55),bloom=.22,exposure=.0)
def sling(s):
    h,g,d=duel(s,23.5,8); rel=s.at(0,.93); c1=2.6; d.fix=lambda t:(lambda y:(V((0,y,h(0,y))),math.pi))(8+3.4*min(t,2.4)-.0 if t<2.4 else 16.16+.25*ease3((t-2.4)/.8)); d.walks=False
    d=None; s.cast=[p for p in s.cast if p.name!='david']; d=s.person('david',ground=h); d.walk([(0,7.6),(0,12),(0,16.2)],-.2,2.55); d.look(0,head(g,2.4)); g.look(0,(0,14,1.4)); g.pose(0,'staff',lh=(.36,-.12,1.0),smile=.7,frown=.8); d.pose(0,'stand',rh=(-.30,-.10,.95),grip=1.,smile=.1,frown=.4); d.pose(2.6,'stand',rh=(-.26,-.02,1.52),lh=(.34,-.36,1.10),grip=1.,frown=.5,smile=0.,rp=(-1,.3,-.2)); d.pose(rel-.12,'stand',rh=(-.26,.06,1.52),lh=(.34,-.36,1.10),grip=1.,frown=.5,smile=0.,rp=(-1,.3,-.2),spine=(-6.,0.,-10.)); d.pose(rel+.16,'stand',rh=(-.12,-.52,1.20),lh=(.30,.05,.95),grip=1.,frown=.5,smile=0.,spine=(14.,0.,16.)); sl=sling_(.50); bpy.ops.mesh.primitive_uv_sphere_add(radius=.034); st=bpy.context.object; st.data.materials.append(pbr('rock_face_03',.35,'#c8c4bc',bump=.15))
    def whirl(sh):
        L=[];Q=[];P=[]; tgt=None
        for i in range(sh.n):
            t=i/24; W,Gm,pos,hd=d.hands['R'][i]; p=pos+Matrix.Rotation(hd,3,'Z')@((W+Gm@V((-.06,0,.02)))*d.scale); w=ph(t); up=min(1,max(0,(t-2.5)/.5)); M=Matrix.Rotation(-w,3,'Z')@Matrix.Rotation(math.radians(8),3,'Y') if t>=2.5 else Matrix.Rotation(math.radians(80),3,'Y')
            if t>rel: M=Matrix.Rotation(math.radians(90),3,'Z')@Matrix.Rotation(math.radians(25+50*min(1,(t-rel)*3)),3,'Y')
            tip=p+M@V((.50*d.scale,0,0)); L.append(tuple(p)); Q.append(tuple(M.to_quaternion()))
            if t<=rel: P.append(tuple(tip)); tgt=tip
            else: u=(t-rel)*24; P.append(tuple(tgt+V((0,1,.045))*u*(t-rel>0)))
        for i in range(1,len(Q)):
            if sum(a*b for a,b in zip(Q[i],Q[i-1]))<0: Q[i]=tuple(-a for a in Q[i])
        sl.rotation_mode='QUATERNION'; R.bake(sl,'location',np.array(L,np.float32)); R.bake(sl,'rotation_quaternion',np.array(Q,np.float32)); R.bake(st,'location',np.array(P,np.float32))
    def ph(t): t=max(0,t-2.5); T=rel-2.5; return -(4*t+ (9.5/T/2)*t*t) + (4*T+9.5*T/2) + math.pi*.5
    s.grade(after=[whirl]); camera(cuts((0,2.6,[((3.0,13.6,1.0),(.0,10,1.0),32),((2.8,16.6,.95),(.0,15.2,1.1),32)]),(2.6,rel-1.0,[((1.7,19.2,.95),(-.05,16.2,1.45),34),((1.3,18.8,.90),(-.05,16.2,1.48),36)]),(rel-1.0,s.T,[((.95,13.3,1.35),(-.05,18.5,1.75),30),((.85,13.6,1.35),(-.05,19,1.8),31)])),s.n,fstop=4,focus=lambda t:tuple(d.place(t)[0]+V((0,0,1.1)))); s.grade(fog=('#d6dce0',20,160,.55),bloom=.2,exposure=-.05)
def fall(s):
    h,g,d=duel(s,17,8.4); hit=.9; dn=s.at(0,.62); z=h(0,17); g.look(0,head(d,1.2)); g.pose(0,'staff',lh=(.36,-.12,1.0),smile=.6,frown=.8); g.pose(hit,'staff',lh=(.36,-.12,1.0),smile=.5,frown=.8); g.pose(hit+.35,'staff',lh=(.10,-.24,1.70),lgrip=.2,smile=0.,frown=0.,wide=1.,brow=1.,open=.4,head=(-22.,0.,0.),spine=(-10.,0.,0.)); g.look(hit+.2,None,.3)
    for i in range(5): g.key(hit+.8+i*.36,hips=(.06*(-1)**i,0.,0.),spine=(-10.+4*(i%2),6.*(-1)**i,0.),crouch=.03+.02*(i%2))
    g.key(dn,shut=1.); g.key(dn-.5,shut=0.); g.tilt=lambda t:-86*(min(1,max(0,(t-dn+.75)/.75))**2.4)+(5*math.sin(min(1,max(0,t-dn)/.35)*math.pi) if t>dn else 0); d.look(0,head(g,2)); d.pose(0,'stand',rh=(-.12,-.52,1.20),spine=(12.,0.,0.),frown=.4); d.pose(1.4,'stand',lh=(.045,-.25,1.08),rh=(-.045,-.25,1.08),wide=.7,brow=.8,open=.3); d.pose(dn+.8,'stand',smile=.9); bpy.ops.mesh.primitive_uv_sphere_add(radius=.034); st=bpy.context.object; st.data.materials.append(pbr('rock_face_03',.35,'#c8c4bc')); hz=2.72; vary(st,'location',lambda t:(0,8.8+(16.62-8.8)*t/hit,1.6+(z+hz-1.6)*t/hit) if t<hit else (.1+.3*(t-hit),16.55-.8*min(1.2,t-hit),max(z+.03,z+hz-4.9*(t-hit)**2)),s.n)
    r=random.Random(4); dm=flat('#cdb48c',1,alpha=.16,name='dust')
    for i in range(46):
        a=r.random()*6.28; bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=16,ring_count=10); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(dm); o.visible_shadow=False; y0=17.4+r.random()*2.8; sp=r.uniform(.5,1.7); vary(o,'location',lambda t,a=a,y0=y0,sp=sp:(math.cos(a)*(.4+sp*(1-math.exp(-2*max(0,t-dn)))),y0+math.sin(a)*(.3+sp*.8*(1-math.exp(-2*max(0,t-dn)))),z+.05+.35*max(0,t-dn)**.7),s.n); q0=r.uniform(.22,.5); vary(o,'scale',lambda t,q0=q0:((q0*(1-math.exp(-3*(t-dn)))*max(.0,1-(t-dn)/2.6)+.0001,)*3 if t>dn else (.0001,)*3),s.n)
    camera(cuts((0,hit+.02,[((.55,7.0,1.75),(0,16,2.35),34),((.45,8.2,1.85),(0,16.5,2.5),38)]),(hit+.02,s.T,[((-5.4,11.4,1.6),(.1,17.6,1.7),32),((-5.0,11.0,1.7),(.1,17.8,1.25),32)])),s.n,fstop=5,focus=head(g,1.8),shake=.02); s.grade(fog=('#d6dce0',20,160,.55),bloom=.2,exposure=-.05)
def cheer(s):
    h=field(s,far=False); crowd(rank(-15,15,14.4,h,15,0,5,2,1.3),('#8f4a34','#c2a878','#5f86a0'),4); d=s.person('david',(0,9.4),0,ground=h); d.pose(0,'stand',smile=1.); d.pose(1.2,'praise',smile=1.); d.pose(4.6,'open',smile=1.); d.pose(5.6,'pray',head=(0.,0.,0.),smile=1.); d.look(5.2,(0,2,9),.8)
    for i,(nm,x,y) in enumerate((('soldier',-1.35,10.4),('soldier2',1.3,10.5),('soldier',-2.6,11.2),('soldier2',2.6,11.2),('soldier',.25,11.6),('soldier2',-1.1,12.0))):
        g=guard(s,nm,(x,y),-x*12,h,crest=('#b03a2c','#2f5f9a')[i%2]); g.look(0,head(d,1.1))
        for j in range(9): t=.2+.1*i+j*.8; g.pose(t,'staff',rh=(-.30,-.20,1.62),lh=(.34,-.22,1.15),lgrip=1.,smile=1.,open=.5); g.pose(t+.4,'staff',rh=(-.32,-.28,1.25),lh=(.30,-.26,1.02),lgrip=1.,smile=1.,open=.15)
    r=random.Random(3); [motes(26,(-4,4,7,13,1.2,5),.018,c,1.2,s.n,.25,i+3,down=.5) for i,c in enumerate(('#f0c040','#e86a6a','#ffffff'))]; z=h(0,9); camera([(0,(-1.2,4.4,h(-1.2,4.4)+.9),(0,10,z+1.35),32),(s.T,(.9,3.4,h(.9,3.4)+1.4),(0,10,z+1.30),32)],s.n,fstop=4.5,focus=head(d,1.1)); s.grade(fog=('#d6dce0',20,160,.55),bloom=.28,exposure=.0)
def end(s):
    h=meadow(s,GOLD,2.0,9,12,(-.55,.55,.26),4.6,'#ffc48c',rs=('#b89a90','#a49098','#9a90ac'),cc='#ffd0a8'); lamp('AREA',(3,-6,4),320,'#ffe0c8',5,look=(0,0,1)); dress(h,(-15,15,-7,13),900,lambda x,y:math.hypot(x,y-.35)>.7,cols=('#7f8a3c','#d8c870')); tree(-4.6,4.6,4.6,3,h(-4.6,4.6)); tree(8,8,4.4,7,h(8,8))
    for i in range(16): x=-3+i*2.1+.6*math.sin(i*3); y=58+4*math.sin(i*1.7); hh=3+2.2*abs(math.sin(i*2.3)); box(2.6,2.6,hh+14,(x+4,y,5.2-7),MUD('#f0c89a'),rot=.2*math.sin(i),bev=.08); box(.5,.1,.8,(x+4,y-1.36,5.6),flat('#ffb45a',.8,emit=5),bev=0)
    ridge(60,5.0,'#a88a78',seed=21,arc=.3); flock(s,h,FL); d=sing(s,h,face=-14); d.look(0,(2,-5,2)); d.look(3.2,(-3,10,6),1.4) if False else d.look(4,(1,-4,5),1.2); motes(70,(-4,4,-3,4,.3,3),.004,'#ffe0a0',4,s.n)
    camera([(0,(.7,-2.7,1.25),(.0,.4,1.10),40),(s.T*.30,(.8,-3.2,1.35),(.0,.6,1.12),38),(s.T,(2.2,-10.5,4.2),(.3,8,2.6),30)],s.n,fstop=4,focus=head(d,1.0)); s.grade(fog=('#f0b890',18,140,.58),bloom=.4,exposure=.05)
