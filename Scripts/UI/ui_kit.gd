class_name UiKit
## Bang mau, phong chu va ham tao control dung chung cho UI.

const COL_TEXT := Color(0.93, 0.9, 0.84)
const COL_DIM := Color(0.7, 0.69, 0.65)
const COL_FAINT := Color(0.5, 0.5, 0.48)
const COL_ACCENT := Color(0.82, 0.28, 0.22)
const COL_GOLD := Color(0.9, 0.78, 0.52)
const COL_PANEL := Color(0.025, 0.03, 0.04, 0.88)
const COL_BORDER := Color(0.55, 0.5, 0.42, 0.35)

const SPEAKER_COLORS := {
	"Mẹ": Color(0.93, 0.72, 0.6),
	"Hạnh": Color(0.72, 0.84, 0.9),
	"Tài xế": Color(0.84, 0.78, 0.62),
	"Ông Long": Color(0.84, 0.78, 0.62),
	"Y tá": Color(0.68, 0.86, 0.74),
	"Ông Phát": Color(0.92, 0.8, 0.55),
	"Quý": Color(0.9, 0.66, 0.45),
}

static var _fonts: Dictionary = {}


static func font(fname: String) -> Font:
	if not _fonts.has(fname):
		_fonts[fname] = load("res://Assets/Fonts/" + fname)
	return _fonts[fname]


static func label(text: String, fname: String, size: int, color: Color, align: int = HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", font(fname))
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.horizontal_alignment = align
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


static func style(bg: Color, border: Color = Color(0, 0, 0, 0), bw: int = 0, radius: int = 6, pad_h: int = 16, pad_v: int = 12) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.border_color = border
	s.set_border_width_all(bw)
	s.set_corner_radius_all(radius)
	s.content_margin_left = pad_h
	s.content_margin_right = pad_h
	s.content_margin_top = pad_v
	s.content_margin_bottom = pad_v
	return s


static func panel(bg: Color, border: Color = Color(0, 0, 0, 0), bw: int = 0, radius: int = 6, pad_h: int = 16, pad_v: int = 12) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", style(bg, border, bw, radius, pad_h, pad_v))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return p


static func button(text: String, size: int = 24, min_w: int = 0) -> Button:
	var b := Button.new()
	b.text = text
	b.add_theme_font_override("font", font("Lato-Regular.ttf"))
	b.add_theme_font_size_override("font_size", size)
	b.add_theme_color_override("font_color", COL_TEXT)
	b.add_theme_color_override("font_hover_color", Color(1.0, 0.93, 0.82))
	b.add_theme_color_override("font_focus_color", Color(1.0, 0.93, 0.82))
	b.add_theme_color_override("font_pressed_color", COL_ACCENT)
	b.add_theme_stylebox_override("normal", style(Color(1, 1, 1, 0.04), Color(0.7, 0.64, 0.52, 0.25), 1, 4, 18, 9))
	b.add_theme_stylebox_override("hover", style(Color(0.82, 0.28, 0.22, 0.22), Color(0.9, 0.78, 0.52, 0.7), 1, 4, 18, 9))
	b.add_theme_stylebox_override("focus", style(Color(0.82, 0.28, 0.22, 0.22), Color(0.9, 0.78, 0.52, 0.7), 1, 4, 18, 9))
	b.add_theme_stylebox_override("pressed", style(Color(0.82, 0.28, 0.22, 0.4), Color(0.9, 0.78, 0.52, 0.9), 1, 4, 18, 9))
	b.focus_mode = Control.FOCUS_ALL
	if min_w > 0:
		b.custom_minimum_size.x = min_w
	return b


static func full_rect(c: Control) -> void:
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
