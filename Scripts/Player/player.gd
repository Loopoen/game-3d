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
var dbg_hit: String = ""

@onready var head: Node3D = $Head
@onready var camera: Camera3D = $Head/Camera3D
@onready var ray: RayCast3D = $Head/Camera3D/RayCast3D

var _bob_t: float = 0.0
var _bob_amp: float = 0.0
var _step_acc: float = 0.0
var _step_idx: int = 0
var _was_moving: bool = false


func _ready() -> void:
	ray.enabled = false
	ray.collision_mask = 3
	ray.target_position = Vector3(0, 0, -REACH)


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
