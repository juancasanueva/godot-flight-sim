extends "res://flight/cockpit/viper_page.gd"
## One window of the F-35's display. A large one takes a page with all its words, a small one below it
## shows the same subject at a glance. lightning_displays.gd says where each window stands.
const Signs := preload("res://flight/cockpit/lightning_pages/signs.gd")
const Tactical := preload("res://flight/cockpit/lightning_pages/tactical.gd")
const FlightPage := preload("res://flight/cockpit/lightning_pages/flight.gd")
const Airframe := preload("res://flight/cockpit/lightning_pages/airframe.gd")
const Plant := preload("res://flight/cockpit/lightning_pages/plant.gd")
const Advice := preload("res://flight/cockpit/lightning_pages/advice.gd")
const Infrared := preload("res://flight/cockpit/lightning_pages/infrared.gd")
enum { TACTICAL, CHART, ATTITUDE, SURFACES, POWER, TANKS, VISOR, STORES, ALERTS, THREATS, SEARCH, TFLIR, DAS, CHECKS, MENU }
const NAMES := ["TSD-1", "TSD-2", "EFI", "FCS", "ENG", "FUEL", "HUD", "SMS", "ICAWS", "TWD", "ASR", "TFLIR", "DAS", "CKLST", "MENU"]
const RANGED := [TACTICAL, CHART, SEARCH]
const RANGE_KEY := 99 # As in station.gd.
const RANGE_BOX := Rect2(0, 96, 64, 110) # The arrows beside the range.
const COLUMNS := 3 # Of the menu, and its rows.
const ROWS := 5
const LENS := 42.0 # Degrees across the picture of the DAS.
const UNITS := ["F-35A  LIGHTNING II", "ICP 1", "ICP 2", "AN/APG-81", "AN/ASQ-239", "EOTS + DAS", "INS + GPS"]

var room := Vector2(560, 588) # Pixels of the window.
var small := false
var mirror: Texture2D # The helmet's symbols, for the page that repeats them.
var mirror_region: Rect2


func _init() -> void:
	titles = NAMES
	map_page = CHART
	pod_page = TFLIR
	engine_page = POWER
	back = Signs.NIGHT


func _ready() -> void:
	super()
	fit(Rect2(position, room), small)


## Take this place on the glass.
func fit(spot: Rect2, little: bool) -> void:
	small = little
	position = spot.position
	room = spot.size
	size = room
	_ink.size = room
	# The camera's picture is square and fills the shorter side.
	var side := minf(room.x, room.y)
	_video.size = Vector2.ONE * side
	_video.position = (room - _video.size) * .5


func refresh() -> void:
	super()
	if page == DAS and shown():
		_video.visible = pod.mode == Pod.AHEAD
		_video.material.set_shader_parameter("clock", fposmod(see.now, 10))
		_video.material.set_shader_parameter("lost", 0.0)


# One border around the whole glass warns, in lightning_frame.gd, and the strip has the word.
func _alert(_pen: Look.Stroke) -> void:
	pass


func _lay(chart: Control) -> void:
	Tactical.place(chart, see, Vector2(room.x * .5, room.y * .62) if small else Tactical.here(room), room.y * .56 if small else Tactical.reach(room))


func _body(pen: Look.Stroke) -> void:
	if small:
		_glance(pen)
		return
	match page:
		TACTICAL, CHART: Tactical.show(_ink, pen, see, room, page == CHART)
		ATTITUDE: FlightPage.show(_ink, pen, see, room)
		SURFACES: Airframe.controls(_ink, pen, see, room)
		POWER: Plant.engine(_ink, pen, see, room)
		TANKS: Plant.fuel(_ink, pen, see, room)
		VISOR: FlightPage.repeat(_ink, pen, see, room, mirror, mirror_region)
		STORES: Airframe.stores(_ink, pen, see, room)
		ALERTS: Advice.alerts(_ink, pen, see, room)
		THREATS: Tactical.threats(_ink, pen, see, room)
		SEARCH: Tactical.radar(_ink, pen, see, room)
		TFLIR: Infrared.target(_ink, pen, see, room, pod)
		DAS: Infrared.around(_ink, pen, see, room, pod)
		CHECKS: Advice.checks(_ink, pen, see, room)
		MENU: _menu(pen)


func _glance(pen: Look.Stroke) -> void:
	match page:
		TACTICAL, CHART: Tactical.mini(_ink, pen, see, room)
		ATTITUDE: FlightPage.mini(_ink, pen, see, room)
		SURFACES: Airframe.glance(_ink, pen, see, room)
		POWER: Plant.turning(_ink, pen, see, room)
		TANKS: Plant.tanks(_ink, pen, see, room)
		VISOR: FlightPage.glance(_ink, pen, see, room)
		STORES: Airframe.bays(_ink, pen, see, room)
		ALERTS: Advice.glance(_ink, pen, see, room)
		CHECKS: Advice.progress(_ink, pen, see, room)
		THREATS: Tactical.threats(_ink, pen, see, room, true)
		SEARCH: Tactical.radar(_ink, pen, see, room, true)
		TFLIR, DAS: Infrared.glance(_ink, pen, see, room, pod, page == DAS)


## Size of a cell of the menu.
func _cell() -> Vector2:
	return Vector2((room.x - 40) / COLUMNS, (room.y - 100) / ROWS)


func _menu(pen: Look.Stroke) -> void:
	var cell := _cell()
	for i in MENU:
		var box := Rect2(Vector2(20 + i % COLUMNS * cell.x, 74 + i / COLUMNS * cell.y), cell)
		pen.box(box)
		pen.text(box.get_center() + Vector2(0, 10), titles[i], 20, .5)
	pen.flush(_ink, Signs.AQUA, 1, 2.8)
	pen.text(Vector2(room.x * .5, 40), "SELECT PAGE", 18, .5)
	pen.flush(_ink, Signs.PALE, 1, 2.8)


## What a finger at this point of the window asks for, as a page or RANGE_KEY.
func answer(at: Vector2) -> int:
	if page == MENU:
		var cell := _cell()
		var spot := Vector2i(((at - Vector2(20, 74)) / cell).floor())
		var wanted := spot.y * COLUMNS + spot.x
		return wanted if spot.x >= 0 and spot.x < COLUMNS and spot.y >= 0 and wanted < MENU else BLANK
	return RANGE_KEY if page in RANGED and RANGE_BOX.has_point(at) else NEXT


func _tabs(_pen: Look.Stroke) -> void:
	pass # They belong to the edge of the window: lightning_frame.gd.


func _self_test(pen: Look.Stroke) -> void:
	if awake < .35:
		return
	if awake < .7 or small:
		_ink.draw_rect(Rect2(Vector2.ZERO, room), Color(.16, .20, .24) if awake < .7 else back) # The backlight warms up.
		return
	_ink.draw_set_transform((room - Vector2.ONE * Look.SIZE) * .5)
	super(pen)
	_ink.draw_set_transform(Vector2.ZERO)


func _equipment() -> Array:
	return UNITS.duplicate()
