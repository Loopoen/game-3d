"""Ong gia bit mat (Ong Tu Duc) - dung canh duong que. Xuat Assets/Models/old_man.glb
Huong nhin +Y (Blender) = -Z (Godot). Dau la vat the rieng 'Head' voi goc xoay o co."""
import bpy, math, sys
from mathutils import Vector
sys.path.insert(0, "/home/loopoen/game-3d/tools/blender")
import bl_common as C
M = C.mat
C.reset()

m_skin = M("om_skin", (0.6, 0.5, 0.4), rough=0.85)
m_shirt = M("om_shirt", (0.35, 0.25, 0.16), rough=0.95)
m_pants = M("om_pants", (0.17, 0.14, 0.11), rough=0.95)
m_cloth = M("om_cloth", (0.8, 0.76, 0.67), rough=0.95)
m_hair = M("om_hair", (0.62, 0.61, 0.58), rough=0.9)
m_wood = M("om_wood", (0.3, 0.2, 0.11), rough=0.7)
m_dark = M("om_dark", (0.1, 0.09, 0.08), rough=0.8)


def limb(name, p1, p2, r, m, segs=12):
    a = Vector(p1); b = Vector(p2)
    d = b - a
    L = d.length
    obj = C.capsule(name, r, L + r * 0.8, tuple((a + b) * 0.5), m, segs=segs)
    obj.rotation_euler = d.normalized().to_track_quat('Z', 'Y').to_euler()
    return obj


parts = []
# chan + quan
for s in (-1, 1):
    parts.append(C.box("Sandal", (0.1, 0.25, 0.055), (s * 0.1, 0.04, 0.028), m_dark, bevel=0.012))
    parts.append(C.capsule("LowerLeg", 0.062, 0.46, (s * 0.1, 0.0, 0.3), m_pants, segs=12))
    parts.append(C.capsule("UpperLeg", 0.08, 0.42, (s * 0.1, 0.0, 0.68), m_pants, segs=12))
parts.append(C.sphere("Pelvis", 1.0, (0, 0.0, 0.88), m_pants, scale=(0.2, 0.14, 0.14)))
# than (hoi cong lung)
parts.append(C.capsule("Torso", 0.17, 0.6, (0, 0.02, 1.15), m_shirt, rot=(6, 0, 0), segs=14, scale=(1.12, 0.78, 1.0)))
parts.append(C.sphere("Shoulders", 1.0, (0, 0.015, 1.375), m_shirt, scale=(0.23, 0.13, 0.1)))
# tay phai (+X) cam gay
parts.append(limb("RUpperArm", (0.2, 0.01, 1.36), (0.24, 0.05, 1.1), 0.055, m_shirt))
parts.append(limb("RForeArm", (0.24, 0.05, 1.1), (0.25, 0.17, 0.93), 0.05, m_shirt))
parts.append(C.sphere("RHand", 0.048, (0.255, 0.175, 0.905), m_skin, scale=(1, 1.1, 1.15)))
# tay trai (-X) buong thong
parts.append(limb("LUpperArm", (-0.2, 0.01, 1.36), (-0.225, 0.03, 1.1), 0.055, m_shirt))
parts.append(limb("LForeArm", (-0.225, 0.03, 1.1), (-0.215, 0.07, 0.86), 0.048, m_shirt))
parts.append(C.sphere("LHand", 0.045, (-0.215, 0.075, 0.83), m_skin, scale=(0.9, 1.05, 1.25)))
# co
parts.append(C.cyl("Neck", 0.05, 0.12, (0, 0.015, 1.45), m_skin, verts=12))
# gay go
parts.append(C.cyl("Cane", 0.019, 1.04, (0.27, 0.19, 0.5), m_wood, rot=(4, 0, -3), verts=10))
parts.append(C.cyl("CaneTop", 0.019, 0.13, (0.325, 0.175, 0.985), m_wood, rot=(0, 86, 0), verts=10))
body = C.join(parts, "Body")

# ---- dau (rieng, goc o co)
head_parts = []
hx, hy, hz = 0.0, 0.03, 1.565
head_parts.append(C.sphere("Skull", 0.105, (hx, hy, hz), m_skin, scale=(0.94, 1.02, 1.16), segs=16, rings=10))
head_parts.append(C.sphere("EarL", 0.035, (hx - 0.1, hy, hz - 0.01), m_skin, scale=(0.45, 0.9, 1.2)))
head_parts.append(C.sphere("EarR", 0.035, (hx + 0.1, hy, hz - 0.01), m_skin, scale=(0.45, 0.9, 1.2)))
head_parts.append(C.sphere("HairBack", 0.108, (hx, hy - 0.012, hz + 0.022), m_hair, scale=(0.98, 1.0, 0.95)))
head_parts.append(C.sphere("Nose", 0.022, (hx, hy + 0.104, hz - 0.03), m_skin, scale=(0.8, 1.1, 1.25)))
head_parts.append(C.box("Mouth", (0.048, 0.012, 0.008), (hx, hy + 0.098, hz - 0.068), M("om_mouth", (0.35, 0.22, 0.18), rough=0.8)))
head_parts.append(C.sphere("Chin", 0.04, (hx, hy + 0.06, hz - 0.085), m_skin, scale=(1.0, 0.9, 0.7)))
# vai bit mat quấn quanh mat
band = C.cyl("Blindfold", 0.113, 0.06, (hx, hy, hz + 0.012), m_cloth, verts=18)
band.scale = (0.96, 1.05, 1.0)
head_parts.append(band)
head_parts.append(C.sphere("BlindfoldKnot", 0.032, (hx, hy - 0.105, hz + 0.01), m_cloth, scale=(1.2, 0.8, 1.0)))
head_parts.append(C.box("BlindfoldTail", (0.03, 0.012, 0.11), (hx + 0.02, hy - 0.112, hz - 0.035), m_cloth, rot=(18, 0, 8)))
head = C.join(head_parts, "Head")
C.set_origin(head, (0, 0.015, 1.45))

C.empty("MARK_HeadPivot", (0, 0.015, 1.45))
C.empty("MARK_HeadTop", (0, 0.03, 1.75))

C.save_blend("old_man.blend")
C.export_glb("old_man.glb")
print("OLD MAN ok", [o.name for o in bpy.data.objects])
