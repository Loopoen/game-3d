extends Control
class_name PhoneUI
## Giao dien dien thoai: tin nhan, cuoc goi den, va dien thoai cu cua cha (mat khau 1806 + 4 ung dung).

signal _closed

const CODE := "1806"
const OLD_PHONE := {
	"contacts": [["Mẹ", "0912 345 678"], ["Quý", "0987 654 321"], ["Bác sĩ Hùng", "0903 111 222"], ["Con gái", "0938 000 111"]],
	"messages": [
		["Quý", "18/12", "Anh bảo rồi, đất đó giờ sang tên được rồi đấy."],
		["Con gái", "20/12", "Cha ơi, con gửi tiền về rồi nhé."],
		["Quý", "24/12", "Chị Hai về thì bảo chị ấy ký đi."],
		["Mẹ", "26/12", "Ông nó có khỏe hơn chút nào không?"],
	],
	"notes": "Giấy nhà đã chuẩn bị xong.\nChỉ cần Hạnh ký.",
	"photos": ["res://Assets/Textures/doc_house_photo_1.png", "res://Assets/Textures/doc_house_photo_2.png"],
}

var dim: ColorRect
var frame: PanelContainer
var screen: VBoxContainer
var err_label: Label
var pulse_label: Label
var _boxes: Array = []

var _active: bool = false
var _mode: String = "message"     # message | incoming | old
var _state: String = "lock"       # lock | home | app
var _app: String = ""
var _code: String = ""
var _result: Dictionary = {}
var _pulse_t: float = 0.0


func _ready() -> void:
	UiKit.full_rect(self)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	set_process_input(false)
	set_process(true)

	dim = ColorRect.new()
	dim.color = Color(0, 0, 0, 0.8)
	UiKit.full_rect(dim)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(dim)

	var cc := CenterContainer.new()
	UiKit.full_rect(cc)
	cc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(cc)

	frame = PanelContainer.new()
	frame.add_theme_stylebox_override("panel", UiKit.style(Color(0.045, 0.05, 0.065, 0.98), Color(0.33, 0.35, 0.4), 2, 34, 22, 22))
	frame.mouse_filter = Control.MOUSE_FILTER_STOP
	cc.add_child(frame)

	var inner := PanelContainer.new()
	inner.add_theme_stylebox_override("panel", UiKit.style(Color(0.075, 0.085, 0.11, 1.0), Color(0.2, 0.22, 0.27), 1, 18, 16, 16))
	inner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.add_child(inner)

	screen = VBoxContainer.new()
	screen.add_theme_constant_override("separation", 10)
	screen.custom_minimum_size = Vector2(300, 560)
	screen.mouse_filter = Control.MOUSE_FILTER_IGNORE
	inner.add_child(screen)


func _process(delta: float) -> void:
	if visible and pulse_label != null and is_instance_valid(pulse_label):
		_pulse_t += delta
		pulse_label.modulate.a = 0.55 + 0.45 * sin(_pulse_t * 4.5)


func _clear() -> void:
	for c in screen.get_children():
		c.queue_free()
	_boxes.clear()
	err_label = null
	pulse_label = null


func _status(time_text: String, right_text: String = "Pin 76%") -> void:
	var hb := HBoxContainer.new()
	var t := UiKit.label(time_text, "Lato-Bold.ttf", 15, UiKit.COL_TEXT)
	hb.add_child(t)
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(sp)
	hb.add_child(UiKit.label(right_text, "Lato-Regular.ttf", 13, UiKit.COL_DIM))
	screen.add_child(hb)


func _spacer(h: float) -> void:
	var c := Control.new()
	c.custom_minimum_size = Vector2(0, h)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	screen.add_child(c)


func _hint(text: String) -> void:
	screen.add_child(UiKit.label(text, "Lato-Regular.ttf", 14, UiKit.COL_FAINT, HORIZONTAL_ALIGNMENT_CENTER))


# ---------------------------------------------------------------- tin nhan / cuoc goi
func show_message(sender: String, time_text: String, lines: Array) -> void:
	_mode = "message"
	_active = true
	visible = true
	set_process_input(true)
	_clear()
	_status(time_text)
	_spacer(26)
	screen.add_child(UiKit.label("TIN NHẮN", "Lato-Bold.ttf", 13, UiKit.COL_FAINT, HORIZONTAL_ALIGNMENT_CENTER))
	screen.add_child(UiKit.label(sender, "Rasa-SemiBold.ttf", 38, UiKit.SPEAKER_COLORS.get(sender, UiKit.COL_GOLD), HORIZONTAL_ALIGNMENT_CENTER))
	screen.add_child(UiKit.label(time_text, "Lato-Regular.ttf", 15, UiKit.COL_DIM, HORIZONTAL_ALIGNMENT_CENTER))
	_spacer(8)
	var bubble := UiKit.panel(Color(0.16, 0.18, 0.22, 1.0), Color(0.3, 0.33, 0.4), 1, 14, 16, 14)
	bubble.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	bubble.custom_minimum_size = Vector2(252, 0)
	var txt := "\n".join(lines)
	var l := UiKit.label(txt, "Lato-Regular.ttf", 21, UiKit.COL_TEXT)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size = Vector2(220, 0)
	l.add_theme_constant_override("line_spacing", 5)
	bubble.add_child(l)
	screen.add_child(bubble)
	var sp := Control.new()
	sp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	screen.add_child(sp)
	_hint("E: Đóng")
	await _closed
	_active = false
	visible = false
	set_process_input(false)


func show_incoming(caller: String, time_text: String = "23:40", right_text: String = "Pin 77%") -> void:
	_mode = "incoming"
	_active = true
	visible = true
	set_process_input(true)
	_clear()
	_status(time_text, right_text)
	_spacer(70)
	screen.add_child(UiKit.label("CUỘC GỌI ĐẾN", "Lato-Bold.ttf", 13, UiKit.COL_FAINT, HORIZONTAL_ALIGNMENT_CENTER))
	screen.add_child(UiKit.label(caller, "Rasa-SemiBold.ttf", 52, UiKit.SPEAKER_COLORS.get(caller, UiKit.COL_GOLD), HORIZONTAL_ALIGNMENT_CENTER))
	pulse_label = UiKit.label("đang gọi…", "Lato-Italic.ttf", 22, UiKit.COL_DIM, HORIZONTAL_ALIGNMENT_CENTER)
	_pulse_t = 0.0
	screen.add_child(pulse_label)
	_spacer(120)
	_hint("E: Nghe máy")
	await _closed
	_active = false
	visible = false
	set_process_input(false)


# ---------------------------------------------------------------- dien thoai cu cua cha
func open_old_phone() -> Dictionary:
	_mode = "old"
	_active = true
	visible = true
	set_process_input(true)
	_result = {"unlocked": false, "read_notes": false}
	_code = ""
	_state = "lock"
	_lock_ui()
	await _closed
	_active = false
	visible = false
	set_process_input(false)
	return _result


func _lock_ui() -> void:
	_state = "lock"
	_code = ""
	_clear()
	_status("00:52", "Pin 34%")
	_spacer(34)
	screen.add_child(UiKit.label("ĐIỆN THOẠI CỦA CHA", "Lato-Bold.ttf", 13, UiKit.COL_FAINT, HORIZONTAL_ALIGNMENT_CENTER))
	_spacer(6)
	screen.add_child(UiKit.label("Nhập mật khẩu", "Lato-Medium.ttf", 24, UiKit.COL_TEXT, HORIZONTAL_ALIGNMENT_CENTER))
	_spacer(8)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 12)
	screen.add_child(row)
	for i in 4:
		var box := PanelContainer.new()
		box.add_theme_stylebox_override("panel", UiKit.style(Color(0.03, 0.035, 0.05, 1.0), Color(0.45, 0.47, 0.52), 2, 10, 6, 8))
		box.custom_minimum_size = Vector2(52, 62)
		box.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var l := UiKit.label("", "Lato-Bold.ttf", 30, UiKit.COL_TEXT, HORIZONTAL_ALIGNMENT_CENTER)
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		box.add_child(l)
		row.add_child(box)
		_boxes.append(l)
	err_label = UiKit.label(" ", "Lato-Italic.ttf", 17, Color(0.9, 0.4, 0.35), HORIZONTAL_ALIGNMENT_CENTER)
	screen.add_child(err_label)
	_spacer(4)
	var grid := GridContainer.new()
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 8)
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	screen.add_child(grid)
	var keys := ["1", "2", "3", "4", "5", "6", "7", "8", "9", "←", "0", "OK"]
	for k in keys:
		var b: Button = UiKit.button(k, 24)
		b.custom_minimum_size = Vector2(86, 52)
		b.focus_mode = Control.FOCUS_NONE
		b.pressed.connect(_on_key.bind(k))
		grid.add_child(b)
	var sp := Control.new()
	sp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	screen.add_child(sp)
	_hint("Bàn phím số hoặc bấm phím  ·  Esc: Đóng")
	_update_boxes()


func _update_boxes() -> void:
	for i in _boxes.size():
		var l: Label = _boxes[i]
		if i < _code.length():
			l.text = _code[i]
		else:
			l.text = "•" if i == _code.length() else ""


func _on_key(k: String) -> void:
	if _mode != "old":
		return
	if _state == "lock":
		if k == "X" or k == "←":
			if _code.length() > 0:
				_code = _code.substr(0, _code.length() - 1)
				if err_label != null:
					err_label.text = " "
				Audio.play("click", -18.0, 0.9)
			_update_boxes()
		elif k == "OK":
			if _code.length() == 4:
				_submit()
		elif k.length() == 1 and k >= "0" and k <= "9":
			if _code.length() < 4:
				_code += k
				Audio.play("click", -16.0, 1.1)
				if err_label != null:
					err_label.text = " "
				_update_boxes()
				if _code.length() == 4:
					_auto_submit()
		return
	if _state == "home":
		if k == "1":
			_open_app("contacts")
		elif k == "2":
			_open_app("messages")
		elif k == "3":
			_open_app("photos")
		elif k == "4":
			_open_app("notes")


func _auto_submit() -> void:
	await get_tree().create_timer(0.28, false).timeout
	if _active and _mode == "old" and _state == "lock" and _code.length() == 4:
		_submit()


func _submit() -> void:
	if _code == CODE:
		_result.unlocked = true
		_code = ""
		_update_boxes()
		if err_label != null:
			err_label.text = "Đúng mã."
			err_label.add_theme_color_override("font_color", Color(0.6, 0.85, 0.65))
		Audio.play("ui_tick", -6.0)
		await get_tree().create_timer(0.5, false).timeout
		if _active and _mode == "old" and _state == "lock":
			_home_ui()
	else:
		_code = ""
		_update_boxes()
		if err_label != null:
			err_label.text = "Mã sai. Thử lại."
			err_label.add_theme_color_override("font_color", Color(0.9, 0.4, 0.35))
		Audio.play("click", -8.0, 0.55)


func _home_ui() -> void:
	_state = "home"
	_app = ""
	_clear()
	_status("00:53", "Pin 33%")
	_spacer(20)
	screen.add_child(UiKit.label("Đã mở khóa", "Lato-Bold.ttf", 13, UiKit.COL_FAINT, HORIZONTAL_ALIGNMENT_CENTER))
	screen.add_child(UiKit.label("Điện thoại của cha", "Rasa-SemiBold.ttf", 30, UiKit.COL_TEXT, HORIZONTAL_ALIGNMENT_CENTER))
	_spacer(14)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 10)
	grid.add_theme_constant_override("v_separation", 10)
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	screen.add_child(grid)
	var apps := [["contacts", "Danh bạ  [1]"], ["messages", "Tin nhắn  [2]"], ["photos", "Ảnh căn nhà  [3]"], ["notes", "Ghi chú  [4]"]]
	for a in apps:
		var b: Button = UiKit.button(a[1], 20)
		b.custom_minimum_size = Vector2(140, 86)
		b.focus_mode = Control.FOCUS_NONE
		b.pressed.connect(_open_app.bind(a[0]))
		grid.add_child(b)
	var sp := Control.new()
	sp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	screen.add_child(sp)
	_hint("E: Tắt điện thoại")
	_boxes.clear()


func _open_app(id: String) -> void:
	_state = "app"
	_app = id
	_clear()
	_status("00:54", "Pin 32%")
	var titles := {"contacts": "Danh bạ", "messages": "Tin nhắn", "photos": "Ảnh căn nhà", "notes": "Ghi chú"}
	screen.add_child(UiKit.label(String(titles.get(id, "")), "Rasa-SemiBold.ttf", 30, UiKit.COL_GOLD, HORIZONTAL_ALIGNMENT_CENTER))
	_spacer(4)
	if id == "contacts":
		for c in OLD_PHONE.contacts:
			var row := HBoxContainer.new()
			var nm := UiKit.label(String(c[0]), "Lato-Bold.ttf", 21, UiKit.COL_TEXT)
			nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			row.add_child(nm)
			row.add_child(UiKit.label(String(c[1]), "Lato-Regular.ttf", 17, UiKit.COL_DIM))
			screen.add_child(row)
			screen.add_child(HSeparator.new())
	elif id == "messages":
		for m in OLD_PHONE.messages:
			var hb := HBoxContainer.new()
			var who := UiKit.label(String(m[0]), "Lato-Bold.ttf", 17, UiKit.SPEAKER_COLORS.get(String(m[0]), UiKit.COL_GOLD))
			who.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			hb.add_child(who)
			hb.add_child(UiKit.label(String(m[1]), "Lato-Regular.ttf", 14, UiKit.COL_FAINT))
			screen.add_child(hb)
			var body := UiKit.label(String(m[2]), "Lato-Regular.ttf", 17, UiKit.COL_TEXT)
			body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			body.custom_minimum_size = Vector2(266, 0)
			screen.add_child(body)
			screen.add_child(HSeparator.new())
	elif id == "photos":
		for p in OLD_PHONE.photos:
			var t := TextureRect.new()
			t.texture = load(String(p))
			t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			t.custom_minimum_size = Vector2(280, 172)
			t.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
			t.mouse_filter = Control.MOUSE_FILTER_IGNORE
			screen.add_child(t)
	elif id == "notes":
		_result.read_notes = true
		var panel := UiKit.panel(Color(0.14, 0.13, 0.1, 1.0), Color(0.5, 0.45, 0.3), 1, 8, 16, 18)
		panel.custom_minimum_size = Vector2(262, 0)
		var l := UiKit.label(String(OLD_PHONE.notes), "Lato-Medium.ttf", 24, Color(0.96, 0.9, 0.74))
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size = Vector2(230, 0)
		l.add_theme_constant_override("line_spacing", 8)
		panel.add_child(l)
		screen.add_child(panel)
		_spacer(6)
		screen.add_child(UiKit.label("(không có ghi chú nào khác)", "Lato-Italic.ttf", 15, UiKit.COL_FAINT, HORIZONTAL_ALIGNMENT_CENTER))
		Audio.play("ui_tick", -10.0)
	var sp := Control.new()
	sp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	screen.add_child(sp)
	var back: Button = UiKit.button("‹ Quay lại", 20)
	back.focus_mode = Control.FOCUS_NONE
	back.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	back.pressed.connect(_home_ui)
	screen.add_child(back)
	_hint("E: Quay lại")


func _key_of(event: InputEventKey) -> String:
	var kc: int = event.physical_keycode if event.physical_keycode != 0 else event.keycode
	if kc >= KEY_0 and kc <= KEY_9:
		return String.chr(48 + kc - KEY_0)
	if kc >= KEY_KP_0 and kc <= KEY_KP_9:
		return String.chr(48 + kc - KEY_KP_0)
	if kc == KEY_ENTER or kc == KEY_KP_ENTER:
		return "OK"
	return ""


func _input(event: InputEvent) -> void:
	if not _active:
		return
	var adv: bool = event.is_action_pressed("advance")
	var cancel: bool = event.is_action_pressed("ui_cancel")
	var click: bool = event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT
	if _mode == "message" or _mode == "incoming":
		if adv or cancel or click:
			get_viewport().set_input_as_handled()
			_closed.emit()
		return
	if _mode == "old":
		if cancel:
			get_viewport().set_input_as_handled()
			_closed.emit()
			return
		if event is InputEventKey and event.pressed and not event.echo:
			var k := _key_of(event)
			if k != "":
				get_viewport().set_input_as_handled()
				_on_key(k)
				return
			if event.keycode == KEY_BACKSPACE:
				get_viewport().set_input_as_handled()
				_on_key("X")
				return
			if adv:
				if _state == "home":
					get_viewport().set_input_as_handled()
					_closed.emit()
				elif _state == "app":
					get_viewport().set_input_as_handled()
					_home_ui()
