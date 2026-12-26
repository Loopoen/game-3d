extends Control
class_name DialogueUI
signal cue(cue_name: String)
## Hop thoai dien anh (kinh mo toi, thanh nhan mau nguoi noi, hieu ung mo muot), doc thoai / dan chuyen.

var panel: PanelContainer
var speaker_bar: ColorRect
var name_label: Label
var text_label: Label
var hint_label: Label
var narration_label: Label

var active: bool = false
var _waiting: bool = false
var _advance_pressed: bool = false
var _skip_typing: bool = false
var _pulse_t: float = 0.0


func _ready() -> void:
	UiKit.full_rect(self)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_process_input(false)
	set_process(true)

	# ---- hop thoai duoi man hinh (gon, ban trong suot dien anh, co bong do mem)
	panel = PanelContainer.new()
	var st := StyleBoxFlat.new()
	st.bg_color = Color(0.014, 0.018, 0.028, 0.80)
	st.border_color = Color(0.76, 0.66, 0.48, 0.30)
	st.set_border_width_all(1)
	st.border_width_top = 2
	st.set_corner_radius_all(10)
	st.content_margin_left = 26
	st.content_margin_right = 26
	st.content_margin_top = 16
	st.content_margin_bottom = 16
	st.shadow_color = Color(0.0, 0.0, 0.0, 0.52)
	st.shadow_size = 18
	st.shadow_offset = Vector2(0, 6)
	panel.add_theme_stylebox_override("panel", st)
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.anchor_left = 0.5
	panel.anchor_right = 0.5
	panel.anchor_top = 1.0
	panel.anchor_bottom = 1.0
	panel.offset_left = -430
	panel.offset_right = 430
	panel.offset_top = -178
	panel.offset_bottom = -26
	panel.visible = false
	add_child(panel)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 8)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_child(vb)

	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(row)

	speaker_bar = ColorRect.new()
	speaker_bar.color = UiKit.COL_GOLD
	speaker_bar.custom_minimum_size = Vector2(3, 20)
	speaker_bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	speaker_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(speaker_bar)

	name_label = UiKit.label("", "Lato-Bold.ttf", 21, UiKit.COL_GOLD)
	name_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(name_label)

	hint_label = UiKit.label("[E]  Tiếp ›", "Lato-Medium.ttf", 15, Color(0.84, 0.78, 0.64, 0.78), HORIZONTAL_ALIGNMENT_RIGHT)
	row.add_child(hint_label)

	var div := ColorRect.new()
	div.color = Color(0.76, 0.68, 0.52, 0.14)
	div.custom_minimum_size = Vector2(0, 1)
	div.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(div)

	text_label = UiKit.label("", "Lato-Regular.ttf", 25, UiKit.COL_TEXT)
	text_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	text_label.custom_minimum_size = Vector2(800, 68)
	text_label.add_theme_constant_override("line_spacing", 5)
	text_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.65))
	text_label.add_theme_constant_override("outline_size", 3)
	vb.add_child(text_label)

	# ---- loi dan chuyen / doc thoai (giua man hinh)
	narration_label = Label.new()
	narration_label.add_theme_font_override("font", UiKit.font("Yrsa-Medium.ttf"))
	narration_label.add_theme_font_size_override("font_size", 34)
	narration_label.add_theme_color_override("font_color", Color(0.94, 0.91, 0.84))
	narration_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	narration_label.add_theme_constant_override("outline_size", 8)
	narration_label.add_theme_constant_override("line_spacing", 8)
	narration_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	narration_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	narration_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	narration_label.anchor_left = 0.0
	narration_label.anchor_right = 1.0
	narration_label.anchor_top = 0.5
	narration_label.anchor_bottom = 0.5
	narration_label.offset_left = 200
	narration_label.offset_right = -200
	narration_label.offset_top = -130
	narration_label.offset_bottom = 70
	narration_label.visible = false
	add_child(narration_label)


func _process(delta: float) -> void:
	if _waiting and hint_label != null and hint_label.visible:
		_pulse_t += delta * 3.6
		hint_label.modulate.a = 0.52 + 0.44 * (0.5 + 0.5 * sin(_pulse_t))


func _input(event: InputEvent) -> void:
	if not active:
		return
	var pressed := false
	if event.is_action_pressed("advance"):
		pressed = true
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		pressed = true
	if pressed:
		if _waiting:
			_advance_pressed = true
		else:
			_skip_typing = true
		get_viewport().set_input_as_handled()


func _typewrite(label: Label, text: String, cps: float) -> void:
	_skip_typing = false
	var n: int = text.length()
	label.visible_characters = 0
	var acc: float = 0.0
	while label.visible_characters < n and not _skip_typing:
		acc += get_process_delta_time() * cps
		var add: int = int(acc)
		if add > 0:
			acc -= float(add)
			label.visible_characters = mini(n, label.visible_characters + add)
		await get_tree().process_frame
	label.visible_characters = -1


func _wait_for_advance(auto: float = 0.0, min_wait: float = 0.0) -> void:
	_waiting = true
	_advance_pressed = false
	_pulse_t = 0.0
	var t: float = 0.0
	while true:
		await get_tree().process_frame
		t += get_process_delta_time()
		if auto > 0.0 and t >= auto and t >= min_wait:
			break
		if _advance_pressed and t >= min_wait:
			break
	_waiting = false
	_advance_pressed = false


func play(lines: Array) -> void:
	active = true
	set_process_input(true)
	panel.visible = true
	panel.modulate.a = 0.0
	var tw_in := create_tween()
	tw_in.tween_property(panel, "modulate:a", 1.0, 0.16)
	narration_label.visible = false
	for ln in lines:
		if not is_inside_tree():
			break
		var type: String = String(ln.get("type", "speech"))
		var who: String = String(ln.get("who", ""))
		var text: String = String(ln.get("text", ""))
		if type == "cue":
			cue.emit(String(ln.get("name", "")))
			continue
		if type == "narration":
			panel.visible = false
			narration_label.visible = true
			narration_label.add_theme_font_size_override("font_size", 34)
			narration_label.text = text
			await _typewrite(narration_label, text, 34.0)
			await _wait_for_advance(ln.get("auto", 0.0), 0.25)
			narration_label.visible = false
			panel.visible = true
			continue
		# hoi thoai co nguoi noi
		panel.visible = true
		name_label.text = who
		if type == "phone":
			name_label.text = who + "   ·   điện thoại"
		var scol: Color = UiKit.SPEAKER_COLORS.get(who, UiKit.COL_GOLD)
		name_label.add_theme_color_override("font_color", scol)
		speaker_bar.color = scol
		if type == "thought":
			text_label.add_theme_font_override("font", UiKit.font("Lato-Italic.ttf"))
			text_label.add_theme_color_override("font_color", Color(0.86, 0.88, 0.92))
			name_label.text = "Hạnh   ·   nghĩ thầm"
			var hcol: Color = UiKit.SPEAKER_COLORS["Hạnh"]
			name_label.add_theme_color_override("font_color", hcol)
			speaker_bar.color = hcol
		else:
			text_label.add_theme_font_override("font", UiKit.font("Lato-Regular.ttf"))
			text_label.add_theme_color_override("font_color", UiKit.COL_TEXT)
		text_label.text = text
		hint_label.visible = false
		await _typewrite(text_label, text, 46.0)
		hint_label.visible = true
		await _wait_for_advance(ln.get("auto", 0.0), 0.0)
		hint_label.visible = false
	panel.visible = false
	narration_label.visible = false
	active = false
	set_process_input(false)


func narrate(text: String, dur: float = 5.0, wait_input: bool = true) -> void:
	active = true
	set_process_input(true)
	panel.visible = false
	narration_label.visible = true
	narration_label.add_theme_font_size_override("font_size", 34)
	narration_label.text = text
	await _typewrite(narration_label, text, 32.0)
	if wait_input:
		await _wait_for_advance(dur, 0.35)
	else:
		await _wait_for_advance(dur, 0.0)
	narration_label.visible = false
	active = false
	set_process_input(false)
