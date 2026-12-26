extends SceneBase
## CANH 2 – CHUYEN XE VE QUE & DI BO VAO NHA GO (00:15 -> 00:27).
## Ngoi sau xe om qua duong que co cay chuoi, luy tre, nha dan, dom dom, bau troi sao va ong gia mu ben duong.
## Sau khi xuong xe, giu nguyen goc nhin thu nhat di bo theo duong mon dat giua hai canh ruong vao khu nha go
## kha gia day du: Gian Phong Khach, Phong Ngu, Gian Bep va Nha Ve Sinh.

const ROAD_A := 9.0
const ROAD_K := 65.0
const OLD_MAN_Y := 150.0
const PART2_Y := 260.0
const END_Y := 343.6
const CRUISE := 4.5
const SILENCE_SEC := 52.0

var bike: Node3D
var bike_driver: Node3D
var bike_seat: Node3D
var headlight: SpotLight3D
var tail_light: OmniLight3D
var old_man: Node3D
var old_head: Node3D
var star_dome: MultiMeshInstance3D
var mist_particles: GPUParticles3D
var fireflies_road: GPUParticles3D
var fireflies_path: GPUParticles3D

var house_model: Node3D
var house_origin: Vector3 = Vector3.ZERO
var house_door_l: Node3D
var house_door_r: Node3D
var bedroom_door: Node3D
var wc_door: Node3D
var house_door_col: StaticBody3D
var bedroom_door_col: StaticBody3D
var wc_door_col: StaticBody3D
var house_door_it: Interactable
var bedroom_door_it: Interactable
var wc_door_it: Interactable

var _house_door_opened: bool = false
var _house_door_busy: bool = false
var _bedroom_opened: bool = false
var _bedroom_busy: bool = false
var _wc_opened: bool = false
var _wc_busy: bool = false
var _entered_courtyard: bool = false
var _entered_house: bool = false
var _indoor_ducked: bool = false
var _clock_t: float = 0.0

var ride_y: float = -12.0
var speed: float = CRUISE
var phase: String = "ride"       # ride | arrive | walk_home
var _bike_leaving: bool = false
var away_y: float = 0.0
var away_speed: float = 0.0
var stand_pos: Vector3 = Vector3.ZERO
var _t: float = 0.0
var _ride_stage: String = "part1" # part1 | silence | part2 | cruising_end
var _silence_speed: float = 4.0
var _part2_done: bool = false
var _passed_old: bool = false
var _insects_timer: float = 0.0
var _insects_duck: bool = false
var _head_tilt: float = 0.24
var _finishing: bool = false


static func road_x(y: float) -> float:
	return ROAD_A * sin(y / ROAD_K)


static func road_dx(y: float) -> float:
	return ROAD_A / ROAD_K * cos(y / ROAD_K)


func _ready() -> void:
	Game.busy = false
	Game.set_objectives([])
	load_model("res://Assets/Models/road.glb")
	_setup_env()
	_setup_stars()
	_setup_mist_and_fireflies()
	_setup_bike()
	_setup_old_man()
	_setup_house_estate()
	ride_y = mark_pos("RideStart").z * -1.0
	speed = CRUISE
	phase = "ride"
	_place_bike(ride_y)
	_setup_player()
	_update_player_on_bike()
	_update_stars_and_mist()
	Audio.loop("engine", -12.5, 0.7)
	Audio.loop("wind", -18.0, 1.0)
	Audio.loop("crickets", -11.0, 1.0)
	Game.ui.set_fade(1.0)
	Game.set_mouse_captured(true)
	Game.ui.hud.show_hint(9.0, "Di chuyển chuột để quan sát xung quanh  ·  E / Space tiếp tục thoại")
	_start_sequence()


func _setup_env() -> void:
	make_environment(Color(0.008, 0.011, 0.026), Color(0.24, 0.30, 0.52), 0.31, true, Color(0.042, 0.056, 0.092), 0.0105)
	var moon := DirectionalLight3D.new()
	moon.rotation_degrees = Vector3(-52.0, 35.0, 0.0)
	moon.light_color = Color(0.52, 0.63, 0.96)
	moon.light_energy = 0.22
	moon.shadow_enabled = false
	add_child(moon)


func _setup_stars() -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	var qm := QuadMesh.new()
	qm.size = Vector2(0.85, 0.85)
	var sm := StandardMaterial3D.new()
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	sm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	sm.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	sm.billboard_keep_scale = true
	sm.disable_fog = true
	sm.vertex_color_use_as_albedo = true
	sm.albedo_texture = load("res://Assets/Textures/tex_soft.png")
	qm.material = sm
	mm.mesh = qm
	var count := 440
	mm.instance_count = count
	var rng := RandomNumberGenerator.new()
	rng.seed = 202612
	var radius := 190.0
	for i in count:
		var az := rng.randf_range(0.0, TAU)
		var u := rng.randf_range(0.12, 0.995)
		var elev := asin(u)
		var dir := Vector3(cos(elev) * cos(az), sin(elev), cos(elev) * sin(az))
		var sc := rng.randf_range(0.38, 1.32)
		if rng.randf() < 0.09:
			sc = rng.randf_range(1.45, 2.15)
		mm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * sc), dir * radius))
		var horizon_fade := clampf((u - 0.12) / 0.22, 0.14, 1.0)
		var br := rng.randf_range(0.35, 0.96) * horizon_fade
		var tint := rng.randf()
		var col := Color(0.88, 0.92, 1.0, br)
		if tint < 0.22:
			col = Color(1.0, 0.93, 0.82, br)
		elif tint > 0.78:
			col = Color(0.76, 0.86, 1.0, br)
		mm.set_instance_color(i, col)
	star_dome = MultiMeshInstance3D.new()
	star_dome.name = "StarDome"
	star_dome.multimesh = mm
	star_dome.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(star_dome)


func _setup_mist_and_fireflies() -> void:
	# Lop suong nhe la da sat mat duong que
	mist_particles = add_particles(
		Vector3(road_x(ride_y), 0.32, -(ride_y + 18.0)),
		64, 5.5, Vector3(9.5, 0.28, 22.0),
		0.05, 0.22, Vector3(0.0, 0.0, 0.0),
		"tex_soft.png", Color(0.62, 0.70, 0.86, 0.035),
		3.8, false, Vector3(1, 0, 0), 180.0
	)
	# Dom dom bay la da ven ruong lua doc duong que
	fireflies_road = add_particles(
		Vector3(road_x(ride_y), 0.9, -(ride_y + 16.0)),
		34, 4.8, Vector3(11.0, 0.85, 20.0),
		0.08, 0.26, Vector3(0.0, 0.01, 0.0),
		"tex_soft.png", Color(0.78, 1.0, 0.36, 0.65),
		0.075, true, Vector3(0, 1, 0), 180.0
	)


func _update_stars_and_mist() -> void:
	if star_dome != null and Game.player != null and Game.player.camera != null:
		star_dome.global_position = Game.player.camera.global_position
	if phase == "walk_home" and Game.player != null:
		if mist_particles != null:
			mist_particles.global_position = Vector3(Game.player.global_position.x + 6.0, 0.36, Game.player.global_position.z)
	elif bike != null:
		if mist_particles != null:
			mist_particles.global_position = Vector3(bike.global_position.x, 0.32, bike.global_position.z - 18.0)
		if fireflies_road != null:
			fireflies_road.global_position = Vector3(bike.global_position.x, 0.95, bike.global_position.z - 16.0)


func hp(lx: float, ly: float, lz: float) -> Vector3:
	return house_origin + Vector3(lx, ly, lz)


func _hcol(lx: float, ly: float, lz: float, sx: float, sy: float, sz: float) -> StaticBody3D:
	return add_static_box(hp(lx, ly, lz), Vector3(sx, sy, sz))


func _hramp_x(x0: float, y0: float, x1: float, y1: float, zc: float, zw: float, thick: float = 0.40) -> StaticBody3D:
	var dx := x1 - x0
	var dy := y1 - y0
	var len_xy := sqrt(dx * dx + dy * dy)
	var ang := atan2(dy, dx)
	var mx := (x0 + x1) * 0.5 + sin(ang) * (thick * 0.5)
	var my := (y0 + y1) * 0.5 - cos(ang) * (thick * 0.5)
	var sb := add_static_box(hp(mx, my, zc), Vector3(len_xy, thick, zw))
	sb.rotation.z = ang
	return sb


func _hit_house(id: String, lx: float, ly: float, lz: float, sx: float, sy: float, sz: float, prompt_text: String, cb: Callable) -> Interactable:
	var it := Interactable.new()
	it.name = "IT_Home_" + id
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(sx, sy, sz)
	cs.shape = bs
	it.add_child(cs)
	it.position = hp(lx, ly, lz)
	it.prompt = prompt_text
	it.cb = cb
	add_child(it)
	it.set_meta("id", id)
	return it


func _setup_house_estate() -> void:
	house_origin = Vector3(road_x(END_Y) + 1.62, 0.0, -END_Y)
	var ps: PackedScene = load("res://Assets/Models/house_3gian.glb")
	if ps == null:
		push_error("Khong nap duoc house_3gian.glb")
		return
	house_model = ps.instantiate()
	house_model.name = "House3Gian"
	house_model.position = house_origin
	add_child(house_model)

	house_door_l = house_model.get_node_or_null("DoorHouseL") as Node3D
	house_door_r = house_model.get_node_or_null("DoorHouseR") as Node3D
	bedroom_door = house_model.get_node_or_null("DoorBedroom") as Node3D
	wc_door = house_model.get_node_or_null("DoorWC") as Node3D
	# Hai canh cua buc ban chinh khep ho, he anh den vang am tu gian phong khach hat ra tam cap
	if house_door_l != null:
		house_door_l.rotation.y = deg_to_rad(11.0)
	if house_door_r != null:
		house_door_r.rotation.y = -deg_to_rad(11.0)

	# Dom dom bay tren hai canh ruong doc duong mon dan vao nha
	fireflies_path = add_particles(
		hp(12.5, 0.95, 0.0),
		38, 5.2, Vector3(11.5, 0.55, 8.5),
		0.05, 0.18, Vector3(0.0, 0.008, 0.0),
		"tex_soft.png", Color(0.80, 1.0, 0.38, 0.72),
		0.068, true, Vector3(0, 1, 0), 180.0
	)

	# --- 1. Va cham mat dat: Duong be tong -> Duong dat -> San gach -> Hien -> Nha go 4 khu ---
	_hcol(-2.2, -0.21, 0.0, 5.2, 0.50, 18.0)
	_hcol(-4.4, 1.20, 0.0, 0.30, 2.60, 18.0)
	_hcol(-2.2, 1.20, -8.8, 5.2, 2.60, 0.30)
	_hcol(-2.2, 1.20, 8.8, 5.2, 2.60, 0.30)
	_hcol(-0.05, 1.20, -5.1, 0.30, 2.60, 7.5)
	_hcol(-0.05, 1.20, 5.1, 0.30, 2.60, 7.5)

	# Duong mon dat giua hai canh ruong
	_hramp_x(-0.2, 0.04, 4.0, 0.50, 0.0, 2.75)
	_hcol(14.0, 0.25, 0.0, 20.1, 0.50, 2.75)
	_hramp_x(23.9, 0.50, 24.35, 0.52, 0.0, 2.75)
	_hcol(12.1, 1.45, -1.36, 24.4, 2.40, 0.24)
	_hcol(12.1, 1.45, 1.36, 24.4, 2.40, 0.24)

	# Cong gach, tuong rao & san gach do mo rong (Z = -9.0 .. +12.6)
	_hcol(28.2, 0.26, 1.8, 8.6, 0.52, 21.6)
	_hcol(24.2, 1.75, -1.62, 0.66, 2.50, 0.66)
	_hcol(24.2, 1.75, 1.62, 0.66, 2.50, 0.66)
	_hcol(24.2, 1.60, -5.48, 0.36, 2.20, 7.15)
	_hcol(24.2, 1.60, 7.28, 0.36, 2.20, 10.75)
	_hcol(33.2, 1.65, -9.0, 18.2, 2.30, 0.36)
	_hcol(33.2, 1.65, 12.6, 18.2, 2.30, 0.36)
	_hcol(42.2, 1.65, 1.8, 0.36, 2.30, 21.8)
	_hcol(30.4, 1.25, 10.8, 1.65, 1.60, 2.05)
	for px_p in [25.6, 27.6, 29.6]:
		_hcol(px_p, 1.60, -7.55, 0.90, 2.20, 0.90)
		_hcol(px_p, 1.60, 10.85, 0.90, 2.20, 0.90)

	# Bac tam cap & Hien nha go (Z = -7.0 .. +11.6)
	_hramp_x(30.42, 0.52, 31.72, 0.97, 0.0, 4.75)
	_hcol(31.10, 1.15, -2.52, 1.45, 1.20, 0.26)
	_hcol(31.10, 1.15, 2.52, 1.45, 1.20, 0.26)
	_hcol(32.66, 0.485, 2.30, 1.96, 0.97, 18.7)
	_hcol(31.95, 1.65, -4.66, 0.30, 1.60, 4.40)
	_hcol(31.95, 1.65, 7.01, 0.30, 1.60, 9.05)
	_hcol(32.78, 2.30, -6.90, 1.75, 2.80, 0.24)
	_hcol(32.78, 2.30, 11.58, 1.75, 2.80, 0.24)

	# Nen nha go (Phong Khach + Phong Ngu + Gian Bep + Nha Ve Sinh, y=1.00)
	_hramp_x(33.42, 0.97, 33.78, 1.00, 0.0, 2.65)
	_hcol(37.41, 0.50, 2.30, 7.62, 1.00, 18.65)

	# Vach go bao quanh ngoai nha
	_hcol(33.62, 2.60, -4.12, 0.26, 3.30, 5.64)   # mat tien ben trai cua chinh
	_hcol(33.62, 2.60, 6.45, 0.26, 3.30, 10.30)   # mat tien ben phai cua chinh + bep
	house_door_col = _hcol(33.62, 2.30, 0.0, 0.26, 2.60, 2.60)
	_hcol(37.00, 2.70, -6.90, 6.85, 3.50, 0.26)   # vach hoi trai (phong ngu)
	_hcol(37.40, 2.60, 11.58, 7.65, 3.20, 0.26)   # vach hoi phai (bep & WC)
	_hcol(40.36, 2.70, -0.75, 0.26, 3.50, 12.35)  # vach hau nha chinh
	_hcol(40.77, 2.60, 5.40, 0.90, 3.20, 0.26)    # goc noi sang vach hau bep
	_hcol(41.18, 2.60, 8.50, 0.26, 3.20, 6.25)    # vach hau gian bep & WC

	# Vach ngan go Phong Ngu (Z = -2.40; cua tai X = 34.55 .. 35.50)
	_hcol(34.08, 2.60, -2.40, 0.93, 3.20, 0.20)
	_hcol(37.93, 2.60, -2.40, 4.86, 3.20, 0.20)
	bedroom_door_col = _hcol(35.02, 2.10, -2.40, 0.94, 2.20, 0.22)

	# Vach ngan go thong sang Gian Bep (Z = +5.40; vom cua mo rong tai X = 35.20 .. 37.30)
	_hcol(34.41, 2.60, 5.40, 1.58, 3.20, 0.22)
	_hcol(38.83, 2.60, 5.40, 3.06, 3.20, 0.22)

	# Vach go Nha Ve Sinh (X = 38.15..41.18, Z = +9.10..+11.58; cua tai X = 38.15, Z = 9.45..10.35)
	_hcol(39.66, 2.40, 9.10, 3.04, 2.85, 0.18)
	_hcol(38.15, 2.40, 9.27, 0.18, 2.85, 0.35)
	_hcol(38.15, 2.40, 10.96, 0.18, 2.85, 1.24)
	wc_door_col = _hcol(38.15, 2.05, 9.90, 0.20, 2.10, 0.90)

	# Cot go chinh & Noi that trong 4 khu:
	# 1) Phong Khach
	_hcol(35.55, 2.60, 2.40, 0.38, 3.20, 0.38)
	_hcol(38.45, 2.60, 2.40, 0.38, 3.20, 0.38)
	_hcol(39.42, 1.85, 0.0, 1.12, 1.80, 2.24)     # ban tho gia tien
	_hcol(36.25, 1.55, 0.0, 1.86, 1.10, 2.24)     # bo truong ky + ban tra
	_hcol(39.72, 1.75, 3.85, 0.66, 1.50, 1.90)    # tu che & dong ho qua lac
	# 2) Phong Ngu
	_hcol(38.25, 1.50, -5.25, 2.14, 1.10, 1.76)   # giuong go cham
	_hcol(39.85, 1.35, -3.65, 0.52, 0.80, 0.56)   # tu dau giuong
	_hcol(34.35, 2.05, -5.55, 0.70, 2.10, 1.60)   # tu quan ao go
	_hcol(36.20, 1.40, -6.25, 1.08, 0.85, 0.85)   # ban go nho
	# 3) Gian Bep
	_hcol(35.85, 1.55, 7.35, 1.92, 1.10, 1.92)    # ban an tron + 4 ghe go
	_hcol(40.55, 1.45, 7.42, 1.00, 1.00, 2.90)    # be bep go & bep nau
	_hcol(34.30, 1.75, 9.85, 0.68, 1.60, 2.45)    # chan bat go & chum nuoc
	# 4) Nha Ve Sinh
	_hcol(40.62, 1.40, 10.95, 0.72, 0.85, 0.48)   # bon cau su
	_hcol(39.40, 1.45, 11.22, 0.80, 0.95, 0.54)   # bon rua mat & guong
	_hcol(40.62, 1.35, 9.62, 0.84, 0.75, 0.80)    # be nuoc nho

	# --- 2. Anh sang dem am ap cho duong mon, san va ca 4 phong trong nha go ---
	add_omni(hp(1.2, 4.8, -2.1), Color(0.95, 0.82, 0.58), 0.85, 14.0, false, 1.2)    # den dau duong mon
	add_omni(hp(24.8, 2.9, 0.0), Color(1.0, 0.76, 0.45), 0.58, 10.5, false, 1.3)     # den cong san
	add_omni(hp(32.75, 3.35, 0.0), Color(1.0, 0.76, 0.44), 1.35, 12.5, true, 1.25)   # den hien
	add_omni(hp(36.8, 4.25, 0.4), Color(1.0, 0.78, 0.48), 1.75, 12.0, true, 1.15)    # den gian phong khach
	add_omni(hp(39.1, 2.65, 0.0), Color(1.0, 0.34, 0.12), 0.55, 3.6, false, 1.4)     # 2 ngon den tho do
	add_omni(hp(37.2, 3.55, -4.65), Color(1.0, 0.74, 0.42), 0.88, 7.8, false, 1.25)  # den phong ngu
	add_omni(hp(39.85, 1.95, -3.65), Color(1.0, 0.66, 0.32), 0.45, 3.4, false, 1.4)  # den ngu dau giuong
	add_omni(hp(36.5, 3.65, 7.60), Color(1.0, 0.77, 0.46), 1.15, 9.5, false, 1.2)    # den gian bep
	add_omni(hp(40.35, 2.15, 6.55), Color(1.0, 0.38, 0.12), 0.42, 2.8, false, 1.5)   # anh than hong bep cui
	add_omni(hp(39.45, 3.45, 10.30), Color(0.94, 0.92, 0.84), 0.78, 5.2, false, 1.2) # den nha ve sinh

	# --- 3. Cac cua go va diem tuong tac trong 4 khu nha go ---
	house_door_it = _hit_house("door_main", 33.55, 2.15, 0.0, 0.55, 2.35, 2.55, "Đẩy cửa bước vào phòng khách", _on_house_door)
	bedroom_door_it = _hit_house("door_bed", 35.02, 2.05, -2.40, 0.96, 2.10, 0.48, "Mở cửa phòng ngủ", _on_bedroom_door)
	wc_door_it = _hit_house("door_wc", 38.15, 2.02, 9.90, 0.48, 2.05, 0.92, "Mở cửa nhà vệ sinh", _on_wc_door)

	_hit_house("altar", 39.15, 2.30, 0.0, 1.15, 1.50, 2.15, "Quan sát bàn thờ gia tiên", func() -> void: await Game.talk(D.home_altar()))
	_hit_house("truong_ky", 36.25, 1.65, 0.0, 1.85, 0.95, 2.20, "Quan sát bộ trường kỷ phòng khách", func() -> void: await Game.talk(D.home_truong_ky()))
	_hit_house("tu_che", 39.65, 1.95, 3.85, 0.75, 1.45, 1.85, "Quan sát tủ chè & đồng hồ", func() -> void: await Game.talk(D.home_tu_che()))
	_hit_house("bed", 38.25, 1.55, -5.25, 2.10, 0.95, 1.72, "Quan sát giường ngủ", func() -> void: await Game.talk(D.home_sap_gu()))
	_hit_house("wardrobe", 34.45, 2.05, -5.55, 0.75, 1.95, 1.55, "Quan sát tủ quần áo gỗ", func() -> void: await Game.talk(D.home_wardrobe()))
	_hit_house("dining", 35.85, 1.65, 7.35, 1.85, 0.95, 1.85, "Quan sát bàn ăn gian bếp", func() -> void: await Game.talk(D.home_dining()))
	_hit_house("stove", 40.40, 1.85, 6.85, 0.95, 1.05, 1.65, "Quan sát bếp nấu", func() -> void: await Game.talk(D.home_stove()))
	_hit_house("cupboard", 34.35, 1.85, 9.50, 0.75, 1.55, 1.55, "Quan sát chạn bát gỗ", func() -> void: await Game.talk(D.home_cupboard()))
	_hit_house("wc_mirror", 39.40, 2.15, 11.25, 0.80, 1.25, 0.55, "Soi gương nhà vệ sinh", func() -> void: await Game.talk(D.home_wc_mirror()))


func _on_house_door() -> void:
	if _house_door_opened or _house_door_busy:
		return
	_house_door_busy = true
	_house_door_opened = true
	house_door_it.enabled = false
	house_door_it.prompt = ""
	if house_door_col != null:
		house_door_col.collision_layer = 0
	Audio.play("door_creak", -4.5, 0.88)
	var tw := create_tween().set_parallel(true).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	if house_door_l != null:
		tw.tween_property(house_door_l, "rotation:y", deg_to_rad(84.0), 1.05)
	if house_door_r != null:
		tw.tween_property(house_door_r, "rotation:y", -deg_to_rad(84.0), 1.05)
	await tw.finished
	_house_door_busy = false


func _on_bedroom_door() -> void:
	if _bedroom_opened or _bedroom_busy:
		return
	_bedroom_busy = true
	_bedroom_opened = true
	bedroom_door_it.enabled = false
	bedroom_door_it.prompt = ""
	if bedroom_door_col != null:
		bedroom_door_col.collision_layer = 0
	Audio.play("door_creak", -6.0, 1.02)
	if bedroom_door != null:
		var tw := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
		tw.tween_property(bedroom_door, "rotation:y", deg_to_rad(84.0), 0.82)
		await tw.finished
	_bedroom_busy = false


func _on_wc_door() -> void:
	if _wc_opened or _wc_busy:
		return
	_wc_busy = true
	_wc_opened = true
	wc_door_it.enabled = false
	wc_door_it.prompt = ""
	if wc_door_col != null:
		wc_door_col.collision_layer = 0
	Audio.play("door_creak", -6.5, 1.08)
	if wc_door != null:
		var tw := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
		tw.tween_property(wc_door, "rotation:y", -deg_to_rad(82.0), 0.78)
		await tw.finished
	_wc_busy = false


func _setup_bike() -> void:
	bike = load("res://Assets/Models/motorbike.glb").instantiate()
	bike.name = "Bike"
	add_child(bike)
	bike_driver = bike.get_node_or_null("Driver") as Node3D
	bike_seat = bike.get_node_or_null("MARK_Seat")
	var hl_anchor := bike.get_node_or_null("MARK_Headlight")
	headlight = SpotLight3D.new()
	bike.add_child(headlight)
	headlight.position = hl_anchor.position if hl_anchor != null else Vector3(0, 0.93, -0.66)
	headlight.rotation_degrees = Vector3(-5.5, 0.0, 0.0)
	headlight.light_color = Color(1.0, 0.92, 0.76)
	headlight.light_energy = 16.5
	headlight.spot_range = 56.0
	headlight.spot_angle = 31.0
	headlight.spot_attenuation = 0.82
	headlight.shadow_enabled = true
	headlight.light_specular = 0.9
	# Anh sang phu mem tu mat dong ho & den pha tan xa nhe len lung bac tai xe
	var dash_glow := OmniLight3D.new()
	bike.add_child(dash_glow)
	dash_glow.position = Vector3(0.0, 1.12, -0.34)
	dash_glow.light_color = Color(0.75, 0.95, 0.80)
	dash_glow.light_energy = 0.22
	dash_glow.omni_range = 0.95
	tail_light = OmniLight3D.new()
	bike.add_child(tail_light)
	tail_light.position = bp(0.0, -1.08, 0.72)
	tail_light.light_color = Color(1.0, 0.15, 0.1)
	tail_light.light_energy = 0.28
	tail_light.omni_range = 1.2


func _setup_old_man() -> void:
	old_man = load("res://Assets/Models/old_man.glb").instantiate()
	old_man.name = "OldMan"
	add_child(old_man)
	old_man.position = mark_pos("OldMan")
	old_man.rotation.y = PI * 0.5     # huong ra duong (phia -X)
	old_head = old_man.get_node_or_null("Head")
	if old_head != null:
		old_head.rotation.z = _head_tilt
	# Anh trang lanh nhe phac vien bong ong gia mu dung bat dong ben duong
	add_omni(old_man.position + Vector3(0.55, 2.15, 0.25), Color(0.52, 0.66, 0.96), 0.22, 4.2, false, 1.3)


func _setup_player() -> void:
	var p: Player = Game.player
	p.look_enabled = true
	p.pitch_min = deg_to_rad(-48.0)
	p.pitch_max = deg_to_rad(62.0)
	p.yaw_limit = PI
	p.set_mode("look")
	p.set_view(0.0, deg_to_rad(-4.0))


func _start_sequence() -> void:
	_ride_stage = "part1"
	_part2_done = false
	await Game.fade_in(1.6)
	if not is_inside_tree() or _finishing:
		return
	await Game.title_card("00:15", "TRÊN ĐƯỜNG VỀ QUÊ", 2.6, false)
	if not is_inside_tree() or _finishing or phase != "ride":
		return
	await Game.wait(0.8)
	if phase == "ride" and is_inside_tree():
		await Game.talk(D.ride_driver_part1())
	if not is_inside_tree() or _finishing or phase != "ride":
		return
	_ride_stage = "silence"
	var dist_to_p2: float = maxf(PART2_Y - ride_y, 90.0)
	_silence_speed = clampf(dist_to_p2 / SILENCE_SEC, 3.0, 5.2)
	var elapsed_silence: float = 0.0
	while elapsed_silence < SILENCE_SEC and ride_y < PART2_Y and phase == "ride" and is_inside_tree():
		await get_tree().process_frame
		elapsed_silence += get_process_delta_time()
	if not is_inside_tree() or _finishing or phase != "ride":
		return
	while (ride_y < OLD_MAN_Y + 18.0 or _insects_duck) and phase == "ride" and is_inside_tree():
		await get_tree().process_frame
	if not is_inside_tree() or _finishing or phase != "ride":
		return
	_ride_stage = "part2"
	await Game.talk(D.ride_driver_part2())
	_part2_done = true
	_ride_stage = "cruising_end"


func _place_bike(y: float) -> void:
	var x := road_x(y)
	var dx := road_dx(y)
	var yaw: float = -atan(dx)
	var bob := 0.0
	var curve_lean := 0.0
	if phase == "ride" or phase == "arrive" or _bike_leaving:
		bob = sin(_t * 9.2) * 0.0055 + sin(_t * 3.1) * 0.009
		curve_lean = clampf(-dx * 0.14 * (speed / CRUISE), -0.045, 0.045)
	bike.position = Vector3(x, 0.0 + bob, -y)
	bike.rotation = Vector3(sin(_t * 2.3) * 0.007, yaw, curve_lean + sin(_t * 1.7) * 0.011)
	if bike_driver != null:
		var talk_nod := (sin(_t * 3.4) * 0.018) if (Game.ui != null and Game.ui.dialogue.active and phase == "ride") else 0.0
		var talk_turn := (sin(_t * 1.3) * 0.035) if (Game.ui != null and Game.ui.dialogue.active and phase == "ride") else 0.0
		bike_driver.rotation = Vector3(sin(_t * 1.8) * 0.009 + talk_nod, talk_turn, curve_lean * 0.55)


func _update_player_on_bike() -> void:
	var p: Player = Game.player
	if p == null or bike_seat == null:
		return
	var seat_world: Vector3 = bike.to_global(bike_seat.position)
	p.global_position = seat_world + Vector3(0.0, -1.58, 0.0)
	p.base_rotation_y = bike.rotation.y
	if p.mode == "look" or p.mode == "dialogue" or p.mode == "locked":
		p.rotation.y = p.base_rotation_y + p.view_yaw


func _update_old_man(delta: float) -> void:
	if old_head == null or old_man == null or bike == null:
		return
	var dist: float = old_man.global_position.distance_to(bike.global_position)
	if dist > 95.0:
		return
	var local_target: Vector3 = old_man.to_local(bike.global_position + Vector3(0, 1.2, 0))
	var desired: float = atan2(-local_target.x, -local_target.z)
	desired = clampf(desired, deg_to_rad(-115.0), deg_to_rad(115.0))
	old_head.rotation.y = lerp_angle(old_head.rotation.y, desired, clampf(delta * 2.6, 0.0, 1.0))


func _process(delta: float) -> void:
	_t += delta
	match phase:
		"ride":
			var remain: float = END_Y - ride_y
			var target_speed: float = CRUISE
			match _ride_stage:
				"part1":
					if ride_y > 105.0:
						target_speed = clampf((126.0 - ride_y) * 0.08, 0.0, 1.5)
					elif Game.busy:
						target_speed = 3.6
					else:
						target_speed = CRUISE
				"silence":
					target_speed = _silence_speed
				"part2":
					if remain < 22.0:
						target_speed = clampf((remain - 6.0) * 0.18, 0.0, 2.5)
					else:
						target_speed = 3.8
				"cruising_end":
					if remain < 28.0:
						target_speed = CRUISE * clampf(remain / 28.0, 0.14, 1.0)
					else:
						target_speed = CRUISE + 0.5
			speed = move_toward(speed, target_speed, 2.2 * delta)
			ride_y += speed * delta
			if not _part2_done and ride_y > END_Y - 5.0:
				ride_y = END_Y - 5.0
			_place_bike(ride_y)
			_update_player_on_bike()
			_update_old_man(delta)
			_update_insects(delta)
			if _part2_done and ride_y >= END_Y:
				ride_y = END_Y
				speed = 0.0
				_place_bike(ride_y)
				_update_player_on_bike()
				phase = "arrive"
				_on_arrive()
		"arrive":
			_update_player_on_bike()
			_update_old_man(delta)
		"walk_home":
			if _bike_leaving:
				away_speed = move_toward(away_speed, 4.8, 3.2 * delta)
				away_y += away_speed * delta
				_place_bike(away_y)
				if away_y > END_Y + 72.0:
					bike.visible = false
					_bike_leaving = false
			_update_old_man(delta)
			_update_walk_home(delta)
	_update_stars_and_mist()


func _update_walk_home(delta: float) -> void:
	var p: Player = Game.player
	if p == null:
		return
	var lx: float = p.global_position.x - house_origin.x
	var lz: float = p.global_position.z - house_origin.z

	if not _entered_courtyard and lx > 24.4 and lz > -8.8 and lz < 12.2:
		_entered_courtyard = true
		Game.complete_objective("walk_path")

	var inside_now: bool = lx > 33.85 and lx < 41.2 and lz > -6.9 and lz < 11.5
	if inside_now != _indoor_ducked:
		_indoor_ducked = inside_now
		if inside_now:
			Audio.set_loop_volume("crickets", -19.5, 1.0)
			Audio.set_loop_volume("wind", -28.0, 1.0)
		else:
			Audio.set_loop_volume("crickets", -12.0, 1.0)
			Audio.set_loop_volume("wind", -20.0, 1.0)

	if inside_now and not _entered_house and not Game.busy:
		_entered_house = true
		Game.complete_objective("enter_house")
		_trigger_enter_home_thought()

	# Tieng tich tac 3D cua chiec dong ho qua lac go trong phong khach
	if lx > 29.0:
		_clock_t += delta
		if _clock_t >= 1.0:
			_clock_t -= 1.0
			Audio.play_at("clock_tick", hp(40.1, 2.9, 3.85), -13.5, randf_range(0.98, 1.02))


func _trigger_enter_home_thought() -> void:
	await Game.wait(0.6)
	if is_inside_tree() and not Game.busy:
		await Game.talk(D.enter_home_thought())
		Game.set_objectives([])


func _update_insects(delta: float) -> void:
	if not _passed_old and ride_y >= OLD_MAN_Y - 0.6:
		_passed_old = true
		_insects_duck = true
		_insects_timer = 2.0
		Audio.set_loop_volume("crickets", -60.0, 0.05)
		Audio.set_loop_volume("wind", -26.0, 0.15)
	if _insects_duck:
		_insects_timer -= delta
		if _insects_timer <= 0.0:
			_insects_duck = false
			Audio.set_loop_volume("crickets", -11.0, 0.6)
			Audio.set_loop_volume("wind", -18.0, 0.6)


func _on_arrive() -> void:
	Game.busy = true
	Audio.set_loop_volume("engine", -20.0, 0.6)
	await Game.wait(0.9)
	await Game.talk(D.arrive())
	await _dismount()
	phase = "walk_home"
	_bike_leaving = true
	away_y = END_Y
	away_speed = 0.0
	if fireflies_road != null:
		fireflies_road.emitting = false
	Game.busy = false
	Game.set_mouse_captured(true)
	Game.player.set_mode("walk")
	Game.ui.hud.show_hint(12.0)
	Game.set_objectives([
		["walk_path", "Đi theo đường đất qua cánh đồng vào sân nhà", false],
		["enter_house", "Bước vào trong ngôi nhà gỗ", false],
	])
	Audio.set_loop_volume("engine", -10.0, 0.4)
	await Game.wait(0.6)
	Audio.stop_loop("engine", 2.8)
	Audio.set_loop_volume("wind", -20.0, 1.5)
	Audio.set_loop_volume("crickets", -12.0, 1.5)
	await Game.wait(1.2)
	if is_inside_tree():
		await Game.title_card("00:27", "QUÊ NHÀ", 3.4, false)


func _dismount() -> void:
	var p: Player = Game.player
	if p == null:
		return
	var start_world_yaw := wrapf(p.rotation.y, -PI, PI)
	var start_pitch := p.view_pitch
	stand_pos = hp(-0.65, 0.05, 0.0)
	var target_yaw := -PI * 0.46
	p.set_mode("locked")
	p.base_rotation_y = 0.0
	p.pitch_min = deg_to_rad(-75.0)
	p.pitch_max = deg_to_rad(75.0)
	var tw := create_tween().set_parallel(true).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_property(p, "global_position", stand_pos, 0.55)
	tw.tween_method(func(a: float) -> void:
		var yw := lerp_angle(start_world_yaw, target_yaw, a)
		p.rotation.y = yw
		p.set_view(yw, lerpf(start_pitch, -0.02, a))
	, 0.0, 1.0, 0.55)
	await tw.finished
	Audio.play("step1", -14.0, 0.96)
