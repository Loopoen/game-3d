"""Render review cho old_man.blend (Cycles CPU, nen xam) - de so voi anh tham chieu.
Chay: /snap/bin/blender -b -P tools/blender/render_oldman.py -- <outdir>
"""
import bpy, sys, os, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
outdir = argv[0] if argv else "/tmp/omrev"
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath="/home/loopoen/game-3d/tools/blend/old_man.blend")
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = int(argv[1]) if len(argv) > 1 else 24
try:
    sc.cycles.use_denoising = True
except Exception:
    pass
sc.view_settings.view_transform = 'Standard'
sc.render.film_transparent = False
sc.render.image_settings.file_format = 'PNG'

# world + ground
w = bpy.data.worlds.new("W")
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.30, 0.32, 0.35, 1.0)
bg.inputs[1].default_value = 0.30
sc.world = w
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
gp = bpy.context.object
gm = bpy.data.materials.new("G")
gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.33, 0.33, 0.34, 1.0)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
gp.data.materials.append(gm)

def light(name, loc, energy, size=1.2, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = energy
    ld.size = size
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    d = Vector((0, 0.0, 1.0)) - Vector(loc)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(ob)

light("key", (1.6, 3.2, 2.7), 190, 1.4, (1.0, 0.97, 0.92))
light("fill", (-2.2, 2.6, 1.6), 70, 1.8, (0.9, 0.94, 1.0))
light("rim", (0.4, -2.6, 2.6), 150, 1.0)

cam_d = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam

def shot(name, pos, target, lens, res):
    cam_d.lens = lens
    cam.location = pos
    cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = os.path.join(outdir, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", sc.render.filepath)

views = argv[2].split(",") if len(argv) > 2 else ["front", "q34", "side", "back", "face", "faceq"]
if "front" in views:
    shot("front", (0.0, 4.1, 0.95), (0, 0, 0.88), 50, (440, 800))
if "q34" in views:
    shot("q34", (2.0, 3.5, 1.0), (0, 0, 0.88), 50, (440, 800))
if "side" in views:
    shot("side", (4.1, 0.05, 0.95), (0, 0, 0.88), 50, (440, 800))
if "back" in views:
    shot("back", (-0.8, -4.0, 1.0), (0, 0, 0.88), 50, (440, 800))
if "face" in views:
    shot("face", (0.10, 1.15, 1.56), (0, 0.04, 1.54), 75, (620, 620))
if "faceq" in views:
    shot("faceq", (0.62, 0.95, 1.58), (0, 0.04, 1.54), 75, (620, 620))
if "upper" in views:
    shot("upper", (0.5, 2.3, 1.35), (0, 0.0, 1.2), 60, (640, 720))
