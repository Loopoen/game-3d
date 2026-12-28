import bpy, sys, math
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index("--")+1:]
outprefix = argv[0]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/home/loopoen/game-3d/Assets/Models/old_man.glb")
head = bpy.data.objects["Head"]
bpy.ops.mesh.primitive_plane_add(size=6, location=(0,0,-0.002))
w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.3,0.35,0.45,1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", 'SUN')); bpy.context.scene.collection.objects.link(sun)
sun.data.energy = 3.0; sun.rotation_euler = (math.radians(55), 0, math.radians(35))
scene = bpy.context.scene
scene.render.engine = 'CYCLES'; scene.cycles.samples = 12; scene.cycles.use_denoising = False
scene.render.resolution_x = 520; scene.render.resolution_y = 640
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.scene.collection.objects.link(cam)
cam.data.lens = 50; scene.camera = cam
def shot(name, loc, target):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = f"{outprefix}_{name}.png"
    bpy.ops.render.render(write_still=True)
# model nhin +Y sau khi xoay (godot -Z): camera dat o +Y de nhin mat
shot("front", (-0.9, 3.4, 1.3), (0, 0, 0.95))
shot("back", (0.0, -3.4, 1.3), (0, 0, 0.95))
head.rotation_mode = 'XYZ'
head.rotation_euler = (0, 0, math.radians(70))
shot("yaw70", (-0.9, 3.4, 1.3), (0, 0, 0.95))
head.rotation_euler = (0.14, 3.40, 0.24)
shot("scare", (-0.5, 2.2, 1.5), (0, 0, 1.15))
