extends RefCounted
## Colours, letters and boxes of the campaign screen, and the one way in which its pages
## write: every text drawn goes through here, so that a test can listen.
const TEXT := preload("res://flight/campaign/screen/fonts/BarlowCondensed-Medium.ttf")
const BOLD := preload("res://flight/campaign/screen/fonts/BarlowCondensed-SemiBold.ttf")
const MONO := preload("res://flight/campaign/screen/fonts/IBMPlexMono-Regular.ttf")

const INK := Color("060b10")
const PANEL := Color("0d151c")
const RAISED := Color("14202a")
const HOVER := Color("1c2c38")
const LINE := Color("22323e")
const EDGE := Color("33495a")
const WHITE := Color("e8eff4")
const SOFT := Color("b3c1cb")
const MUTED := Color("8295a3")
const FAINT := Color("54687a")
const BLUE := Color("82ccf7")
const RED := Color("f5786d")
const AMBER := Color("f3aa3c")
const GLOW := Color("2b2314") # Under whatever is selected.
const SIDES := [BLUE, RED]

const LEFT := HORIZONTAL_ALIGNMENT_LEFT
const RIGHT := HORIZONTAL_ALIGNMENT_RIGHT
const MIDDLE := HORIZONTAL_ALIGNMENT_CENTER

static var heard: Variant = null # A test puts a PackedStringArray here.
static var _theme: Theme
static var _short := {}


static func theme() -> Theme:
	if _theme:
		return _theme
	for font: Font in [TEXT, BOLD, MONO]:
		font.set_cache_capacity(1500, 60) # The lists hold more texts than the usual cache.
	_theme = Theme.new()
	_theme.default_font = TEXT
	_theme.default_font_size = 19
	_button("Button", RAISED, HOVER, HOVER, LINE, WHITE, WHITE)
	_button("Primary", AMBER, AMBER.lightened(.18), AMBER.darkened(.12), AMBER, INK, INK)
	_theme.set_stylebox("disabled", "Primary", box(RAISED, LINE, 14))
	_button("Speed", RAISED, HOVER, GLOW, LINE, MUTED, AMBER)
	_theme.set_stylebox("pressed", "Speed", box(GLOW, AMBER, 13, 0, 2))
	_theme.set_stylebox("hover_pressed", "Speed", box(GLOW, AMBER, 13, 0, 2))
	_button("Tab", Color.TRANSPARENT, RAISED, Color.TRANSPARENT, LINE, MUTED, WHITE)
	_theme.set_stylebox("normal", "Tab", box(Color.TRANSPARENT, LINE, 8, 0, 2))
	_theme.set_stylebox("hover", "Tab", box(RAISED, EDGE, 8, 0, 2))
	for state in ["pressed", "hover_pressed"]:
		_theme.set_stylebox(state, "Tab", box(Color.TRANSPARENT, AMBER, 8, 0, 3))
	_theme.set_font("font", "Tab", BOLD)
	_theme.set_font_size("font_size", "Tab", 20)
	_theme.set_font("font", "Primary", BOLD)
	_button("Choice", RAISED, HOVER, GLOW, LINE, SOFT, WHITE)
	for state in ["pressed", "hover_pressed"]:
		_theme.set_stylebox(state, "Choice", box(GLOW, AMBER, 13, 1))
	_button("OptionButton", RAISED, HOVER, HOVER, LINE, WHITE, WHITE)
	_theme.set_constant("arrow_margin", "OptionButton", 12)
	_theme.set_icon("arrow", "OptionButton", _arrow())
	_theme.set_stylebox("panel", "PopupMenu", box(RAISED, EDGE, 8, 1))
	_theme.set_stylebox("hover", "PopupMenu", box(HOVER, HOVER, 8))
	_theme.set_color("font_color", "PopupMenu", SOFT)
	_theme.set_color("font_hover_color", "PopupMenu", WHITE)
	_theme.set_constant("v_separation", "PopupMenu", 9)
	for icon in ["checked", "unchecked", "radio_checked", "radio_unchecked"]:
		_theme.set_icon(icon, "PopupMenu", ImageTexture.new())
	_theme.set_stylebox("panel", "TooltipPanel", box(RAISED, EDGE, 10, 1))
	_theme.set_color("font_color", "TooltipLabel", WHITE)
	_theme.set_font_size("font_size", "TooltipLabel", 18)
	for state in ["scroll", "scroll_focus", "grabber", "grabber_highlight", "grabber_pressed"]:
		var bar := StyleBoxFlat.new()
		bar.bg_color = Color(1, 1, 1, .03) if "scroll" in state else (EDGE if state == "grabber" else MUTED)
		bar.content_margin_left = 4
		bar.content_margin_right = 4
		_theme.set_stylebox(state, "VScrollBar", bar)
	_theme.set_stylebox("panel", "ScrollContainer", StyleBoxEmpty.new())
	_theme.set_color("font_color", "Label", WHITE)
	_theme.set_stylebox("panel", "PanelContainer", box(PANEL, LINE, 0, 1))
	return _theme


static func _button(kind: String, still: Color, hover: Color, down: Color, edge: Color, ink: Color, lit: Color) -> void:
	if kind != "Button" and kind != "OptionButton":
		_theme.set_type_variation(kind, "Button")
	_theme.set_stylebox("normal", kind, box(still, edge, 14, 1))
	_theme.set_stylebox("hover", kind, box(hover, EDGE if edge == LINE else edge, 14, 1))
	_theme.set_stylebox("pressed", kind, box(down, edge, 14, 1))
	_theme.set_stylebox("hover_pressed", kind, box(down, edge, 14, 1))
	_theme.set_stylebox("disabled", kind, box(PANEL, LINE, 14, 1))
	_theme.set_stylebox("focus", kind, StyleBoxEmpty.new())
	_theme.set_color("font_color", kind, ink)
	for state in ["font_hover_color", "font_pressed_color", "font_hover_pressed_color", "font_focus_color"]:
		_theme.set_color(state, kind, lit if state != "font_focus_color" else ink)
	_theme.set_color("font_disabled_color", kind, FAINT)


## A flat box: fill, edge, room at the sides, width of the edge all round, or below only.
static func box(fill: Color, edge: Color, room := 0, all := 0, below := 0) -> StyleBoxFlat:
	var out := StyleBoxFlat.new()
	out.bg_color = fill
	out.border_color = edge
	out.set_border_width_all(all)
	if below:
		out.border_width_bottom = below
	out.content_margin_left = room
	out.content_margin_right = room
	out.content_margin_top = 4
	out.content_margin_bottom = 4
	return out


static func _arrow() -> Texture2D:
	var image := Image.create(24, 14, false, Image.FORMAT_RGBA8)
	for x in 24:
		for y in 14:
			var off := absf(y - (11.0 - absf(x - 11.5)))
			image.set_pixel(x, y, Color(MUTED, clampf(2.0 - off, 0, 1)))
	image.resize(12, 7, Image.INTERPOLATE_LANCZOS)
	return ImageTexture.create_from_image(image)


static func button(words: String, kind := "", toggles := false) -> Button:
	var out := Button.new()
	out.text = words
	out.name = words.validate_node_name() if words else "Button"
	out.theme_type_variation = kind
	out.toggle_mode = toggles
	if toggles and words:
		out.custom_minimum_size.x = wide(words, 19) + 30 # Lit or not, the frame leaves as much room.
	out.focus_mode = Control.FOCUS_NONE # The keys belong to the screen.
	out.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	return out


## Writes on a canvas; at is the left end of the base line. Cuts what does not fit.
static func write(on: CanvasItem, at: Vector2, words: String, size := 19, color := WHITE, font: Font = TEXT, width := -1.0, align := LEFT) -> void:
	if words.is_empty():
		return
	if heard != null:
		heard.append(words)
	if width > 0:
		words = fit(words, font, size, width)
	on.draw_string(font, at.round(), words, align, width, size, color)


static func wide(words: String, size := 19, font: Font = TEXT) -> float:
	return font.get_string_size(words, LEFT, -1, size).x


static func fit(words: String, font: Font, size: int, width: float) -> String:
	var key := "%s|%d|%d|%d" % [words, size, int(width), font.get_instance_id()]
	if _short.has(key):
		return _short[key]
	var out := words
	if wide(words, size, font) > width + .5:
		var n := words.length()
		while n > 1 and wide(out, size, font) > width:
			n -= 1
			out = words.left(n).strip_edges() + "…"
	if _short.size() > 4000:
		_short.clear()
	_short[key] = out
	return out


## Words over several lines; gives the height they take.
static func lines(on: CanvasItem, at: Vector2, words: String, width: float, size := 19, color := SOFT, font: Font = TEXT, most := -1) -> float:
	if words.is_empty():
		return 0.0
	if heard != null:
		heard.append(words)
	on.draw_multiline_string(font, at.round(), words, LEFT, width, size, most, color)
	return tall(words, width, size, font, most)


static func tall(words: String, width: float, size := 19, font: Font = TEXT, most := -1) -> float:
	return font.get_multiline_string_size(words, LEFT, width, size, most).y
