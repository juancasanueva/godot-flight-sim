extends Control

# Coordinates are longitude, latitude in degrees. Each entry supplies both the
# globe marker and the city card; only load the chosen flight scene on departure.
const CITIES := [
	{
		"name": "San Francisco",
		"region": "California, United States",
		"coordinates": Vector2(-122.4194, 37.7749),
		"art": preload("res://flight/destinations/bay.svg"),
		"scene": "res://flight.tscn",
	},
	{
		"name": "New York",
		"region": "New York, United States",
		"coordinates": Vector2(-74.006, 40.7128),
		"art": preload("res://flight/destinations/nyc.svg"),
		"scene": "res://flight/destinations/new_york.tscn",
	},
	{
		"name": "Paris",
		"region": "Île-de-France, France",
		"coordinates": Vector2(2.3522, 48.8566),
		"art": preload("res://flight/destinations/paris.svg"),
		"scene": "res://flight/destinations/paris.tscn",
	},
	{
		"name": "Rio de Janeiro",
		"region": "Rio de Janeiro, Brazil",
		"coordinates": Vector2(-43.1729, -22.9068),
		"art": preload("res://flight/destinations/rio.svg"),
		"scene": "res://flight/destinations/rio.tscn",
	},
	{
		"name": "Cape Town",
		"region": "Western Cape, South Africa",
		"coordinates": Vector2(18.4241, -33.9249),
		"art": preload("res://flight/destinations/cape.svg"),
		"scene": "res://flight/destinations/cape.tscn",
	},
]
const GOLD := Color("ffbf56")
const INK := Color("081422")
const MUTED := Color("a6bbce")

@onready var globe := $Globe
@onready var cities: ScrollContainer = $Cities
@onready var list: VBoxContainer = $Cities/List
@onready var launch: Button = $Continue

var bold := FontVariation.new()
var selected := 0
var loading := false

func _ready() -> void:
	if "--benchmark" in OS.get_cmdline_user_args():
		get_tree().change_scene_to_file.call_deferred(CITIES[0].scene)
		return
	bold.base_font = ThemeDB.fallback_font
	bold.variation_embolden = .75
	globe.cities = CITIES
	globe.picked.connect(_select)
	globe.mouse_default_cursor_shape = CURSOR_POINTING_HAND
	for i in CITIES.size():
		_add_city(i)
	for state in ["normal", "hover", "pressed", "focus"]:
		var color := GOLD.lightened(.2) if state == "hover" else GOLD
		if state == "pressed":
			color = GOLD.darkened(.1)
		launch.add_theme_stylebox_override(state, _box(color, Color.WHITE if state == "focus" else color))
		if state != "normal":
			launch.add_theme_color_override("font_" + state + "_color", INK)
	launch.add_theme_color_override("font_color", INK)
	launch.add_theme_font_override("font", bold)
	launch.pressed.connect(_depart)
	resized.connect(_layout)
	_layout()
	_select(0, false)

func _layout() -> void:
	var center := size * .5
	globe.position = center - Vector2(770, 450)
	globe.size = Vector2(900, 900)
	cities.size = Vector2(492, minf(572, list.get_combined_minimum_size().y))
	cities.position = center + Vector2(166, -cities.size.y * .5)
	launch.position = cities.position + Vector2(0, cities.size.y + 28)
	launch.size = Vector2(cities.size.x, 70)
	queue_redraw()

func _box(fill: Color, edge: Color) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = fill
	box.border_color = edge
	box.set_border_width_all(2)
	box.set_corner_radius_all(12)
	return box

func _add_city(index: int) -> void:
	var city: Dictionary = CITIES[index]
	var row := Button.new()
	row.custom_minimum_size.y = 105
	row.text = city.name
	row.alignment = HORIZONTAL_ALIGNMENT_LEFT
	row.toggle_mode = true
	row.mouse_default_cursor_shape = CURSOR_POINTING_HAND
	row.add_theme_font_override("font", bold)
	row.add_theme_color_override("font_pressed_color", Color.WHITE)
	row.add_theme_color_override("font_hover_pressed_color", Color.WHITE)
	row.add_theme_font_size_override("font_size", 23)
	for state in ["normal", "hover", "pressed", "hover_pressed", "focus"]:
		var edge := Color("435870")
		if "pressed" in state:
			edge = GOLD
		elif state in ["focus", "hover"]:
			edge = Color.WHITE
		var style := _box(Color("1d3249") if "hover" in state else Color("122539"), edge)
		style.content_margin_top = 34
		style.content_margin_left = 25
		row.add_theme_stylebox_override(state, style)
	list.add_child(row)
	var art := TextureRect.new()
	art.texture = city.art
	art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	art.position = Vector2(7, 7)
	art.size = Vector2(478, 48)
	art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	art.mouse_filter = MOUSE_FILTER_IGNORE
	row.add_child(art)
	var subtitle := Label.new()
	subtitle.text = city.region
	subtitle.position = Vector2(26, 80)
	subtitle.add_theme_font_size_override("font_size", 16)
	subtitle.add_theme_color_override("font_color", MUTED)
	subtitle.mouse_filter = MOUSE_FILTER_IGNORE
	row.add_child(subtitle)
	row.draw.connect(func():
		if row.button_pressed:
			row.draw_circle(Vector2(446, 78), 15, GOLD, true, -1, true)
			row.draw_polyline(PackedVector2Array([Vector2(439,78), Vector2(444,83), Vector2(453,73)]), INK, 3, true)
	)
	row.pressed.connect(_select.bind(index))

func _select(index: int, animate := true) -> void:
	if loading:
		return
	selected = index
	for row in list.get_children():
		row.set_pressed_no_signal(row.get_index() == index)
	cities.ensure_control_visible(list.get_child(index))
	globe.select(index, animate)

func _input(event: InputEvent) -> void:
	if loading or not event.is_pressed() or event.is_echo():
		return
	if event.is_action("ui_accept"):
		_depart()
	elif event.is_action("ui_up") or event.is_action("ui_down"):
		var step := 1 if event.is_action("ui_down") else -1
		_select(wrapi(selected + step, 0, CITIES.size()))
	else:
		return
	get_viewport().set_input_as_handled()

func _depart() -> void:
	if loading:
		return
	loading = true
	launch.text = "Loading…"
	# Let the button repaint before loading the offline scenery.
	await get_tree().process_frame
	await get_tree().process_frame
	if get_tree().change_scene_to_file(CITIES[selected].scene) != OK:
		loading = false
		launch.text = "Unable to load city · Retry"

func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), INK)
	if not is_node_ready() or list.get_child_count() == 0:
		return
	var stars := RandomNumberGenerator.new()
	stars.seed = 1927
	for i in int(size.x * size.y / 1800):
		var point := Vector2(stars.randf() * size.x, stars.randf() * size.y)
		draw_circle(point, stars.randf_range(.45, 1.45), Color(MUTED, stars.randf_range(.12, .62)))
	var origin := size * .5 - Vector2(800, 450)
	var logo := PackedVector2Array([
		Vector2(0,-25),Vector2(5,-6),Vector2(24,7),Vector2(24,11),Vector2(5,6),
		Vector2(4,16),Vector2(11,21),Vector2(11,24),Vector2(0,21),Vector2(-11,24),
		Vector2(-11,21),Vector2(-4,16),Vector2(-5,6),Vector2(-24,11),Vector2(-24,7),Vector2(-5,-6)
	])
	draw_set_transform(origin + Vector2(84, 66), .65)
	draw_colored_polygon(logo, GOLD)
	draw_set_transform(Vector2.ZERO)
	draw_string(bold, origin + Vector2(126, 76), "BAY  FLIGHT", HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color.WHITE)
	var heading := cities.position - Vector2(0, 40)
	draw_rect(Rect2(heading - Vector2(0, 92), Vector2(44, 3)), GOLD)
	draw_string(bold, heading, "Choose a city", HORIZONTAL_ALIGNMENT_LEFT, -1, 54, Color.WHITE)
	var font := ThemeDB.fallback_font
	draw_string(font, origin + Vector2(30, 865), "Drag to rotate     ·     Scroll to zoom", HORIZONTAL_ALIGNMENT_CENTER, 900, 19, MUTED)
	draw_string(font, launch.position + Vector2(0, 110), "Press Enter to continue", HORIZONTAL_ALIGNMENT_CENTER, launch.size.x, 18, MUTED)
