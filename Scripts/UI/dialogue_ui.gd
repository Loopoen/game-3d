extends Control
class_name DialogueUI
signal cue(cue_name: String)
## Hop thoai (speaker + chu go may), doc thoai / dan chuyen (chu giua man hinh), loi dan chuyen.

var panel: PanelContainer
var name_label: Label
var text_label: Label
var hint_label: Label
var narration_label: Label

var active: bool = false
var _waiting: bool = false
var _advance_pressed: bool = false
var _skip_typing: bool = false


func _ready() -> void:
	UiKit.full_rect(self)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_process_input(false)

	# ---- hop thoai duoi man hinh
	panel = UiKit.panel(UiKit.COL_PANEL, UiKit.COL_BORDER, 1, 8, 30, 20)
	panel.anchor_left = 0.5
	panel.anchor_right = 0.5
	panel.anchor_top = 1.0
	panel.anchor_bottom = 1.0
	panel.offset_left = -450
	panel.offset_right = 450
	panel.offset_top = -196
	panel.offset_bottom = -34
	panel.visible = false
	add_child(panel)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 8)
	panel.add_child(vb)
	var row := HBoxContainer.new()
	vb.add_child(row)
	name_label = UiKit.label("", "Lato-Bold.ttf", 22, UiKit.COL_GOLD)
	name_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(name_label)
	hint_label = UiKit.label("E  ›", "Lato-Regular.ttf", 16, UiKit.COL_FAINT, HORIZONTAL_ALIGNMENT_RIGHT)
	row.add_child(hint_label)
	text_label = UiKit.label("", "Lato-Regular.ttf", 27, UiKit.COL_TEXT)
	text_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	text_label.custom_minimum_size = Vector2(880, 78)
	text_label.add_theme_constant_override("line_spacing", 6)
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
			name_label.text = who + "   (điện thoại)"
		var scol: Color = UiKit.SPEAKER_COLORS.get(who, UiKit.COL_GOLD)
		name_label.add_theme_color_override("font_color", scol)
		if type == "thought":
			text_label.add_theme_font_override("font", UiKit.font("Lato-Italic.ttf"))
			text_label.add_theme_color_override("font_color", Color(0.86, 0.87, 0.9))
			name_label.text = "Hạnh  ·  nghĩ thầm"
			name_label.add_theme_color_override("font_color", UiKit.SPEAKER_COLORS["Hạnh"])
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
