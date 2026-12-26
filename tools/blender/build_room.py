"""CANH 1 - CAN PHONG TRO (23:32). Dung trong Blender, xuat Assets/Models/room.glb"""
import bpy, math, sys
from mathutils import Vector
sys.path.insert(0, "/home/loopoen/game-3d/tools/blender")
import bl_common as C
M = C.mat
reset = C.reset

reset()
bpy.context.scene.world = bpy.data.worlds.new("W")
bpy.context.scene.world.use_nodes = True
try:
    bg = bpy.context.scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.02, 0.03, 0.06, 1)
    bg.inputs[1].default_value = 1.0
except Exception:
    pass

# ---------------- vat lieu
m_floor = M("floor", (1, 1, 1), tex="tex_floor_room.png", rough=0.7)
m_wall = M("wall", (1, 1, 1), tex="tex_wall_room.png", rough=0.95)
m_ceil = M("ceil", (0.82, 0.8, 0.74), rough=0.95)
m_wood = M("wood", (1, 1, 1), tex="tex_wood.png", rough=0.7)
m_wood_d = M("wood_dark", (0.25, 0.17, 0.11), rough=0.65)
m_sheet = M("sheet", (0.8, 0.78, 0.72), rough=0.95)
m_blanket = M("blanket", (0.3, 0.4, 0.48), rough=0.95)
m_pillow = M("pillow", (0.88, 0.86, 0.8), rough=0.95)
m_plastic = M("plastic_blue", (0.2, 0.36, 0.52), rough=0.45)
m_metal = M("metal", (0.62, 0.64, 0.66), rough=0.35, metal=0.8)
m_leather = M("leather", (0.36, 0.2, 0.12), rough=0.6)
m_black = M("black", (0.05, 0.05, 0.06), rough=0.5)
m_screen = M("screen", (0.5, 0.7, 0.95), emit=(0.55, 0.75, 1.0), emit_strength=2.5)
m_lampbulb = M("lampbulb", (1, 0.9, 0.7), emit=(1.0, 0.82, 0.55), emit_strength=4.0)
m_curtain = M("curtain", (0.6, 0.53, 0.42), rough=0.95)
m_white = M("white", (0.88, 0.88, 0.85), rough=0.7)
m_card = M("cardboard", (0.55, 0.42, 0.28), rough=0.9)
m_conc = M("concrete", (1, 1, 1), tex="tex_concrete.png", rough=0.9)
m_frame = M("frame", (0.16, 0.11, 0.08), rough=0.55)
m_emit_warm = M("emit_warm", (0.95, 0.8, 0.5), emit=(1.0, 0.78, 0.45), emit_strength=1.6)
m_emit_cool = M("emit_cool", (0.65, 0.8, 1.0), emit=(0.6, 0.8, 1.0), emit_strength=1.4)
m_door = M("door", (0.32, 0.24, 0.17), rough=0.6)
m_red = M("red_cloth", (0.5, 0.2, 0.2), rough=0.95)
m_jeans = M("jeans", (0.25, 0.32, 0.45), rough=0.9)

# ---------------- vo phong (X -2.1..2.1, Y -1.8..1.8, Z 0..2.7)
T = 0.12
C.box("Floor", (4.44, 3.84, 0.1), (0, 0, -0.05), m_floor, tile=1.4)
C.box("Ceiling", (4.44, 3.84, 0.1), (0, 0, 2.75), m_ceil)
C.box("Wall_N", (4.44, T, 2.7), (0, 1.86, 1.35), m_wall, tile=2.0)
C.box("Wall_W", (T, 3.84, 2.7), (-2.16, 0, 1.35), m_wall, tile=2.0)
# tuong Nam co cua (mo X 0.35..1.15, Z 0..2.05)
C.box("Wall_S_L", (2.57, T, 2.7), (-0.935, -1.86, 1.35), m_wall, tile=2.0)
C.box("Wall_S_R", (1.07, T, 2.7), (1.685, -1.86, 1.35), m_wall, tile=2.0)
C.box("Wall_S_Top", (0.8, T, 0.65), (0.75, -1.86, 2.375), m_wall, tile=2.0)
# tuong Dong co cua so (mo Y 0.45..1.55, Z 1.0..2.0)
C.box("Wall_E_N", (T, 0.67, 2.7), (2.16, 1.885, 1.35), m_wall, tile=2.0)
C.box("Wall_E_S", (T, 2.67, 2.7), (2.16, -0.885, 1.35), m_wall, tile=2.0)
C.box("Wall_E_Below", (T, 1.1, 1.0), (2.16, 1.0, 0.5), m_wall, tile=2.0)
C.box("Wall_E_Above", (T, 1.1, 0.7), (2.16, 1.0, 2.35), m_wall, tile=2.0)
# chan tuong (skirting)
C.box("Skirt_N", (4.2, 0.02, 0.1), (0, 1.795, 0.05), m_wood_d)
C.box("Skirt_W", (0.02, 3.6, 0.1), (-2.095, 0, 0.05), m_wood_d)
C.box("Skirt_S", (4.2, 0.02, 0.1), (0, -1.795, 0.05), m_wood_d)

# ---------------- cua chinh (Nam)
C.box("DoorFrame_L", (0.06, 0.16, 2.1), (0.33, -1.84, 1.05), m_wood_d)
C.box("DoorFrame_R", (0.06, 0.16, 2.1), (1.17, -1.84, 1.05), m_wood_d)
C.box("DoorFrame_T", (0.9, 0.16, 0.06), (0.75, -1.84, 2.08), m_wood_d)
C.box("DoorLeaf", (0.8, 0.045, 2.02), (0.75, -1.85, 1.01), m_door, bevel=0.006)
C.box("DoorPanel1", (0.56, 0.012, 0.78), (0.75, -1.825, 1.45), M("door_panel", (0.37, 0.28, 0.2), rough=0.6), bevel=0.004)
C.box("DoorPanel2", (0.56, 0.012, 0.5), (0.75, -1.825, 0.55), M("door_panel", (0.37, 0.28, 0.2), rough=0.6), bevel=0.004)
C.cyl("DoorHandle", 0.012, 0.13, (1.06, -1.81, 1.0), m_metal, rot=(90, 0, 0), verts=10)
C.box("DoorHandleB", (0.09, 0.02, 0.02), (1.02, -1.815, 1.0), m_metal)
C.box("DoorLatch", (0.05, 0.03, 0.07), (0.42, -1.82, 1.02), m_metal)
C.box("Doormat", (0.06, 0.36, 0.012), (0.28, -1.7, 0.006), m_red)  # tham nhua (dat doc canh cua)
C.box("Doormat2", (0.06, 0.36, 0.012), (0.38, -1.7, 0.006), m_red)
C.box("SlippersA", (0.1, 0.24, 0.03), (0.95, -1.55, 0.016), M("slipper", (0.2, 0.5, 0.55), rough=0.6), rot=(0, 0, 12), bevel=0.01)
C.box("SlippersB", (0.1, 0.24, 0.03), (0.82, -1.58, 0.016), M("slipper", (0.2, 0.5, 0.55), rough=0.6), rot=(0, 0, -6), bevel=0.01)

# ---------------- cua so (Dong) + song sat + rem
C.box("WinSill", (0.22, 1.2, 0.04), (2.1, 1.0, 0.985), m_white)
C.box("WinFrame_Top", (0.05, 1.12, 0.04), (2.17, 1.0, 1.99), m_metal)
C.box("WinFrame_Bot", (0.05, 1.12, 0.04), (2.17, 1.0, 1.01), m_metal)
C.box("WinFrame_L", (0.05, 0.04, 1.0), (2.17, 0.46, 1.5), m_metal)
C.box("WinFrame_R", (0.05, 0.04, 1.0), (2.17, 1.54, 1.5), m_metal)
for i, yy in enumerate([0.74, 1.0, 1.26]):
    C.cyl("Bar_%d" % i, 0.011, 1.0, (2.2, yy, 1.5), m_metal, verts=10)
C.cyl("CurtainRod", 0.013, 1.5, (2.07, 1.0, 2.1), m_metal, rot=(90, 0, 0), verts=10)
C.box("Curtain_L", (0.025, 0.42, 1.05), (2.08, 0.66, 1.56), m_curtain, bevel=0.008)
C.box("Curtain_R", (0.025, 0.3, 1.05), (2.08, 1.38, 1.56), m_curtain, bevel=0.008)
C.box("WindowsillBottle", (0.06, 0.06, 0.16), (2.06, 0.6, 1.085), M("glass_green", (0.25, 0.4, 0.3), rough=0.2), bevel=0.012)

# ---------------- con hem ngoai cua so
C.box("AlleyGround", (2.2, 9, 0.1), (3.25, 0.5, -0.08), m_conc, tile=1.6)
C.box("AlleyWall", (0.2, 9, 6), (4.1, 0.5, 2.5), m_conc, tile=2.2)
C.quad("AlleyWin1", 0.7, 0.6, (3.985, 1.15, 1.95), (90, 0, -90), m_emit_warm)
C.quad("AlleyWin2", 0.55, 0.5, (3.985, -0.5, 2.5), (90, 0, -90), m_emit_cool)
C.box("AlleyPipe", (0.06, 0.06, 6), (3.95, 0.2, 2.5), m_metal)
C.box("AlleyLedge", (0.3, 9, 0.1), (3.98, 0.5, 3.3), m_conc, tile=1.5)

# ---------------- giuong (goc trai)
bx, by = -1.6, 1.05
C.box("BedBase", (0.94, 1.95, 0.24), (bx, by, 0.2), m_wood, tile=0.9, bevel=0.01)
C.box("BedMattress", (0.9, 1.9, 0.17), (bx, by, 0.405), m_sheet, bevel=0.04)
C.box("BedBlanket", (0.94, 1.3, 0.08), (bx, by - 0.28, 0.52), m_blanket, bevel=0.035)
C.box("BedBlanketFold", (0.95, 0.2, 0.1), (bx, by + 0.32, 0.535), M("blanket_dark", (0.22, 0.3, 0.38), rough=0.95), bevel=0.04)
C.box("BedPillow", (0.58, 0.34, 0.11), (bx + 0.02, by + 0.72, 0.565), m_pillow, bevel=0.045)
C.box("BedHeadboard", (0.96, 0.05, 0.62), (bx, by + 0.985, 0.5), m_wood, tile=0.9, bevel=0.01)
# do duoi giuong / goc canh giuong
C.box("PlasticBox", (0.5, 0.38, 0.26), (-1.35, 0.18, 0.13), M("plastic_grey", (0.55, 0.57, 0.58), rough=0.5), bevel=0.02)
C.box("BoxLid", (0.53, 0.41, 0.04), (-1.35, 0.18, 0.28), M("plastic_red", (0.5, 0.22, 0.2), rough=0.5), bevel=0.015)
C.box("Stool", (0.3, 0.3, 0.04), (-0.95, 0.25, 0.4), m_plastic, bevel=0.01)
for sx in (-0.12, 0.12):
    for sy in (-0.12, 0.12):
        C.box("StoolLeg", (0.035, 0.035, 0.4), (-0.95 + sx, 0.25 + sy, 0.2), m_plastic)
C.box("Hanger", (0.42, 0.6, 0.02), (-1.6, 0.15, 0.52), m_jeans, rot=(0, 0, 5))

# ---------------- tu quan ao (gan cua, goc Tay Nam)
wx, wy = -1.45, -1.5
C.box("Wardrobe", (1.0, 0.58, 1.95), (wx, wy, 0.975), m_wood, tile=1.1, bevel=0.012)
C.box("WardrobeTop", (0.9, 0.42, 0.26), (wx - 0.02, wy - 0.02, 2.08), m_card, bevel=0.01)
C.box("WardrobeDoorL", (0.47, 0.025, 1.82), (wx - 0.24, wy + 0.3, 1.0), M("wardrobe_door", (0.36, 0.27, 0.19), rough=0.55), bevel=0.008)
C.box("WardrobeDoorR", (0.47, 0.025, 1.82), (wx + 0.24, wy + 0.3, 1.0), M("wardrobe_door", (0.36, 0.27, 0.19), rough=0.55), bevel=0.008)
C.box("WardrobeMirror", (0.26, 0.01, 0.95), (wx + 0.24, wy + 0.316, 1.22), M("mirror", (0.5, 0.56, 0.62), rough=0.08, metal=0.9), bevel=0.004)
C.cyl("WardrobeHandleL", 0.012, 0.14, (wx - 0.03, wy + 0.325, 1.0), m_metal, verts=10)
C.cyl("WardrobeHandleR", 0.012, 0.14, (wx + 0.04, wy + 0.325, 1.0), m_metal, verts=10)

# ---------------- ban lam viec + ghe (ben phai, duoi cua so)
dx, dy = 1.775, 0.975
C.box("DeskTop", (0.65, 1.55, 0.04), (dx, dy, 0.73), m_wood, tile=0.9, bevel=0.008)
C.box("DeskSideA", (0.6, 0.035, 0.71), (dx, dy - 0.74, 0.355), m_wood_d)
C.box("DeskSideB", (0.6, 0.035, 0.71), (dx, dy + 0.74, 0.355), m_wood_d)
C.box("DeskBack", (0.03, 1.45, 0.5), (2.07, dy, 0.5), m_wood_d)
C.box("DeskDrawer", (0.5, 0.42, 0.13), (dx - 0.03, dy - 0.42, 0.635), m_wood_d, bevel=0.01)
C.box("DeskDrawerHandle", (0.03, 0.12, 0.02), (dx - 0.3, dy - 0.42, 0.635), m_metal)
# do tren ban
C.box("Laptop", (0.34, 0.24, 0.022), (dx + 0.05, dy - 0.6, 0.762), M("laptop", (0.55, 0.57, 0.6), rough=0.35, metal=0.6), rot=(0, 0, -6), bevel=0.008)
C.box("Mug", (0.07, 0.07, 0.09), (dx - 0.2, dy - 0.42, 0.795), M("mug", (0.72, 0.3, 0.25), rough=0.3), bevel=0.02)
C.cyl("WaterBottle", 0.035, 0.2, (dx + 0.2, dy - 0.66, 0.85), M("water", (0.6, 0.75, 0.85), rough=0.1), verts=12)
C.cyl("BookStack1", 0.0, 0.0, (0, 0, -5), m_white)  # placeholder removed below
bpy.data.objects.remove(bpy.data.objects["BookStack1"], do_unlink=True)
C.box("BookA", (0.2, 0.28, 0.035), (dx + 0.1, dy - 0.2, 0.767), M("book_a", (0.3, 0.42, 0.5), rough=0.7), rot=(0, 0, 14))
C.box("BookB", (0.18, 0.26, 0.03), (dx + 0.1, dy - 0.2, 0.8), M("book_b", (0.6, 0.5, 0.3), rough=0.7), rot=(0, 0, 4))
# den ban
lx, ly = 1.93, 1.6
C.cyl("LampBase", 0.075, 0.02, (lx, ly, 0.76), m_black, verts=20)
C.cyl("LampArm", 0.012, 0.42, (lx, ly, 0.96), m_black, rot=(18, 0, 0), verts=10)
C.cyl("LampShade", 0.09, 0.12, (lx, ly - 0.15, 1.17), M("lamp_shade", (0.15, 0.2, 0.3), rough=0.4), rot=(60, 0, 0), r2=0.035, verts=16)
C.sphere("LampBulb", 0.028, (lx, ly - 0.185, 1.135), m_lampbulb, segs=10, rings=6)
# giay to
C.quad("PaperBill", 0.21, 0.279, (1.7, 1.38, 0.7525), (0, 0, 7), M("p_bill", (1, 1, 1), tex="doc_bill.png", rough=0.9))
C.quad("PaperNotice", 0.21, 0.279, (1.86, 1.3, 0.7535), (0, 0, -11), M("p_notice", (1, 1, 1), tex="doc_notice.png", rough=0.9))
C.quad("PaperWork", 0.21, 0.279, (1.83, 0.32, 0.7525), (0, 0, -4), M("p_work", (1, 1, 1), tex="doc_work.png", rough=0.9))
C.quad("PaperWork2", 0.21, 0.279, (1.85, 0.36, 0.7535), (0, 0, 5), M("p_work", (1, 1, 1), tex="doc_work.png", rough=0.9))
# vi tien
C.box("Wallet", (0.115, 0.095, 0.022), (1.58, 1.2, 0.762), m_leather, rot=(0, 0, -14), bevel=0.006)
C.box("WalletFlap", (0.1, 0.03, 0.012), (1.585, 1.228, 0.775), m_leather, rot=(0, 0, -14), bevel=0.005)
# dien thoai
phx, phy = 1.6, 0.95
C.box("Phone", (0.075, 0.155, 0.01), (phx, phy, 0.757), m_black, rot=(0, 0, 18), bevel=0.004)
C.quad("PhoneScreen", 0.066, 0.142, (phx, phy, 0.7626), (0, 0, 18), m_screen)
C.cyl("PhoneCharger", 0.008, 0.5, (phx + 0.12, phy - 0.15, 0.76), m_white, rot=(0, 90, 0), verts=6)

# ghe nhua truoc ban
cx, cy = 1.02, 0.95
C.box("ChairSeat", (0.42, 0.42, 0.04), (cx, cy, 0.45), m_plastic, bevel=0.015)
C.box("ChairBack", (0.05, 0.42, 0.4), (cx - 0.2, cy, 0.7), m_plastic, bevel=0.015)
for sx in (-0.17, 0.17):
    for sy in (-0.17, 0.17):
        C.box("ChairLeg", (0.035, 0.035, 0.45), (cx + sx - 0.01, cy + sy, 0.225), m_plastic)

# ---------------- quat dung
fx, fy = -0.45, 1.2
hx, hy, hz = fx + 0.04, fy, 1.28
C.cyl("FanBase", 0.17, 0.045, (fx, fy, 0.024), m_plastic, verts=24)
C.cyl("FanPole", 0.02, 1.05, (fx, fy, 0.56), m_metal, verts=12)
C.cyl("FanNeck", 0.055, 0.16, (fx + 0.02, fy, hz), M("fan_body", (0.75, 0.77, 0.78), rough=0.4), rot=(0, 90, 0), verts=18)
# long quat: 2 vong + nan
import bmesh
def torus(name, R, r, loc, rot, m, seg=28, ring=8):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=ring, location=loc, rotation=[math.radians(a) for a in rot])
    o = bpy.context.view_layer.objects.active
    o.name = name
    o.data.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    return o
torus("FanCageOuter", 0.2, 0.009, (hx + 0.045, hy, hz), (0, 90, 0), m_metal)
torus("FanCageInner", 0.13, 0.006, (hx + 0.085, hy, hz), (0, 90, 0), m_metal)
torus("FanCageFront", 0.2, 0.007, (hx + 0.125, hy, hz), (0, 90, 0), m_metal)
for k in range(8):
    a = k * math.pi / 4
    C.cyl("FanSpoke_%d" % k, 0.004, 0.2, (hx + 0.085, hy + 0.1 * math.sin(a), hz + 0.1 * math.cos(a)), m_metal, rot=(math.degrees(a), 0, 90), verts=6)
# canh quat (quay duoc trong Godot quanh truc X)
blades = []
for k in range(3):
    ang = math.radians(k * 120)
    d = 0.14
    blades.append(C.box("Blade_%d" % k, (0.006, 0.09, 0.25), (hx + 0.055, hy - d * math.sin(ang), hz + d * math.cos(ang)), M("fan_blade", (0.6, 0.72, 0.8), rough=0.4), rot=(math.degrees(ang), 0, 0)))
hub = C.cyl("FanHub", 0.035, 0.04, (hx + 0.055, hy, hz), m_metal, rot=(0, 90, 0), verts=14)
blades.append(hub)
fb = C.join(blades, "FanBlades")
C.set_origin(fb, (hx + 0.055, hy, hz))

# ---------------- anh gia dinh tren tuong Bac
px, pz = -0.35, 1.62
C.box("PhotoFrame", (0.58, 0.03, 0.45), (px, 1.785, pz), m_frame, bevel=0.006)
C.quad("PhotoMat", 0.52, 0.39, (px, 1.769, pz), (90, 0, 0), m_white)
C.img_plane("PhotoFamily", 0.48, 0.36, (px, 1.767, pz), (90, 0, 0), "doc_photo_family.png")
C.box("PhotoNail", (0.02, 0.01, 0.02), (px, 1.77, pz + 0.25), m_metal)

# ---------------- lich treo tuong Tay + do lang vat
C.img_plane("Calendar", 0.34, 0.438, (-2.092, -0.35, 1.5), (90, 0, 90), "doc_calendar.png")
C.box("CalendarNail", (0.015, 0.015, 0.015), (-2.095, -0.35, 1.73), m_metal)
# den tran
C.cyl("CeilCord", 0.006, 0.16, (0, 0, 2.62), m_black, verts=6)
C.sphere("CeilBulb", 0.045, (0, 0, 2.5), M("bulb_off", (0.85, 0.85, 0.8), emit=(1.0, 0.85, 0.6), emit_strength=0.6), segs=12, rings=8)
# moc ao + quan ao treo gan cua
C.box("HookBoard", (0.7, 0.03, 0.08), (1.62, -1.79, 1.72), m_wood_d)
for i, hx2 in enumerate([1.4, 1.62, 1.84]):
    C.cyl("Hook_%d" % i, 0.008, 0.06, (hx2, -1.76, 1.7), m_metal, rot=(90, 0, 0), verts=6)
C.box("HangShirt", (0.34, 0.03, 0.52), (1.62, -1.75, 1.42), M("shirt_white", (0.8, 0.8, 0.76), rough=0.95), bevel=0.012)
C.box("HangJacket", (0.3, 0.05, 0.56), (1.4, -1.74, 1.4), m_jeans, bevel=0.015)
C.box("HangTowel", (0.26, 0.025, 0.44), (1.84, -1.75, 1.46), M("towel", (0.72, 0.5, 0.45), rough=0.95), bevel=0.01)
# ba lo gan cua
C.box("Backpack", (0.3, 0.2, 0.42), (1.68, -1.62, 0.22), M("backpack", (0.2, 0.24, 0.32), rough=0.85), bevel=0.05)
C.box("BackpackPocket", (0.22, 0.05, 0.18), (1.68, -1.51, 0.16), M("backpack", (0.2, 0.24, 0.32), rough=0.85), bevel=0.02)
# thung rac
C.cyl("TrashBin", 0.13, 0.3, (1.25, 1.62, 0.15), M("bin", (0.35, 0.5, 0.45), rough=0.5), r2=0.15, verts=16)
# chen bat huong? khong. Them hop giay va chong sach tren tu
C.box("BoxUnderDesk", (0.4, 0.32, 0.3), (1.8, 1.55, 0.16), m_card, rot=(0, 0, 6), bevel=0.01)
C.box("TinyPlant", (0.09, 0.09, 0.1), (1.5, 1.68, 0.8), M("pot", (0.6, 0.35, 0.25), rough=0.8), bevel=0.015)
C.sphere("PlantLeaf", 0.075, (1.5, 1.68, 0.9), M("leaf", (0.2, 0.42, 0.22), rough=0.8), segs=10, rings=6)

# ---------------- marker
mk = C.empty
mk("MARK_Start", (0.72, -1.05, 0.0))
mk("MARK_Door", (0.75, -1.82, 1.05))
mk("MARK_DoorHint", (0.75, -1.5, 0.0))
mk("MARK_Wardrobe", (-1.45, -1.18, 1.05))
mk("MARK_Bed", (-1.6, 1.0, 0.62))
mk("MARK_Window", (2.05, 1.0, 1.5))
mk("MARK_WindowOut", (3.0, 1.05, 1.5))
mk("MARK_Photo", (-0.35, 1.74, 1.62))
mk("MARK_Phone", (1.6, 0.95, 0.77))
mk("MARK_Bill", (1.7, 1.38, 0.765))
mk("MARK_Notice", (1.86, 1.3, 0.765))
mk("MARK_Wallet", (1.58, 1.2, 0.77))
mk("MARK_WorkPapers", (1.84, 0.34, 0.765))
mk("MARK_DeskLamp", (1.9, 1.42, 1.18))
mk("MARK_FanHead", (hx, hy, hz))
mk("MARK_CeilLamp", (0, 0, 2.45))

# ---------------- den xem truoc (khong xuat)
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
light("P_DeskLamp", 'POINT', (1.9, 1.4, 1.22), 45, (1.0, 0.78, 0.5))
light("P_Window", 'AREA', (2.3, 1.0, 1.7), 60, (0.55, 0.7, 1.0), rot=(0, 90, 0), size=1.0)
light("P_Ceil", 'POINT', (0, 0, 2.3), 12, (1.0, 0.85, 0.65))
cam = bpy.data.cameras.new("P_Cam"); cam.lens = 20
co = bpy.data.objects.new("P_Cam", cam)
bpy.context.scene.collection.objects.link(co)
co.location = (0.72, -1.05, 1.58)
d = Vector((0.2, 1.6, 0.95)) - Vector(co.location)
co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
bpy.context.scene.camera = co

C.save_blend("room.blend")
C.export_glb("room.glb")
print("ROOM objects:", len(bpy.data.objects))
