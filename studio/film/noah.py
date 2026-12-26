"""Noah's Ark: one function for each shot"""
from christmas import *
from sets import *
import sets as S, rig as R
GREY=[(0,'#9aa0a8'),(.12,'#7f8894'),(.4,'#59626f'),(1,'#39414d')]
STORM=[(0,'#4c5a6c'),(.15,'#38465a'),(.5,'#222d40'),(1,'#131b2b')]
GOLD=[(0,'#ffd79a'),(.08,'#ffbf86'),(.22,'#e9a48e'),(.45,'#8f9cc4'),(1,'#3f66a8')]
CLEAR=[(0,'#e4f0f4'),(.10,'#b4d8ec'),(.32,'#66ade0'),(1,'#2a70bd')]
GRASS=lambda t='#c8d49a':pbr('aerial_grass_rock',6,t,tex2='leafy_grass',m2=.5)
B,H,L_=4.4,5.2,17.0                                  # half-width, side height, half-length of the ark
def hull(u,t):
    """u: -1..1 from end to end; t: 0 keel, 1 rail"""
    b=B*(1-abs(u)**3.0)**.62; rise=2.2*abs(u)**4; top=H+1.5*abs(u)**3; z=rise+(top-rise)*t; w=b*(1-max(0,1-t)**2.6)**.55*(.90+.10*t); return V((u*L_*(1+.04*t*abs(u)**6),w,z))
def ark(loc=(0,0,0),turn=0,s=1,n=1,built=1.0,ribs=False,cabin=True,door=lambda t:0,glow=0,inside='#2a180e'):
    """The ark. built: how far up the planks have reached. door(t): 0 shut, 1 lowered as a ramp"""
    g=bpy.data.objects.new('ark',None); link(g); g.location=loc; g.rotation_euler=(0,0,turn); g.scale=(s,)*3; P=[]; pl=pbr('weathered_brown_planks',3.2,'#ecc397',bump=.8,dark=1.25); pd=pbr('weathered_brown_planks',2.6,'#c79a70',bump=.8,dark=1.1); be=BEAM('#8a6242')
    rows=15; nu=96
    for m in(-1,1):
        v=[];f=[]
        for r in range(rows):
            if (r+1)/rows>built+.001: break
            for i in range(nu+1):
                u=-1+2*i/nu
                for q,t in enumerate((r/rows,(r+1)/rows+.004)): p=hull(u*.998,t); off=.10*(1-q)+.02+.012*math.sin(i*1.7+r*5); v.append((p.x,m*(p.y+off),p.z-.03*(1-q)))
            b=r*(nu+1)*2; f+=[(b+i*2,b+i*2+2,b+i*2+3,b+i*2+1) for i in range(nu)]
        o=mesh('hull',v,f if m<0 else [x[::-1] for x in f],pl,False); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.12; q.offset=-1; P.append(o)
    def beamline(pts,r,mat=None):
        for a,b in zip(pts,pts[1:]): P.append(pole(a,b,r,mat or be,r,seg=8))
    for m in(-1,1):
        if built>=1: beamline([V((p.x,m*(p.y+.10),p.z+.05)) for p in(hull(-1+2*i/28,1) for i in range(29))],.13); beamline([V((p.x,m*(p.y+.16),p.z)) for p in(hull(-.97+1.94*i/28,.62) for i in range(29))],.09)
        if ribs:
            for i in range(17): u=-.92+1.84*i/16; beamline([V((p.x,m*max(0,p.y-.10),p.z+.05)) for p in(hull(u,j/7) for j in range(8))]+[V((hull(u,1).x,m*max(0,hull(u,1).y-.1),hull(u,1).z+.35))],.10)
    beamline([V((hull(-1+2*i/20,0).x,0,hull(-1+2*i/20,0).z-.08)) for i in range(21)],.20)
    for e in(-1,1): beamline([V((e*L_*(.995+.05*t),0,hull(e,t).z)) for t in np.linspace(0,max(.3,built),7)]+([V((e*L_*1.09,0,H+2.7))] if built>=1 else []),.20)
    if built>=1:
        v=[];f=[]
        for i in range(41): u=-.985+1.97*i/40; p=hull(u,.9); v+=[(p.x,-p.y,p.z),(p.x,p.y,p.z)]
        P.append(mesh('deck',v,[(i*2,i*2+2,i*2+3,i*2+1) for i in range(40)],pd,False))
    if cabin and built>=1:
        cz=H*.9-.1; cl,cw,ch=10.8,3.0,2.7
        for m in(-1,1):
            for r in range(6): P.append(box(cl*2,.12,ch/6+.03,(0,m*(cw+.03*(r%2)),cz+ch*(r+.5)/6),pd,bev=.02))
            P.append(box(.14,cw*2,ch,(m*cl,0,cz+ch/2),pd,bev=.02)); v=[(m*cl,-cw,cz+ch),(m*cl,cw,cz+ch),(m*cl,0,cz+ch+1.9)]; P.append(mesh('gable',v,[(0,1,2)],pd,False))
            rf=box(cl*2+1.4,4.1,.14,(0,m*1.75,cz+ch+.82),pbr('weathered_brown_planks',2.2,'#b0805a',bump=1),rot=(-m*.565,0,0),bev=.02); P.append(rf)
            for k in range(12): x=-cl-.5+k*(2*cl+1)/11; P.append(pole((x,m*3.55,cz+ch-.28),(x,0,cz+ch+2.02),.07,be,.07,seg=8))
            for k in range(7):
                x=-9+k*3; P.append(box(.9,.10,.8,(x,m*(cw+.08),cz+1.55),flat('#ffb45a' if glow else '#1c120c',.9,emit=glow),bev=.01)); P.append(box(1.15,.16,.12,(x,m*(cw+.10),cz+2.02),be,bev=.02)); P.append(box(1.15,.16,.12,(x,m*(cw+.10),cz+1.08),be,bev=.02)); [P.append(box(.12,.16,1.0,(x+q*.52,m*(cw+.10),cz+1.55),be,bev=.02)) for q in(-1,0,1)]
        P.append(pole((-cl-.8,0,cz+ch+2.05),(cl+.8,0,cz+ch+2.05),.13,be,.13))
    if built>=1:                                     # the great door in the side
        y=-(hull(0,.45).y+.14); z0,z1=1.25,4.05; P.append(box(2.7,.10,z1-z0,(0,y+.02,(z0+z1)/2),flat(inside,1,emit=.0 if not glow else .4),bev=0))
        for q in(-1,1): P.append(box(.24,.34,z1-z0+.5,(q*1.42,y-.06,(z0+z1)/2),be,bev=.03))
        P.append(box(3.3,.36,.26,(0,y-.06,z1+.12),be,bev=.03)); d=bpy.data.objects.new('door',None); link(d); d.parent=g; d.location=(0,y-.16,z0); k=[]
        for i in range(8): k.append(box(.31,.12,z1-z0,(-1.09+i*.312,0,(z1-z0)/2),pd,bev=.015))
        for zz in(.4,1.4,2.4): k.append(box(2.6,.10,.18,(0,-.09,zz),be,bev=.02))
        ln=z1-z0; ext=[box(2.5,.12,3.6,(0,.0,ln+1.75),pd,bev=.02)] if door(0)>0 or door(999)>0 else []
        for o in k+ext: o.parent=d
        ang=math.asin(min(1,z0/(ln+(3.55 if ext else 0)))); vary(d,'rotation_euler',lambda t:((math.pi/2+ang)*max(0,min(1,door(t))),0,0),n)
        if ext: vary(ext[0],'scale',lambda t:(1,1,max(.001,min(1,(door(t)-.0)*1.0))) ,n); vary(ext[0],'location',lambda t:(0,.0,ln-.05+1.8*max(.001,min(1,door(t)))),n)
    for p in P: p.parent=g
    return g
def logs(x,y,h,k=5,turn=0,seed=1):
    r=random.Random(seed); c,s_=math.cos(turn),math.sin(turn)
    for row in range(3):
        for i in range(k-row): q=(i-(k-row-1)/2)*.36; z=h(x,y)+.17+row*.31; a=r.uniform(1.6,2.0); pole((x-c*a-s_*q,y-s_*a+c*q,z),(x+c*a-s_*q,y+s_*a+c*q,z),.18,BEAM('#a87c54'),.165)
def meadow(s,ramp=DAY,amp=2.0,flat_r=14,seed=8,sun=(.5,-.5,.6),se=4.8,sc='#fff0d4',g=900,col=GRASS,clouds=.7,cc='#ffffff',rs=('#8aa08a','#7f98a0','#8aa4b8'),flowers=True,trees=True,area=(-34,34,-16,34)):
    h=rolling(amp,.05,flat_r,seed); terrain(h,(-80,80,-34,80),col(),.7); sky(ramp,sun=(sun,'#fff2d0',2.2,24),clouds=clouds,cloudcol=cc); sunlight(sun,se,sc,1); ridges(rs,seed+2); return h
def dress(h,area,n=900,keep=None,seed=5,fl=True,cols=('#5a7a34','#b2c468')):
    scatter(grass_tuft(cols,26,.26,seed),spread(n,area,h,seed,(.5,1.3),keep))
    if fl:
        for i,c in enumerate(('#f0a0b8','#f6d860','#ffffff','#9a8ae0')): scatter(flower(c,seed=i+1),spread(n//12,area,h,seed+11+i,(.6,1.1),keep))
family=(('noahwife',1),('shem',1),('japheth',1),('wife2',1))
# ------------------------------------------------------------------
def sad(s):
    h=rolling(1.6,.05,16,2); terrain(h,(-60,60,-30,70),SAND('#cfc0a8'),.6); sky(GREY,clouds=1,cloudcol='#6a717c',light=1.3); sunlight((-.4,-.6,.6),2.2,'#dfe4ee',5); lamp('AREA',(3,-9,5),260,'#ffd8b0',6,look=(0,0,1)); ridges(('#7d828a','#747b86','#6c7480'),2)
    house(-3.4,5,4.6,4,3,.15,0,seed=3); house(3.6,5.6,4.8,4,3.6,-.15,0,seed=5,awning=('#7a5a4a','#a89a84')); house(-9,7,4.4,4,3.4,.4,0,seed=8); house(9.4,8,4.4,4,3,-.4,0,seed=9); house(0,12,6,4,4.2,0,0,seed=12); tree(-6.6,1.5,3.4,4,h(-6.6,1.5)); grass(h,(-14,14,-7,16),240,('#8a7f52','#b0a070'),(.4,1.1),keep=lambda x,y:abs(x)>3 or y<-2); scatter('stone_01',spread(60,(-12,12,-6,9),h,8,(.4,1.2)))
    a=s.person('neigh',(-1.0,.35),82,ground=h); b=s.person('keeper',(.35,.25),-84,ground=h); a.look(0,head(b)); b.look(0,head(a)); r=random.Random(3)
    for p,o in((a,0),(b,.9)):
        p.pose(0,'stand',frown=1.,smile=0.,open=.1)
        for i in range(8): t=o+i*1.75; p.pose(t,'point',rh=(-.16,-.50,1.22+.10*r.random()),lh=(.26,-.16,.9),frown=1.,smile=0.,open=.5,spine=(7.,0.,0.)); p.pose(t+.85,'open',rh=(-.34,-.30,1.16),lh=(.34,-.26,1.05),frown=1.,smile=0.,open=.05,spine=(-2.,0.,0.))
    jar((-.28,-.25,0),1.0,'#b5623c'); c=s.person('wife2',(2.5,1.3),30,ground=h); c.pose(0,'stand',lh=(.10,-.28,1.05),rh=(-.09,-.28,1.05),sad=1.,smile=0.,head=(16.,0.,0.)); c.look(1.0,head(b,1.3)); c.look(4,None,1.5)
    k=s.person('shepboy',(-2.7,-.55),40,ground=h); k.pose(0,'sit',lh=(.10,-.42,.72),rh=(-.10,-.42,.72),sad=1.,smile=0.,head=(26.,0.,0.)); prop('boulder_01',(-2.78,-.40,h(-2.7,-.4)-.42),.62,1); k.look(6,(3,-6,1.0),1.2); d=s.beast('dog',(-3.5,-1.0),60,ground=h); d.key(0,neck=20.); d.look(0,(-2.7,-.6,.9))
    camera([(0,(3.6,-8.6,3.6),(-.2,2.5,1.9),32),(s.T,(-1.2,-5.4,1.55),(-.9,.2,1.05),36)],s.n,fstop=3.5,focus=(-.6,.2,1.2)); s.grade(fog=('#8d939b',12,110,.65),exposure=.1,bloom=.2)
def hero(s,ramp=GOLD):
    h=lambda x,y:.9*math.exp(-(x*x+y*y)/40)+.6*noise.noise(V((x*.06,y*.06,3)))*min(1,math.hypot(x,y)/9)-max(0,y-9)*.10; terrain(h,(-60,60,-20,70),GRASS('#d8c890'),.55); dress(h,(-12,12,-6,10),700,lambda x,y:math.hypot(x,y)>.7,cols=('#7f8a3c','#d8c870')); return h
def noah(s):
    h=hero(s); sky(GOLD,sun=((-.25,.9,.16),'#ffe0a0',2.2,34),clouds=.7,cloudcol='#ffd0a0'); sunlight((-.35,.75,.30),5,'#ffc888',1.2); lamp('AREA',(3,-5,3),150,'#ffe0c0',4,look=(0,0,1.5)); ridges(('#c09080','#a88a94','#9a90a8'),4,(60,95,140)); tree(3.4,2.4,4.6,3,h(3.4,2.4)); tree(-8,6,4,7,h(-8,6)); p=s.person('noah',(0,0),-18,ground=h); p.pose(0,'kneel',lh=(.045,-.25,1.08),rh=(-.045,-.25,1.08),head=(20.,0.,0.),shut=1.,smile=.4); p.pose(2.2,'kneel',lh=(.045,-.25,1.08),rh=(-.045,-.25,1.08),head=(0.,0.,0.),shut=0.,smile=.6); p.look(2.0,(-4,-5,5),1.4); s.beast('sheep',(-2.3,1.6),120,ground=h).key(0,neck=38.); s.beast('lamb',(-1.6,2.3),60,scale=.6,ground=h)
    camera([(0,(1.9,-5.2,1.6),(.1,0,1.75),34),(s.T,(.9,-3.0,1.75),(.02,0,1.82),44)],s.n,fstop=2.8,focus=head(p,1.0)); s.grade(fog=('#f0b890',14,120,.6),bloom=.4,exposure=.2); motes(60,(-3,3,-2,3,.6,3.5),.004,'#ffe8b0',4,s.n)
def call(s):
    h=hero(s); sky(GOLD,sun=((-.2,.85,.45),'#fff0c8',5,40),clouds=1,cloudcol='#ffe8c8'); sunlight((-.3,.5,.6),4.2,'#ffdca0',1.5); k=lamp('AREA',(-2.0,-3.0,5.2),60,'#ffe6b0',1.6,look=(0,0,1.8)); vary(k.data,'energy',lambda t:60+440*min(1,max(0,(t-.3)/2)),s.n); ridges(('#c09080','#a88a94','#9a90a8'),4,(60,95,140)); tree(3.6,3.0,4.6,3,h(3.6,3.0)); [beam((-5+x,10,16),(-1+x*.4,1.4+abs(x)*.3,0),.8,1.6,'#ffe6b0',.16) for x in(-2.6,0,2.6)]
    p=s.person('noah',(0,0),-10,ground=h); p.look(0,(-5,-6,1.5)); p.look(.8,(-2.4,-4.5,5.5),.9); p.pose(0,'stand'); p.pose(1.2,'open',lh=(.34,-.30,1.02),rh=(-.34,-.30,1.02),wide=.6,brow=.8,open=.25,smile=.2); p.pose(4.6,'stand',lh=(.22,-.30,1.02),rh=(-.04,-.22,1.14),wide=.2,brow=.5,open=0.,smile=.5); p.pose(8.0,'pray',head=(0.,0.,0.),smile=.7,brow=.4); motes(140,(-3,3,-1.5,3,.8,5),.006,'#ffe8b0',10,s.n)
    camera(cuts((0,4.4,[((2.4,-6.2,1.5),(-.1,0,2.35),30),((1.9,-5.2,1.5),(-.1,0,2.3),32)]),(4.4,s.T,[((-.95,-2.0,2.05),(.0,0,2.36),46),((-.75,-1.75,2.05),(.0,0,2.38),48)])),s.n,fstop=2.8,focus=head(p,1.5)); s.grade(fog=('#f4c8a0',14,120,.55),bloom=.45,exposure=.05)
def yard(s,built,seed=8,sky_=DAY,**k):
    h=meadow(s,sky_,1.6,24,seed,**k); return h
def hammer(p,side='R'):
    g=pole((0,0,-.05),(0,0,.30),.017,BEAM('#c09060'),.015); b=box(.06,.17,.07,(0,0,.30),flat('#6a6a70',.35,metal=.8),bev=.012); b.parent=g; p.give(g,side,up=False,rot=(0,0,0)); return g
def swing(p,t0,t1,every=.8,lo=(-.10,-.46,1.02),hi=(-.22,-.22,1.46),**k):
    t=t0
    while t<t1: p.pose(t,'stand',rh=hi,grip=1.,**k); p.pose(t+every*.42,'stand',rh=lo,grip=1.,**k); p.pose(t+every*.55,'stand',rh=lo,grip=1.,**k); t+=every
def plank(loc,l=3,turn=0,z=.0): return box(l,.26,.05,(loc[0],loc[1],loc[2]+z),WOOD(1,'#d0a070'),rot=turn,bev=.01)
def trestle(x,y,z,turn=0):
    c,s_=math.cos(turn),math.sin(turn); P=lambda a,b,q:(x+a*c-b*s_,y+a*s_+b*c,z+q)
    for m in(-1,1): [pole(P(m*.75,q*.30,0),P(m*.75,-q*.10,.72),.035,BEAM('#a87c50')) for q in(-1,1)]
def build(s):
    h=yard(s,.55); ark((3,11,.3),0,1,s.n,built=.55,ribs=True); [pole((x,6.2,0),(x,6.2,4.6),.07,BEAM('#a07850')) for x in(-9,-5,-1,3,7,11)]; [pole((-9.4,6.2,z),(11.4,6.2,z),.06,BEAM('#a07850')) for z in(2.2,4.2)]; [plank((-4+i*4,6.1,2.28),4.1) for i in range(4)]
    logs(-5.2,1.5,h,6,.3); logs(8.2,2.0,h,5,-.2,2); trestle(.9,-.35,h(0,0)); plank((.9,-.35,.75),2.4); [plank((-3.4+.05*i,-2.0+.1*i,.05*i+.03),2.6,.1*i) for i in range(4)]; [plank((5+.03*i,-.8,.05*i+.03),3,.05*i) for i in range(5)]
    dress(h,(-16,16,-8,10),500,lambda x,y:abs(y)>2.6 or abs(x)>7); tree(-12,9,5,3,h(-12,9)); tree(16,8,5,7,h(16,8)); a=s.person('noah',(.75,.45),0,ground=h); hammer(a); a.look(0,(.8,-.35,.8)); swing(a,0,s.T,.85,lh=(.24,-.44,.90),spine=(12.,0.,0.),smile=.6); b=s.person('shem',(-4.8,-.2),10,ground=h); c=s.person('japheth',(-.0,0),0,ground=h)
    c.walk([(-7.5,-2.6),(-2,-2.4),(3.6,-2.2)],-.5,s.T+1); c.pose(0,'stand',rh=(-.20,-.10,1.42),lh=(.24,-.22,1.18),grip=.7,smile=.7); pk=box(.22,2.8,.05,(0,0,0),WOOD(1,'#d0a070'),bev=.01); c.give(pk,'chest',loc=(-.21,-.05,1.46)); hammer(b); trestle(-4.7,-1.0,h(0,0)); plank((-4.7,-1.0,.75),2.2); swing(b,.35,s.T,.9,lh=(.24,-.44,.90),spine=(12.,0.,0.)); b.look(0,(-4.8,-1.0,.8)); w=s.person('noahwife',ground=h); w.walk([(9,-1.2),(5.2,-1.4),(3.2,-1.2)],0,s.T); w.pose(0,'stand',lh=(.16,-.32,1.02),rh=(-.16,-.32,1.02)); bs=prop('wicker_basket_01',(0,0,0),.7); bs['sz']=.7; w.give(bs,'chest',loc=(0,-.36,.92))
    camera([(0,(-6.0,-9.0,1.7),(1.0,5,2.5),30),(s.T,(-1.5,-7.4,1.6),(1.3,5,2.2),32)],s.n,fstop=5,focus=head(a)); s.grade(fog=('#cfe0e4',18,150,.55),bloom=.2,exposure=-.05); motes(50,(-4,4,-3,3,.3,3),.004,'#fff0c8',2,s.n)
def laugh(s):
    h=yard(s,.8,sun=(-.5,-.5,.55)); ark((1,11,.3),0,1,s.n,built=.8,ribs=True); trestle(1.9,.6,0); plank((1.9,.6,.75),2.4); logs(6.2,2.4,h,5,.2); dress(h,(-14,14,-7,9),420,lambda x,y:abs(y)>2.2 or abs(x)>6); tree(-9,7,5,3,h(-9,7)); a=s.person('noah',(1.8,1.35),0,ground=h); hammer(a); a.look(0,(1.9,.6,.8)); swing(a,0,s.T,.85,lh=(.24,-.44,.90),spine=(12.,0.,0.)); a.look(2.5,(-1.2,-.7,1.5),.5); a.look(4.2,(1.9,.6,.8),.6)
    b=s.person('neigh',(-1.5,-.7),62,ground=h); s.says(b,0); b.look(0,(2,9,3)); b.pose(0,'point',lh=(.24,-.05,.98),lp=(1,.5,0),smile=1.,brow=.7); b.pose(2.6,'hipshands',smile=1.,brow=.7); b.look(2.4,head(a))
    for i in range(6): b.key(2.9+i*.42,spine=(6. if i%2 else -7.,0.,0.),open=.5 if i%2 else .15)
    c=s.person('keeper',(-2.6,-.25),70,ground=h); c.look(0,(2,9,3)); c.look(1.6,head(b)); c.pose(0,'stand',lh=(.10,-.22,1.0),rh=(-.08,-.22,1.0),smile=.9)
    for i in range(12): c.key(1.8+i*.40,spine=(5. if i%2 else -6.,0.,0.),open=.45 if i%2 else .1)
    camera([(0,(-3.6,-6.0,1.7),(.6,3,1.9),32),(s.T,(-2.9,-5.3,1.6),(.6,3,1.75),34)],s.n,fstop=4,focus=(-1.4,-.6,1.4)); s.grade(fog=('#cfe0e4',18,150,.55),bloom=.2,exposure=-.05)
def ready(s):
    h=yard(s,1,sun=(-.55,-.5,.5),se=5.2,sc='#ffe8c0'); ark((0,11,.3),0,1,s.n,door=lambda t:1); dress(h,(-24,24,-13,10),900,lambda x,y:abs(x)>2.2 or y<-6); tree(-19,8,6,3,h(-19,8)); tree(20,9,6,7,h(20,9)); tree(-13,-6,4.5,5,h(-13,-6)); logs(10,2,h,6,.1)
    for i,(nm,x,y) in enumerate((('noah',-.5,-1.2),('noahwife',.35,-1.1),('shem',1.4,-.5),('japheth',-1.6,-.6),('wife2',2.2,-.9))): p=s.person(nm,(x,y),180+(-8+i*4),ground=h); p.look(0,(0,11,8)); p.pose(0,'stand'); (p.pose(2.5,'open',lh=(.42,-.2,1.2),rh=(-.42,-.2,1.2)) if i==0 else p.pose(3+.4*i,'praise',lh=(.34,-.2,1.6),rh=(-.34,-.2,1.6)) if i in(2,3) else 0)
    camera([(0,(-3.5,-9.5,1.3),(0,8,3.4),28),(s.T,(-9.5,-16,6.4),(0,8,3.9),30)],s.n,fstop=7,dof=False); s.grade(fog=('#d6e4e6',22,170,.55),bloom=.22,exposure=-.05)
PAIRS=[('elephant',.0,-.55,'walk',1),('giraffe',0,.5,'walk',1),('lion',0,0,'walk',1)]
def parade(s,h,x0,line,speed=1.0,T0=-1):
    """Animals two by two: line = [(name, partner, scale)]"""
    x=x0; T=s.T+1; out=[]
    for i,(a,b,sc,ln,gap) in enumerate(line):
        for j,(nm,dy) in enumerate(((a,-gap/2),(b,gap/2))):
            q=s.beast(nm,ground=h,scale=sc*(1 if j==0 else .94)); dx=.35*j; q.walk([(x+dx,dy-1.0),(x+dx-speed*(T-T0)*.5,dy-1.0+.05*math.sin(i)),(x+dx-speed*(T-T0),dy-1.0)],T0,T); out.append(q)
        x+=ln
    return out
def two(s):
    h=yard(s,1,sun=(.5,-.55,.5),se=5,sc='#ffe8c0'); ark((-7,12.5,.3),0,1,s.n,door=lambda t:1); dress(h,(-16,20,-10,10),900,lambda x,y:abs(y+1)>1.7,cols=('#5a7a34','#b2c468')); tree(9,8,5.4,3,h(9,8)); tree(16,6,5,7,h(16,6)); r=random.Random(2)
    L=parade(s,h,-1.8,[('lamb','lamb',.62,1.4,.7),('goat','goat',1,2.0,.9),('zebra','zebra',1,2.6,1.1),('lion','lioness',1,2.9,1.2),('camel','camel',1,3.4,1.5),('elephant','elephant',1,5.0,2.5),('giraffe','giraffe',1,3.5,1.8)],1.0)
    for q in L[10:12]: q.key(0,trunk=0.); q.key(2.5,trunk=-55.); q.key(5,trunk=0.)
    for i in range(6): bird(s.n,lambda t,i=i:(6-2.3*t+i*.8+.3*math.sin(t+i),1.5+i%2*.9,4.6+.35*i%1.4+.25*math.sin(t*1.7+i*2)),.26,(('#ffffff','#e6e2da'),('#5a9ad8','#2f5f9a'),('#f0b040','#c07a20'))[i//2],3.4+.2*i,i)
    n=s.person('noah',(-5.4,-2.9),140,ground=h); n.look(0,(-1,-1,1.0)); n.look(3,(4,-1,1.8),1.5); staff(n); n.pose(0,'staff',lh=(.40,-.32,1.12),lgrip=.1,smile=.9); n.pose(3,'staff',lh=(.44,-.10,1.35),lgrip=.1,smile=1.)
    camera([(0,(-5.6,-9.6,1.5),(-1.0,1.5,1.9),30),(s.T,(-2.0,-11.4,2.5),(3.2,1.5,2.4),29)],s.n,fstop=6,dof=False); s.grade(fog=('#d6e4e6',22,170,.5),bloom=.22,exposure=-.1); motes(50,(-6,8,-5,3,.3,3),.005,'#fff0c8',2,s.n)
def door(s):
    h=yard(s,1,sky_=STORM,sun=(-.4,-.6,.6),se=1.5,sc='#b8c8e8',clouds=1,cc='#2a3448',rs=('#3a4656','#354152','#303c4e')); shut=lambda t:1-ease3((t-3.0)/2.4); ark((0,7,.3),0,1,s.n,door=shut,glow=2.2,inside='#c07a38'); l=lamp('AREA',(0,2.7,3.0),240,'#ffc070',1.6,look=(0,-3,.3)); vary(l.data,'energy',lambda t:240*max(0,shut(t)),s.n); k=lamp('AREA',(0,-1.5,9),0,'#ffe6b0',3,look=(0,3,2)); vary(k.data,'energy',lambda t:900*math.exp(-((t-4.3)/1.5)**2),s.n); beam((0,1,16),(0,2.2,.5),1.2,2.4,'#ffe6b0',.10); lamp('AREA',(-7,-8,6),320,'#a8bce8',5,look=(0,4,2)); dress(h,(-14,14,-9,5),600,lambda x,y:abs(x)>1.7,fl=False,cols=('#43583a','#7f9060')); tree(-13,8,5,3,h(-13,8)); tree(13,9,5,7,h(13,9))
    rain(s.n,(-9,9,-7,6),10,2200,13,start=5.0); up=lambda x,y:max(h(x,y),1.45*max(0,min(1,(y+1.1)/5.6)))
    a=s.person('noah',(-.3,-1.6),0,ground=up); a.walk([(-.3,-1.6),(-.25,1.0),(-.15,3.8)],-.4,3.2); a.pose(0,'stand'); a.look(0,(0,6,2.4)); b=s.person('noahwife',(.5,-.7),0,ground=up); b.walk([(.5,-.7),(.45,1.8),(.35,4.4)],-.4,3.0); b.look(0,(0,7,2.4))
    for x,y,t1 in((-.7,.5,2.2),(.1,1.1,2.1)): q=s.beast('lamb',ground=up,scale=.62,gait='trot'); q.walk([(x,y),(x*.8,y+2),(x*.5,4.6)],-.3,t1)
    camera([(0,(3.4,-7.4,1.7),(0,3.5,2.7),32),(s.T,(1.2,-9.6,2.2),(0,3.5,3.3),30)],s.n,fstop=5,focus=(0,3,2.5)); s.grade(fog=('#3f4c60',14,120,.6),bloom=.5,bloom_at=.95,exposure=.8)
def ease3(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def float_(g,n,z=0,a=1,sp=1,x=lambda t:0):
    R.bake(g,'location',np.array([(g.location.x+x(i/24),g.location.y,z+a*.55*math.sin(i/24*.9*sp)+a*.2*math.sin(i/24*1.7*sp+1)) for i in range(n)],np.float32)); R.bake(g,'rotation_euler',np.array([(a*.05*math.sin(i/24*.8*sp+1),a*.075*math.sin(i/24*.9*sp+1.4),g.rotation_euler.z+a*.02*math.sin(i/24*.5)) for i in range(n)],np.float32))
def storm(s):
    sky(STORM,clouds=1,cloudcol='#1a2438',light=1.3); sunlight((.3,.5,.6),1.3,'#a8c0f0',3); lamp('AREA',(-14,-16,12),2600,'#9fb4e6',9,look=(0,6,2)); g=ark((2,10,0),.32,1,s.n,glow=6); float_(g,s.n,-1.7,1.6,1.1); sea(s.n,2.6,16,1.3,0,64,5,'#2f6c86','#0b2a42',11,1.15,y0=20); rain(s.n,(-10,12,-15,10),13,3600,17,.18); fl=lamp('SUN',(-6,20,20),0,'#dfe8ff',.5,look=(0,0,0)); F=lambda t:sum(e*math.exp(-abs(t-a)*22) for a,e in((1.6,7),(1.78,4),(5.4,8),(5.62,5),(8.9,6))); vary(fl.data,'energy',F,s.n); fr=lamp('AREA',(-10,-14,14),0,'#dfe8ff',6,look=(0,8,3)); vary(fr.data,'energy',lambda t:900*F(t),s.n); ridge(95,6,'#2a3648',seed=4)
    camera([(0,(-13,-16,3.6),(2,9,3.6),30),(s.T,(-7,-14.5,4.8),(2,9,3.4),30)],s.n,fstop=8,dof=False,shake=.05); C.scene.camera.data.clip_start=3.4; s.grade(fog=('#3a4860',18,110,.75),bloom=.45,bloom_at=.95,exposure=.75)
def inside(s):
    w=WOOD(1.3,'#a87848'); b=BEAM('#8a6242'); box(12,8,.2,(0,0,-.1),WOOD(1.2,'#8f6640'),bev=0)
    for i in range(12): box(12,.12,.32,(0,3.2,.16+i*.31),w,rot=(0,0,0),bev=.02)
    for i in range(7): x=-4.8+i*1.6; pole((x,3.05,0),(x,3.05,3.4),.10,b); pole((x,3.1,3.2),(x,-4,3.5),.10,b)
    box(12,8,.1,(0,0,3.6),w,bev=0); [box(.12,8,.32,(m*5.6,0,.16+i*.31),w,bev=.02) for m in(-1,1) for i in range(12)]; [pole((x,.9,0),(x,.9,1.05),.06,b) for x in(-4.6,-2.9,2.9,4.6)]; [pole((a,.9,z),(c,.9,z),.045,b) for a,c in((-4.6,-2.9),(2.9,4.6)) for z in(.5,.95)]
    straw(6000,(-5.2,5.2,-2.0,3.0),0,5,.26,height=.06); haystack((-4.6,2.4,0),.9,.7,2); haystack((4.4,2.3,0),1.0,.8,3); lanterns=[lantern((x,1.0,2.35),1.6,s.n,95,hang=1,seed=i) for i,x in enumerate((-2.2,2.3))]; lamp('AREA',(0,-3.6,2.9),110,'#ffc88a',2.4,look=(0,.5,.7)); lamp('AREA',(-4.6,-3,2.6),40,'#8fa8e8',2,look=(0,1,.8))
    e=s.beast('elephant',(-3.6,2.1),50,scale=.92); e.key(0,trunk=10.); g=s.beast('giraffe',(3.7,2.0),-40,scale=.62); l=s.beast('lion',(-1.2,.5),70); l.key(0,lie=1.); l2=s.beast('lioness',(-.1,1.5),-20); l2.key(0,lie=1.); [s.beast('sheep',(x,y),f).key(0,lie=1.) for x,y,f in((1.4,1.7,-40),(2.3,.6,-80))]; z=s.beast('zebra',(1.0,2.5),-15); lm=s.beast('lamb',(.5,-.35),-120,scale=.62); s.beast('dog',(-2.3,-.7),60).key(0,lie=1.)
    n=s.person('noah',(-.35,-.55),52); n.pose(0,'kneel',lh=(.02,-.52,.86),rh=(-.22,-.50,.80),smile=.95,head=(8.,0.,0.)); n.look(0,(.4,-.4,.75)); f=s.person('noahwife',(1.6,-.5),-60); f.pose(0,'stand',lh=(.15,-.34,.98),rh=(-.15,-.34,.98),smile=.9); bk=prop('wicker_basket_01',(0,0,0),.62); bk['sz']=.62; f.give(bk,'chest',loc=(0,-.36,.90)); f.look(0,(.4,-.4,.7)); lm.look(0,(-.2,-.6,.9)); l.look(0,(.3,-.4,.7)); motes(80,(-3,3,-1.5,2,.4,3),.004,'#ffe2a0',5,s.n)
    camera([(0,(1.4,-5.0,1.9),(0,.6,1.15),30),(s.T,(.7,-3.9,1.6),(0,.5,1.0),33)],s.n,fstop=4,focus=(.1,-.4,1)); s.grade(bloom=.45,bloom_at=1.0,exposure=.55)
def calm(s):
    sky(GOLD,sun=((-.30,.92,.13),'#fff0c0',2.6,46),clouds=.8,cloudcol='#ffd8b0'); sunlight((-.45,.72,.26),5.2,'#ffcf90',1.2); lamp('AREA',(-12,-16,10),4000,'#ffd8c0',9,look=(4,8,3)); g=ark((8.5,15,0),-.72,1,s.n); float_(g,s.n,-1.5,.35,.7); sea(s.n,.42,7,.7,0,60,5,'#4a90a8','#164a6a',11,.7,y0=20); ridge(120,10,'#c0989a',5); ridge(165,20,'#a898b4',9); [bird(s.n,lambda t,i=i:(-9+1.2*t+i*1.2,9+i*.6,7.2+.4*math.sin(t+i)+.5*(i%3)),.42,('#ffffff','#d8dce4'),2.2,i,glide=1) for i in range(5)]
    for i in range(3): prop('namaqualand_cliff_01',(-19+i*3.6,30+i*4,-1.6-.6*i),1.4,i*1.3)
    camera([(0,(-9,-15,5.6),(3.5,10,3.8),30),(s.T,(-7.5,-15.5,3.2),(3.0,10,3.6),31)],s.n,fstop=8,dof=False); s.grade(fog=('#f6c8a4',26,170,.62),bloom=.45,exposure=.05)
def dove(s):
    sky(CLEAR,sun=((.4,.7,.5),'#fff4d8',2,26),clouds=.8); sunlight((.55,-.45,.6),4.6,'#fff0d4',1); sea(s.n,.35,7,.7,-5.2,60,5,'#3f9ab4','#17557a',10,.7,y0=36); ridge(110,9,'#8fb0b8',5); pd=pbr('weathered_brown_planks',1.8,'#b98656',bump=.9); be=BEAM('#9a7048'); box(14,5,.2,(0,.3,-.1),pd,bev=0); lamp('AREA',(-3,-5,3),120,'#ffe6cc',3,look=(0,0,1.3))
    for z in(.35,.72,1.05): pole((-7,2.2,z),(7,2.2,z),.07 if z>1 else .045,be)
    for i in range(10): pole((-6.3+i*1.4,2.2,0),(-6.3+i*1.4,2.2,1.1),.06,be)
    n=s.person('noah',(.25,.35),-62); land=s.at(0,.42); hand=(-.42,-.44,1.32); n.pose(0,'stand',lh=(.26,-.2,.95),rh=(-.30,-.35,1.1)); n.pose(1.2,'stand',lh=(.26,-.2,.95),rh=hand,rp=(-.6,.4,-1),grip=.25,brow=.6,smile=.7); n.key(land+.2,rh=hand); n.key(land+1.5,rh=(-.36,-.44,1.28),smile=1.)
    Hn=lambda:None; ang=math.radians(-62); w=Matrix.Rotation(ang,3,'Z')@V((-.36,-.60,1.34)); tip=V((.25,.35,0))+w; pts=[(0,V((-9,14,3.2))),(land*.55,V((-4.2,6.5,2.9))),(land*.85,tip+V((-.7,1.0,.45))),(land,tip+V((0,0,.05)))]
    def path(t):
        if t>=land: return tip+V((0,0,.05+.004*math.sin(t*2)))
        for (a,p),(b,q) in zip(pts,pts[1:]):
            if t<=b: u=(t-a)/(b-a); return p.lerp(q,u if b!=land else 1-(1-u)**2)+V((0,0,.10*math.sin(t*5)*(1-t/land)))
    d=bird(s.n,path,.40,('#ffffff','#ece8e0'),4.2,1,sprig=True,face=math.radians(118)); n.look(0,lambda t:tuple(path(t)+V((0,0,.08)))); w2=s.person('noahwife',(1.25,.75),-72); w2.look(0,lambda t:tuple(path(t))); w2.pose(land,'stand',lh=(.045,-.25,1.08),rh=(-.045,-.25,1.08),smile=1.)
    camera([(0,(1.7,-3.6,1.7),(-.6,2.5,1.75),32),(land,(-.4,-2.9,1.62),(-.10,.5,1.45),36),(s.T,(-1.05,-2.1,1.55),(-.08,.35,1.46),42)],s.n,fstop=2.8,focus=lambda t:(.1,.2,1.4)); s.grade(fog=('#d8ecf0',20,150,.5),bloom=.28,exposure=.0)
def peak(s,ramp=CLEAR,arkpos=(0,9,1.0),turn=-.08,sun=(-.5,-.5,.6),d=lambda t:1,keep=lambda x,y:abs(x)>2.2):
    h=lambda x,y:.9*noise.noise(V((x*.07,y*.07,6)))*min(1,max(0,math.hypot(x,y)-6)/10)+.03*noise.noise(V((x,y,2)))-max(0,y-20)*.35-max(0,abs(x)-22)*.30; terrain(h,(-60,60,-26,60),GRASS('#c4d890'),.6); sky(ramp,sun=(sun,'#fff2d0',2,24),clouds=.8); sunlight(sun,4.8,'#fff0d0',1); ark((arkpos[0],arkpos[1],.25),turn,1,s.n,door=d); prop('namaqualand_cliff_01',(-15,10,-1),1.1,.4); prop('rock_face_01',(17,12,-1),1.3,2); rocks(h,(-24,24,-10,8),20,5,lambda x,y:abs(x)>8); ridge(80,14,'#9ab8b8',seed=6); ridge(120,30,'#9ab4cc',seed=9); ridge(170,48,'#a8c0dc',seed=12); dress(h,(-20,20,-12,6),1100,keep); return h
def land(s):
    h=peak(s,d=lambda t:ease3((t-.4)/2.0)); T=s.T
    def out(nm,x1,y1,t0,sc=1,sp=1.2,dx=0,gait='walk'):
        q=s.beast(nm,ground=lambda x,y:max(h(x,y),1.45*max(0,min(1,(y+1.1)/5.6)) if abs(x)<1.4 else 0),scale=sc,gait=gait); q.walk([(dx,8.8),(dx*1.05,-1.4),(x1*.6,(y1-1.4)*.62),(x1,y1)],t0,t0+(10.4+math.hypot(x1,y1))/sp); return q
    out('lamb',-1.6,-6.5,.3,.62,1.7,-.5,'trot'); out('lamb',-.6,-7.2,.7,.62,1.7,.2,'trot'); out('dog',1.2,-7.4,.8,1,2.1,.6,'trot'); out('zebra',-4.2,-5.4,1.2,1,1.7,-.5); out('zebra',-5.4,-3.6,1.8,.95,1.7,.4); out('lion',3.4,-5.4,3.0,1,1.7,.5); out('lioness',4.8,-4.0,3.7,1,1.7,-.4)
    for i in range(9): bird(s.n,lambda t,i=i:(.4*math.sin(i*2)+(i-4)*.9*max(0,t-2.2),3-1.6*max(0,t-2.2)*(1+.1*(i%3)),3.2+1.0*max(0,t-2.2)**.9+.2*math.sin(t*2+i)) if t>2.2 else (0,8,3),.28,(('#ffffff','#e6e2da'),('#5a9ad8','#2f5f9a'),('#f0b040','#c07a20'))[i%3],3.6,i)
    for nm,x,y,f in(('noah',-2.7,.4,60),('noahwife',-3.5,.9,60),('shem',2.7,.6,-60)): p=s.person(nm,(x,y),f*1.0,ground=h); p.pose(0,'stand'); p.pose(1.5,'praise' if nm!='noahwife' else 'open',smile=1.); p.pose(5,'open',smile=1.); p.look(0,(0,4,1.5)); p.look(4,(0,-2,1.5),1.5)
    camera([(0,(3.6,-7.4,1.4),(0,5,2.9),28),(T,(-4.2,-11.0,2.6),(0,3,2.2),28)],s.n,fstop=7,dof=False); s.grade(fog=('#d8ecf0',24,180,.55),bloom=.25,exposure=-.1)
def thanks(s):
    h=peak(s,GOLD,(5,13),.25,(-.55,.45,.35)); lamp('AREA',(3,-6,4),260,'#ffe0c0',5,look=(0,0,1)); r=random.Random(5)
    for i in range(26): a=i*.785+(i//8)*.4; q=i//8; prop('boulder_01' if i%3 else 'stone_01',(math.cos(a)*.46*(1-.05*q),1.0+math.sin(a)*.42*(1-.05*q),q*.23-.05),(.26 if i%3 else 1.9)*r.uniform(.85,1.1),a)
    box(1.05,.95,.12,(0,1.0,.80),pbr('rock_face_03',1.2,'#d8c8a8'),bev=.05,wob=.04); fire((0,1.0,.88),s.n,.62,70); F=[('noah',(-.1,-.5),180),('noahwife',(-1.05,-.35),165),('shem',(.95,-.35),195),('japheth',(1.85,.15),215),('wife2',(-1.95,.2),145)]
    for i,(nm,p,f) in enumerate(F): q=s.person(nm,p,f,ground=h); q.look(0,(0,1,1.0)); q.pose(0,'kneel',lh=(.045,-.25,1.08),rh=(-.045,-.25,1.08),smile=.8); (q.pose(1.4,'kneel',lh=(.36,-.28,1.36),rh=(-.36,-.28,1.36),smile=.9),q.look(1.2,(0,6,5.0),1.2)) if i==0 else (q.key(2+.3*i,shut=1.),q.key(4+.2*i,shut=0.))
    camera([(0,(3.6,-3.0,1.75),(-.1,.3,1.0),32),(s.T,(2.4,-3.9,1.9),(-.1,.5,1.15),32)],s.n,fstop=3.5,focus=(0,-.2,1)); s.grade(fog=('#f4d0a8',18,150,.55),bloom=.35,exposure=.05)
AFTER=[(0,'#d8e4ea'),(.10,'#a4c2d8'),(.32,'#6f98c4'),(1,'#3d64a0')]
def rainbow_shot(s):
    h=peak(s,AFTER,(-9,16),.35,(-.45,-.65,.5)); S.rainbow(s.n,(6,66,-10),44,6.5,lambda t:.62*ease3((t-.7)/2.6)); F=[('noah',(-.3,-1.0),178),('noahwife',(-1.15,-.9),170),('shem',(.8,-.7),186),('japheth',(1.65,-1.0),194),('wife2',(-2.0,-1.1),165)]
    for i,(nm,p,f) in enumerate(F): q=s.person(nm,p,f,ground=h); q.look(0,(0,20,4)); q.look(1.4+.2*i,(6,60,30),1.0); q.pose(0,'stand'); q.pose(2.2+.3*i,('praise','stand','point','praise','open')[i],**(dict(lh=(.045,-.25,1.08),rh=(-.045,-.25,1.08)) if i==1 else dict(rh=(-.30,-.50,1.62)) if i==2 else {}),smile=1.)
    s.beast('lamb',(2.6,-1.4),160,scale=.62,ground=h); s.beast('dog',(-2.9,-1.6),200,ground=h); s.beast('elephant',(7.5,4.5),-150,ground=h); s.beast('giraffe',(10.5,7),-120,ground=h); s.beast('zebra',(5,2.2),-100,ground=h).key(0,neck=40.); [bird(s.n,lambda t,i=i:(-8+2.0*t+i*1.1,12+i*.5,7.5+.3*math.sin(t+i)+.4*(i%3)),.34,('#ffffff','#d8dce4'),2.6,i,glide=1) for i in range(5)]
    camera([(0,(.4,-6.2,1.35),(1.2,8,3.8),28),(s.T,(-.3,-8.4,2.2),(1.8,8,5.0),27)],s.n,fstop=8,dof=False); s.grade(fog=('#cfe0ec',24,190,.5),bloom=.3,exposure=-.05)
def end(s):
    h=peak(s,CLEAR,(9,17),-.3,(-.5,-.6,.55)); S.rainbow(s.n,(-3,66,-8),42,6.5,lambda t:.62); n=s.person('noah',(-.35,-1.6),8,ground=h); n.pose(0,'stand',lh=(.30,-.12,1.0)); n.pose(1.0,'open',lh=(.45,-.15,1.35),smile=1.); n.look(0,(1.5,-7,1.6)); n.look(3.5,(-3,40,30),1.3); n.key(3.4,turn=0.); n.key(5.2,turn=-140.); w=s.person('noahwife',(.65,-1.4),-10,ground=h); w.look(0,(1.5,-7,1.6)); w.pose(0,'stand',lh=(.10,-.24,.98),rh=(-.09,-.24,.98),smile=1.); l=s.beast('lamb',(-1.35,-2.0),20,scale=.62,ground=h); l.look(0,(1,-6,1.2)); s.beast('lion',(2.4,-.8),-25,ground=h).key(0,lie=1.); s.beast('sheep',(3.5,-1.5),-50,ground=h).key(0,lie=1.); s.beast('elephant',(-6.0,3.5),35,ground=h).key(0,trunk=-20.); s.beast('giraffe',(-9,6),50,ground=h); s.beast('zebra',(5.6,1.6),-60,ground=h); s.beast('horse',(7.0,2.6),-40,ground=h)
    [bird(s.n,lambda t,i=i:(8-2.0*t-i*1.1,12+i*.5,8+.3*math.sin(t+i)+.4*(i%3)),.34,('#ffffff','#d8dce4'),2.6,i,glide=1) for i in range(5)]
    camera([(0,(1.2,-6.4,1.6),(-.1,4,2.6),30),(3.2,(1.2,-6.8,1.7),(-.1,4,2.8),30),(s.T,(.2,-14.5,4.4),(-.4,8,3.9),27)],s.n,fstop=7,dof=False); s.grade(fog=('#d8ecf0',24,190,.5),bloom=.28,exposure=-.05)
NAMES=dict(rainbow='rainbow_shot')
