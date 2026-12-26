extends SceneBase
## CANH 2 – CHUYEN XE VE QUE (00:15). Ngoi sau xe om, chi nhin xung quanh.
## Di qua nguoi dan ong gia bit mat ben duong; con trung im bang 2 giay; dau ong ta quay theo xe.

const ROAD_A := 9.0
const ROAD_K := 65.0
const OLD_MAN_Y := 150.0
const END_Y := 345.0
const CRUISE := 6.6

var bike: Node3D
var bike_seat: Node3D
var headlight: SpotLight3D
var tail_light: OmniLight3D
var old_man: Node3D
var old_head: Node3D
var ride_y: float = -12.0
var speed: float = 0.0
var phase: String = "intro"      # intro | ride | arrive | away | after
var away_y: float = 0.0
var away_speed: float = 0.0
var stand_pos: Vector3 = Vector3.ZERO
var stand_yaw: float = 0.0
var _t: float = 0.0
var _passed_old: bool = false
var _insects_timer: float = 0.0
var _insects_duck: bool = false
var _head_tilt: float = 0.24
var _away_started: bool = false
var _finishing: bool = false


static func road_x(y: float) -> float:
	return ROAD_A * sin(y / ROAD_K)


static func road_dx(y: float) -> float:
	return ROAD_A / ROAD_K * cos(y / ROAD_K)


func _ready() -> void:
	Game.busy = false
	load_model("res://Assets/Models/road.glb")
	_setup_env()
	_setup_bike()
	_setup_old_man()
	ride_y = mark_pos("RideStart").z * -1.0
	_place_bike(ride_y)
	_setup_player()
	Audio.loop("engine", -13.0, 0.5)
	Audio.loop("wind", -18.0, 1.0)
	Audio.loop("crickets", -11.0, 1.0)
	Audio.play("engine_start", -8.0)
	Game.ui.set_fade(1.0)
	Game.set_mouse_captured(false)
	_start_sequence()


func _setup_env() -> void:
	make_environment(Color(0.012, 0.016, 0.036), Color(0.25, 0.31, 0.54), 0.34, true, Color(0.045, 0.06, 0.105), 0.013)
	var moon := DirectionalLight3D.new()
	moon.rotation_degrees = Vector3(-52.0, 35.0, 0.0)
	moon.light_color = Color(0.5, 0.6, 0.95)
	moon.light_energy = 0.22
	moon.shadow_enabled = false
	add_child(moon)


func _setup_bike() -> void:
	bike = load("res://Assets/Models/motorbike.glb").instantiate()
	bike.name = "Bike"
	add_child(bike)
	bike_seat = bike.get_node_or_null("MARK_Seat")
	var hl_anchor := bike.get_node_or_null("MARK_Headlight")
	headlight = SpotLight3D.new()
	bike.add_child(headlight)
	headlight.position = hl_anchor.position if hl_anchor != null else Vector3(0, 0.93, -0.66)
	headlight.rotation_degrees = Vector3(-6.0, 0.0, 0.0)
	headlight.light_color = Color(1.0, 0.92, 0.76)
	headlight.light_energy = 15.0
	headlight.spot_range = 52.0
	headlight.spot_angle = 29.0
	headlight.spot_attenuation = 0.85
	headlight.shadow_enabled = true
	headlight.light_specular = 0.9
	tail_light = OmniLight3D.new()
	bike.add_child(tail_light)
	tail_light.position = bp(0.0, -1.08, 0.72)
	tail_light.light_color = Color(1.0, 0.15, 0.1)
	tail_light.light_energy = 0.25
	tail_light.omni_range = 1.0


func _setup_old_man() -> void:
	old_man = load("res://Assets/Models/old_man.glb").instantiate()
	old_man.name = "OldMan"
	add_child(old_man)
	old_man.position = mark_pos("OldMan")
	old_man.rotation.y = PI * 0.5     # huong ra duong (phia -X)
	old_head = old_man.get_node_or_null("Head")
	if old_head != null:
		old_head.rotation.z = _head_tilt


func _setup_player() -> void:
	var p: Player = Game.player
	p.look_enabled = true
	p.pitch_min = deg_to_rad(-48.0)
	p.pitch_max = deg_to_rad(55.0)
	p.yaw_limit = PI
	p.set_mode("look")
	p.set_view(0.0, deg_to_rad(-5.0))


func _start_sequence() -> void:
	phase = "intro"
	Game.busy = true
	await Game.fade_in(1.8)
	if not is_inside_tree() or _finishing:
		return
	Game.set_mouse_captured(true)
	Game.player.set_mode("look")
	Game.busy = false
	phase = "ride"
	speed = 2.4
	await Game.wait(1.0)
	if phase == "ride" and is_inside_tree():
		await Game.talk(D.ride_driver())


func _place_bike(y: float) -> void:
	var x := road_x(y)
	var yaw: float = -atan(road_dx(y))
	var bob := 0.0
	if phase == "ride" or phase == "arrive":
		bob = sin(_t * 9.0) * 0.006 + sin(_t * 3.1) * 0.01
	bike.position = Vector3(x, 0.0 + bob, -y)
	bike.rotation = Vector3(sin(_t * 2.3) * 0.008, yaw, sin(_t * 1.7) * 0.014)


func _update_player_on_bike() -> void:
	var p: Player = Game.player
	if p == null or bike_seat == null:
		return
	var seat_world: Vector3 = bike.to_global(bike_seat.position)
	p.global_position = seat_world + Vector3(0.0, -1.58, 0.0)
	p.base_rotation_y = bike.rotation.y
	if p.mode == "look" or p.mode == "dialogue":
		p.rotation.y = p.base_rotation_y + p.view_yaw


func _update_old_man(delta: float) -> void:
	if old_head == null or old_man == null or bike == null:
		return
	var dist: float = old_man.global_position.distance_to(bike.global_position)
	if dist > 90.0:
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
			if remain < 34.0:
				target_speed = CRUISE * clampf(remain / 34.0, 0.1, 1.0)
			speed = move_toward(speed, target_speed, 2.2 * delta)
			ride_y += speed * delta
			_place_bike(ride_y)
			_update_player_on_bike()
			_update_old_man(delta)
			_update_insects(delta)
			if ride_y >= END_Y:
				ride_y = END_Y
				speed = 0.0
				_place_bike(ride_y)
				_update_player_on_bike()
				phase = "arrive"
				_on_arrive()
		"arrive":
			_update_player_on_bike()
			_update_old_man(delta)
		"away":
			away_speed = move_toward(away_speed, 4.6, 3.2 * delta)
			away_y += away_speed * delta
			_place_bike(away_y)
			_update_old_man(delta)
			if away_y > END_Y + 70.0:
				bike.visible = false
				phase = "after"
		"after":
			_update_old_man(delta)


func _update_insects(delta: float) -> void:
	if not _passed_old and ride_y >= OLD_MAN_Y - 0.6:
		_passed_old = true
		_insects_duck = true
		_insects_timer = 2.0
		Audio.set_loop_volume("crickets", -60.0)
		Audio.set_loop_volume("wind", -26.0)
	if _insects_duck:
		_insects_timer -= delta
		if _insects_timer <= 0.0:
			_insects_duck = false
			Audio.set_loop_volume("crickets", -11.0)
			Audio.set_loop_volume("wind", -18.0)


func _on_arrive() -> void:
	Game.busy = true
	Audio.set_loop_volume("engine", -20.0)
	await Game.wait(0.9)
	await Game.talk(D.arrive())
	_dismount()
	Game.busy = false
	phase = "away"
	away_y = END_Y
	away_speed = 0.0
	Audio.set_loop_volume("engine", -10.0)
	await Game.wait(0.6)
	Audio.stop_loop("engine", 2.6)
	Audio.stop_loop("wind", 2.0)
	await Game.wait(2.4)
	await Game.title_card("00:27", "QUÊ NHÀ – MƯỜI LĂM NĂM SAU", 4.2, false)
	await Game.narrate("Có những thứ trong căn nhà ấy chưa bao giờ rời đi.", 5.5, true)
	if _finishing:
		return
	_finishing = true
	Game.save_progress("hospital")
	await Game.fade_out(1.8)
	finished.emit("hospital")


func _dismount() -> void:
	# Hanh xuong xe, dung mot minh ben duong
	var p: Player = Game.player
	if p == null:
		return
	stand_pos = Vector3(road_x(END_Y) + 0.7, 0.05, -(END_Y - 0.4))
	stand_yaw = bike.rotation.y
	p.global_position = stand_pos
	p.base_rotation_y = stand_yaw
	p.rotation.y = stand_yaw + p.view_yaw
	p.set_mode("look")
