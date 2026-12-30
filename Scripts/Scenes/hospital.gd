extends SceneBase
## CANH 3 – PHONG BENH 102 (06:10).
## Hanh den benh vien huyen hoi y ta, vao phong 102 gap Me va Cha (Ong Phat).
## Cha yeu ot nam tay co, dua so do ("Cai nha dang o, cha cho con. Ve o voi me.").
## Nguoi choi tu tay ky ten -> ngoi but ri muc do trong 0.5 giay -> Hanh khoc vi tuong cha da thay doi
## -> Doan ket mo rong: co nghi viec, don ve que.

var door_102: Node3D
var door_102_col: StaticBody3D
var door_102_it: Interactable
var nurse_node: Node3D
var nurse_it: Interactable
var mom_node: Node3D
var father_head: Node3D
var father_hand: Node3D
var red_deed: Node3D
var seat_it: Interactable
var chart_it: Interactable
var ecg_light: OmniLight3D

var _door_open: bool = false
var _door_busy: bool = false
var _asked_nurse: bool = false
var _mom_greeted: bool = false
var _seq_started: bool = false
var _t: float = 0.0
var _ecg_t: float = 0.0
var _tear_overlay: ColorRect


func _ready() -> void:
	if _needs_bootstrap("hospital"):
		return
	Game.busy = false
	Game.set_objectives([])
	_adopt_or_load_model()
	_setup_env_and_lights()
	_setup_collision()
	_setup_interactables()
	_setup_tear_overlay()
	spawn_player("Start", PI)
	Game.player.seated_on_bike = false
	Game.player.pitch_min = deg_to_rad(-72.0)
	Game.player.pitch_max = deg_to_rad(72.0)
	if Game.ui != null and Game.ui.dialogue != null:
		Game.ui.dialogue.cue.connect(_on_dialogue_cue)
	_intro()


func _exit_tree() -> void:
	if Game.ui != null and Game.ui.dialogue != null and Game.ui.dialogue.cue.is_connected(_on_dialogue_cue):
		Game.ui.dialogue.cue.disconnect(_on_dialogue_cue)


func _adopt_or_load_model() -> void:
	var existing := get_node_or_null("hospital_room") as Node3D
	if existing == null:
		load_model("res://Assets/Models/hospital_room.glb")
	else:
		model = existing
		model.name = "Model"
		for c in model.get_children():
			var nm := String(c.name)
			if nm.begins_with("MARK_"):
				marks[nm.substr(5)] = c
	door_102 = node_named("DoorRoom102")
	nurse_node = node_named("Nurse")
	mom_node = node_named("Mother")
	father_head = node_named("FatherHead")
	father_hand = node_named("FatherHand")
	red_deed = node_named("RedDeed")
	# Bat do bong lien tuc cho toan bo nhan vat nguoi trong benh vien (Y ta, Me, Ong Phat)
	for char_n in [nurse_node, mom_node, node_named("FatherBody"), father_head, father_hand]:
		if char_n != null:
			for m in char_n.find_children("*", "GeometryInstance3D", true, false):
				var gi := m as GeometryInstance3D
				if gi != null:
					gi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
					gi.extra_cull_margin = 3.5
					gi.ignore_occlusion_culling = true


func _setup_env_and_lights() -> void:
	# Sang som 06:10 trong benh vien huyen: anh sang lanh nhe + nang som mem qua cua so phong 102
	make_environment(Color(0.22, 0.27, 0.32), Color(0.76, 0.82, 0.85), 0.44, false, Color(0.5, 0.58, 0.62), 0.008)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-26.0, 75.0, 0.0)
	sun.light_color = Color(0.96, 0.94, 0.88)
	sun.light_energy = 0.65
	sun.shadow_enabled = true
	sun.shadow_blur = 1.6
	add_child(sun)

	var l_h1 := add_omni(Vector3(1.4, 2.95, -7.0), Color(0.90, 0.96, 1.0), 1.35, 11.0, true, 1.2)
	var l_h2 := add_omni(Vector3(1.4, 2.95, -4.0), Color(0.90, 0.96, 1.0), 1.25, 10.0, true, 1.2)
	var l_r1 := add_omni(Vector3(1.8, 2.95, 0.9), Color(0.95, 0.96, 0.94), 1.45, 11.5, true, 1.15)
	for l_sh in [l_h1, l_h2, l_r1]:
		l_sh.shadow_blur = 1.6
		l_sh.shadow_bias = 0.04

	# Anh sang som tu cua so chieu xien vao giuong benh Ong Phat
	var win_sp := add_spot(Vector3(5.65, 2.15, 1.20), Vector3(2.8, 0.75, 1.55), Color(0.94, 0.96, 1.0), 1.9, 8.5, 48.0, true, 1.1)
	win_sp.shadow_blur = 1.8

	# Anh xanh nhe nhap nhay tu may do nhip tim canh giuong
	ecg_light = add_omni(Vector3(4.15, 1.05, 1.82), Color(0.18, 0.92, 0.42), 0.28, 2.2, false, 1.5)


func _setup_collision() -> void:
	# San & 4 tuong bao quanh (X = -2.2 .. +5.8, Z = -9.5 .. +4.5)
	add_static_box(Vector3(1.80, -0.10, -2.50), Vector3(8.20, 0.20, 14.20))
	add_static_box(Vector3(-2.20, 1.60, -2.50), Vector3(0.24, 3.20, 14.20))
	add_static_box(Vector3(5.80, 1.60, -2.50), Vector3(0.24, 3.20, 14.20))
	add_static_box(Vector3(1.80, 1.60, -9.50), Vector3(8.20, 3.20, 0.24))
	add_static_box(Vector3(1.80, 1.60, 4.50), Vector3(8.20, 3.20, 0.24))
	# Vach ngan Z = -2.50 (cua tai X = -0.50 .. +0.55)
	add_static_box(Vector3(-1.36, 1.60, -2.50), Vector3(1.72, 3.20, 0.22))
	add_static_box(Vector3(3.19, 1.60, -2.50), Vector3(5.28, 3.20, 0.22))
	door_102_col = add_static_box(Vector3(0.025, 1.10, -2.50), Vector3(1.06, 2.20, 0.20))
	# Noi that hanh lang
	add_static_box(Vector3(4.45, 0.65, -5.85), Vector3(2.30, 1.30, 0.90))  # quay truc y ta
	add_static_box(Vector3(-1.75, 0.50, -6.10), Vector3(0.56, 1.00, 3.80)) # ghe cho
	# Noi that phong 102
	add_static_box(Vector3(3.45, 0.55, 1.60), Vector3(1.16, 1.10, 2.16))   # giuong benh
	add_static_box(Vector3(4.45, 0.60, 1.85), Vector3(0.56, 1.20, 0.60))   # may ECG & cay IV
	add_static_box(Vector3(2.42, 0.50, 2.38), Vector3(0.58, 1.00, 0.58))   # tu dau giuong
	add_static_box(Vector3(-1.55, 0.45, 2.80), Vector3(1.05, 0.90, 0.65))  # ban nho goc trai


func _setup_interactables() -> void:
	nurse_it = _add_hosp_it("nurse", Vector3(3.90, 1.35, -5.85), Vector3(1.45, 1.35, 1.35), "Hỏi y tá phòng bệnh của ba", _on_nurse)
	door_102_it = _add_hosp_it("door_102", Vector3(0.02, 1.15, -2.50), Vector3(1.15, 2.20, 0.65), "Mở cửa Phòng 102", _on_door_102)
	chart_it = _add_hosp_it("chart", Vector3(3.45, 0.90, 0.52), Vector3(0.65, 0.65, 0.45), "Xem hồ sơ bệnh án cuối giường", _on_chart)
	seat_it = _add_hosp_it("father_seat", Vector3(2.45, 0.95, 1.50), Vector3(1.25, 1.20, 1.35), "Ngồi xuống cạnh giường nói chuyện với cha", _on_sit_with_father)


func _add_hosp_it(id: String, pos: Vector3, sz: Vector3, prompt_text: String, cb: Callable) -> Interactable:
	var it := Interactable.new()
	it.name = "IT_Hosp_" + id
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = sz
	cs.shape = bs
	it.add_child(cs)
	it.position = pos
	it.prompt = prompt_text
	it.cb = cb
	add_child(it)
	it.set_meta("id", id)
	return it


func _setup_tear_overlay() -> void:
	var cl := CanvasLayer.new()
	cl.layer = 6
	add_child(cl)
	_tear_overlay = ColorRect.new()
	_tear_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_tear_overlay.color = Color(0.75, 0.85, 0.95, 0.0)
	_tear_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cl.add_child(_tear_overlay)


func _process(delta: float) -> void:
	_t += delta
	_ecg_t += delta
	# Nhip nhap nhay nhe cua may do nhip tim (cham va yeu)
	if ecg_light != null:
		var beat := pow(maxf(0.0, sin(_ecg_t * 4.2)), 10.0)
		ecg_light.light_energy = 0.18 + 0.24 * beat
	if _sign_red_timer > 0.0 and _sign_canvas != null:
		_sign_red_timer = maxf(0.0, _sign_red_timer - delta)
		_sign_canvas.queue_redraw()


func _intro() -> void:
	Game.busy = true
	Game.ui.set_fade(1.0)
	Game.set_mouse_captured(false)
	Audio.loop("birds", -20.0, 1.5)
	Audio.loop("wind", -26.0, 1.5)
	await Game.wait(0.4)
	await Game.title_card("06:10", "BỆNH VIỆN HUYỆN  ·  KHOA NỘI", 3.4, true)
	if not is_inside_tree():
		return
	await Game.fade_in(1.6)
	if not is_inside_tree():
		return
	Game.busy = false
	Game.player.set_mode("walk")
	Game.set_mouse_captured(true)
	Game.ui.hud.show_hint(10.0)
	Game.set_objectives([
		["ask_nurse", "Hỏi y tá ở quầy trực xem ba nằm phòng nào", false],
		["enter_102", "Vào Phòng 102 thăm ba", false],
	])


func _on_nurse() -> void:
	if _seq_started:
		return
	if _asked_nurse:
		await Game.talk([D.say("Y tá", "Ông Phát ở Phòng 102 ngay cuối hành lang bên phải nhé cô.")])
		return
	_asked_nurse = true
	nurse_it.prompt = "Hỏi lại y tá"
	await Game.talk(D.nurse())
	Game.complete_objective("ask_nurse")


func _on_door_102() -> void:
	if _door_busy or _seq_started:
		return
	if not _asked_nurse:
		await Game.talk([D.think("Mình qua quầy trực hỏi chị y tá xem ba nằm phòng nào trước đã.")])
		return
	_door_busy = true
	if not _door_open:
		_door_open = true
		if door_102_col != null:
			door_102_col.collision_layer = 0
		Audio.play("door_creak", -6.0, 1.05)
		if door_102 != null:
			var tw := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
			tw.tween_property(door_102, "rotation:y", -deg_to_rad(84.0), 0.78)
			await tw.finished
		door_102_it.prompt = "Đóng cửa Phòng 102"
		Game.complete_objective("enter_102")
		if not _mom_greeted:
			_mom_greeted = true
			await _run_mom_greeting()
	else:
		_door_open = false
		Audio.play("door_creak", -6.5, 0.98)
		if door_102 != null:
			var tw_c := create_tween().set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
			tw_c.tween_property(door_102, "rotation:y", 0.0, 0.72)
			await tw_c.finished
		if door_102_col != null:
			door_102_col.collision_layer = 1
		Audio.play("door_close", -7.0, 1.02)
		door_102_it.prompt = "Mở cửa Phòng 102"
	_door_busy = false


func _run_mom_greeting() -> void:
	await Game.wait(0.35)
	if not is_inside_tree():
		return
	await Game.talk([
		D.say("Mẹ", "Hạnh lên rồi hả con? Đêm qua ngủ có được chút nào không?"),
		D.say("Hạnh", "Dạ con ngủ được một lát rồi bác Long chở lên ngay. Ba trong này sao rồi mẹ?"),
		D.say("Mẹ", "Ba mày vừa tỉnh, hỏi con từ chiều hôm qua tới giờ. Cứ vào ngồi nói chuyện với ba đi, mẹ ra ngoài lấy phiếu thuốc với châm thêm bình nước sôi một lát."),
		D.narr("Mẹ vỗ nhẹ lên vai Hạnh rồi lặng lẽ bước ra hành lang, khép hờ cánh cửa phòng 102 lại."),
	])
	if not is_inside_tree():
		return
	# Me buoc ra ngoai lay phieu thuoc & nuoc soi, de lai khong gian rieng cho hai cha con
	if mom_node != null:
		var tw_m := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		tw_m.tween_property(mom_node, "position", Vector3(0.05, 0.0, -3.60), 1.4)
		await tw_m.finished
		mom_node.visible = false
	Game.set_objectives([
		["talk_father", "Ngồi xuống ghế cạnh giường nói chuyện với ba", false],
	])


func _on_chart() -> void:
	if _seq_started:
		return
	await Game.talk([
		D.narr("Bảng hồ sơ bệnh án treo cuối giường: 'Trần Văn Phát — Suy kiệt, huyết áp thấp. Vết rạn xương cũ ở cẳng chân phải.'"),
		D.think("Dưới góc phiếu có dòng ghi chú nhỏ bằng bút chì: 'Vết thương cũ không giống trượt ngã thông thường — bệnh nhân từ chối chụp lại.' Lạ thật..."),
	])


func _on_dialogue_cue(cue_name: String) -> void:
	match cue_name:
		"look_window":
			if father_head != null:
				var tw := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
				tw.tween_property(father_head, "rotation:z", -deg_to_rad(38.0), 0.9)
		"look_back":
			if father_head != null:
				var tw := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
				tw.tween_property(father_head, "rotation:z", deg_to_rad(28.0), 0.85)
		"hold_hand":
			# Cha yeu ot dua tay nam tay Hanh & day cuon so do ve phia co
			if father_hand != null:
				var tw_h := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
				tw_h.tween_property(father_hand, "rotation:y", deg_to_rad(26.0), 0.85)
			if red_deed != null:
				var tw_d := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
				tw_d.tween_property(red_deed, "position", Vector3(2.86, 0.86, 1.65), 0.95)
			Audio.play("heartbeat", -9.0, 0.88)


func _on_sit_with_father() -> void:
	if _seq_started:
		return
	_seq_started = true
	seat_it.enabled = false
	seat_it.prompt = ""
	if chart_it != null:
		chart_it.enabled = false
	Game.complete_objective("talk_father")
	Game.busy = true

	var p: Player = Game.player
	p.set_mode("locked")
	# Di chuyen Hanh ngoi xuong ghe canh giuong, nhin thang vao Ong Phat
	var seat_pos := Vector3(2.26, -0.22, 1.48)
	var look_dir := Vector3(3.45, 0.94, 2.24) - (seat_pos + Vector3(0.0, 1.58, 0.0))
	var tgt_yaw := atan2(-look_dir.x, -look_dir.z)
	var tgt_pitch := atan2(look_dir.y, Vector2(look_dir.x, look_dir.z).length())
	var tw_s := create_tween().set_parallel(true).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw_s.tween_property(p, "global_position", seat_pos, 0.75)
	tw_s.tween_method(func(a: float) -> void:
		p.base_rotation_y = lerp_angle(p.rotation.y, tgt_yaw, a)
		p.rotation.y = p.base_rotation_y
		p.set_view(0.0, lerpf(p.view_pitch, tgt_pitch, a))
	, 0.0, 1.0, 0.75)
	await tw_s.finished
	if not is_inside_tree():
		return

	# 1) Tro chuyen mo dau voi Ong Phat
	await Game.talk(D.father_intro())
	if not is_inside_tree():
		return

	# 2) Cha nam tay Hanh & dua So Do
	await Game.talk(D.father_deed())
	if not is_inside_tree():
		return
	await Game.paper("Giấy chứng nhận quyền sử dụng đất (Sổ đỏ)", [
		"res://Assets/Textures/doc_deed_cover.png",
		"res://Assets/Textures/doc_deed_page.png",
	], [
		"Cuốn sổ đỏ bìa sờn cũ mang tên Trần Văn Phát — căn nhà gỗ ba gian dưới quê.",
		"Tờ phụ lục chuyển nhượng sang tên con gái: Trần Thị Hạnh.",
	])
	if not is_inside_tree():
		return

	# 3) Hanh hoi ve chan cua cha (chi tiet mo rong day bi an)
	await Game.talk(D.father_leg())
	if not is_inside_tree():
		return

	# 4) Cha bao ky ten -> Nguoi choi TU TAY KY TEN (ngoi but ri muc do 0.5 giay!)
	await Game.talk(D.father_sign_prompt())
	if not is_inside_tree():
		return
	await _open_sign_deed_modal()
	if not is_inside_tree():
		return
	await Game.talk([
		D.think("Khoan đã... Vừa rồi ngòi bút vừa rỉ ra mực đỏ phải không?!"),
		D.narr("Hạnh chớp mắt nhìn lại trang giấy. Chữ ký của cô vẫn chỉ là nét mực xanh thẫm bình thường, không một vệt đỏ nào."),
		D.think("Chắc tại đêm qua thiếu ngủ nên mình lại hoa mắt rồi..."),
	])
	if not is_inside_tree():
		return

	# 5) Hanh khoc vi tuong cha da thay doi (hieu ung nhoe nuoc mat nhe)
	if _tear_overlay != null:
		var tw_t := create_tween()
		tw_t.tween_property(_tear_overlay, "color:a", 0.14, 1.6)
	if father_hand != null:
		var tw_rel := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		tw_rel.tween_property(father_hand, "rotation:y", 0.0, 1.2)
	await Game.talk(D.father_after_sign())
	if not is_inside_tree():
		return

	# 6) DOAN KET MO RONG: Hanh nghi viec tren thanh pho, don ve que o voi me
	Game.busy = true
	Game.set_objectives([])
	Audio.stop_loop("birds", 2.0)
	Audio.stop_loop("wind", 2.0)
	await Game.fade_out(2.0)
	if not is_inside_tree():
		return
	if _tear_overlay != null:
		_tear_overlay.color.a = 0.0
	await Game.wait(0.8)

	await Game.title_card("3 NGÀY SAU", "THÀNH PHỐ  ·  ĐƠN XIN NGHỈ VIỆC", 3.4, true)
	if not is_inside_tree():
		return
	await Game.talk([
		D.narr("Ba ngày sau, Hạnh quay lại thành phố. Cô đặt lá đơn xin nghỉ việc lên bàn trưởng phòng, thu gọn mấy thùng giấy đồ đạc cũ trong căn phòng trọ chật hẹp và trả lại chìa khóa cho chủ nhà."),
		D.think("Không còn những đêm mưa nằm nghe tiếng quạt máy kẽo kẹt và tờ hóa đơn tiền nhà dán trên tường nữa.\nMình thực sự có một mái nhà để trở về rồi."),
	])
	if not is_inside_tree():
		return
	await Game.wait(0.7)

	await Game.title_card("1 TUẦN SAU", "TRỞ VỀ NGÔI NHÀ GỖ", 3.6, true)
	if not is_inside_tree():
		return
	await Game.talk([
		D.narr("Một tuần sau, Hạnh chính thức dọn về quê sống cùng mẹ trong ngôi nhà gỗ ba gian."),
		D.think("Tôi đã tin rằng chuỗi ngày cũ đã khép lại, rằng cha thực sự đã thay đổi."),
		D.think("Nhưng lúc đó... tôi không hề biết, cánh cửa phòng ba mẹ và căn phòng khóa chốt cuối hành lang vẫn còn giấu điều gì phía sau nét chữ ký hôm ấy."),
	])
	if not is_inside_tree():
		return
	await Game.wait(1.0)
	finished.emit("end")


# ---------------------------------------------------------------- ky ten tuong tac (tu chu trong hospital.gd)
signal _sign_finished
var _sign_layer: CanvasLayer
var _sign_canvas: Control
var _sign_btn_ok: Button
var _sign_strokes: Array = []
var _sign_drawing: bool = false
var _sign_len: float = 0.0
var _sign_pen_pos: Vector2 = Vector2(360, 460)
var _sign_red_triggered: bool = false
var _sign_red_timer: float = 0.0
var _sign_red_pos: Vector2 = Vector2.ZERO
const _SIGN_BOX := Rect2(225, 415, 330, 125)


func _open_sign_deed_modal() -> void:
	var prev_mode := Game.player.mode if Game.player != null else "locked"
	if Game.player != null:
		Game.player.set_mode("locked")
	Game.busy = true
	Game.set_mouse_captured(false)

	_sign_strokes.clear()
	_sign_drawing = false
	_sign_len = 0.0
	_sign_red_triggered = false
	_sign_red_timer = 0.0
	_sign_pen_pos = _SIGN_BOX.get_center()

	_sign_layer = CanvasLayer.new()
	_sign_layer.layer = 15
	add_child(_sign_layer)

	var root_c := Control.new()
	UiKit.full_rect(root_c)
	root_c.mouse_filter = Control.MOUSE_FILTER_STOP
	_sign_layer.add_child(root_c)

	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.90)
	UiKit.full_rect(dim)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root_c.add_child(dim)

	var cc := CenterContainer.new()
	UiKit.full_rect(cc)
	cc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root_c.add_child(cc)

	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 12)
	cc.add_child(vb)

	vb.add_child(UiKit.label("Giấy chuyển nhượng quyền sử dụng nhà đất", "Rasa-SemiBold.ttf", 32, UiKit.COL_GOLD, HORIZONTAL_ALIGNMENT_CENTER))

	var holder := Control.new()
	holder.custom_minimum_size = Vector2(640, 600)
	holder.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	vb.add_child(holder)

	var img := TextureRect.new()
	UiKit.full_rect(img)
	img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	img.texture = load("res://Assets/Textures/doc_sign_paper.png")
	img.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.add_child(img)

	_sign_canvas = Control.new()
	UiKit.full_rect(_sign_canvas)
	_sign_canvas.mouse_filter = Control.MOUSE_FILTER_STOP
	_sign_canvas.draw.connect(_draw_sign_canvas)
	_sign_canvas.gui_input.connect(_on_sign_canvas_input)
	holder.add_child(_sign_canvas)

	var btns := HBoxContainer.new()
	btns.alignment = BoxContainer.ALIGNMENT_CENTER
	btns.add_theme_constant_override("separation", 18)
	vb.add_child(btns)

	var btn_clear := UiKit.button("Ký lại", 19, 150)
	btn_clear.focus_mode = Control.FOCUS_NONE
	btn_clear.pressed.connect(func() -> void:
		_sign_strokes.clear()
		_sign_len = 0.0
		_sign_btn_ok.disabled = true
		_sign_canvas.queue_redraw()
		Audio.play("click", -14.0, 0.9)
	)
	btns.add_child(btn_clear)

	_sign_btn_ok = UiKit.button("Hoàn tất ký tên", 20, 240)
	_sign_btn_ok.focus_mode = Control.FOCUS_NONE
	_sign_btn_ok.disabled = true
	_sign_btn_ok.pressed.connect(func() -> void:
		if _sign_len >= 110.0:
			Audio.play("click", -10.0, 1.05)
			_sign_finished.emit()
	)
	btns.add_child(_sign_btn_ok)

	vb.add_child(UiKit.label("Giữ chuột trái và kéo trong khung ký tên bên dưới để tự tay ký tên mình.", "Lato-Regular.ttf", 19, UiKit.COL_TEXT, HORIZONTAL_ALIGNMENT_CENTER))
	_sign_canvas.queue_redraw()

	await _sign_finished
	if _sign_layer != null and is_instance_valid(_sign_layer):
		_sign_layer.queue_free()
		_sign_layer = null
	_sign_canvas = null
	Game.busy = false
	if Game.player != null:
		Game.player.set_mode(prev_mode)


func _on_sign_canvas_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		var mb := event as InputEventMouseButton
		_sign_pen_pos = mb.position
		if mb.pressed and _SIGN_BOX.grow(28.0).has_point(mb.position):
			_sign_drawing = true
			_sign_strokes.append([mb.position])
			_sign_canvas.queue_redraw()
		elif not mb.pressed:
			_sign_drawing = false
			_sign_canvas.queue_redraw()
	elif event is InputEventMouseMotion:
		var mm := event as InputEventMouseMotion
		_sign_pen_pos = mm.position
		if _sign_drawing and not _sign_strokes.is_empty():
			var pt := Vector2(
				clampf(mm.position.x, _SIGN_BOX.position.x - 16.0, _SIGN_BOX.end.x + 16.0),
				clampf(mm.position.y, _SIGN_BOX.position.y - 16.0, _SIGN_BOX.end.y + 16.0)
			)
			var cur: Array = _sign_strokes[_sign_strokes.size() - 1]
			var last_pt: Vector2 = cur[cur.size() - 1]
			var seg_len := last_pt.distance_to(pt)
			if seg_len >= 2.5:
				cur.append(pt)
				_sign_len += seg_len
				# Ngoi but bat ngo ri muc do trong dung 0.5 giay!
				if not _sign_red_triggered and _sign_len >= 90.0:
					_sign_red_triggered = true
					_sign_red_timer = 0.50
					_sign_red_pos = pt
					Audio.play("heartbeat", -5.0, 0.85)
				if _sign_len >= 110.0 and _sign_btn_ok != null and _sign_btn_ok.disabled:
					_sign_btn_ok.disabled = false
				_sign_canvas.queue_redraw()
		else:
			_sign_canvas.queue_redraw()


func _draw_sign_canvas() -> void:
	if _sign_canvas == null:
		return
	var red_ratio := clampf(_sign_red_timer / 0.50, 0.0, 1.0)
	var border_col := Color(0.76, 0.14, 0.12, 0.85) if red_ratio > 0.0 else Color(0.72, 0.58, 0.34, 0.58)
	_sign_canvas.draw_rect(_SIGN_BOX, Color(0.98, 0.96, 0.90, 0.10), true)
	_sign_canvas.draw_rect(_SIGN_BOX, border_col, false, 2.0)

	var base_ink := Color(0.08, 0.15, 0.36, 0.95)
	var red_ink := Color(0.76, 0.03, 0.04, 0.98)
	var ink_col := base_ink.lerp(red_ink, red_ratio)
	for st in _sign_strokes:
		if st.size() >= 2:
			for i in range(st.size() - 1):
				_sign_canvas.draw_line(st[i], st[i + 1], ink_col, 3.2, true)
		elif st.size() == 1:
			_sign_canvas.draw_circle(st[0], 1.8, ink_col)

	if red_ratio > 0.0:
		var r_drop := 5.0 + (1.0 - red_ratio) * 14.0
		_sign_canvas.draw_circle(_sign_red_pos, r_drop, Color(0.72, 0.02, 0.03, 0.42 * red_ratio))
		_sign_canvas.draw_circle(_sign_red_pos, r_drop * 0.48, Color(0.84, 0.04, 0.04, 0.85 * red_ratio))

	if _SIGN_BOX.grow(50.0).has_point(_sign_pen_pos):
		var p0 := _sign_pen_pos
		var p_body := p0 + Vector2(36.0, -48.0)
		var nib_col := red_ink if red_ratio > 0.0 else Color(0.75, 0.78, 0.82, 0.95)
		_sign_canvas.draw_line(p0, p0 + Vector2(9.0, -12.0), nib_col, 3.5, true)
		_sign_canvas.draw_line(p0 + Vector2(8.0, -11.0), p_body, Color(0.10, 0.16, 0.34, 0.95), 7.5, true)
		_sign_canvas.draw_circle(p0, 2.4, ink_col)
