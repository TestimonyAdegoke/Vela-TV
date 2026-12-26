import bpy,sys,os
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
import people
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=D+f'/kit/cast/{a[0]}.blend'); rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; body=bpy.data.objects[a[0]+'.body']; kb=body.data.shape_keys.key_blocks; h=rig.data.bones['head'].head_local
E=[dict(shut=.2,inner=1.5,smile=.5),dict(shut=.28,inner=2.5,smile=.6),dict(shut=.2,inner=2.5,outerdown=0,smile=.9),dict(shut=.12,inner=2,brow=1.5,open=.22,smile=.2),dict(shut=.2,inner=2,open=.28,smile=.35),dict(shut=.2,inner=2,open=.18,smile=.5),dict(shut=.05,inner=2.5,brow=2.5,open=.35,smile=.1),dict(shut=.3,inner=3,sad=.6),dict(shut=.2,inner=3,brow=1),dict(shut=1,inner=2,smile=.7)]
for k in kb: k.slider_max=4
for m in bpy.data.materials:
    if 'teeth' in m.name or 'tongue' in m.name: p=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; print(m.name,[l.from_node.name for l in p.inputs['Base Color'].links]); [setattr(n.inputs[0],'default_value',1) or print(n.name,[tuple(round(c,2) for c in x.default_value) if hasattr(x.default_value,'__len__') else x.default_value for x in n.inputs]) for n in m.node_tree.nodes if n.type=='MIX_RGB']
M=dict(shut=['eye-left-closure','eye-right-closure'],outerdown=[],smile=['mouth-corner-puller'],inner=['eyebrows-left-inner-up','eyebrows-right-inner-up'],open=['mouth-open'],dep=[],part=['mouth-part-later'],purse=['mouth-pursing'],brow=['eyebrows-left-up','eyebrows-right-up'],wide=['eye-left-opened-up','eye-right-opened-up'],sad=['mouth-depression'],frown=['eyebrows-left-down','eyebrows-right-down'])
for i,e in enumerate(E):
    for k in kb[1:]: k.value=0
    for n,v in e.items():
        for k in M[n]: kb[k].value=v
    if i==0: people.studio(rig,cam=(.16,-1.0,h.z+.12),look=(0,-.05,h.z+.09),lens=95,out=D+f'/out/fc_{i}.png',size=(360,360))
    else: bpy.context.scene.render.filepath=D+f'/out/fc_{i}.png'; bpy.ops.render.render(write_still=True)
