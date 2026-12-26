extends CanvasLayer
class_name UIRoot
## Goc UI: HUD, hoi thoai, lop mo man hinh, the tieu de, giay to, dien thoai, menu, tam dung, ket chuong.

var hud: Hud
var dialogue: DialogueUI
var paper: PaperUI
var phone: PhoneUI
var fade: ColorRect
var title_layer: Control
var card_backdrop: ColorRect
var title_time: Label
var title_place: Label
var menu_layer: Control
var menu_box: VBoxContainer
var pause_layer: Control
var end_layer: Control
var _hud_enabled: bool = false


func _ready() -> void:
	layer = 10
	process_mode = Node.PROCESS_MODE_ALWAYS

	hud = Hud.new()
	hud.name = "Hud"
	add_child(hud)

	dialogue = DialogueUI.new()
	dialogue.name = "Dialogue"
	add_child(dialogue)

	fade = ColorRect.new()
	fade.color = Color(0, 0, 0, 1)
	fade.modulate.a = 1.0
	fade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(fade)

	# ---- the tieu de (thoi gian / dia diem)
	title_layer = Control.new()
	title_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	title_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	title_layer.visible = false
	add_child(title_layer)
	card_backdrop = ColorRect.new()
	card_backdrop.color = Color(0, 0, 0, 1)
	card_backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	card_backdrop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	title_layer.add_child(card_backdrop)
	var tc := CenterContainer.new()
	tc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	tc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	title_layer.add_child(tc)
	var tv := VBoxContainer.new()
	tv.alignment = BoxContainer.ALIGNMENT_CENTER
	tv.add_theme_constant_override("separation", 10)
	tv.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tc.add_child(tv)
	title_time = UiKit.label("", "Rasa-SemiBold.ttf", 78, Color(0.93, 0.89, 0.8), HORIZONTAL_ALIGNMENT_CENTER)
	title_time.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	title_time.add_theme_constant_override("outline_size", 10)
	tv.add_child(title_time)
	var line := ColorRect.new()
	line.color = Color(0.78, 0.3, 0.24, 0.9)
	line.custom_minimum_size = Vector2(240, 2)
	line.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tv.add_child(line)
	title_place = UiKit.label("", "Lato-Regular.ttf", 30, Color(0.86, 0.83, 0.76), HORIZONTAL_ALIGNMENT_CENTER)
	title_place.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	title_place.add_theme_constant_override("outline_size", 8)
	tv.add_child(title_place)

	paper = PaperUI.new()
	paper.name = "Paper"
	add_child(paper)

	phone = PhoneUI.new()
	phone.name = "Phone"
	add_child(phone)

	# ---- menu chinh / tam dung / ket chuong (dung sau truong)
	menu_layer = _make_overlay("Menu")
	add_child(menu_layer)
	pause_layer = _make_overlay("Pause")
	pause_layer.visible = false
	add_child(pause_layer)
	end_layer = _make_overlay("End")
	end_layer.visible = false
	add_child(end_layer)


func _make_overlay(oname: String) -> Control:
	var c := Control.new()
	c.name = oname
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	c.mouse_filter = Control.MOUSE_FILTER_STOP
	c.visible = false
	var bg := ColorRect.new()
	bg.color = Color(0.012, 0.012, 0.016, 1.0)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(bg)
	return c


func _center_vbox(parent: Control) -> VBoxContainer:
	var cc := CenterContainer.new()
	cc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	cc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(cc)
	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 14)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cc.add_child(vb)
	return vb


func _spacer(parent: Control, h: float) -> void:
	var s := Control.new()
	s.custom_minimum_size = Vector2(0, h)
	s.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(s)


func modal_open() -> bool:
	return paper.visible or phone.visible or menu_layer.visible or pause_layer.visible or end_layer.visible


func set_hud_enabled(v: bool) -> void:
	_hud_enabled = v
	hud.set_enabled(v)


func toast(text: String, dur: float = 2.6) -> void:
	hud.toast(text, dur)


func fade_to(target: float, dur: float) -> void:
	if dur <= 0.0:
		fade.modulate.a = target
		return
	var tw := create_tween()
	tw.tween_property(fade, "modulate:a", target, dur)
	await tw.finished


func set_fade(alpha: float) -> void:
	fade.modulate.a = alpha


func show_card(time_text: String, place_text: String, dur: float, on_black: bool) -> void:
	title_time.text = time_text
	title_place.text = place_text
	card_backdrop.visible = on_black
	title_layer.visible = true
	title_layer.modulate.a = 0.0
	var tw := create_tween()
	tw.tween_property(title_layer, "modulate:a", 1.0, 0.6)
	await tw.finished
	var t := 0.0
	while t < dur:
		await get_tree().process_frame
		t += get_process_delta_time()
		if t > 1.0 and Input.is_action_just_pressed("advance"):
			break
	tw = create_tween()
	tw.tween_property(title_layer, "modulate:a", 0.0, 0.6)
	await tw.finished
	title_layer.visible = false


# ---------------------------------------------------------------- menu chinh
func show_main_menu(has_save: bool, on_new: Callable, on_continue: Callable, on_quit: Callable) -> void:
	for c in menu_layer.get_children():
		if c.name != "bg":
			c.queue_free()
	var vb := _center_vbox(menu_layer)
	var t := UiKit.label("CĂN NHÀ CHO CON GÁI", "Rasa-SemiBold.ttf", 84, Color(0.93, 0.89, 0.81), HORIZONTAL_ALIGNMENT_CENTER)
	vb.add_child(t)
	var line := ColorRect.new()
	line.color = Color(0.78, 0.3, 0.24)
	line.custom_minimum_size = Vector2(260, 2)
	line.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	vb.add_child(line)
	vb.add_child(UiKit.label("CHƯƠNG 1   –   BA LẦN", "Lato-Regular.ttf", 30, Color(0.82, 0.48, 0.4), HORIZONTAL_ALIGNMENT_CENTER))
	_spacer(vb, 22)
	vb.add_child(UiKit.label("Kinh dị tâm linh Việt Nam  ·  Góc nhìn thứ nhất", "Lato-Italic.ttf", 19, UiKit.COL_FAINT, HORIZONTAL_ALIGNMENT_CENTER))
	_spacer(vb, 44)
	var b1: Button = UiKit.button("Bắt đầu", 28, 300)
	b1.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	b1.pressed.connect(on_new)
	vb.add_child(b1)
	if has_save:
		var b2: Button = UiKit.button("Chơi tiếp", 28, 300)
		b2.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		b2.pressed.connect(on_continue)
		vb.add_child(b2)
	var b3: Button = UiKit.button("Thoát", 28, 300)
	b3.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	b3.pressed.connect(on_quit)
	vb.add_child(b3)
	_spacer(menu_layer, 0)
	var hint := UiKit.label("WASD di chuyển  ·  Chuột nhìn  ·  E tương tác  ·  Q lật trang  ·  Esc tạm dừng", "Lato-Regular.ttf", 16, UiKit.COL_FAINT, HORIZONTAL_ALIGNMENT_CENTER)
	hint.anchor_left = 0.0
	hint.anchor_right = 1.0
	hint.anchor_top = 1.0
	hint.anchor_bottom = 1.0
	hint.offset_top = -46
	hint.offset_bottom = -22
	menu_layer.add_child(hint)
	menu_layer.visible = true
	menu_layer.modulate.a = 0.0
	var tw := create_tween()
	tw.tween_property(menu_layer, "modulate:a", 1.0, 0.8)


func hide_main_menu() -> void:
	menu_layer.visible = false


# ---------------------------------------------------------------- tam dung
func show_pause(on_resume: Callable, on_menu: Callable) -> void:
	for c in pause_layer.get_children():
		if c.name != "bg":
			c.queue_free()
	var vb := _center_vbox(pause_layer)
	vb.add_child(UiKit.label("TẠM DỪNG", "Rasa-SemiBold.ttf", 54, Color(0.93, 0.89, 0.81), HORIZONTAL_ALIGNMENT_CENTER))
	_spacer(vb, 18)
	var b1: Button = UiKit.button("Tiếp tục", 26, 300)
	b1.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	b1.pressed.connect(on_resume)
	vb.add_child(b1)
	var b2: Button = UiKit.button("Chơi lại từ đầu", 26, 300)
	b2.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	b2.pressed.connect(on_menu)
	vb.add_child(b2)
	pause_layer.visible = true


func hide_pause() -> void:
	pause_layer.visible = false


# ---------------------------------------------------------------- ket chuong
func show_end(on_restart: Callable, on_menu: Callable) -> void:
	for c in end_layer.get_children():
		if c.name != "bg":
			c.queue_free()
	var vb := _center_vbox(end_layer)
	vb.add_child(UiKit.label("CĂN NHÀ CHO CON GÁI", "Rasa-SemiBold.ttf", 76, Color(0.93, 0.89, 0.81), HORIZONTAL_ALIGNMENT_CENTER))
	var line := ColorRect.new()
	line.color = Color(0.78, 0.3, 0.24)
	line.custom_minimum_size = Vector2(240, 2)
	line.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	vb.add_child(line)
	vb.add_child(UiKit.label("CHƯƠNG 1  –  BA LẦN", "Lato-Regular.ttf", 32, Color(0.85, 0.66, 0.55), HORIZONTAL_ALIGNMENT_CENTER))
	_spacer(vb, 14)
	vb.add_child(UiKit.label("HẾT CHƯƠNG 1", "Lato-Bold.ttf", 26, Color(0.9, 0.55, 0.45), HORIZONTAL_ALIGNMENT_CENTER))
	_spacer(vb, 40)
	var hb := HBoxContainer.new()
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_theme_constant_override("separation", 20)
	vb.add_child(hb)
	var b1: Button = UiKit.button("Chơi lại", 24, 200)
	b1.pressed.connect(on_restart)
	hb.add_child(b1)
	var b2: Button = UiKit.button("Thoát", 24, 200)
	b2.pressed.connect(on_menu)
	hb.add_child(b2)
	end_layer.visible = true
	end_layer.modulate.a = 0.0
	set_hud_enabled(false)
	var tw := create_tween()
	tw.tween_property(end_layer, "modulate:a", 1.0, 1.2)


func hide_end() -> void:
	end_layer.visible = false
