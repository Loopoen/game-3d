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
var gate_door_l: Node3D
var gate_door_r: Node3D
var gate_latch: Node3D
var house_door_l: Node3D
var house_door_r: Node3D
var door_latch: Node3D
var parents_door: Node3D
var hanh_door: Node3D
var brother_door: Node3D
var wc_door: Node3D
var hanh_luggage: Node3D
var morning_helmet: Node3D
var morning_phone: Node3D
var morning_wallet: Node3D
var food_cover: Node3D
var table_dishes: Node3D
var meal_food: Node3D
var dirty_dishes_sink: Node3D
var washed_dishes_rack: Node3D
var gate_door_col: StaticBody3D
var house_door_col: StaticBody3D
var parents_door_col: StaticBody3D
var hanh_door_col: StaticBody3D
var brother_door_col: StaticBody3D
var wc_door_col: StaticBody3D
var gate_door_it: Interactable
var house_door_it: Interactable
var parents_door_it: Interactable
var hanh_door_it: Interactable
var brother_door_it: Interactable
var wc_door_it: Interactable
var luggage_it: Interactable
var helmet_it: Interactable
var phone_5am_it: Interactable
var wallet_5am_it: Interactable
var dining_it: Interactable
var sink_it: Interactable
var hanh_bed_it: Interactable
var ong_long_it: Interactable

var _food_cover_home_pos: Vector3 = Vector3.ZERO
var _gate_open: bool = true
var _gate_busy: bool = false
var _gate_closed_once: bool = false
var _house_door_state: String = "ajar" # ajar | open | closed
var _house_door_open: bool = false
var _house_door_busy: bool = false
var _house_closed_once: bool = false
var _hanh_opened: bool = false
var _hanh_busy: bool = false
var _wc_opened: bool = false
var _wc_busy: bool = false
var _entered_courtyard: bool = false
var _entered_house: bool = false
var _luggage_placed: bool = false
var _mom_called: bool = false
var _ate_dinner: bool = false
var _washed_dishes: bool = false
var _morning_5am: bool = false
var _took_helmet: bool = false
var _took_phone_5am: bool = false
var _took_wallet_5am: bool = false
var _room_lights: Dictionary = {}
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
	moon.shadow_enabled = true
	moon.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	moon.directional_shadow_max_distance = 120.0
	moon.directional_shadow_fade_start = 0.88
	moon.shadow_opacity = 0.82
	moon.shadow_bias = 0.03
	moon.shadow_blur = 1.5
	add_child(moon)


func _setup_stars() -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	var qm := QuadMesh.new()
	qm.size = Vector2(0.95, 0.95)
	var sm := StandardMaterial3D.new()
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	sm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	sm.cull_mode = BaseMaterial3D.CULL_DISABLED
	sm.disable_fog = true
	sm.vertex_color_use_as_albedo = true
	sm.albedo_texture = load("res://Assets/Textures/tex_soft.png")
	qm.material = sm
	mm.mesh = qm
	var count := 520
	mm.instance_count = count
	var rng := RandomNumberGenerator.new()
	rng.seed = 202612
	var radius := 190.0
	for i in count:
		var az := rng.randf_range(0.0, TAU)
		var u := rng.randf_range(0.06, 0.995)
		var elev := asin(u)
		var dir := Vector3(cos(elev) * cos(az), sin(elev), cos(elev) * sin(az)).normalized()
		var sc := rng.randf_range(0.45, 1.38)
		if rng.randf() < 0.10:
			sc = rng.randf_range(1.50, 2.25)
		# Xoay mat sao huong thang ve tam vom (vi tri camera) -> luon hien ro o moi goc nhin, khong bi loi billboard/cull
		var up_ref := Vector3.UP if absf(dir.y) < 0.96 else Vector3.RIGHT
		var face_basis := Basis.looking_at(dir, up_ref).scaled(Vector3.ONE * sc)
		mm.set_instance_transform(i, Transform3D(face_basis, dir * radius))
		var horizon_fade := clampf((u - 0.06) / 0.22, 0.22, 1.0)
		var br := rng.randf_range(0.42, 0.98) * horizon_fade
		var tint := rng.randf()
		var col := Color(0.88, 0.92, 1.0, br)
		if tint < 0.22:
			col = Color(1.0, 0.93, 0.82, br)
		elif tint > 0.78:
			col = Color(0.76, 0.86, 1.0, br)
		mm.set_instance_color(i, col)
	mm.custom_aabb = AABB(Vector3(-300.0, -300.0, -300.0), Vector3(600.0, 600.0, 600.0))
	star_dome = MultiMeshInstance3D.new()
	star_dome.name = "StarDome"
	star_dome.multimesh = mm
	star_dome.custom_aabb = AABB(Vector3(-300.0, -300.0, -300.0), Vector3(600.0, 600.0, 600.0))
	star_dome.extra_cull_margin = 16384.0
	star_dome.ignore_occlusion_culling = true
	star_dome.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	star_dome.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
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

	gate_door_l = house_model.get_node_or_null("DoorGateL") as Node3D
	gate_door_r = house_model.get_node_or_null("DoorGateR") as Node3D
	gate_latch = house_model.get_node_or_null("GateLatch") as Node3D
	house_door_l = house_model.get_node_or_null("DoorHouseL") as Node3D
	house_door_r = house_model.get_node_or_null("DoorHouseR") as Node3D
	door_latch = house_model.get_node_or_null("DoorLatch") as Node3D
	parents_door = house_model.get_node_or_null("DoorParents") as Node3D
	hanh_door = house_model.get_node_or_null("DoorHanh") as Node3D
	brother_door = house_model.get_node_or_null("DoorBrother") as Node3D
	wc_door = house_model.get_node_or_null("DoorWC") as Node3D
	hanh_luggage = house_model.get_node_or_null("HanhLuggage") as Node3D
	morning_helmet = house_model.get_node_or_null("MorningHelmet") as Node3D
	morning_phone = house_model.get_node_or_null("MorningPhone") as Node3D
	morning_wallet = house_model.get_node_or_null("MorningWallet") as Node3D
	food_cover = house_model.get_node_or_null("FoodCover") as Node3D
	table_dishes = house_model.get_node_or_null("TableDishes") as Node3D
	meal_food = house_model.get_node_or_null("MealFood") as Node3D
	dirty_dishes_sink = house_model.get_node_or_null("DirtyDishesInSink") as Node3D
	washed_dishes_rack = house_model.get_node_or_null("WashedDishesOnRack") as Node3D

	if food_cover != null:
		_food_cover_home_pos = food_cover.position
	# Cong ngoai san mo san cho Hanh di vao luc ve khuya (se dong khi me dan va co the mo/dong tu do)
	if gate_door_l != null:
		gate_door_l.rotation.y = deg_to_rad(86.0)
	if gate_door_r != null:
		gate_door_r.rotation.y = -deg_to_rad(86.0)
	if gate_latch != null:
		gate_latch.visible = false
	# Hai canh cua buc ban chinh khep ho, he anh den vang am tu gian phong khach hat ra tam cap
	if house_door_l != null:
		house_door_l.rotation.y = deg_to_rad(11.0)
	if house_door_r != null:
		house_door_r.rotation.y = -deg_to_rad(11.0)
	if door_latch != null:
		door_latch.visible = false
	if hanh_luggage != null:
		hanh_luggage.visible = false
	if morning_helmet != null:
		morning_helmet.visible = false
	if morning_phone != null:
		morning_phone.visible = false
	if morning_wallet != null:
		morning_wallet.visible = false
	if dirty_dishes_sink != null:
		dirty_dishes_sink.visible = false
	if washed_dishes_rack != null:
		washed_dishes_rack.visible = false

	# Dom dom bay tren hai canh ruong doc duong mon dan vao nha
	fireflies_path = add_particles(
		hp(12.5, 0.95, 0.0),
		38, 5.2, Vector3(11.5, 0.55, 8.5),
		0.05, 0.18, Vector3(0.0, 0.008, 0.0),
		"tex_soft.png", Color(0.80, 1.0, 0.38, 0.72),
		0.068, true, Vector3(0, 1, 0), 180.0
	)

	# --- 1. Va cham mat dat: Duong be tong -> Duong dat -> San gach -> Hien -> Nha go 6 khong gian ---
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

	# Cong gach, tuong rao & san gach do bao quanh (Z = -15.2 .. +13.6, X = 24.0 .. 43.2)
	_hcol(28.0, 0.26, -0.80, 8.2, 0.52, 28.8)
	_hcol(37.5, 0.26, -14.55, 11.4, 0.52, 1.5)
	_hcol(37.5, 0.26, 12.95, 11.4, 0.52, 1.3)
	_hcol(24.2, 1.75, -1.62, 0.66, 2.50, 0.66)
	_hcol(24.2, 1.75, 1.62, 0.66, 2.50, 0.66)
	gate_door_col = _hcol(24.2, 1.50, 0.0, 0.22, 2.10, 2.66)
	gate_door_col.collision_layer = 0
	_hcol(24.2, 1.60, -8.55, 0.36, 2.20, 13.35)
	_hcol(24.2, 1.60, 7.75, 0.36, 2.20, 11.75)
	_hcol(33.65, 1.65, -15.20, 19.1, 2.30, 0.36)
	_hcol(33.65, 1.65, 13.60, 19.1, 2.30, 0.36)
	_hcol(43.20, 1.65, -0.80, 0.36, 2.30, 29.0)
	_hcol(30.4, 1.25, 11.5, 1.65, 1.60, 2.05)
	for px_p in [25.6, 27.6, 29.6]:
		_hcol(px_p, 1.60, -13.65, 0.90, 2.20, 0.90)
		_hcol(px_p, 1.60, 11.65, 0.90, 2.20, 0.90)

	# Bac tam cap & Hien nha go (Z = -13.85 .. +12.35)
	_hramp_x(30.42, 0.52, 31.72, 0.97, 0.0, 4.75)
	_hcol(31.10, 1.15, -2.52, 1.45, 1.20, 0.26)
	_hcol(31.10, 1.15, 2.52, 1.45, 1.20, 0.26)
	_hcol(32.66, 0.485, -0.75, 1.96, 0.97, 26.25)
	_hcol(31.95, 1.65, -8.13, 0.30, 1.60, 11.35)
	_hcol(31.95, 1.65, 7.34, 0.30, 1.60, 9.75)
	_hcol(32.78, 2.30, -13.80, 1.75, 2.80, 0.24)
	_hcol(32.78, 2.30, 12.30, 1.75, 2.80, 0.24)

	# Nen nha go (3 Phong Ngu + Phong Khach + Gian Bep + Nha Ve Sinh, y=1.00)
	_hramp_x(33.42, 0.97, 33.78, 1.00, 0.0, 2.65)
	_hcol(37.73, 0.50, -0.75, 8.26, 1.00, 26.20)

	# Vach go bao quanh ngoai nha (X = 33.62 .. 41.80, Z = -13.80 .. +12.30)
	_hcol(33.62, 2.60, -7.56, 0.24, 3.30, 12.48)    # mat tien ben trai cua chinh (hanh lang 3 phong ngu)
	_hcol(33.62, 2.60, 6.81, 0.24, 3.30, 10.98)     # mat tien ben phai cua chinh + bep
	house_door_col = _hcol(33.62, 2.30, 0.0, 0.26, 2.60, 2.64)
	_hcol(37.71, 2.70, -13.80, 8.22, 3.50, 0.24)    # vach hoi trai (phong ngu anh trai)
	_hcol(37.71, 2.60, 12.30, 8.22, 3.20, 0.24)     # vach hoi phai (gian bep & WC)
	_hcol(41.80, 2.70, -0.75, 0.24, 3.50, 26.15)    # vach hau lien mach toan nha

	# 1) Vach ngan Phong Khach & Day 3 Phong Ngu (Z = -2.40; vom hanh lang tai X = 33.90 .. 35.18)
	_hcol(33.76, 2.60, -2.40, 0.30, 3.20, 0.20)
	_hcol(38.50, 2.60, -2.40, 6.64, 3.20, 0.20)

	# 2) Vach Hanh Lang X = 35.45 (Z = -13.80 .. -2.40) voi 3 cua: Ba Me (-4.30), Hanh (-8.10), Anh Trai (-11.90)
	_hcol(35.45, 2.60, -13.07, 0.20, 3.20, 1.46)
	_hcol(35.45, 2.60, -10.00, 0.20, 3.20, 2.92)
	_hcol(35.45, 2.60, -6.20, 0.20, 3.20, 2.92)
	_hcol(35.45, 2.60, -3.13, 0.20, 3.20, 1.46)
	parents_door_col = _hcol(35.45, 2.08, -4.30, 0.22, 2.16, 0.90)
	hanh_door_col = _hcol(35.45, 2.08, -8.10, 0.22, 2.16, 0.90)
	brother_door_col = _hcol(35.45, 2.08, -11.90, 0.22, 2.16, 0.90)

	# 3) Vach ngan giua 3 phong ngu (Z = -6.20 va Z = -10.00)
	_hcol(38.625, 2.60, -6.20, 6.36, 3.20, 0.20)
	_hcol(38.625, 2.60, -10.00, 6.36, 3.20, 0.20)

	# 4) Vach ngan Phong Khach & Gian Bep (Z = +2.80; vom cua mo rong tai X = 34.15 .. 35.95)
	_hcol(33.89, 2.60, 2.80, 0.55, 3.20, 0.20)
	_hcol(38.88, 2.60, 2.80, 5.86, 3.20, 0.20)

	# 5) Vach go Nha Ve Sinh (X = 38.75..41.80, Z = +9.80..+12.30; cua DoorWC tai X = 38.75, Z = 10.16..11.04)
	_hcol(40.27, 2.40, 9.80, 3.06, 2.80, 0.18)
	_hcol(38.75, 2.40, 9.98, 0.18, 2.80, 0.36)
	_hcol(38.75, 2.40, 11.67, 0.18, 2.80, 1.26)
	wc_door_col = _hcol(38.75, 2.05, 10.60, 0.20, 2.10, 0.90)

	# Cot go chinh & Noi that:
	# - Phong Khach & Gian Tho
	_hcol(39.15, 2.60, -2.40, 0.34, 3.20, 0.34)
	_hcol(36.15, 2.60, 2.80, 0.34, 3.20, 0.34)
	_hcol(39.15, 2.60, 2.80, 0.34, 3.20, 0.34)
	_hcol(40.80, 1.85, 0.0, 1.05, 1.80, 2.22)      # ban tho gia tien
	_hcol(36.45, 1.55, 0.0, 1.86, 1.10, 2.24)      # bo truong ky + ban tra
	_hcol(39.05, 1.70, 2.42, 1.90, 1.40, 0.62)     # tu che & dong ho qua lac
	# - Phong 2: Phong Ngu Cua Hanh (Z = -10.00 .. -6.20)
	_hcol(39.55, 1.45, -9.18, 2.00, 0.95, 1.26)    # giuong go cua Hanh
	_hcol(41.20, 1.35, -8.10, 0.52, 0.75, 0.60)    # tu dau giuong + den ngu + dien thoai + vi tien
	_hcol(36.85, 2.00, -6.60, 1.30, 2.00, 0.58)    # tu quan ao cua Hanh
	_hcol(38.25, 1.25, -6.58, 0.82, 0.55, 0.44)    # ke go de hanh ly
	_hcol(40.15, 1.40, -6.78, 1.38, 0.85, 0.94)    # ban hoc + ghe go + non bao hiem
	# - Gian Bep & Phong An (Z = +2.80 .. +12.30)
	_hcol(36.25, 1.55, 6.15, 1.88, 1.10, 1.88)     # ban an tron + 4 ghe + long ban
	_hcol(41.18, 1.45, 4.60, 1.04, 1.00, 3.16)     # be bep gach do & lo cui
	_hcol(41.21, 1.45, 7.97, 1.06, 1.00, 3.58)     # cho rua chen & ke up chen
	_hcol(34.28, 1.75, 10.55, 0.66, 1.60, 2.45)    # chan bat go & chum nuoc
	# - Nha Ve Sinh
	_hcol(41.22, 1.40, 11.65, 0.72, 0.85, 0.46)    # bon cau su
	_hcol(39.95, 1.45, 11.92, 0.78, 0.95, 0.52)    # bon rua mat & guong
	_hcol(41.22, 1.35, 10.32, 0.84, 0.72, 0.80)    # be nuoc nho

	# --- 2. Anh sang dem am ap: Ngoai san/hien sang san; trong nha tat het den, bat cong tac tung phong moi sang! ---
	add_omni(hp(1.2, 4.8, -2.1), Color(0.95, 0.82, 0.58), 0.85, 14.0, false, 1.2)     # den dau duong mon
	add_omni(hp(24.8, 2.9, 0.0), Color(1.0, 0.76, 0.45), 0.68, 10.5, false, 1.3)      # den cong san (da co _moon do bong)
	var l_porch := add_omni(hp(32.75, 3.35, 0.0), Color(1.0, 0.76, 0.44), 1.35, 11.5, true, 1.25)   # den hien
	var l_living := add_omni(hp(36.8, 4.25, 0.2), Color(1.0, 0.78, 0.48), 1.75, 11.5, true, 1.15)   # den gian phong khach
	add_omni(hp(40.45, 2.65, 0.0), Color(1.0, 0.34, 0.12), 0.55, 3.6, false, 1.4)     # 2 ngon den tho do
	var l_cor := add_omni(hp(34.55, 3.75, -6.2), Color(1.0, 0.76, 0.44), 0.95, 9.5, true, 1.2)      # den hanh lang 3 phong ngu
	var l_cor2 := add_omni(hp(34.55, 3.75, -11.5), Color(1.0, 0.74, 0.42), 0.80, 7.5, false, 1.25)  # den cuoi hanh lang
	var l_hanh := add_omni(hp(38.6, 3.55, -8.1), Color(1.0, 0.77, 0.46), 1.25, 8.2, true, 1.2)      # den phong ngu cua Hanh
	var l_hanh_bed := add_omni(hp(41.2, 1.92, -8.1), Color(1.0, 0.68, 0.36), 0.52, 3.6, false, 1.35) # den ngu dau giuong Hanh
	var l_kit := add_omni(hp(37.2, 3.55, 6.40), Color(1.0, 0.78, 0.48), 1.45, 11.0, true, 1.15)     # den gian bep & cho rua chen
	var l_wc := add_omni(hp(40.20, 3.18, 11.05), Color(0.96, 0.95, 0.88), 1.85, 6.5, false, 1.1)    # den nha ve sinh (sang ro khi bat)
	for l_sh in [l_porch, l_living, l_cor, l_hanh, l_kit]:
		l_sh.shadow_blur = 1.6
		l_sh.shadow_bias = 0.04

	# Dang ky cong tac bat/tat den rieng cho moi phong (mac dinh TAT khi moi ve nha)
	_register_room_switch("living", "phòng khách", 33.74, 2.28, 1.62, [l_living], "BulbLiving")
	_register_room_switch("corridor", "hành lang phòng ngủ", 35.34, 2.28, -2.76, [l_cor, l_cor2], "BulbCorridor")
	_register_room_switch("hanh", "phòng ngủ của mình", 35.56, 2.28, -7.32, [l_hanh, l_hanh_bed], "BulbHanh")
	_register_room_switch("kitchen", "gian bếp", 36.52, 2.28, 2.91, [l_kit], "BulbKitchen")
	_register_room_switch("wc", "nhà vệ sinh", 38.64, 2.28, 11.34, [l_wc], "BulbWC")

	# --- 3. Cac canh cua mo/dong tu do, cua khoa & diem tuong tac ---
	gate_door_it = _hit_house("door_gate", 24.30, 1.55, 0.0, 1.25, 2.10, 2.80, "Đóng và khóa xích cổng sân", _on_gate_door)
	house_door_it = _hit_house("door_main", 33.62, 2.15, 0.0, 1.10, 2.35, 2.75, "Đẩy cửa bước vào nhà chính", _on_house_door)
	parents_door_it = _hit_house("door_parents", 35.40, 2.05, -4.30, 0.48, 2.12, 0.96, "Kiểm tra cửa phòng ngủ ba mẹ (đang khóa)", _on_parents_door)
	hanh_door_it = _hit_house("door_hanh", 35.45, 2.05, -8.10, 0.75, 2.12, 1.00, "Mở cửa phòng ngủ của mình", _on_hanh_door)
	brother_door_it = _hit_house("door_brother", 35.40, 2.05, -11.90, 0.48, 2.12, 0.96, "Kiểm tra cửa phòng ngủ anh trai (bị khóa chốt)", _on_brother_door)
	wc_door_it = _hit_house("door_wc", 38.75, 2.02, 10.60, 0.72, 2.05, 0.96, "Mở cửa nhà vệ sinh", _on_wc_door)

	# Phong Khach & Dau Hanh Lang
	_hit_house("altar", 40.55, 2.30, 0.0, 1.15, 1.50, 2.15, "Quan sát bàn thờ gia tiên", func() -> void: await Game.talk(D.home_altar()))
	_hit_house("truong_ky", 36.45, 1.65, 0.0, 1.85, 0.95, 2.20, "Quan sát bộ trường kỷ phòng khách", func() -> void: await Game.talk(D.home_truong_ky()))
	_hit_house("tu_che", 39.05, 1.95, 2.42, 1.85, 1.45, 0.72, "Quan sát tủ chè & đồng hồ quả lắc", func() -> void: await Game.talk(D.home_tu_che()))
	_hit_house("family_photo", 35.34, 2.65, -3.10, 0.32, 0.60, 0.68, "Xem ảnh gia đình", func() -> void:
		await Game.paper("Ảnh gia đình", ["res://Assets/Textures/doc_photo_family.png"], ["Tấm ảnh bốn người treo ngay đầu hành lang dẫn vào các phòng ngủ."])
	)

	# Phong Ngu Cua Hanh (cat hanh ly + giuong ngu + ban hoc + tu do + 3 vat dung sang 5h)
	luggage_it = _hit_house("luggage", 38.25, 1.45, -6.58, 0.92, 0.85, 0.62, "Cất hành lý lên kệ gỗ", _on_put_luggage)
	hanh_bed_it = _hit_house("hanh_bed", 39.55, 1.52, -9.18, 1.98, 0.92, 1.28, "Quan sát giường ngủ của mình", _on_hanh_bed)
	_hit_house("hanh_desk", 39.85, 1.75, -6.58, 0.82, 1.05, 0.66, "Quan sát bàn học & kệ sách cũ", func() -> void: await Game.talk(D.hanh_desk()))
	_hit_house("hanh_wardrobe", 36.85, 2.00, -6.60, 1.26, 1.92, 0.64, "Quan sát tủ quần áo của mình", func() -> void: await Game.talk(D.hanh_wardrobe()))
	helmet_it = _hit_house("helmet_5am", 40.48, 1.88, -6.54, 0.48, 0.45, 0.48, "", _on_take_helmet)
	helmet_it.enabled = false
	phone_5am_it = _hit_house("phone_5am", 41.12, 1.66, -7.96, 0.36, 0.34, 0.32, "", _on_take_phone_5am)
	phone_5am_it.enabled = false
	wallet_5am_it = _hit_house("wallet_5am", 41.12, 1.66, -8.24, 0.36, 0.34, 0.32, "", _on_take_wallet_5am)
	wallet_5am_it.enabled = false

	# Gian Bep, Cho Rua Chen & Nha Ve Sinh
	dining_it = _hit_house("dining", 36.25, 1.72, 6.15, 1.85, 1.05, 1.85, "Quan sát mâm cơm dưới lồng bàn", _on_dining_table)
	_hit_house("stove", 41.00, 1.85, 4.45, 0.95, 1.05, 2.20, "Quan sát bếp củi", func() -> void: await Game.talk(D.home_stove()))
	sink_it = _hit_house("kitchen_sink", 40.95, 1.85, 7.95, 1.15, 1.25, 2.80, "Quan sát chỗ rửa chén", _on_kitchen_sink)
	_hit_house("cupboard", 34.35, 1.85, 10.15, 0.75, 1.55, 1.55, "Quan sát chạn bát gỗ", func() -> void: await Game.talk(D.home_cupboard()))
	_hit_house("wc_mirror", 39.95, 2.15, 11.95, 0.80, 1.25, 0.55, "Soi gương nhà vệ sinh", func() -> void: await Game.talk(D.home_wc_mirror()))

	# Diem len xe bac Long sang som 5h (chi kich hoat sau khi ngu day)
	ong_long_it = _hit_house("ong_long_bike", -1.45, 1.25, 0.40, 1.80, 2.10, 2.40, "", _on_depart_with_ong_long)
	ong_long_it.enabled = false


func _register_room_switch(room_id: String, label_vn: String, lx: float, ly: float, lz: float, lights: Array, bulb_name: String) -> void:
	var bulb := house_model.get_node_or_null(bulb_name) as Node3D
	for l in lights:
		if l != null:
			l.visible = false
	if bulb != null:
		bulb.visible = false
	var sw_it := _hit_house("switch_" + room_id, lx, ly, lz, 0.44, 0.48, 0.44, "Bật công tắc đèn " + label_vn, func() -> void:
		_toggle_room_light(room_id)
	)
	_room_lights[room_id] = {
		"on": false,
		"lights": lights,
		"bulb": bulb,
		"label": label_vn,
		"it": sw_it,
	}


func _toggle_room_light(room_id: String) -> void:
	if not _room_lights.has(room_id):
		return
	var st: Dictionary = _room_lights[room_id]
	var next_on: bool = not bool(st["on"])
	st["on"] = next_on
	for l in st["lights"]:
		if l != null:
			l.visible = next_on
	var bulb := st["bulb"] as Node3D
	if bulb != null:
		bulb.visible = next_on
	var sw_it := st["it"] as Interactable
	if sw_it != null:
		sw_it.prompt = ("Tắt công tắc đèn " if next_on else "Bật công tắc đèn ") + String(st["label"])
	Audio.play("click", -8.0, 1.18 if next_on else 0.92)


func _step_aside_x(door_lx: float, margin: float, z_min: float, z_max: float) -> void:
	var p: Player = Game.player
	if p == null:
		return
	var lx := p.global_position.x - house_origin.x
	var lz := p.global_position.z - house_origin.z
	if absf(lx - door_lx) < margin and lz >= z_min and lz <= z_max:
		var side := 1.0 if lx >= door_lx else -1.0
		p.set_mode("locked")
		var target := Vector3(house_origin.x + door_lx + side * (margin + 0.14), p.global_position.y, p.global_position.z)
		var tw := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
		tw.tween_property(p, "global_position", target, 0.28)
		await tw.finished
		p.set_mode("walk")


func _on_gate_door() -> void:
	if _gate_busy or _home_seq_busy:
		return
	_gate_busy = true
	if _gate_open:
		# Dong cong san
		await _step_aside_x(24.20, 0.68, -1.45, 1.45)
		_gate_open = false
		Audio.play("door_creak", -5.5, 0.84)
		var tw_c := create_tween().set_parallel(true).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
		if gate_door_l != null:
			tw_c.tween_property(gate_door_l, "rotation:y", 0.0, 0.82)
		if gate_door_r != null:
			tw_c.tween_property(gate_door_r, "rotation:y", 0.0, 0.82)
		await tw_c.finished
		if gate_latch != null:
			gate_latch.visible = true
		if gate_door_col != null:
			gate_door_col.collision_layer = 1
		Audio.play("door_close", -5.0, 0.88)
		gate_door_it.prompt = "Mở khóa xích cổng sân"
		if _mom_called and not _morning_5am:
			Game.complete_objective("close_gate")
			_refresh_hanh_bed_prompt()
			if not _gate_closed_once:
				_gate_closed_once = true
				_gate_busy = false
				await Game.talk(D.close_gate_done())
				return
		elif _morning_5am:
			_check_morning_doors_closed()
	else:
		# Mo cong san
		_gate_open = true
		if gate_latch != null:
			gate_latch.visible = false
		if gate_door_col != null:
			gate_door_col.collision_layer = 0
		Audio.play("click", -10.5, 0.90)
		Audio.play("door_creak", -5.5, 0.90)
		var tw_o := create_tween().set_parallel(true).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
		if gate_door_l != null:
			tw_o.tween_property(gate_door_l, "rotation:y", deg_to_rad(86.0), 0.85)
		if gate_door_r != null:
			tw_o.tween_property(gate_door_r, "rotation:y", -deg_to_rad(86.0), 0.85)
		await tw_o.finished
		gate_door_it.prompt = "Đóng và khóa xích cổng sân"
		_refresh_hanh_bed_prompt()
	_gate_busy = false


func _on_house_door() -> void:
	if _house_door_busy or _home_seq_busy:
		return
	_house_door_busy = true
	if not _house_door_open:
		# Mo cua nha chinh (tu trang thai khep ho hoac da dong)
		_house_door_open = true
		_house_door_state = "open"
		if door_latch != null:
			door_latch.visible = false
		if house_door_col != null:
			house_door_col.collision_layer = 0
		Audio.play("click", -10.5, 0.92)
		Audio.play("door_creak", -4.5, 0.90)
		var tw_o := create_tween().set_parallel(true).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
		if house_door_l != null:
			tw_o.tween_property(house_door_l, "rotation:y", deg_to_rad(84.0), 0.92)
		if house_door_r != null:
			tw_o.tween_property(house_door_r, "rotation:y", -deg_to_rad(84.0), 0.92)
		await tw_o.finished
		house_door_it.prompt = "Đóng và cài cửa nhà chính"
		_refresh_hanh_bed_prompt()
	else:
		# Dong & cai cua nha chinh
		await _step_aside_x(33.62, 0.72, -1.40, 1.40)
		_house_door_open = false
		_house_door_state = "closed"
		Audio.play("door_creak", -5.0, 0.92)
		var tw_c := create_tween().set_parallel(true).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
		if house_door_l != null:
			tw_c.tween_property(house_door_l, "rotation:y", 0.0, 0.85)
		if house_door_r != null:
			tw_c.tween_property(house_door_r, "rotation:y", 0.0, 0.85)
		await tw_c.finished
		var p: Player = Game.player
		var inside_side := p == null or (p.global_position.x - house_origin.x) >= 33.62
		if door_latch != null:
			door_latch.visible = inside_side
		if house_door_col != null:
			house_door_col.collision_layer = 1
		Audio.play("door_close", -4.5, 0.95)
		house_door_it.prompt = "Mở cửa nhà chính"
		if _mom_called and not _morning_5am and inside_side:
			Game.complete_objective("close_door")
			_refresh_hanh_bed_prompt()
			if not _house_closed_once:
				_house_closed_once = true
				_house_door_busy = false
				await Game.talk(D.close_main_door_done())
				return
		elif _morning_5am and not inside_side:
			_check_morning_doors_closed()
	_house_door_busy = false


func _on_parents_door() -> void:
	if _home_seq_busy:
		return
	Audio.play("click", -8.5, 0.75)
	await Game.talk(D.parents_door_locked())


func _on_brother_door() -> void:
	if _home_seq_busy:
		return
	Audio.play("click", -8.0, 0.65)
	await Game.talk(D.brother_door_locked())


func _on_hanh_door() -> void:
	if _hanh_busy or _home_seq_busy:
		return
	_hanh_busy = true
	if not _hanh_opened:
		_hanh_opened = true
		if hanh_door_col != null:
			hanh_door_col.collision_layer = 0
		Audio.play("door_creak", -6.0, 1.05)
		if hanh_door != null:
			var tw := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
			tw.tween_property(hanh_door, "rotation:y", deg_to_rad(82.0), 0.76)
			await tw.finished
		hanh_door_it.prompt = "Đóng cửa phòng ngủ của mình"
	else:
		await _step_aside_x(35.45, 0.56, -8.65, -7.55)
		_hanh_opened = false
		Audio.play("door_creak", -6.5, 0.98)
		if hanh_door != null:
			var tw_c := create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
			tw_c.tween_property(hanh_door, "rotation:y", 0.0, 0.72)
			await tw_c.finished
		if hanh_door_col != null:
			hanh_door_col.collision_layer = 1
		Audio.play("door_close", -7.0, 1.05)
		hanh_door_it.prompt = "Mở cửa phòng ngủ của mình"
	_hanh_busy = false


func _on_wc_door() -> void:
	if _wc_busy or _home_seq_busy:
		return
	_wc_busy = true
	if not _wc_opened:
		_wc_opened = true
		if wc_door_col != null:
			wc_door_col.collision_layer = 0
		Audio.play("door_creak", -6.5, 1.08)
		if wc_door != null:
			var tw := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
			tw.tween_property(wc_door, "rotation:y", -deg_to_rad(82.0), 0.74)
			await tw.finished
		wc_door_it.prompt = "Đóng cửa nhà vệ sinh"
	else:
		await _step_aside_x(38.75, 0.56, 10.05, 11.15)
		_wc_opened = false
		Audio.play("door_creak", -6.8, 1.0)
		if wc_door != null:
			var tw_c := create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
			tw_c.tween_property(wc_door, "rotation:y", 0.0, 0.70)
			await tw_c.finished
		if wc_door_col != null:
			wc_door_col.collision_layer = 1
		Audio.play("door_close", -7.0, 1.08)
		wc_door_it.prompt = "Mở cửa nhà vệ sinh"
	_wc_busy = false


func _refresh_hanh_bed_prompt() -> void:
	if hanh_bed_it == null:
		return
	if _morning_5am:
		hanh_bed_it.prompt = ""
		hanh_bed_it.enabled = false
	elif _mom_called and not _gate_open and not _house_door_open and _ate_dinner and _washed_dishes:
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
	if morning_helmet != null:
		morning_helmet.visible = true
	luggage_it.prompt = "Hành lý đã cất gọn"
	luggage_it.enabled = false
	Audio.play("step2", -9.0, 0.78)
	Audio.play("click", -13.0, 0.85)
	Game.complete_objective("put_luggage")
	await Game.talk(D.put_luggage_done())
	if not is_inside_tree():
		return
	# Ngay sau khi cat hanh ly -> Dien thoai rung, Me goi toi dan dong cong, dong cua, an com, rua chen & ngu som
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
	if dining_it != null:
		dining_it.prompt = "Mở lồng bàn ăn tạm cơm mẹ phần"
	_refresh_hanh_bed_prompt()
	Game.set_objectives([
		["close_gate", "Ra đóng cổng ngoài sân", not _gate_open],
		["close_door", "Đóng và cài cửa nhà chính", not _house_door_open],
		["eat_dinner", "Ăn tạm cơm mẹ để ở lồng bàn dưới bếp", false],
		["wash_dishes", "Mang chén bát ra chỗ rửa chén trong bếp rửa sạch", false],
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
	# Nhac long ban may tre dat sang mep ban, an xong dat lai dung vi tri tren ban (_food_cover_home_pos)
	Audio.play("step1", -13.0, 1.25)
	if food_cover != null:
		var tw_fc := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
		tw_fc.tween_property(food_cover, "position", _food_cover_home_pos + Vector3(0.0, 0.22, 0.0), 0.35)
		tw_fc.tween_property(food_cover, "position", _food_cover_home_pos + Vector3(-0.25, 0.0, -0.25), 0.45)
		await tw_fc.finished
	await Game.talk(D.eat_mom_dinner())
	if meal_food != null:
		meal_food.visible = false
	if table_dishes != null:
		table_dishes.visible = false
	Audio.play("click", -13.0, 1.12)
	if food_cover != null:
		var tw_back := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		tw_back.tween_property(food_cover, "position", _food_cover_home_pos, 0.55)
		await tw_back.finished
	if sink_it != null:
		sink_it.prompt = "Rửa chén bát ở chỗ rửa chén"
	Game.complete_objective("eat_dinner")
	_refresh_hanh_bed_prompt()
	_home_seq_busy = false


func _on_kitchen_sink() -> void:
	if _home_seq_busy:
		return
	if not _ate_dinner:
		await Game.talk(D.kitchen_sink_idle())
		return
	if _washed_dishes:
		await Game.talk(D.kitchen_sink_clean())
		return
	_home_seq_busy = true
	_washed_dishes = true
	if dirty_dishes_sink != null:
		dirty_dishes_sink.visible = true
	Audio.play("step1", -11.0, 1.18)
	await Game.wait(0.35)
	Audio.play("step2", -12.0, 1.35)
	await Game.talk(D.wash_dishes_done())
	if dirty_dishes_sink != null:
		dirty_dishes_sink.visible = false
	if washed_dishes_rack != null:
		washed_dishes_rack.visible = true
	if sink_it != null:
		sink_it.prompt = "Quan sát chỗ rửa chén"
	Game.complete_objective("wash_dishes")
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
	var missing: Array[String] = []
	if _gate_open:
		missing.append("ra đóng cổng ngoài sân")
	if _house_door_open:
		missing.append("đóng cài cửa nhà chính")
	if not _ate_dinner:
		missing.append("xuống bếp ăn tạm cơm trong lồng bàn")
	elif not _washed_dishes:
		missing.append("rửa chén bát ở chỗ rửa chén trong bếp")
	if not missing.is_empty():
		await Game.talk([D.think("Mình vẫn chưa " + ", ".join(missing) + " như lời mẹ dặn.")])
		return

	# Da hoan thanh dong cong + dong cua chinh + an com + rua chen -> Ngu toi 5 gio sang!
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
	if morning_helmet != null:
		morning_helmet.visible = true
	if morning_phone != null:
		morning_phone.visible = true
	if morning_wallet != null:
		morning_wallet.visible = true
	Audio.play("phone_buzz", -5.5)
	Audio.loop("birds", -15.5, 1.8)
	Audio.loop("wind", -22.0, 1.8)
	await Game.title_card("05:00", "SÁNG SỚM  ·  ĐƯỜNG LÊN BỆNH VIỆN", 3.4, true)
	if not is_inside_tree():
		return
	# Dat Hanh dung day canh giuong trong phong minh (Z = -8.15), nhin ve ban hoc & tu dau giuong
	p.teleport(hp(38.45, 1.02, -8.15), -PI * 0.35)
	p.pitch_min = deg_to_rad(-75.0)
	p.pitch_max = deg_to_rad(75.0)
	await Game.fade_in(1.6)
	if not is_inside_tree():
		return
	await Game.talk(D.wake_up_5am())
	helmet_it.prompt = "Đội nón bảo hiểm"
	helmet_it.enabled = true
	phone_5am_it.prompt = "Cầm theo điện thoại"
	phone_5am_it.enabled = true
	wallet_5am_it.prompt = "Cầm theo ví tiền"
	wallet_5am_it.enabled = true
	ong_long_it.enabled = true
	ong_long_it.prompt = "Lên xe ông Long đi bệnh viện thăm ba"
	Game.set_objectives([
		["take_helmet", "Đội nón bảo hiểm đặt trên bàn trong phòng", false],
		["take_phone_5am", "Cầm theo điện thoại trên tủ đầu giường", false],
		["take_wallet_5am", "Cầm theo ví tiền trên tủ đầu giường", false],
		["close_door_5am", "Ra khỏi nhà, đóng cửa nhà chính và cổng sân trước khi đi", false],
		["catch_bike_5am", "Lên xe bác Long đi bệnh viện thăm ba", false],
	])
	Game.busy = false
	p.set_mode("walk")
	Game.set_mouse_captured(true)
	_home_seq_busy = false


func _on_take_helmet() -> void:
	if _took_helmet or _home_seq_busy:
		return
	_took_helmet = true
	if morning_helmet != null:
		morning_helmet.visible = false
	helmet_it.enabled = false
	helmet_it.prompt = ""
	Audio.play("click", -10.0, 0.95)
	Game.complete_objective("take_helmet")
	Game.toast("Đã đội nón bảo hiểm", 2.4)


func _on_take_phone_5am() -> void:
	if _took_phone_5am or _home_seq_busy:
		return
	_took_phone_5am = true
	if morning_phone != null:
		morning_phone.visible = false
	phone_5am_it.enabled = false
	phone_5am_it.prompt = ""
	Audio.play("click", -11.0, 1.10)
	Game.complete_objective("take_phone_5am")
	Game.toast("Đã cầm theo điện thoại", 2.4)


func _on_take_wallet_5am() -> void:
	if _took_wallet_5am or _home_seq_busy:
		return
	_took_wallet_5am = true
	if morning_wallet != null:
		morning_wallet.visible = false
	wallet_5am_it.enabled = false
	wallet_5am_it.prompt = ""
	Audio.play("click", -11.0, 1.02)
	Game.complete_objective("take_wallet_5am")
	Game.toast("Đã cầm theo ví tiền", 2.4)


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


func _check_morning_doors_closed() -> void:
	if not _morning_5am:
		return
	var p: Player = Game.player
	var outside_gate := p != null and (p.global_position.x - house_origin.x) < 24.30
	if not _house_door_open and not _gate_open and outside_gate:
		Game.complete_objective("close_door_5am")


func _on_depart_with_ong_long() -> void:
	if _finishing == false and not _morning_5am:
		return
	if _home_seq_busy:
		return
	var missing_items: Array[String] = []
	if not _took_helmet:
		missing_items.append("đội nón bảo hiểm")
	if not _took_phone_5am:
		missing_items.append("cầm theo điện thoại")
	if not _took_wallet_5am:
		missing_items.append("cầm theo ví tiền")
	if not missing_items.is_empty():
		await Game.talk([D.think("Khoan đã, trong phòng mình vẫn quên chưa " + ", ".join(missing_items) + ".")])
		return
	var open_doors: Array[String] = []
	if _house_door_open:
		open_doors.append("cửa nhà chính")
	if _gate_open:
		open_doors.append("cổng sân")
	if not open_doors.is_empty():
		await Game.talk([D.think("Nhà không có ai ở nhà, mình phải quay lại đóng " + " và ".join(open_doors) + " trước khi lên bệnh viện.")])
		return
	_home_seq_busy = true
	ong_long_it.enabled = false
	ong_long_it.prompt = ""
	Game.complete_objective("close_door_5am")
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


func _ensure_character_shadow(root_node: Node3D, blob_size: Vector2, blob_pos: Vector3, blob_alpha: float = 0.44) -> void:
	if root_node == null:
		return
	for n in root_node.find_children("*", "GeometryInstance3D", true, false):
		var gi := n as GeometryInstance3D
		if gi != null:
			gi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			gi.extra_cull_margin = 3.5
			gi.ignore_occlusion_culling = true
	var q := QuadMesh.new()
	q.size = blob_size
	var bm := StandardMaterial3D.new()
	bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	bm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	bm.albedo_color = Color(0.0, 0.0, 0.0, blob_alpha)
	bm.albedo_texture = load("res://Assets/Textures/tex_soft.png")
	bm.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	var blob := MeshInstance3D.new()
	blob.name = "CharacterGroundShadow"
	blob.mesh = q
	blob.material_override = bm
	blob.rotation.x = -PI * 0.5
	blob.position = blob_pos
	blob.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	blob.extra_cull_margin = 3.5
	root_node.add_child(blob)


func _setup_bike() -> void:
	bike = load("res://Assets/Models/motorbike.glb").instantiate()
	bike.name = "Bike"
	add_child(bike)
	bike_driver = bike.get_node_or_null("Driver") as Node3D
	# Khuc di xe voi bac Long khong do bong nguoi xuong duong
	for n in bike.find_children("*", "GeometryInstance3D", true, false):
		var gi := n as GeometryInstance3D
		if gi != null:
			gi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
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
	_ensure_character_shadow(old_man, Vector2(1.05, 1.05), Vector3(0.0, 0.025, 0.0), 0.46)
	old_man.position = mark_pos("OldMan")
	old_man.rotation.y = PI * 0.5     # huong ra duong (phia -X)
	old_head = old_man.get_node_or_null("Head")
	if old_head != null:
		old_head.rotation.z = _head_tilt
	# Anh trang lanh nhe phac vien bong ong gia mu dung bat dong ben duong (co do bong that)
	var rim := OmniLight3D.new()
	rim.light_color = Color(0.52, 0.66, 0.96)
	rim.light_energy = 0.34
	rim.omni_range = 4.6
	rim.omni_attenuation = 1.3
	rim.position = Vector3(0.55, 2.15, 0.25)
	rim.shadow_enabled = true
	rim.shadow_blur = 1.6
	rim.shadow_bias = 0.04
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
	while (ride_y < OLD_MAN_Y + 18.0 or _insects_duck or _scare_active or Game.busy) and phase == "ride" and is_inside_tree():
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
	p.seated_on_bike = true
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
			if _part2_done and ride_y >= END_Y - 0.15:
				ride_y = END_Y
				speed = 0.0
				_place_bike(ride_y)
				_update_player_on_bike()
				phase = "arrive"
				_on_arrive()
		"arrive":
			_update_player_on_bike()
			_update_old_man(delta)
		"dismount":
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

	if not _entered_courtyard and lx > 24.4 and lz > -15.0 and lz < 13.2:
		_entered_courtyard = true
		Game.complete_objective("walk_path")

	var inside_now: bool = lx > 33.85 and lx < 41.8 and lz > -13.8 and lz < 12.3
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
	if not is_inside_tree():
		return
	await Game.talk(D.arrive())
	if not is_inside_tree():
		return
	# Doi phase sang "dismount" TRUOC khi xuong xe de _process khong keo nhan vat nguoc len yen xe!
	phase = "dismount"
	await _dismount()
	if not is_inside_tree():
		return
	phase = "walk_home"
	_bike_leaving = true
	away_y = END_Y
	away_speed = 0.0
	if fireflies_road != null:
		fireflies_road.emitting = false
	Game.busy = false
	Game.set_mouse_captured(true)
	Game.player.global_position = stand_pos
	Game.player.set_mode("walk")
	Game.player.set_view(-PI * 0.46, -0.02)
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
	stand_pos = hp(-0.65, 0.08, 0.0)
	var target_yaw := -PI * 0.46
	p.seated_on_bike = false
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
	p.global_position = stand_pos
	Audio.play("step1", -14.0, 0.96)
