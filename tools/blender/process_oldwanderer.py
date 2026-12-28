"""Chuyen model nhan vat CH_OldWanderer.glb (static, 18 node roi) thanh Assets/Models/old_man.glb
dung cho road.gd: root co con 'Body' va 'Head' (goc xoay o co), cao 1.75 m, nhin -Z (Godot).

Model nguon la mesh tinh, dau nam chung trong CHAR_Body -> tach lai theo loose part
(cac part co dinh nam tren z 1.55 thuoc ve dau: mat/co, toc, vai manh vai, long may...).
Anh mat EYE_* la vat the rieng -> gop vao Head.

Chay: /snap/bin/blender -b --factory-startup -P tools/blender/process_oldwanderer.py
Xuat: Assets/Models/old_man.glb , master: tools/blend/old_man_wanderer.blend
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix

sys.path.insert(0, "/home/loopoen/game-3d/tools/blender")
import bl_common as C

SRC = "/home/loopoen/Downloads/CH_OldWanderer.glb"
TARGET_H = 1.750                 # cung chieu cao voi model old_man cu (top toc 1.750)
HEAD_ZMIN = 1.55                 # nguong z (Blender, truoc khi scale) de phan loai part thuoc dau
HEAD_PIVOT = Vector((0.044, -0.020, 1.635))   # co (Blender, truoc khi scale)

C.reset()
bpy.ops.import_scene.gltf(filepath=SRC)

# mat long len phat sang luc lang (nhu den LED mo) - trong bong toi chi thay hai con mat
m_eye = bpy.data.materials.get("M_Eye")
if m_eye is not None and m_eye.node_tree is not None:
    bsdf = next(n for n in m_eye.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs["Emission Color"].default_value = (0.80, 0.92, 1.0, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 1.6
else:
    print("WARN: khong thay vat lieu M_Eye")

meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
# dua toa do anh mat (co translation) ve world va dat transform = identity
for o in meshes:
    if o.parent is not None:
        raise RuntimeError("unexpected parent " + o.name)
    o.data.transform(o.matrix_world)
    o.matrix_world = Matrix.Identity(4)
bpy.context.view_layer.update()

zmax = max(v.co.z for o in meshes for v in o.data.vertices)
S = TARGET_H / zmax
print("SRC zmax %.4f -> scale %.5f" % (zmax, S))

# ---------------------------------------------------------------- tach CHAR_Body thanh Body / Head
char = bpy.data.objects["CHAR_Body"]
me = char.data
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
seen = set()
head_idx = set()
ncomp = 0
for v in bm.verts:
    if v.index in seen:
        continue
    stack = [v]; seen.add(v.index); comp = []
    while stack:
        a = stack.pop(); comp.append(a)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b.index not in seen:
                seen.add(b.index); stack.append(b)
    ncomp += 1
    zmin = min(a.co.z for a in comp)
    zc_max = max(a.co.z for a in comp)
    mats = sorted(set(f.material_index for a in comp for f in a.link_faces))
    is_head = zmin > HEAD_ZMIN
    print("  comp %2d n=%6d mats=%s z[%.3f,%.3f] %s" % (ncomp - 1, len(comp), mats, zmin, zc_max, "HEAD" if is_head else "body"))
    if is_head:
        head_idx.update(a.index for a in comp)
bm.free()

for e in me.edges:
    e.select = False
for p in me.polygons:
    p.select = False
for v in me.vertices:
    v.select = v.index in head_idx
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active = char
char.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.separate(type='SELECTED')
bpy.ops.object.mode_set(mode='OBJECT')
parts = [o for o in bpy.context.selected_objects if o is not char]
assert len(parts) == 1, parts
head_part = parts[0]
head_part.name = "HeadPart"
head_part.data.name = "HeadPart"
char.name = "BodyPart"
char.data.name = "BodyPart"

# ---------------------------------------------------------------- gop
eye_objs = [o for o in meshes if o.name.startswith("EYE_")]
body_objs = [o for o in meshes if o not in eye_objs and o not in (char, head_part)]
head = C.join([head_part] + eye_objs, "Head")
body = C.join([char] + body_objs, "Body")

# ---------------------------------------------------------------- xoay 180 do (nhin +Y Blender = -Z Godot), scale, pivot co
M = Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Scale(S, 4)
for o in (body, head):
    o.data.transform(M)
PIV = M @ HEAD_PIVOT
C.set_origin(head, PIV)
TOP = M @ Vector((HEAD_PIVOT.x, HEAD_PIVOT.y, zmax))
C.empty("MARK_HeadPivot", tuple(PIV))
C.empty("MARK_HeadTop", tuple(TOP))

for o in (body, head):
    o.data.update()
    me = o.data
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
    print("PART %-5s loc=(%.4f,%.4f,%.4f) verts=%d tris=%d mats=%s local X[%.3f,%.3f] Y[%.3f,%.3f] Z[%.3f,%.3f]" % (
        o.name, o.location.x, o.location.y, o.location.z, len(me.vertices), tris, [m.name for m in me.materials],
        min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
print("PIVOT", tuple(round(x, 4) for x in PIV), "TOP", tuple(round(x, 4) for x in TOP))

C.save_blend("old_man_wanderer.blend")
C.export_glb("old_man.glb")
print("OLD WANDERER ok", [o.name for o in bpy.context.scene.objects])
