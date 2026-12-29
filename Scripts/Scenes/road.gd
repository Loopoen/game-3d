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
const SCARE_Y := 131.0            # vi tri (doc duong) bat dau man hut - truoc cho ong gia dung ben duong
const HEADLIGHT_BASE := 16.5
const ENV_AMB := 0.40
const MOON_E := 0.30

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
var door_latch: Node3D
var parents_door: Node3D
var hanh_door: Node3D
var wc_door: Node3D
var hanh_luggage: Node3D
var food_cover: Node3D
var meal_food: Node3D
var house_door_col: StaticBody3D
var parents_door_col: StaticBody3D
var hanh_door_col: StaticBody3D
var wc_door_col: StaticBody3D
var house_door_it: Interactable
var parents_door_it: Interactable
var hanh_door_it: Interactable
var wc_door_it: Interactable
var luggage_it: Interactable
var dining_it: Interactable
var hanh_bed_it: Interactable
var ong_long_it: Interactable

var _house_door_state: String = "ajar" # ajar | open | closed_night | open_morning
var _house_door_busy: bool = false
var _parents_opened: bool = false
var _parents_busy: bool = false
var _hanh_opened: bool = false
var _hanh_busy: bool = false
var _wc_opened: bool = false
var _wc_busy: bool = false
var _entered_courtyard: bool = false
var _entered_house: bool = false
var _luggage_placed: bool = false
var _mom_called: bool = false
var _door_closed_night: bool = false
var _ate_dinner: bool = false
var _morning_5am: bool = false
var _home_seq_busy: bool = false
var _indoor_ducked: bool = false
var _clock_t: float = 0.0
var _dev_home: bool = false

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

# --- man hut (jump scare) tren duong
var dash_light: OmniLight3D
var _scare_active: bool = false
var _scare_done: bool = false
var _scare_phase: String = ""
var _scare_t: float = 0.0
var _scare_speed_target: float = 0.0
var _scare_shake: float = 0.0
var _scare_shake_hold: float = 0.0
var _scare_shake_rate: float = 0.08
var _scare_fov_target: float = 72.0
var _scare_fov_base: float = 72.0
var _scare_flash_on: bool = false
var _scare_head_t0: float = 0.0
var _scare_jump_t0: float = 0.0
var _scare_jump_base_cam: Vector3 = Vector3.ZERO
var _scare_jump_fwd: Vector3 = Vector3.FORWARD
var _scare_jump_right: Vector3 = Vector3.RIGHT
var _scare_jump_yaw: float = 0.0
var _scare_white: float = 0.0
var _scare_black: float = 0.0
var _scare_overlay: ColorRect
var _scare_mat: ShaderMaterial
var _scare_flash_omni: OmniLight3D
var _scare_body: Node3D
var _scare_rim: OmniLight3D
var _eye_mats: Array[BaseMaterial3D] = []
var _face_mats: Array[BaseMaterial3D] = []
var _face_orig: Array = []
const EYE_ENERGY_BASE := 1.6
var _scare_grain: float = 0.0
var _scare_vignette: float = 0.0
var _scare_aberration: float = 0.0
var _scare_fear: float = 0.0
var _scare_eye: float = 1.0          # he so phat sang mat: 0 = nham mat, 1 = binh thuong, >1 = ruc sang
var _scare_pale: float = 0.0         # 0..1 da mat xac xanh tai
var _scare_void: float = 0.0         # 1 = mat dien hoan toan (ambient/moon/suong/sao tat sach, chi con mat phat sang)
var _scare_void_target: float = 0.0
var _scare_blackout_t0: float = 0.0
var _scare_black_step: int = -1
var _scare_crack_step: int = -1
var _flicker: float = 1.0
var _flicker_base: float = 1.0
var _hl_a: float = 1.0
var _pre_scare_started: bool = false
var _world_env: Environment
var _moon: DirectionalLight3D
var _scare_dim: float = 0.0        # 1 = tat gan het anh sang troi (chi con chop sang tren mat ong gia)
var _scare_dim_target: float = 0.0
var _dev_ride_y: float = -1.0


static func road_x(y: float) -> float:
	return ROAD_A * sin(y / ROAD_K)


static func road_dx(y: float) -> float:
	return ROAD_A / ROAD_K * cos(y / ROAD_K)


func _ready() -> void:
	if _needs_bootstrap("road"):
		return
	Game.busy = false
	Game.set_objectives([])
	_adopt_or_load_model()
	_setup_env()
	_setup_stars()
	_setup_mist_and_fireflies()
	_setup_bike()
	_setup_old_man()
	_setup_scare_fx()
	_setup_house_estate()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--ridey="):
			_dev_ride_y = float(a.substr(8))
		elif a == "--home":
			_dev_home = true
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


func _adopt_or_load_model() -> void:
	# Neu Road.tscn da dat san road_fix.glb lam con "road_fix" thi dung luon, khong nap trung
	var existing := get_node_or_null("road_fix") as Node3D
	if existing == null:
		load_model("res://Assets/Models/road_fix.glb")
	else:
		model = existing
		model.name = "Model"
		model.transform = Transform3D.IDENTITY
		model.top_level = false
		for c in model.get_children():
			var nm := String(c.name)
			if nm.begins_with("MARK_"):
				marks[nm.substr(5)] = c
	_fix_night_foliage()


func _fix_night_foliage() -> void:
	# La cay / co trong road_fix.glb co emissive (tu phat sang) -> ban dem sang ruc.
	# Tat emission va lam toi mau la/co cho hop voi canh dem (giu y nguyen cua so sang h_win_lit).
	if model == null:
		return
	var cache := {}
	for n in model.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if mi.mesh == null:
			continue
		for s in mi.mesh.get_surface_count():
			var src := mi.mesh.surface_get_material(s) as StandardMaterial3D
			if src == null:
				continue
			var nm := src.resource_name.to_lower()
			if not (nm.contains("leaf") or nm.contains("grass") or nm.contains("tuft") or nm.contains("rice")):
				continue
			var key := "%d:%d" % [mi.mesh.get_instance_id(), s]
			var mat: StandardMaterial3D = cache.get(key)
			if mat == null:
				mat = src.duplicate() as StandardMaterial3D
				mat.emission_enabled = false
				var c := mat.albedo_color
				mat.albedo_color = Color(c.r * 0.55, c.g * 0.62, c.b * 0.55, c.a)
				cache[key] = mat
			mi.set_surface_override_material(s, mat)


func _setup_env() -> void:
	var we := make_environment(Color(0.008, 0.011, 0.026), Color(0.26, 0.32, 0.55), ENV_AMB, true, Color(0.045, 0.060, 0.098), 0.0095)
	_world_env = we.environment
	var moon := DirectionalLight3D.new()
	_moon = moon
	moon.rotation_degrees = Vector3(-52.0, 35.0, 0.0)
	moon.light_color = Color(0.52, 0.63, 0.96)
	moon.light_energy = MOON_E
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
	door_latch = house_model.get_node_or_null("DoorLatch") as Node3D
	parents_door = house_model.get_node_or_null("DoorParents") as Node3D
	hanh_door = house_model.get_node_or_null("DoorHanh") as Node3D
	wc_door = house_model.get_node_or_null("DoorWC") as Node3D
	hanh_luggage = house_model.get_node_or_null("HanhLuggage") as Node3D
	food_cover = house_model.get_node_or_null("FoodCover") as Node3D
	meal_food = house_model.get_node_or_null("MealFood") as Node3D
	# Hai canh cua buc ban chinh khep ho, he anh den vang am tu gian phong khach hat ra tam cap
	if house_door_l != null:
		house_door_l.rotation.y = deg_to_rad(11.0)
	if house_door_r != null:
		house_door_r.rotation.y = -deg_to_rad(11.0)
	if door_latch != null:
		door_latch.visible = false
	if hanh_luggage != null:
		hanh_luggage.visible = false

	# Dom dom bay tren hai canh ruong doc duong mon dan vao nha
	fireflies_path = add_particles(
		hp(12.5, 0.95, 0.0),
		38, 5.2, Vector3(11.5, 0.55, 8.5),
		0.05, 0.18, Vector3(0.0, 0.008, 0.0),
		"tex_soft.png", Color(0.80, 1.0, 0.38, 0.72),
		0.068, true, Vector3(0, 1, 0), 180.0
	)

	# --- 1. Va cham mat dat: Duong be tong -> Duong dat -> San gach -> Hien -> Nha go 5 khong gian ---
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

	# Cong gach, tuong rao & san gach do bao quanh (Z = -9.2 .. +13.6, X = 24.0 .. 43.2)
	_hcol(28.0, 0.26, 2.2, 8.2, 0.52, 22.8)
	_hcol(37.5, 0.26, -8.1, 11.4, 0.52, 2.2)
	_hcol(37.5, 0.26, 12.95, 11.4, 0.52, 1.3)
	_hcol(24.2, 1.75, -1.62, 0.66, 2.50, 0.66)
	_hcol(24.2, 1.75, 1.62, 0.66, 2.50, 0.66)
	_hcol(24.2, 1.60, -5.55, 0.36, 2.20, 7.35)
	_hcol(24.2, 1.60, 7.75, 0.36, 2.20, 11.75)
	_hcol(33.65, 1.65, -9.20, 19.1, 2.30, 0.36)
	_hcol(33.65, 1.65, 13.60, 19.1, 2.30, 0.36)
	_hcol(43.20, 1.65, 2.20, 0.36, 2.30, 23.0)
	_hcol(30.4, 1.25, 11.5, 1.65, 1.60, 2.05)
	for px_p in [25.6, 27.6, 29.6]:
		_hcol(px_p, 1.60, -7.65, 0.90, 2.20, 0.90)
		_hcol(px_p, 1.60, 11.65, 0.90, 2.20, 0.90)

	# Bac tam cap & Hien nha go (Z = -7.0 .. +12.35)
	_hramp_x(30.42, 0.52, 31.72, 0.97, 0.0, 4.75)
	_hcol(31.10, 1.15, -2.52, 1.45, 1.20, 0.26)
	_hcol(31.10, 1.15, 2.52, 1.45, 1.20, 0.26)
	_hcol(32.66, 0.485, 2.70, 1.96, 0.97, 19.35)
	_hcol(31.95, 1.65, -4.66, 0.30, 1.60, 4.40)
	_hcol(31.95, 1.65, 7.34, 0.30, 1.60, 9.75)
	_hcol(32.78, 2.30, -6.90, 1.75, 2.80, 0.24)
	_hcol(32.78, 2.30, 12.30, 1.75, 2.80, 0.24)

	# Nen nha go (Phong Ba Me + Phong Khach + Phong Hanh + Gian Bep + Nha Ve Sinh, y=1.00)
	_hramp_x(33.42, 0.97, 33.78, 1.00, 0.0, 2.65)
	_hcol(37.73, 0.50, 2.70, 8.26, 1.00, 19.32)

	# Vach go bao quanh ngoai nha (X = 33.62 .. 41.80, Z = -6.90 .. +12.30)
	_hcol(33.62, 2.60, -4.11, 0.24, 3.30, 5.58)    # mat tien ben trai cua chinh
	_hcol(33.62, 2.60, 6.81, 0.24, 3.30, 10.98)    # mat tien ben phai cua chinh + sanh + bep
	house_door_col = _hcol(33.62, 2.30, 0.0, 0.26, 2.60, 2.64)
	_hcol(37.71, 2.70, -6.90, 8.22, 3.50, 0.24)    # vach hoi trai (phong ngu ba me)
	_hcol(37.71, 2.60, 12.30, 8.22, 3.20, 0.24)    # vach hoi phai (gian bep & WC)
	_hcol(41.80, 2.70, 2.70, 0.24, 3.50, 19.24)    # vach hau lien mach toan nha

	# 1) Vach ngan Phong Ngu Cua Ba Me (Z = -2.40; cua DoorParents tai X = 34.58 .. 35.50)
	_hcol(34.10, 2.60, -2.40, 0.96, 3.20, 0.20)
	_hcol(38.65, 2.60, -2.40, 6.30, 3.20, 0.20)
	parents_door_col = _hcol(35.04, 2.08, -2.40, 0.94, 2.16, 0.22)

	# 2) Vach ngan Phong Ngu Cua Hanh (Z = +2.40 tu X = 36.55..41.80; mat truoc X = 36.55, cua DoorHanh tai Z = 3.65..4.57)
	_hcol(39.18, 2.60, 2.40, 5.26, 3.20, 0.20)
	_hcol(36.55, 2.60, 3.02, 0.20, 3.20, 1.25)
	_hcol(36.55, 2.60, 5.38, 0.20, 3.20, 1.63)
	hanh_door_col = _hcol(36.55, 2.08, 4.11, 0.22, 2.16, 0.94)

	# 3) Vach ngan sang Gian Bep (Z = +6.20; vom cua mo rong tai X = 34.15 .. 35.95)
	_hcol(33.89, 2.60, 6.20, 0.55, 3.20, 0.20)
	_hcol(38.88, 2.60, 6.20, 5.86, 3.20, 0.20)

	# 4) Vach go Nha Ve Sinh (X = 38.75..41.80, Z = +9.80..+12.30; cua DoorWC tai X = 38.75, Z = 10.16..11.04)
	_hcol(40.27, 2.40, 9.80, 3.06, 2.80, 0.18)
	_hcol(38.75, 2.40, 9.98, 0.18, 2.80, 0.36)
	_hcol(38.75, 2.40, 11.67, 0.18, 2.80, 1.26)
	wc_door_col = _hcol(38.75, 2.05, 10.60, 0.20, 2.10, 0.90)

	# Cot go chinh & Noi that trong 5 khu:
	# - Phong Khach & Gian Tho
	_hcol(36.05, 2.60, -2.40, 0.36, 3.20, 0.36)
	_hcol(39.15, 2.60, -2.40, 0.36, 3.20, 0.36)
	_hcol(36.55, 2.60, 2.40, 0.36, 3.20, 0.36)
	_hcol(39.15, 2.60, 2.40, 0.36, 3.20, 0.36)
	_hcol(40.80, 1.85, 0.0, 1.05, 1.80, 2.22)      # ban tho gia tien
	_hcol(36.40, 1.55, 0.0, 1.86, 1.10, 2.24)      # bo truong ky + ban tra
	_hcol(39.05, 1.70, 2.06, 1.90, 1.40, 0.62)     # tu che & dong ho qua lac
	# - Phong Ngu Cua Ba Me
	_hcol(39.45, 1.50, -5.20, 2.14, 1.10, 1.76)    # giuong go cham cua ba me
	_hcol(41.20, 1.40, -3.45, 0.56, 0.85, 0.64)    # tu dau giuong + phich nuoc & khay thuoc cua ba
	_hcol(34.35, 2.05, -5.55, 0.70, 2.10, 1.60)    # tu quan ao go lim cua ba me
	_hcol(36.55, 1.35, -6.35, 0.92, 0.75, 0.56)    # ruong go cu & dai radio
	# - Phong Ngu Cua Hanh
	_hcol(39.65, 1.45, 5.46, 2.00, 0.95, 1.26)     # giuong go cua Hanh
	_hcol(41.25, 1.35, 5.65, 0.48, 0.75, 0.50)     # tu dau giuong & den ngu Hanh
	_hcol(37.55, 2.00, 2.78, 1.30, 2.00, 0.58)     # tu quan ao cua Hanh
	_hcol(38.78, 1.25, 2.78, 0.82, 0.55, 0.44)     # ke go de hanh ly
	_hcol(40.35, 1.40, 2.95, 1.26, 0.85, 0.92)     # ban hoc + ghe go
	# - Gian Bep & Phong An
	_hcol(36.00, 1.55, 8.15, 1.88, 1.10, 1.88)     # ban an tron + 4 ghe + long ban
	_hcol(41.15, 1.45, 8.05, 1.00, 1.00, 2.98)     # be bep gach do & lo cui
	_hcol(34.28, 1.75, 10.55, 0.66, 1.60, 2.45)    # chan bat go & chum nuoc
	# - Nha Ve Sinh
	_hcol(41.22, 1.40, 11.65, 0.72, 0.85, 0.46)    # bon cau su
	_hcol(39.95, 1.45, 11.92, 0.78, 0.95, 0.52)    # bon rua mat & guong
	_hcol(41.22, 1.35, 10.32, 0.84, 0.72, 0.80)    # be nuoc nho

	# --- 2. Anh sang dem am ap cho duong mon, san va ca 5 khong gian trong nha go ---
	add_omni(hp(1.2, 4.8, -2.1), Color(0.95, 0.82, 0.58), 0.85, 14.0, false, 1.2)     # den dau duong mon
	add_omni(hp(24.8, 2.9, 0.0), Color(1.0, 0.76, 0.45), 0.58, 10.5, false, 1.3)      # den cong san
	add_omni(hp(32.75, 3.35, 0.0), Color(1.0, 0.76, 0.44), 1.35, 12.5, false, 1.25)   # den hien
	add_omni(hp(36.8, 4.25, 0.0), Color(1.0, 0.78, 0.48), 1.75, 12.0, false, 1.15)    # den gian phong khach
	add_omni(hp(35.0, 3.85, 4.30), Color(1.0, 0.77, 0.46), 0.85, 7.5, false, 1.2)     # den sanh phai truoc phong Hanh
	add_omni(hp(40.45, 2.65, 0.0), Color(1.0, 0.34, 0.12), 0.55, 3.6, false, 1.4)     # 2 ngon den tho do
	add_omni(hp(37.6, 3.55, -4.65), Color(1.0, 0.74, 0.42), 0.95, 8.4, false, 1.25)   # den phong ngu ba me
	add_omni(hp(41.2, 1.95, -3.55), Color(1.0, 0.66, 0.32), 0.45, 3.4, false, 1.4)    # den ngu dau giuong ba me
	add_omni(hp(39.1, 3.50, 4.30), Color(1.0, 0.76, 0.45), 1.05, 7.8, false, 1.2)     # den phong ngu cua Hanh
	add_omni(hp(41.25, 1.90, 5.65), Color(1.0, 0.68, 0.36), 0.48, 3.4, false, 1.35)   # den ngu dau giuong Hanh
	add_omni(hp(36.5, 3.65, 8.20), Color(1.0, 0.77, 0.46), 1.20, 9.8, false, 1.2)     # den gian bep
	add_omni(hp(40.95, 2.15, 7.35), Color(1.0, 0.38, 0.12), 0.45, 2.8, false, 1.5)    # anh than hong bep cui
	add_omni(hp(40.20, 3.45, 11.05), Color(0.94, 0.92, 0.84), 0.80, 5.4, false, 1.2)  # den nha ve sinh

	# --- 3. Cac cua go va diem tuong tac trong 5 khong gian nha go ---
	house_door_it = _hit_house("door_main", 33.58, 2.15, 0.0, 0.75, 2.35, 2.65, "Đẩy cửa bước vào nhà chính", _on_house_door)
	parents_door_it = _hit_house("door_parents", 35.04, 2.05, -2.40, 0.98, 2.12, 0.48, "Mở cửa phòng ngủ của ba mẹ", _on_parents_door)
	hanh_door_it = _hit_house("door_hanh", 36.55, 2.05, 4.11, 0.48, 2.12, 0.98, "Mở cửa phòng ngủ của mình", _on_hanh_door)
	wc_door_it = _hit_house("door_wc", 38.75, 2.02, 10.60, 0.48, 2.05, 0.94, "Mở cửa nhà vệ sinh", _on_wc_door)

	# Phong Khach & Sanh
	_hit_house("altar", 40.55, 2.30, 0.0, 1.15, 1.50, 2.15, "Quan sát bàn thờ gia tiên", func() -> void: await Game.talk(D.home_altar()))
	_hit_house("truong_ky", 36.40, 1.65, 0.0, 1.85, 0.95, 2.20, "Quan sát bộ trường kỷ phòng khách", func() -> void: await Game.talk(D.home_truong_ky()))
	_hit_house("tu_che", 39.05, 1.95, 2.08, 1.85, 1.45, 0.72, "Quan sát tủ chè & đồng hồ quả lắc", func() -> void: await Game.talk(D.home_tu_che()))
	_hit_house("family_photo", 36.45, 2.65, 3.02, 0.30, 0.60, 0.68, "Xem ảnh gia đình", func() -> void:
		await Game.paper("Ảnh gia đình", ["res://Assets/Textures/doc_photo_family.png"], ["Tấm ảnh bốn người treo ngay cạnh cửa phòng ngủ của Hạnh."])
	)

	# Phong Ngu Cua Ba Me
	_hit_house("parents_bed", 39.45, 1.55, -5.20, 2.10, 0.95, 1.72, "Quan sát giường ngủ của ba mẹ", func() -> void: await Game.talk(D.parents_bed()))
	_hit_house("parents_meds", 41.20, 1.75, -3.45, 0.62, 0.75, 0.68, "Quan sát khay thuốc & phích nước của ba", func() -> void: await Game.talk(D.parents_nightstand()))
	_hit_house("parents_wardrobe", 34.45, 2.05, -5.55, 0.75, 1.95, 1.55, "Quan sát tủ quần áo của ba mẹ", func() -> void: await Game.talk(D.parents_wardrobe()))
	_hit_house("parents_chest", 36.55, 1.50, -6.35, 0.95, 0.75, 0.60, "Quan sát rương gỗ & đài radio cũ", func() -> void: await Game.talk(D.parents_chest()))

	# Phong Ngu Cua Hanh (cat hanh ly + giuong ngu + ban hoc + tu do)
	luggage_it = _hit_house("luggage", 38.78, 1.45, 2.82, 0.92, 0.85, 0.62, "Cất hành lý lên kệ gỗ", _on_put_luggage)
	hanh_bed_it = _hit_house("hanh_bed", 39.65, 1.52, 5.46, 1.98, 0.92, 1.28, "Quan sát giường ngủ của mình", _on_hanh_bed)
	_hit_house("hanh_desk", 40.35, 1.75, 2.78, 1.24, 1.05, 0.66, "Quan sát bàn học & kệ sách cũ", func() -> void: await Game.talk(D.hanh_desk()))
	_hit_house("hanh_wardrobe", 37.55, 2.00, 2.82, 1.26, 1.92, 0.64, "Quan sát tủ quần áo của mình", func() -> void: await Game.talk(D.hanh_wardrobe()))

	# Gian Bep & Nha Ve Sinh
	dining_it = _hit_house("dining", 36.00, 1.72, 8.15, 1.85, 1.05, 1.85, "Quan sát mâm cơm dưới lồng bàn", _on_dining_table)
	_hit_house("stove", 41.00, 1.85, 7.45, 0.95, 1.05, 1.75, "Quan sát bếp củi", func() -> void: await Game.talk(D.home_stove()))
	_hit_house("cupboard", 34.35, 1.85, 10.15, 0.75, 1.55, 1.55, "Quan sát chạn bát gỗ", func() -> void: await Game.talk(D.home_cupboard()))
	_hit_house("wc_mirror", 39.95, 2.15, 11.95, 0.80, 1.25, 0.55, "Soi gương nhà vệ sinh", func() -> void: await Game.talk(D.home_wc_mirror()))

	# Diem len xe bac Long sang som 5h (chi kich hoat sau khi ngu day)
	ong_long_it = _hit_house("ong_long_bike", -1.45, 1.25, 0.40, 1.80, 2.10, 2.40, "", _on_depart_with_ong_long)
	ong_long_it.enabled = false


func _on_house_door() -> void:
	if _house_door_busy or _home_seq_busy:
		return
	if _house_door_state == "ajar":
		_house_door_busy = true
		_house_door_state = "open"
		house_door_it.enabled = false
		house_door_it.prompt = ""
		if house_door_col != null:
			house_door_col.collision_layer = 0
		if door_latch != null:
			door_latch.visible = false
		Audio.play("door_creak", -4.5, 0.88)
		var tw := create_tween().set_parallel(true).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
		if house_door_l != null:
			tw.tween_property(house_door_l, "rotation:y", deg_to_rad(84.0), 1.0)
		if house_door_r != null:
			tw.tween_property(house_door_r, "rotation:y", -deg_to_rad(84.0), 1.0)
		await tw.finished
		_house_door_busy = false
		return

	if _house_door_state == "open" and _mom_called and not _door_closed_night:
		_house_door_busy = true
		_house_door_state = "closed_night"
		_door_closed_night = true
		house_door_it.enabled = false
		house_door_it.prompt = ""
		var p: Player = Game.player
		# Neu nguoi choi dung sat mep ngoai hien khi bam dong cua thi lui nhe 1 buoc vao trong nha
		if p != null and (p.global_position.x - house_origin.x) < 34.45:
			p.set_mode("locked")
			var safe_in := Vector3(house_origin.x + 34.55, p.global_position.y, clampf(p.global_position.z, house_origin.z - 0.85, house_origin.z + 0.85))
			var tw_in := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
			tw_in.tween_property(p, "global_position", safe_in, 0.35)
			await tw_in.finished
			p.set_mode("walk")
		Audio.play("door_creak", -5.0, 0.92)
		var tw_c := create_tween().set_parallel(true).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
		if house_door_l != null:
			tw_c.tween_property(house_door_l, "rotation:y", 0.0, 0.85)
		if house_door_r != null:
			tw_c.tween_property(house_door_r, "rotation:y", 0.0, 0.85)
		await tw_c.finished
		if door_latch != null:
			door_latch.visible = true
		if house_door_col != null:
			house_door_col.collision_layer = 1
		Audio.play("door_close", -4.5, 0.95)
		Game.complete_objective("close_door")
		_refresh_hanh_bed_prompt()
		_house_door_busy = false
		await Game.talk(D.close_main_door_done())
		return

	if _house_door_state == "closed_night" and _morning_5am:
		_house_door_busy = true
		_house_door_state = "open_morning"
		house_door_it.enabled = false
		house_door_it.prompt = ""
		if door_latch != null:
			door_latch.visible = false
		Audio.play("click", -10.0, 0.9)
		if house_door_col != null:
			house_door_col.collision_layer = 0
		Audio.play("door_creak", -4.5, 0.94)
		var tw_m := create_tween().set_parallel(true).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
		if house_door_l != null:
			tw_m.tween_property(house_door_l, "rotation:y", deg_to_rad(82.0), 0.92)
		if house_door_r != null:
			tw_m.tween_property(house_door_r, "rotation:y", -deg_to_rad(82.0), 0.92)
		await tw_m.finished
		_house_door_busy = false


func _on_parents_door() -> void:
	if _parents_opened or _parents_busy:
		return
	_parents_busy = true
	_parents_opened = true
	parents_door_it.enabled = false
	parents_door_it.prompt = ""
	if parents_door_col != null:
		parents_door_col.collision_layer = 0
	Audio.play("door_creak", -6.0, 1.0)
	if parents_door != null:
		var tw := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
		tw.tween_property(parents_door, "rotation:y", deg_to_rad(84.0), 0.82)
		await tw.finished
	_parents_busy = false


func _on_hanh_door() -> void:
	if _hanh_opened or _hanh_busy:
		return
	_hanh_busy = true
	_hanh_opened = true
	hanh_door_it.enabled = false
	hanh_door_it.prompt = ""
	if hanh_door_col != null:
		hanh_door_col.collision_layer = 0
	Audio.play("door_creak", -6.0, 1.05)
	if hanh_door != null:
		var tw := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
		tw.tween_property(hanh_door, "rotation:y", deg_to_rad(82.0), 0.80)
		await tw.finished
	_hanh_busy = false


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


func _refresh_hanh_bed_prompt() -> void:
	if hanh_bed_it == null:
		return
	if _morning_5am:
		hanh_bed_it.prompt = ""
		hanh_bed_it.enabled = false
	elif _mom_called and _door_closed_night and _ate_dinner:
		hanh_bed_it.prompt = "Nằm xuống ngủ (5 giờ sáng đi bệnh viện)"
	elif _mom_called:
		hanh_bed_it.prompt = "Đi ngủ"
	else:
		hanh_bed_it.prompt = "Quan sát giường ngủ của mình"


func _on_put_luggage() -> void:
	if _luggage_placed or _home_seq_busy:
		return
	_home_seq_busy = true
	_luggage_placed = true
	if not _entered_house:
		_entered_house = true
		Game.complete_objective("walk_path")
		Game.complete_objective("enter_house")
	if hanh_luggage != null:
		hanh_luggage.visible = true
	luggage_it.prompt = "Hành lý đã cất gọn"
	luggage_it.enabled = false
	Audio.play("step2", -9.0, 0.78)
	Audio.play("click", -13.0, 0.85)
	Game.complete_objective("put_luggage")
	await Game.talk(D.put_luggage_done())
	if not is_inside_tree():
		return
	# Ngay sau khi cat hanh ly -> Dien thoai trong tui rung, Me goi toi dan 3 viec
	await Game.wait(0.75)
	if not is_inside_tree():
		return
	Audio.play("phone_buzz", -4.5)
	Audio.loop("phone_ring", -9.0, 0.25)
	Game.toast("Điện thoại đang rung…", 3.0)
	await Game.wait(1.05)
	if not is_inside_tree():
		return
	await Game.phone_incoming("Mẹ", "00:31", "Pin 64%")
	Audio.stop_loop("phone_ring", 0.2)
	Audio.play("click", -11.0)
	await Game.talk(D.mom_call_home())
	if not is_inside_tree():
		return
	_mom_called = true
	# Bat tuong tac dong cua chinh + mo long ban an com + giuong ngu theo loi me dan
	if _house_door_state == "open":
		house_door_it.position = hp(33.70, 2.15, 0.0)
		var cs_d := house_door_it.get_child(0) as CollisionShape3D
		if cs_d != null and cs_d.shape is BoxShape3D:
			(cs_d.shape as BoxShape3D).size = Vector3(1.25, 2.40, 2.85)
		house_door_it.prompt = "Đóng và cài cửa nhà chính"
		house_door_it.enabled = true
	else:
		_door_closed_night = true
	if dining_it != null:
		dining_it.prompt = "Mở lồng bàn ăn tạm cơm mẹ phần"
	_refresh_hanh_bed_prompt()
	Game.set_objectives([
		["close_door", "Đóng và cài cửa nhà chính", _door_closed_night],
		["eat_dinner", "Ăn tạm cơm mẹ để ở lồng bàn dưới bếp", false],
		["sleep_5am", "Đi ngủ, sáng 5h bắt xe ông Long lên bệnh viện thăm ba", false],
	])
	_home_seq_busy = false


func _on_dining_table() -> void:
	if _home_seq_busy:
		return
	if not _mom_called:
		await Game.talk(D.home_dining())
		return
	if _ate_dinner:
		await Game.talk(D.home_dining_after_eat())
		return
	_home_seq_busy = true
	_ate_dinner = true
	dining_it.prompt = "Quan sát bàn ăn"
	# Nhac long ban may tre dat sang mep ban, de lo bat com trang, dia ca kho va to canh me phan
	Audio.play("step1", -13.0, 1.25)
	if food_cover != null:
		var base_fc := food_cover.position
		var tw_fc := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
		tw_fc.tween_property(food_cover, "position", base_fc + Vector3(0.0, 0.22, 0.0), 0.35)
		tw_fc.tween_property(food_cover, "position", base_fc + Vector3(-0.25, 0.0, -0.25), 0.45)
		await tw_fc.finished
	await Game.talk(D.eat_mom_dinner())
	if meal_food != null:
		meal_food.visible = false
	Audio.play("click", -13.0, 1.12)
	if food_cover != null:
		var tw_back := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		tw_back.tween_property(food_cover, "position", Vector3.ZERO, 0.55)
		await tw_back.finished
	Game.complete_objective("eat_dinner")
	_refresh_hanh_bed_prompt()
	_home_seq_busy = false


func _on_hanh_bed() -> void:
	if _home_seq_busy or _morning_5am:
		return
	if not _luggage_placed:
		await Game.talk(D.hanh_bed_before_luggage())
		return
	if not _mom_called:
		await Game.talk([D.think("Chờ một lát xem mẹ ở trên viện có nhắn gì không đã.")])
		return
	if not _door_closed_night and not _ate_dinner:
		await Game.talk([D.think("Mẹ dặn phải ra đóng cài cửa nhà chính và xuống bếp ăn tạm cơm trong lồng bàn trước khi đi ngủ.")])
		return
	if not _door_closed_night:
		await Game.talk([D.think("Mình chưa ra đóng cài cửa nhà chính như lời mẹ dặn. Đêm hôm ở nhà một mình phải khóa kỹ mới yên tâm ngủ được.")])
		return
	if not _ate_dinner:
		await Game.talk([D.think("Xuống bếp ăn tạm chén cơm mẹ để phần trong lồng bàn cho ấm bụng rồi hãy đi ngủ.")])
		return

	# Da hoan thanh dong cua chinh + an com -> Ngu toi 5 gio sang!
	_home_seq_busy = true
	hanh_bed_it.enabled = false
	hanh_bed_it.prompt = ""
	Game.complete_objective("sleep_5am")
	Game.busy = true
	var p: Player = Game.player
	p.set_mode("locked")
	Audio.stop_loop("crickets", 1.8)
	Audio.stop_loop("wind", 1.8)
	await Game.fade_out(1.8)
	if not is_inside_tree():
		return
	Game.set_objectives([])
	await Game.wait(0.8)

	# --- CHUYEN SANG 05:00 SANG SOM: TIENG CHUONG BAO THUC, CHIM HOT & SUONG SOM ---
	_morning_5am = true
	_bike_leaving = false
	_apply_morning_5am_atmosphere()
	Audio.play("phone_buzz", -5.5)
	Audio.loop("birds", -15.5, 1.8)
	Audio.loop("wind", -22.0, 1.8)
	await Game.title_card("05:00", "SÁNG SỚM  ·  ĐƯỜNG LÊN BỆNH VIỆN", 3.4, true)
	if not is_inside_tree():
		return
	# Dat Hanh dung day canh giuong trong phong minh, nhin ve phia cua phong
	p.teleport(hp(38.35, 1.02, 4.35), PI * 0.5)
	p.pitch_min = deg_to_rad(-75.0)
	p.pitch_max = deg_to_rad(75.0)
	await Game.fade_in(1.6)
	if not is_inside_tree():
		return
	await Game.talk(D.wake_up_5am())
	# Mo lai tuong tac cua chinh de Hanh mo then buoc ra ngoai ngo bat xe bac Long
	house_door_it.position = hp(33.70, 2.15, 0.0)
	house_door_it.prompt = "Mở then cửa ra đầu ngõ"
	house_door_it.enabled = true
	ong_long_it.enabled = true
	ong_long_it.prompt = "Lên xe ông Long đi bệnh viện thăm ba"
	Game.set_objectives([
		["catch_bike_5am", "Mở cửa ra đầu ngõ bắt xe ông Long lên bệnh viện thăm ba", false],
	])
	Game.busy = false
	p.set_mode("walk")
	Game.set_mouse_captured(true)
	_home_seq_busy = false


func _apply_morning_5am_atmosphere() -> void:
	# Anh sang 5h sang som: suong xanh xam diu va anh binh minh nhat o chan troi
	if _world_env != null:
		_world_env.background_color = Color(0.11, 0.14, 0.21)
		_world_env.ambient_light_color = Color(0.46, 0.52, 0.66)
		_world_env.ambient_light_energy = 0.62
		_world_env.fog_light_color = Color(0.18, 0.22, 0.30)
		_world_env.fog_density = 0.0115
	if _moon != null:
		_moon.rotation_degrees = Vector3(-24.0, -65.0, 0.0)
		_moon.light_color = Color(0.82, 0.78, 0.74)
		_moon.light_energy = 0.45
	if star_dome != null:
		star_dome.visible = false
	if fireflies_path != null:
		fireflies_path.emitting = false
	if old_man != null:
		old_man.visible = false
	# Xe may cua Ong Long da dung no may cho san ngay dau duong mon re vao nha
	if bike != null:
		bike.visible = true
		bike.position = hp(-1.55, 0.0, 0.45)
		bike.rotation = Vector3(0.0, -atan(road_dx(END_Y)), 0.0)
		if bike_driver != null:
			bike_driver.rotation = Vector3(0.0, -0.35, 0.0)
		_set_headlights(0.85, 1.0, 1.0)
		Audio.play_at("engine", hp(-1.55, 0.6, 0.45), -14.0, 0.92)


func _on_depart_with_ong_long() -> void:
	if _finishing == false and not _morning_5am:
		return
	if _home_seq_busy:
		return
	_home_seq_busy = true
	ong_long_it.enabled = false
	ong_long_it.prompt = ""
	Game.complete_objective("catch_bike_5am")
	await Game.talk(D.depart_with_ong_long())
	if not is_inside_tree():
		return
	Game.busy = true
	Game.player.set_mode("locked")
	Game.set_mouse_captured(false)
	Game.set_objectives([])
	Audio.play("engine_start", -3.0)
	Audio.loop("engine", -10.5, 0.5)
	Audio.stop_loop("birds", 1.6)
	Audio.stop_loop("wind", 1.6)
	await Game.fade_out(1.6)
	await Game.wait(1.0)
	Audio.stop_loop("engine", 0.6)
	var next_scene := "hospital" if ResourceLoader.exists("res://Scenes/Hospital.tscn") else "end"
	finished.emit(next_scene)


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
	headlight.light_energy = HEADLIGHT_BASE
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
	dash_light = dash_glow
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
	var rim := OmniLight3D.new()
	rim.light_color = Color(0.52, 0.66, 0.96)
	rim.light_energy = 0.30
	rim.omni_range = 4.2
	rim.omni_attenuation = 1.3
	rim.position = Vector3(0.55, 2.15, 0.25)
	rim.shadow_enabled = false
	old_man.add_child(rim)
	_scare_rim = rim


func _setup_player() -> void:
	var p: Player = Game.player
	p.look_enabled = true
	p.pitch_min = deg_to_rad(-48.0)
	p.pitch_max = deg_to_rad(62.0)
	p.yaw_limit = PI
	p.set_mode("look")
	p.set_view(0.0, deg_to_rad(-4.0))
	_scare_fov_base = p.camera.fov
	_scare_fov_target = _scare_fov_base


func _start_sequence() -> void:
	_ride_stage = "part1"
	_part2_done = false
	if _dev_home:
		ride_y = END_Y
		speed = 0.0
		_place_bike(ride_y)
		bike.visible = false
		if fireflies_road != null:
			fireflies_road.emitting = false
		phase = "walk_home"
		Game.ui.set_fade(0.0)
		Audio.stop_loop("engine", 0.1)
		Game.player.teleport(hp(29.0, 0.55, 0.0), -PI * 0.5)
		Game.player.set_mode("walk")
		Game.set_mouse_captured(true)
		_entered_courtyard = true
		Game.set_objectives([
			["walk_path", "Đi theo đường đất qua cánh đồng vào sân nhà", true],
			["enter_house", "Bước vào trong ngôi nhà gỗ", false],
		])
		return
	if _dev_ride_y >= 0.0:
		# thu nghiem: nhay thang toi vi tri tren duong, bo qua doan mo dau
		ride_y = _dev_ride_y
		speed = CRUISE
		_place_bike(ride_y)
		_update_player_on_bike()
		Game.ui.set_fade(0.0)
	else:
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
	# Ngoi tren yen sau sat lung bac tai xe, hoi nghieng nhe sang vai trai de quan sat ro duong phia truoc
	var cam_world: Vector3 = bike.to_global(Vector3(-0.23, 1.68, 0.64))
	p.global_position = cam_world + Vector3(0.0, -1.58, 0.0)
	p.base_rotation_y = bike.rotation.y
	if p.mode == "look" or p.mode == "dialogue" or p.mode == "locked":
		p.rotation.y = p.base_rotation_y + p.view_yaw


func _update_old_man(delta: float) -> void:
	if old_head == null or old_man == null or bike == null:
		return
	if _scare_active:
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
	_update_flicker(delta)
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
					if _scare_active:
						speed = move_toward(speed, _scare_speed_target, 3.4 * delta)
						target_speed = speed
					else:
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
			if _ride_stage == "silence" and not _scare_done and not _scare_active:
				if not _pre_scare_started and ride_y >= SCARE_Y - 20.0:
					_pre_scare_started = true
					Audio.loop("heartbeat", -24.0, 1.5)
					Audio.set_loop_volume("heartbeat", -9.0, 16.0)
					Audio.set_loop_volume("crickets", -22.0, 5.0)
					Audio.set_loop_volume("wind", -25.0, 8.0)
				if ride_y >= SCARE_Y:
					_trigger_scare()
			if _scare_active:
				_update_scare(delta)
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


# ================================================================ MAN HUT ONG GIA GIUA DUONG
func _setup_scare_fx() -> void:
	_scare_body = old_man.get_node_or_null("Body") as Node3D
	var layer := CanvasLayer.new()
	layer.name = "ScareOverlayLayer"
	layer.layer = 100
	add_child(layer)
	_scare_overlay = ColorRect.new()
	_scare_overlay.color = Color(1, 1, 1, 1)
	_scare_overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	_scare_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_scare_overlay.visible = false
	_scare_mat = ShaderMaterial.new()
	_scare_mat.shader = load("res://Assets/Shaders/scare_fx.gdshader")
	_scare_overlay.material = _scare_mat
	layer.add_child(_scare_overlay)
	_scare_flash_omni = OmniLight3D.new()
	_scare_flash_omni.light_color = Color(0.80, 0.95, 0.88)
	_scare_flash_omni.light_energy = 0.0
	_scare_flash_omni.omni_range = 2.4
	_scare_flash_omni.omni_attenuation = 1.15
	_scare_flash_omni.shadow_enabled = true
	_scare_flash_omni.visible = false
	add_child(_scare_flash_omni)
	_prepare_old_man_materials()

func _prepare_old_man_materials() -> void:
	# Tach rieng vat lieu mat tren dau ong gia de dieu khien luc hut: long den ruc sang, da xac xanh tai
	if old_man == null:
		return
	var head := old_man.get_node_or_null("Head") as MeshInstance3D
	if head == null or head.mesh == null:
		return
	for s in head.mesh.get_surface_count():
		var m := head.mesh.surface_get_material(s) as BaseMaterial3D
		if m == null:
			continue
		var rn: String = m.resource_name
		if rn == "M_Eye":
			var d := m.duplicate() as BaseMaterial3D
			d.emission_enabled = true
			d.emission = Color(0.80, 0.92, 1.0)
			d.emission_energy_multiplier = EYE_ENERGY_BASE
			head.set_surface_override_material(s, d)
			_eye_mats.append(d)
		elif rn == "M_Skin" or rn == "M_SkinPlain" or rn == "M_SkinLidLower":
			var d2 := m.duplicate() as BaseMaterial3D
			head.set_surface_override_material(s, d2)
			_face_mats.append(d2)
			_face_orig.append([d2.albedo_color, d2.roughness])

func _apply_old_man_fx() -> void:
	for d in _eye_mats:
		d.emission_energy_multiplier = EYE_ENERGY_BASE * _scare_eye
	var pale := Color(0.50, 0.56, 0.50)
	for i in _face_mats.size():
		var d: BaseMaterial3D = _face_mats[i]
		var o: Array = _face_orig[i]
		d.albedo_color = (o[0] as Color).lerp(pale, _scare_pale)
		d.roughness = lerpf(float(o[1]), 0.30, _scare_pale)

func _push_screen_fx() -> void:
	if _scare_mat != null:
		var b: float = clampf(_scare_black, 0.0, 1.0)
		_scare_mat.set_shader_parameter("white", clampf(_scare_white, 0.0, 1.0))
		_scare_mat.set_shader_parameter("black", b)
		_scare_mat.set_shader_parameter("grain", _scare_grain * (1.0 - b))
		_scare_mat.set_shader_parameter("vignette", _scare_vignette)
		_scare_mat.set_shader_parameter("aberration", _scare_aberration)
		_scare_mat.set_shader_parameter("fear", _scare_fear)
	if _scare_overlay != null:
		_scare_overlay.visible = _scare_white > 0.004 or _scare_black > 0.004 or _scare_grain > 0.004 \
				or _scare_vignette > 0.004 or _scare_aberration > 0.004 or _scare_fear > 0.004

# Dat ong gia ngay truoc camera (mat huong ve camera), chan cham dat
func _place_old_front(dist: float, lateral: float = 0.0) -> void:
	if old_man == null or Game.player == null:
		return
	var cam: Camera3D = Game.player.camera
	var b: Basis = cam.global_transform.basis
	var fwd := Vector3(-b.z.x, 0.0, -b.z.z).normalized()
	var right := Vector3(b.x.x, 0.0, b.x.z).normalized()
	var tgt: Vector3 = cam.global_transform.origin + fwd * dist + right * lateral
	tgt.y = 0.0
	old_man.position = tgt
	old_man.rotation = Vector3(0.0, atan2(fwd.x, fwd.z), 0.0)
	if _scare_body != null:
		_scare_body.rotation = Vector3.ZERO

# Vung sang lanh hat tu phia sau lung ong gia (tao bong do) - 'back' = cach lung bao nhieu met
func _aim_scare_rim(back: float, energy: float) -> void:
	if _scare_rim == null or old_man == null or Game.player == null:
		return
	var cam: Camera3D = Game.player.camera
	var b: Basis = cam.global_transform.basis
	var fwd := Vector3(-b.z.x, 0.0, -b.z.z).normalized()
	_scare_rim.visible = energy > 0.01
	if energy <= 0.01:
		return
	_scare_rim.global_position = old_man.global_position + fwd * back + Vector3(0.0, 1.35 + back * 0.5, 0.0)
	_scare_rim.omni_range = 3.4
	_scare_rim.omni_attenuation = 1.1
	_scare_rim.light_energy = energy


func _set_headlights(a: float, b: float, c: float) -> void:
	_hl_a = a
	if headlight != null:
		headlight.light_energy = HEADLIGHT_BASE * a * _flicker
		headlight.visible = a > 0.001
	if dash_light != null:
		dash_light.light_energy = 0.22 * b
		dash_light.visible = b > 0.001
	if tail_light != null:
		tail_light.light_energy = 0.28 * c
		tail_light.visible = c > 0.001

# Den pha chap chon dan khi lai gan ong gia; luc hut thi giat nhu dien chap (nhao dan, tut giong, co luc tat han)
func _update_flicker(delta: float) -> void:
	var target := 1.0
	var scare_light: bool = false
	if _scare_active:
		match _scare_phase:
			"figure", "head":
				target = 0.52
				scare_light = true
			"blackout", "jump":
				target = 0.0
			_:
				target = 1.0
	elif phase == "ride" and _ride_stage == "silence" and _pre_scare_started and not _scare_done:
		target = 0.9
	_flicker_base = move_toward(_flicker_base, target, delta * (5.0 if target < _flicker_base else 1.6))
	var f := 1.0
	if scare_light:
		# nhao lanh: hai tan so lech nhau + thoi gian tut manh ngau nhien
		var n: float = sin(_t * 41.0) * sin(_t * 17.3 + 1.1) + 0.6 * sin(_t * 71.0) + 0.35 * sin(_t * 113.0 + 0.4)
		f = 0.72 + 0.28 * clampf(n * 0.5 + 0.5, 0.0, 1.0)
		if fmod(_t * 1.13, 1.0) > 0.92:
			f *= 0.22
		elif fmod(_t * 0.61, 1.0) > 0.955:
			f *= 0.45
	elif phase == "ride" and _ride_stage == "silence" and _pre_scare_started and not _scare_done:
		f = 0.93 + 0.07 * sin(_t * 23.0) * sin(_t * 7.1)
		if fmod(_t * 0.37, 1.0) > 0.962:
			f *= 0.5
	if _scare_active:
		_flicker = _flicker_base * f
	else:
		_flicker = lerpf(_flicker, _flicker_base * f, clampf(delta * 8.0, 0.0, 1.0))
	if headlight != null and _hl_a > 0.001:
		headlight.light_energy = HEADLIGHT_BASE * _hl_a * _flicker


func _place_old_dynamic(d: float, lateral: float, yaw: float) -> void:
	if old_man == null:
		return
	old_man.position = Vector3(road_x(d) + lateral, 0.0, -d)
	old_man.rotation = Vector3(0.0, yaw, 0.0)


func _restore_old_man_roadside() -> void:
	if old_man == null:
		return
	old_man.position = mark_pos("OldMan")
	old_man.rotation = Vector3(0.0, PI * 0.5, 0.0)
	if _scare_body != null:
		_scare_body.rotation = Vector3.ZERO
	if old_head != null:
		old_head.rotation = Vector3(0.0, 0.0, _head_tilt)
	if _scare_rim != null:
		_scare_rim.visible = true
		_scare_rim.position = Vector3(0.55, 2.15, 0.25)
		_scare_rim.light_color = Color(0.52, 0.66, 0.96)
		_scare_rim.light_energy = 0.30
		_scare_rim.omni_range = 4.2
		_scare_rim.omni_attenuation = 1.3


func _trigger_scare() -> void:
	if _scare_active or _scare_done or old_man == null:
		return
	_scare_active = true
	_scare_done = true
	_scare_white = 0.0
	_scare_black = 0.0
	_scare_shake = 0.0
	_scare_grain = 0.0
	_scare_vignette = 0.0
	_scare_aberration = 0.0
	_scare_fear = 0.0
	_scare_eye = 1.0
	_scare_pale = 0.0
	_scare_void = 0.0
	_scare_void_target = 0.0
	_scare_black_step = -1
	_scare_crack_step = -1
	_scare_sequence()


func _scare_sequence() -> void:
	var p: Player = Game.player
	if p == null:
		_scare_active = false
		return
	# --- 1) Ong gia dung giua duong, quay lung lai; den pha chap chon, bong do lanh phia sau lung
	_scare_phase = "figure"
	print("SCARE_PHASE figure t=%s ms=%s" % [str(_t), str(Time.get_ticks_msec())])
	_scare_t = 0.0
	_scare_speed_target = 1.4
	_scare_fov_target = _scare_fov_base - 9.0
	p.set_mode("locked")
	_scare_grain = 0.22
	_scare_vignette = 0.45
	_scare_fear = 0.2
	Audio.set_loop_volume("crickets", -60.0, 0.06)
	Audio.set_loop_volume("wind", -34.0, 0.32)
	Audio.set_loop_volume("engine", -17.0, 0.25)
	Audio.loop("heartbeat", -4.0, 0.2)
	Audio.set_loop_volume("heartbeat", -1.0, 0.9)
	Audio.loop("drone", -34.0, 0.4)
	Audio.set_loop_volume("drone", -22.0, 1.8)
	if _scare_rim != null:
		_scare_rim.light_color = Color(0.40, 0.58, 1.0)
	var d_fig: float = maxf(ride_y + 15.0, OLD_MAN_Y - 36.0)
	_place_old_dynamic(d_fig, 0.0, 0.0)       # huong -Z: lung quay ve phia xe
	if old_head != null:
		old_head.rotation = Vector3(0.20, 0.0, 0.05)
	if _scare_body != null:
		_scare_body.rotation = Vector3.ZERO
	# keo goc nhin ve thang truoc
	var y0: float = p.view_yaw
	var pt0: float = p.view_pitch
	var tw := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_method(func(a: float) -> void:
		if _scare_active:
			p.set_view(lerp_angle(y0, 0.0, a), lerpf(pt0, deg_to_rad(-1.5), a))
	, 0.0, 1.0, 0.5)
	await get_tree().create_timer(2.1).timeout
	if not is_inside_tree() or not _scare_active:
		return
	# --- 2) Dung yen mot nhip, roi co giat: dau ngoac 180 do tung don, mat bat sang, da tai dan
	_scare_phase = "head"
	print("SCARE_PHASE head t=%s ms=%s" % [str(_t), str(Time.get_ticks_msec())])
	_scare_head_t0 = _scare_t
	_scare_crack_step = -1
	_scare_speed_target = 0.22
	_scare_fov_target = _scare_fov_base - 22.0
	Audio.play("cough", -6.0, 0.62)
	Audio.loop("breath", -16.0, 0.4)
	Audio.set_loop_volume("breath", -6.0, 1.0)
	await get_tree().create_timer(3.3).timeout
	if not is_inside_tree() or not _scare_active:
		return
	# --- 3) Mat dien dot ngot: den pha tat phut, tieng tho tat ngang, toi om.
	#        Trong bong toi chi con hai con mat: tat (nham), roi bat lai - moi lan lai gan hon
	_scare_phase = "blackout"
	print("SCARE_PHASE blackout t=%s ms=%s" % [str(_t), str(Time.get_ticks_msec())])
	_scare_blackout_t0 = _scare_t
	_scare_black_step = -1
	_scare_speed_target = 0.0
	Audio.stop_loop("breath", 0.1)
	Audio.stop_loop("heartbeat", 0.05)
	_set_headlights(0.0, 0.0, 0.0)
	_scare_dim_target = 1.0
	_scare_void_target = 1.0
	_scare_fov_target = _scare_fov_base - 26.0
	_scare_grain = 0.12
	_scare_vignette = 0.7
	_scare_fear = 0.5
	_aim_scare_rim(0.5, 0.0)
	Game.ui.hud.show_hint(0.05)
	Audio.play("click", -6.0, 0.55)
	Audio.set_loop_volume("engine", -60.0, 0.08)
	Audio.set_loop_volume("drone", -9.0, 1.6)
	await get_tree().create_timer(0.22).timeout
	if not is_inside_tree() or not _scare_active:
		return
	Audio.play("riser", -5.0, 1.0)
	await get_tree().create_timer(1.93).timeout
	if not is_inside_tree() or not _scare_active:
		return
	# --- 4) GIAT MINH: mat doi dien ngay sat mat camera, den hat tu duoi len (bong do), chop sang, rung man hinh
	_scare_phase = "jump"
	print("SCARE_PHASE jump t=%s ms=%s" % [str(_t), str(Time.get_ticks_msec())])
	if bike != null:
		bike.visible = false
	_scare_t = 0.0
	_scare_jump_t0 = 0.0
	_scare_void_target = 0.0
	_scare_black = 0.0
	_scare_white = 0.34
	_scare_flash_on = true
	_scare_dim_target = 1.0
	_scare_fov_target = _scare_fov_base + 24.0
	_scare_shake = 0.12
	_scare_shake_hold = 0.045
	_scare_shake_rate = 0.06
	_scare_eye = 8.0
	_scare_pale = 1.0
	_scare_grain = 0.75
	_scare_vignette = 0.85
	_scare_aberration = 0.8
	_scare_fear = 0.85
	Audio.play("scare_sting", 0.0, 0.86)
	Audio.play("gasp", -1.0, 0.8)
	Audio.play("neck_crack", -4.0, 1.3)
	Audio.set_loop_volume("drone", -4.0, 0.1)
	_update_player_on_bike()
	var cam: Camera3D = p.camera
	var cb: Basis = cam.global_transform.basis
	_scare_jump_base_cam = cam.global_transform.origin
	_scare_jump_fwd = Vector3(-cb.z.x, 0.0, -cb.z.z).normalized()
	_scare_jump_right = Vector3(cb.x.x, 0.0, cb.x.z).normalized()
	_scare_jump_yaw = p.rotation.y + PI
	p.set_view(0.0, deg_to_rad(6.0))
	if _scare_body != null:
		_scare_body.rotation = Vector3.ZERO
	if _scare_flash_omni != null:
		_scare_flash_omni.visible = true
		_scare_flash_omni.shadow_enabled = true
	await get_tree().create_timer(0.5).timeout
	if is_inside_tree():
		Audio.play("gasp", -6.0, 1.14)
	await get_tree().create_timer(0.62).timeout
	if not is_inside_tree():
		return
	# --- 5) Bien mat: chop tat, man den, den pha chop tat bat lai, may no lai
	_scare_flash_on = false
	if _scare_flash_omni != null:
		_scare_flash_omni.visible = false
	if _scare_rim != null:
		_scare_rim.visible = true
	_scare_white = 0.0
	_scare_black = 1.0
	_scare_eye = 0.0
	_scare_grain = 0.0
	_scare_vignette = 0.0
	_scare_aberration = 0.0
	_scare_fear = 0.0
	if bike != null:
		bike.visible = true
	_scare_shake_hold = 0.0
	_scare_shake_rate = 0.14
	_scare_fov_target = _scare_fov_base
	Audio.stop_loop("heartbeat", 0.3)
	Audio.stop_loop("drone", 0.3)
	_restore_old_man_roadside()
	_scare_phase = "after"
	print("SCARE_PHASE after t=%s ms=%s" % [str(_t), str(Time.get_ticks_msec())])
	_scare_t = 0.0
	_scare_dim_target = 0.0
	_scare_void_target = 0.0
	await get_tree().create_timer(0.55).timeout
	if not is_inside_tree():
		return
	Audio.play("engine_start", -3.0)
	for i in 5:
		_set_headlights(0.5 if i % 2 == 0 else 0.05, 0.25, 0.25)
		await get_tree().create_timer(0.06 + 0.035 * i).timeout
	_set_headlights(1.0, 1.0, 1.0)
	Audio.set_loop_volume("engine", -12.5, 0.3)
	Audio.set_loop_volume("crickets", -11.0, 1.2)
	Audio.set_loop_volume("wind", -18.0, 1.0)
	var tw2 := create_tween()
	tw2.tween_method(func(a: float) -> void:
		_scare_black = a
	, 1.0, 0.0, 0.95)
	await get_tree().create_timer(1.0).timeout
	if not is_inside_tree() or phase != "ride":
		return
	_scare_phase = ""
	_scare_active = false
	_scare_speed_target = _silence_speed
	_scare_shake = 0.0
	_scare_dim = 0.0
	_scare_void = 0.0
	_scare_eye = 1.0
	_scare_pale = 0.0
	_scare_grain = 0.0
	_scare_vignette = 0.0
	_scare_aberration = 0.0
	_scare_fear = 0.0
	_apply_old_man_fx()
	if _world_env != null:
		_world_env.ambient_light_energy = ENV_AMB
		_world_env.fog_density = 0.0095
	if _moon != null:
		_moon.light_energy = MOON_E
	if star_dome != null:
		star_dome.visible = true
	if mist_particles != null:
		mist_particles.visible = true
	if fireflies_road != null:
		fireflies_road.visible = true
	_push_screen_fx()
	if _scare_overlay != null:
		_scare_overlay.visible = false
	if p.camera != null:
		p.camera.h_offset = 0.0
		p.camera.v_offset = 0.0
		p.camera.rotation.z = 0.0
		p.camera.fov = _scare_fov_base
	p.set_mode("look")
	p.set_view(0.0, deg_to_rad(-4.0))
	if not _finishing:
		await Game.wait(0.5)
		if is_inside_tree() and _ride_stage == "silence" and phase == "ride" and not _finishing:
			await Game.talk([D.think("Cái bóng vừa rồi... Chắc tại mình mệt quá nên hoa mắt.")])


func _update_scare(delta: float) -> void:
	_scare_t += delta
	var p: Player = Game.player
	if p == null:
		return
	match _scare_phase:
		"figure":
			if old_head != null:
				old_head.rotation = Vector3(0.20, 0.05 * sin(_t * 0.9), 0.05 + 0.03 * sin(_t * 0.7))
			_aim_scare_rim(0.55, 1.15)
		"head":
			_aim_scare_rim(0.55, 1.35)
			if old_head != null:
				var u: float = _scare_t - _scare_head_t0
				var yaw: float = 0.0
				var tilt: float = 0.05
				var pitch: float = 0.20
				if u < 0.45:
					# dung yen, dau hoi nghieng nhu dang lang nghe
					yaw = 0.05 * sin(u * 4.0) - 0.04 * u
					tilt = 0.05 + 0.06 * u
				else:
					var v: float = clampf((u - 0.45) / 1.5, 0.0, 1.0)
					var steps: float = 5.0
					var s: float = floor(v * steps + 0.10 * sin(v * 31.0))
					var f: float = clampf(s / steps + 0.035 * sin(_t * 46.0), 0.0, 1.0)
					var e: float = f * f * (3.0 - 2.0 * f)
					yaw = 3.40 * e
					tilt = lerpf(0.06, 0.92, e) + 0.07 * sin(_t * 41.0) * e
					pitch = lerpf(0.20, -0.26, e) + 0.04 * sin(_t * 33.0) * e
					# moi lan ngoac mot don: tieng cot ran rot + rung nhe camera
					var st: int = int(s)
					if st > _scare_crack_step:
						_scare_crack_step = st
						Audio.play("neck_crack", -8.0 + (5.0 if st >= 5 else 0.9 * st), 0.86 + 0.05 * st)
						_scare_shake = maxf(_scare_shake, 0.012 + 0.004 * st)
				# ngoac xong: mat bat sang, da mat tai xanh, nhin cheo
				var turned: float = clampf((u - 1.95) / 0.45, 0.0, 1.0)
				if turned > 0.0:
					yaw += 0.03 * sin(_t * 43.0) * turned
				_scare_eye = lerpf(_scare_eye, lerpf(1.0, 4.4, turned), clampf(delta * 10.0, 0.0, 1.0))
				_scare_pale = maxf(_scare_pale, 0.55 * turned)
				_scare_grain = 0.22 + 0.22 * turned
				_scare_aberration = 0.25 * turned
				_scare_fear = 0.2 + 0.35 * turned
				old_head.rotation = Vector3(pitch, yaw, tilt)
		"blackout":
			const BO_ON := [0.55, 1.15, 1.62]
			const BO_OFF := [0.98, 1.50, 9.0]
			const BO_DIST := [10.5, 5.2, 2.1]
			var bt: float = _scare_t - _scare_blackout_t0
			var step: int = -1
			for i in 3:
				if bt >= float(BO_ON[i]) and bt < float(BO_OFF[i]):
					step = i
			if step != _scare_black_step:
				_scare_black_step = step
				if step >= 0:
					_place_old_front(float(BO_DIST[step]))
					Audio.play("step1", -26.0 + 9.0 * step, 0.52 + 0.10 * step)
					# moi lan hien gan hon, mat do hon
					_scare_eye = 4.0 + 1.6 * step
				else:
					_scare_eye = 0.0
			_scare_pale = maxf(_scare_pale, lerpf(0.55, 1.0, clampf((bt - 1.62) / 0.4, 0.0, 1.0)))
			_scare_aberration = 0.15 + 0.35 * clampf(bt / 2.0, 0.0, 1.0)
			if old_head != null:
				old_head.rotation = Vector3(0.08 + 0.05 * sin(_t * 37.0), 0.10 * sin(_t * 17.0), 0.34 + 0.24 * sin(_t * 11.0))
			if _scare_rim != null:
				_scare_rim.visible = false
		"jump":
			if old_man != null and old_head != null:
				var j: float = _scare_t - _scare_jump_t0
				var lean: float = clampf(j / 0.85, 0.0, 1.0)
				var dist: float = lerpf(0.62, 0.35, lean * lean)
				var jx: float = 0.018 * sin(_t * 47.0) * (0.35 + 0.65 * lean)
				var jy: float = 0.030 * sin(_t * 61.0 + 1.0) * (0.35 + 0.65 * lean)
				old_man.position = _scare_jump_base_cam + _scare_jump_fwd * dist - Vector3(0.0, 1.56, 0.0) + _scare_jump_right * jx + Vector3(0.0, jy, 0.0)
				old_man.rotation = Vector3(0.0, _scare_jump_yaw + 0.05 * sin(_t * 17.0) * lean, 0.0)
				if _scare_body != null:
					_scare_body.rotation = Vector3(0.10 + 0.20 * lean, 0.0, -0.08 + 0.03 * sin(_t * 31.0))
				old_head.rotation = Vector3(-0.05 - 0.05 * sin(_t * 53.0) * lean, 0.10 * sin(_t * 39.0) * lean,
						0.30 + 0.10 * sin(_t * 43.0 + 0.5) + 0.14 * lean)
				if _scare_flash_omni != null and _scare_flash_on:
					# den hat tu duoi cam len mat: ham, hong mat toi om, chin sang gif
					_scare_flash_omni.global_position = old_man.global_position + Vector3(0.0, 1.14 + jy, 0.0) - _scare_jump_fwd * 0.36 + _scare_jump_right * 0.05
					_scare_flash_omni.light_energy = 0.95 + 0.22 * sin(_t * 57.0) + 0.12 * sin(_t * 83.0)
				_scare_eye = 8.0 + 2.5 * sin(_t * 67.0)
				_scare_aberration = 0.7 + 0.22 * sin(_t * 53.0)
				var wf: float = maxf(1.0 - j / 0.20, 0.0)
				_scare_white = 0.34 * wf * wf * wf
		"after":
			# hoi suc: mat bo phat, da tro lai binh thuong
			_scare_eye = move_toward(_scare_eye, 1.0, delta * 1.4)
			_scare_pale = move_toward(_scare_pale, 0.0, delta * 1.8)
	_scare_dim = move_toward(_scare_dim, _scare_dim_target, delta * (4.5 if _scare_dim_target > _scare_dim else 1.6))
	_scare_void = move_toward(_scare_void, _scare_void_target, delta * (5.0 if _scare_void_target > _scare_void else 1.2))
	if _world_env != null:
		_world_env.ambient_light_energy = lerpf(ENV_AMB, 0.07, _scare_dim) * (1.0 - _scare_void)
		_world_env.fog_density = 0.0095 * (1.0 - _scare_void)
	if _moon != null:
		_moon.light_energy = lerpf(MOON_E, 0.05, _scare_dim) * (1.0 - _scare_void)
	var sky_vis: bool = _scare_void < 0.55
	if star_dome != null:
		star_dome.visible = sky_vis
	if mist_particles != null:
		mist_particles.visible = sky_vis
	if fireflies_road != null:
		fireflies_road.visible = sky_vis
	_apply_old_man_fx()
	# rung camera + fov
	if p.camera != null:
		_scare_shake = move_toward(_scare_shake, _scare_shake_hold, _scare_shake_rate * delta)
		if _scare_shake > 0.0006:
			p.camera.h_offset = _scare_shake * (sin(_t * 71.0) + 0.6 * sin(_t * 113.0 + 1.3))
			p.camera.v_offset = _scare_shake * (sin(_t * 83.0 + 0.7) + 0.6 * sin(_t * 127.0))
			p.camera.rotation.z = _scare_shake * 0.45 * sin(_t * 59.0 + 2.1)
		else:
			p.camera.h_offset = 0.0
			p.camera.v_offset = 0.0
			p.camera.rotation.z = 0.0
		p.camera.fov = lerpf(p.camera.fov, _scare_fov_target, clampf(delta * 16.0, 0.0, 1.0))
	_push_screen_fx()


func _update_walk_home(delta: float) -> void:
	var p: Player = Game.player
	if p == null:
		return
	var lx: float = p.global_position.x - house_origin.x
	var lz: float = p.global_position.z - house_origin.z

	if not _entered_courtyard and lx > 24.4 and lz > -9.0 and lz < 13.2:
		_entered_courtyard = true
		Game.complete_objective("walk_path")

	var inside_now: bool = lx > 33.85 and lx < 41.8 and lz > -6.9 and lz < 12.3
	if inside_now != _indoor_ducked:
		_indoor_ducked = inside_now
		if not _morning_5am:
			if inside_now:
				Audio.set_loop_volume("crickets", -19.5, 1.0)
				Audio.set_loop_volume("wind", -28.0, 1.0)
			else:
				Audio.set_loop_volume("crickets", -12.0, 1.0)
				Audio.set_loop_volume("wind", -20.0, 1.0)

	if inside_now and not _entered_house and not Game.busy:
		_entered_house = true
		Game.complete_objective("walk_path")
		Game.complete_objective("enter_house")
		_trigger_enter_home_thought()

	# Tieng tich tac 3D cua chiec dong ho qua lac go trong phong khach
	if lx > 29.0:
		_clock_t += delta
		if _clock_t >= 1.0:
			_clock_t -= 1.0
			Audio.play_at("clock_tick", hp(39.05, 3.1, 2.20), -13.5, randf_range(0.98, 1.02))


func _trigger_enter_home_thought() -> void:
	await Game.wait(0.55)
	if is_inside_tree() and not _luggage_placed:
		if not Game.busy:
			await Game.talk(D.enter_home_thought())
		if not _luggage_placed:
			Game.set_objectives([
				["put_luggage", "Cất hành lý vào phòng ngủ của mình", false],
			])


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
