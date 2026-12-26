"""The First Christmas: one function for each shot"""
import math,random,numpy as np,bpy
from mathutils import Vector as V, Matrix, noise
import sets as S, rig as R
from sets import *
DUSK=[(0,'#e8965a'),(.10,'#d9805e'),(.22,'#8f5f78'),(.45,'#3f4a78'),(1,'#182447')]
NIGHT=[(0,'#4a5f92'),(.10,'#2f4377'),(.32,'#17244f'),(1,'#0a1130')]
DAY=[(0,'#f4dcb8'),(.10,'#c9dbe6'),(.32,'#7fb0dc'),(1,'#3f78bd')]
MORN=[(0,'#ffdcae'),(.10,'#f8c8a0'),(.26,'#a9bcd6'),(1,'#4d7fbe')]
SAND=lambda t='#f3d7b4':pbr('aerial_sand',7,t,tex2='dry_ground_rocks',m2=.56,bump=.5)
def staff(p,side='R',L=1.12,up=.55,crook=False):
    st=pole((0,0,-L),(0,0,up),.021,BEAM('#a87c50'),.017,bend=.02)
    if crook:
        pts=[V((0,0,up-.02))]+[V((-.09+.09*math.cos(a),0,up+.02+.10*math.sin(a))) for a in np.linspace(0,3.7,12)]
        for a,b in zip(pts,pts[1:]): q=pole(a,b,.017,BEAM('#a87c50'),.017); q.parent=st
    p.give(st,side,up=True); return st
def moon(e=2.2,frm=(-.5,-.35,.7),col='#a8bcff'): return sunlight(frm,e,col,1)
def ride(rider,mount,z,back=-.06,turn=1.35):
    amp=.018; rider.fix=lambda t:(lambda p:(V((p[0].x,p[0].y,p[0].z+z-R.g_sit(rider)*rider.scale+amp*math.sin(mount.d(t)/mount.stride*4*math.pi)))+V((math.sin(p[1]),-math.cos(p[1]),0))*back,p[1]+turn))(mount.place(t))
def head(p,dz=1.5): return lambda t:tuple(p.place(t)[0]+V((0,0,dz)))
def grass(h,area,n=400,cols=('#8a7a3c','#d8bc6a'),size=(.6,1.6),seed=5,keep=None,hh=.30): return scatter(grass_tuft(cols,24,hh,seed),spread(n,area,h,seed,size,keep))
def rocks(h,area,n=30,seed=4,keep=None,small=90):
    p=spread(n,area,h,seed,(.25,.9),keep); scatter('namaqualand_boulder_02',p[:n//2]); scatter('namaqualand_boulder_05',p[n//2:]); scatter('stone_01',spread(small,area,h,seed+3,(.4,1.5)))
def ridges(cols,seed=1,d=(70,105,150),hh=(9,17,27)):
    for i,c in enumerate(cols): ridge(d[i],hh[i],c,seed=seed+i*3)
def fade(g,top=.85):
    """An angel's robe melts into light toward the hem"""
    for o in g.col.objects:
        if o.type!='MESH': continue
        if '.robe' in o.name:
            m=o.data.materials[0].copy(); o.data.materials[0]=m; t=m.node_tree; L=t.links.new; out=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; src=out.inputs[0].links[0].from_socket
            a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='rest'; x=t.nodes.new('ShaderNodeSeparateXYZ'); L(a.outputs['Vector'],x.inputs[0]); q=t.nodes.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; L(x.outputs[2],q.inputs[0]); q.inputs[1].default_value=.10; q.inputs[2].default_value=top
            e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,.86,.6,1); e.inputs[1].default_value=1.3; g1=t.nodes.new('ShaderNodeMixShader'); L(q.outputs[0],g1.inputs[0]); L(e.outputs[0],g1.inputs[1]); L(src,g1.inputs[2]); z=t.nodes.new('ShaderNodeMixShader'); L(q.outputs[0],z.inputs[0]); L(t.nodes.new('ShaderNodeBsdfTransparent').outputs[0],z.inputs[1]); L(g1.outputs[0],z.inputs[2]); L(z.outputs[0],out.inputs[0]); m.surface_render_method='DITHERED'
        elif '.body' in o.name and 'shown' in o.vertex_groups: o.vertex_groups['shown'].remove([v.index for v in o.data.vertices if v.co.z<top+.1])
# ------------------------------------------------------------------ Nazareth
def home(s):
    h=rolling(3.5,.04,16,2); terrain(h,(-60,60,-30,70),SAND(),.6); sky(MORN,sun=((.65,.6,.32),'#ffe2b0',2.2,30),clouds=.6,cloudcol='#fff0e0'); sunlight((.65,.55,.42),5.2,'#ffd9a8',1.2); lamp('AREA',(-6,-10,6),160,'#bcd0ff',7,look=(0,0,1))
    house(0,4.2,5,4,3,0,0,seed=3,awning=('#c96a4a','#f0dcb8')); house(6.4,6.5,4.4,4,3.5,-.2,0,seed=5); house(-6.2,5.6,4.6,4.2,2.7,.25,0,seed=8,awning=('#5f86a0','#eadfc6')); house(1.6,11.5,5.5,4,4.4,.1,0,seed=11); house(-5,12.5,4,4,3.8,-.1,0,seed=14); house(8.5,13,5,4,4.6,.1,0,seed=2); house(13,9,4.4,4,3,-.5,0,seed=21); house(-12.5,9.5,4.4,4,3.2,.5,0,seed=22)
    tree(-3.4,1.6,3.6,3,0); tree(4.2,1.9,3.2,8,0); palm(9.6,4.2,6.4,2,h(9.6,4.2)); palm(-9.4,4.0,5.6,6,h(-9.4,4)); ridges(('#c9a98a','#b3a3a2','#a3a9bb'),2)
    for i,(x,y,k,c) in enumerate(((-1.95,1.75,1.2,'#c9764a'),(-2.4,1.5,.8,'#b5623c'),(2.0,1.8,1,'#d08a58'),(5.0,4.1,1.1,'#b8683e'))): jar((x,y,0),k,c)
    prop('wicker_basket_01',(2.6,1.55,0),1.1,.4); grass(h,(-14,14,-6,20),260,('#7f8f3c','#cfc072'),(.5,1.2),keep=lambda x,y:not(-9<x<9 and 1.8<y<9) and abs(y+.6)>.9); scatter(flower('#e8a0b4'),spread(60,(-9,9,-4,1.2),h,6,(.7,1.3),lambda x,y:abs(y+.6)>1)); scatter('stone_01',spread(70,(-14,14,-6,9),h,8,(.3,1.0)))
    m=s.person('mary',ground=h); m.walk([(5.2,-1.2),(3.0,-.8),(1.4,-.2),(.45,.95)],0,s.T+.8); m.pose(0,'stand',lh=(.10,-.27,1.02),rh=(-.12,-.27,.92),lp=(1,.2,-.7),rp=(-1,.2,-.7),grip=.2,smile=.7); m.look(1.2,(0,-5,1.6)); m.look(4.2,None,1); j=jar((0,0,0),.62,'#c9764a'); m.give(j,'chest',loc=(.0,-.29,.88))
    g=s.beast('goat',(-3.0,-.5),70,ground=h); g.key(0,neck=30.); g.key(3,neck=44.); g.key(5,neck=8.); s.beast('lamb',(-2.1,-1.5),120,scale=.62,ground=h)
    camera([(0,(-6.4,-9.4,4.6),(1.2,3.5,2.1),34),(s.T,(-1.3,-6.6,1.7),(1.3,.6,1.2),40)],s.n,fstop=4,focus=head(m,1.2)); s.grade(fog=('#ecc8a0',16,150,.62),exposure=.15,bloom=.3); motes(60,(-6,6,-6,4,.2,4),.004,'#fff0c8',3,s.n)
def room(warm=1,n=200,window=True):
    w=MUD('#ecd0a4'); box(7,.3,3.4,(0,-4.6,1.7),w,bev=.05,wob=.05); box(1.2,.2,2.1,(-1.5,-4.42,1.05),WOOD(.9,'#7a5236'),bev=.03); box(1.9,.36,.06,(1.0,-4.3,1.5),WOOD(.8,'#9a6e48'),bev=.015); [jar((1.0+k,-4.3,1.53),q,cc) for k,q,cc in((-.6,.5,'#c9764a'),(-.1,.4,'#a85a38'),(.45,.55,'#d8a070'))]; jar((2.5,-4.0,0),1.2,'#b5623c'); box(7,9.4,.2,(0,-1.1,-.1),pbr('clay_plaster',2.5,'#c9a67c'),bev=0); box(7,.3,3.4,(0,2.6,1.7),w,bev=.05,wob=.05); box(.3,9.4,3.4,(-3,-1.1,1.7),w,bev=.05,wob=.05); box(.3,9.4,3.4,(3.2,-1.1,1.7),w,bev=.05,wob=.05); box(7,9.4,.2,(0,-1.1,3.15),MUD('#b98f60'),bev=0)
    for i in range(7): pole((-3.2,-2.4+i*.75,2.95),(3.3,-2.4+i*.75,2.95),.075,BEAM('#8f6a48'))
    box(1.0,.12,1.15,(1.35,2.44,1.75),MUD('#d8b483'),bev=.04); box(.74,.12,.88,(1.35,2.41,1.75),flat('#33509a',1,emit=.9),bev=.02); [pole((1.35+k*.2,2.34,1.3),(1.35+k*.2,2.34,2.2),.018,BEAM('#6a4a30')) for k in(-1,0,1)]; box(1.3,.34,.08,(1.35,2.33,1.24),WOOD(.8,'#9a6e48'),bev=.02)
    box(1.7,.38,.06,(-1.35,2.32,1.55),WOOD(.8,'#9a6e48'),bev=.015)
    for i,(x,k,c) in enumerate(((-1.9,.42,'#c9764a'),(-1.55,.55,'#a85a38'),(-1.15,.38,'#d8a070'),(-.8,.46,'#8f5236'))): jar((x,2.30,1.58),k,c)
    prop('wooden_table_02',(-1.55,1.45,0),.8,0); lantern((-1.7,1.4,.62),1.25,n,34*warm,seed=2); prop('wooden_bowl_01',(-1.2,1.35,.62),1); jar((2.35,1.85,0),1.25,'#b5623c'); jar((2.75,1.45,0),.9,'#c98050'); prop('wicker_basket_02',(1.75,2.0,0),1.0,.5); prop('wooden_stool_01',(-.55,1.65,0),1.0,.3)
    v=[(x*2.5-1.25,y*1.7-.85,.012+.006*math.sin(x*23)+.004*math.sin(y*31)) for x in np.linspace(0,1,40) for y in np.linspace(0,1,28)]; c=mesh('mat',v,[(i*28+j,(i+1)*28+j,(i+1)*28+j+1,i*28+j+1) for i in range(39) for j in range(27)],S.Pp.cloth_mat('mat','#a9483a','#e2c48a',scale=2.4,stripes=3.2)); c.data.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(v,np.float32).ravel()); c.location=(.2,.1,0)
def appear(s,t0,t1,loc,gain=1):
    l=lamp('POINT',(loc[0],loc[1]-.2,loc[2]+1.5),0,'#ffe0a0',.7); f=lambda t:max(0,min(1,(t-t0)/(t1-t0))); vary(l.data,'energy',lambda t:(520*gain)*(f(t)**2)*(1+.03*math.sin(t*3)),s.n); return l
def angel(s):
    room(1,s.n); sky(NIGHT,stars=1); lamp('AREA',(2.2,-3.2,2.6),34,'#9db4ff',2.5,look=(0,0,1)); lamp('AREA',(-2.4,-2.6,2.3),30,'#ffb070',1.4,look=(0,.5,1.2))
    m=s.person('mary',(-1.15,.35),25); a=s.person('angel',(1.25,.9),-52); a.key(0,lift=.5); a.key(3.2,lift=.16); a.pose(0,'open',smile=.7,lh=(.34,-.34,1.02),rh=(-.34,-.34,1.02)); a.look(0,head(m,1.35)); t0=.9; b=s.at(1); a.pose(b,'open',lh=(.34,-.34,1.02),rh=(-.34,-.34,1.02)); a.pose(b+1.6,'open',rh=(-.44,-.20,1.30),lh=(.34,-.26,.98)); a.pose(s.at(1,.5),'open',lh=(.40,-.24,1.20),rh=(-.42,-.22,1.22)); a.pose(s.at(1,.72),'stand',lh=(.06,-.30,1.16),rh=(-.06,-.30,1.16),lp=(1,.2,-.7),rp=(-1,.2,-.7)); s.says(a,1)
    m.pose(0,'chest',lh=(.10,-.28,1.0),rh=(-.10,-.28,1.0),wide=0.); m.look(1.3,head(a,1.55),.5); m.pose(1.2,'chest',lh=(.10,-.28,1.0),rh=(-.10,-.28,1.0),brow=0.,smile=.3); m.pose(2.0,'chest',brow=.9,wide=.7,open=.35,smile=.1,spine=(-5.,0.,0.)); m.key(4.5,wide=.7,open=.3,brow=.9); m.key(b+2.2,wide=.15,open=0.,brow=.4,smile=.4,spine=(0.,0.,0.)); m.key(s.at(1,.9),smile=.7,brow=.5)
    wings(a,lambda t:.75*max(0,1-abs(t-1.8)/2.2)+.22,1,.28); appear(s,.5,2.4,(1.25,.9,.2),.32)
    vis=[1 if i/24>.9 else 0 for i in range(s.n)]
    beam((1.25,.95,3.1),(1.25,.9,0),.55,1.35,'#ffe2a0',.30); motes(150,(-.2,2.6,-.4,2.0,.1,2.9),.006,'#ffe6a8',16,s.n,.06)
    for o in list(a.col.objects)+[i[0] for i in a.items]:                      # a warm shimmer, then she is there
        pass
    camera(cuts((0,s.at(1,.30),[((-.2,-3.6,1.45),(.0,.6,1.30),30),((.0,-3.25,1.42),(.12,.6,1.34),32)]),(s.at(1,.30),s.at(1,.68),[((-1.55,-1.05,1.45),(1.2,.85,1.52),46),((-1.45,-.95,1.45),(1.2,.85,1.55),48)]),(s.at(1,.68),s.T,[((1.0,-1.45,1.35),(-1.1,.35,1.30),52),((.85,-1.35,1.35),(-1.1,.35,1.32),54)])),s.n,fstop=2.8); s.grade(bloom=.32,bloom_at=1.1,exposure=.15); s.look['reveal']=(a,.9)
def yes(s):
    room(1,s.n); sky(NIGHT,stars=1); lamp('AREA',(2.2,-3.2,2.6),30,'#9db4ff',2.5,look=(0,0,1)); lamp('AREA',(-2.6,-2.2,2.2),34,'#ffb070',1.4,look=(0,.4,1.0)); m=s.person('mary',(-.2,.35),12); m.look(0,(1.6,-.9,1.9)); m.pose(0,'chest',brow=.5,wide=.2,smile=.55); m.pose(1.2,'chest',brow=.4); t=s.at(1); m.pose(t-.5,'pray',head=(4.,0.,0.),smile=.6,brow=.4); m.key(t+.2,knee1=0.); m.pose(s.at(1,.55),'pray',head=(14.,0.,0.),smile=.75); s.says(m,1); m.look(s.at(1,.6),None,1.2)
    l=lamp('AREA',(1.9,-.9,2.5),260,'#ffdc98',1.3,look=(-.2,.3,1.2)); vary(l.data,'energy',lambda t:260-120*min(1,t/s.T),s.n); beam((1.9,-.2,3.1),(-.1,.35,0),.4,1.3,'#ffe2a0',.20); motes(120,(-1.4,1.8,-.8,1.6,.2,2.8),.005,'#ffe6a8',14,s.n,.05)
    camera([(0,(.95,-2.0,1.42),(-.2,.35,1.28),46),(s.T,(.55,-1.45,1.40),(-.18,.35,1.32),52)],s.n,fstop=2.4); s.grade(bloom=.5,bloom_at=.95,exposure=.2)
# ------------------------------------------------------------------ the journey
def trio(s,way,h,T0=0,T1=None,gap=2.1,side=-.35):
    T1=T1 or s.T; dk=s.beast('donkey',ground=h); dk.walk(way,T0,T1); jo=s.person('joseph',ground=h); d=V(way[-1])-V(way[0]); f=d.normalized(); n=V((-f.y,f.x)); jo.walk([tuple(V(p)+f*gap+n*side*-1) for p in way],T0,T1); ma=s.person('mary'); ride(ma,dk,1.17); ma.pose(0,'sit',lh=(.10,-.30,.86),rh=(-.12,-.30,.84)); jo.pose(0,'staff'); jo.key(0,lh=(.30,.22,.96),lgrip=1.); staff(jo); blanket(dk,.27,.62,('#9c4a3a','#e6c88e'),1.19,.05); return dk,jo,ma
def road(s):
    h=rolling(3.2,.045,7,3); terrain(h,(-60,60,-26,60),SAND(),.55); sky(DUSK,stars=.25,sun=((-.55,.8,.10),'#ffd08a',1.7,30),clouds=.35,cloudcol='#f0a080'); sunlight((-.55,.75,.20),4.8,'#ffb878',1.2); lamp('AREA',(3,-9,5),420,'#a8b4ff',6,look=(0,0,1)); ridges(('#8a5a5c','#75536a','#5f4c70'))
    rocks(h,(-26,26,-6,26),40,4,lambda x,y:y>1.9 or y<-3 and x>1); grass(h,(-24,24,-7,22),420,keep=lambda x,y:abs(y)>1.1); tree(5.5,5.5,4.2,2,h(5.5,5.5)); tree(-9,8.5,3.6,5,h(-9,8.5)); palm(11,12,6.5,3,h(11,12)); palm(12.6,10.6,5.4,4,h(12.6,10.6))
    dk,jo,ma=trio(s,[(5.6,0),(2.4,.12),(-1.0,-.05),(-4.6,.1)],h); ma.look(0,head(jo)); ma.look(s.T*.55,(-9,-5,1.2),1.2); jo.look(s.T*.35,head(ma,1.9)); jo.look(s.T*.6,None,1)
    camera([(0,(-7.0,-6.0,1.2),(1.0,0,1.35),34),(s.T,(-6.4,-5.6,1.4),(-4.2,0,1.25),38)],s.n,fstop=3.5,focus=head(dk,1.3)); s.grade(fog=('#d98a6a',14,130,.60),bloom=.4,exposure=.55); motes(70,(-9,5,-4,3,.2,3),.0035,'#ffd9a0',4,s.n,.12)
def walk(s):
    h=lambda x,y:1.5*math.sin(x*.16+.6)*min(1,max(0,1.2-abs(y)*.03))+.35*noise.noise(V((x*.2,y*.2,3)))+max(0,y-6)*.10+1.6*max(0,min(1,(y-8)/20))*noise.noise(V((x*.05,y*.05,7))); terrain(h,(-70,70,-16,70),SAND('#f6dfbc'),.6); sky(DAY,sun=((.4,.7,.6),'#fff0d0',2,30),clouds=.7); sunlight((.45,.35,.62),5.5,'#fff0d8',1); lamp('AREA',(-4,-10,6),300,'#c8dcff',7,look=(0,0,1)); ridges(('#c9a988','#b0a3a4','#9aa9c2'),5)
    rocks(h,(-30,30,-8,26),44,9,lambda x,y:abs(y)>1.8); grass(h,(-30,30,-9,24),380,('#7f8a3c','#cdbf78'),keep=lambda x,y:abs(y)>1.1); palm(-9,7,6.8,1,h(-9,7)); palm(-7.6,8,5.8,2,h(-7.6,8)); palm(-10.2,8.6,5.2,3,h(-10.2,8.6)); tree(8,6.5,3.8,4,h(8,6.5))
    trio(s,[(7.2,0),(3,.1),(-1.5,0),(-5.5,0)],h); camera([(0,(-1,-13.5,2.6),(1.2,2,2.3),32),(s.T,(-3.4,-12.6,2.9),(-1.6,2,2.4),32)],s.n,fstop=6,dof=False); s.grade(fog=('#e8d6c0',18,150,.62),exposure=.05,bloom=.22)
# ------------------------------------------------------------------ Bethlehem
def street(lit=1,seed=3):
    h=lambda x,y:.05*noise.noise(V((x*.5,y*.5,1)))+max(0,y-14)*.10; terrain(h,(-26,26,-10,50),pbr('sandy_gravel_02',3,'#e6c8a0',tex2='aerial_sand',m2=.5),.4); r=random.Random(seed)
    for i in range(6):
        y=1.5+i*4.9; house(-5.0-r.random()*.5,y,4.4,4.6,r.uniform(2.8,3.9),math.pi/2+r.uniform(-.06,.06),lit if i%3!=2 else 0,seed=seed+i,awning=[None,('#b8583e','#ecd8b0'),('#5b7f8f','#e8dcc0')][i%3]); house(5.0+r.random()*.5,y+1.2,4.4,4.6,r.uniform(2.8,4.2),-math.pi/2+r.uniform(-.06,.06),lit if i%3!=1 else 0,seed=seed+20+i,awning=[('#a8823c','#efe0bc'),None,('#8a4a5a','#e8d4b4')][i%3])
    house(0,34,8,5,5.0,0,lit,seed=9); house(-9,31,6,5,5.4,.2,lit,seed=33); house(9,32,6,5,4.6,-.2,lit,seed=34); return h
def town(s):
    h=street(); sky(NIGHT,stars=1); moon(2.4,(-.35,-.5,.75)); lamp('AREA',(0,-7,6),120,'#8ea4ff',6,look=(0,6,1))
    for i,(x,y) in enumerate(((-2.45,2.6),(2.4,5.0),(-2.4,10.5),(2.5,13.5))): pole((x,y,0),(x,y,2.1),.035,BEAM('#6a4a30')); lantern((x,y,2.1),1.5,s.n,60,seed=i)
    trio(s,[(.35,15.5),(.2,12),(.1,8.5),(.0,5.2)],h,0,s.T+1)
    for i,(nm,w,sp) in enumerate((('neigh',[(-1.7,1.0),(-1.6,6),(-1.7,12)],1),('wife2',[(-1.75,8.6),(-1.65,5),(-1.6,.2)],1),('shem',[(1.7,-1),(1.75,5),(1.7,10)],1),('noahwife',[(1.8,11.5),(1.7,8),(1.6,4.0)],1))): p=s.person(nm,ground=h); p.walk(w,-1,s.T+1.5)
    k=s.person('wise3',(2.15,3.3),-75,ground=h); k.pose(0,'hipshands'); prop('wicker_basket_01',(-2.6,3.6,0),1.3); prop('wooden_crate_01',(2.75,6.2,0),1.0,.3); prop('wooden_barrels_01' if False else 'wooden_bucket_01',(2.5,2.3,0),1.2); [jar((-2.7+i*.35,6.9+.2*(i%2),0),.8+.2*i,c) for i,c in enumerate(('#c9764a','#a85a38','#d08a58'))]
    camera([(0,(.3,-4.6,4.4),(0,11,1.6),30),(s.T,(.1,-2.0,2.2),(0,8,1.4),34)],s.n,fstop=4,focus=(0,7,1.4)); s.grade(fog=('#33487e',10,60,.5),bloom=.5,bloom_at=.9,exposure=.55)
def door(s):
    h=street(1,3); sky(NIGHT,stars=1); moon(2.0,(-.35,-.5,.75)); hx=house(0,2.2,5,3.6,3.2,0,0,door=0,seed=41); box(1.0,.5,2.0,(0,.42,1.0),flat('#ffb050',1,emit=1.6),bev=.01); lamp('AREA',(0,.05,1.5),90,'#ffa550',.9,look=(0,-3,1.0)); lamp('AREA',(-3.6,-4.4,3),46,'#8ea4ff',3,look=(0,0,1)); lamp('AREA',(3.4,-3.6,2.4),40,'#ffb478',2,look=(0,0,1.2)); lantern((.75,.02,1.95),1.3,s.n,36)
    k=s.person('keeper',(.12,.10),4,ground=h); j=s.person('joseph',(-.62,-1.35),152,ground=h); d=s.beast('donkey',(1.75,-2.7),38,ground=h); m=s.person('mary'); ride(m,d,1.17,turn=-1.35); m.pose(0,'sit',lh=(.08,-.28,.9),rh=(-.10,-.30,.88),sad=.35,smile=.1,head=(8.,0.,0.)); m.look(.3,head(k,1.5)); blanket(d,.27,.62,('#9c4a3a','#e6c88e'),1.19,.05)
    s.says(j,0); s.says(k,1); j.look(0,head(k,1.55)); k.look(0,head(j,1.55)); j.pose(0,'open',lh=(.24,-.34,1.0),rh=(-.24,-.34,1.0),sad=.5,smile=.1); j.pose(s.at(0,.5),'open',rh=(-.46,-.05,1.12),lh=(.14,-.34,1.05),sad=.6,smile=.1); j.pose(s.at(1),'stand',lh=(.10,-.24,.95),rh=(-.08,-.24,.95),sad=.7,smile=0.); k.pose(0,'stand',lh=(.05,-.30,1.0),rh=(-.05,-.30,1.0),smile=.2); a=s.at(1); k.pose(a,'open',sad=.6,smile=.05,lh=(.36,-.30,1.05),rh=(-.36,-.30,1.05)); [k.key(a+i*.36,head=(4.,12.*(-1)**i,0.)) for i in range(5)]; k.key(a+1.9,head=(8.,0.,0.)); j.look(a+2.0,head(m,1.8)); 
    camera(cuts((0,s.at(1)-.1,[((2.0,-4.9,1.75),(-.05,-.7,1.22),38),((1.7,-4.6,1.65),(-.1,-.7,1.25),40)]),(s.at(1)-.1,s.T,[((1.25,-1.95,1.58),(.08,.0,1.40),40),((1.15,-1.80,1.58),(.08,.0,1.42),42)])),s.n,fstop=2.8,focus=lambda t:(-.6,-1.3,1.4) if t<s.at(1)-.1 else (.1,0,1.5)); s.grade(bloom=.45,bloom_at=.95,exposure=.6)
# ------------------------------------------------------------------ the stable
def stable(n,x=0,y=0,lampe=95,hay=True,inside=True):
    """A rough shelter against a rock: posts, a thatched roof and straw"""
    w=WOOD(1.0,'#a87c50'); b=BEAM('#9c7450'); 
    for px,py,ph in((-2.3,-1.0,2.5),(2.3,-1.0,2.55),(-2.35,1.7,2.1),(2.35,1.7,2.15),(-.0,1.75,2.15)): pole((x+px,y+py,0),(x+px+.03,y+py,ph),.085,b,.07,bend=.05)
    pole((x-2.7,y-1.0,2.5),(x+2.7,y-1.0,2.55),.085,b,bend=.05); pole((x-2.7,y+1.7,2.1),(x+2.7,y+1.7,2.15),.08,b)
    for i in range(9): px=-2.5+i*.63; pole((x+px,y-1.45,2.70),(x+px,y+2.1,2.12),.045,b)
    v=[];ns=60; th=pbr('thatch_roof_angled',1.5,'#d9b678',bump=1)
    for i in range(ns):
        for j in range(24): u=i/(ns-1);q=j/23; v.append((x-2.95+5.9*u,y-1.62+3.95*q,2.80-.66*q+.05*noise.noise(V((u*14,q*8,1)))+.03*noise.noise(V((u*50,q*3,1)))))
    o=mesh('roof',v,[(i*24+j,(i+1)*24+j,(i+1)*24+j+1,i*24+j+1) for i in range(ns-1) for j in range(23)],th); o.modifiers.new('s','SOLIDIFY').thickness=.14; straw(500,(x-2.9,x+2.9,y-1.72,y-1.45),2.66,9,.34); straw(700,(x-2.9,x+2.9,y-1.6,y+1.9),2.6,10,.3,mound=lambda a,c:.28-.17*(c-y+1.6))
    for i in range(20): box(.255,.05,2.05+.05*math.sin(i*7),(x-2.45+i*.258,y+1.82,1.02),w,rot=(0,0,.02*math.sin(i*5)),bev=.008)
    for m in(-1,1):
        for i in range(7): box(.05,.27,1.0+.06*math.sin(i*4+m),(x+m*2.38,y-.05+i*.28,.5),w,bev=.008)
        pole((x+m*2.38,y-1.0,1.02),(x+m*2.38,y+1.7,1.05),.045,b)
    if hay: straw(5200,(x-2.3,x+2.3,y-1.3,y+1.7),.0,5,.24,height=.05); haystack((x-1.75,y+1.15,0),.75,.62,3); haystack((x+1.9,y+1.3,0),.62,.5,4)
    lantern((x+.78,y+1.45,1.62),1.5,n,lampe,seed=3); box(.5,.22,.05,(x+.82,y+1.6,1.6),w,bev=.01); l=lamp('POINT',(x,y+.3,1.9),lampe*.55,'#ffb066',.5); 
def night_hill(s,seed=6,flat_r=7,rise=0,amp=3.4,area=(-60,60,-30,70)):
    h=rolling(amp,.045,flat_r,seed,rise=rise); terrain(h,area,pbr('aerial_grass_rock',6,'#cdd0a8',tex2='aerial_sand',m2=.55),.6); return h
def lights_far(h,c,n=22,seed=1,sp=(16,8)):
    r=random.Random(seed)
    for i in range(n): x=c[0]+r.gauss(0,1)*sp[0]*.5; y=c[1]+r.gauss(0,1)*sp[1]*.5; z=h(x,y) if h else c[2]; w=r.uniform(3,5); hh=r.uniform(2.4,4.6); box(w,w,hh,(x,y,z+hh/2-.3),MUD('#d8bb90'),rot=r.random()*.4,bev=.08); box(.7,.1,1.0,(x+r.uniform(-1,1),y-w/2-.06,z+hh*.42),flat('#ffb45a',.8,emit=7),bev=0)
def outside(s,star_on=True,grade=1):
    h=night_hill(s); sky(NIGHT,stars=1.1,light=1.15); moon(2.3,(-.55,-.45,.6)); stable(s.n,0,0,130); prop('namaqualand_cliff_01',(-5.2,4.2,-.6),1.0,.5); prop('rock_face_01',(4.6,3.6,-.3),1.1,2.2); rocks(h,(-22,22,-7,20),24,5,lambda x,y:abs(x)>4.2 or y>5); grass(h,(-16,16,-9,16),420,('#5d7038','#a8b070'),keep=lambda x,y:not(abs(x)<2.9 and -2.2<y<3) and abs(x+1-.6*y)>.7); tree(-6.4,-1.2,4,6,h(-6.4,-1.2)); tree(7.2,1.2,3.6,9,h(7.2,1.2)); lights_far(h,(13,34),18,4,(22,8)); ridges(('#33457a','#2b3c6e','#26366a'),3); return h
def stable_(s): pass
def stable_shot(s):
    h=outside(s); dk,jo,ma=trio(s,[(9.2,-7.2),(6.2,-5.2),(3.6,-3.4),(2.2,-2.5)],h,0,s.T+2.0,1.9); s.beast('cow',(-1.15,.75),-28); s.beast('sheep',(1.35,.5),20)
    ma.look(0,(0,0,1)); jo.look(1.5,(0,0,1.2)); jo.look(s.T*.6,head(ma,1.9)); camera([(0,(-3.4,-10.4,2.5),(3.2,-1.8,1.7),30),(s.T,(-1.6,-9.0,1.8),(2.0,-1.4,1.45),33)],s.n,fstop=4,focus=head(jo,1.2)); s.grade(fog=('#33487e',14,120,.55),bloom=.45,bloom_at=.95,exposure=.6)
def born(s):
    h=outside(s); S.star((.02,.80,.62),300,26); beam((3,150,120),(0,1,0),2.2,3.2,'#dfe6ff',.16); lamp('SPOT',(0,-3,16),900,'#e8ecff',1.2,look=(0,0,0),spot=34); s.beast('cow',(-1.25,.75),-28); s.beast('sheep',(1.5,.3),35); s.beast('donkey',(1.45,1.0),-30); manger((0,.1,0)); m=s.person('mary',(-.62,-.05),70); m.pose(0,'kneel',lh=(.05,-.32,.62),rh=(-.12,-.34,.60)); m.look(0,(0,.1,.75)); j=s.person('joseph',(.72,.35),-60); j.pose(0,'stand',lh=(.10,-.24,.98),rh=(-.08,-.24,.98)); j.look(0,(0,.1,.75)); baby((.22,0,.74),.5); lamp('POINT',(0,.05,1.12),26,'#ffe2a8',.12)
    camera([(0,(.3,-13,3.2),(.3,18,14.5),30),(s.T*.16,(.3,-13,3.2),(.3,18,13.8),30),(s.T*.62,(.12,-10,2.3),(0,.6,1.9),33),(s.T,(.05,-9.2,2.0),(0,.5,1.7),34)],s.n,fstop=5,dof=False); s.grade(fog=('#33487e',16,130,.5),bloom=.7,bloom_at=.9,exposure=.6)
def holy(s,wide=0):
    moon(2.2,(.35,-.6,.55)); 
    stable(s.n,0,0,110); terrain(lambda x,y:-.03+.03*noise.noise(V((x,y,0))),(-30,30,-40,8),pbr('brown_mud_dry' if False else 'clay_plaster',3,'#a8855c'),.3); sky(NIGHT,stars=1); box(34,.4,9,(0,4.6,4.4),pbr('rock_face_03',4,'#b09a80'),bev=0,wob=.4); lamp('AREA',(-2.8,-3.2,2.6),64,'#93a8ff',2.6,look=(0,0,.8)); manger((0,0,0)); baby((.23,-.01,.75),.54); lamp('POINT',(0,-.02,1.10),22,'#ffe6b4',.10).data.energy=12; lamp('AREA',(.9,-1.7,2.4),40,'#ffd29a',.8,look=(0,0,.8)); motes(110,(-2.2,2.2,-1.6,1.6,.3,2.3),.0035,'#ffe2a0',8,s.n,.04)
def manger_shot(s):
    holy(s); m=s.person('mary',(-.66,.16),78); m.pose(0,'kneel',lh=(.10,-.42,.66),rh=(-.18,-.40,.64),lp=(1,.2,-.6),rp=(-1,.2,-.6),smile=.85,head=(6.,0.,0.),grip=.1,lgrip=.1); m.look(0,(0,.12,.70)); m.pose(s.T*.4,'kneel',lh=(.02,-.52,.74),rh=(-.20,-.40,.64),smile=.9); j=s.person('joseph',(.74,.42),-62); j.pose(0,'stand',spine=(14.,0.,0.),rh=(-.10,-.34,.98),lh=(.14,-.30,1.02),smile=.8); j.look(0,(0,.1,.72)); c=s.beast('cow',(-1.35,1.25),42); c.key(0,neck=20.); c.look(0,(0,0,.8)); d=s.beast('donkey',(1.75,1.2),-40); d.key(0,neck=16.); d.look(0,(0,0,.8)); s.beast('lamb',(.95,-.72),-60,scale=.6).look(0,(0,0,.7))
    camera([(0,(.55,-3.1,1.62),(.0,.15,.98),38),(s.T,(.25,-2.05,1.62),(.0,.12,.92),40)],s.n,fstop=2.6,focus=(0,.05,.78)); s.grade(bloom=.45,bloom_at=1.0,exposure=.55)
# ------------------------------------------------------------------ the shepherds
def pasture(s,firelight=True,sheep=True,town=True):
    h=lambda x,y:.6*noise.noise(V((x*.10,y*.10,2)))*min(1,math.hypot(x,y)/8)+.05*noise.noise(V((x,y,1)))-max(0,y-7)*.15; terrain(h,(-50,50,-14,60),pbr('aerial_grass_rock',6,'#c2cc98',tex2='leafy_grass',m2=.5),.5); sky(NIGHT,stars=1.2,light=1.1); moon(2.0,(-.55,-.3,.6)); grass(h,(-14,14,-7,9),900,('#4f6a34','#a3b46a'),(.5,1.2),keep=lambda x,y:math.hypot(x,y-.2)>1.1,hh=.24); rocks(h,(-18,18,-3,12),14,6,lambda x,y:math.hypot(x,y)>5,40)
    if town: lights_far(None,(8,50,-6.6),26,6,(30,8))
    ridges(('#2f4176','#29396c','#243466'),4,(95,130,170),(9,17,27)); tree(-6.8,3.6,4.0,6,h(-6.8,3.6)); tree(9.5,4.5,3.4,2,h(9.5,4.5))
    if firelight: fire((0,.2,h(0,.2)),s.n)
    out=[]
    if sheep:
        r=random.Random(5)
        for i,(x,y,f,l) in enumerate(((-3.1,2.6,40,1),(-2.0,3.6,-60,0),(2.6,3.0,100,1),(3.7,2.0,-30,0),(1.0,4.4,10,1),(4.8,3.8,60,0),(-4.4,1.4,-20,1),(-.6,5.0,150,0))): q=s.beast('sheep' if i%4!=3 else 'blacksheep',(x,y),f,ground=h); q.key(0,lie=float(l),neck=0. if l else 38.); out.append(q)
        q=s.beast('lamb',(1.75,1.55),-140,scale=.6,ground=h); q.key(0,lie=1.); out.append(q)
    return h,out
def herders(s,h):
    a=s.person('shep1',(-1.55,.35),62,ground=h); b=s.person('shep2',(1.5,.75),-70,ground=h); c=s.person('shepboy',(.25,1.75),5,ground=h,scale=1.0); return a,b,c
def seat(p,z=0): p.pose(0,'sit',lh=(.16,-.42,.74),rh=(-.16,-.42,.74)); return p
def hills(s):
    h,sh=pasture(s); a,b,c=herders(s,h); seat(a); seat(b); seat(c); [prop('boulder_01',(x,y,h(x,y)-.42),.62,t) for x,y,t in((-1.75,.28,0),(1.72,.85,1),(.28,2.0,2))]; a.look(0,(0,.2,.9)); a.look(3,head(b,1.0)); b.look(0,(0,.2,.6)); c.look(0,(2.2,4,.8)); c.look(2.6,(-1.5,.4,1.0)); staff(b,'R',.95,.6,True); a.pose(1.5,'sit',lh=(.16,-.62,.86),rh=(-.16,-.62,.86),lgrip=0.,grip=0.)
    camera([(0,(-3.4,-7.4,2.7),(.4,2.0,1.1),32),(s.T,(-2.3,-6.0,1.9),(.2,1.2,.95),36)],s.n,fstop=3.2,focus=(0,.6,.9)); s.grade(fog=('#2f4378',16,130,.55),bloom=.5,bloom_at=.95,exposure=.75)
def glory(s,p,t0,t1,e=240,col='#ffe4ae'):
    l=lamp('SPOT',(p[0],p[1]-.3,p[2]+5),0,col,1.0,look=(0,.5,0),spot=95); f=lambda t:max(0,min(1,(t-t0)/(t1-t0)))**1.5; vary(l.data,'energy',lambda t:e*2.2*f(t),s.n); q=lamp('POINT',(p[0],p[1]-.6,p[2]+1.6),0,col,.8); vary(q.data,'energy',lambda t:e*.6*f(t),s.n)
def news(s):
    h,sh=pasture(s); a,b,c=herders(s,h); g=s.person('angel',(.1,3.6),0); g.key(0,lift=4.4); g.key(2.4,lift=1.55); g.key(s.T,lift=1.8); t=s.at(1); g.pose(0,'open'); g.pose(t+.4,'open',lh=(.46,-.34,1.28),rh=(-.46,-.34,1.28),smile=.8); g.pose(s.at(1,.45),'praise',head=(0.,0.,0.),lh=(.50,-.24,1.50),rh=(-.50,-.24,1.50),smile=.9); g.pose(s.at(1,.72),'point',lh=(.40,-.25,1.12),rh=(-.42,-.42,1.38),smile=.8); s.says(g,1); fade(g); wings(g,lambda t:.55+.45*math.exp(-t*.7),1.15,.16); g.look(t,(-.5,-1,.9)); s.look['reveal']=(g,.35)
    for p,x in((a,-1),(b,1),(c,0)): p.look(.7,head(g,1.6) if False else (0.1,3.6,3.2),.45); seat(p); p.key(.6,sit=1.); p.pose(1.5,'kneel',sit=0.,lh=(.18,-.36,1.0),rh=(-.18,-.36,1.0),spine=(-12.,0.,0.),wide=.9,open=.6,brow=1.,smile=0.); p.pose(t+2.0,'kneel',wide=.4,open=.15,brow=.7,smile=.5,lh=(.05,-.30,.98),rh=(-.05,-.30,.98)); p.pose(s.at(1,.8),'kneel',lh=(.03,-.27,1.08),rh=(-.03,-.27,1.08),smile=.9,open=0.)
    a.key(0,face=62.); a.key(1.6,face=150.); b.key(0,face=-70.); b.key(1.6,face=-150.); c.key(0,face=5.); c.key(1.6,face=178.); a.key(1.6,move=(0.,-.5,0.)); b.key(1.6,move=(0.,-.7,0.)); c.key(1.6,move=(.2,-2.2,0.)); glory(s,(.1,3.6,1.6),.2,1.6); beam((.1,6,16),(.1,3.6,.0),1.2,3.4,'#ffe6b0',.22); motes(220,(-3,3,1.5,5.5,.6,6),.008,'#ffe8b0',14,s.n,.1)
    camera(cuts((0,s.at(1,.33),[((-.9,-7.2,1.5),(.1,2.6,2.0),30),((-.5,-6.3,1.35),(.1,2.8,2.25),32)]),(s.at(1,.33),s.at(1,.66),[((-.7,-.6,1.9),(.1,3.6,3.15),40),((-.6,-.4,1.95),(.1,3.6,3.2),42)]),(s.at(1,.66),s.T,[((1.7,3.9,1.75),(-.35,-.4,.95),36),((1.5,3.6,1.6),(-.35,-.4,.98),38)])),s.n,fstop=3.2,focus=lambda t:(.1,3.6,3.2) if t<s.at(1,.66) else (-.3,-.4,1)); s.grade(fog=('#2c3a72',16,130,.5),bloom=.4,bloom_at=1.05,exposure=.6)
def sky_shot(s):
    h,sh=pasture(s,False,True); a,b,c=herders(s,h)
    for p,x in((a,-1.0),(b,1.1),(c,.1)): p.fix=lambda t,x=x,p=p:(V((x,-.9-abs(x)*.2,h(x,-1))),math.pi); p.pose(0,'kneel',lh=(.03,-.27,1.08),rh=(-.03,-.27,1.08),smile=.9,brow=.6); p.look(0,(0,8,5.5))
    b.pose(1.5,'kneel',lh=(.40,-.25,1.45),rh=(-.40,-.25,1.45)); P=[(0,7.5,3.1,1.15),(-2.5,8.6,3.8,1),(2.5,8.6,3.8,1),(-4.7,10.2,4.9,1),(4.7,10.2,4.9,1),(-1.5,11.5,6.0,1),(1.5,11.5,6.0,1),(-3.7,13,7.4,1),(3.7,13,7.4,1),(0,14,8.4,1)]
    for i,(x,y,z,k) in enumerate(P): g=s.person('angel' if i%2==0 else 'angel2',(x,y),-x*7,scale=k); g.key(0,lift=z-1.2 if False else z+.5); g.key(s.T,lift=z); g.pose(0,'open'); g.pose(1.4+.12*i,'praise' if i%3!=1 else 'pray',smile=.9); g.pose(s.T,'praise' if i%3!=1 else 'open',smile=1.); fade(g); wings(g,lambda t,i=i:.6+.18*math.sin(t*1.3+i),1.1,.22); (s.says(g,1) if i<5 else 0)
    glory(s,(0,7,4),-2,.2,420); lamp('AREA',(0,3,11),900,'#ffe2a8',9,look=(0,10,4)); lamp('AREA',(0,18,12),1400,'#ffd890',12,look=(0,8,3)); [beam((x*1.5,24,24),(x,9,-1),1.6,3.2,'#ffe6b0',.12) for x in(-5,0,5)]; motes(320,(-8,8,3,14,.5,10),.011,'#ffe8b0',14,s.n,.12)
    camera([(0,(0,-6.4,1.35),(0,8,3.6),28),(s.T,(0,-4.6,1.7),(0,9,5.0),30)],s.n,fstop=5,focus=(0,8,4)); s.grade(fog=('#343f78',20,130,.5),bloom=.45,bloom_at=1.05,exposure=.6)
def run(s):
    h=lambda x,y:.13*(y+4)*min(1,max(0,(y+6)/6))+.35*noise.noise(V((x*.12,y*.12,4)))+.04*noise.noise(V((x,y,1))); terrain(h,(-40,40,-14,50),pbr('aerial_grass_rock',6,'#c2cc98',tex2='leafy_grass',m2=.5),.5); sky(NIGHT,stars=1.2,light=1.5); moon(4.2,(.5,-.5,.6)); S.star((-.30,.82,.42),300,22); lamp('AREA',(-3,-9,4),240,'#ffd8a0',4,look=(0,0,1.5)); grass(h,(-14,14,-7,16),900,('#4f6a34','#a3b46a'),(.5,1.2),hh=.24); rocks(h,(-18,18,-4,22),18,6,lambda x,y:abs(x)>3.4,40); tree(-6.8,6,4.0,6,h(-6.8,6)); tree(6.5,9,3.6,2,h(6.5,9))
    T=s.T; c=s.person('shepboy',ground=h); a=s.person('shep1',ground=h); b=s.person('shep2',ground=h); c.stride=1.5; a.stride=b.stride=1.85
    c.walk([(-.2,9.5),(-.1,4),(.0,-1.5),(.2,-6.5)],-.4,T); a.walk([(1.2,12),(1.1,6),(1.0,.5),(1.1,-5)],-.4,T+.3); b.walk([(-1.5,13.5),(-1.4,7),(-1.3,1.2),(-1.4,-4)],-.4,T+.4); s.says(a,0)
    for p in(a,b,c): p.key(0,smile=1.,brow=.6)
    a.pose(0,'stand',rh=(-.34,-.40,1.10),grip=1.); a.key(0,lh=(.30,-.20,1.45)); a.key(1.6,lh=(.34,-.10,.95)); staff(a,'R',1.0,.6,True); a.look(.2,head(b,1.4)); a.look(1.8,None)
    for i,(x,y) in enumerate(((.55,10.6),(2.3,10.2),(-2.6,9.8),(-.8,14),(.2,15.5))): q=s.beast('sheep' if i!=1 else 'blacksheep',ground=h,gait='trot'); q.walk([(x,y),(x*1.02,y-6),(x*1.05,y-15.5)],-.4,T+.4)
    q=s.beast('lamb',ground=h,gait='trot',scale=.6); q.walk([(.65,8.9),(.7,3),(.8,-6.8)],-.4,T+.1)
    camera([(0,(-1.4,-3.2,1.15),(0,5,1.5),34),(T,(-2.3,-8.6,1.25),(.0,-1,1.25),30)],s.n,fstop=4,focus=head(c,1.1)); s.grade(fog=('#2f4378',16,110,.5),bloom=.5,exposure=.75)
def visit(s):
    holy(s); old=set(bpy.data.objects); ridges(('#33457a','#2b3c6e','#26366a'),3); lights_far(None,(6,24,-1.2),12,4,(26,6)); tree(5.5,9,4,6,-.1); tree(-6.5,11,4.4,9,-.1)
    for o in set(bpy.data.objects)-old: o.matrix_world=Matrix.Rotation(math.pi,4,'Z')@o.matrix_world      # the hills they came from, behind the shepherds
    m=s.person('mary',(-.68,.42),62); m.pose(0,'kneel',lh=(.05,-.30,1.0),rh=(-.05,-.32,1.0),smile=.85); m.look(0,(0,.1,.72)); m.look(3,(.4,-1.5,.95)); j=s.person('joseph',(.72,.62),-40); j.pose(0,'open',lh=(.24,-.32,1.02),rh=(-.34,-.28,1.02),smile=.8); j.look(0,(-.2,-1.5,1.1)); j.look(3.5,(0,0,.7))
    A=[('shep1',(-1.05,-.72),158),('shepboy',(.05,-1.02),180),('shep2',(1.10,-.62),205)]
    for i,(nm,p,f) in enumerate(A): q=s.person(nm,p,f); q.look(0,(0,.05,.74)); q.pose(0,'stand',lh=(.12,-.26,1.0),rh=(-.12,-.26,1.0),wide=.4,brow=.7,smile=.6); q.key(.6+.5*i,kneel=0.); q.pose(2.0+.5*i,'kneel',lh=(.03,-.27,1.04),rh=(-.03,-.27,1.04),smile=.95,brow=.6,wide=.15)
    c=s.beast('cow',(-1.55,1.36),98); c.key(0,neck=20.); s.beast('donkey',(1.75,1.2),-38).key(0,neck=12.); l=s.beast('lamb',(-.42,-.75),165,scale=.6); l.look(0,(0,0,.6))
    camera(cuts((0,s.T*.52,[((2.1,-3.5,1.85),(-.05,-.1,.95),34),((1.7,-3.1,1.65),(-.05,-.1,.92),36)]),(s.T*.52,s.T,[((.10,.92,1.58),(.02,-.95,.98),25),((.04,.76,1.52),(.02,-.95,.98),26)])),s.n,fstop=3,focus=lambda t:(0,0,.8) if t<s.T*.52 else (.1,-1.0,1.05)); s.grade(bloom=.45,bloom_at=1.0,exposure=.55)
# ------------------------------------------------------------------ the wise men
def star_shot(s):
    h=lambda x,y:2.6*noise.noise(V((x*.035,y*.05,8)))*min(1,max(0,abs(y)-1.5)/8)+.10*math.sin(x*.4+y*.2)*.3; terrain(h,(-80,80,-16,80),pbr('aerial_sand',7,'#c9c0d8',bump=.6),.6); sky(NIGHT,stars=1.4,light=1.2); S.star((-.52,.74,.36),300,30); sunlight((-.5,.7,.5),2.6,'#c4d0ff',1); lamp('AREA',(2,-10,5),420,'#ffcf98',6,look=(0,0,2)); ridges(('#3a4a86','#33427c','#2c3a72'),7); palm(9,8,6.5,3,h(9,8)); palm(10.4,9,5.4,4,h(10.4,9)); scatter('stone_01',spread(60,(-20,20,-6,12),h,8,(.4,1.4))); T=s.T
    for i,(nm,x,y,cl) in enumerate((('wise1',2.0,.2,('#7a2f4a','#e8c25a')),('wise2',5.4,.5,('#274a86','#e8dcc0')),('wise3',8.8,.1,('#c96a2e','#5a2f70')))):
        c=s.beast('camel',ground=h); c.walk([(x,y),(x-3.5,y+.1),(x-7.2,y)],-.2,T+.2); w=s.person(nm); ride(w,c,2.02,-.30,0); w.pose(0,'stand',astride=1.,lh=(.10,-.42,.92),rh=(-.10,-.42,.92),grip=1.,lgrip=1.); w.look(0,(-60,85,46)); blanket(c,.36,.9,cl,1.80,-.05,.62,5)
        if i==0: w.pose(2.0,'stand',astride=1.,rh=(-.52,-.55,1.52),grip=.6); w.pose(5.0,'stand',astride=1.,rh=(-.10,-.42,.92))
    camera([(0,(3.0,-10.8,1.5),(-.2,2,3.5),29),(T,(-.6,-10.0,1.6),(-4.6,2,3.5),30)],s.n,fstop=5,focus=(0,0,2.4)); s.grade(fog=('#3a4a86',18,140,.5),bloom=.6,bloom_at=.9,exposure=.75)
def gifts(s):
    room(1.0,s.n); sky(NIGHT,stars=1); lamp('AREA',(1.35,2.2,1.9),60,'#dfe6ff',.8,look=(0,-1,.6)); lamp('AREA',(-1.4,-3.0,2.5),60,'#ffca90',1.8,look=(0,0,.9)); lamp('AREA',(2.6,-2.4,2.2),30,'#9db4ff',1.8,look=(0,0,.9)); m=s.person('mary',(-.05,1.20),2); m.pose(0,'sit',lh=(-.11,-.30,.80),rh=(.13,-.28,.76),lp=(1,.2,-.7),rp=(-1,.2,-.7),smile=.8,head=(10.,0.,0.)); b=baby((0,0,0),.50); m.give(b,'chest',loc=(-.20,-.27,1.00),rot=(-68,0,-90)); m.look(0,(.1,.7,.8)); m.look(2.5,(.2,-.8,1.0)); prop('wooden_stool_01',(-.05,1.32,0),1.05); j=s.person('joseph',(-.78,1.45),18); j.look(0,(.4,-.8,1.0)); j.pose(0,'stand',lh=(.12,-.24,.98),rh=(-.10,-.24,.98),smile=.7)
    chest=prop('treasure_chest',(0,0,0),.42); chest['sz']=.42; gold=prop('brass_vase_01' if False else 'ceramic_vase_03',(0,0,0),1); 
    W=[('wise1',(-.92,-.50),155),('wise2',(.12,-.68),180),('wise3',(1.12,-.25),212)]; ts=[s.lines[0]['at']+x for x in(4.4,6.2,7.6)]
    for i,(nm,p,f) in enumerate(W):
        w=s.person(nm,p,f); w.pose(0,'stand',lh=(.13,-.34,1.0),rh=(-.13,-.34,1.0),grip=.1,lgrip=.1); w.pose(1.0+.4*i,'kneel',lh=(.13,-.36,.98),rh=(-.13,-.36,.98),smile=.7); w.look(0,(0,1.0,.95)); w.pose(ts[i]-.6,'kneel',lh=(.13,-.36,.98),rh=(-.13,-.36,.98)); w.pose(ts[i]+.3,'kneel',lh=(.13,-.52,1.02),rh=(-.13,-.52,1.02),spine=(14.,0.,0.),smile=.9)
        if i==0: g=box(.26,.18,.15,(0,0,0),flat('#d8a93c',.25,metal=1),bev=.02); q=lathe([(0,0),(.12,0),(.09,.05),(0,.07)],flat('#ffcf50',.2,metal=1),(0,0,.07)); q.parent=g
        elif i==1: g=lathe([(0,-.10),(.07,-.10),(.10,-.02),(.07,.08),(.03,.12),(.045,.15),(0,.17)],flat('#e8e0d0',.2,coat=1))
        else: g=lathe([(0,-.10),(.06,-.10),(.09,.0),(.08,.07),(.05,.10),(.02,.16),(0,.17)],flat('#b5602e',.25,metal=.9))
        w.give(g,'chest',loc=(0,-.42,1.06),fn=None); w.items[-1]=w.items[-1]; w.giftat=ts[i]
        H=w; ob=g; w.items.pop(); w.between=ob
    camera(cuts((0,ts[0]-.9,[((1.9,-3.4,2.05),(-.05,.45,.92),32),((1.5,-3.1,1.95),(-.05,.45,.90),34)]),(ts[0]-.9,s.T,[((-.25,1.05,1.66),(.0,-.55,.92),21),((.25,1.0,1.60),(.04,-.55,.93),22)])),s.n,fstop=3.2,focus=lambda t:(0,.6,1.0) if t<ts[0]-.9 else (.2,-.45,1.0)); s.grade(bloom=.5,bloom_at=.95,exposure=.4)
def end(s):
    h=outside(s); S.star((.02,.95,.31),300,26); beam((3,170,56),(0,1,0),2.2,3.2,'#dfe6ff',.14); lamp('SPOT',(0,-3,16),900,'#e8ecff',1.2,look=(0,0,0),spot=34); manger((0,.05,0)); baby((.22,0,.74),.5); lamp('POINT',(0,.0,1.12),26,'#ffe2a8',.12); m=s.person('mary',(-.66,.2),70); m.pose(0,'kneel',lh=(.05,-.42,.68),rh=(-.16,-.40,.66),smile=.9); m.look(0,(0,.1,.75)); j=s.person('joseph',(.74,.4),-60); j.pose(0,'stand',lh=(.10,-.24,.98),rh=(-.08,-.24,.98)); j.look(0,(0,.1,.75))
    for nm,p,f in(('shep1',(-1.4,-1.5),160),('shepboy',(-.6,-1.75),172),('shep2',(1.35,-1.55),205)): q=s.person(nm,p,f); q.pose(0,'kneel',lh=(.03,-.27,1.04),rh=(-.03,-.27,1.04)); q.look(0,(0,.05,.74))
    s.beast('cow',(-1.45,1.0),40); s.beast('donkey',(1.75,1.0),-38); s.beast('sheep',(2.9,-2.0),150,ground=h); s.beast('sheep',(-3.3,-2.2),-120,ground=h); s.beast('lamb',(.55,-1.35),118,scale=.6)
    camera([(0,(.25,-4.8,1.65),(0,.2,1.0),36),(s.T*.25,(.25,-5.0,1.7),(0,.2,1.05),36),(s.T,(.4,-17.5,4.2),(.2,12,6.5),28)],s.n,fstop=5,dof=False); s.grade(fog=('#33487e',16,130,.5),bloom=.7,bloom_at=.9,exposure=.6)
NAMES=dict(stable='stable_shot',manger='manger_shot',sky='sky_shot',star='star_shot')
