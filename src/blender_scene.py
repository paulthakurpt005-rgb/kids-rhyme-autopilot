# Run with: blender -b -noaudio --python blender_scene.py -- output.png THEME TITLE
import bpy, sys, math
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
out=args[0] if args else "/tmp/kids-3d.png"
theme=args[1] if len(args)>1 else "animals"
title=args[2] if len(args)>2 else "Happy Friends"
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
try:
    scene.render.engine='BLENDER_EEVEE_NEXT'
except Exception:
    scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=1280; scene.render.resolution_y=720; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.filepath=out
scene.world.color=(0.22,0.35,0.55)
def mat(name,color,metal=0):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.metallic=metal; m.roughness=.35; return m
colors=[(1,.22,.28),(1,.75,.12),(.2,.75,.45),(.2,.5,1)]
# floor
bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-1.3)); bpy.context.object.name='Meadow'; bpy.context.object.data.materials.append(mat('MeadowGreen',(.18,.65,.35)))
# Four rounded 3D mascot friends
for i,x in enumerate([-3,-1,1,3]):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1, location=(x,0,0))
 body=bpy.context.object; body.name='Friendly mascot '+str(i+1); body.scale=(.82,.62,1.05); body.data.materials.append(mat('MascotColor'+str(i),colors[i]))
 for ex in [-.28,.28]:
  bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=12,radius=.11,location=(x+ex,-.55,.35))
  bpy.context.object.data.materials.append(mat('Eye',(.02,.03,.06)))
 bpy.ops.mesh.primitive_torus_add(major_radius=.25,minor_radius=.045,major_segments=24,minor_segments=8,location=(x,-.58,-.05),rotation=(math.pi/2,0,0))
 bpy.context.object.data.materials.append(mat('Smile',(.05,.04,.04)))
# floating colorful spheres
for i in range(12):
 a=i*math.tau/12; x=5*math.cos(a); z=1.8+1.4*math.sin(a)
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=12,radius=.18,location=(x,1,z))
 bpy.context.object.data.materials.append(mat('Decoration'+str(i),colors[i%4]))
# camera
bpy.ops.object.camera_add(location=(0,-15,5)); cam=bpy.context.object; cam.rotation_euler=(Vector((0,0,.3))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=45; scene.camera=cam
# lights
for loc,power,size in [((-5,-8,9),1800,7),((5,2,6),1100,5)]:
 bpy.ops.object.light_add(type='AREA',location=loc); light=bpy.context.object; light.data.energy=power; light.data.shape='DISK'; light.data.size=size; light.rotation_euler=(Vector((0,0,0))-light.location).to_track_quat('-Z','Y').to_euler()
scene.view_settings.view_transform='Standard'; scene.view_settings.look='Medium High Contrast'; scene.camera.data.dof.use_dof=False
bpy.ops.render.render(write_still=True)
