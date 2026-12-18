# Genuine animated 3D preschool scene renderer.
# Usage: blender -b --python blender_scene.py -- output.mp4 THEME TITLE WIDTH HEIGHT FPS SECONDS
import bpy, sys, math
from mathutils import Vector

args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
if len(args)<7:
    raise SystemExit("Expected: output.mp4 theme title width height fps seconds")
out,theme,title=args[0],args[1],args[2]
width,height,fps,seconds=map(int,args[3:7])
if width<320 or height<320 or fps<10 or seconds<1:
    raise SystemExit("Invalid render dimensions, frame rate, or duration")

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
# EEVEE Next was introduced in Blender 4.2; Ubuntu 24.04 ships Blender 4.0.2.
scene.render.engine = "BLENDER_EEVEE_NEXT" if bpy.app.version >= (4, 2, 0) else "BLENDER_EEVEE"

try:
    scene.eevee.taa_render_samples=16
except Exception:
    pass
scene.render.resolution_x=width
scene.render.resolution_y=height
scene.render.resolution_percentage=100
scene.render.fps=fps
scene.frame_start=1
scene.frame_end=seconds*fps
scene.render.image_settings.color_mode="RGB"
scene.render.image_settings.file_format="PNG"
scene.render.filepath=out
scene.render.image_settings.color_mode="RGB"
scene.render.film_transparent=False
scene.world.color=(0.12,0.20,0.34)
scene.view_settings.view_transform="Standard"
scene.view_settings.look="Medium High Contrast"
scene.render.image_settings.file_format="FFMPEG"
scene.render.ffmpeg.format="MPEG4"
scene.render.ffmpeg.codec="H264"
scene.render.ffmpeg.constant_rate_factor="MEDIUM"
scene.render.ffmpeg.ffmpeg_preset="GOOD"
# Blender appends the container extension when use_file_extension is enabled.
# Strip an existing .mp4 suffix to avoid producing scene.mp4.mp4.
scene.render.filepath=out[:-4] if out.lower().endswith(".mp4") else out
scene.render.use_file_extension=True

def material(name,color,roughness=.42):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Roughness"].default_value=roughness
    return m

def uv(name,loc,scale,mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=loc)
    o=bpy.context.object
    o.name=name
    o.scale=scale
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o

def parent_keep(obj,parent):
    obj.parent=parent
    obj.matrix_parent_inverse=parent.matrix_world.inverted()

def look_at(obj,point):
    obj.rotation_euler=(Vector(point)-obj.location).to_track_quat("-Z","Y").to_euler()

# Soft pastel studio and a floor that grounds the characters in the scene.
floor_mat=material("Pastel mint floor",(0.28,.68,.48))
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.15))
bpy.context.object.name="Stage floor"
bpy.context.object.data.materials.append(floor_mat)

palette=[(1,.28,.34),(1,.72,.16),(.20,.70,.52),(.22,.48,.95)]
names=["Coral","Sunny","Mint","Blue"]
if height>width:
    positions=[(-.85,0,.85),(.85,0,2.65),(-.85,0,4.45),(.85,0,6.25)]
    camera_loc=(0,-23,3.65)
    target=(0,0,3.65)
    body_scale=(.68,.55,.78)
else:
    positions=[(-4.5,0,.95),(-1.5,0,.95),(1.5,0,.95),(4.5,0,.95)]
    camera_loc=(0,-19,4.9)
    target=(0,0,1.2)
    body_scale=(.78,.62,.92)

characters=[]
for i,(x,y,z) in enumerate(positions):
    body_mat=material(names[i]+" glossy pastel",palette[i])
    body=uv(names[i]+" character body",(x,y,z),body_scale,body_mat)
    # Tiny ears make each mascot read as a little creature, not a floating ball.
    for side in (-1,1):
        ear=uv(names[i]+" ear",(x+side*body_scale[0]*.62,y,z+body_scale[2]*.72),
               (body_scale[0]*.28,body_scale[1]*.25,body_scale[2]*.42),body_mat)
        parent_keep(ear,body)
    eye_mat=material("Deep cocoa eyes",(.035,.045,.075))
    for side in (-1,1):
        eye=uv(names[i]+" eye",(x+side*body_scale[0]*.30,y-body_scale[1]*.91,z+body_scale[2]*.18),
               (.075,.055,.095),eye_mat)
        parent_keep(eye,body)
    mouth=uv(names[i]+" smile",(x,y-body_scale[1]*.99,z-body_scale[2]*.20),
             (.16,.045,.055),eye_mat)
    parent_keep(mouth,body)
    # Pivoted arms wave independently while the body bounces.
    pivots=[]
    for side in (-1,1):
        pivot=bpy.data.objects.new(names[i]+" arm pivot",None)
        scene.collection.objects.link(pivot)
        pivot.location=(x+side*body_scale[0]*.82,y,z)
        pivot.parent=body
        pivot.matrix_parent_inverse=body.matrix_world.inverted()
        arm=uv(names[i]+" waving arm",(pivot.location.x+side*.24,y,z-.12),
               (.20,.16,.38),body_mat)
        parent_keep(arm,pivot)
        pivots.append((pivot,side))
    # Animate a repeating bounce and a gentle side-to-side sway.
    frame=1
    beat=[(0,0),(.30,.07),(0,0),(.30,-.07),(0,0)]
    while frame<=scene.frame_end:
        for j,(dz,rz) in enumerate(beat):
            f=frame+j*max(1,fps//2)
            if f>scene.frame_end: break
            body.location=(x,y,z+dz)
            body.rotation_euler[1]=rz
            body.keyframe_insert(data_path="location",frame=f)
            body.keyframe_insert(data_path="rotation_euler",frame=f)
            for pivot,side in pivots:
                pivot.rotation_euler[1]=side*(.25 if j%2 else -.25)
                pivot.keyframe_insert(data_path="rotation_euler",frame=f)
        frame+=len(beat)*max(1,fps//2)
    characters.append(body)

# Floating 3D stars move through the scene on animated paths.
star_mat=material("Warm yellow stars",(1,.83,.22))
for i in range(9):
    if height>width:
        x=((i%3)-1)*1.25
        z=.4+(i//3)*2.8
    else:
        x=-5.2+(i%5)*2.6
        z=2.5+(i%3)*1.0
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.18,location=(x,1.2,z))
    star=bpy.context.object
    star.name="Floating sparkle "+str(i+1)
    star.data.materials.append(star_mat)
    for frame in range(1,scene.frame_end+1,max(1,fps)):
        phase=frame/fps+i*.7
        star.location.z=z+.28*math.sin(phase)
        star.location.x=x+.20*math.sin(phase*.7)
        star.rotation_euler.z=phase
        star.keyframe_insert(data_path="location",frame=frame)
        star.keyframe_insert(data_path="rotation_euler",frame=frame)

# Camera and soft studio lights.
bpy.ops.object.camera_add(location=camera_loc)
camera=bpy.context.object
look_at(camera,target)
camera.data.lens=48
scene.camera=camera
for loc,power,size in [((-7,-10,12),1900,8),((7,2,8),1200,7)]:
    bpy.ops.object.light_add(type="AREA",location=loc)
    light=bpy.context.object
    light.data.energy=power
    light.data.shape="DISK"
    light.data.size=size
    look_at(light,(0,0,2.5))

# Blender's default keyframe interpolation is smooth Bezier.
# Render the complete frame range as an H.264 MP4, never a still.
scene.frame_set(1)
bpy.ops.render.render(animation=True)
