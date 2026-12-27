"""Ong gia quang khan (theo anh tham chieu assets/oldman/ref/oldman_ref.png) - dung Canh 2 (duong que).
Huong nhin +Y (Blender) = -Z (Godot). Dau la vat the rieng 'Head' voi goc xoay o co.
Chay: /snap/bin/blender -b -P tools/blender/build_oldman.py
Xuat: Assets/Models/old_man.glb , luu master: tools/blend/old_man.blend
Texture: python3 tools/make_oldman_textures.py (om_*.png trong Assets/Textures)
"""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Matrix, Euler

sys.path.insert(0, "/home/loopoen/game-3d/tools/blender")
import bl_common as C

C.reset()
rng = random.Random(11)
X = Vector((1.0, 0.0, 0.0))
Y = Vector((0.0, 1.0, 0.0))
Z = Vector((0.0, 0.0, 1.0))
R = math.radians

# ---------------------------------------------------------------- vat lieu
m_skin = C.mat("om_skin", (1, 1, 1), rough=0.84, tex="om_skin.png")
m_skin_dk = C.mat("om_skin_dark", (0.47, 0.37, 0.30), rough=0.9)
m_lip = C.mat("om_lip", (0.41, 0.30, 0.255), rough=0.74)
m_eyeball = C.mat("om_eyeball", (0.60, 0.555, 0.47), rough=0.34)
m_iris = C.mat("om_iris", (0.10, 0.07, 0.05), rough=0.3)
m_socket = C.mat("om_socket", (0.15, 0.095, 0.075), rough=0.8)
m_mouth = C.mat("om_mouth", (0.085, 0.035, 0.032), rough=0.6)
m_teeth = C.mat("om_teeth", (0.58, 0.50, 0.36), rough=0.42)
m_jacket = C.mat("om_jacket", (1, 1, 1), rough=0.95, tex="om_jacket.png")
m_jacket_dk = C.mat("om_jacket_dark", (0.24, 0.21, 0.15), rough=0.95)
m_button = C.mat("om_button", (0.30, 0.27, 0.21), rough=0.5)
m_pants = C.mat("om_pants", (1, 1, 1), rough=0.95, tex="om_pants.png")
m_patch = C.mat("om_patch", (1, 1, 1), rough=0.95, tex="om_patch.png")
m_band = C.mat("om_band", (1, 1, 1), rough=0.92, tex="om_band.png")
m_hair = C.mat("om_hair", (1, 1, 1), rough=0.86, tex="om_hair.png")
m_cane = C.mat("om_cane", (1, 1, 1), rough=0.5, tex="om_cane.png")


# ---------------------------------------------------------------- ham dung luoi
def new_obj(name, verts, faces, uvs, mat, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    uvl = me.uv_layers.new(name="UVMap")
    for i, uv in enumerate(uvs):
        uvl.data[i].uv = uv
    me.update()
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def loft(name, mat, rings, segs=32, u_rep=1.0, v_tile=0.45, closed=True, caps=(True, True), smooth=True):
    """rings: list of list-of-Vector (moi vong cung segs diem). closed: vong kin theo chieu ngang."""
    verts = []
    faces = []
    uvs = []
    nr = len(rings)
    cols = segs if closed else segs - 1
    cen = [sum((p for p in rg), Vector()) / len(rg) for rg in rings]
    dist = [0.0]
    for i in range(1, nr):
        dist.append(dist[-1] + (cen[i] - cen[i - 1]).length)
    for rg in rings:
        verts.extend(rg)
    for r in range(nr - 1):
        for i in range(cols):
            i2 = (i + 1) % segs
            a = r * segs + i
            b = r * segs + i2
            c2 = (r + 1) * segs + i2
            d = (r + 1) * segs + i
            faces.append((a, b, c2, d))
            u0 = i / cols * u_rep
            u1 = (i + 1) / cols * u_rep
            v0 = dist[r] / v_tile
            v1 = dist[r + 1] / v_tile
            uvs += [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    if closed:
        if caps[0]:
            cidx = len(verts)
            verts.append(cen[0])
            for i in range(segs):
                i2 = (i + 1) % segs
                faces.append((cidx, i2, i))
                uvs += [(0.5, 0.5), (0.5, 0.5), (0.5, 0.5)]
        if caps[1]:
            cidx = len(verts)
            verts.append(cen[-1])
            base = (nr - 1) * segs
            for i in range(segs):
                i2 = (i + 1) % segs
                faces.append((cidx, base + i, base + i2))
                uvs += [(0.5, 0.5), (0.5, 0.5), (0.5, 0.5)]
    return new_obj(name, verts, faces, uvs, mat, smooth)


def ering(c, rx, ry, n=2.0, ax=X, ay=Y, dz=None, rs=None, segs=32):
    """Vong ellipse / sieu-ellipse quanh tam c (ax, ay la 2 truc). dz(t)->do lech truc Z, rs(t)->he so ban kinh."""
    c = Vector(c)
    pts = []
    for i in range(segs):
        t = 2.0 * math.pi * i / segs
        ct, st = math.cos(t), math.sin(t)
        e = 2.0 / n
        px = math.copysign(abs(ct) ** e, ct) * rx
        py = math.copysign(abs(st) ** e, st) * ry
        s = 1.0 if rs is None else rs(t)
        p = c + ax * (px * s) + ay * (py * s)
        if dz is not None:
            p = p + Z * dz(t)
        pts.append(p)
    return pts


def _frames(pts):
    n = len(pts)
    fr = []
    for i in range(n):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == n - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        t = t.normalized()
        ax = X - t * X.dot(t)
        if ax.length < 0.25:
            ax = Y - t * t.y
        ax.normalize()
        ay = t.cross(ax).normalized()
        fr.append((ax, ay))
    return fr


def tube(name, mat, pts, radii, segs=12, n=2.0, u_rep=1.0, v_tile=0.3, caps=(True, True), smooth=True):
    """Ong doc theo duong pts; radii: so hoac (rx, ry) tung diem."""
    pts = [Vector(p) for p in pts]
    fr = _frames(pts)
    rings = []
    for i, p in enumerate(pts):
        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        rx, ry = (r, r) if not isinstance(r, (list, tuple)) else r
        rings.append(ering(p, rx, ry, n=n, ax=fr[i][0], ay=fr[i][1], segs=segs))
    return loft(name, mat, rings, segs=segs, u_rep=u_rep, v_tile=v_tile, closed=True, caps=caps, smooth=smooth)


def ell(name, mat, c, r, rot=(0, 0, 0), segs=16, rings=9, tile=0.3, smooth=True):
    Rm = Euler((R(rot[0]), R(rot[1]), R(rot[2])), 'XYZ').to_matrix()
    c = Vector(c)
    verts = []
    faces = []
    uvs = []
    rmean = (r[0] + r[1] + r[2]) / 3.0
    u_rep = max(0.35, 2.0 * math.pi * rmean / tile)
    v_rep = max(0.25, math.pi * rmean / tile)
    for j in range(rings + 1):
        phi = math.pi * j / rings
        for i in range(segs + 1):
            th = 2.0 * math.pi * i / segs
            p = Vector((r[0] * math.sin(phi) * math.cos(th), r[1] * math.sin(phi) * math.sin(th), r[2] * math.cos(phi)))
            verts.append(c + Rm @ p)
    for j in range(rings):
        for i in range(segs):
            a = j * (segs + 1) + i
            b = a + 1
            c2 = a + segs + 2
            d = a + segs + 1
            faces.append((a, d, c2, b))
            u0 = i / segs * u_rep
            u1 = (i + 1) / segs * u_rep
            v0 = j / rings * v_rep
            v1 = (j + 1) / rings * v_rep
            uvs += [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
    return new_obj(name, verts, faces, uvs, mat, smooth)


def tbox(name, mat, size, loc, rot=(0, 0, 0), tile=0.04, smooth=False):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        nrm = f.normal
        ax = nrm.orthogonal().normalized()
        ay = nrm.cross(ax)
        for l in f.loops:
            l[uv].uv = (l.vert.co.dot(ax) / tile + 0.5, l.vert.co.dot(ay) / tile + 0.5)
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = Vector(loc)
    ob.rotation_euler = Euler((R(rot[0]), R(rot[1]), R(rot[2])), 'XYZ')
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = smooth
    return ob


def crinkle(ob, strength=0.010, scale=0.10, subdiv=0, typ='CLOUDS', depth=2):
    if subdiv > 0:
        m = ob.modifiers.new("sub", 'SUBSURF')
        m.levels = subdiv
        m.render_levels = subdiv
    tex = bpy.data.textures.new("t_" + ob.name, type=typ)
    tex.noise_scale = scale
    try:
        tex.noise_depth = depth
    except Exception:
        pass
    md = ob.modifiers.new("disp", 'DISPLACE')
    md.texture = tex
    md.strength = strength
    md.mid_level = 0.5
    try:
        md.texture_coords = 'GLOBAL'
    except Exception:
        pass
    C.apply_mods(ob)
    return ob


# ================================================================ THAN (Body)
body = []

# ---------------- quan vai: 2 ong quan rong, cut ngang bap chan, gau rach
def leg(sx, pts, radii):
    parts = []
    hem_z = pts[-1][2]
    # vong duoi cung luon mep rach
    fr = _frames([Vector(p) for p in pts])
    def dz(t):
        return 0.018 * math.sin(t * 5.0 + sx) + 0.012 * math.sin(t * 11.0 + 1.7 * sx) - 0.010 * abs(math.sin(t * 3.0 + 0.4))
    rings = []
    for i, p in enumerate(pts):
        rx, ry = radii[i]
        if i == len(pts) - 1:
            rings.append(ering(p, rx, ry, n=2.15, ax=fr[i][0], ay=fr[i][1], dz=dz, segs=26))
        else:
            rings.append(ering(p, rx, ry, n=2.15, ax=fr[i][0], ay=fr[i][1], segs=26))
    ob = loft("PantsLeg", m_pants, rings, segs=26, u_rep=1.25, v_tile=0.46, caps=(True, False))
    crinkle(ob, strength=0.012, scale=0.085)
    parts.append(ob)
    # dai vai rach rung xuong
    c = Vector(pts[-1])
    for k in range(8):
        a = 2.0 * math.pi * k / 8.0 + rng.uniform(-0.25, 0.25)
        rr = 0.084
        ln = rng.uniform(0.040, 0.095)
        wd = rng.uniform(0.014, 0.028)
        px = c.x + rr * math.cos(a)
        py = c.y + rr * math.sin(a) * 0.95
        parts.append(tbox("HemStrip", m_pants, (wd, 0.004, ln), (px, py, hem_z - ln * 0.45 + rng.uniform(-0.015, 0.01)),
                          rot=(rng.uniform(-10, 10), rng.uniform(-14, 14), math.degrees(a) + 90.0 + rng.uniform(-20, 20)), tile=0.2))
    return parts

# chan trai (-X) va chan phai (+X)
LP = [(-0.088, 0.010, 0.905), (-0.092, 0.012, 0.80), (-0.096, 0.022, 0.70), (-0.100, 0.028, 0.60),
      (-0.104, 0.022, 0.50), (-0.107, 0.018, 0.40), (-0.109, 0.016, 0.300)]
LR = [(0.090, 0.096), (0.089, 0.095), (0.087, 0.094), (0.086, 0.093), (0.088, 0.095), (0.091, 0.098), (0.094, 0.101)]
RR = [(0.090, 0.096), (0.089, 0.095), (0.087, 0.094), (0.086, 0.093), (0.088, 0.095), (0.091, 0.098), (0.094, 0.101)]
RP = [(0.088, 0.010, 0.905), (0.093, 0.015, 0.80), (0.098, 0.030, 0.70), (0.102, 0.040, 0.60),
      (0.106, 0.034, 0.50), (0.109, 0.028, 0.40), (0.111, 0.026, 0.308)]
body += leg(-1.0, LP, LR)
body += leg(1.0, RP, RR)
body.append(ell("Hips", m_pants, (0.0, 0.008, 0.885), (0.148, 0.104, 0.118), segs=20, rings=10, tile=0.4))


def leg_axis(pts, z):
    """Noi suy tam ong quan tai do cao z."""
    for i in range(len(pts) - 1):
        z0, z1 = pts[i][2], pts[i + 1][2]
        if z1 <= z <= z0:
            t = (z0 - z) / (z0 - z1)
            return Vector((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t))
    return Vector(pts[-1][:2])


def patch_on_leg(name, pts, zc, phi_deg, w, h, rad_off=0.007):
    cx, cy = leg_axis(pts, zc)
    rad = 0.088 + rad_off
    phi0 = R(phi_deg)
    nu, nv = 5, 5
    verts = []
    faces = []
    uvs = []
    for j in range(nv + 1):
        for i in range(nu + 1):
            u = i / nu
            v = j / nv
            phi = phi0 + (u - 0.5) * w / rad
            z = zc + (v - 0.5) * h
            # mep hoi rung rach
            wob = 0.004 * math.sin(j * 2.3 + i * 1.7)
            rr = rad + wob + 0.004 * math.sin(u * 3.1) * math.cos(v * 2.7)
            verts.append(Vector((cx + rr * math.sin(phi), cy + rr * math.cos(phi), z)))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            b = a + 1
            c2 = a + nu + 2
            d = a + nu + 1
            faces.append((a, d, c2, b))
            u0, u1 = i / nu, (i + 1) / nu
            v0, v1 = j / nv, (j + 1) / nv
            uvs += [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
    return new_obj(name, verts, faces, uvs, m_patch)


body.append(patch_on_leg("PatchR1", RP, 0.655, 12.0, 0.090, 0.085))
body.append(patch_on_leg("PatchR2", RP, 0.420, 4.0, 0.062, 0.066))
body.append(patch_on_leg("PatchL1", LP, 0.700, -8.0, 0.080, 0.070, rad_off=0.0065))
body.append(patch_on_leg("PatchL2", LP, 0.575, -14.0, 0.115, 0.105))

# ---------------- bap chan, co chan, ban chan tran (da)
for sx, cx, yaw in ((-1.0, -0.106, 10.0), (1.0, 0.110, -8.0)):
    body.append(tube("Calf", m_skin, [(cx, 0.026, 0.345), (cx, 0.020, 0.29), (cx, 0.010, 0.22), (cx, 0.002, 0.15), (cx, -0.002, 0.075)],
                     [(0.050, 0.047), (0.048, 0.045), (0.041, 0.039), (0.034, 0.034), (0.030, 0.033)], segs=14, v_tile=0.26))
    cy_ = math.cos(R(yaw))
    sy_ = math.sin(R(yaw))
    def fp(lx, ly, lz):
        return (cx + lx * cy_ - ly * sy_, ly * cy_ + lx * sy_, lz)
    # ban chan: tu got den mu chan
    fpts = [fp(0, -0.052, 0.040), fp(0, -0.030, 0.042), fp(0, 0.020, 0.034), fp(0, 0.070, 0.028), fp(0, 0.112, 0.024), fp(0, 0.140, 0.022)]
    frad = [(0.027, 0.030), (0.031, 0.034), (0.035, 0.031), (0.041, 0.025), (0.044, 0.020), (0.042, 0.016)]
    body.append(tube("Foot", m_skin, fpts, frad, segs=14, v_tile=0.22))
    body.append(ell("Heel", m_skin, fp(0, -0.040, 0.040), (0.030, 0.034, 0.038), segs=12, rings=7))
    # 5 ngon chan (ngon cai phia trong: voi chan trai la +X, chan phai la -X)
    inner = -sx
    for ti in range(5):
        off = inner * (0.030 - ti * 0.0155)
        ty = 0.152 - (0.0 if ti == 0 else 0.004 + 0.0035 * ti)
        r_t = 0.0135 - ti * 0.0014
        body.append(ell("Toe", m_skin, fp(off, ty + 0.012, 0.014 + r_t * 0.55), (r_t, r_t * 1.9, r_t * 0.95), segs=10, rings=6, tile=0.12))
        body.append(ell("ToeNail", m_skin_dk, fp(off, ty + 0.024, 0.020 + r_t * 0.55), (r_t * 0.62, r_t * 0.6, r_t * 0.2), segs=8, rings=4))

# ---------------- ao ba ba (than ao + vat xoe + gau rach + duong may + nep khuy + tui + co)
# bang mat cat ngang than ao: (z, rx, ry, cy, n)
JR = [
    (0.818, 0.180, 0.124, -0.004, 2.5),
    (0.870, 0.173, 0.119, -0.004, 2.5),
    (0.930, 0.165, 0.114, -0.002, 2.5),
    (0.990, 0.156, 0.108, 0.000, 2.5),
    (1.050, 0.159, 0.112, 0.002, 2.5),
    (1.120, 0.165, 0.115, 0.004, 2.4),
    (1.190, 0.169, 0.117, 0.004, 2.4),
    (1.260, 0.171, 0.114, 0.006, 2.4),
    (1.310, 0.168, 0.106, 0.008, 2.3),
    (1.350, 0.148, 0.092, 0.010, 2.2),
    (1.378, 0.114, 0.080, 0.012, 2.1),
    (1.398, 0.080, 0.070, 0.014, 2.0),
]


def jr_at(z):
    if z <= JR[0][0]:
        return JR[0][1:]
    if z >= JR[-1][0]:
        return JR[-1][1:]
    for i in range(len(JR) - 1):
        if JR[i][0] <= z <= JR[i + 1][0]:
            t = (z - JR[i][0]) / (JR[i + 1][0] - JR[i][0])
            return tuple(JR[i][k] + (JR[i + 1][k] - JR[i][k]) * t for k in (1, 2, 3, 4))
    return JR[-1][1:]


def front_y(x, z, off=0.0):
    rx, ry, cy, n = jr_at(z)
    v = max(0.0, 1.0 - min(1.0, abs(x) / rx) ** n)
    return cy + ry * (v ** (1.0 / n)) + off

SEG_J = 40
jrings = []
for (z, rx, ry, cy, n) in JR:
    jrings.append(ering((0, cy, z), rx, ry, n=n, segs=SEG_J))
# hem duoi cung: rach + xeo hinh chu V o giua (truoc & sau) + xe hai ben hong
def hem_dz(t):
    # t=0 -> +X hong phai, t=pi/2 -> +Y truoc, t=pi -> -X, t=3pi/2 -> -Y sau
    d = 0.016 * math.sin(t * 6.0 + 0.7) + 0.012 * math.sin(t * 13.0 + 2.1) + 0.012 * math.sin(t * 3.0 + 0.3)
    # duong xe giua ao truoc va sau (chu V nguoc di len)
    for tc in (math.pi * 0.5, math.pi * 1.5):
        dt = abs(((t - tc + math.pi) % (2 * math.pi)) - math.pi)
        d += 0.050 * max(0.0, 1.0 - dt / 0.16)
    for tc in (0.0, math.pi):
        dt = abs(((t - tc + math.pi) % (2 * math.pi)) - math.pi)
        d += 0.030 * max(0.0, 1.0 - dt / 0.11)
    return d
jrings.insert(0, ering((0, -0.004, 0.796), 0.183, 0.127, n=2.5, dz=hem_dz, segs=SEG_J))
# mot vong trung gian ngay tren gau
jrings.insert(1, ering((0, -0.004, 0.818), 0.181, 0.125, n=2.5, segs=SEG_J))
jacket = loft("JacketBody", m_jacket, jrings, segs=SEG_J, u_rep=2.2, v_tile=0.52, caps=(False, True))
crinkle(jacket, strength=0.017, scale=0.070)
body.append(jacket)

# dai vai rung duoi gau ao
for k in range(46):
    t = 2.0 * math.pi * k / 46.0 + rng.uniform(-0.03, 0.03)
    if abs(math.sin(t)) > 0.985:
        continue
    rx, ry = 0.182, 0.126
    px, py = rx * math.cos(t), -0.004 + ry * math.sin(t)
    if math.sin(t) < 0.1 and abs(math.cos(t)) < 0.2:
        continue
    ln = rng.uniform(0.025, 0.062)
    wd = rng.uniform(0.014, 0.032)
    body.append(tbox("JacketFray", m_jacket, (wd, 0.004, ln),
                     (px + 0.003 * math.cos(t), py + 0.005 * math.sin(t), 0.796 + hem_dz(t) - ln * 0.42 + 0.004),
                     rot=(rng.uniform(-8, 8), rng.uniform(-10, 10), math.degrees(math.atan2(math.cos(t), math.sin(t))) + rng.uniform(-15, 15)), tile=0.25))

# nep khuy giua ao (dai vai noi len mat ao)
pl_z = [1.392, 1.36, 1.32, 1.27, 1.22, 1.16, 1.10, 1.045, 0.990, 0.95, 0.91, 0.87, 0.835, 0.812]
rows = []
for z in pl_z:
    rows.append([Vector((-0.019, front_y(-0.019, z, 0.004), z)), Vector((0.0, front_y(0.0, z, 0.0085), z)), Vector((0.019, front_y(0.019, z, 0.004), z))])
verts = []
faces = []
uvs = []
for rg in rows:
    verts += rg
for r in range(len(rows) - 1):
    for i in range(2):
        a = r * 3 + i
        b = a + 1
        c2 = (r + 1) * 3 + i + 1
        d = (r + 1) * 3 + i
        faces.append((a, d, c2, b))
        v0 = r * 0.07
        v1 = (r + 1) * 0.07
        uvs += [(i * 0.2, v0), (i * 0.2, v1), ((i + 1) * 0.2, v1), ((i + 1) * 0.2, v0)]
body.append(new_obj("Placket", verts, faces, uvs, m_jacket))

# khuy ao (7 nut tron det)
for z in (1.380, 1.305, 1.225, 1.140, 1.050, 0.960, 0.878):
    body.append(ell("Button", m_button, (0.0, front_y(0.0, z, 0.0115), z), (0.0100, 0.0050, 0.0100), segs=12, rings=6, tile=0.05))

# duong may ngang nguc + duong may co eo (vong quanh than)
def seam_ring(name, z, r=0.0032, closed=True, a0=0.0, a1=2 * math.pi, npts=40, off=0.0035):
    rx, ry, cy, n = jr_at(z)
    pts = []
    m = npts if closed else npts - 1
    for i in range(npts):
        t = a0 + (a1 - a0) * i / m
        ct, st = math.cos(t), math.sin(t)
        e = 2.0 / n
        px = math.copysign(abs(ct) ** e, ct) * (rx + off)
        py = math.copysign(abs(st) ** e, st) * (ry + off)
        pts.append((px, cy + py, z + 0.004 * math.sin(t * 3.0)))
    return tube(name, m_jacket_dk, pts, r, segs=6, caps=(closed, closed), v_tile=0.1)

body.append(seam_ring("SeamWaist", 0.990))
body.append(seam_ring("SeamYokeF", 1.150, closed=False, a0=-0.05, a1=math.pi + 0.05, npts=24))
body.append(seam_ring("SeamYokeB", 1.162, closed=False, a0=math.pi + 0.10, a1=2 * math.pi - 0.10, npts=20))

# tui ao nguc trai (ben -X cua ong ta): duong may chu nhat
pkt = [(-0.134, 1.268), (-0.054, 1.268), (-0.054, 1.186), (-0.134, 1.186), (-0.134, 1.268)]
for i in range(len(pkt) - 1):
    (x0, z0), (x1, z1) = pkt[i], pkt[i + 1]
    pts = []
    for k in range(6):
        u = k / 5.0
        x = x0 + (x1 - x0) * u
        z = z0 + (z1 - z0) * u
        pts.append((x, front_y(x, z, 0.004), z))
    body.append(tube("PocketSeam", m_jacket_dk, pts, 0.0028, segs=6, v_tile=0.1))

# ---------------- co ao dung (dai co dung quanh co, ho nho o giua truoc)
_cr = []
for (zc_, rxc, ryc, cyc) in [(1.388, 0.086, 0.078, 0.012), (1.404, 0.076, 0.070, 0.014), (1.426, 0.066, 0.063, 0.016), (1.446, 0.064, 0.063, 0.017), (1.452, 0.062, 0.061, 0.017)]:
    _cr.append(ering((0, cyc, zc_), rxc, ryc, n=2.1, segs=28))
col = loft("Collar", m_jacket, _cr, segs=28, u_rep=1.0, v_tile=0.3, caps=(False, False))
crinkle(col, strength=0.004, scale=0.05, subdiv=1)
body.append(col)
_rimc = []
for i in range(29):
    t = 2.0 * math.pi * i / 28.0
    ct, st = math.cos(t), math.sin(t)
    e = 2.0 / 2.1
    _rimc.append(Vector((math.copysign(abs(ct) ** e, ct) * 0.062, 0.017 + math.copysign(abs(st) ** e, st) * 0.061, 1.452)))
body.append(tube("CollarRim", m_jacket, _rimc, 0.0045, segs=8, v_tile=0.2))
# vai ao noi sang tay
for sx in (-1.0, 1.0):
    body.append(ell("ShoulderCap", m_jacket, (sx * 0.126, 0.010, 1.326), (0.044, 0.062, 0.040), segs=18, rings=9, tile=0.26))
body[-1] = crinkle(body[-1], strength=0.008, scale=0.07)
body[-2] = crinkle(body[-2], strength=0.008, scale=0.07)

# ---------------- tay ao dai, co tay loe
SL_R_P = [(0.134, 0.012, 1.330), (0.174, 0.020, 1.256), (0.204, 0.030, 1.166), (0.214, 0.048, 1.100),
          (0.222, 0.086, 1.022), (0.228, 0.126, 0.946), (0.232, 0.152, 0.900)]
SL_R_R = [(0.053, 0.068), (0.057, 0.064), (0.057, 0.061), (0.054, 0.057), (0.050, 0.052), (0.046, 0.048), (0.048, 0.050)]
SL_L_P = [(-0.134, 0.012, 1.330), (-0.174, 0.016, 1.256), (-0.202, 0.018, 1.166), (-0.211, 0.022, 1.100),
          (-0.208, 0.030, 1.022), (-0.204, 0.040, 0.946), (-0.203, 0.046, 0.896)]
SL_L_R = [(0.053, 0.068), (0.057, 0.064), (0.057, 0.061), (0.054, 0.057), (0.049, 0.051), (0.046, 0.048), (0.052, 0.054)]
for nm, pp, rr in (("SleeveR", SL_R_P, SL_R_R), ("SleeveL", SL_L_P, SL_L_R)):
    sl = tube(nm, m_jacket, pp, rr, segs=20, v_tile=0.42)
    crinkle(sl, strength=0.010, scale=0.07)
    body.append(sl)
# co tay (vong vai gan ban tay)
body.append(tube("CuffR", m_jacket, [(0.234, 0.134, 0.928), (0.237, 0.150, 0.902), (0.239, 0.158, 0.890)], [(0.052, 0.054), (0.053, 0.055), (0.050, 0.052)], segs=18, v_tile=0.2))
body.append(tube("CuffL", m_jacket, [(-0.208, 0.036, 0.926), (-0.206, 0.045, 0.900), (-0.205, 0.050, 0.888)], [(0.050, 0.052), (0.056, 0.058), (0.054, 0.056)], segs=18, v_tile=0.2))

# ---------------- co
body.append(tube("Neck", m_skin, [(0, 0.016, 1.34), (0, 0.020, 1.40), (0, 0.024, 1.45), (0, 0.028, 1.48)],
                 [(0.060, 0.054), (0.056, 0.052), (0.052, 0.050), (0.050, 0.048)], segs=16, v_tile=0.26))

# ---------------- gay tre (can) cam o tay phai (+X)
CANE_P = [(0.278, 0.212, 0.0), (0.276, 0.204, 0.20), (0.273, 0.197, 0.40), (0.271, 0.193, 0.60), (0.269, 0.190, 0.76), (0.269, 0.188, 0.795)]
CANE_R = [0.0190, 0.0195, 0.0192, 0.0195, 0.0192, 0.0192]
body.append(tube("CaneShaft", m_cane, CANE_P, CANE_R, segs=12, v_tile=0.32))
for zn in (0.205, 0.412, 0.618):
    body.append(ell("CaneNode", m_cane, (0.276 - (0.008 * zn / 0.6), 0.204 - (0.014 * zn / 0.6), zn), (0.0235, 0.0235, 0.009), segs=12, rings=6, tile=0.1))
HANDLE = [(0.269, 0.188, 0.790), (0.270, 0.186, 0.842), (0.278, 0.184, 0.876), (0.296, 0.182, 0.895), (0.318, 0.180, 0.893),
          (0.334, 0.178, 0.875), (0.339, 0.177, 0.850), (0.336, 0.176, 0.832)]
body.append(tube("CaneHandle", m_cane, HANDLE, [0.019, 0.019, 0.020, 0.0205, 0.0205, 0.0205, 0.0195, 0.017], segs=12, v_tile=0.25))
body.append(ell("CaneNodeTop", m_cane, (0.269, 0.187, 0.800), (0.024, 0.024, 0.009), segs=12, rings=6, tile=0.1))

# ---------------- tay phai cam gay (quan quanh tay cam)
body.append(tube("WristR", m_skin, [(0.240, 0.154, 0.896), (0.262, 0.168, 0.900), (0.286, 0.176, 0.904)], [(0.028, 0.026), (0.029, 0.026), (0.030, 0.026)], segs=12, v_tile=0.18))
body.append(ell("BackHandR", m_skin, (0.304, 0.174, 0.908), (0.048, 0.033, 0.024), rot=(0, -8, 0), segs=14, rings=8, tile=0.16))
body.append(ell("PalmR", m_skin, (0.304, 0.196, 0.893), (0.044, 0.023, 0.022), segs=14, rings=8, tile=0.16))
for fi in range(4):
    fx = 0.322 - fi * 0.0130
    zt = 0.908 - fi * 0.0035
    ln = 1.0 - 0.06 * fi
    fp = [(fx, 0.204, zt), (fx, 0.216, 0.899), (fx, 0.219, 0.880 + 0.004 * fi), (fx - 0.002, 0.211, 0.865 + 0.005 * fi),
          (fx - 0.003, 0.198, 0.858 + 0.006 * fi)]
    body.append(tube("FingerR", m_skin, fp, [(0.0105, 0.0100), (0.0105, 0.0100), (0.0096, 0.0094), (0.0085, 0.0083), (0.0070, 0.0070)],
                     segs=8, caps=(True, True), v_tile=0.12))
body.append(tube("ThumbR", m_skin, [(0.280, 0.190, 0.908), (0.272, 0.202, 0.893), (0.277, 0.209, 0.879), (0.287, 0.207, 0.868)],
                 [(0.0125, 0.012), (0.0115, 0.011), (0.0100, 0.010), (0.0082, 0.008)], segs=8, v_tile=0.12))

# ---------------- tay trai buong thong, ngon hoi cong
body.append(tube("WristL", m_skin, [(-0.204, 0.048, 0.892), (-0.203, 0.054, 0.862), (-0.202, 0.060, 0.836)], [(0.027, 0.026), (0.027, 0.026), (0.026, 0.027)], segs=12, v_tile=0.18))
body.append(ell("PalmL", m_skin, (-0.202, 0.062, 0.806), (0.017, 0.042, 0.048), segs=14, rings=9, tile=0.16))
fy = [0.030, 0.045, 0.060, 0.074]
fl = [0.062, 0.080, 0.090, 0.084]
for fi in range(4):
    y0 = fy[fi]
    L = fl[fi]
    zb = 0.772
    fp = [(-0.202, y0, zb), (-0.201, y0 + 0.004, zb - L * 0.36), (-0.197, y0 + 0.012, zb - L * 0.68), (-0.191, y0 + 0.020, zb - L * 0.92), (-0.187, y0 + 0.025, zb - L)]
    body.append(tube("FingerL", m_skin, fp, [(0.0100, 0.0098), (0.0096, 0.0094), (0.0088, 0.0086), (0.0076, 0.0076), (0.0058, 0.0060)],
                     segs=8, caps=(True, True), v_tile=0.12))
body.append(tube("ThumbL", m_skin, [(-0.204, 0.092, 0.802), (-0.203, 0.104, 0.780), (-0.199, 0.108, 0.760), (-0.194, 0.106, 0.744)],
                 [(0.0130, 0.0125), (0.0120, 0.0115), (0.0102, 0.0100), (0.0080, 0.0080)], segs=8, v_tile=0.12))

# ================================================================ DAU (Head) - vat the rieng, goc xoay o co
head = []
SEG_H = 32

# ---- dau duc khoi metaball (cac khoi hu co tan chay vao nhau -> mat lien mach, gom hom mat, go ma)
mb = bpy.data.metaballs.new("HeadMB")
mb.resolution = 0.0040
mb.render_resolution = 0.0040
mb.threshold = 0.6
_mbo = bpy.data.objects.new("HeadMBObj", mb)
bpy.context.scene.collection.objects.link(_mbo)
K_MB = 0.540

def mb_add(pos, half, neg=False, rot=None, stiff=2.0, kind='ELLIPSOID'):
    e = mb.elements.new()
    e.type = kind
    e.co = pos
    hx, hy, hz = half
    rmax = max(hx, hy, hz)
    e.radius = rmax / K_MB
    e.size_x = hx / rmax
    e.size_y = hy / rmax
    e.size_z = hz / rmax
    e.stiffness = stiff
    e.use_negative = neg
    if rot is not None:
        e.rotation = Euler(rot, 'XYZ').to_quaternion()
    return e

# so + dinh dau + tran
mb_add((0.0, -0.014, 1.590), (0.074, 0.086, 0.084))
mb_add((0.0, 0.034, 1.604), (0.066, 0.060, 0.064))
# cung may noi
mb_add((0.0, 0.064, 1.584), (0.058, 0.030, 0.018))
for sx in (-1.0, 1.0):
    mb_add((sx * 0.034, 0.068, 1.588), (0.032, 0.026, 0.015), rot=(0, 0, sx * -10))
# giua mat (xuong ham tren) + go ma
mb_add((0.0, 0.042, 1.508), (0.047, 0.050, 0.054))
for sx in (-1.0, 1.0):
    mb_add((sx * 0.046, 0.054, 1.534), (0.030, 0.034, 0.018), rot=(0, 0, sx * 22))
# xuong ham duoi + goc ham
for sx in (-1.0, 1.0):
    mb_add((sx * 0.033, 0.033, 1.458), (0.022, 0.038, 0.035), rot=(0, sx * -14, 0))
    mb_add((sx * 0.043, 0.008, 1.480), (0.017, 0.027, 0.030))
# cam, mui, moi tren, moi duoi
mb_add((0.0, 0.068, 1.428), (0.022, 0.022, 0.020))
mb_add((0.0, 0.072, 1.474), (0.027, 0.025, 0.022))
mb_add((0.0, 0.077, 1.459), (0.022, 0.018, 0.013))
# song mui -> dau mui, canh mui
mb_add((0.0, 0.092, 1.580), (0.010, 0.016, 0.022))
mb_add((0.0, 0.100, 1.556), (0.011, 0.018, 0.020))
mb_add((0.0, 0.110, 1.532), (0.012, 0.019, 0.017))
mb_add((0.0, 0.126, 1.513), (0.017, 0.018, 0.013))
for sx in (-1.0, 1.0):
    mb_add((sx * 0.016, 0.118, 1.504), (0.011, 0.0135, 0.0095))
    # bong mat + mi tren + mi duoi
    mb_add((sx * 0.034, 0.082, 1.5668), (0.019, 0.012, 0.0072))
    mb_add((sx * 0.034, 0.081, 1.5408), (0.018, 0.011, 0.0052))
# moi tren / moi duoi (khoi noi)
mb_add((0.0, 0.084, 1.4708), (0.026, 0.010, 0.0054))
mb_add((0.0, 0.084, 1.4570), (0.022, 0.010, 0.0056))
# khoi am: hoc mat lun, hom ma, thai duong, ranh mui ma, lo mui, khe mieng
for sx in (-1.0, 1.0):
    mb_add((sx * 0.034, 0.102, 1.5540), (0.019, 0.018, 0.0115), neg=True)
    mb_add((sx * 0.066, 0.072, 1.4970), (0.022, 0.024, 0.032), neg=True, rot=(0, 0, sx * 22))
    mb_add((sx * 0.078, 0.040, 1.5860), (0.014, 0.034, 0.030), neg=True)
    mb_add((sx * 0.031, 0.101, 1.4880), (0.006, 0.014, 0.022), neg=True, rot=(0, sx * 14, 0))
    mb_add((sx * 0.012, 0.150, 1.4980), (0.006, 0.008, 0.0050), neg=True)
mb_add((0.0, 0.100, 1.4639), (0.022, 0.012, 0.0022), neg=True)

bpy.context.view_layer.update()
_dg = bpy.context.evaluated_depsgraph_get()
_me = bpy.data.meshes.new_from_object(_mbo.evaluated_get(_dg))
bpy.data.objects.remove(_mbo)
bpy.data.metaballs.remove(mb)
_sk = bpy.data.objects.new("Skull", _me)
bpy.context.scene.collection.objects.link(_sk)
_mtris = sum(len(p.vertices) - 2 for p in _me.polygons)
print("SKULL raw tris", _mtris)
mod = _sk.modifiers.new("Dec", 'DECIMATE')
mod.ratio = max(0.05, min(1.0, 6200.0 / max(1, _mtris)))
C.apply_mods(_sk)
_me = _sk.data
_me.materials.append(m_skin)
_me.materials.append(m_lip)
uvl = _me.uv_layers.new(name="UVMap")
for poly in _me.polygons:
    poly.use_smooth = True
    fc = poly.center
    ca = math.atan2(fc.x, -fc.y)
    for li in poly.loop_indices:
        co = _me.vertices[_me.loops[li].vertex_index].co
        a = math.atan2(co.x, -co.y)
        if a - ca > math.pi:
            a -= 2 * math.pi
        elif a - ca < -math.pi:
            a += 2 * math.pi
        uvl.data[li].uv = (a / (2 * math.pi) + 0.5, co.z * 4.0)
    # vung moi -> chat lieu moi
_me.update()
crinkle(_sk, strength=0.0011, scale=0.022, subdiv=0)
head.append(_sk)

# ---- mat (tron len), long den, vien mi, long may
for sx in (-1.0, 1.0):
    head.append(ell("Socket", m_socket, (sx * 0.033, 0.0800, 1.5535), (0.0185, 0.0125, 0.0155), rot=(0, 0, sx * -6), segs=14, rings=8))
    head.append(ell("Eyeball", m_eyeball, (sx * 0.033, 0.0865, 1.5536), (0.0146, 0.0124, 0.0128), segs=16, rings=10, tile=0.2))
    head.append(ell("Iris", m_iris, (sx * 0.0304, 0.0968, 1.5612), (0.0078, 0.0030, 0.0072), segs=10, rings=6, tile=0.05))
    head.append(tube("LashLine", m_socket, [(sx * 0.017, 0.0960, 1.5612), (sx * 0.028, 0.1000, 1.5628), (sx * 0.040, 0.0990, 1.5612), (sx * 0.050, 0.0922, 1.5580)],
                     [(0.0020, 0.0014), (0.0026, 0.0016), (0.0024, 0.0014), (0.0018, 0.0012)], segs=6, v_tile=0.08))
    head.append(tube("BrowHair", m_hair, [(sx * 0.010, 0.1000, 1.5820), (sx * 0.028, 0.1006, 1.5856), (sx * 0.046, 0.0930, 1.5860), (sx * 0.062, 0.0770, 1.5800)],
                     [(0.0044, 0.0030), (0.0058, 0.0034), (0.0052, 0.0030), (0.0030, 0.0022)], segs=6, v_tile=0.08))

# ---- tai
for sx in (-1.0, 1.0):
    head.append(ell("Ear", m_skin, (sx * 0.0805, 0.0090, 1.5480), (0.0105, 0.0225, 0.0350), rot=(0, 0, sx * 12), segs=12, rings=8, tile=0.14))
    head.append(ell("EarIn", m_skin_dk, (sx * 0.0848, 0.0150, 1.5460), (0.0058, 0.0135, 0.0215), rot=(0, 0, sx * 12), segs=10, rings=6))
    head.append(ell("EarLobe", m_skin, (sx * 0.0790, 0.0110, 1.5185), (0.0082, 0.0108, 0.0100), segs=10, rings=6, tile=0.1))

# ---- mieng toi + rang cua
head.append(ell("MouthCavity", m_mouth, (0.0, 0.0730, 1.4638), (0.0235, 0.0085, 0.0052), segs=14, rings=8))
for (tx_, th_, tr_, tz_) in [(-0.0138, 0.0050, 0.08, 1.4672), (-0.0070, 0.0058, -0.05, 1.4670), (0.0069, 0.0054, 0.06, 1.4670), (0.0136, 0.0044, 0.20, 1.4672)]:
    head.append(tbox("ToothUp", m_teeth, (0.0064, 0.0036, th_), (tx_, 0.0835, tz_ - th_ * 0.5), rot=(4, tr_ * 40, 0), tile=0.03))

# ---- khan quang dau (vai trang nga quan nhieu vong, che tran + dinh dau, that sau tai phai + duoi khan)
def band_z(t, k):
    """t: goc vong (t=pi/2 la truoc +Y, t=3pi/2 la sau), k in [-1,1] la do cao trong dai khan."""
    fr = math.cos(t)                      # +1 truoc, -1 sau
    mid = 1.624 + 0.020 * fr
    hh = 0.036 + 0.006 * fr
    return mid + k * hh

def band_ring(k, rxs, rys, segs=SEG_H):
    pts = []
    for i in range(segs):
        t = 2.0 * math.pi * i / segs
        ct, st = math.cos(t), math.sin(t)
        e = 2.0 / 2.12
        px = math.copysign(abs(ct) ** e, ct) * rxs
        py = math.copysign(abs(st) ** e, st) * rys
        pts.append(Vector((px, 0.007 + py, band_z(t, k))))
    return pts

krings = [band_ring(-1.00, 0.0885, 0.1095), band_ring(-0.55, 0.0858, 0.1064), band_ring(-0.10, 0.0898, 0.1112),
          band_ring(0.40, 0.0868, 0.1076), band_ring(0.78, 0.0878, 0.1090), band_ring(1.00, 0.0820, 0.1015)]
band = loft("HeadBand", m_band, krings, segs=SEG_H, u_rep=1.7, v_tile=0.55, caps=(False, False))
crinkle(band, strength=0.0105, scale=0.038, subdiv=1)
head.append(band)
# mep duoi khan quấn tron (roll)
rim = band_ring(-1.0, 0.0895, 0.1105)
rim.append(rim[0])
head.append(tube("BandRim", m_band, rim, [(0.0062, 0.0052)] * len(rim), segs=10, v_tile=0.18))
# nut that sau tai phai (+X, phia sau)
head.append(ell("BandKnot", m_band, (0.060, -0.086, 1.5960), (0.030, 0.026, 0.030), rot=(0, 0, 20), segs=12, rings=8, tile=0.14))
head.append(ell("BandKnot2", m_band, (0.076, -0.076, 1.6040), (0.022, 0.020, 0.022), segs=12, rings=7, tile=0.14))
# hai duoi khan buong sau tai xuong gan vai
head.append(tube("BandTailA", m_band, [(0.062, -0.091, 1.5860), (0.071, -0.087, 1.5500), (0.080, -0.079, 1.5100), (0.087, -0.068, 1.4690), (0.090, -0.056, 1.4390)],
                 [(0.019, 0.0050), (0.021, 0.0046), (0.023, 0.0044), (0.024, 0.0042), (0.017, 0.0040)], segs=8, v_tile=0.2))
head.append(tube("BandTailB", m_band, [(0.049, -0.096, 1.5850), (0.042, -0.100, 1.5510), (0.038, -0.096, 1.5160), (0.036, -0.090, 1.4860)],
                 [(0.017, 0.0050), (0.019, 0.0046), (0.020, 0.0044), (0.013, 0.0040)], segs=8, v_tile=0.2))

# ---- toc bac: phu dinh + sau goc + cac soi mai nguoc ra sau
_hc = ell("HairCap", m_hair, (0.0, -0.020, 1.6690), (0.079, 0.092, 0.043), rot=(-10, 0, 0), segs=20, rings=10, tile=0.16)
crinkle(_hc, strength=0.010, scale=0.028, subdiv=1)
head.append(_hc)
head.append(ell("HairNape", m_hair, (0.0, -0.070, 1.5800), (0.064, 0.032, 0.050), segs=16, rings=8, tile=0.2))
head.append(ell("HairNape2", m_hair, (0.0, -0.062, 1.6250), (0.074, 0.036, 0.030), segs=16, rings=8, tile=0.2))
# ================================================================ GHEP & XUAT
body_obj = C.join(body, "Body")
head_obj = C.join(head, "Head")
PIV = (0.0, 0.020, 1.440)
C.set_origin(head_obj, PIV)
C.empty("MARK_HeadPivot", PIV)
C.empty("MARK_HeadTop", (0.0, 0.0, 1.725))

tris = 0
for o in (body_obj, head_obj):
    me = o.data
    cal = sum(len(p.vertices) - 2 for p in me.polygons)
    tris += cal
    print("PART", o.name, "verts", len(me.vertices), "tris", cal, "mats", len(me.materials))
print("TOTAL TRIS", tris)
C.save_blend("old_man.blend")
C.export_glb("old_man.glb")
print("OLD MAN BLENDER ok", [o.name for o in bpy.data.objects])
