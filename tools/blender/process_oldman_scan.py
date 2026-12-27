"""Dua model quet 3D cua nguoi dung (assets/oldman/ref/oldman_scan.glb) vao du an:
 - bo den/empty cua file goc, gop dinh trung, xoay mat ve +Y (Godot -Z), scale cao 1.75 m, chan dat z=0
 - cat ngang co thanh 2 vat the 'Body' va 'Head' (goc xoay o truc co) de road.gd quay dau khi hu
 - vien mat cat duoc va bang texture cua vung ke ben
 - sua vat lieu (metallic 0), luu tools/blend/old_man.blend, xuat Assets/Models/old_man.glb
Chay: /snap/bin/blender -b -P tools/blender/process_oldman_scan.py
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree

sys.path.insert(0, "/home/loopoen/game-3d/tools/blender")
import bl_common as C

SRC = "/home/loopoen/game-3d/assets/oldman/ref/oldman_scan.glb"
HEIGHT = 1.75
# vi tri mat cat (do tu anh render co thuoc: mep tren co ao ~1.405 m, cam ~1.415 m; cat o 1.412)
CUT_FRAC = 1.412 / 1.75

C.reset()
bpy.ops.import_scene.gltf(filepath=SRC)
ob = None
for o in list(bpy.data.objects):
    if o.type == 'MESH' and ob is None:
        ob = o
    else:
        bpy.data.objects.remove(o, do_unlink=True)
# giu nguyen bien dang the gioi roi bo cha
mw = ob.matrix_world.copy()
ob.parent = None
ob.matrix_world = mw
me = ob.data
me.transform(ob.matrix_world)
ob.matrix_world = Matrix.Identity(4)

bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
zs = [v.co.z for v in bm.verts]
zmin, zmax = min(zs), max(zs)
h0 = zmax - zmin
S = HEIGHT / h0
RZ = Matrix.Rotation(math.pi, 4, 'Z')           # quay 180 do: mat huong +Y (Blender) = -Z (Godot)
# tam than: trung binh dinh trong khoang hong->nguc de dat truc dung giua
first = True
for v in bm.verts:
    p = Vector((v.co.x * S, v.co.y * S, (v.co.z - zmin) * S))
    p = RZ @ p
    v.co = p
body_v = [v.co for v in bm.verts if 0.70 < v.co.z < 1.10]
cx = sum(p.x for p in body_v) / len(body_v)
cy = sum(p.y for p in body_v) / len(body_v)
bmesh.ops.translate(bm, vec=Vector((-cx, -cy, 0.0)), verts=bm.verts)
print("SCALE %.4f  height0 %.4f  centre(%.3f, %.3f)" % (S, h0, cx, cy))

zcut = CUT_FRAC * HEIGHT
# mat cat: bao nhieu vong, tam
bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()
uvl = bm.loops.layers.uv.verify()
res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5,
                             plane_co=(0, 0, zcut), plane_no=(0, 0, 1), clear_inner=False, clear_outer=False)
cut_verts = [g for g in res['geom_cut'] if isinstance(g, bmesh.types.BMVert)]
# vong cung: giu vong lon nhat (co) lam truc quay
adj = {}
for g in res['geom_cut']:
    if isinstance(g, bmesh.types.BMEdge):
        a, b = g.verts
        adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
seen = set(); loops = []
for v in adj:
    if v in seen: continue
    st = [v]; comp = []; seen.add(v)
    while st:
        a = st.pop(); comp.append(a)
        for b in adj[a]:
            if b not in seen:
                seen.add(b); st.append(b)
    loops.append(comp)
loops.sort(key=len, reverse=True)
print("CUT z=%.4f verts=%d loops=%s" % (zcut, len(cut_verts), [len(l) for l in loops]))
neck = loops[0]
PIV = (sum(v.co.x for v in neck) / len(neck), sum(v.co.y for v in neck) / len(neck), zcut)
print("NECK PIVOT %.4f %.4f %.4f  rad %.4f" % (PIV[0], PIV[1], PIV[2], max(math.hypot(v.co.x - PIV[0], v.co.y - PIV[1]) for v in neck)))

def make_part(name, keep_above):
    b2 = bm.copy()
    l2 = b2.loops.layers.uv.verify()
    dv = [v for v in b2.verts if (v.co.z < zcut - 1e-4 if keep_above else v.co.z > zcut + 1e-4)]
    bmesh.ops.delete(b2, geom=dv, context='VERTS')
    b2.verts.ensure_lookup_table(); b2.edges.ensure_lookup_table(); b2.faces.ensure_lookup_table()
    bedges = [e for e in b2.edges if e.is_boundary]
    old_faces = set(f.index for f in b2.faces)
    rf = bmesh.ops.holes_fill(b2, edges=bedges, sides=0)
    new_faces = rf.get('faces', [])
    # KD cay dinh co UV de to mau nap cat
    kd = KDTree(len(b2.verts)); uvd = {}
    for v in b2.verts:
        kd.insert(v.co, v.index)
    kd.balance()
    for v in b2.verts:
        for lp in v.link_loops:
            uvd[v.index] = lp[l2].uv.copy(); break
    filled = 0
    for f in new_faces:
        for lp in f.loops:
            co, idx, dist = kd.find(lp.vert.co)
            if idx in uvd:
                lp[l2].uv = uvd[idx]
        filled += 1
    print("PART %s verts=%d faces=%d boundary_left=%d cap_faces=%d" % (name, len(b2.verts), len(b2.faces), sum(1 for e in b2.edges if e.is_boundary), filled))
    m2 = bpy.data.meshes.new(name)
    b2.to_mesh(m2); b2.free()
    for m in me.materials: m2.materials.append(m)
    for p in m2.polygons: p.use_smooth = True
    o2 = bpy.data.objects.new(name, m2)
    bpy.context.scene.collection.objects.link(o2)
    return o2

head_o = make_part("Head", True)
body_o = make_part("Body", False)
bm.free()
bpy.data.objects.remove(ob, do_unlink=True)
C.set_origin(head_o, PIV)
C.empty("MARK_HeadPivot", PIV)
C.empty("MARK_HeadTop", (0.0, PIV[1], HEIGHT + 0.005))

# vat lieu: bo metallic 1 cua file goc
for m in bpy.data.materials:
    if not m.use_nodes: continue
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            print("MAT", m.name, "metal", n.inputs["Metallic"].default_value, "rough", n.inputs["Roughness"].default_value)
            n.inputs["Metallic"].default_value = 0.0
            n.inputs["Roughness"].default_value = 0.88
            for l in list(m.node_tree.links):
                if l.to_socket == n.inputs["Metallic"]:
                    m.node_tree.links.remove(l)
        if n.type == 'TEX_IMAGE' and n.image:
            print("TEX", n.image.name, n.image.size[:], n.image.colorspace_settings.name)

for o in bpy.data.objects:
    if o.type == 'MESH':
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        print("BBOX", o.name, [(round(min(p[k] for p in bb), 3), round(max(p[k] for p in bb), 3)) for k in range(3)])
C.save_blend("old_man.blend")
C.export_glb("old_man.glb")
