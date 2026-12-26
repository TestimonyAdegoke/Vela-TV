import bpy,os
K=os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit')
bpy.ops.extensions.package_install_files(filepath=K+'/zip/mpfb.zip',repo='user_default',enable_on_install=True)
bpy.ops.wm.save_userpref()
import importlib; print([m for m in bpy.context.preferences.addons.keys()])
p=bpy.context.preferences.addons['cycles'].preferences if 'cycles' in bpy.context.preferences.addons else None
if p:
    p.compute_device_type='OPTIX'; p.refresh_devices(); print([(d.name,d.type) for d in p.devices])
