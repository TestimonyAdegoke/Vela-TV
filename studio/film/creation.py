"""The Creation: one function for each shot. God is never shown, only light"""
from christmas import *
from noah import meadow,dress,GRASS,ease3,CLEAR,GOLD
from sets import *
import sets as S, rig as R
BLACK=[(0,'#070b18'),(.10,'#050812'),(.32,'#03050c'),(1,'#010208')]
EMPTY=[(0,'#e8c79a'),(.10,'#d8b494'),(.32,'#8a86a6'),(1,'#3d4a78')]
GARDEN=[(0,'#fdf0cc'),(.10,'#d6e8e4'),(.32,'#7fbfe2'),(1,'#3a80c6')]
def glowball(loc,r,col='#fff0c8',e=30,n=None,fn=None):
    m=flat(col,.5,emit=e,name='glow'); m['noair']=1; bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=48,ring_count=24); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.visible_shadow=False
    if fn: vary(o,'scale',lambda t:(max(.0001,fn(t)),)*3,n)
    return o
def mist(n,area,cnt=26,col='#8fa4d8',alpha=.05,seed=2,size=(2,5),sp=.3):
    r=random.Random(seed); m=flat(col,1,alpha=alpha,emit=.12,name='mist')
    for i in range(cnt):
        x,y,z=[r.uniform(area[k*2],area[k*2+1]) for k in range(3)]; bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=24,ring_count=12); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.visible_shadow=False; q=r.uniform(*size); o.scale=(q*1.8,q,q*.35); vary(o,'location',lambda t,x=x,y=y,z=z,i=i:(x+sp*t*(1 if i%2 else -1),y,z+.15*math.sin(t*.4+i)),n)
def dark(s):
    sky(BLACK,stars=0,light=1); sea(s.n,.9,10,1,0,60,5,'#1c2f5a','#050a1c',11,.8,y0=20)
    for p,e,c,q in(((4,30,9),1500,'#7f96e8',14),((-10,4,8),260,'#5a6ad0',8)): l=lamp('AREA',p,e,c,q,look=(0,5,0)); l.data.specular_factor=0; vary(l.data,'energy',lambda t,e=e:e*(.45+.55*min(1,t/6)),s.n)
    k=lamp('SUN',(0,1,.10),0,'#8fa6f4',7,look=(0,0,0)); vary(k.data,'energy',lambda t:.16*min(1,.2+t/7),s.n); motes(90,(-8,8,-6,14,.4,5),.012,'#9fb4ff',5,s.n,.12)
    camera([(0,(0,-12,4.6),(0,10,1.4),28),(s.T,(0,-6,2.4),(0,12,1.9),30)],s.n,fstop=8,dof=False); s.grade(fog=('#10193a',10,70,.85),bloom=.5,bloom_at=.6,exposure=1.0,vignette=.4)
DAWN=[(0,'#fff0c4'),(.10,'#ffd89a'),(.32,'#d89a8e'),(1,'#4c5c9c')]
def light(s):
    sky(BLACK,light=1); a=s.at(0,.30); f=lambda t:ease3((t-a)/1.6); sky_shift(BLACK,DAWN,lambda t:f(t)*(1-.0*t),s.n); sea(s.n,.7,10,1,0,60,5,'#4a78a0','#122a50',11,.8,y0=20); glowball((0,150,16),7,'#fff4d6',60,s.n,lambda t:f(t)*(1+.05*math.sin(t*2))); u=lamp('SUN',(0,10,1.6),0,'#ffe0a8',1.5,look=(0,0,0)); vary(u.data,'energy',lambda t:6*f(t),s.n); q=lamp('AREA',(0,26,9),0,'#ffe6b0',16,look=(0,4,0)); q.data.specular_factor=0; vary(q.data,'energy',lambda t:5200*f(t)+2600*math.exp(-((t-a-.9)/.6)**2),s.n)
    k=lamp('SUN',(0,1,.10),0,'#8fa6f4',7,look=(0,0,0)); vary(k.data,'energy',lambda t:.16*(1-f(t)),s.n); o=lamp('AREA',(4,30,9),0,'#7f96e8',14,look=(0,5,0)); o.data.specular_factor=0; vary(o.data,'energy',lambda t:1500*(1-f(t)),s.n)
    for i in range(9): x=(i-4)*7; b=beam((x*.10,150,18),(x*2.4,-2,-1),3,9,'#ffe2a0',.05); vary(b,'scale',lambda t:(max(.0001,f(t)),max(.0001,f(t)),1) ,s.n)
    motes(260,(-12,12,-6,24,.3,9),.016,'#ffe9b0',10,s.n,.25); camera([(0,(0,-9,2.6),(0,14,2.6),30),(s.T,(0,-13,3.6),(0,14,3.8),28)],s.n,fstop=8,dof=False); s.grade(bloom=.65,bloom_at=.9,exposure=.15,vignette=.3)
def skies(s):
    sky(DAWN,clouds=1,cloudcol='#ffffff',light=1); sky_shift(DAWN,CLEAR,lambda t:ease3((t-.6)/2.6),s.n); w=bpy.context.scene.world; vary_=np.array([(i/24*.045,i/24*.02,0) for i in range(s.n)],np.float32); R.bake(w.node_tree,f'nodes["{w["cloud"]}"].inputs[1].default_value',vary_); sunlight((.4,.55,.6),4.6,'#fff2d8',1); sea(s.n,.5,8,.8,0,60,5,'#3a9ab8','#12507a',11,.9,y0=20); motes(60,(-8,8,-4,14,.6,6),.008,'#ffffff',4,s.n,.2)
    camera([(0,(0,-10,2.0),(0,14,1.6),30),(s.T,(0,-10,3.2),(0,12,9.2),26)],s.n,fstop=8,dof=False); s.grade(fog=('#d4ebf4',26,180,.45),bloom=.3,exposure=-.05)
def isle(x,y):
    d=math.hypot(x*.62,(y-26)); r=noise.noise(V((x*.05,y*.05,3))); m=max(0,1-d/24); q=17*m**1.7*(.8+.9*abs(noise.noise(V((x*.075,y*.075,7))))+.35*noise.noise(V((x*.2,y*.2,1))))+6*max(0,1-math.hypot(x+24,y-30)/15)**1.4*(1+.6*r)+7*max(0,1-math.hypot(x-26,y-34)/17)**1.4*(1+.6*r); b=1.7*max(0,1-math.hypot(x*.42,y-7)/13)**.8+.28*noise.noise(V((x*.2,y*.2,4))); return q+b-1.0
def land(s):
    sky(CLEAR,clouds=.8,sun=((.5,.5,.5),'#fff2d0',2,20)); sunlight((-.55,-.35,.55),5,'#fff0d4',1); m=pbr('rock_face_03',7,'#d8c0a0',tex2='aerial_sand',m2=.60,bump=1); g=terrain(isle,(-52,52,-10,58),m,.42); f=lambda t:-15*(1-ease3((t-.5)/4.4))**1.15; vary(g,'location',lambda t:(.05*math.sin(t*31)*(.6<t<4.6),0,f(t)),s.n); sea(s.n,.55,8,.9,0,60,5,'#3a9ab8','#12507a',11,1.1,y0=-4); ridges(('#9ab4c0','#a4bccc'),6,(110,150),(12,24))
    camera([(0,(-9,-22,3.4),(0,16,3.4),28),(s.T,(6,-20,7.5),(0,20,5.6),28)],s.n,fstop=8,dof=False,shake=.02); s.grade(fog=('#d4ebf4',34,190,.5),bloom=.25,exposure=-.05)
def garden(s,n=0,seed=11,ramp=GARDEN,sun=(-.5,-.4,.6),ground='#c4d890'):
    h=lambda x,y:1.6*noise.noise(V((x*.06,y*.06,seed)))*min(1,math.hypot(x,y)/10)+.05*noise.noise(V((x*.7,y*.7,1)))+max(0,y-14)*.05; terrain(h,(-60,60,-20,70),GRASS(ground),.55); sky(ramp,sun=(sun,'#fff2d0',2,24),clouds=.8); sunlight(sun,4.9,'#fff0d0',1); ridge(75,13,'#90b4a4',seed=6); ridge(115,30,'#92b2c0',seed=9); ridge(165,50,'#a4c0dc',seed=12); return h
FL_=('#f0809a','#f6d050','#ffffff','#9a80e0','#f09a40','#6aa8f0')
def rise_(o,t0,n,d=1.1,dep=.55): vary(o,'location',lambda t:(0,0,-dep*(1-ease3((t-t0)/d))),n); return o
def growth(s):
    h=garden(s,ground='#d8cc98'); r=random.Random(2); t0=s.at(0,.28)
    for i in range(7): rise_(scatter(grass_tuft(('#4f8a30','#b0d060'),28,.34,i),spread(230,(-13,13,-6,16),h,20+i,(.6,1.5))),t0+i*.18,s.n)
    for i in range(14): c=FL_[i%6]; rise_(scatter(flower(c,seed=i,h=.34 if i%2 else .24),spread(34,(-10,10,-5.4,12),h,40+i,(.8,1.7))),t0+1.0+i*.13,s.n,.8,.5)
    for i,(x,y,k,fr) in enumerate(((-3.4,3.0,4.2,'#e0403a'),(3.6,3.6,4.6,'#f09a30'),(-8,8,5.4,None),(8.6,7.5,5.2,'#e0403a'),(.4,9.5,5.6,None),(-14,12,6,None),(14,12,6,None))):
        a=set(bpy.data.objects); tree(x,y,k,i+3,h(x,y),leaf=('#4f8a3a','#a8d068'),fruit=fr,dens=1.15); g=bpy.data.objects.new('t',None); link(g); g.location=(x,y,h(x,y)-.1)
        for o in set(bpy.data.objects)-a-{g}:
            if not o.parent: o.parent=g; o.matrix_parent_inverse=Matrix.Translation((-x,-y,-h(x,y)+.1))
        grow(g,t0+.9+i*.28,t0+2.7+i*.28,s.n)
    motes(90,(-5,5,-4,6,.2,3.4),.007,'#ffe9a0',7,s.n,.15); camera([(0,(-1.6,-6.6,.75),(0,3,1.1),28),(s.T,(1.2,-8.4,2.0),(0,4,2.1),28)],s.n,fstop=5,focus=(0,1.5,1)); s.grade(fog=('#e4f0e4',22,180,.5),bloom=.32,exposure=-.05)
SUNUP=[(0,'#ffcf80'),(.10,'#ffb27a'),(.32,'#c08aa0'),(1,'#3f5aa0')]
def lights(s):
    c1=s.at(0,.42); c2=s.at(0,.70); sky(BLACK,stars=1.5,light=1.1); sky_shift(SUNUP,NIGHT,lambda t:0 if t<c1 else 1,s.n); nodes=bpy.context.scene.world.node_tree.nodes
    h=garden_flat(s); u=glowball((-18,170,0),9,'#fff0b8',40); vary(u,'location',lambda t:(-18+t*1.5,170,-8+30*ease3(t/(c1+1.2))) if t<c1 else (0,0,-400),s.n); l=lamp('SUN',(-.1,1,.35),5,'#ffc880',1.2,look=(0,0,0)); vary(l.data,'energy',lambda t:1.5+4.5*ease3(t/c1) if t<c1 else 0,s.n); m=lamp('SUN',(.4,1,.8),0,'#b8c8ff',1,look=(0,0,0)); vary(m.data,'energy',lambda t:0 if t<c1 else 2.8,s.n); f=lamp('AREA',(0,-8,6),400,'#ffe0c0',6,look=(0,4,0)); vary(f.data,'energy',lambda t:420 if t<c1 else 90,s.n)
    mm=flat('#e8ecf8',.9,emit=2.2,name='moon'); t=mm.node_tree; no=N(t,'TexNoise'); no.inputs['Scale'].default_value=2.4; no.inputs['Detail'].default_value=6; cr=N(t,'ValToRGB'); cr.color_ramp.elements[0].position=.38; cr.color_ramp.elements[0].color=rgb('#8d95b0'); cr.color_ramp.elements[1].position=.62; cr.color_ramp.elements[1].color=rgb('#f4f4ff'); p=[q for q in t.nodes if q.type=='BSDF_PRINCIPLED'][0]; tc=N(t,'TexCoord'); t.links.new(tc.outputs['Object'],no.inputs[0]); t.links.new(no.outputs[0],cr.inputs[0]); t.links.new(cr.outputs[0],p.inputs['Emission Color']); bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=64,ring_count=32); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(mm); o.scale=(13,)*3; o.visible_shadow=False; vary(o,'location',lambda t:(16,170,46+5*min(1,(t-c1)/2.5)) if t>=c1 else (0,0,-400),s.n)
    r=random.Random(8); 
    for k in range(6):
        pts=[]
        for i in range(120): a=r.uniform(-1.1,1.1); e=r.uniform(.05,1.25); d=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)))*260; pts.append((*d,r.uniform(.5,1.6),0))
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.42); q=bpy.context.object; q.data.materials.append(flat(('#ffffff','#fff0c8','#cfe0ff')[k%3],.5,emit=30,name='star')); z=scatter(q,pts,'stars'); vary(z,'location',lambda t,k=k:(0,0,0 if t>c1+.5+k*.42 else -900),s.n)
    camera(cuts((0,c1,[((0,-9,1.8),(-3,20,3.6),30),((0,-8,2.1),(-3,20,5.0),30)]),(c1,s.T,[((0,-9,1.7),(3,20,6.6),28),((0,-9,1.9),(0,20,13.5),25)])),s.n,fstop=8,dof=False); s.grade(bloom=.5,bloom_at=.95,exposure=.3)
def garden_flat(s):
    h=lambda x,y:.8*noise.noise(V((x*.06,y*.06,4)))*min(1,math.hypot(x,y)/10); terrain(h,(-60,60,-20,16),GRASS('#c4d890'),.55); dress(h,(-14,14,-6,12),900); sea(s.n,.25,7,.7,-.7,60,4,'#3a80a8','#14406a',10,.7,y0=40); ridge(130,9,'#4a5a80',seed=5); tree(-7,5,5,3,h(-7,5)); tree(8.5,6,5.4,7,h(8.5,6)); return h
def fish_(s):
    sky([(0,'#2a8fb8'),(.1,'#2f9cc4'),(.35,'#5cc4dc'),(1,'#c8f4f4')]); sunlight((.2,-.1,1),4.0,'#d8f6ff',2); bed=lambda x,y:-3.2+.7*noise.noise(V((x*.12,y*.12,3)))+.05*math.sin(x*3+math.sin(y*2))+max(0,y-10)*.16; terrain(bed,(-30,30,-10,40),pbr('aerial_sand',5,'#d8e8d0',bump=.6),.35); r=random.Random(4)
    for i,(x,y,k,c) in enumerate(((-3.6,1.5,2.4,'#e8607a'),(3.9,2.0,2.8,'#f08a3a'),(-5.4,4.5,3.2,'#a860d0'),(1.2,4.6,2.0,'#f0c040'),(6.6,5.4,3.4,'#e8607a'),(-1.2,3.2,1.5,'#f07aa0'),(-8.6,7.0,3.6,'#f08a3a'),(2.6,.4,1.2,'#40c0a8'))): coral((x,y,bed(x,y)),k,c,i,4)
    for i in range(3): o=scatter(grass_tuft(('#1f7a5a','#7fd08a'),14,1.0,i),spread(60,(-14,14,-1,14),bed,30+i,(.8,2.2),lambda x,y:abs(x)>1.4)); vary(o,'location',lambda t,i=i:(.05*math.sin(t*.9+i),0,0),s.n)
    scatter('namaqualand_boulder_02',spread(14,(-14,14,1,16),bed,5,(.4,1.1)))
    for i in range(7): x=-9+i*3.2; b=beam((x+3,9,11),(x-1.5,5+i%3,-4),.5,1.6,'#d8fbff',.09); vary(b,'location',lambda t,b0=tuple(b.location),i=i:(b0[0]+.5*math.sin(t*.4+i),b0[1],b0[2]),s.n)
    C_=(('#f08a30','#fff0dc'),('#f6d040','#fff8dc'),('#3a8ae0','#c8f0ff'),('#e85a8a','#ffe0ea'),('#38c0b0','#e0fff4'))
    for k,(y,z,sp,cnt,sz) in enumerate(((2.6,-.8,1.1,11,.30),(5.0,.6,-1.3,13,.34),(1.0,-1.9,.7,6,.42),(7.5,-1.6,1.5,12,.32))):
        for i in range(cnt):
            a,b,c=r.gauss(0,1.3),r.gauss(0,.55),r.gauss(0,.5); x0=-6 if sp>0 else 6.5; fish(s.n,lambda t,a=a,b=b,c=c,x0=x0,sp=sp,y=y,z=z,i=i:(x0+a+sp*(t+.8)+.15*math.sin(t*2+i),y+b+.25*math.sin(t*.8+i*.5),z+c+.18*math.sin(t*1.1+i*.7)),sz*r.uniform(1.0,1.5),C_[(k+(k==1)*i)%5],i+k*20,stripe=k in(0,2),tall=(1,1.25,1.5,.8)[k])
    t0=s.at(0,.52); fish(s.n,lambda t:(11.5-2.7*(t-t0+2.0),10.5-.35*(t-t0),1.3+.35*math.sin(t*.7)),9.5,('#46688c','#d8e4ec'),3,whale=True); motes(120,(-6,6,-3,8,-3,4),.018,'#e8ffff',1.6,s.n,.10,down=-.55); camera([(0,(-1.0,-6.6,-1.5),(.2,4,-.8),28),(s.T,(.9,-7.6,-.9),(.0,6,.1),27)],s.n,fstop=6,dof=False); s.grade(fog=('#3aa4c4',6,52,.90),bloom=.35,exposure=.1)
def birds(s):
    sky(CLEAR,sun=((-.35,.8,.42),'#fff4d0',2.4,34),clouds=.95); sunlight((-.4,-.3,.7),4.6,'#fff2d8',1); sea(s.n,.45,8,.8,-9,60,5,'#3a9ab8','#12507a',10,.9,y0=30); prop('namaqualand_cliff_01',(-13,14,-9),2.6,.3); prop('rock_face_01',(15,18,-9),3,2); ridge(120,12,'#9ab8c8',seed=5); C_=(('#ffffff','#d8dce4'),('#e8503a','#3a6ad0'),('#f6c838','#3a9a50'),('#5a9ad8','#2f5f9a'),('#f07aa0','#c04a78')); r=random.Random(6)
    for i in range(24): x0,y0,z0=r.uniform(-7,4),r.uniform(3,15),r.uniform(-1.6,4.4); sp=r.uniform(2.2,3.2); bird(s.n,lambda t,x0=x0,y0=y0,z0=z0,sp=sp,i=i:(x0-2+sp*t,y0-.8*t+.6*math.sin(t+i),z0+.55*t+.35*math.sin(t*1.6+i)),r.uniform(.45,.75),C_[i%5],r.uniform(2.4,3.6),i,glide=i%3==0)
    camera([(0,(0,-5,.6),(1,9,1.6),30),(s.T,(1.4,-5,1.4),(2.6,9,3.2),30)],s.n,fstop=6,dof=False); s.grade(fog=('#d8ecf4',26,190,.5),bloom=.32,exposure=-.05)
def fauna(s,h,L):
    for i,(nm,x,y,f,sc,kw) in enumerate(L):
        q=s.beast(nm,ground=h,scale=sc)
        if 'to' in kw: q.walk([(x,y),((x+kw['to'][0])/2,(y+kw['to'][1])/2+.1),kw['to']],-1,s.T+1)
        else: q.fix=(lambda t,x=x,y=y,f=f:(V((x,y,h(x,y))),math.radians(f)))
        [q.key(0,**{k:float(v)}) for k,v in kw.items() if k!='to']
        if nm=='elephant': q.key(1.0,trunk=-10.); q.key(3.0,trunk=-60.); q.key(5.0,trunk=0.)
def beasts(s):
    h=garden(s); dress(h,(-16,16,-8,14),1000); [tree(x,y,k,i+3,h(x,y),leaf=('#4f8a3a','#a8d068'),fruit=fr) for i,(x,y,k,fr) in enumerate(((-9,7,5.4,'#e0403a'),(11,8,5.6,None),(-15,11,6,None),(3,15,6,'#f09a30')))]
    fauna(s,h,[('elephant',-6.0,4.5,20,1,dict(to=(-3.0,3.6))),('elephant',-8.4,5.4,20,.6,dict(to=(-5.6,4.9))),('giraffe',5.2,7.2,0,1,dict(to=(3.4,6.6))),('giraffe',8.2,8.0,-30,.92,dict(neck=8)),('lion',-1.3,.5,18,1,dict(lie=1)),('lioness',-2.7,1.2,30,1,dict(lie=1)),('lamb',-.55,-.75,60,.62,dict(lie=1)),('lamb',.35,-.2,-40,.62,dict()),('zebra',4.6,2.4,-60,1,dict(neck=36)),('zebra',6.0,3.2,-110,1,dict()),('horse',1.3,4.6,-30,1,dict(to=(2.2,3.6))),('cow',-4.8,1.0,70,1,dict(neck=36)),('camel',7.6,5.0,-50,1,dict()),('goat',2.4,.9,-70,1,dict()),('pig',3.4,-.2,-80,1,dict(to=(2.2,-.6))),('dog',-3.0,-.8,80,1,dict(to=(-1.9,-1.4)))])
    [bird(s.n,lambda t,i=i:(-9+1.8*t+i*1.1,9+i*.5,6.2+.3*math.sin(t+i)+.3*(i%2)),.30,(('#ffffff','#d8dce4'),('#e8503a','#3a6ad0'))[i%2],3,i) for i in range(5)]; motes(60,(-6,6,-4,6,.3,4),.006,'#fff0b0',4,s.n)
    camera([(0,(-6.2,-6.6,1.3),(-1.4,3,1.4),28),(s.T,(2.6,-8.2,1.9),(.6,4,2.0),27)],s.n,fstop=6,focus=(-.5,1.5,1)); s.grade(fog=('#e4f0e4',24,190,.5),bloom=.28,exposure=-.05)
def people(s):
    h=garden(s,sun=(-.45,.45,.45),ramp=MORN); lamp('AREA',(3.0,-5,3.6),260,'#ffeacc',4,look=(0,0,1.2)); dress(h,(-12,12,-6,10),900,lambda x,y:math.hypot(x,y)>1.0); [tree(x,y,k,i+3,h(x,y),leaf=('#4f8a3a','#a8d068'),fruit=fr) for i,(x,y,k,fr) in enumerate(((-4.6,3.2,4.8,'#e0403a'),(5.0,4.0,5.2,'#f09a30'),(0,10,6,None),(-11,9,6,None),(11,10,6,None)))]; b=[beam((x-2.4,9,13),(x*.4,.4,0),.6,1.4,'#ffe6b0',.13) for x in(-2,0,2)]
    a=s.person('adam',(-.42,.1),28,ground=h); e=s.person('eve',(.42,.1),-28,ground=h); c=s.at(0,.45)
    a.pose(0,'stand',shut=1.,smile=.4); e.pose(0,'stand',shut=1.,smile=.4); a.key(1.0,shut=1.); a.key(1.6,shut=0.,brow=.6,wide=.4); e.key(1.5,shut=1.); e.key(2.1,shut=0.,brow=.6,wide=.4); a.look(1.6,(-3,-4,4),.8); e.look(2.1,(3,-4,3.4),.8); a.look(c-.3,head(e,1.4),.7); e.look(c,head(a,1.5),.7); a.key(c+.6,smile=1.,wide=0.); e.key(c+.6,smile=1.,wide=0.); a.pose(c-.2,'stand'); e.pose(c-.2,'stand'); a.pose(c+1.0,'stand',lh=(.26,-.32,.95),lgrip=.3); e.pose(c+1.0,'stand',rh=(-.26,-.32,.95),grip=.3)
    l=s.beast('lamb',(1.25,-.5),-60,scale=.62,ground=h); l.look(2,head(e,1.2)); s.beast('lion',(-2.3,1.4),35,ground=h).key(0,lie=1.); bird(s.n,lambda t:(-3+1.6*t,1.8-.2*t,2.5+.2*math.sin(t*2)),.22,('#5a9ad8','#2f5f9a'),4,1); motes(150,(-3,3,-1.5,3,.2,4),.006,'#ffe8b0',9,s.n,.08)
    camera([(0,(.1,-5.4,1.5),(0,.2,1.32),34),(s.T,(-.1,-3.5,1.5),(0,.2,1.32),36)],s.n,fstop=3,focus=(0,0,1.4)); s.grade(fog=('#ffe8c4',16,150,.55),bloom=.4,exposure=.05)
def good(s):
    h=garden(s); dress(h,(-18,18,-8,16),1200); [tree(x,y,k,i+3,h(x,y),leaf=('#4f8a3a','#a8d068'),fruit=fr) for i,(x,y,k,fr) in enumerate(((-9,7,5.4,'#e0403a'),(11,8,5.6,None),(-15,13,6,None),(5,17,6,'#f09a30')))]; sea(s.n,.3,7,.7,-1.6,60,4,'#3a9ab8','#12507a',9,.8,y0=60)
    a=s.person('adam',(-.4,-1.6),176,ground=h); e=s.person('eve',(.4,-1.6),184,ground=h); a.look(0,(-2,8,3)); e.look(0,(3,8,3)); a.pose(1.0,'point',rh=(-.40,-.48,1.42),smile=1.); e.pose(1.4,'open',smile=1.)
    fauna(s,h,[('elephant',-5.0,5.5,120,1,dict(to=(-3.4,6.4))),('giraffe',5.8,8.0,0,1,dict(to=(4.2,7.6))),('lion',-2.8,1.6,-60,1,dict(lie=1)),('lamb',-1.7,.9,-100,.62,dict(lie=1)),('zebra',3.6,3.0,-120,1,dict(neck=36)),('horse',1.4,6.4,60,1,dict(to=(-.4,6.8))),('dog',1.25,-1.9,170,1,dict())]); [bird(s.n,lambda t,i=i:(8-2.0*t-i*1.1,12+i*.5,7+.3*math.sin(t+i)+.4*(i%3)),.36,(('#ffffff','#d8dce4'),('#e8503a','#3a6ad0'),('#f6c838','#3a9a50'))[i%3],2.8,i) for i in range(7)]
    camera([(0,(0,-6.0,1.7),(0,5,2.2),30),(s.T,(0,-10.5,4.6),(0,7,2.9),28)],s.n,fstop=7,dof=False); s.grade(fog=('#e4f0e4',26,200,.5),bloom=.3,exposure=-.05)
def rest(s):
    sky(GOLD,sun=((-.05,.98,.13),'#fff0c0',2.6,40),clouds=.8,cloudcol='#ffd0a0'); sunlight((-.05,.9,.28),4.4,'#ffc080',1.2); lamp('AREA',(3,-6,4),320,'#ffe0c8',5,look=(0,0,1)); h=lambda x,y:.4*noise.noise(V((x*.1,y*.1,4)))-max(0,y-4.5)*.3; terrain(h,(-40,40,-16,16),GRASS('#d8cc90'),.4); dress(h,(-12,12,-6,4),700,lambda x,y:abs(x)>1.6 or y<-1.4 or y>1.2,cols=('#6f8a3a','#d0c468')); sea(s.n,.10,5,.5,-1.0,40,6,'#c08a70','#5a5078',10,.5,y0=26); ridge(110,13,'#b08a94',seed=5); ridge(150,24,'#a08cac',seed=8); tree(-5.6,2.6,5.6,3,h(-5.6,2.6),leaf=('#4f7a3a','#b0c068'),fruit='#e0403a')
    a=s.person('adam',(-.45,.2),172,ground=h); e=s.person('eve',(.35,.2),188,ground=h)
    for p in(a,e): p.pose(0,'sit',lh=(.16,-.42,.74),rh=(-.16,-.42,.74),smile=.9); p.look(0,(0,20,2.5))
    [prop('boulder_01',(x,.32,h(x,.3)-.42),.62,x) for x in(-.45,.35)]; e.key(2,head=(0.,0.,0.)); e.key(3.4,head=(4.,0.,14.)); fauna(s,h,[('lion',-2.1,.4,150,1,dict(lie=1)),('lamb',-1.35,-.35,120,.62,dict(lie=1)),('sheep',1.9,.3,-150,1,dict(lie=1)),('dog',1.15,-.45,-160,1,dict(lie=1))]); [bird(s.n,lambda t,i=i:(-7+1.2*t+i*1.1,22+i*.5,4.6+.3*math.sin(t+i)+.3*(i%3)),.5,('#ffffff','#d8dce4'),2.2,i,glide=1) for i in range(5)]
    camera([(0,(.5,-6.0,1.9),(0,6,1.3),32),(s.T,(.2,-4.7,1.7),(0,6,1.35),32)],s.n,fstop=5,focus=(0,.2,1)); s.grade(fog=('#f8c494',18,160,.55),bloom=.45,exposure=.05)
def end(s):
    sky(BLACK,stars=1.4,light=1.1); m=bpy.data.materials.new('earth'); m.use_nodes=True; m['noair']=1; t=m.node_tree; L=t.links.new; p=t.nodes['Principled BSDF']; tc=N(t,'TexCoord'); no=N(t,'TexNoise'); no.inputs['Scale'].default_value=1.55; no.inputs['Detail'].default_value=12; no.inputs['Roughness'].default_value=.60; no.inputs['Distortion'].default_value=.15; L(tc.outputs['Object'],no.inputs[0]); cr=N(t,'ValToRGB'); e=cr.color_ramp; Q=[(.0,'#062a5c'),(.46,'#0f5490'),(.505,'#3aa0bc'),(.52,'#e8d8a0'),(.545,'#6aa04a'),(.63,'#3a7a3a'),(.70,'#9a8a5a'),(.78,'#f4f4f4')]
    while len(e.elements)<len(Q): e.elements.new(.5)
    for el,(x,c) in zip(e.elements,Q): el.position=x; el.color=rgb(c)
    L(no.outputs[0],cr.inputs[0]); L(cr.outputs[0],p.inputs['Base Color']); ro=N(t,'MapRange'); L(no.outputs[0],ro.inputs[0]); ro.inputs[1].default_value=.50; ro.inputs[2].default_value=.52; ro.inputs[3].default_value=.22; ro.inputs[4].default_value=.85; L(ro.outputs[0],p.inputs['Roughness']); bu=N(t,'Bump'); bu.inputs['Strength'].default_value=.5; bu.inputs['Distance'].default_value=.05; L(no.outputs[0],bu.inputs['Height']); L(bu.outputs[0],p.inputs['Normal'])
    def ball_(r,mt): bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=160,ring_count=80); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(mt); return o
    g=ball_(3,m); vary(g,'rotation_euler',lambda t:(.35,.1,.5+t*.075),s.n); c=bpy.data.materials.new('beam.cloud'); c.use_nodes=True; t=c.node_tree; L=t.links.new; p=t.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(1,1,1,1); p.inputs['Roughness'].default_value=1; tc=N(t,'TexCoord'); mp=N(t,'Mapping'); mp.inputs['Scale'].default_value=(1,1,2.1); no=N(t,'TexNoise'); no.inputs['Scale'].default_value=1.5; no.inputs['Detail'].default_value=11; no.inputs['Distortion'].default_value=.9; mr=N(t,'MapRange',_interpolation_type='SMOOTHSTEP'); mr.inputs[1].default_value=.50; mr.inputs[2].default_value=.72; mr.inputs[4].default_value=.92; L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],no.inputs[0]); L(no.outputs[0],mr.inputs[0]); L(mr.outputs[0],p.inputs['Alpha']); c.surface_render_method='BLENDED'; k=ball_(3.035,c); vary(k,'rotation_euler',lambda t:(.35,.1,.5+t*.105),s.n)
    a=bpy.data.materials.new('beam.air'); a.use_nodes=True; t=a.node_tree; t.nodes.clear(); L=t.links.new; lw=N(t,'LayerWeight'); lw.inputs[0].default_value=.25; em=N(t,'Emission'); em.inputs[0].default_value=rgb('#6ab8ff'); em.inputs[1].default_value=1.5; tr=N(t,'BsdfTransparent'); mx=N(t,'MixShader'); pw=N(t,'Math',_operation='POWER'); L(lw.outputs['Facing'],pw.inputs[0]); pw.inputs[1].default_value=3.2; L(pw.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); ou=N(t,'OutputMaterial'); L(mx.outputs[0],ou.inputs[0]); a.surface_render_method='BLENDED'; ball_(3.10,a)
    sunlight((-.75,-.45,.35),6.5,'#fff2dc',.6); lamp('AREA',(6,5,3),500,'#6a9aff',5,look=(0,0,0)); glowball((-40,46,17),1.5,'#fff4d8',80); S.motes(120,(-7,7,-6,6,-4,4),.010,'#fff0c0',5,s.n,.05)
    camera([(0,(.6,-6.4,.7),(.5,0,.5),34),(s.T,(-1.4,-12.6,1.4),(-.2,0,.15),34)],s.n,fstop=8,dof=False,shake=.004); s.grade(bloom=.5,bloom_at=.95,exposure=.05)
NAMES=dict(grow='growth',fish='fish_')
