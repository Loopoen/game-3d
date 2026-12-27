"""CANH 1 - CAN PHONG TRO (23:32). Dung trong Blender, xuat Assets/Models/room.glb
Ban nang cap: vat lieu PBR (albedo + normal map), dado son xanh, kinh cua so, rem nep gap,
laptop mo, day sac, o dien, bat mi, chieu coi, vet o tuong..."""
import bpy, bmesh, math, sys, random
from mathutils import Vector, Euler, Matrix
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

# ---------------- vat lieu (albedo + normal map)
m_floor = M("floor", (1, 1, 1), tex="room_floor.png", nrm="room_floor_n.png", rough=0.30, spec=0.55, nrm_strength=0.9)
m_wall = M("wall", (1, 1, 1), tex="room_wall.png", nrm="room_wall_n.png", rough=0.95, nrm_strength=0.28)
m_wall_low = M("wall_low", (1, 1, 1), tex="room_wall_low.png", nrm="room_wall_low_n.png", rough=0.55, spec=0.4, nrm_strength=0.3)
m_ceil = M("ceil", (1, 1, 1), tex="room_ceiling.png", nrm="room_ceiling_n.png", rough=0.95, nrm_strength=0.3)
m_wood = M("wood", (1, 1, 1), tex="room_wood.png", nrm="room_wood_n.png", rough=0.58, nrm_strength=0.7)
m_wood_d = M("wood_dark", (0.22, 0.15, 0.10), rough=0.6)
m_sheet = M("sheet", (1, 1, 1), tex="room_sheet.png", nrm="room_sheet_n.png", rough=0.9, nrm_strength=0.6)
m_blanket = M("blanket", (1, 1, 1), tex="room_blanket.png", nrm="room_blanket_n.png", rough=0.95, nrm_strength=0.85)
m_pillow = M("pillow", (1, 1, 1), tex="room_sheet.png", nrm="room_sheet_n.png", rough=0.95, nrm_strength=0.7)
m_curtain = M("curtain", (1, 1, 1), tex="room_curtain.png", nrm="room_curtain_n.png", rough=0.92, nrm_strength=0.45)
m_door = M("door", (1, 1, 1), tex="room_door.png", nrm="room_door_n.png", rough=0.55, nrm_strength=0.6)
m_door_panel = M("door_panel", (1, 1, 1), tex="room_door.png", nrm="room_door_n.png", rough=0.58, nrm_strength=0.6)
m_woodf = M("wood_floor", (1, 1, 1), tex="room_wood.png", nrm="room_wood_n.png", rough=0.55)
m_glass = M("glass", (1, 1, 1), tex="room_glass.png", rough=0.06, spec=0.7, tex_alpha=True)
m_mat = M("chieu_mat", (1, 1, 1), tex="room_mat.png", nrm="room_mat_n.png", rough=0.85, nrm_strength=0.55)
m_stain = M("stain", (1, 1, 1), tex="room_stain.png", rough=0.95, tex_alpha=True)
m_laptop_scr = M("laptop_scr", (1, 1, 1), tex="room_laptop_screen.png", emit=(1, 1, 1), emit_strength=1.0, emit_tex=True, rough=0.25)
m_plastic = M("plastic_blue", (0.2, 0.36, 0.52), rough=0.45)
m_metal = M("metal", (0.62, 0.64, 0.66), rough=0.35, metal=0.8)
m_leather = M("leather", (0.36, 0.2, 0.12), rough=0.6)
m_black = M("black", (0.05, 0.05, 0.06), rough=0.5)
m_screen = M("screen", (0.5, 0.7, 0.95), emit=(0.55, 0.75, 1.0), emit_strength=2.5)
m_lampbulb = M("lampbulb", (1, 0.9, 0.7), emit=(1.0, 0.82, 0.55), emit_strength=4.5)
m_white = M("white", (0.86, 0.86, 0.82), rough=0.55)
m_card = M("cardboard", (0.55, 0.42, 0.28), rough=0.9)
m_conc = M("concrete", (1, 1, 1), tex="tex_concrete.png", rough=0.9)
m_frame = M("frame", (0.16, 0.11, 0.08), rough=0.55)
m_emit_warm = M("emit_warm", (0.95, 0.8, 0.5), emit=(1.0, 0.78, 0.45), emit_strength=1.6)
m_emit_cool = M("emit_cool", (0.65, 0.8, 1.0), emit=(0.6, 0.8, 1.0), emit_strength=1.4)
m_red = M("red_cloth", (0.5, 0.2, 0.2), rough=0.95)
m_jeans = M("jeans", (0.25, 0.32, 0.45), rough=0.9)
m_ceramic = M("ceramic", (0.86, 0.86, 0.82), rough=0.22, spec=0.6)
m_soup = M("soup", (0.55, 0.36, 0.16), rough=0.12)
m_ps = M("powerstrip", (0.80, 0.78, 0.72), rough=0.45)
m_laptop_body = M("laptop_body", (0.42, 0.44, 0.47), rough=0.35, metal=0.6)
m_cable_w = M("cable_white", (0.82, 0.82, 0.78), rough=0.5)
m_cable_b = M("cable_black", (0.05, 0.05, 0.055), rough=0.55)
m_chair = M("chair_plastic", (0.11, 0.25, 0.5), rough=0.3, spec=0.55)
m_chair_slot = M("chair_slot", (0.055, 0.12, 0.24), rough=0.45)
m_mug = M("mug", (1, 1, 1), tex="room_mug.png", rough=0.18, spec=0.6)
m_mug_rim = M("mug_rim", (0.1, 0.24, 0.52), rough=0.18, spec=0.6)
m_bowl = M("bowl", (1, 1, 1), tex="room_bowl.png", rough=0.16, spec=0.6)
m_bottle = M("bottle", (0.72, 0.84, 0.92), rough=0.05, alpha=0.28, spec=0.8)
m_bottle_label = M("bottle_label", (1, 1, 1), tex="room_water_label.png", rough=0.4)
m_bottle_cap = M("bottle_cap", (0.08, 0.26, 0.6), rough=0.35)
m_pages = M("pages", (0.84, 0.82, 0.75), rough=0.9)
m_book_a_cov = M("book_a_cov", (0.13, 0.26, 0.38), rough=0.6)
m_book_b_cov = M("book_b_cov", (0.56, 0.42, 0.24), rough=0.6)
m_phone_scr = M("phone_scr", (1, 1, 1), tex="room_phone_screen.png", emit=(1, 1, 1), emit_strength=1.25, emit_tex=True, rough=0.12)
m_phone_case = M("phone_case", (0.06, 0.09, 0.14), rough=0.45)
m_coffee = M("coffee", (0.17, 0.09, 0.05), rough=0.08)
m_chopstick = M("chopstick", (0.62, 0.45, 0.26), rough=0.5)
m_noodle = M("noodle", (0.86, 0.77, 0.48), rough=0.45)
m_onion = M("onion", (0.3, 0.55, 0.25), rough=0.6)
m_key = M("keycap", (0.06, 0.06, 0.07), rough=0.5)
m_trackpad = M("trackpad", (0.34, 0.36, 0.39), rough=0.2, metal=0.5)
m_pen = M("pen", (0.1, 0.28, 0.62), rough=0.35)
m_cactus = M("cactus", (0.2, 0.42, 0.24), rough=0.75)
m_soil = M("soil", (0.12, 0.09, 0.07), rough=0.95)
# --- vai ao quan, dep, hanh lang
m_cloth_shirt = M("cloth_shirt", (1, 1, 1), tex="room_cloth_shirt.png", nrm="room_cloth_shirt_n.png", rough=0.92, nrm_strength=0.55)
m_cloth_jacket = M("cloth_jacket", (1, 1, 1), tex="room_cloth_jacket.png", nrm="room_cloth_jacket_n.png", rough=0.88, nrm_strength=0.75)
m_cloth_towel = M("cloth_towel", (1, 1, 1), tex="room_cloth_towel.png", nrm="room_cloth_towel_n.png", rough=0.97, nrm_strength=0.9)
m_button = M("button", (0.86, 0.86, 0.80), rough=0.25, spec=0.6)
m_hanger_pl = M("hanger_plastic", (0.07, 0.075, 0.08), rough=0.38)
m_slipper_sole = M("slipper_sole", (0.10, 0.30, 0.34), rough=0.55)
m_slipper_top = M("slipper_top", (1, 1, 1), tex="room_slipper.png", nrm="room_slipper_n.png", rough=0.5, nrm_strength=0.4)
m_slipper_strap = M("slipper_strap", (0.13, 0.38, 0.44), rough=0.42)
m_corr_floor = M("corr_floor", (1, 1, 1), tex="room_floor.png", nrm="room_floor_n.png", rough=0.42, spec=0.5, nrm_strength=0.9)
m_corr_ceil = M("corr_ceil", (1, 1, 1), tex="room_ceiling.png", nrm="room_ceiling_n.png", rough=0.95, nrm_strength=0.3)
m_ext = M("ext_plaster", (1, 1, 1), tex="room_wall.png", nrm="room_wall_n.png", rough=0.95, nrm_strength=0.3)
m_rail = M("rail_metal", (0.12, 0.13, 0.14), rough=0.45, metal=0.7)
m_tube = M("tube_light", (0.85, 0.93, 1.0), emit=(0.70, 0.86, 1.0), emit_strength=3.4)
m_meter_glass = M("meter_glass", (0.05, 0.07, 0.08), rough=0.08, spec=0.7)
m_far = M("far_building", (0.55, 0.57, 0.60), tex="tex_concrete.png", rough=0.95)

# ---------------- vo phong (X -2.1..2.1, Y -1.8..1.8, Z 0..2.7)
T = 0.12
C.box("Floor", (4.44, 3.84, 0.1), (0, 0, -0.05), m_floor, tile=1.6)
C.box("Ceiling", (4.44, 3.84, 0.1), (0, 0, 2.75), m_ceil, tile=1.8)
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

# ---------------- chan tuong + dado son xanh thap (0.1..1.0 m)
C.box("Skirt_N", (4.2, 0.022, 0.1), (0, 1.793, 0.05), m_wood_d)
C.box("Skirt_W", (0.022, 3.6, 0.1), (-2.093, 0, 0.05), m_wood_d)
C.box("Skirt_S", (4.2, 0.022, 0.1), (0, -1.793, 0.05), m_wood_d)
C.box("Skirt_E", (0.022, 3.6, 0.1), (2.093, 0, 0.05), m_wood_d)
HD = 0.9
CZ = 0.55
C.box("Dado_N", (4.2, 0.008, HD), (0, 1.796, CZ), m_wall_low, tile=1.5)
C.box("Dado_W", (0.008, 3.6, HD), (-2.096, 0, CZ), m_wall_low, tile=1.5)
C.box("Dado_S_L", (2.40, 0.008, HD), (-0.90, -1.796, CZ), m_wall_low, tile=1.5)
C.box("Dado_S_R", (0.90, 0.008, HD), (1.65, -1.796, CZ), m_wall_low, tile=1.5)
C.box("Dado_E_S", (0.008, 2.24, HD), (2.096, -0.68, CZ), m_wall_low, tile=1.5)
C.box("Dado_E_N", (0.008, 0.24, HD), (2.096, 1.68, CZ), m_wall_low, tile=1.5)
C.box("Dado_E_Under", (0.008, 1.10, 0.88), (2.096, 1.0, 0.54), m_wall_low, tile=1.5)
# duong chi son ngan cach dado / tuong tren
C.box("DadoLine_N", (4.2, 0.012, 0.022), (0, 1.794, 1.005), m_white)
C.box("DadoLine_W", (0.012, 3.6, 0.022), (-2.094, 0, 1.005), m_white)
C.box("DadoLine_S_L", (2.40, 0.012, 0.022), (-0.90, -1.794, 1.005), m_white)
C.box("DadoLine_S_R", (0.90, 0.012, 0.022), (1.65, -1.794, 1.005), m_white)
C.box("DadoLine_E_S", (0.012, 2.24, 0.022), (2.094, -0.68, 1.005), m_white)
C.box("DadoLine_E_N", (0.012, 0.24, 0.022), (2.094, 1.68, 1.005), m_white)

# ---------------- vet o vang / moc tuong (decal RGBA sat tuong)
C.quad("DampStain_N", 1.25, 0.8, (1.1, 1.7972, 2.3), (90, 0, 0), m_stain)
C.quad("DampStain_W", 1.0, 0.75, (-2.0972, 0.95, 2.32), (90, 0, 90), m_stain)
C.quad("DampStain_S", 0.95, 0.6, (1.55, -1.7972, 2.36), (90, 0, 180), m_stain)
C.quad("DampStain_E", 0.85, 0.55, (2.0972, -0.95, 2.36), (90, 0, -90), m_stain)
C.quad("DampStain_N2", 0.7, 0.5, (-1.95, 1.7972, 0.45), (90, 0, 0), m_stain)

# ---------------- cua chinh (Nam) - chua khe ho sang duoi canh cua (cao 0.015)
C.box("DoorFrame_L", (0.06, 0.16, 2.1), (0.33, -1.84, 1.05), m_wood_d, bevel=0.008)
C.box("DoorFrame_R", (0.06, 0.16, 2.1), (1.17, -1.84, 1.05), m_wood_d, bevel=0.008)
C.box("DoorFrame_T", (0.9, 0.16, 0.06), (0.75, -1.84, 2.08), m_wood_d, bevel=0.008)
C.box("DoorLeaf", (0.8, 0.045, 1.985), (0.75, -1.85, 1.0075), m_door, tile=1.1, bevel=0.006)
C.box("DoorPanel1", (0.56, 0.012, 0.78), (0.75, -1.825, 1.45), m_door_panel, tile=1.0, bevel=0.004)
C.box("DoorPanel2", (0.56, 0.012, 0.5), (0.75, -1.825, 0.58), m_door_panel, tile=1.0, bevel=0.004)
C.box("DoorPanel3", (0.56, 0.012, 0.2), (0.75, -1.825, 0.2), m_door_panel, tile=1.0, bevel=0.004)
C.cyl("DoorHandle", 0.012, 0.13, (1.06, -1.81, 1.0), m_metal, rot=(90, 0, 0), verts=10)
C.box("DoorHandleB", (0.09, 0.02, 0.02), (1.02, -1.815, 1.0), m_metal, bevel=0.004)
C.box("DoorHandlePlate", (0.045, 0.006, 0.16), (1.06, -1.824, 1.0), m_metal, bevel=0.004)
C.box("DoorLatch", (0.05, 0.03, 0.07), (0.42, -1.82, 1.02), m_metal)
for hz in (0.35, 1.15, 1.85):
    C.cyl("DoorHinge_%d" % int(hz * 100), 0.011, 0.1, (0.36, -1.872, hz), m_metal, verts=10)
# tha trong nha (khe ho sang duoi cua)
C.box("DoorGapGlow", (0.78, 0.004, 0.014), (0.75, -1.826, 0.008), M("emit_gap", (0.7, 0.8, 1.0), emit=(0.66, 0.8, 1.0), emit_strength=2.6))
C.box("Doormat", (0.06, 0.36, 0.012), (0.28, -1.7, 0.006), m_red)
C.box("Doormat2", (0.06, 0.36, 0.012), (0.38, -1.7, 0.006), m_red)
# (dep le: xem flipflop() o duoi)

# ---------------- cua so (Dong) + song sat + kinh + rem
C.box("WinSill", (0.22, 1.2, 0.04), (2.1, 1.0, 0.985), m_white, bevel=0.006)
C.box("WinFrame_Top", (0.05, 1.12, 0.04), (2.17, 1.0, 1.99), m_metal)
C.box("WinFrame_Bot", (0.05, 1.12, 0.04), (2.17, 1.0, 1.01), m_metal)
C.box("WinFrame_L", (0.05, 0.04, 1.0), (2.17, 0.46, 1.5), m_metal)
C.box("WinFrame_R", (0.05, 0.04, 1.0), (2.17, 1.54, 1.5), m_metal)
C.box("WinMullion", (0.045, 0.035, 1.0), (2.17, 1.0, 1.5), m_metal)
for i, yy in enumerate([0.74, 1.26]):
    C.cyl("Bar_%d" % i, 0.011, 1.0, (2.2, yy, 1.5), m_metal, verts=10)
# kinh 2 canh (RGBA vet mua)
C.quad("WinGlass_L", 0.515, 0.95, (2.212, 0.735, 1.5), (90, 0, -90), m_glass)
C.quad("WinGlass_R", 0.515, 0.95, (2.212, 1.265, 1.5), (90, 0, -90), m_glass)
C.cyl("CurtainRod", 0.013, 1.5, (2.07, 1.0, 2.1), m_metal, rot=(90, 0, 0), verts=10)
C.sphere("CurtainRodEndL", 0.028, (2.07, 0.25, 2.1), m_metal, segs=10, rings=6)
C.sphere("CurtainRodEndR", 0.028, (2.07, 1.75, 2.1), m_metal, segs=10, rings=6)
C.box("WindowsillBottle", (0.06, 0.06, 0.16), (2.06, 0.6, 1.085), M("glass_green", (0.25, 0.4, 0.3), rough=0.15), bevel=0.012)


def torus(name, R, r, loc, rot, m, seg=28, ring=8):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=ring,
                                     location=loc, rotation=[math.radians(a) for a in rot])
    o = bpy.context.view_layer.objects.active
    o.name = name
    o.data.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    return o


def pleated_curtain(name, y0, y1, x, z0, z1, pleats, amp, m, seed, nz=16):
    """Rem vai co nep gap (luoi mem, uon theo sin) trong mat phang YZ tai X=x."""
    rng = random.Random(seed)
    ph = rng.uniform(0, 6.28)
    nx = pleats * 10
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    grid = []
    width = y1 - y0
    height = z1 - z0
    for j in range(nz + 1):
        tz = j / nz
        z = z0 + height * tz
        row = []
        for i in range(nx + 1):
            tx = i / nx
            y = y0 + width * tx
            a = amp * (0.45 + 0.75 * (1.0 - tz))
            dx = a * math.sin(tx * pleats * 2 * math.pi + ph + 0.35 * math.sin(tz * 3.1 + tx * 5.0))
            dx += 0.006 * math.sin(tz * 5.0 + tx * 11.0 + ph)
            row.append(bm.verts.new((x + dx, y, z)))
        grid.append(row)
    for j in range(nz):
        for i in range(nx):
            f = bm.faces.new([grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]])
            uvs = [(i / nx, 1 - j / nz), ((i + 1) / nx, 1 - j / nz), ((i + 1) / nx, 1 - (j + 1) / nz), (i / nx, 1 - (j + 1) / nz)]
            for l, t in zip(f.loops, uvs):
                l[uv].uv = (t[0] * width / 0.5, t[1] * height / 0.5)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.use_smooth = True
    mod = ob.modifiers.new("sol", 'SOLIDIFY')
    mod.thickness = 0.006
    mod.offset = 0.0
    return ob


pleated_curtain("Curtain_L", 0.40, 0.87, 2.07, 1.02, 2.09, 4, 0.032, m_curtain, 11)
pleated_curtain("Curtain_R", 1.33, 1.63, 2.07, 1.02, 2.09, 3, 0.022, m_curtain, 12)
for k, cy in enumerate([0.43, 0.56, 0.70, 0.84, 1.36, 1.50, 1.60]):
    torus("CurtainRing_%d" % k, 0.026, 0.004, (2.07, cy, 2.1), (0, 90, 0), m_metal, seg=14, ring=5)

# ---------------- con hem ngoai cua so
C.box("AlleyGround", (2.2, 9, 0.1), (3.25, 0.5, -0.08), m_conc, tile=1.6)
C.box("AlleyWall", (0.2, 9, 6), (4.1, 0.5, 2.5), m_conc, tile=2.2)
C.img_plane("AlleyWin1", 0.7, 0.6, (3.985, 1.15, 1.95), (90, 0, -90), "room_window_glow.png", emit=1.8, rough=0.9)
C.quad("AlleyWin2", 0.55, 0.5, (3.985, -0.5, 2.5), (90, 0, -90), m_emit_cool)
C.img_plane("AlleyWin3", 0.55, 0.5, (3.985, 2.1, 2.7), (90, 0, -90), "room_window_glow.png", emit=1.0, rough=0.9)
C.box("AlleyPipe", (0.06, 0.06, 6), (3.95, 0.2, 2.5), m_metal)
C.box("AlleyLedge", (0.3, 9, 0.1), (3.98, 0.5, 3.3), m_conc, tile=1.5)
C.box("AlleyDrain", (0.06, 9, 0.02), (2.3, 0.5, 0.03), m_black)

# ---------------- giuong (goc trai)
bx, by = -1.6, 1.05
C.box("BedBase", (0.94, 1.95, 0.24), (bx, by, 0.2), m_wood, tile=0.9, bevel=0.012)
C.box("BedMattress", (0.9, 1.9, 0.17), (bx, by, 0.405), m_sheet, tile=0.7, bevel=0.045)
C.box("BedBlanket", (0.94, 1.3, 0.08), (bx, by - 0.28, 0.52), m_blanket, tile=0.5, bevel=0.035)
C.box("BedBlanketDrape", (0.035, 1.3, 0.27), (bx + 0.475, by - 0.28, 0.405), m_blanket, tile=0.5, bevel=0.012)
C.box("BedBlanketDrape2", (0.94, 0.035, 0.25), (bx, by - 0.945, 0.42), m_blanket, tile=0.5, bevel=0.012)
C.box("BedBlanketFold", (0.95, 0.2, 0.1), (bx, by + 0.32, 0.535), m_blanket, tile=0.5, bevel=0.04)
C.box("BedPillow", (0.58, 0.34, 0.12), (bx + 0.02, by + 0.72, 0.57), m_pillow, tile=0.6, bevel=0.05)
C.box("BedPillow2", (0.52, 0.3, 0.11), (bx + 0.06, by + 0.66, 0.63), m_pillow, tile=0.6, rot=(0, 0, 6), bevel=0.05)
C.box("BedHeadboard", (0.96, 0.05, 0.62), (bx, by + 0.985, 0.5), m_wood, tile=0.9, bevel=0.012)
# do duoi giuong / goc canh giuong
C.box("PlasticBox", (0.5, 0.38, 0.26), (-1.35, 0.18, 0.13), M("plastic_grey", (0.55, 0.57, 0.58), rough=0.5), bevel=0.02)
C.box("BoxLid", (0.53, 0.41, 0.04), (-1.35, 0.18, 0.28), M("plastic_red", (0.5, 0.22, 0.2), rough=0.5), bevel=0.015)
C.box("Stool", (0.3, 0.3, 0.04), (-0.95, 0.25, 0.4), m_plastic, bevel=0.01)
for sx in (-0.12, 0.12):
    for sy in (-0.12, 0.12):
        C.box("StoolLeg", (0.035, 0.035, 0.4), (-0.95 + sx, 0.25 + sy, 0.2), m_plastic)
C.box("Hanger", (0.42, 0.6, 0.02), (-1.6, 0.15, 0.52), m_jeans, rot=(0, 0, 5))

# ---------------- chieu coi trai san canh giuong
C.box("FloorMat", (0.58, 0.95, 0.012), (-1.0, 0.72, 0.006), m_mat, rot=(0, 0, 3), tile=0.5, bevel=0.004)

# ---------------- tu quan ao (gan cua, goc Tay Nam)
wx, wy = -1.45, -1.5
C.box("Wardrobe", (1.0, 0.58, 1.95), (wx, wy, 0.975), m_wood, tile=1.1, bevel=0.014)
C.box("WardrobeTop", (0.9, 0.42, 0.26), (wx - 0.02, wy - 0.02, 2.08), m_card, bevel=0.01)
C.box("WardrobeDoorL", (0.47, 0.025, 1.82), (wx - 0.24, wy + 0.3, 1.0), m_wood, tile=1.0, bevel=0.008)
C.box("WardrobeDoorR", (0.47, 0.025, 1.82), (wx + 0.24, wy + 0.3, 1.0), m_wood, tile=1.0, bevel=0.008)
C.box("WardrobeMirror", (0.26, 0.01, 0.95), (wx + 0.24, wy + 0.316, 1.22), M("mirror", (0.62, 0.68, 0.74), rough=0.04, metal=1.0), bevel=0.004)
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

# --- helper: xoay profile (r, z) quanh truc Z -> mesh co UV (u vong, v theo profile)
def lathe(name, prof, loc, m, segs=28, smooth=True):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    n = len(prof)
    acc = [0.0]
    for i in range(1, n):
        acc.append(acc[-1] + math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]))
    total = max(1e-6, acc[-1])
    rings = []
    for (r_, z_) in prof:
        if r_ <= 1e-6:
            rings.append([bm.verts.new((0.0, 0.0, z_))])
        else:
            rings.append([bm.verts.new((r_ * math.cos(2 * math.pi * k / segs), r_ * math.sin(2 * math.pi * k / segs), z_)) for k in range(segs)])
    for i in range(n - 1):
        ra, rb = rings[i], rings[i + 1]
        if len(ra) == 1 and len(rb) == 1:
            continue
        for k in range(segs):
            k2 = (k + 1) % segs
            u0, u1 = k / segs, (k + 1) / segs
            v0, v1 = acc[i] / total, acc[i + 1] / total
            if len(ra) == 1:
                f = bm.faces.new([ra[0], rb[k2], rb[k]])
                uvs = [((u0 + u1) * 0.5, v0), (u1, v1), (u0, v1)]
            elif len(rb) == 1:
                f = bm.faces.new([ra[k], ra[k2], rb[0]])
                uvs = [(u0, v0), (u1, v0), ((u0 + u1) * 0.5, v1)]
            else:
                f = bm.faces.new([ra[k], ra[k2], rb[k2], rb[k]])
                uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            for l, t in zip(f.loops, uvs):
                l[uv].uv = t
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.data.materials.append(m)
    if smooth:
        for p_ in ob.data.polygons:
            p_.use_smooth = True
    return ob


def tube(name, pts, r, m, nurb=True):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.resolution_u = 8
    cu.bevel_depth = r
    cu.bevel_resolution = 2
    cu.use_fill_caps = True
    sp = cu.splines.new('NURBS' if nurb else 'POLY')
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p[0], p[1], p[2], 1.0)
    sp.use_endpoint_u = True
    sp.order_u = min(4, len(pts))
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    C._activate(ob)
    bpy.ops.object.convert(target='MESH')
    ob = bpy.context.view_layer.objects.active
    ob.data.materials.append(m)
    return ob


# ================================================================ QUAN AO TREO MOC + DEP LE
def _keys(keys, t):
    """Noi tuyen tron (smoothstep) theo khoa [(t, v), ...]."""
    if t <= keys[0][0]:
        return keys[0][1]
    for i in range(len(keys) - 1):
        t0, v0 = keys[i]
        t1, v1 = keys[i + 1]
        if t <= t1:
            u = (t - t0) / max(1e-9, t1 - t0)
            u = u * u * (3 - 2 * u)
            return v0 + (v1 - v0) * u
    return keys[-1][1]


def _catmull(pts, n):
    """Noi qua cac diem bang Catmull-Rom, tra ve n diem."""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    segs = len(P) - 3
    out = []
    for i in range(n):
        u = i / (n - 1) * segs if n > 1 else 0.0
        k = min(int(u), segs - 1)
        t = u - k
        p0, p1, p2, p3 = P[k], P[k + 1], P[k + 2], P[k + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
    return out


def loft(name, rings, m, uvs=(1.0, 1.0), smooth=True):
    """Khoi tu cac vong: rings = [[Vector, ...], ...] hoac [Vector] (1 diem = dinh chop)."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    vr = [[bm.verts.new(tuple(p)) for p in ring] for ring in rings]
    nsec = len(rings)
    for j in range(nsec - 1):
        a, b = vr[j], vr[j + 1]
        if len(a) == 1 and len(b) == 1:
            continue
        n = max(len(a), len(b))
        for k in range(n):
            k2 = (k + 1) % n
            u0, u1 = k / n, (k + 1) / n
            v0, v1 = j / (nsec - 1), (j + 1) / (nsec - 1)
            if len(a) == 1:
                f = bm.faces.new([a[0], b[k2], b[k]])
                ts = [((u0 + u1) * 0.5, v0), (u1, v1), (u0, v1)]
            elif len(b) == 1:
                f = bm.faces.new([a[k], a[k2], b[0]])
                ts = [(u0, v0), (u1, v0), ((u0 + u1) * 0.5, v1)]
            else:
                f = bm.faces.new([a[k], a[k2], b[k2], b[k]])
                ts = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            for l_, tt in zip(f.loops, ts):
                l_[uv].uv = (tt[0] * uvs[0], tt[1] * uvs[1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    if m is not None:
        ob.data.materials.append(m)
    if smooth:
        for p_ in ob.data.polygons:
            p_.use_smooth = True
    return ob


def _fold(x, t, ph, wave):
    """Nep vai day theo chieu y, bien mat o hai canh ao."""
    return (wave * (0.35 + 0.65 * t) * math.sin(x * 42.0 + ph + 2.6 * math.sin(t * 3.0 + ph))
            + 0.45 * wave * math.sin(x * 95.0 + 1.9 * t + ph * 2.0))


def cloth_body(name, cx, yc, z_top, z_bot, w_keys, t_keys, m, seed, nseg=36, nrz=16,
               wave=0.006, hem=0.008, placket=False, uv=(1.0, 1.0)):
    """Than ao treo: vong mat cat bau duc theo chieu cao (vai tron -> than -> lai ao)."""
    ph = random.Random(seed).uniform(0, 6.28)
    rings = [[Vector((cx, yc, z_top + 0.006))]]
    for j in range(nrz + 1):
        t = j / nrz
        z = z_top + (z_bot - z_top) * t
        hw = _keys(w_keys, t)
        ht = _keys(t_keys, t)
        ring = []
        for k in range(nseg):
            th = 2 * math.pi * k / nseg
            c, s = math.cos(th), math.sin(th)
            x = hw * (1 if c >= 0 else -1) * abs(c) ** 0.85
            y = ht * (1 if s >= 0 else -1) * abs(s) ** 0.9
            yy_ = yc + y + abs(s) ** 1.5 * _fold(x, t, ph, wave)
            if placket and s > 0.3 and abs(x) < 0.013:
                yy_ += 0.0045 * math.cos(x / 0.013 * math.pi * 0.5)     # nepc ao (khuy)
            zz = z + hem * (t ** 4) * math.sin(x * 26.0 + ph * 3.0)
            ring.append(Vector((cx + x, yy_, zz)))
        rings.append(ring)
    rings.append([Vector((cx, yc, z_bot + 0.022))])
    return loft(name, rings, m, uv)


def cloth_sleeve(name, x0, x1, yc, z0, z1, a_keys, t_keys, m, seed, nseg=18, nrz=10,
                 wave=0.004, uv=(0.5, 1.0)):
    """Tay ao ru xuong tu vai."""
    ph = random.Random(seed).uniform(0, 6.28)
    rings = [[Vector((x0, yc, z0 + 0.004))]]
    for j in range(nrz + 1):
        t = j / nrz
        z = z0 + (z1 - z0) * t
        xc = x0 + (x1 - x0) * t * t
        hw = _keys(a_keys, t)
        ht = _keys(t_keys, t)
        ring = []
        for k in range(nseg):
            th = 2 * math.pi * k / nseg
            c, s = math.cos(th), math.sin(th)
            dx = hw * (1 if c >= 0 else -1) * abs(c) ** 0.9
            dy = ht * (1 if s >= 0 else -1) * abs(s) ** 0.9
            fold = wave * (0.3 + 0.7 * t) * abs(s) * math.sin(dx * 55 + t * 5.0 + ph)
            ring.append(Vector((xc + dx, yc + dy + fold, z + 0.005 * (t ** 4) * math.sin(dx * 45 + ph))))
        rings.append(ring)
    rings.append([Vector((x1, yc, z1 + 0.016))])
    return loft(name, rings, m, uv)


def cloth_collar(name, cx, yc, z, a, b, m, seed, height=0.036, gap=42.0, flare=0.34, n=30, thick=0.004):
    """Co ao: dai vai chep quanh co, chua khe o truoc (+Y)."""
    ph = random.Random(seed).uniform(0, 6.28)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    nrow = 5
    grid = []
    for i in range(n + 1):
        ang = math.radians(gap + (360.0 - 2.0 * gap) * i / n)
        dx, dy = math.sin(ang), math.cos(ang)
        colv = []
        for r_ in range(nrow):
            tr = r_ / (nrow - 1)
            rad = 1.0 + flare * (tr ** 1.4) - 0.10 * math.sin(tr * math.pi)
            zz = z + height * (1.0 - tr) ** 1.15 - 0.004 * tr
            colv.append(Vector((cx + a * rad * dx, yc + b * rad * dy, zz + 0.002 * math.sin(i * 0.9 + ph))))
        grid.append(colv)
    grid = [[bm.verts.new(tuple(p)) for p in colv] for colv in grid]
    for i in range(n):
        for r_ in range(nrow - 1):
            f = bm.faces.new([grid[i][r_], grid[i + 1][r_], grid[i + 1][r_ + 1], grid[i][r_ + 1]])
            u0, u1 = i / n, (i + 1) / n
            v0, v1 = r_ / (nrow - 1), (r_ + 1) / (nrow - 1)
            for l_, tt in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                l_[uv].uv = (tt[0] * 1.5, tt[1] * 0.3)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(m)
    for p_ in ob.data.polygons:
        p_.use_smooth = True
    mod = ob.modifiers.new("sol", 'SOLIDIFY')
    mod.thickness = thick
    mod.offset = 0.0
    C.apply_mods(ob)
    return ob


def hanger(name, cx, yh, z_apex, half_w, m, r=0.0024, pin_y=-1.760, pin_z=1.700, rr=0.0128):
    """Moc ao (tam giac + moc luon vong qua dinh moc tren bo)."""
    bar = [(cx - half_w, yh, z_apex - 0.042), (cx - half_w * 0.55, yh, z_apex - 0.020), (cx, yh, z_apex - 0.004),
           (cx + half_w * 0.55, yh, z_apex - 0.020), (cx + half_w, yh, z_apex - 0.042)]
    objs = [tube(name + "_bar", bar, r, m),
            tube(name + "_base", [(cx - half_w, yh, z_apex - 0.042), (cx + half_w, yh, z_apex - 0.042)], r, m, nurb=False)]
    a0 = math.radians(-32)
    c0y, c0z = pin_y + rr * math.cos(a0), pin_z + rr * math.sin(a0)
    hook_pts = [(cx, yh, z_apex - 0.002),
                (cx, yh + (c0y - yh) * 0.30, z_apex + 0.026),
                (cx, yh + (c0y - yh) * 0.80, z_apex + 0.050)]
    for deg in (-32, 0, 35, 72, 110, 148, 186, 208):
        ang = math.radians(deg)
        hook_pts.append((cx, pin_y + rr * math.cos(ang), pin_z + rr * math.sin(ang)))
    objs.append(tube(name + "_hook", hook_pts, r, m))
    return C.join(objs, name)


def towel_cloth(name, cx, width, pts_yz, m, seed=5, ns=44, nu=14, thick=0.004):
    """Khan mat vat qua moc: mot dai vai uon qua dinh moc, hai dau thong xuong."""
    ph = random.Random(seed).uniform(0, 6.28)
    path = _catmull([Vector((0.0, p[0], p[1])) for p in pts_yz], ns)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    vgrid = []
    for i in range(ns):
        s = i / (ns - 1)
        P = path[i]
        T = path[min(ns - 1, i + 1)] - path[max(0, i - 1)]
        T.normalize()
        N = Vector((0.0, T.z, -T.y))
        amp = 0.0022 + 0.0065 * min(1.0, min(s, 1.0 - s) * 3.2)
        endw = max(0.0, 1.0 - min(s, 1.0 - s) * 9.0)
        row = []
        for k in range(nu + 1):
            u = k / nu
            x = cx + (u - 0.5) * width * (1.0 + 0.05 * math.sin(s * 6.0 + ph))
            disp = amp * (0.62 * math.sin(u * 3.0 * 2 * math.pi + ph + s * 2.2)
                          + 0.38 * math.sin(u * 7.0 * 2 * math.pi + ph * 2.0 + s * 3.0))
            p = Vector((x, P.y + N.y * disp, P.z + N.z * disp + 0.006 * endw * math.sin(u * 22.0 + ph)))
            row.append(bm.verts.new(tuple(p)))
        vgrid.append(row)
    for i in range(ns - 1):
        for k in range(nu):
            f = bm.faces.new([vgrid[i][k], vgrid[i][k + 1], vgrid[i + 1][k + 1], vgrid[i + 1][k]])
            u0, u1 = k / nu, (k + 1) / nu
            v0, v1 = i / (ns - 1), (i + 1) / (ns - 1)
            for l_, tt in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                l_[uv].uv = (tt[0] * 2.0, tt[1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(m)
    for p_ in ob.data.polygons:
        p_.use_smooth = True
    mod = ob.modifiers.new("sol", 'SOLIDIFY')
    mod.thickness = thick
    mod.offset = 0.0
    return ob


# --- dep le (dep xop quai kep): de dep cong chan + quai V + chan quai
_FOOT_L = 0.235


def _slipper_ring(t, z0, thick, scale, nseg, z_spring=0.0):
    cap = max(0.0, 1.0 - abs(2 * t - 1) ** 12) ** 0.5
    hw = _keys([(0.0, 0.021), (0.08, 0.032), (0.18, 0.036), (0.28, 0.034), (0.42, 0.037),
                (0.56, 0.043), (0.70, 0.048), (0.82, 0.048), (0.92, 0.042), (1.0, 0.026)], t)
    hw *= scale * cap
    hh = thick * 0.5 * cap
    spring = z_spring * max(0.0, (t - 0.80) / 0.20) ** 2
    zc = z0 + thick * 0.5 + spring
    ring = []
    for k in range(nseg):
        th = 2 * math.pi * k / nseg
        c, s = math.cos(th), math.sin(th)
        x = hw * (1 if c >= 0 else -1) * abs(c) ** 0.6
        zl = hh * (1 if s >= 0 else -1) * abs(s) ** 0.6
        ring.append(Vector((x, (t - 0.5) * _FOOT_L, zc + zl)))
    return ring


def flipflop(name, loc, rot_z):
    nseg = 24
    ns = 34
    parts = []
    for nm, z0, th, sc, m in [("Sole", 0.0, 0.012, 1.0, m_slipper_sole),
                              ("Top", 0.011, 0.008, 0.955, m_slipper_top)]:
        rings = [[Vector((0.0, -0.5 * _FOOT_L + 0.004, z0 + th * 0.5 + 0.0006))]]
        for i in range(1, ns - 1):
            rings.append(_slipper_ring(i / (ns - 1), z0, th, sc, nseg, z_spring=0.011))
        rings.append([Vector((0.0, 0.5 * _FOOT_L - 0.004, z0 + th * 0.5 + 0.011))])
        parts.append(loft(name + "_" + nm, rings, m))
    path_pts = [(-0.0445, 0.010, 0.004), (-0.0455, 0.016, 0.030), (-0.0390, 0.028, 0.049), (-0.0245, 0.046, 0.057),
                (-0.0090, 0.062, 0.052), (0.0, 0.069, 0.043), (0.0090, 0.064, 0.052), (0.0245, 0.048, 0.057),
                (0.0390, 0.030, 0.049), (0.0455, 0.018, 0.030), (0.0445, 0.012, 0.004)]
    pts = _catmull(path_pts, 46)
    rings = []
    for i, P in enumerate(pts):
        T = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        T.normalize()
        N = P - Vector((0.0, P.y, 0.020))
        N = N - T * N.dot(T)
        if N.length < 1e-5:
            N = Vector((0.0, 0.0, 1.0))
        N.normalize()
        W = T.cross(N)
        W.normalize()
        ring = []
        for k in range(12):
            th = 2 * math.pi * k / 12
            ring.append(P + W * (0.0115 * math.cos(th)) + N * (0.0024 * math.sin(th)))
        rings.append(ring)
    parts.append(loft(name + "_Strap", rings, m_slipper_strap))
    parts.append(C.cyl(name + "_Post", 0.0042, 0.040, (0.0, 0.069, 0.021), m_slipper_sole, verts=10))
    parts.append(C.sphere(name + "_PostCap", 0.0065, (0.0, 0.069, 0.0415), m_slipper_strap, segs=10, rings=6))
    ob = C.join(parts, name)
    ob.location = loc
    ob.rotation_euler = Euler((0, 0, math.radians(rot_z)))
    return ob


# --- ao so mi trang (giua) + ao bo xanh (phai, sat tuong hon) + khan mat (trai)
def hang_garments():
    # Ao so mi trang: treo lop ngoai cung (yc gan phong hon)
    cx, yc = 1.62, -1.682
    zt, zb = 1.600, 1.035
    w_keys = [(0.0, 0.048), (0.035, 0.105), (0.075, 0.165), (0.115, 0.188), (0.17, 0.190),
              (0.30, 0.180), (0.55, 0.178), (0.85, 0.184), (1.0, 0.190)]
    t_keys = [(0.0, 0.020), (0.06, 0.030), (0.16, 0.030), (0.45, 0.024), (0.80, 0.022), (1.0, 0.026)]
    shirt = [cloth_body("ShirtBody", cx, yc, zt, zb, w_keys, t_keys, m_cloth_shirt, 31,
                        wave=0.0055, hem=0.007, placket=True)]
    for sgn, sd in ((-1, 41), (1, 42)):
        shirt.append(cloth_sleeve("ShirtSleeve", cx + sgn * 0.178, cx + sgn * 0.207, yc, zt - 0.040, zt - 0.300,
                                  [(0.0, 0.024), (0.22, 0.034), (0.8, 0.034), (1.0, 0.037)],
                                  [(0.0, 0.022), (0.45, 0.021), (1.0, 0.013)], m_cloth_shirt, sd, wave=0.0035))
    shirt.append(cloth_collar("ShirtCollar", cx, yc, zt + 0.004, 0.058, 0.030, m_cloth_shirt, 43,
                              height=0.036, gap=42.0, flare=0.36))
    shirt.append(hanger("ShirtHanger", cx, yc, zt + 0.020, 0.180, m_hanger_pl))
    ph = random.Random(31).uniform(0, 6.28)
    for k, tb in enumerate([0.13, 0.30, 0.47, 0.64, 0.81]):
        yb = yc + _keys(t_keys, tb) + _fold(0.0, tb, ph, 0.0055) + 0.0045 + 0.0012
        shirt.append(C.sphere("ShirtBtn_%d" % k, 0.0055, (cx, yb, zt + (zb - zt) * tb), m_button,
                              scale=(1, 0.45, 1), segs=10, rings=5))
    C.join(shirt, "HangShirt")

    # Ao bo xanh: sat tuong hon (yc nho hon), rong va day hon
    cx, yc = 1.40, -1.762
    zt, zb = 1.612, 0.985
    w_keys = [(0.0, 0.052), (0.04, 0.115), (0.085, 0.178), (0.125, 0.202), (0.18, 0.204),
              (0.32, 0.194), (0.60, 0.192), (0.85, 0.196), (1.0, 0.200)]
    t_keys = [(0.0, 0.022), (0.06, 0.030), (0.16, 0.030), (0.50, 0.027), (0.85, 0.025), (1.0, 0.028)]
    jacket = [cloth_body("JacketBody", cx, yc, zt, zb, w_keys, t_keys, m_cloth_jacket, 51,
                         wave=0.006, hem=0.008, placket=True)]
    for sgn, sd in ((-1, 61), (1, 62)):
        jacket.append(cloth_sleeve("JacketSleeve", cx + sgn * 0.192, cx + sgn * 0.224, yc, zt - 0.045, zt - 0.365,
                                   [(0.0, 0.028), (0.2, 0.040), (0.85, 0.042), (1.0, 0.045)],
                                   [(0.0, 0.025), (0.4, 0.023), (1.0, 0.015)], m_cloth_jacket, sd, wave=0.0045))
    jacket.append(cloth_collar("JacketCollar", cx, yc, zt + 0.004, 0.064, 0.034, m_cloth_jacket, 63,
                               height=0.044, gap=36.0, flare=0.40))
    jacket.append(hanger("JacketHanger", cx, yc, zt + 0.022, 0.186, m_metal, r=0.0022))
    ph = random.Random(51).uniform(0, 6.28)
    for k, tb in enumerate([0.16, 0.36, 0.56, 0.76, 0.93]):
        yb = yc + _keys(t_keys, tb) + _fold(0.0, tb, ph, 0.006) + 0.0045 + 0.0014
        jacket.append(C.sphere("JacketBtn_%d" % k, 0.0068, (cx, yb, zt + (zb - zt) * tb), m_button,
                               scale=(1, 0.42, 1), segs=10, rings=5))
    C.join(jacket, "HangJacket")

    # Khan mat (trai, sat tuong nhat): vat qua moc, mat truoc dai hon mat sau
    towel_cloth("HangTowel", 1.84, 0.27,
                [(-1.772, 1.345), (-1.774, 1.50), (-1.774, 1.650), (-1.774, 1.690), (-1.766, 1.714),
                 (-1.752, 1.712), (-1.744, 1.696), (-1.738, 1.660), (-1.734, 1.50), (-1.728, 1.215)],
                m_cloth_towel, seed=5)


hang_garments()
flipflop("SlippersA", (0.95, -1.55, 0.0), 12.0)
flipflop("SlippersB", (0.82, -1.58, 0.0), -6.0)

# --- laptop mo (man hinh nghieng, phat sang)
lx0, ly0 = 1.87, 0.70
C.box("LaptopBase", (0.24, 0.32, 0.014), (lx0, ly0, 0.757), m_laptop_body, bevel=0.007)
# ban phim: 5 hang x 12 phim + phim cach
for r_ in range(5):
    kx = lx0 - 0.035 + r_ * 0.028
    for c_ in range(12):
        if r_ == 4 and 3 <= c_ <= 8:
            continue
        ky = ly0 - 0.14 + c_ * 0.02545
        C.box("Key_%d_%d" % (r_, c_), (0.0225, 0.021, 0.003), (kx, ky, 0.7662), m_key)
C.box("KeySpace", (0.0225, 0.148, 0.003), (lx0 - 0.035 + 4 * 0.028, ly0, 0.7662), m_key)
C.box("Trackpad", (0.055, 0.085, 0.0015), (lx0 - 0.085, ly0, 0.7646), m_trackpad)
C.cyl("LaptopHinge", 0.007, 0.27, (lx0 + 0.118, ly0, 0.767), m_laptop_body, rot=(90, 0, 0), verts=12)
ang = math.radians(16.0)
scr_h = 0.21
hinge = Vector((lx0 + 0.118, ly0, 0.767))
u_dir = Vector((math.sin(ang), 0.0, math.cos(ang)))
n_dir = Vector((-math.cos(ang), 0.0, math.sin(ang)))
scr_c = hinge + u_dir * (scr_h * 0.5)
C.box("LaptopScreen", (0.008, 0.32, scr_h), tuple(scr_c), m_laptop_body, rot=(0, 16, 0), bevel=0.004)
dsp = C.quad("LaptopDisplay", 0.30, 0.20, (0, 0, 0), (0, 0, 0), m_laptop_scr)
dsp.matrix_world = (Matrix.Translation(scr_c + n_dir * 0.0048)
                    @ Euler((0, ang, 0), 'XYZ').to_matrix().to_4x4()
                    @ Euler((math.radians(90), 0, math.radians(-90)), 'XYZ').to_matrix().to_4x4())

# --- coc men su (men trang, vien xanh, hoa do) + ca phe
mgx, mgy = 1.575, 1.075
lathe("Mug", [(0, 0.0), (0.034, 0.0), (0.037, 0.004), (0.0385, 0.03), (0.0405, 0.07), (0.0425, 0.09), (0.0415, 0.0925)], (mgx, mgy, 0.75), m_mug, segs=28, smooth=True)
lathe("MugInner", [(0.0385, 0.0925), (0.0395, 0.07), (0.037, 0.03), (0.033, 0.012), (0, 0.01)], (mgx, mgy, 0.75), m_ceramic, segs=28, smooth=True)
lathe("MugRim", [(0.0405, 0.0915), (0.0435, 0.0925), (0.042, 0.0945), (0.0395, 0.0935)], (mgx, mgy, 0.75), m_mug_rim, segs=28, smooth=True)
torus("MugHandle", 0.026, 0.0058, (mgx, mgy - 0.049, 0.798), (90, 0, 0), m_ceramic, seg=18, ring=8)
C.cyl("MugCoffee", 0.0385, 0.002, (mgx, mgy, 0.832), m_coffee, verts=24)

# --- bat mi an dem: bat su, nuoc dung, mi, hanh la, dua
nbx, nby = 1.57, 0.74
bz = 0.75
lathe("NoodleBowl", [(0, 0.004), (0.036, 0.0), (0.039, 0.006), (0.058, 0.02), (0.078, 0.038), (0.092, 0.056), (0.099, 0.07), (0.1005, 0.073), (0.098, 0.0745)], (nbx, nby, bz), m_bowl, segs=32, smooth=True)
lathe("NoodleBowlIn", [(0.098, 0.0745), (0.094, 0.058), (0.08, 0.037), (0.058, 0.021), (0.03, 0.015), (0, 0.014)], (nbx, nby, bz), m_ceramic, segs=32, smooth=True)
C.cyl("NoodleSoup", 0.089, 0.002, (nbx, nby, bz + 0.06), m_soup, verts=28)
# mi: vai soi cong tren mat nuoc
rng_n = random.Random(7)
for i_ in range(9):
    a0 = rng_n.uniform(0, 6.28); rr = rng_n.uniform(0.01, 0.05)
    cx0 = nbx + rr * math.cos(a0); cy0 = nby + rr * math.sin(a0)
    pts = []
    for t_ in range(5):
        pts.append((cx0 + 0.02 * math.sin(a0 * 3 + t_ * 1.7), cy0 + 0.02 * math.cos(a0 * 2 + t_ * 1.3), bz + 0.0605 + 0.002 * (t_ % 2)))
    tube("Noodle_%d" % i_, pts, 0.0018, m_noodle)
for i_, (ox_, oy_) in enumerate([(0.02, 0.02), (-0.03, 0.01), (0.01, -0.035), (-0.01, 0.04), (0.045, -0.01), (-0.045, -0.02)]):
    torus("Onion_%d" % i_, 0.004, 0.0014, (nbx + ox_, nby + oy_, bz + 0.0615), (0, 0, 0), m_onion, seg=10, ring=5)
C.box("ChopstickA", (0.0065, 0.24, 0.0065), (nbx - 0.012, nby + 0.01, bz + 0.0825), m_chopstick, rot=(0, 0, 27), bevel=0.002)
C.box("ChopstickB", (0.006, 0.24, 0.006), (nbx + 0.008, nby + 0.004, bz + 0.0825), m_chopstick, rot=(0, 0, 31), bevel=0.002)

# --- chai nuoc (nua trong), nhan, nap
btx, bty = 2.0, 0.30
prof_b = [(0, 0.004), (0.026, 0.0), (0.030, 0.004), (0.031, 0.016)]
for i_ in range(12):
    z_ = 0.024 + i_ * 0.0105
    prof_b.append((0.031 + (0.0011 if i_ % 2 else -0.0008), z_))
prof_b += [(0.030, 0.158), (0.024, 0.170), (0.0155, 0.176), (0.014, 0.180), (0.014, 0.192), (0, 0.192)]
lathe("WaterBottle", prof_b, (btx, bty, bz), m_bottle, segs=28, smooth=True)
lathe("BottleLabel", [(0.033, 0.045), (0.0348, 0.047), (0.0348, 0.112), (0.033, 0.114)], (btx, bty, bz), m_bottle_label, segs=28, smooth=True)
C.cyl("WaterBottleCap", 0.0165, 0.02, (btx, bty, bz + 0.2), m_bottle_cap, verts=20, bevel=0.002)

# --- chong sach 2 cuon
C.box("BookA_bot", (0.2, 0.28, 0.004), (1.96, 1.0, 0.752), m_book_a_cov, rot=(0, 0, 4), bevel=0.0015)
C.box("BookA_pages", (0.192, 0.268, 0.026), (1.962, 1.0, 0.767), m_pages, rot=(0, 0, 4))
C.box("BookA_top", (0.2, 0.28, 0.004), (1.96, 1.0, 0.782), m_book_a_cov, rot=(0, 0, 4), bevel=0.0015)
C.box("BookA_spine", (0.008, 0.28, 0.036), (1.862, 1.007, 0.767), m_book_a_cov, rot=(0, 0, 4), bevel=0.003)
qa = C.img_plane("BookACover", 0.194, 0.272, (0, 0, 0), (0, 0, 0), "room_book_a.png")
qa.matrix_world = Matrix.Translation((1.96, 1.0, 0.7846)) @ Euler((0, 0, math.radians(4)), 'XYZ').to_matrix().to_4x4()
C.box("BookB_bot", (0.18, 0.25, 0.004), (1.958, 1.0, 0.786), m_book_b_cov, rot=(0, 0, -5), bevel=0.0015)
C.box("BookB_pages", (0.172, 0.238, 0.024), (1.956, 1.0, 0.800), m_pages, rot=(0, 0, -5))
C.box("BookB_top", (0.18, 0.25, 0.004), (1.958, 1.0, 0.814), m_book_b_cov, rot=(0, 0, -5), bevel=0.0015)
C.box("BookB_spine", (0.008, 0.25, 0.032), (1.87, 0.992, 0.800), m_book_b_cov, rot=(0, 0, -5), bevel=0.003)
qb = C.img_plane("BookBCover", 0.174, 0.242, (0, 0, 0), (0, 0, 0), "room_book_b.png")
qb.matrix_world = Matrix.Translation((1.958, 1.0, 0.8166)) @ Euler((0, 0, math.radians(-5)), 'XYZ').to_matrix().to_4x4()

# --- cay xuong rong nho trong chau + but bi
plx, ply = 1.5, 1.68
lathe("TinyPlant", [(0, 0.0), (0.034, 0.0), (0.043, 0.07), (0.046, 0.078), (0.040, 0.078), (0.038, 0.068), (0.03, 0.012), (0, 0.01)], (plx, ply, bz), M("pot", (0.58, 0.34, 0.24), rough=0.8), segs=24, smooth=True)
C.cyl("PlantSoil", 0.039, 0.004, (plx, ply, bz + 0.07), m_soil, verts=20)
C.capsule("Cactus", 0.03, 0.15, (plx, ply, bz + 0.14), m_cactus, segs=14)
C.capsule("CactusArm", 0.016, 0.07, (plx + 0.036, ply, bz + 0.15), m_cactus, rot=(0, 38, 0), segs=10)
C.sphere("CactusFlower", 0.012, (plx, ply, bz + 0.216), M("flower", (0.9, 0.45, 0.5), rough=0.6), scale=(1, 1, 0.7))
C.cyl("PenBody", 0.0042, 0.135, (1.69, 0.47, 0.7545), m_pen, rot=(90, 0, 24), verts=10)
C.cyl("PenTip", 0.0042, 0.02, (1.69 + 0.146 * math.cos(math.radians(24)), 0.47 + 0.146 * math.sin(math.radians(24)), 0.7545), m_metal, rot=(90, 0, 24), r2=0.001, verts=10)

# den ban (chao den quay xuong ban; bong den phat sang)
lx, ly = 1.90, 1.62
C.cyl("LampBase", 0.075, 0.02, (lx, ly, 0.76), m_black, verts=24)
C.cyl("LampStem", 0.009, 0.32, (lx, ly - 0.03, 0.90), m_black, rot=(12, 0, 0), verts=10)
C.cyl("LampArm", 0.012, 0.42, (lx, ly, 0.96), m_black, rot=(18, 0, 0), verts=10)
C.cyl("LampShade", 0.09, 0.12, (lx, ly - 0.15, 1.17), M("lamp_shade", (0.2, 0.26, 0.36), rough=0.4), rot=(60, 0, 0), r2=0.035, verts=18)
C.cyl("LampShadeIn", 0.086, 0.005, (lx, ly - 0.184, 1.134), M("lamp_in", (1.0, 0.86, 0.6), emit=(1.0, 0.8, 0.5), emit_strength=2.2), rot=(60, 0, 0), verts=18)
C.sphere("LampBulb", 0.028, (lx, ly - 0.185, 1.133), m_lampbulb, segs=12, rings=8)
# giay to
C.quad("PaperBill", 0.21, 0.279, (1.7, 1.38, 0.7525), (0, 0, 7), M("p_bill", (1, 1, 1), tex="doc_bill.png", rough=0.9))
C.quad("PaperNotice", 0.21, 0.279, (1.86, 1.3, 0.7535), (0, 0, -11), M("p_notice", (1, 1, 1), tex="doc_notice.png", rough=0.9))
C.quad("PaperWork", 0.21, 0.279, (1.83, 0.32, 0.7525), (0, 0, -4), M("p_work", (1, 1, 1), tex="doc_work.png", rough=0.9))
C.quad("PaperWork2", 0.21, 0.279, (1.85, 0.36, 0.7535), (0, 0, 5), M("p_work", (1, 1, 1), tex="doc_work.png", rough=0.9))
# vi tien
C.box("Wallet", (0.115, 0.095, 0.022), (1.58, 1.2, 0.762), m_leather, rot=(0, 0, -14), bevel=0.006)
C.box("WalletFlap", (0.1, 0.03, 0.012), (1.585, 1.228, 0.775), m_leather, rot=(0, 0, -14), bevel=0.005)
C.box("WalletCard", (0.085, 0.054, 0.002), (1.575, 1.228, 0.7745), M("card_blue", (0.25, 0.42, 0.62), rough=0.4), rot=(0, 0, -15))
# dien thoai (op + man hinh khoa 23:32)
phx, phy = 1.6, 0.95
C.box("PhoneCase", (0.08, 0.16, 0.008), (phx, phy, 0.754), m_phone_case, rot=(0, 0, 18), bevel=0.007)
C.box("Phone", (0.075, 0.155, 0.01), (phx, phy, 0.757), m_black, rot=(0, 0, 18), bevel=0.005)
C.quad("PhoneScreen", 0.066, 0.14, (phx, phy, 0.7626), (0, 0, 18), m_phone_scr)
C.box("PhoneCharger", (0.022, 0.026, 0.02), (phx + 0.013, phy + 0.088, 0.764), m_cable_w, rot=(0, 0, 18), bevel=0.004)

# --- o dien noi dai + day sac
sx, sy = 2.008, 1.55
C.box("PowerStrip", (0.05, 0.27, 0.03), (sx, sy, 0.765), m_ps, bevel=0.008)
for i, oy in enumerate([-0.09, -0.035, 0.02, 0.075]):
    C.box("PowerSocket_%d" % i, (0.028, 0.036, 0.004), (sx, sy + oy, 0.781), m_black)
C.box("PowerSwitch", (0.03, 0.022, 0.008), (sx, sy + 0.118, 0.782), m_red, bevel=0.002)
C.box("PowerStripCord", (0.012, 0.012, 0.012), (sx, sy - 0.137, 0.765), m_black)
tube("PhoneCable", [(1.628, 1.042, 0.766), (1.70, 1.10, 0.766), (1.84, 1.10, 0.766), (1.98, 1.12, 0.77),
                    (2.02, 1.25, 0.79), (2.008, 1.38, 0.795), (2.008, 1.50, 0.797), (2.008, 1.57, 0.80)], 0.0024, m_cable_w)
C.box("PhonePlug", (0.024, 0.03, 0.024), (sx, sy + 0.02, 0.795), m_cable_w, bevel=0.004)
tube("LampCable", [(1.955, 1.63, 0.762), (1.985, 1.635, 0.763), (2.0, 1.632, 0.775), (2.008, 1.625, 0.795)], 0.0026, m_cable_b)
C.box("LampPlug", (0.024, 0.03, 0.024), (sx, sy + 0.075, 0.795), m_cable_b, bevel=0.004)
tube("LaptopCable", [(lx0 + 0.112, ly0 - 0.06, 0.758), (2.025, 0.62, 0.752), (2.035, 0.62, 0.70), (2.025, 0.66, 0.45),
                     (2.0, 0.72, 0.22), (1.96, 0.82, 0.04), (1.8, 0.96, 0.016), (1.6, 1.05, 0.014), (1.48, 1.02, 0.02)], 0.0028, m_cable_b)

# ---------------- ghe nhua mono-bloc (quay mat ve phia ban, +X)
cx, cy = 1.02, 0.95
C.box("ChairSeat", (0.40, 0.42, 0.042), (cx, cy, 0.445), m_chair, bevel=0.032)
C.box("ChairApron", (0.34, 0.36, 0.03), (cx, cy, 0.415), m_chair, bevel=0.02)
# lung tua nghieng ra sau, co 3 ranh doc
C.box("ChairBack", (0.028, 0.40, 0.40), (cx - 0.225, cy, 0.685), m_chair, rot=(0, -9, 0), bevel=0.024)
bn = Vector((math.cos(math.radians(9)), 0.0, math.sin(math.radians(9))))
bu = Vector((-math.sin(math.radians(9)), 0.0, math.cos(math.radians(9))))
for i_, oy in enumerate([-0.085, 0.0, 0.085]):
    sp_ = Vector((cx - 0.225, cy + oy, 0.685)) + bn * 0.0145 + bu * 0.02
    C.box("ChairBackSlot_%d" % i_, (0.004, 0.03, 0.2), tuple(sp_), m_chair_slot, rot=(0, -9, 0), bevel=0.01)
# thanh noi lung tua xuong mat ghe
for sgn in (-1, 1):
    C.box("ChairUpright_%d" % sgn, (0.032, 0.038, 0.27), (cx - 0.2, cy + sgn * 0.165, 0.56), m_chair, rot=(0, -9, 0), bevel=0.014)
    C.box("ChairLegBack_%d" % sgn, (0.036, 0.042, 0.46), (cx - 0.175, cy + sgn * 0.165, 0.225), m_chair, rot=(0, 6, 0), bevel=0.014)
    C.box("ChairLegFront_%d" % sgn, (0.034, 0.042, 0.45), (cx + 0.175, cy + sgn * 0.17, 0.22), m_chair, rot=(0, -10, 0), bevel=0.014)
C.box("ChairBraceFront", (0.02, 0.33, 0.02), (cx + 0.185, cy, 0.13), m_chair, rot=(0, -10, 0), bevel=0.008)
C.box("ChairBraceBack", (0.02, 0.33, 0.02), (cx - 0.185, cy, 0.13), m_chair, rot=(0, 6, 0), bevel=0.008)

# ---------------- quat dung
fx, fy = -0.45, 1.2
hx, hy, hz = fx + 0.04, fy, 1.28
C.cyl("FanBase", 0.17, 0.045, (fx, fy, 0.024), m_plastic, verts=24)
C.cyl("FanPole", 0.02, 1.05, (fx, fy, 0.56), m_metal, verts=12)
C.cyl("FanNeck", 0.055, 0.16, (fx + 0.02, fy, hz), M("fan_body", (0.75, 0.77, 0.78), rough=0.4), rot=(0, 90, 0), verts=18)
torus("FanCageOuter", 0.2, 0.009, (hx + 0.045, hy, hz), (0, 90, 0), m_metal)
torus("FanCageInner", 0.13, 0.006, (hx + 0.085, hy, hz), (0, 90, 0), m_metal)
torus("FanCageFront", 0.2, 0.007, (hx + 0.125, hy, hz), (0, 90, 0), m_metal)
for k in range(8):
    a = k * math.pi / 4
    C.cyl("FanSpoke_%d" % k, 0.004, 0.2, (hx + 0.085, hy + 0.1 * math.sin(a), hz + 0.1 * math.cos(a)), m_metal, rot=(math.degrees(a), 0, 90), verts=6)
blades = []
for k in range(3):
    a = math.radians(k * 120)
    d = 0.14
    blades.append(C.box("Blade_%d" % k, (0.006, 0.09, 0.25), (hx + 0.055, hy - d * math.sin(a), hz + d * math.cos(a)), M("fan_blade", (0.6, 0.72, 0.8), rough=0.4), rot=(math.degrees(a), 0, 0)))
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
C.img_plane("Calendar", 0.34, 0.438, (-2.090, -0.35, 1.5), (90, 0, 90), "doc_calendar.png")
C.box("CalendarNail", (0.015, 0.015, 0.015), (-2.093, -0.35, 1.73), m_metal)
# den tran
C.cyl("CeilCord", 0.006, 0.16, (0, 0, 2.62), m_black, verts=6)
C.cyl("CeilSocket", 0.03, 0.05, (0, 0, 2.53), m_white, verts=14)
C.sphere("CeilBulb", 0.045, (0, 0, 2.49), M("bulb_off", (0.85, 0.85, 0.8), emit=(1.0, 0.85, 0.6), emit_strength=0.25), segs=12, rings=8)
# moc ao + quan ao treo gan cua
C.box("HookBoard", (0.7, 0.03, 0.08), (1.62, -1.79, 1.72), m_wood_d)
for i, hx2 in enumerate([1.4, 1.62, 1.84]):
    C.cyl("Hook_%d" % i, 0.008, 0.06, (hx2, -1.76, 1.7), m_metal, rot=(90, 0, 0), verts=6)
# (quan ao treo moc: xem hang_garments() o duoi)
# ba lo gan cua
C.box("Backpack", (0.3, 0.2, 0.42), (1.68, -1.62, 0.22), M("backpack", (0.2, 0.24, 0.32), rough=0.85), bevel=0.05)
C.box("BackpackPocket", (0.22, 0.05, 0.18), (1.68, -1.51, 0.16), M("backpack", (0.2, 0.24, 0.32), rough=0.85), bevel=0.02)
# thung rac
C.cyl("TrashBin", 0.13, 0.3, (1.25, 1.62, 0.15), M("bin", (0.35, 0.5, 0.45), rough=0.5), r2=0.15, verts=16)
# hop giay + chau cay nho
C.box("BoxUnderDesk", (0.4, 0.32, 0.3), (1.8, 1.55, 0.16), m_card, rot=(0, 0, 6), bevel=0.01)
C.box("TinyPlant", (0.09, 0.09, 0.1), (1.5, 1.68, 0.8), M("pot", (0.6, 0.35, 0.25), rough=0.8), bevel=0.015)
C.sphere("PlantLeaf", 0.075, (1.5, 1.68, 0.9), M("leaf", (0.2, 0.42, 0.22), rough=0.8), segs=10, rings=6)

# ---------------- cong tac den + o cam tuong
C.box("LightSwitch", (0.085, 0.014, 0.085), (0.20, -1.789, 1.32), m_ps, bevel=0.006)
C.box("LightSwitchRocker", (0.032, 0.012, 0.05), (0.20, -1.781, 1.32), m_ps, rot=(14, 0, 0), bevel=0.006)
C.box("WallOutlet", (0.085, 0.012, 0.085), (1.95, 1.789, 0.42), m_ps, bevel=0.006)
C.box("WallOutletA", (0.02, 0.006, 0.022), (1.95, 1.782, 0.435), m_black)
C.box("WallOutletB", (0.02, 0.006, 0.022), (1.95, 1.782, 0.405), m_black)

# ---------------- hanh lang day tro ben ngoai cua chinh (tuong Nam) + nha doi dien
# Mat ngoai tuong Nam o y=-1.92. Hanh lang: y -1.92..-3.30, tran 2.70, rong x -2.28..2.28.
CR_X0, CR_Y0, CR_Y1 = -2.28, -3.40, -1.92
CR_W = 4.56
CR_YC = (CR_Y0 + CR_Y1) * 0.5          # -2.66
CR_D = CR_Y1 - CR_Y0                   # 1.48
C.box("CorrFloor", (CR_W, CR_D, 0.10), (0.0, CR_YC, -0.05), m_corr_floor, tile=1.6)
C.box("CorrCeil", (CR_W, CR_D, 0.10), (0.0, CR_YC, 2.75), m_corr_ceil, tile=1.8)
C.box("CorrEndW", (0.12, CR_D, 2.70), (CR_X0, CR_YC, 1.35), m_ext, tile=2.0)
C.box("CorrEndE", (0.12, CR_D, 2.70), (-CR_X0, CR_YC, 1.35), m_ext, tile=2.0)
# lan can: tuong chan thap + moc + thanh sat ngang + thanh dung (nhin xuyen qua thay mua)
C.box("CorrParapet", (CR_W, 0.10, 0.95), (0.0, -3.35, 0.475), m_ext, tile=1.6)
C.box("CorrCoping", (CR_W, 0.19, 0.05), (0.0, -3.35, 0.975), m_conc, tile=1.2, bevel=0.008)
C.box("CorrRailTop", (CR_W, 0.04, 0.04), (0.0, -3.36, 1.25), m_rail, bevel=0.005)
C.box("CorrRailMid", (CR_W, 0.025, 0.025), (0.0, -3.36, 1.015), m_rail)
bars = []
nbar = int(CR_W / 0.115)
for i_ in range(nbar + 1):
    bx_ = -CR_W / 2 + 0.04 + i_ * (CR_W - 0.08) / nbar
    bars.append(C.cyl("CorrBar_%d" % i_, 0.008, 0.27, (bx_, -3.36, 1.115), m_rail, verts=8))
C.join(bars, "CorrRailing")
# mat ngoai tuong Nam: chan tuong son xanh (dado) + tuong tren + duong chi
C.box("ExtDado_L", (2.57, 0.02, 0.90), (-0.935, -1.935, 0.45), m_wall_low, tile=1.5)
C.box("ExtDado_R", (1.07, 0.02, 0.90), (1.685, -1.935, 0.45), m_wall_low, tile=1.5)
C.box("ExtDadoLine_L", (2.57, 0.012, 0.024), (-0.935, -1.949, 1.005), m_white)
C.box("ExtDadoLine_R", (1.07, 0.012, 0.024), (1.685, -1.949, 1.005), m_white)
C.box("ExtWall_L", (2.57, 0.02, 1.78), (-0.935, -1.93, 1.80), m_ext, tile=2.0)
C.box("ExtWall_R", (1.07, 0.02, 1.78), (1.685, -1.93, 1.80), m_ext, tile=2.0)
C.box("ExtWall_Top", (0.80, 0.02, 0.65), (0.75, -1.93, 2.375), m_ext, tile=2.0)
C.box("Threshold", (0.80, 0.05, 0.016), (0.75, -1.90, 0.008), m_conc, tile=0.5)
# bien so phong + hop cong to dien + ong dien
C.img_plane("CorrPlate", 0.17, 0.106, (1.33, -1.9412, 1.62), (90, 0, 0), "room_plate.png")
C.box("MeterBox", (0.24, 0.10, 0.34), (-0.55, -1.99, 1.55), m_ps, bevel=0.01)
C.box("MeterLid", (0.22, 0.014, 0.32), (-0.55, -2.047, 1.55), m_ps, bevel=0.006)
C.cyl("MeterDial", 0.045, 0.004, (-0.55, -2.056, 1.60), m_white, rot=(90, 0, 0), verts=20)
torus("MeterRim", 0.048, 0.005, (-0.55, -2.056, 1.60), (90, 0, 0), m_black, seg=20, ring=6)
C.cyl("MeterPipeUp", 0.011, 0.98, (-0.63, -1.955, 2.21), m_ps, verts=10)
C.cyl("MeterPipeDown", 0.011, 1.38, (-0.63, -1.955, 0.69), m_ps, verts=10)
# bong den huynh quang tren tran hanh lang (truoc cua)
C.box("CorrLampBase", (0.055, 0.66, 0.045), (0.80, -2.62, 2.678), m_ps, bevel=0.006)
C.cyl("CorrLampTube", 0.015, 0.56, (0.80, -2.62, 2.640), m_tube, rot=(90, 0, 0), verts=12)
for sgn_ in (-1, 1):
    C.cyl("CorrLampCap_%d" % sgn_, 0.018, 0.035, (0.80, -2.62 + sgn_ * 0.29, 2.640), m_ps, rot=(90, 0, 0), verts=12)
# day nha doi dien + vai cua so con thuc (nhin qua lan can)
C.box("FarBlock", (16.0, 0.4, 8.0), (0.0, -11.0, 2.6), m_far, tile=2.4)
for nm_, fx_, fz_, fw_, fh_, fem_ in [("FarWin1", -3.6, 3.3, 0.95, 0.85, 1.1), ("FarWin2", 1.5, 4.3, 0.85, 0.75, 0.8),
                                       ("FarWin3", 4.3, 2.5, 0.95, 0.85, 1.0), ("FarWin4", -1.1, 2.2, 0.85, 0.75, 0.55)]:
    C.img_plane(nm_, fw_, fh_, (fx_, -10.79, fz_), (-90, 0, 0), "room_window_glow.png", emit=fem_, rough=0.9)
C.box("FarRail", (16.0, 0.1, 0.9), (0.0, -8.2, 1.05), m_far, tile=1.8)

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
mk("MARK_DeskLamp", (lx, ly - 0.185, 1.14))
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


light("P_DeskLamp", 'POINT', (lx, ly - 0.2, 1.12), 40, (1.0, 0.78, 0.5))
light("P_Window", 'AREA', (2.3, 1.0, 1.7), 50, (0.55, 0.7, 1.0), rot=(0, 90, 0), size=1.0)
light("P_Ceil", 'POINT', (0, 0, 2.3), 8, (1.0, 0.85, 0.65))
cam = bpy.data.cameras.new("P_Cam"); cam.lens = 20
co = bpy.data.objects.new("P_Cam", cam)
bpy.context.scene.collection.objects.link(co)
co.location = (0.72, -1.05, 1.58)
d = Vector((0.2, 1.6, 0.95)) - Vector(co.location)
co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
bpy.context.scene.camera = co

# thong ke
tris = 0
for o in bpy.data.objects:
    if o.type == 'MESH':
        tris += sum(max(1, len(p.vertices) - 2) for p in o.data.polygons)
print("ROOM objects:", len(bpy.data.objects), "base tris:", tris)

C.save_blend("room.blend")
C.export_glb("room.glb")
print("ROOM ok")
