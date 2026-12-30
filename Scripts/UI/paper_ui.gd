extends Control
class_name PaperUI
## Xem giay to / anh / so do (phong to giua man hinh), vi tien, va man hinh ky ten co muc do.

signal _closed

var dim: ColorRect
var title_label: Label
var holder: Control
var image: TextureRect
var ink: TextureRect
var caption_label: Label
var hint_label: Label
var wallet_root: VBoxContainer
var wallet_btn_money: Button
var wallet_btn_id: Button
var wallet_thumb_money: TextureRect
var wallet_thumb_id: TextureRect
var wallet_caption: Label

var _active: bool = false
var _mode: String = "view"   # view | wallet | sign
var _pages: Array = []
var _captions: Array = []
var _idx: int = 0
var _ink_mat: ShaderMaterial
var _wallet := {"has_money": false, "has_id": false}
var _sign_overlay: Control
var _sign_btns: HBoxContainer
var _sign_btn_ok: Button
var _sign_btn_clear: Button
var _sign_strokes: Array = []
var _sign_drawing: bool = false
var _sign_len: float = 0.0
var _sign_pen_pos: Vector2 = Vector2(360, 460)
var _sign_red_triggered: bool = false
var _sign_red_timer: float = 0.0
var _sign_red_pos: Vector2 = Vector2.ZERO
const SIGN_BOX := Rect2(225, 415, 330, 125)


func _ready() -> void:
	UiKit.full_rect(self)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	set_process_input(false)

	dim = ColorRect.new()
	dim.color = Color(0, 0, 0, 0.88)
	UiKit.full_rect(dim)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(dim)

	var cc := CenterContainer.new()
	UiKit.full_rect(cc)
	cc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(cc)

	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 12)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cc.add_child(vb)

	title_label = UiKit.label("", "Rasa-SemiBold.ttf", 34, UiKit.COL_GOLD, HORIZONTAL_ALIGNMENT_CENTER)
	vb.add_child(title_label)

	holder = Control.new()
	holder.custom_minimum_size = Vector2(640, 600)
	holder.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(holder)

	image = TextureRect.new()
	UiKit.full_rect(image)
	image.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	image.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	image.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.add_child(image)

	ink = TextureRect.new()
	UiKit.full_rect(ink)
	ink.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	ink.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	ink.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ink.visible = false
	_ink_mat = ShaderMaterial.new()
	_ink_mat.shader = load("res://Assets/Shaders/ink_reveal.gdshader")
	_ink_mat.set_shader_parameter("progress", 0.0)
	ink.material = _ink_mat
	holder.add_child(ink)

	# ---- lop ky ten tuong tac bang chuot (ngoi but ri muc do trong 0.5 giay)
	_sign_overlay = Control.new()
	UiKit.full_rect(_sign_overlay)
	_sign_overlay.visible = false
	_sign_overlay.mouse_filter = Control.MOUSE_FILTER_STOP
	_sign_overlay.draw.connect(_draw_sign_overlay)
	_sign_overlay.gui_input.connect(_on_sign_gui_input)
	holder.add_child(_sign_overlay)

	_sign_btns = HBoxContainer.new()
	_sign_btns.alignment = BoxContainer.ALIGNMENT_CENTER
	_sign_btns.add_theme_constant_override("separation", 18)
	_sign_btns.visible = false
	vb.add_child(_sign_btns)
	_sign_btn_clear = UiKit.button("Ký lại", 19, 150)
	_sign_btn_clear.focus_mode = Control.FOCUS_NONE
	_sign_btn_clear.pressed.connect(_clear_sign)
	_sign_btns.add_child(_sign_btn_clear)
	_sign_btn_ok = UiKit.button("Hoàn tất ký tên  [E]", 20, 260)
	_sign_btn_ok.focus_mode = Control.FOCUS_NONE
	_sign_btn_ok.disabled = true
	_sign_btn_ok.pressed.connect(_confirm_sign)
	_sign_btns.add_child(_sign_btn_ok)

	# ---- vi tien
	wallet_root = VBoxContainer.new()
	wallet_root.alignment = BoxContainer.ALIGNMENT_CENTER
	wallet_root.add_theme_constant_override("separation", 14)
	wallet_root.visible = false
	wallet_root.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	vb.add_child(wallet_root)
	var cols := HBoxContainer.new()
	cols.add_theme_constant_override("separation", 30)
	cols.alignment = BoxContainer.ALIGNMENT_CENTER
	wallet_root.add_child(cols)

	var c1 := VBoxContainer.new()
	c1.add_theme_constant_override("separation", 8)
	cols.add_child(c1)
	c1.add_child(UiKit.label("TIỀN MẶT", "Lato-Bold.ttf", 15, UiKit.COL_GOLD, HORIZONTAL_ALIGNMENT_CENTER))
	wallet_thumb_money = _thumb("res://Assets/Textures/doc_cash.png", Vector2(330, 190))
	c1.add_child(wallet_thumb_money)
	wallet_btn_money = UiKit.button("Lấy tiền mặt  [1]", 21, 260)
	wallet_btn_money.focus_mode = Control.FOCUS_NONE
	wallet_btn_money.pressed.connect(_take.bind("money"))
	c1.add_child(wallet_btn_money)

	var c2 := VBoxContainer.new()
	c2.add_theme_constant_override("separation", 8)
	cols.add_child(c2)
	c2.add_child(UiKit.label("GIẤY TỜ TÙY THÂN", "Lato-Bold.ttf", 15, UiKit.COL_GOLD, HORIZONTAL_ALIGNMENT_CENTER))
	wallet_thumb_id = _thumb("res://Assets/Textures/doc_id_card.png", Vector2(330, 213))
	c2.add_child(wallet_thumb_id)
	wallet_btn_id = UiKit.button("Lấy giấy tờ  [2]", 21, 260)
	wallet_btn_id.focus_mode = Control.FOCUS_NONE
	wallet_btn_id.pressed.connect(_take.bind("id"))
	c2.add_child(wallet_btn_id)

	wallet_caption = UiKit.label("", "Lato-Regular.ttf", 20, UiKit.COL_DIM, HORIZONTAL_ALIGNMENT_CENTER)
	wallet_root.add_child(wallet_caption)
	var close_b: Button = UiKit.button("Đóng ví  [E]", 20)
	close_b.focus_mode = Control.FOCUS_NONE
	close_b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	close_b.pressed.connect(func(): _closed.emit())
	wallet_root.add_child(close_b)

	caption_label = UiKit.label("", "Lato-Regular.ttf", 21, UiKit.COL_TEXT, HORIZONTAL_ALIGNMENT_CENTER)
	caption_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	caption_label.custom_minimum_size = Vector2(820, 0)
	caption_label.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	vb.add_child(caption_label)

	hint_label = UiKit.label("", "Lato-Regular.ttf", 17, UiKit.COL_FAINT, HORIZONTAL_ALIGNMENT_CENTER)
	vb.add_child(hint_label)


func _thumb(path: String, sz: Vector2) -> TextureRect:
	var t := TextureRect.new()
	t.texture = load(path)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.custom_minimum_size = sz
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t


func _process(delta: float) -> void:
	if _mode == "sign" and _active and _sign_red_timer > 0.0:
		_sign_red_timer = maxf(0.0, _sign_red_timer - delta)
		if _sign_overlay != null:
			_sign_overlay.queue_redraw()


func _input(event: InputEvent) -> void:
	if not _active:
		return
	if _mode == "sign":
		if event.is_action_pressed("advance") and _sign_len >= 120.0:
			_confirm_sign()
			get_viewport().set_input_as_handled()
		return
	if _mode == "view":
		if event.is_action_pressed("flip") and _pages.size() > 1:
			_idx = (_idx + 1) % _pages.size()
			_set_page()
			Audio.play("click", -16.0)
			get_viewport().set_input_as_handled()
		elif event.is_action_pressed("advance") or event.is_action_pressed("ui_cancel") \
				or (event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT):
			_closed.emit()
			get_viewport().set_input_as_handled()
	elif _mode == "wallet":
		if event.is_action_pressed("advance") or event.is_action_pressed("ui_cancel"):
			_closed.emit()
			get_viewport().set_input_as_handled()
		elif event is InputEventKey and event.pressed and not event.echo:
			var k: int = event.keycode
			if k == KEY_1 or k == KEY_KP_1:
				_take("money")
				get_viewport().set_input_as_handled()
			elif k == KEY_2 or k == KEY_KP_2:
				_take("id")
				get_viewport().set_input_as_handled()


func _set_page() -> void:
	image.texture = load(String(_pages[_idx]))
	caption_label.text = String(_captions[_idx]) if _idx < _captions.size() else ""


func open(title: String, pages: Array, captions: Array = [], _options: Dictionary = {}) -> void:
	_mode = "view"
	_pages = pages
	_captions = captions
	_idx = 0
	_active = true
	visible = true
	set_process_input(true)
	title_label.text = title
	title_label.visible = true
	holder.visible = true
	wallet_root.visible = false
	ink.visible = false
	dim.color = Color(0, 0, 0, 0.88)
	_set_page()
	hint_label.text = "E: Đóng" + ("        Q: Lật" if pages.size() > 1 else "")
	await _closed
	_active = false
	visible = false
	set_process_input(false)
	image.texture = null


func _take(what: String) -> void:
	if what == "money" and not _wallet.has_money:
		_wallet.has_money = true
		wallet_btn_money.text = "Đã lấy"
		wallet_thumb_money.modulate = Color(1, 1, 1, 0.45)
		wallet_caption.text = "\"Hạnh chỉ còn một ít tiền mặt.\""
		Audio.play("ui_tick", -10.0)
	elif what == "id" and not _wallet.has_id:
		_wallet.has_id = true
		wallet_btn_id.text = "Đã lấy"
		wallet_thumb_id.modulate = Color(1, 1, 1, 0.45)
		wallet_caption.text = "\"Căn cước công dân — Trần Thị Hạnh.\""
		Audio.play("ui_tick", -10.0)


func open_wallet(has_money: bool, has_id: bool) -> Dictionary:
	_mode = "wallet"
	_wallet = {"has_money": has_money, "has_id": has_id}
	_active = true
	visible = true
	set_process_input(true)
	title_label.text = "Ví tiền"
	title_label.visible = true
	holder.visible = false
	wallet_root.visible = true
	wallet_thumb_money.modulate = Color(1, 1, 1, 0.45) if has_money else Color(1, 1, 1, 1)
	wallet_thumb_id.modulate = Color(1, 1, 1, 0.45) if has_id else Color(1, 1, 1, 1)
	wallet_btn_money.text = "Đã lấy" if has_money else "Lấy tiền mặt  [1]"
	wallet_btn_id.text = "Đã lấy" if has_id else "Lấy giấy tờ  [2]"
	wallet_caption.text = "\"Ví tiền. Hạnh chỉ còn một ít tiền mặt.\"" if not (has_money or has_id) else ""
	hint_label.text = "1: Tiền mặt     2: Giấy tờ     E: Đóng"
	await _closed
	_active = false
	visible = false
	set_process_input(false)
	return _wallet


# ---------------------------------------------------------------- ky ten
func sign_begin() -> void:
	_mode = "sign"
	_active = false
	visible = true
	title_label.text = "Giấy thỏa thuận sang tên"
	title_label.visible = true
	holder.visible = true
	wallet_root.visible = false
	image.texture = load("res://Assets/Textures/doc_sign_paper.png")
	ink.texture = load("res://Assets/Textures/doc_sign_ink.png")
	ink.visible = true
	_ink_mat.set_shader_parameter("progress", 0.0)
	caption_label.text = ""
	hint_label.text = ""
	dim.color = Color(0, 0, 0, 0.92)


func sign_draw(dur: float) -> void:
	var tw := create_tween()
	tw.tween_method(_set_ink, 0.0, 1.0, dur)
	await tw.finished


func _set_ink(v: float) -> void:
	_ink_mat.set_shader_parameter("progress", v)


func sign_end() -> void:
	visible = false
	ink.visible = false
	if _sign_overlay != null:
		_sign_overlay.visible = false
	if _sign_btns != null:
		_sign_btns.visible = false
	image.texture = null
	dim.color = Color(0, 0, 0, 0.88)


func sign_interactive() -> void:
	_mode = "sign"
	_active = true
	_sign_strokes.clear()
	_sign_drawing = false
	_sign_len = 0.0
	_sign_red_triggered = false
	_sign_red_timer = 0.0
	_sign_pen_pos = SIGN_BOX.get_center()
	visible = true
	set_process(true)
	set_process_input(true)
	title_label.text = "Giấy chuyển nhượng quyền sử dụng nhà đất"
	title_label.visible = true
	holder.visible = true
	wallet_root.visible = false
	ink.visible = false
	image.texture = load("res://Assets/Textures/doc_sign_paper.png")
	_sign_overlay.visible = true
	_sign_btns.visible = true
	_sign_btn_ok.disabled = true
	caption_label.text = "Giữ chuột trái và kéo trong khung ký tên bên dưới để tự tay ký tên mình."
	hint_label.text = "Giữ chuột trái: Ký tên     ·     Nhấn [Hoàn tất ký tên] hoặc [E] sau khi ký xong"
	dim.color = Color(0, 0, 0, 0.92)
	_sign_overlay.queue_redraw()
	await _closed
	_active = false
	set_process(false)
	set_process_input(false)
	sign_end()


func _clear_sign() -> void:
	_sign_strokes.clear()
	_sign_len = 0.0
	_sign_btn_ok.disabled = true
	_sign_overlay.queue_redraw()
	Audio.play("click", -14.0, 0.9)


func _confirm_sign() -> void:
	if _sign_len < 120.0:
		return
	Audio.play("click", -10.0, 1.05)
	_closed.emit()


func _on_sign_gui_input(event: InputEvent) -> void:
	if _mode != "sign" or not _active:
		return
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		var mb := event as InputEventMouseButton
		_sign_pen_pos = mb.position
		if mb.pressed and SIGN_BOX.grow(28.0).has_point(mb.position):
			_sign_drawing = true
			_sign_strokes.append([mb.position])
			_sign_overlay.queue_redraw()
		elif not mb.pressed:
			_sign_drawing = false
			_sign_overlay.queue_redraw()
	elif event is InputEventMouseMotion:
		var mm := event as InputEventMouseMotion
		_sign_pen_pos = mm.position
		if _sign_drawing and not _sign_strokes.is_empty():
			var pt := Vector2(
				clampf(mm.position.x, SIGN_BOX.position.x - 16.0, SIGN_BOX.end.x + 16.0),
				clampf(mm.position.y, SIGN_BOX.position.y - 16.0, SIGN_BOX.end.y + 16.0)
			)
			var cur: Array = _sign_strokes[_sign_strokes.size() - 1]
			var last_pt: Vector2 = cur[cur.size() - 1]
			var seg_len := last_pt.distance_to(pt)
			if seg_len >= 2.5:
				cur.append(pt)
				_sign_len += seg_len
				# Khi da ky duoc mot doan -> Ngoi but bat ngo ri muc do trong dung 0.5 giay!
				if not _sign_red_triggered and _sign_len >= 95.0:
					_sign_red_triggered = true
					_sign_red_timer = 0.50
					_sign_red_pos = pt
					Audio.play("heartbeat", -5.0, 0.85)
				if _sign_len >= 120.0 and _sign_btn_ok.disabled:
					_sign_btn_ok.disabled = false
				_sign_overlay.queue_redraw()
		else:
			_sign_overlay.queue_redraw()


func _draw_sign_overlay() -> void:
	if _mode != "sign":
		return
	var red_ratio := clampf(_sign_red_timer / 0.50, 0.0, 1.0)
	var border_col := Color(0.76, 0.14, 0.12, 0.85) if red_ratio > 0.0 else Color(0.72, 0.58, 0.34, 0.55)
	_sign_overlay.draw_rect(SIGN_BOX, Color(0.98, 0.96, 0.90, 0.10), true)
	_sign_overlay.draw_rect(SIGN_BOX, border_col, false, 2.0)

	# Mau muc binh thuong xanh dam -> chuyen do tham trong 0.5s khi ngoi but ri muc do
	var base_ink := Color(0.08, 0.15, 0.36, 0.95)
	var red_ink := Color(0.76, 0.03, 0.04, 0.98)
	var ink_col := base_ink.lerp(red_ink, red_ratio)
	for st in _sign_strokes:
		if st.size() >= 2:
			for i in range(st.size() - 1):
				_sign_overlay.draw_line(st[i], st[i + 1], ink_col, 3.2, true)
		elif st.size() == 1:
			_sign_overlay.draw_circle(st[0], 1.8, ink_col)

	# Giot muc do tham ri tu ngoi but lan nhe ra giay trong 0.5 giay roi bien mat nhu ao giac
	if red_ratio > 0.0:
		var r_drop := 5.0 + (1.0 - red_ratio) * 14.0
		_sign_overlay.draw_circle(_sign_red_pos, r_drop, Color(0.72, 0.02, 0.03, 0.42 * red_ratio))
		_sign_overlay.draw_circle(_sign_red_pos, r_drop * 0.48, Color(0.84, 0.04, 0.04, 0.85 * red_ratio))

	# Hinh cay but muc theo con tro chuot
	if SIGN_BOX.grow(50.0).has_point(_sign_pen_pos):
		var p0 := _sign_pen_pos
		var p_body := p0 + Vector2(36.0, -48.0)
		var nib_col := red_ink if red_ratio > 0.0 else Color(0.75, 0.78, 0.82, 0.95)
		_sign_overlay.draw_line(p0, p0 + Vector2(9.0, -12.0), nib_col, 3.5, true)
		_sign_overlay.draw_line(p0 + Vector2(8.0, -11.0), p_body, Color(0.10, 0.16, 0.34, 0.95), 7.5, true)
		_sign_overlay.draw_circle(p0, 2.4, ink_col)
