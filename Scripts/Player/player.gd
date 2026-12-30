extends CharacterBody3D
class_name Player
## Nguoi choi (Hanh) - goc nhin thu nhat.
## mode: "walk" (WASD + nhin + tuong tac) | "look" (chi nhin, vi tri do canh dat) |
##       "dialogue" (chi nhin, khoa tuong tac) | "locked" (khoa hoan toan)

const SPEED := 2.6
const ACCEL := 14.0
const SENS := 0.0022
const REACH := 2.6

var mode: String = "locked"
var view_yaw: float = 0.0
var view_pitch: float = 0.0
var yaw_limit: float = PI
var pitch_min: float = deg_to_rad(-78.0)
var pitch_max: float = deg_to_rad(78.0)
var base_rotation_y: float = 0.0
var look_enabled: bool = true
var focus: Interactable = null
var focus_prompt: String = ""
var body_offset_y: float = 0.0
var external_head_offset: Vector3 = Vector3.ZERO
var seated_on_bike: bool = false
var dbg_hit: String = ""

@onready var head: Node3D = $Head
@onready var camera: Camera3D = $Head/Camera3D
@onready var ray: RayCast3D = $Head/Camera3D/RayCast3D

var _bob_t: float = 0.0
var _bob_amp: float = 0.0
var _step_acc: float = 0.0
var _step_idx: int = 0
var _was_moving: bool = false
var _shadow_body: Node3D
var _shadow_hair: Node3D
var _shadow_arm_l: Node3D
var _shadow_arm_r: Node3D
var _shadow_leg_l: Node3D
var _shadow_leg_r: Node3D
var _ground_blob: MeshInstance3D


func _ready() -> void:
	ray.enabled = false
	ray.collision_mask = 3
	ray.target_position = Vector3(0, 0, -REACH)
	_build_self_shadow()


func _build_self_shadow() -> void:
	# Dang nu 1m64 chi do bong (SHADOWS_ONLY) co toc dai ngang lung, eo thon, vay nhe & tay chan dong bo buoc di
	_shadow_body = Node3D.new()
	_shadow_body.name = "SelfShadowBody"
	add_child(_shadow_body)

	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.15, 0.15, 0.15)
	mat.roughness = 1.0

	var add_part := func(parent: Node3D, mesh: Mesh, pos: Vector3) -> MeshInstance3D:
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.position = pos
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		# Chong cat bong (frustum/occlusion culling) khi camera goc nhin thu nhat quay hoac nhin xuong
		mi.extra_cull_margin = 4.0
		mi.ignore_occlusion_culling = true
		parent.add_child(mi)
		return mi

	# 1. Dau thanh manh + toc om dinh dau & mai hai ben + toc dai xoa ngang lung (du dua theo buoc di)
	var head_m := SphereMesh.new()
	head_m.radius = 0.094
	head_m.height = 0.215
	add_part.call(_shadow_body, head_m, Vector3(0.0, 1.56, 0.02))

	var crown_m := SphereMesh.new()
	crown_m.radius = 0.106
	crown_m.height = 0.21
	add_part.call(_shadow_body, crown_m, Vector3(0.0, 1.585, 0.045))

	# Hai lon toc mai dai om qua vai
	var side_lock := CapsuleMesh.new()
	side_lock.radius = 0.032
	side_lock.height = 0.36
	for sx in [-1.0, 1.0]:
		var sl: MeshInstance3D = add_part.call(_shadow_body, side_lock, Vector3(sx * 0.098, 1.43, 0.042))
		sl.rotation.z = sx * 0.14
		sl.rotation.x = 0.08

	# Khoi toc dai sau lung (pivot o gay de bay nhe khi buoc di)
	_shadow_hair = Node3D.new()
	_shadow_hair.name = "LongHairPivot"
	_shadow_hair.position = Vector3(0.0, 1.52, 0.095)
	_shadow_body.add_child(_shadow_hair)

	var hair_main := CapsuleMesh.new()
	hair_main.radius = 0.095
	hair_main.height = 0.52
	var hm_mi: MeshInstance3D = add_part.call(_shadow_hair, hair_main, Vector3(0.0, -0.22, 0.022))
	hm_mi.scale = Vector3(1.25, 1.0, 0.42)
	hm_mi.rotation.x = 0.07

	# 3 duoi toc so le tao net bong toc dai nu tinh mem mai
	var strand_m := CapsuleMesh.new()
	strand_m.radius = 0.036
	strand_m.height = 0.32
	for st_spec in [
		[Vector3(-0.075, -0.34, 0.030), 0.12],
		[Vector3(0.0, -0.39, 0.034), 0.0],
		[Vector3(0.075, -0.34, 0.030), -0.12],
	]:
		var st_mi: MeshInstance3D = add_part.call(_shadow_hair, strand_m, st_spec[0])
		st_mi.scale = Vector3(1.0, 1.0, 0.55)
		st_mi.rotation.z = st_spec[1]
		st_mi.rotation.x = 0.10

	# Co thanh manh
	var neck_m := CylinderMesh.new()
	neck_m.top_radius = 0.038
	neck_m.bottom_radius = 0.044
	neck_m.height = 0.105
	add_part.call(_shadow_body, neck_m, Vector3(0.0, 1.435, 0.022))

	# 2. Vai nu thon gon, nguc, eo thon & ta ao/vay chu A nhe
	var sh_m := CapsuleMesh.new()
	sh_m.radius = 0.056
	sh_m.height = 0.34
	var sh_mi: MeshInstance3D = add_part.call(_shadow_body, sh_m, Vector3(0.0, 1.35, 0.028))
	sh_mi.rotation.z = PI * 0.5

	var upper_torso := CylinderMesh.new()
	upper_torso.top_radius = 0.125
	upper_torso.bottom_radius = 0.098
	upper_torso.height = 0.32
	var ut_mi: MeshInstance3D = add_part.call(_shadow_body, upper_torso, Vector3(0.0, 1.21, 0.028))
	ut_mi.scale = Vector3(1.16, 1.0, 0.72)

	var waist_m := CylinderMesh.new()
	waist_m.top_radius = 0.096
	waist_m.bottom_radius = 0.132
	waist_m.height = 0.14
	var wm_mi: MeshInstance3D = add_part.call(_shadow_body, waist_m, Vector3(0.0, 1.00, 0.030))
	wm_mi.scale = Vector3(1.10, 1.0, 0.76)

	var skirt_m := CylinderMesh.new()
	skirt_m.top_radius = 0.132
	skirt_m.bottom_radius = 0.195
	skirt_m.height = 0.34
	var sk_mi: MeshInstance3D = add_part.call(_shadow_body, skirt_m, Vector3(0.0, 0.77, 0.030))
	sk_mi.scale = Vector3(1.05, 1.0, 0.84)

	# 3. Hai canh tay thon (canh tay tren + cang tay + ban tay)
	var uarm_m := CapsuleMesh.new()
	uarm_m.radius = 0.034
	uarm_m.height = 0.30
	var larm_m := CapsuleMesh.new()
	larm_m.radius = 0.028
	larm_m.height = 0.28

	_shadow_arm_l = Node3D.new()
	_shadow_arm_l.position = Vector3(-0.175, 1.35, 0.030)
	_shadow_body.add_child(_shadow_arm_l)
	var ual: MeshInstance3D = add_part.call(_shadow_arm_l, uarm_m, Vector3(-0.012, -0.14, 0.0))
	ual.rotation.z = -0.08
	var lal: MeshInstance3D = add_part.call(_shadow_arm_l, larm_m, Vector3(-0.024, -0.39, -0.025))
	lal.rotation.x = 0.14

	_shadow_arm_r = Node3D.new()
	_shadow_arm_r.position = Vector3(0.175, 1.35, 0.030)
	_shadow_body.add_child(_shadow_arm_r)
	var uar: MeshInstance3D = add_part.call(_shadow_arm_r, uarm_m, Vector3(0.012, -0.14, 0.0))
	uar.rotation.z = 0.08
	var lar: MeshInstance3D = add_part.call(_shadow_arm_r, larm_m, Vector3(0.024, -0.39, -0.025))
	lar.rotation.x = 0.14

	# 4. Hai chan thanh manh + ban chan
	var thigh_m := CapsuleMesh.new()
	thigh_m.radius = 0.052
	thigh_m.height = 0.42
	var calf_m := CapsuleMesh.new()
	calf_m.radius = 0.038
	calf_m.height = 0.40
	var foot_m := BoxMesh.new()
	foot_m.size = Vector3(0.075, 0.055, 0.20)

	_shadow_leg_l = Node3D.new()
	_shadow_leg_l.position = Vector3(-0.078, 0.78, 0.030)
	_shadow_body.add_child(_shadow_leg_l)
	add_part.call(_shadow_leg_l, thigh_m, Vector3(0.0, -0.19, 0.0))
	add_part.call(_shadow_leg_l, calf_m, Vector3(0.0, -0.55, 0.01))
	add_part.call(_shadow_leg_l, foot_m, Vector3(0.0, -0.75, -0.04))

	_shadow_leg_r = Node3D.new()
	_shadow_leg_r.position = Vector3(0.078, 0.78, 0.030)
	_shadow_body.add_child(_shadow_leg_r)
	add_part.call(_shadow_leg_r, thigh_m, Vector3(0.0, -0.19, 0.0))
	add_part.call(_shadow_leg_r, calf_m, Vector3(0.0, -0.55, 0.01))
	add_part.call(_shadow_leg_r, foot_m, Vector3(0.0, -0.75, -0.04))

	# Bong tiep xuc mem ngay duoi chan
	var blob_q := QuadMesh.new()
	blob_q.size = Vector2(0.68, 0.68)
	var blob_mat := StandardMaterial3D.new()
	blob_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	blob_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	blob_mat.albedo_color = Color(0.0, 0.0, 0.0, 0.34)
	blob_mat.albedo_texture = load("res://Assets/Textures/tex_soft.png")
	blob_mat.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	_ground_blob = MeshInstance3D.new()
	_ground_blob.name = "GroundContactShadow"
	_ground_blob.mesh = blob_q
	_ground_blob.material_override = blob_mat
	_ground_blob.rotation.x = -PI * 0.5
	_ground_blob.position = Vector3(0.0, 0.018, 0.02)
	_ground_blob.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_ground_blob.extra_cull_margin = 4.0
	_ground_blob.ignore_occlusion_culling = true
	add_child(_ground_blob)


func _update_self_shadow(delta: float) -> void:
	var seated := seated_on_bike or (mode == "look")
	if _shadow_body != null:
		_shadow_body.visible = not seated
		if not seated:
			var dt_k := clampf(delta * 14.0, 0.0, 1.0)
			_shadow_body.position = Vector3.ZERO
			_shadow_body.rotation.y = 0.0
			var swing := sin(_bob_t * 0.5) * 0.34 * _bob_amp
			if _shadow_leg_l != null:
				_shadow_leg_l.rotation.x = lerpf(_shadow_leg_l.rotation.x, swing, dt_k)
			if _shadow_leg_r != null:
				_shadow_leg_r.rotation.x = lerpf(_shadow_leg_r.rotation.x, -swing, dt_k)
			if _shadow_arm_l != null:
				_shadow_arm_l.rotation.x = lerpf(_shadow_arm_l.rotation.x, -swing * 0.62, dt_k)
			if _shadow_arm_r != null:
				_shadow_arm_r.rotation.x = lerpf(_shadow_arm_r.rotation.x, swing * 0.62, dt_k)
			if _shadow_hair != null:
				# Toc dai bay nhe ra sau va luon sang hai ben theo buoc chan
				_shadow_hair.rotation.x = lerpf(_shadow_hair.rotation.x, 0.08 * _bob_amp + absf(swing) * 0.14, dt_k)
				_shadow_hair.rotation.z = lerpf(_shadow_hair.rotation.z, sin(_bob_t * 0.5 + 0.6) * 0.09 * _bob_amp, dt_k)
	if _ground_blob != null:
		_ground_blob.visible = not seated


func teleport(pos: Vector3, yaw: float = 0.0) -> void:
	global_position = pos
	base_rotation_y = yaw
	view_yaw = 0.0
	view_pitch = 0.0
	rotation.y = yaw
	mode = "locked"
	if head:
		head.rotation.x = 0.0
		camera.position = Vector3.ZERO
	focus = null
	focus_prompt = ""


func set_view(yaw: float, pitch: float) -> void:
	view_yaw = yaw
	view_pitch = pitch
	_apply_view()


func set_mode(m: String) -> void:
	mode = m
	if m != "walk":
		velocity.x = 0.0
		velocity.z = 0.0
		_bob_amp = 0.0
	focus = null
	focus_prompt = ""


func _set_focus(it: Interactable) -> void:
	focus = it
	focus_prompt = it.prompt if it != null else ""


func _apply_view() -> void:
	if mode == "walk":
		rotation.y = view_yaw
	elif mode == "look" or mode == "dialogue":
		rotation.y = base_rotation_y + view_yaw
	head.rotation.x = view_pitch


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and look_enabled and Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED:
		if mode == "walk" or mode == "look" or mode == "dialogue":
			var rel: Vector2 = (event as InputEventMouseMotion).relative
			view_yaw -= rel.x * SENS
			view_pitch = clampf(view_pitch - rel.y * SENS, pitch_min, pitch_max)
			if mode == "look":
				if yaw_limit >= PI - 0.01:
					view_yaw = wrapf(view_yaw, -PI, PI)
				else:
					view_yaw = clampf(view_yaw, -yaw_limit, yaw_limit)
			_apply_view()
	elif event.is_action_pressed("interact") and mode == "walk" and not Game.busy:
		if focus != null and focus.enabled:
			var f := focus
			f.interact()
			get_viewport().set_input_as_handled()


func _physics_process(delta: float) -> void:
	if mode == "walk":
		_physics_walk(delta)
	else:
		_apply_view()
	_update_self_shadow(delta)


func _physics_walk(delta: float) -> void:
	var inp := Vector2.ZERO
	if not Game.busy:
		inp.x = Input.get_axis("move_left", "move_right")
		inp.y = Input.get_axis("move_forward", "move_back")
	var dir := Vector3(inp.x, 0.0, inp.y)
	if dir.length() > 1.0:
		dir = dir.normalized()
	var target := dir.rotated(Vector3.UP, view_yaw) * SPEED
	velocity.x = move_toward(velocity.x, target.x, ACCEL * delta)
	velocity.z = move_toward(velocity.z, target.z, ACCEL * delta)
	if not is_on_floor():
		velocity.y -= 9.8 * delta
	else:
		velocity.y = -0.1
	move_and_slide()

	# nhun dau + tieng buoc chan
	var horiz := Vector2(velocity.x, velocity.z).length()
	var moving := horiz > 0.4 and is_on_floor()
	_bob_amp = move_toward(_bob_amp, 1.0 if moving else 0.0, delta * 6.0)
	if moving:
		_bob_t += delta * 8.6
		_step_acc += horiz * delta
		if _step_acc >= 1.45:
			_step_acc = 0.0
			_step_idx = (_step_idx + 1) % 3
			Audio.play("step%d" % (_step_idx + 1), -17.0, randf_range(0.92, 1.08))
	else:
		_step_acc = 1.0
	camera.position.y = sin(_bob_t * 0.5) * 0.014 * _bob_amp
	camera.position.x = sin(_bob_t * 0.25) * 0.01 * _bob_amp

	_update_focus()
	_apply_view()


func _update_focus() -> void:
	if Game.busy or mode != "walk":
		if focus != null:
			_set_focus(null)
		return
	var from: Vector3 = camera.global_position
	var fwd: Vector3 = -camera.global_transform.basis.z
	var q := PhysicsRayQueryParameters3D.create(from, from + fwd * REACH, 3)
	q.exclude = [get_rid()]
	var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(q)
	var it: Interactable = null
	if not hit.is_empty():
		var c = hit.get("collider")
		dbg_hit = "%s(%s)@%.2f" % [String(c.name), c.get_class(), from.distance_to(hit.get("position", from))]
		if c is Interactable and c.enabled and c.prompt != "":
			it = c
	else:
		dbg_hit = "none"

	if it != focus:
		_set_focus(it)
	elif it != null:
		focus_prompt = it.prompt


func emit_focus_ui() -> void:
	if Game.ui != null:
		Game.ui.hud.set_focus(focus_prompt if not Game.busy else "")
