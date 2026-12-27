"""Thu vien dung chung de dung canh trong Blender (chay trong Blender 5.x).
Quy uoc toa do: Blender Z-up -> glTF Y-up: (x, y, z)_blender -> (x, z, -y)_godot.
Mat phang XY la mat dat, +Y la huong "truoc" cua nguoi choi.
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector, Euler

ROOT = "/home/loopoen/game-3d"
TEX = ROOT + "/Assets/Textures"
FONTS = ROOT + "/Assets/Fonts"
MODELS = ROOT + "/Assets/Models"
BLENDS = ROOT + "/tools/blend"
os.makedirs(MODELS, exist_ok=True)
os.makedirs(BLENDS, exist_ok=True)

_mats = {}
_fonts = {}
_imgs = {}


def srgb(r, g, b):
    def c(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (c(r), c(g), c(b))


def reset():
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in list(bpy.data.collections):
        bpy.data.collections.remove(coll)
    for blocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights, bpy.data.images):
        for b in list(blocks):
            try:
                blocks.remove(b)
            except Exception:
                pass
    _mats.clear()
    _imgs.clear()
    bpy.context.scene.unit_settings.system = 'METRIC'
    try:
        bpy.context.view_layer.update()
    except Exception:
        pass


def _img(path):
    if path in _imgs:
        return _imgs[path]
    im = bpy.data.images.load(path)
    _imgs[path] = im
    return im


def mat(name, color=(0.8, 0.8, 0.8), rough=0.85, metal=0.0, emit=None, emit_strength=1.0,
        tex=None, alpha=1.0, spec=0.3, nrm=None, nrm_strength=1.0, emit_tex=False, tex_alpha=False):
    key = name
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs["Base Color"].default_value = (*srgb(*color), 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    try:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    except Exception:
        pass
    if emit is not None:
        try:
            bsdf.inputs["Emission Color"].default_value = (*srgb(*emit), 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit_strength
        except Exception:
            pass
    tn = None
    if tex is not None:
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = _img(tex if os.path.isabs(tex) else os.path.join(TEX, tex))
        tn.location = (-320, 200)
        nt.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
        if emit is not None and emit_tex:
            try:
                nt.links.new(tn.outputs["Color"], bsdf.inputs["Emission Color"])
            except Exception:
                pass
        if tex_alpha:
            try:
                nt.links.new(tn.outputs["Alpha"], bsdf.inputs["Alpha"])
                if hasattr(m, "blend_method"):
                    m.blend_method = 'BLEND'
                if hasattr(m, "surface_render_method"):
                    m.surface_render_method = 'BLENDED'
            except Exception:
                pass
    if nrm is not None:
        ni = _img(nrm if os.path.isabs(nrm) else os.path.join(TEX, nrm))
        try:
            ni.colorspace_settings.name = 'Non-Color'
        except Exception:
            pass
        nn = nt.nodes.new("ShaderNodeTexImage")
        nn.image = ni
        nn.location = (-520, -220)
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.location = (-240, -220)
        nm.inputs["Strength"].default_value = nrm_strength
        nt.links.new(nn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if alpha < 1.0:
        try:
            bsdf.inputs["Alpha"].default_value = alpha
            if hasattr(m, "blend_method"):
                m.blend_method = 'BLEND'
            if hasattr(m, "surface_render_method"):
                m.surface_render_method = 'BLENDED'
        except Exception:
            pass
    _mats[key] = m
    return m


def _finish(obj, m=None, smooth=False, tile=None, bevel=0.0, flat=False):
    if m is not None:
        if isinstance(m, str):
            m = _mats[m]
        obj.data.materials.append(m)
    if tile is not None:
        box_uv(obj, tile)
    if smooth and not flat:
        for p in obj.data.polygons:
            p.use_smooth = True
    if bevel > 0:
        mod = obj.modifiers.new("bev", 'BEVEL')
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = 'ANGLE'
        mod.angle_limit = math.radians(45)
    return obj


def box_uv(obj, tile, offset=(0.0, 0.0)):
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    bm.faces.ensure_lookup_table()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co
            if ax == 2:
                u, v = c.x, c.y
            elif ax == 0:
                u, v = c.y, c.z
            else:
                u, v = c.x, c.z
            l[uv].uv = (u / tile + offset[0], v / tile + offset[1])
    bm.to_mesh(me)
    bm.free()


def box(name, size, loc=(0, 0, 0), m=None, rot=(0, 0, 0), tile=None, bevel=0.0, smooth=False):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = Euler([math.radians(a) for a in rot])
    return _finish(obj, m, smooth, tile, bevel)


def cyl(name, r, depth, loc=(0, 0, 0), m=None, rot=(0, 0, 0), verts=16, r2=None,
        smooth=True, cap=True, bevel=0.0, tile=None):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=verts,
                          radius1=r, radius2=(r if r2 is None else r2), depth=depth)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = Euler([math.radians(a) for a in rot])
    if smooth:
        # lam tron mat ben, giu phang nap
        for p in obj.data.polygons:
            if len(p.vertices) == 4:
                p.use_smooth = True
    return _finish(obj, m, False, tile, bevel)


def sphere(name, r, loc=(0, 0, 0), m=None, scale=(1, 1, 1), rot=(0, 0, 0), segs=16, rings=10, smooth=True):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    if tuple(scale) != (1, 1, 1):
        bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = Euler([math.radians(a) for a in rot])
    return _finish(obj, m, smooth)


def capsule(name, r, length, loc=(0, 0, 0), m=None, rot=(0, 0, 0), segs=12, rings=8, scale=(1, 1, 1)):
    """Khoi tru tron hai dau (truc Z)."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    half = max(0.0, length * 0.5 - r)
    for v in bm.verts:
        if v.co.z > 0.0001:
            v.co.z += half
        elif v.co.z < -0.0001:
            v.co.z -= half
    if tuple(scale) != (1, 1, 1):
        bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = Euler([math.radians(a) for a in rot])
    return _finish(obj, m, True)


def quad(name, w, h, loc=(0, 0, 0), rot=(0, 0, 0), m=None, uv_rect=(0, 0, 1, 1)):
    """Mat phang trong mat phang XY, phap tuyen +Z. uv_rect=(u0,v0,u1,v1)."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    u0, v0, u1, v1 = uv_rect
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    vs = [bm.verts.new((x, y, 0)) for x, y in pts]
    f = bm.faces.new(vs)
    for l, t in zip(f.loops, uvs):
        l[uv].uv = t
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = Euler([math.radians(a) for a in rot])
    if m is not None:
        if isinstance(m, str):
            m = _mats[m]
        obj.data.materials.append(m)
    return obj


def img_plane(name, w, h, loc, rot, tex_path, emit=0.0, rough=0.9, two_sided=False):
    """Mat phang gan anh; emit>0 de tu phat sang. rot=(rx,ry,rz) do."""
    key = "IMG_" + os.path.basename(tex_path) + ("_e%02d" % int(emit * 10))
    m = _mats.get(key)
    if m is None:
        m = mat(key, color=(1, 1, 1), rough=rough, tex=tex_path, emit=((1, 1, 1) if emit > 0 else None), emit_strength=emit)
        if emit > 0:
            # emission lay mau tu chinh texture: noi emission color voi texture
            nt = m.node_tree
            bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
            tn = next(n for n in nt.nodes if n.type == 'TEX_IMAGE')
            try:
                nt.links.new(tn.outputs["Color"], bsdf.inputs["Emission Color"])
            except Exception:
                pass
    return quad(name, w, h, loc, rot, m)


def _font(name):
    if name in _fonts:
        return _fonts[name]
    f = bpy.data.fonts.load(os.path.join(FONTS, name)) if os.path.exists(os.path.join(FONTS, name)) else None
    _fonts[name] = f
    return f


def _activate(obj):
    try:
        bpy.ops.object.select_all(action='DESELECT')
    except Exception:
        pass
    for o in bpy.context.scene.objects:
        try:
            o.select_set(False)
        except Exception:
            pass
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)


def text3d(name, body, size, loc, rot=(90, 0, 0), m=None, font="Lato-Bold.ttf", extrude=0.004,
           align='CENTER', valign='CENTER', spacing=1.0, bevel=0.0):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    cu.align_y = valign
    cu.space_character = spacing
    cu.resolution_u = 3
    f = _font(font)
    if f is not None:
        cu.font = f
    obj = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = Euler([math.radians(a) for a in rot])
    _activate(obj)
    try:
        bpy.ops.object.convert(target='MESH')
        obj = bpy.context.view_layer.objects.active
    except Exception as e:
        print("text convert fail", e)
    if m is not None:
        if isinstance(m, str):
            m = _mats[m]
        obj.data.materials.clear()
        obj.data.materials.append(m)
    if bevel > 0:
        mod = obj.modifiers.new("bev", 'BEVEL')
        mod.width = bevel
        mod.segments = 1
    return obj


def empty(name, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.15
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    e.rotation_euler = Euler([math.radians(a) for a in rot])
    return e


def set_origin(obj, loc):
    """Doi goc xoay cua vat the ve diem loc (toa do the gioi) ma khong doi hinh."""
    d = Vector(loc) - obj.location
    obj.data.transform(__import__("mathutils").Matrix.Translation(-d))
    obj.location = Vector(loc)


def parent(child, par):
    child.parent = par
    return child


def join(objs, name):
    objs = [o for o in objs if o is not None]
    if not objs:
        return None
    for o in bpy.context.scene.objects:
        try:
            o.select_set(False)
        except Exception:
            pass
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = name
    obj.data.name = name
    return obj


def apply_mods(obj):
    _activate(obj)
    for mod in list(obj.modifiers):
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
        except Exception as e:
            print("modifier apply fail", obj.name, mod.name, e)


def save_blend(name):
    path = os.path.join(BLENDS, name)
    bpy.ops.wm.save_as_mainfile(filepath=path, copy=True)
    print("BLEND SAVED", path)


def export_glb(name):
    path = os.path.join(MODELS, name)
    # apply modifiers cua tat ca cac vat the truoc khi xuat de giam rui ro
    kw = dict(filepath=path, export_format='GLB', use_selection=False, export_apply=True,
              export_yup=True, export_cameras=False, export_lights=False, export_extras=True,
              export_image_format='AUTO', export_animations=False)
    bpy.ops.export_scene.gltf(**kw)
    print("EXPORTED", path, os.path.getsize(path))
