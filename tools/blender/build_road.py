"""CANH 2 - DUONG QUE BAN DEM (00:15). Duong be tong ~380m uon nhe, ruong lua, bui cay, cay, cot dien, nha xa.
Xuat Assets/Models/road.glb. Duong tam thuc: x_c(y) = 9*sin(y/65)."""
import bpy, bmesh, math, random, sys
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, "/home/loopoen/game-3d/tools/blender")
import bl_common as C
M = C.mat
C.reset()

ROAD_A = 9.0
ROAD_K = 65.0
HALF_W = 1.7
Y0, Y1 = -40.0, 420.0


def cx(y):
    return ROAD_A * math.sin(y / ROAD_K)


def cdxy(y):
    return ROAD_A / ROAD_K * math.cos(y / ROAD_K)


def M_n(name, color, rough=0.9, **kw):
    if name in C._mats:
        return name
    M(name, color, rough=rough, **kw)
    return name

m_road = M_n("rd_road", (1, 1, 1), rough=0.6, tex="tex_road.png")
m_ground = M_n("rd_ground", (1, 1, 1), rough=0.95, tex="tex_grass_field.png")
m_bund = M_n("rd_bund", (0.2, 0.17, 0.12), rough=0.95)
m_tuft_a = M_n("rd_tuft_a", (0.16, 0.28, 0.1), rough=0.9)
m_tuft_b = M_n("rd_tuft_b", (0.22, 0.33, 0.12), rough=0.9)
m_bush_a = M_n("rd_bush_a", (0.08, 0.15, 0.07), rough=0.95)
m_bush_b = M_n("rd_bush_b", (0.11, 0.19, 0.08), rough=0.95)
m_trunk = M_n("rd_trunk", (0.16, 0.11, 0.08), rough=0.9)
m_leaf_a = M_n("rd_leaf_a", (0.06, 0.13, 0.06), rough=0.95)
m_leaf_b = M_n("rd_leaf_b", (0.09, 0.17, 0.07), rough=0.95)
m_pole = M_n("rd_pole", (0.42, 0.42, 0.4), rough=0.9)
m_wire = M_n("rd_wire", (0.03, 0.03, 0.035), rough=0.6)
m_hwall = M_n("rd_hwall", (0.45, 0.4, 0.32), rough=0.95)
m_hroof = M_n("rd_hroof", (0.24, 0.11, 0.09), rough=0.85)
m_hwin = M_n("rd_hwin", (1.0, 0.8, 0.45), emit=(1.0, 0.75, 0.4), emit_strength=2.2)
m_tree_dark = M_n("rd_leaf_dark", (0.04, 0.08, 0.05), rough=0.95)


class Builder:
    def __init__(self, name, mat_names):
        self.name = name
        self.mat_names = list(mat_names)
        self.bm = bmesh.new()

    def mi(self, mname):
        if mname not in self.mat_names:
            self.mat_names.append(mname)
        return self.mat_names.index(mname)

    def _tag(self, res, mname):
        idx = self.mi(mname)
        for v in res["verts"]:
            for f in v.link_faces:
                f.material_index = idx

    def cube(self, size, loc, mname, rot=(0, 0, 0)):
        mat = Matrix.Translation(Vector(loc)) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal(Vector((size[0], size[1], size[2], 1.0)))
        self._tag(bmesh.ops.create_cube(self.bm, size=1.0, matrix=mat), mname)

    def cone(self, r1, r2, depth, loc, mname, rot=(0, 0, 0), segs=8):
        mat = Matrix.Translation(Vector(loc)) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth, matrix=mat)
        self._tag(res, mname)

    def ball(self, r, loc, mname, scale=(1, 1, 1), rot=(0, 0, 0), segs=10, rings=6):
        mat = Matrix.Translation(Vector(loc)) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal(Vector((scale[0] * r, scale[1] * r, scale[2] * r, 1.0)))
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=1.0, matrix=mat)
        self._tag(res, mname)

    def finish(self, smooth=False):
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        for mn in self.mat_names:
            obj.data.materials.append(C._mats[mn])
        if smooth:
            for p in mesh.polygons:
                p.use_smooth = True
        return obj


# ---------------- mat duong (ribbon co UV) ----------------
bm = bmesh.new()
uv = bm.loops.layers.uv.verify()
y = Y0
step = 4.0
prev_l = prev_r = None
prev_uv = None
while y <= Y1 + 0.01:
    dx = cdxy(y)
    L = math.hypot(dx, 1.0)
    nx, ny = -1.0 / L, dx / L          # phap tuyen sang trai
    c = Vector((cx(y), y, 0.04))
    vl = bm.verts.new(c + Vector((nx, ny, 0)) * HALF_W)
    vr = bm.verts.new(c - Vector((nx, ny, 0)) * HALF_W)
    vv = y / 3.4
    if prev_l is not None:
        f = bm.faces.new([prev_l, prev_r, vr, vl])
        uvs = [(0.0, prev_uv), (1.0, prev_uv), (1.0, vv), (0.0, vv)]
        for l, t in zip(f.loops, uvs):
            l[uv].uv = t
    prev_l, prev_r, prev_uv = vl, vr, vv
    y += step
mesh = bpy.data.meshes.new("Road")
bm.to_mesh(mesh)
bm.free()
road = bpy.data.objects.new("Road", mesh)
bpy.context.scene.collection.objects.link(road)
road.data.materials.append(C._mats[m_road])
for p in road.data.polygons:
    p.use_smooth = True

# ---------------- mat dat (ruong) ----------------
bm = bmesh.new()
uv = bm.loops.layers.uv.verify()
gx0, gx1, gy0, gy1 = -75.0, 75.0, Y0 - 20.0, Y1 + 20.0
v = [bm.verts.new((gx0, gy0, 0.0)), bm.verts.new((gx1, gy0, 0.0)), bm.verts.new((gx1, gy1, 0.0)), bm.verts.new((gx0, gy1, 0.0))]
f = bm.faces.new(v)
for l, (px, py) in zip(f.loops, [(gx0, gy0), (gx1, gy0), (gx1, gy1), (gx0, gy1)]):
    l[uv].uv = (px / 3.2, py / 3.2)
mesh = bpy.data.meshes.new("Ground")
bm.to_mesh(mesh)
bm.free()
ground = bpy.data.objects.new("Ground", mesh)
bpy.context.scene.collection.objects.link(ground)
ground.data.materials.append(C._mats[m_ground])

rng = random.Random(2026)

# ---------------- bo ruong + hang lua ----------------
B = Builder("Fields", [m_bund, m_tuft_a, m_tuft_b])
# bo ruong chay doc theo duong (cac khoang cach khac nhau hai ben)
for side in (-1, 1):
    for off in (7.5, 15.0, 24.0, 35.0):
        y = Y0
        while y < Y1:
            y2 = y + 8.0
            ym = (y + y2) * 0.5
            dxm = cdxy(ym)
            ang = -math.degrees(math.atan(dxm))
            px = cx(ym) + side * (off + 0.0)
            B.cube((0.45, 8.4, 0.2), (px, ym, 0.02), m_bund, rot=(0, 0, ang))
            y = y2
# hang lua (cac bui nho) gan duong
for i in range(520):
    y = rng.uniform(Y0, Y1)
    side = rng.choice([-1, 1])
    off = rng.uniform(2.3, 12.0) if rng.random() < 0.7 else rng.uniform(12.0, 30.0)
    x = cx(y) + side * off
    r = rng.uniform(0.1, 0.2)
    B.cone(r, 0.02, rng.uniform(0.3, 0.55), (x, y, 0.2), m_tuft_a if rng.random() < 0.5 else m_tuft_b,
           rot=(rng.uniform(-12, 12), rng.uniform(-12, 12), rng.uniform(0, 360)), segs=5)
B.finish()

# ---------------- bui cay ----------------
B = Builder("Bushes", [m_bush_a, m_bush_b])
for i in range(150):
    y = rng.uniform(Y0, Y1)
    side = rng.choice([-1, 1])
    off = rng.uniform(2.6, 5.8)
    x = cx(y) + side * off
    r = rng.uniform(0.45, 1.05)
    B.ball(r, (x, y, r * 0.45), m_bush_a if rng.random() < 0.5 else m_bush_b,
           scale=(1.0, rng.uniform(0.9, 1.6), 0.72), segs=9, rings=5)
    if rng.random() < 0.5:
        B.ball(r * 0.6, (x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.5, 0.5), r * 0.5), m_bush_b, scale=(1.0, 1.2, 0.75), segs=8, rings=5)
B.finish(smooth=True)

# ---------------- cay coi ----------------
B = Builder("Trees", [m_trunk, m_leaf_a, m_leaf_b, m_tree_dark])
for i in range(46):
    y = Y0 + i * (Y1 - Y0) / 46.0 + rng.uniform(-4, 4)
    side = rng.choice([-1, 1])
    off = rng.uniform(4.5, 16.0)
    x = cx(y) + side * off
    h = rng.uniform(2.6, 4.6)
    B.cone(0.17, 0.1, h, (x, y, h * 0.5), m_trunk, rot=(rng.uniform(-4, 4), rng.uniform(-4, 4), 0), segs=7)
    for k in range(3):
        r = rng.uniform(1.1, 2.0)
        B.ball(r, (x + rng.uniform(-0.9, 0.9), y + rng.uniform(-0.9, 0.9), h + rng.uniform(-0.3, 0.9)), rng.choice([m_leaf_a, m_leaf_b, m_tree_dark]),
               scale=(1.15, 1.15, rng.uniform(0.7, 0.9)), segs=9, rings=5)
B.finish(smooth=True)

# ---------------- cot dien + day ----------------
B = Builder("Poles", [m_pole, m_wire])
pole_pts = []
for i in range(11):
    y = -14.0 + i * 40.0
    x = cx(y) + 4.6
    B.cone(0.12, 0.09, 7.2, (x, y, 3.6), m_pole, segs=8)
    B.cube((1.7, 0.09, 0.09), (x, y, 6.7), m_pole)
    B.cube((1.2, 0.08, 0.08), (x, y, 6.3), m_pole)
    for sx in (-0.75, -0.3, 0.3, 0.75):
        B.cone(0.045, 0.05, 0.13, (x + sx, y, 6.81), m_pole, segs=6)
    pole_pts.append((x, y))
for i in range(len(pole_pts) - 1):
    x1, y1 = pole_pts[i]
    x2, y2 = pole_pts[i + 1]
    for sx in (-0.75, 0.75):
        mx = (x1 + x2) * 0.5 + sx
        my = (y1 + y2) * 0.5
        ang = -math.degrees(math.atan2(x2 - x1, y2 - y1))
        B.cube((0.025, math.hypot(x2 - x1, y2 - y1), 0.025), (mx, my, 6.86), m_wire, rot=(0, 0, ang))
B.finish()

# ---------------- nha xa ----------------
B = Builder("Houses", [m_hwall, m_hroof, m_hwin])
house_y = [34, 62, 96, 128, 176, 214, 248, 292, 330, 372]
for hy in house_y:
    side = rng.choice([-1, 1])
    off = rng.uniform(16, 40)
    x = cx(hy) + side * (off + 7.0)
    w = rng.uniform(5.0, 8.0)
    d = rng.uniform(4.2, 6.0)
    h = rng.uniform(2.6, 3.3)
    B.cube((w, d, h), (x, hy, h * 0.5), m_hwall)
    B.cone(w * 0.78, 0.08, 1.9, (x, hy, h + 0.92), m_hroof, rot=(0, 0, 45), segs=4)
    # cua so sang den huong ra duong
    wx = x - side * (w * 0.5 + 0.02)
    B.cube((0.05, 0.75, 0.65), (wx, hy + rng.uniform(-0.8, 0.8), 1.6), m_hwin)
    if rng.random() < 0.6:
        B.cube((0.05, 0.6, 0.55), (wx, hy + rng.uniform(-1.6, 1.6), 1.55), m_hwin)
B.finish()

# ---------------- marker ----------------
C.empty("MARK_RideStart", (cx(-12.0), -12.0, 0.0))
C.empty("MARK_RideEnd", (cx(345.0), 345.0, 0.0))
C.empty("MARK_OldMan", (cx(150.0) + 2.9, 150.0, 0.0))

# ---------------- den xem truoc ----------------
def light(name, ltype, loc, energy, color, rot=(0, 0, 0), size=0.3, spot=60):
    ld = bpy.data.lights.new(name, ltype)
    ld.energy = energy
    ld.color = color
    if ltype == 'AREA':
        ld.size = size
    if ltype == 'SPOT':
        ld.spot_size = math.radians(spot)
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = [math.radians(a) for a in rot]
    return ob
light("P_Head", 'SPOT', (cx(10), 10.0, 1.0), 900, (1.0, 0.9, 0.7), rot=(84, 0, -8), spot=50)
cam = bpy.data.cameras.new("P_Cam"); cam.lens = 22
co = bpy.data.objects.new("P_Cam", cam)
bpy.context.scene.collection.objects.link(co)
co.location = (cx(10.0) - 0.3, 10.0 - 0.6, 1.4)
d = Vector((cx(40.0), 40.0, 0.8)) - Vector(co.location)
co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
bpy.context.scene.camera = co

C.save_blend("road.blend")
C.export_glb("road.glb")
print("ROAD ok")
