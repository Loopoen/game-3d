"""Xe may + tai xe xe om. Xuat Assets/Models/motorbike.glb
Xe huong +Y. Goc toa do o mat dat giua xe. Ghe sau (Hanh ngoi) o phia -Y."""
import bpy, math, sys
from mathutils import Vector
sys.path.insert(0, "/home/loopoen/game-3d/tools/blender")
import bl_common as C
M = C.mat
C.reset()

m_body = M("bk_body", (0.38, 0.09, 0.08), rough=0.35, metal=0.25)
m_black = M("bk_black", (0.05, 0.05, 0.055), rough=0.6)
m_rubber = M("bk_rubber", (0.04, 0.04, 0.045), rough=0.9)
m_metal = M("bk_metal", (0.62, 0.64, 0.66), rough=0.3, metal=0.85)
m_seat = M("bk_seat", (0.1, 0.08, 0.07), rough=0.7)
m_lens = M("bk_lens", (1.0, 0.95, 0.8), emit=(1.0, 0.92, 0.72), emit_strength=6.0)
m_tail = M("bk_tail", (0.9, 0.1, 0.08), emit=(1.0, 0.12, 0.08), emit_strength=3.0)
m_plate = M("bk_plate", (0.82, 0.82, 0.78), rough=0.6)
m_jacket = M("dr_jacket", (0.3, 0.34, 0.27), rough=0.9)
m_pants = M("dr_pants", (0.15, 0.16, 0.2), rough=0.9)
m_skin = M("dr_skin", (0.66, 0.52, 0.4), rough=0.85)
m_helmet = M("dr_helmet", (0.12, 0.16, 0.28), rough=0.35)
m_shoe = M("dr_shoe", (0.08, 0.07, 0.07), rough=0.8)


def limb(name, p1, p2, r, m, segs=10):
    a = Vector(p1); b = Vector(p2)
    d = b - a
    obj = C.capsule(name, r, d.length + r * 0.8, tuple((a + b) * 0.5), m, segs=segs)
    obj.rotation_euler = d.normalized().to_track_quat('Z', 'Y').to_euler()
    return obj


bike = []
# banh
for nm, wy in [("WheelF", 0.66), ("WheelR", -0.62)]:
    bike.append(C.cyl(nm, 0.29, 0.09, (0, wy, 0.3), m_rubber, rot=(0, 90, 0), verts=20))
    bike.append(C.cyl(nm + "Hub", 0.13, 0.1, (0, wy, 0.3), m_metal, rot=(0, 90, 0), verts=14))
# than xe
bike.append(C.box("BodyRear", (0.3, 0.86, 0.26), (0, -0.2, 0.56), m_body, bevel=0.07))
bike.append(C.box("BodyMid", (0.28, 0.5, 0.16), (0, 0.18, 0.42), m_black, bevel=0.04))
bike.append(C.box("LegShield", (0.36, 0.07, 0.56), (0, 0.42, 0.6), m_body, rot=(-14, 0, 0), bevel=0.03))
bike.append(C.box("FrontCowl", (0.3, 0.16, 0.26), (0, 0.47, 0.92), m_body, rot=(-12, 0, 0), bevel=0.05))
# yen
bike.append(C.box("Seat", (0.32, 0.74, 0.11), (0, -0.22, 0.79), m_seat, bevel=0.045))
bike.append(C.box("SeatRear", (0.3, 0.22, 0.09), (0, -0.62, 0.83), m_seat, bevel=0.035))
# gan sau + den hau + bien so
bike.append(C.box("RearRack", (0.26, 0.2, 0.03), (0, -0.78, 0.8), m_metal, bevel=0.01))
bike.append(C.box("TailLight", (0.12, 0.03, 0.06), (0, -0.86, 0.74), m_tail, bevel=0.01))
bike.append(C.box("Plate", (0.17, 0.015, 0.1), (0, -0.9, 0.56), m_plate, rot=(12, 0, 0)))
bike.append(C.box("RearFender", (0.16, 0.3, 0.04), (0, -0.8, 0.62), m_black, rot=(18, 0, 0), bevel=0.015))
# giuong + tay lai + den truoc + guong
bike.append(C.cyl("ForkL", 0.022, 0.72, (-0.1, 0.52, 0.64), m_metal, rot=(-20, 0, 0), verts=10))
bike.append(C.cyl("ForkR", 0.022, 0.72, (0.1, 0.52, 0.64), m_metal, rot=(-20, 0, 0), verts=10))
bike.append(C.cyl("HandleBar", 0.018, 0.64, (0, 0.34, 1.03), m_metal, rot=(0, 90, 0), verts=10))
bike.append(C.cyl("GripL", 0.028, 0.12, (-0.27, 0.34, 1.03), m_black, rot=(0, 90, 0), verts=10))
bike.append(C.cyl("GripR", 0.028, 0.12, (0.27, 0.34, 1.03), m_black, rot=(0, 90, 0), verts=10))
bike.append(C.cyl("HeadlightShell", 0.09, 0.14, (0, 0.56, 0.93), m_body, rot=(90, 0, 0), verts=16))
bike.append(C.cyl("HeadlightLens", 0.078, 0.02, (0, 0.635, 0.93), m_lens, rot=(90, 0, 0), verts=16))
bike.append(C.cyl("MirrorStemL", 0.008, 0.22, (-0.3, 0.36, 1.13), m_metal, rot=(0, -22, 0), verts=6))
bike.append(C.cyl("MirrorStemR", 0.008, 0.22, (0.3, 0.36, 1.13), m_metal, rot=(0, 22, 0), verts=6))
bike.append(C.sphere("MirrorL", 1.0, (-0.345, 0.36, 1.245), m_metal, scale=(0.014, 0.06, 0.045)))
bike.append(C.sphere("MirrorR", 1.0, (0.345, 0.36, 1.245), m_metal, scale=(0.014, 0.06, 0.045)))
# pong xa + chan chong
bike.append(C.cyl("Exhaust", 0.04, 0.62, (0.19, -0.45, 0.3), m_metal, rot=(80, 0, 0), verts=10))
bike.append(C.box("PegL", (0.1, 0.04, 0.02), (-0.2, 0.2, 0.3), m_metal))
bike.append(C.box("PegR", (0.1, 0.04, 0.02), (0.2, 0.2, 0.3), m_metal))
bike_obj = C.join(bike, "Bike")

# ---- tai xe (ngoi truoc)
dr = []
dr.append(C.sphere("DrHips", 1.0, (0, -0.02, 0.9), m_pants, scale=(0.18, 0.15, 0.12)))
dr.append(C.capsule("DrTorso", 0.15, 0.56, (0, 0.04, 1.17), m_jacket, rot=(14, 0, 0), segs=14, scale=(1.08, 0.74, 1.0)))
dr.append(C.sphere("DrShoulders", 1.0, (0, 0.085, 1.39), m_jacket, scale=(0.215, 0.12, 0.095)))
dr.append(C.cyl("DrNeck", 0.05, 0.1, (0, 0.1, 1.45), m_skin, verts=12))
for s in (-1, 1):
    # chan
    dr.append(limb("DrThigh", (s * 0.11, -0.02, 0.87), (s * 0.15, 0.24, 0.72), 0.075, m_pants))
    dr.append(limb("DrShin", (s * 0.15, 0.24, 0.72), (s * 0.15, 0.24, 0.36), 0.06, m_pants))
    dr.append(C.box("DrShoe", (0.1, 0.24, 0.08), (s * 0.15, 0.31, 0.33), m_shoe, bevel=0.02))
    # tay
    dr.append(limb("DrUpperArm", (s * 0.2, 0.08, 1.38), (s * 0.25, 0.19, 1.16), 0.055, m_jacket))
    dr.append(limb("DrForeArm", (s * 0.25, 0.19, 1.16), (s * 0.27, 0.34, 1.04), 0.048, m_jacket))
    dr.append(C.sphere("DrHand", 0.05, (s * 0.27, 0.345, 1.035), m_skin, scale=(1, 1.1, 1.0)))
# dau + mu bao hiem
dr.append(C.sphere("DrHead", 0.105, (0, 0.13, 1.57), m_skin, scale=(0.94, 1.0, 1.12)))
dr.append(C.sphere("DrHelmet", 0.128, (0, 0.115, 1.6), m_helmet, scale=(1.0, 1.08, 0.95)))
dr.append(C.box("DrHelmetBrim", (0.2, 0.1, 0.02), (0, 0.225, 1.6), m_helmet, rot=(-8, 0, 0), bevel=0.01))
driver = C.join(dr, "Driver")

# cho ngoi cua Hanh (goc camera nguoi choi): goc toa do theo xe (Blender)
C.empty("MARK_Seat", (-0.14, -0.86, 1.56))
C.empty("MARK_Headlight", (0.0, 0.66, 0.93))

C.save_blend("motorbike.blend")
C.export_glb("motorbike.glb")
print("BIKE ok", [o.name for o in bpy.data.objects])
