extends Node3D
class_name SceneBase
## Lop co so cho cac canh: nap mo hinh GLB tu Blender, tao va cham, den, vat tuong tac.

signal finished(next_id: String)

var model: Node3D
var marks: Dictionary = {}


static func bp(x: float, y: float, z: float) -> Vector3:
	## Doi toa do Blender (Z-up, +Y toi) sang Godot (Y-up, -Z toi).
	return Vector3(x, z, -y)


func _needs_bootstrap(scene_key: String) -> bool:
	## Canh bi chay le (F6 tren Room.tscn / Road.tscn) thi chua co Main, nguoi choi, UI.
	## Khi do chuyen sang Main.tscn va vao thang canh nay de game chay day du.
	if Game.player != null and Game.ui != null:
		return false
	Game.direct_scene = scene_key
	get_tree().call_deferred("change_scene_to_file", "res://Scenes/Main.tscn")
	return true


func load_model(path: String) -> Node3D:
	var ps: PackedScene = load(path)
	if ps == null:
		push_error("Khong nap duoc mo hinh: " + path)
		return null
	model = ps.instantiate()
	model.name = "Model"
	add_child(model)
	for c in model.get_children():
		var nm := String(c.name)
		if nm.begins_with("MARK_"):
			marks[nm.substr(5)] = c
	return model


func mark_pos(mname: String) -> Vector3:
	if marks.has(mname):
		return (marks[mname] as Node3D).global_position
	push_warning("Thieu marker: " + mname)
	return Vector3.ZERO


func node_named(nm: String) -> Node3D:
	if model == null:
		return null
	return model.get_node_or_null(nm) as Node3D


func add_static_box(pos: Vector3, size: Vector3, rot_y: float = 0.0) -> StaticBody3D:
	var sb := StaticBody3D.new()
	sb.collision_layer = 1
	sb.collision_mask = 0
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	sb.add_child(cs)
	sb.position = pos
	sb.rotation.y = rot_y
	add_child(sb)
	return sb


func col_bl(x: float, y: float, z: float, sx: float, sy: float, sz: float) -> StaticBody3D:
	## Hop va cham theo toa do Blender (tam hop + kich thuoc).
	return add_static_box(bp(x, y, z), Vector3(sx, sz, sy))


func add_it(id: String, x: float, y: float, z: float, sx: float, sy: float, sz: float, prompt: String, cb: Callable) -> Interactable:
	var it := Interactable.new()
	it.name = "IT_" + id
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(sx, sz, sy)
	cs.shape = bs
	it.add_child(cs)
	it.position = bp(x, y, z)
	it.prompt = prompt
	it.cb = cb
	add_child(it)
	it.set_meta("id", id)
	return it


func add_omni(pos: Vector3, color: Color, energy: float, rng: float, shadow: bool = false, atten: float = 1.0, spec: float = 0.5) -> OmniLight3D:
	var l := OmniLight3D.new()
	l.position = pos
	l.light_color = color
	l.light_energy = energy
	l.omni_range = rng
	l.omni_attenuation = atten
	l.shadow_enabled = shadow
	l.light_specular = spec
	add_child(l)
	return l


func add_spot(pos: Vector3, target: Vector3, color: Color, energy: float, rng: float, angle: float, shadow: bool = true, atten: float = 1.0) -> SpotLight3D:
	var l := SpotLight3D.new()
	add_child(l)
	l.position = pos
	l.look_at(target, Vector3.UP)
	l.light_color = color
	l.light_energy = energy
	l.spot_range = rng
	l.spot_angle = angle
	l.spot_attenuation = atten
	l.shadow_enabled = shadow
	return l


func make_environment(bg: Color, amb_color: Color, amb_energy: float, fog: bool = false, fog_color: Color = Color(0.5, 0.55, 0.6), fog_density: float = 0.01, tonemap: int = Environment.TONE_MAPPER_FILMIC) -> WorldEnvironment:
	var we := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = bg
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = amb_color
	e.ambient_light_energy = amb_energy
	e.tonemap_mode = tonemap
	if fog:
		e.fog_enabled = true
		e.fog_light_color = fog_color
		e.fog_density = fog_density
		e.fog_sky_affect = 0.0
	we.environment = e
	add_child(we)
	return we


func add_particles(pos: Vector3, amount: int, lifetime: float, extents: Vector3, vel_min: float, vel_max: float, gravity: Vector3, tex_name: String, color: Color, size: float, additive: bool = false, direction: Vector3 = Vector3.ZERO, spread: float = 20.0) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = amount
	p.lifetime = lifetime
	p.preprocess = lifetime
	p.local_coords = false
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = extents
	if direction != Vector3.ZERO:
		pm.direction = direction.normalized()
		pm.spread = spread
	pm.initial_velocity_min = vel_min
	pm.initial_velocity_max = vel_max
	pm.gravity = gravity
	var dm := StandardMaterial3D.new()
	dm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	dm.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	dm.billboard_keep_scale = true
	dm.albedo_texture = load("res://Assets/Textures/" + tex_name)
	dm.albedo_color = color
	dm.vertex_color_use_as_albedo = true
	if additive:
		dm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	var qm := QuadMesh.new()
	qm.size = Vector2(size, size)
	qm.material = dm
	p.process_material = pm
	p.draw_pass_1 = qm
	p.position = pos
	p.visibility_aabb = AABB(Vector3(-extents.x - 2.0, -6.0, -extents.z - 2.0), Vector3(extents.x * 2.0 + 4.0, 12.0, extents.z * 2.0 + 4.0))
	add_child(p)
	return p


func spawn_player(marker: String = "Start", yaw: float = 0.0) -> void:
	var p: Player = Game.player
	if p == null:
		return
	p.look_enabled = true
	if marks.has(marker):
		p.teleport(mark_pos(marker), yaw)
	else:
		p.teleport(Vector3.ZERO, yaw)
	p.set_mode("locked")


func _all_markers() -> Array:
	var out := []
	for c in model.get_children():
		if String(c.name).begins_with("MARK_"):
			out.append(String(c.name).substr(5))
	return out
