extends Control
class_name Hud
## HUD: vien dien anh (letterbox khi ngoi xe), tam ngam, nhan tuong tac, nhiem vu, thong bao nhanh, goi y.

const LETTERBOX_H := 30.0

var top_bar: ColorRect
var bot_bar: ColorRect
var prompt_panel: PanelContainer
var prompt_label: Label
var obj_panel: PanelContainer
var obj_box: VBoxContainer
var toast_label: Label
var hint_label: Label
var _prompt_shown: String = ""
var _focus_active: bool = false
var _look_cine: bool = false
var _bar_amt: float = 0.0
var _toast_tween: Tween
var _hint_t: float = 0.0
var _hint_visible: bool = false
var _enabled: bool = true


func _ready() -> void:
	UiKit.full_rect(self)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_process(true)

	# 2 dai letterbox dien anh muot ma khi ngoi sau xe om ("look" mode)
	top_bar = ColorRect.new()
	top_bar.color = Color(0.0, 0.0, 0.0, 0.88)
	top_bar.anchor_left = 0.0
	top_bar.anchor_right = 1.0
	top_bar.offset_top = 0
	top_bar.offset_bottom = 0
	top_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(top_bar)

	bot_bar = ColorRect.new()
	bot_bar.color = Color(0.0, 0.0, 0.0, 0.88)
	bot_bar.anchor_left = 0.0
	bot_bar.anchor_right = 1.0
	bot_bar.anchor_top = 1.0
	bot_bar.anchor_bottom = 1.0
	bot_bar.offset_top = 0
	bot_bar.offset_bottom = 0
	bot_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bot_bar)

	# dong nhac tuong tac dang vien nang (pill) duoi tam ngam
	var cc_p := CenterContainer.new()
	cc_p.anchor_left = 0.0
	cc_p.anchor_right = 1.0
	cc_p.anchor_top = 0.5
	cc_p.anchor_bottom = 0.5
	cc_p.offset_top = 34
	cc_p.offset_bottom = 82
	cc_p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(cc_p)

	prompt_panel = PanelContainer.new()
	var pst := StyleBoxFlat.new()
	pst.bg_color = Color(0.015, 0.02, 0.03, 0.80)
	pst.border_color = Color(0.86, 0.74, 0.48, 0.55)
	pst.set_border_width_all(1)
	pst.set_corner_radius_all(18)
	pst.content_margin_left = 18
	pst.content_margin_right = 18
	pst.content_margin_top = 6
	pst.content_margin_bottom = 6
	pst.shadow_color = Color(0, 0, 0, 0.45)
	pst.shadow_size = 10
	prompt_panel.add_theme_stylebox_override("panel", pst)
	prompt_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	prompt_panel.visible = false
	cc_p.add_child(prompt_panel)

	prompt_label = UiKit.label("", "Lato-Medium.ttf", 20, UiKit.COL_TEXT, HORIZONTAL_ALIGNMENT_CENTER)
	prompt_panel.add_child(prompt_label)

	# nhiem vu (goc tren trai, co viền vang ben trai & do bong)
	obj_panel = PanelContainer.new()
	var ost := StyleBoxFlat.new()
	ost.bg_color = Color(0.016, 0.02, 0.03, 0.82)
	ost.border_color = Color(0.86, 0.72, 0.44, 0.72)
	ost.set_border_width_all(1)
	ost.border_width_left = 3
	ost.set_corner_radius_all(7)
	ost.content_margin_left = 16
	ost.content_margin_right = 18
	ost.content_margin_top = 12
	ost.content_margin_bottom = 12
	ost.shadow_color = Color(0, 0, 0, 0.45)
	ost.shadow_size = 14
	obj_panel.add_theme_stylebox_override("panel", ost)
	obj_panel.position = Vector2(26, 26)
	obj_panel.custom_minimum_size = Vector2(308, 0)
	obj_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(obj_panel)
	obj_box = VBoxContainer.new()
	obj_box.add_theme_constant_override("separation", 6)
	obj_panel.add_child(obj_box)
	obj_panel.visible = false

	# thong bao nhanh (tren cung)
	toast_label = UiKit.label("", "Lato-Medium.ttf", 21, UiKit.COL_GOLD, HORIZONTAL_ALIGNMENT_CENTER)
	toast_label.anchor_left = 0.0
	toast_label.anchor_right = 1.0
	toast_label.offset_top = 40
	toast_label.offset_bottom = 76
	toast_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.88))
	toast_label.add_theme_constant_override("outline_size", 6)
	toast_label.modulate.a = 0.0
	add_child(toast_label)

	# goi y dieu khien (goc duoi trai)
	hint_label = UiKit.label("WASD di chuyển  ·  Chuột nhìn  ·  E tương tác  ·  Esc tạm dừng", "Lato-Regular.ttf", 15, Color(0.85, 0.82, 0.76, 0.72))
	hint_label.anchor_top = 1.0
	hint_label.anchor_bottom = 1.0
	hint_label.offset_left = 28
	hint_label.offset_top = -44
	hint_label.offset_bottom = -20
	hint_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
	hint_label.add_theme_constant_override("outline_size", 4)
	hint_label.modulate.a = 0.0
	add_child(hint_label)


func set_enabled(v: bool) -> void:
	_enabled = v
	if not v:
		visible = false


func show_hint(seconds: float = 14.0, custom_text: String = "") -> void:
	if custom_text != "":
		hint_label.text = custom_text
	else:
		hint_label.text = "WASD di chuyển  ·  Chuột nhìn  ·  E tương tác  ·  Esc tạm dừng"
	_hint_t = seconds
	_hint_visible = true


func set_objectives(list: Array) -> void:
	for c in obj_box.get_children():
		c.queue_free()
	if list.is_empty():
		obj_panel.visible = false
		return
	obj_panel.visible = true
	var head := UiKit.label("NHIỆM VỤ", "Lato-Bold.ttf", 13, UiKit.COL_GOLD)
	head.add_theme_constant_override("line_spacing", 2)
	obj_box.add_child(head)
	for o in list:
		var done: bool = o.done
		var col: Color = Color(0.55, 0.76, 0.60) if done else UiKit.COL_TEXT
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		var mark := UiKit.label("✓" if done else "•", "DejaVuSerif.ttf", 18, col)
		mark.custom_minimum_size.x = 18
		row.add_child(mark)
		var l := UiKit.label(o.text, "Lato-Regular.ttf", 17, col)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = 256
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(l)
		obj_box.add_child(row)


func toast(text: String, dur: float = 2.6) -> void:
	toast_label.text = text
	if _toast_tween != null and _toast_tween.is_valid():
		_toast_tween.kill()
	_toast_tween = create_tween()
	_toast_tween.tween_property(toast_label, "modulate:a", 1.0, 0.25)
	_toast_tween.tween_interval(dur)
	_toast_tween.tween_property(toast_label, "modulate:a", 0.0, 0.6)


func _process(delta: float) -> void:
	var p_mode: String = Game.player.mode if Game.player != null else ""
	var want_cine: bool = (p_mode == "look" or (p_mode == "dialogue" and Game.current_scene_id == "road" and Game.player != null and Game.player.base_rotation_y != 0.0))
	if want_cine != _look_cine:
		_look_cine = want_cine
		queue_redraw()
	var target_bar: float = 1.0 if want_cine else 0.0
	if not is_equal_approx(_bar_amt, target_bar):
		_bar_amt = move_toward(_bar_amt, target_bar, delta * 2.8)
		var bh := roundf(LETTERBOX_H * _bar_amt)
		top_bar.offset_bottom = bh
		bot_bar.offset_top = -bh
		hint_label.offset_top = -44 - bh
		hint_label.offset_bottom = -20 - bh
		queue_redraw()

	# lay prompt tu player
	var want: String = ""
	if Game.player != null and not Game.busy and p_mode == "walk":
		want = Game.player.focus_prompt
	if want != _prompt_shown:
		_prompt_shown = want
		prompt_label.text = ("[E]   " + want) if want != "" else ""
		prompt_panel.visible = want != ""
	var focused: bool = want != "" and not Game.ui.modal_open()
	if focused != _focus_active:
		_focus_active = focused
		queue_redraw()

	if _hint_visible:
		_hint_t -= delta
		if _hint_t <= 0.0:
			_hint_visible = false
		hint_label.modulate.a = clampf(_hint_t / 1.5, 0.0, 1.0) * 0.9

	visible = _enabled and not Game.ui.modal_open()


func _draw() -> void:
	if Game.busy or Game.ui.modal_open():
		return
	# Khong ve cham tam ngam khi dang ngoi sau xe om ("look" mode) de khung hinh sach dep
	if Game.player == null or Game.player.mode != "walk":
		return
	var c := get_viewport_rect().size * 0.5
	var col := Color(1.0, 0.94, 0.80, 0.90) if _focus_active else Color(1, 1, 1, 0.45)
	draw_circle(c, 3.2 if _focus_active else 2.2, Color(0, 0, 0, 0.45))
	draw_circle(c, 1.9 if _focus_active else 1.3, col)
	if _focus_active:
		draw_arc(c, 11.5, 0.0, TAU, 40, Color(0.92, 0.80, 0.54, 0.80), 1.6, true)
