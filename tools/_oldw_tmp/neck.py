import bpy, bmesh, sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/home/loopoen/Downloads/CH_OldWanderer.glb")
ob = bpy.data.objects["CHAR_Body"]
me = ob.data
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
seen=set(); head=[]
for v in bm.verts:
    if v.index in seen: continue
    stack=[v]; seen.add(v.index); comp=[]
    while stack:
        a=stack.pop(); comp.append(a)
        for e in a.link_edges:
            b=e.other_vert(a)
            if b.index not in seen: seen.add(b.index); stack.append(b)
    if min(a.co.z for a in comp) > 1.55 and len(comp) > 5000:
        mats=set(f.material_index for a in comp for f in a.link_faces)
        print('comp', len(comp), mats, 'zmin %.3f zmax %.3f' % (min(a.co.z for a in comp), max(a.co.z for a in comp)))
        if mats == {1}: head = comp
print("head comp", len(head), min(a.co.z for a in head), max(a.co.z for a in head))
for z0 in [1.57,1.60,1.62,1.64,1.66,1.68,1.70,1.72,1.74,1.76,1.78,1.80,1.82,1.84]:
    pts=[a.co for a in head if z0 <= a.co.z < z0+0.02]
    if pts:
        xs=[p.x for p in pts]; ys=[p.y for p in pts]
        print("z %.2f n=%5d x[%.3f,%.3f] cx=%.4f  y[%.3f,%.3f] cy=%.4f" % (z0,len(pts),min(xs),max(xs),sum(xs)/len(xs),min(ys),max(ys),sum(ys)/len(ys)))
# hair comp stats
hair = [a.co for a in bm.verts if a.co.z > 1.55]
