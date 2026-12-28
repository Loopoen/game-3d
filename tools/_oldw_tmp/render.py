import bpy, sys, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--")+1:]
path, outprefix = argv[0], argv[1]
split = len(argv) > 2 and argv[2] == "split"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
if split:
    import bmesh
    body = bpy.data.objects.get("CHAR_Body")
    if body:
        me = body.data
        bm = bmesh.new(); bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        seen=set(); is_head=set()
        for v in bm.verts:
            if v.index in seen: continue
            stack=[v]; seen.add(v.index); comp=[]
            while stack:
                a=stack.pop(); comp.append(a.index)
                for e in a.link_edges:
                    b=e.other_vert(a)
                    if b.index not in seen:
                        seen.add(b.index); stack.append(b)
            zmin = min(v.co.z for v in [bm.verts[i] for i in comp])
            if zmin > 1.55: is_head.update(comp)
        bm.free()
        for i in is_head:
            me.vertices[i].co.x += 0.6
    for o in objs:
        if o.name != "CHAR_Body":
            for v in o.data.vertices: v.co.x += 0.6
# ground
bpy.ops.mesh.primitive_plane_add(size=6, location=(0,0,-0.002))
bpy.context.object.data.materials.append(bpy.data.materials.new("g"))
w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.35,0.4,0.5,1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", 'SUN')); bpy.context.scene.collection.objects.link(sun)
sun.data.energy = 3.0; sun.rotation_euler = (math.radians(55), 0, math.radians(-35))
scene = bpy.context.scene
scene.render.engine = 'CYCLES'; scene.cycles.samples = 12; scene.cycles.use_denoising = False
scene.render.resolution_x = 520; scene.render.resolution_y = 640
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.scene.collection.objects.link(cam)
cam.data.lens = 50
scene.camera = cam
def shot(name, loc, target):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = f"{outprefix}_{name}.png"
    bpy.ops.render.render(write_still=True)
# model faces -Y in blender (from glTF import)
shot("front", (0.9, -3.6, 1.3), (0, 0, 1.0))
shot("side", (3.6, 0, 1.3), (0, 0, 1.0))
shot("face", (0.25, -1.0, 1.85), (0.045, 0, 1.78))
