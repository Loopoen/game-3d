extends Control
class_name Hud
## HUD: tam ngam, dong nhac tuong tac, danh sach nhiem vu, thong bao nhanh, goi y dieu khien.

var prompt_label: Label
var obj_panel: PanelContainer
var obj_box: VBoxContainer
var toast_label: Label
var hint_label: Label
var _prompt_shown: String = ""
var _focus_active: bool = false
var _toast_tween: Tween
var _hint_t: float = 0.0
var _hint_visible: bool = false
var _enabled: bool = true


func _ready() -> void:
	UiKit.full_rect(self)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_process(true)

	# dong nhac tuong tac (duoi tam ngam)
	prompt_label = UiKit.label("", "Lato-Medium.ttf", 22, UiKit.COL_TEXT, HORIZONTAL_ALIGNMENT_CENTER)
	prompt_label.anchor_left = 0.5
	prompt_label.anchor_right = 0.5
	prompt_label.anchor_top = 0.5
	prompt_label.anchor_bottom = 0.5
	prompt_label.offset_left = -360
	prompt_label.offset_right = 360
	prompt_label.offset_top = 42
	prompt_label.offset_bottom = 80
	prompt_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
	prompt_label.add_theme_constant_override("outline_size", 6)
	add_child(prompt_label)

	# nhiem vu (goc tren trai)
	obj_panel = UiKit.panel(UiKit.COL_PANEL, UiKit.COL_BORDER, 1, 4, 16, 12)
	obj_panel.position = Vector2(26, 24)
	obj_panel.custom_minimum_size = Vector2(300, 0)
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
	toast_label.offset_top = 34
	toast_label.offset_bottom = 70
	toast_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
	toast_label.add_theme_constant_override("outline_size", 6)
	toast_label.modulate.a = 0.0
	add_child(toast_label)

	# goi y dieu khien (goc duoi trai)
	hint_label = UiKit.label("WASD di chuyển  ·  Chuột nhìn  ·  E tương tác  ·  Esc tạm dừng", "Lato-Regular.ttf", 15, Color(0.82, 0.8, 0.74, 0.62))
	hint_label.anchor_top = 1.0
	hint_label.anchor_bottom = 1.0
	hint_label.offset_left = 26
	hint_label.offset_top = -40
	hint_label.offset_bottom = -18
	hint_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	hint_label.add_theme_constant_override("outline_size", 4)
	hint_label.modulate.a = 0.0
	add_child(hint_label)


func set_enabled(v: bool) -> void:
	_enabled = v
	if not v:
		visible = false


func show_hint(seconds: float = 14.0) -> void:
	_hint_t = seconds
	_hint_visible = true


func set_objectives(list: Array) -> void:
	for c in obj_box.get_children():
		c.queue_free()
	if list.is_empty():
		obj_panel.visible = false
		return
	obj_panel.visible = true
	var head := UiKit.label("NHIỆM VỤ", "Lato-Bold.ttf", 14, UiKit.COL_GOLD)
	head.add_theme_constant_override("line_spacing", 2)
	obj_box.add_child(head)
	for o in list:
		var done: bool = o.done
		var col: Color = Color(0.55, 0.72, 0.58) if done else UiKit.COL_TEXT
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		var mark := UiKit.label("✓" if done else "•", "DejaVuSerif.ttf", 18, col)
		mark.custom_minimum_size.x = 18
		row.add_child(mark)
		var l := UiKit.label(o.text, "Lato-Regular.ttf", 18, col)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = 250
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
	# lay prompt tu player
	var want: String = ""
	if Game.player != null and not Game.busy and Game.player.mode == "walk":
		want = Game.player.focus_prompt
	if want != _prompt_shown:
		_prompt_shown = want
		prompt_label.text = ("[E]  " + want) if want != "" else ""
	var focused: bool = want != "" and not Game.ui.modal_open()
	if focused != _focus_active:
		_focus_active = focused
		queue_redraw()
	# an goi y dieu khien dan
	if _hint_visible:
		_hint_t -= delta
		if _hint_t <= 0.0:
			_hint_visible = false
		hint_label.modulate.a = clampf(_hint_t / 1.5, 0.0, 1.0) * 0.9
	# hien/ẩn HUD khi co modal
	visible = _enabled and not Game.ui.modal_open()


func _draw() -> void:
	if Game.busy or Game.ui.modal_open():
		return
	var c := get_viewport_rect().size * 0.5
	var col := Color(1, 1, 1, 0.82) if _focus_active else Color(1, 1, 1, 0.5)
	draw_circle(c, 3.2 if _focus_active else 2.2, Color(0, 0, 0, 0.45))
	draw_circle(c, 1.9 if _focus_active else 1.3, col)
	if _focus_active:
		draw_arc(c, 11.0, 0.0, TAU, 40, Color(1, 1, 1, 0.75), 1.6, true)
