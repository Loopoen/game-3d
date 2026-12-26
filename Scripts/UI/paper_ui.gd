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


func _input(event: InputEvent) -> void:
	if not _active:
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
	image.texture = null
	dim.color = Color(0, 0, 0, 0.88)
