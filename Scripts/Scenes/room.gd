extends SceneBase
## CANH 1 – CAN PHONG TRO (23:32). Kham pha phong, doc tin nhan, nhan cuoc goi cua me, thu do roi di.

const TEX := "res://Assets/Textures/"

var its: Dictionary = {}
var phone_it: Interactable
var door_it: Interactable
var wallet_it: Interactable
var door_pivot: Node3D
var door_col: StaticBody3D
var fan_blades: Node3D
var phone_light: OmniLight3D
var lamp_light: OmniLight3D
var fan_on: bool = true
var door_opened: bool = false
var door_animating: bool = false
var leaving: bool = false
var call_ready: bool = false
var call_answered: bool = false
var interact_count: int = 0
var seen: Dictionary = {}
var _t: float = 0.0
var _wallet_nodes: Array = []
var _phone_nodes: Array = []
var _phone_taken: bool = false


func _ready() -> void:
	Game.busy = false
	load_model("res://Assets/Models/room.glb")
	_setup_door_and_corridor()
	fan_blades = node_named("FanBlades")
	_wallet_nodes = [node_named("Wallet"), node_named("WalletFlap")]
	_phone_nodes = [node_named("Phone"), node_named("PhoneScreen")]
	spawn_player("Start", 0.0)
	_build_collision()
	_build_lights()
	_build_atmosphere()
	_build_interactables()
	Audio.loop("city_rain", -10.5, 1.8)
	Audio.loop("city_traffic", -17.0, 2.2)
	Audio.loop("fan", -19.0, 1.8)
	Audio.loop("room_bgm", -11.5, 2.8)
	Game.ui.hud.show_hint(16.0)
	_intro()


func _add_corridor_box(pos_bl: Vector3, size_bl: Vector3, col: Color, tex_name: String = "", rough: float = 0.9) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(size_bl.x, size_bl.z, size_bl.y)
	var sm := StandardMaterial3D.new()
	sm.albedo_color = col
	sm.roughness = rough
	if tex_name != "":
		sm.albedo_texture = load(TEX + tex_name)
		sm.uv1_triplanar = true
		sm.uv1_scale = Vector3(0.7, 0.7, 0.7)
	bm.material = sm
	mi.mesh = bm
	mi.position = bp(pos_bl.x, pos_bl.y, pos_bl.z)
	add_child(mi)
	return mi


func _setup_door_and_corridor() -> void:
	# Gom canh cua + tay nam xoay quanh ban le tai X=0.35, Y=-1.85
	door_pivot = Node3D.new()
	door_pivot.name = "DoorPivot"
	add_child(door_pivot)
	door_pivot.global_position = bp(0.35, -1.85, 0.0)
	for nm in ["DoorLeaf", "DoorPanel1", "DoorPanel2", "DoorHandle", "DoorHandleB", "DoorLatch"]:
		var nd := node_named(nm)
		if nd != null:
			nd.reparent(door_pivot, true)
	# Hanh lang day tro ben ngoai cua chinh (de khi mo cua khong nhin thay khoang den trong)
	_add_corridor_box(Vector3(0.2, -2.6, -0.05), Vector3(4.6, 1.5, 0.1), Color(0.52, 0.52, 0.50), "tex_concrete.png", 0.92)
	_add_corridor_box(Vector3(0.2, -2.6, 2.72), Vector3(4.6, 1.5, 0.08), Color(0.42, 0.42, 0.44), "tex_roof.png", 0.85)
	_add_corridor_box(Vector3(0.2, -3.30, 0.52), Vector3(4.6, 0.12, 1.04), Color(0.58, 0.56, 0.52), "tex_wall_room.png", 0.95)
	_add_corridor_box(Vector3(0.2, -3.30, 1.08), Vector3(4.6, 0.15, 0.06), Color(0.24, 0.26, 0.28), "", 0.55)
	_add_corridor_box(Vector3(-2.05, -2.6, 1.35), Vector3(0.12, 1.5, 2.7), Color(0.52, 0.50, 0.47), "tex_wall_room.png", 0.95)
	_add_corridor_box(Vector3(2.45, -2.6, 1.35), Vector3(0.12, 1.5, 2.7), Color(0.52, 0.50, 0.47), "tex_wall_room.png", 0.95)


func _build_collision() -> void:
	col_bl(0, 0, -0.25, 4.5, 3.9, 0.5)          # san
	col_bl(0.4, -2.6, -0.25, 3.4, 1.5, 0.5)     # san hanh lang ngoai cua
	col_bl(0.4, -3.22, 1.35, 3.4, 0.14, 2.7)    # lan can hanh lang
	col_bl(-0.35, -2.55, 1.35, 0.14, 1.4, 2.7)  # chan trai hanh lang
	col_bl(1.85, -2.55, 1.35, 0.14, 1.4, 2.7)   # chan phai hanh lang
	col_bl(0, 0, 2.8, 4.5, 3.9, 0.1)             # tran
	col_bl(0, 1.86, 1.35, 4.44, 0.12, 2.7)       # tuong Bac
	col_bl(-2.16, 0, 1.35, 0.12, 3.84, 2.7)      # tuong Tay
	col_bl(-0.935, -1.86, 1.35, 2.57, 0.12, 2.7) # tuong Nam trai
	col_bl(1.685, -1.86, 1.35, 1.07, 0.12, 2.7)  # tuong Nam phai
	col_bl(0.75, -1.86, 2.375, 0.8, 0.12, 0.65)  # tuong Nam tren cua
	door_col = col_bl(0.75, -1.86, 1.05, 0.9, 0.14, 2.1) # canh cua (dong)
	col_bl(2.16, 1.0, 2.35, 0.12, 1.1, 0.7)      # tuong Dong tren cua so
	col_bl(2.16, 1.885, 1.35, 0.12, 0.67, 2.7)
	col_bl(2.16, -0.885, 1.35, 0.12, 2.67, 2.7)
	col_bl(2.16, 1.0, 0.5, 0.12, 1.1, 1.0)       # tuong Duoi cua so
	col_bl(2.16, 1.0, 1.5, 0.12, 1.1, 1.0)       # song cua so
	col_bl(-1.6, 1.05, 0.3, 0.96, 1.97, 0.62)    # giuong
	col_bl(-1.45, -1.5, 0.975, 1.02, 0.6, 1.95)  # tu quan ao
	col_bl(1.775, 0.975, 0.38, 0.67, 1.57, 0.76) # ban lam viec
	col_bl(1.02, 0.95, 0.45, 0.46, 0.46, 0.9)    # ghe
	col_bl(-0.45, 1.2, 0.6, 0.34, 0.34, 1.2)     # quat dung
	col_bl(-1.2, 0.22, 0.2, 0.6, 0.5, 0.4)       # hop nhua + ghe nhua
	col_bl(1.68, -1.62, 0.25, 0.32, 0.22, 0.5)   # ba lo


func _build_lights() -> void:
	make_environment(Color(0.012, 0.017, 0.032), Color(0.3, 0.38, 0.62), 0.16)
	lamp_light = add_omni(bp(1.86, 1.4, 1.22), Color(1.0, 0.72, 0.42), 0.95, 3.9, true, 1.5)
	add_omni(bp(0.0, 0.0, 1.9), Color(1.0, 0.84, 0.66), 0.1, 7.0, false, 0.8)
	add_spot(bp(3.3, 1.0, 1.9), bp(1.3, 0.2, 0.8), Color(0.48, 0.62, 1.0), 1.5, 7.0, 30.0, true, 1.0)
	phone_light = add_omni(bp(1.6, 0.95, 0.84), Color(0.55, 0.75, 1.0), 0.1, 0.9, false, 1.0)
	add_omni(bp(0.5, -2.5, 2.45), Color(0.62, 0.72, 0.92), 0.22, 4.8, false, 1.1)


func _build_atmosphere() -> void:
	# mua ngoai cua so (con hem) + ngoai hanh lang truoc cua
	add_particles(bp(3.0, 1.0, 2.9), 170, 0.85, Vector3(0.75, 0.1, 1.1), 5.5, 7.5, Vector3(0, -3.0, 0), "tex_rain.png", Color(0.72, 0.8, 1.0, 0.4), 0.55, false, Vector3(0, -1, 0), 2.0)
	add_particles(bp(0.6, -3.8, 2.9), 110, 0.85, Vector3(1.6, 0.1, 0.6), 5.5, 7.5, Vector3(0, -3.0, 0), "tex_rain.png", Color(0.72, 0.8, 1.0, 0.36), 0.55, false, Vector3(0, -1, 0), 2.0)
	# bui li ti trong phong
	add_particles(bp(0.0, 0.2, 1.4), 44, 9.0, Vector3(1.8, 1.0, 1.5), 0.02, 0.07, Vector3(0, 0.01, 0), "tex_dust.png", Color(1.0, 0.84, 0.64, 0.3), 0.012, true, Vector3(0, 1, 0), 180.0)


func _build_interactables() -> void:
	its["bill"] = add_it("bill", 1.68, 1.42, 0.80, 0.22, 0.2, 0.1, "Xem hóa đơn tiền nhà", _on_bill)
	its["notice"] = add_it("notice", 1.88, 1.26, 0.80, 0.22, 0.2, 0.1, "Xem thông báo của chủ nhà", _on_notice)
	its["papers"] = add_it("papers", 1.84, 0.34, 0.80, 0.26, 0.3, 0.1, "Xem giấy tờ công việc", _on_papers)
	wallet_it = add_it("wallet", 1.58, 1.2, 0.80, 0.22, 0.2, 0.1, "Xem ví tiền", _on_wallet)
	its["wallet"] = wallet_it
	phone_it = add_it("phone", 1.6, 0.95, 0.80, 0.24, 0.26, 0.1, "Xem điện thoại", _on_phone)
	its["phone"] = phone_it
	its["photo"] = add_it("photo", -0.35, 1.72, 1.62, 0.6, 0.12, 0.48, "Quan sát ảnh gia đình", _on_photo)
	its["bed"] = add_it("bed", -1.6, 1.0, 0.5, 0.9, 1.85, 0.42, "Ngủ / Quan sát giường", _on_bed)
	its["wardrobe"] = add_it("wardrobe", -1.45, -1.17, 1.0, 0.95, 0.1, 1.8, "Mở tủ quần áo", _on_wardrobe)
	its["window"] = add_it("window", 2.0, 1.0, 1.52, 0.14, 1.08, 0.95, "Nhìn ra ngoài", _on_window)
	its["calendar"] = add_it("calendar", -2.06, -0.35, 1.5, 0.1, 0.36, 0.46, "Xem tờ lịch", _on_calendar)
	door_it = add_it("door", 0.75, -1.78, 1.05, 0.84, 0.18, 1.92, "Cửa chính", _on_door)
	its["door"] = door_it


# ---------------------------------------------------------------- dong mo dau
func _intro() -> void:
	Game.busy = true
	Game.ui.set_fade(1.0)
	Game.set_mouse_captured(false)
	await Game.wait(0.5)
	await Game.fade_in(2.4)
	await Game.title_card("23:32", "THÀNH PHỐ / CĂN PHÒNG TRỌ", 3.6, false)
	await Game.narrate("Một ngày làm việc nữa đã kết thúc.", 4.5, true)
	if leaving:
		return
	Game.busy = false
	Game.player.set_mode("walk")
	Game.set_mouse_captured(true)


# ---------------------------------------------------------------- tuong tac
func _count(id: String) -> void:
	if seen.has(id):
		return
	seen[id] = true
	interact_count += 1


func _after_interaction() -> void:
	if interact_count >= 2 and not call_ready and not call_answered and not leaving and not Game.busy:
		_trigger_call()


func _on_bill() -> void:
	_count("bill")
	await Game.paper("Hóa đơn tiền phòng", [TEX + "doc_bill.png"], ["Tiền phòng tháng này vẫn chưa đóng. Chủ nhà đã dán giấy nhắc nợ."])
	_after_interaction()


func _on_notice() -> void:
	_count("notice")
	await Game.paper("Thông báo của chủ nhà", [TEX + "doc_notice.png"], ["Chủ nhà yêu cầu bàn giao phòng trước ngày 31/12.\n\"Chưa đóng thì cuối tuần dọn ra nhé.\""])
	_after_interaction()


func _on_papers() -> void:
	_count("papers")
	await Game.paper("Giấy tờ công việc", [TEX + "doc_work.png"], ["Báo cáo tháng 12 vẫn còn dang dở. Hạnh chưa làm xong."])
	_after_interaction()


func _on_photo() -> void:
	_count("photo")
	await Game.paper("Ảnh gia đình", [TEX + "doc_photo_family.png"], ["Ảnh chụp bốn người. Hạnh đứng ở ngoài rìa."])
	_after_interaction()


func _on_bed() -> void:
	_count("bed")
	if Game.get_flag("call_done"):
		await Game.talk([D.think("Giờ không ngủ được nữa. Phải thu dọn đồ về quê ngay.")])
	else:
		await Game.talk([D.think("Nằm xuống thì sẽ ngủ mất. Còn bao nhiêu thứ chưa làm.")])
	_after_interaction()


func _on_wardrobe() -> void:
	_count("wardrobe")
	await Game.talk([D.narr("Tủ quần áo cũ. Mùi long não vẫn còn.")])
	_after_interaction()


func _on_window() -> void:
	_count("window")
	await Game.talk([D.think("Mưa vẫn chưa dứt. Con hẻm tối om, chỉ còn ngọn đèn nhà đối diện.")])
	_after_interaction()


func _on_calendar() -> void:
	await Game.talk([D.narr("Tờ lịch tháng 12. Ngày 30 bị khoanh đỏ: hạn đóng tiền phòng.")])


func _on_wallet() -> void:
	_count("wallet")
	if not Game.get_flag("has_wallet"):
		Game.set_flag("has_wallet")
		Game.complete_objective("wallet")
		Game.toast("Đã lấy ví")
	var res: Dictionary = await Game.wallet(Game.get_flag("has_money"), Game.get_flag("has_idcard"))
	if res.get("has_money", false) and not Game.get_flag("has_money"):
		Game.set_flag("has_money")
		Game.complete_objective("money")
		Game.toast("Đã lấy tiền mặt")
	if res.get("has_id", false) and not Game.get_flag("has_idcard"):
		Game.set_flag("has_idcard")
		Game.complete_objective("idcard")
		Game.toast("Đã lấy giấy tờ tùy thân")
	if Game.get_flag("has_money") and Game.get_flag("has_idcard"):
		_hide_wallet()
	_after_interaction()


func _hide_wallet() -> void:
	# Vi da lay het do -> bien mat khoi ban
	for n in _wallet_nodes:
		if n != null and is_instance_valid(n):
			n.visible = false
	wallet_it.enabled = false
	wallet_it.prompt = ""
	Audio.play("click", -12.0)


func _hide_phone() -> void:
	# Dien thoai da cat vao tui -> bien mat khoi ban
	_phone_taken = true
	for n in _phone_nodes:
		if n != null and is_instance_valid(n):
			n.visible = false
	if phone_light != null:
		phone_light.visible = false
	phone_it.enabled = false
	phone_it.prompt = ""


func _on_phone() -> void:
	if leaving:
		return
	if call_ready and not call_answered:
		_answer_call()
		return
	if call_answered:
		if not Game.get_flag("has_phone"):
			Game.set_flag("has_phone")
			Game.complete_objective("phone")
			Audio.play("click", -10.0)
			Game.toast("Đã lấy điện thoại")
			_hide_phone()
		return
	await Game.phone_message("Mẹ", "23:35", D.phone_msg_mom())
	_count("phone_msg")
	_after_interaction()


func _trigger_call() -> void:
	call_ready = true
	phone_it.prompt = "Trả lời điện thoại"
	Audio.set_loop_volume("room_bgm", -16.0, 0.8)
	Audio.loop("phone_ring", -9.0, 0.2)
	Audio.play("phone_buzz", -6.0)
	Game.toast("Điện thoại đang rung…", 3.4)


func _answer_call() -> void:
	call_answered = true
	call_ready = false
	Audio.stop_loop("phone_ring", 0.3)
	phone_it.prompt = "Lấy điện thoại"
	await Game.talk(D.call_mom())
	Audio.set_loop_volume("room_bgm", -12.0, 2.2)
	Game.set_flag("call_done")
	Game.set_objectives([
		["wallet", "Lấy ví", Game.get_flag("has_wallet")],
		["idcard", "Lấy giấy tờ tùy thân", Game.get_flag("has_idcard")],
		["money", "Lấy tiền mặt", Game.get_flag("has_money")],
		["phone", "Lấy điện thoại", Game.get_flag("has_phone")],
		["door", "Đóng cửa phòng trọ", false],
	])
	door_it.prompt = "Mở cửa phòng trọ"


func _on_door() -> void:
	if leaving or door_animating:
		return
	if not Game.get_flag("call_done"):
		await Game.talk([D.think("Còn sớm quá. Điện thoại còn chưa reo.")])
		return
	if not Game.all_objectives_done("door"):
		var missing: Array = []
		for o in Game.objectives:
			if o.id != "door" and not o.done:
				missing.append(o.text.to_lower())
		Game.toast("Còn đồ chưa mang theo: " + ", ".join(missing) + ".")
		return
	if not door_opened:
		await _open_door()
		return
	_leaving()


func _open_door() -> void:
	door_animating = true
	door_opened = true
	door_it.prompt = ""
	if door_col != null:
		door_col.collision_layer = 0
	Audio.play("door_creak", -6.0)
	if door_pivot != null:
		var tw := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
		tw.tween_property(door_pivot, "rotation:y", -deg_to_rad(80.0), 0.78)
		await tw.finished
	# Mo rong vung tuong tac bao trum khung cua + canh cua dang mo de de nhan dong cua
	door_it.position = bp(0.68, -2.10, 1.05)
	var cs := door_it.get_child(0) as CollisionShape3D
	if cs != null and cs.shape is BoxShape3D:
		(cs.shape as BoxShape3D).size = Vector3(1.10, 2.0, 1.05)
	door_it.prompt = "Đóng cửa phòng trọ"
	door_animating = false


func _leaving() -> void:
	leaving = true
	door_animating = true
	door_it.enabled = false
	door_it.prompt = ""
	Game.complete_objective("door")
	Game.busy = true
	var p: Player = Game.player
	p.set_mode("locked")
	Game.set_mouse_captured(false)
	# Hanh buoc ra hanh lang ngoai cua va quay lai khep cua phong tro
	if p != null:
		var out_pos := Vector3(0.80, p.global_position.y, 2.76)
		var start_yaw := wrapf(p.rotation.y, -PI, PI)
		var start_pitch := p.view_pitch
		var tw_p := create_tween().set_parallel(true).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		tw_p.tween_property(p, "global_position", out_pos, 0.44)
		tw_p.tween_method(func(a: float) -> void:
			var yw := lerp_angle(start_yaw, 0.05, a)
			p.rotation.y = yw
			p.set_view(yw, lerpf(start_pitch, -0.04, a))
		, 0.0, 1.0, 0.44)
		await tw_p.finished
	if door_pivot != null:
		var tw_d := create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw_d.tween_property(door_pivot, "rotation:y", 0.0, 0.42)
		await tw_d.finished
	Audio.play("door_close", -4.0)
	# Khi hoan thanh, thanh nhiem vu bien mat
	Game.set_objectives([])
	Audio.stop_loop("fan", 0.5)
	Audio.stop_loop("city_rain", 1.4)
	Audio.stop_loop("city_traffic", 1.4)
	Audio.stop_loop("room_bgm", 1.6)
	await Game.wait(0.35)
	await Game.fade_out(1.2)
	Audio.play("engine_start", -3.0)
	await Game.wait(1.6)
	finished.emit("road")


func _process(delta: float) -> void:
	_t += delta
	if fan_on and fan_blades != null:
		fan_blades.rotate_object_local(Vector3.RIGHT, 24.0 * delta)
	if phone_light != null and not _phone_taken:
		if call_ready:
			phone_light.light_energy = 0.12 + 0.16 * absf(sin(_t * 13.0))
		else:
			phone_light.light_energy = 0.1 + 0.02 * sin(_t * 2.0)
	if lamp_light != null:
		lamp_light.light_energy = 0.95 + 0.025 * sin(_t * 31.0) + 0.015 * sin(_t * 7.3)
