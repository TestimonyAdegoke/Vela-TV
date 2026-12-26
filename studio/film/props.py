"""Turns the polyhaven.com models into one library, kit/cast/props.blend: one object for each, standing on the ground"""
import bpy,os,glob
D=os.path.dirname(os.path.abspath(__file__)); K=D+'/kit/'; C=bpy.context
bpy.ops.wm.read_homefile(use_empty=True); keep=[]
MAX=dict(searsia_burchellii=90000,island_tree_01=110000,island_tree_02=110000,tree_small_02=110000)
for g in sorted(glob.glob(K+'ph/m/*/*.gltf')):
    n=os.path.basename(g)[:-5]; before=set(bpy.data.objects)
    try: bpy.ops.import_scene.gltf(filepath=g)
    except Exception as e: print('bad',n,e); continue
    new=[o for o in bpy.data.objects if o not in before]; ms=[o for o in new if o.type=='MESH']
    tops=sorted(ms,key=lambda o:-len(o.data.vertices)); groups={'':ms}
    # sets of separate things (plants, stones) lie side by side: keep each one too
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms: o.select_set(True)
    C.view_layer.objects.active=ms[0]; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    parts=[]
    for i,o in enumerate(ms):
        o.name=f'{n}.{i}' if len(ms)>1 else n
        v=[c.co for c in o.data.vertices]; lo=[min(c[k] for c in v) for k in range(3)]; hi=[max(c[k] for c in v) for k in range(3)]
        for c in o.data.vertices: c.co.x-=(lo[0]+hi[0])/2; c.co.y-=(lo[1]+hi[1])/2; c.co.z-=lo[2]
        o.location=(0,0,0); m=MAX.get(n,45000)
        if len(o.data.vertices)>m: C.view_layer.objects.active=o; d=o.modifiers.new('d','DECIMATE'); d.ratio=m/len(o.data.vertices); bpy.ops.object.modifier_apply(modifier='d')
        parts.append((o.name,len(o.data.vertices),[round(hi[k]-lo[k],2) for k in range(3)])); keep.append(o)
    for o in new:
        if o not in ms: bpy.data.objects.remove(o)
    print('#',n,parts[:8],len(parts))
for m in bpy.data.materials:
    if m.node_tree and any(l.to_socket.name=='Alpha' for l in m.node_tree.links): m.surface_render_method='DITHERED'
bpy.ops.wm.save_as_mainfile(filepath=K+'cast/props.blend')
