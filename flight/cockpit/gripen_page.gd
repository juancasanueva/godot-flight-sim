extends "res://flight/cockpit/viper_page.gd"
## One of the Gripen's three tall displays. Blank keys surround the glass, and the words beside
## them, on the glass, say what they do. Keys without a word do nothing.
const Signs := preload("res://flight/cockpit/gripen_pages/signs.gd")
const FlightPage := preload("res://flight/cockpit/gripen_pages/flight.gd")
const Compass := preload("res://flight/cockpit/gripen_pages/compass.gd")
const Chart := preload("res://flight/cockpit/gripen_pages/chart.gd")
const Sector := preload("res://flight/cockpit/gripen_pages/radar.gd")
const Defence := preload("res://flight/cockpit/gripen_pages/defence.gd")
const Wings := preload("res://flight/cockpit/gripen_pages/stores.gd")
const Plant := preload("res://flight/cockpit/gripen_pages/plant.gd")
const Checks := preload("res://flight/cockpit/gripen_pages/checks.gd")
const Ground := preload("res://flight/cockpit/gripen_chart.gdshader")
enum { FLIGHT, COMPASS, CHART, SECTOR, DEFENCE, STORES, FUEL, CHECKS, TROUBLE, VIDEO }
const NAMES := ["FLT", "HSI", "MAP", "RDR", "EWS", "WPN", "FUEL", "CHKL", "EMGY", "TV"]
const RANGED := [CHART, SECTOR]
const RANGE_KEY := 99 # As in station.gd.
const RANGE := -3 # In the lists below: the key that changes how far map and radar reach.
## What the keys at the left of the glass, at its right and below it do, from the top and from the
## left. The last key of each side is a tall one.
const LEFT := [TROUBLE, CHART, SECTOR, DEFENCE, VIDEO, BLANK, BLANK, RANGE]
const BESIDE := [FLIGHT, COMPASS, STORES, FUEL, CHECKS, BLANK, BLANK, BLANK]
const BELOW := [BLANK, BLANK, BLANK, BLANK, BLANK, BLANK]
## The glass and the keys, in millimetres from the middle of the glass; gripen_front.py has the same.
const GLASS := Vector2(157, 211)
const FIRST := -85.7
const PITCH := 22.4
const LAST := 89.6
const STEP := 22.7
const PAGE := Vector2(512, 688)
## Where the word for a missile in the air covers nothing that matters.
const ALARM := {VIDEO: Vector2(256, 664), FLIGHT: Vector2(256, 418), SECTOR: Vector2(256, 38)}
const FILM := Rect2(28, 110, 456, 456) # The picture of the camera, between the words of the keys.

var central := false # This one always has the key for the range of the map.
var _ground := ShaderMaterial.new()


func _init() -> void:
	titles = NAMES
	map_page = CHART
	pod_page = VIDEO
	engine_page = FLIGHT
	back = Signs.NIGHT
	alarm_frame = Rect2(3, 3, 506, 682)


func _ready() -> void:
	super()
	size = PAGE
	_video.position = FILM.position
	_video.scale = FILM.size / _video.size
	_ground.shader = Ground
	_chart.material = _ground


func refresh() -> void:
	super()
	if page == SECTOR and shown():
		_chart.visible = see.nav.radar
		_lay(_chart)


# The survey of the city arrives with its scene.
func _lay(chart: Control) -> void:
	var survey: ShaderMaterial = see.nav.surface.material
	for title in ["bay", "peninsula", "north_height", "south_height", "bounds"]:
		var here: Variant = survey.get_shader_parameter(title)
		if not is_same(here, _ground.get_shader_parameter(title)):
			_ground.set_shader_parameter(title, here)
	_ground.set_shader_parameter("radar", float(page == SECTOR))
	if page == SECTOR:
		Sector.place(chart, see, Sector.APEX, Sector.RIM)
	else:
		Chart.place(chart, see, Chart.HERE, Chart.RIM)


func _body(pen: Look.Stroke) -> void:
	alarm_tab = ALARM.get(page, ALARM[VIDEO])
	match page:
		FLIGHT: FlightPage.show(_ink, pen, see)
		COMPASS: Compass.show(_ink, pen, see)
		CHART: Chart.show(_ink, pen, see)
		SECTOR: Sector.show(_ink, pen, see)
		DEFENCE: Defence.show(_ink, pen, see)
		STORES: Wings.show(_ink, pen, see)
		FUEL: Plant.show(_ink, pen, see)
		CHECKS: Checks.show(_ink, pen, see)
		TROUBLE: Checks.trouble(_ink, pen, see)
		VIDEO:
			_ink.draw_set_transform(FILM.position, 0, FILM.size / PAGE.x)
			Camera.draw(_ink, pen, see, pod)
			_ink.draw_set_transform(Vector2.ZERO)


## Words of the keys at the left, at the right and below, each as [word, whether it is in force].
## An empty word stands for a key that does nothing.
func legends() -> Array:
	return [LEFT, BESIDE, BELOW].map(func(keys: Array) -> Array: return keys.map(func(wanted: int) -> Array:
		if wanted == RANGE:
			return ["RNG" if page in RANGED or central else "", false]
		return [titles[wanted] if wanted >= 0 else "", page == wanted]))


## Middle of a key on the glass, or as near to it as the glass reaches, in pixels.
static func beside(part: int, index: int) -> Vector2:
	var unit := PAGE.y / GLASS.y
	if part == 2:
		return Vector2(PAGE.x * .5 + (index - 2.5) * STEP * unit, PAGE.y - 14)
	var down := LAST if index == 7 else FIRST + index * PITCH
	return Vector2(14 if part == 0 else PAGE.x - 14, clampf(PAGE.y * .5 + down * unit, 40, PAGE.y - 40))


func _tabs(pen: Look.Stroke) -> void:
	var words := legends()
	for part in 3:
		for i in words[part].size():
			if words[part][i][0] == "":
				continue
			var at := beside(part, i)
			if part == 2:
				pen.text(at + Vector2(0, 7), words[part][i][0], 13, .5)
			else:
				Signs.column(pen, at, words[part][i][0], words[part][i][1])
	pen.flush(_ink, Look.WHITE, 1, 2.5)
	if central:
		# Green corners mark the display that the hand controller works on.
		for corner: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
			var at := corner * PAGE
			var way := Vector2.ONE - corner * 2
			_ink.draw_colored_polygon([at, at + Vector2(way.x * 15, 0), at + Vector2(0, way.y * 15)], Signs.LIME)


func _self_test(pen: Look.Stroke) -> void:
	if awake >= .7:
		_ink.draw_set_transform(FILM.position, 0, FILM.size / PAGE.x)
	super(pen)
	_ink.draw_set_transform(Vector2.ZERO)


## The page behind a point of the bezel, in sides of the glass, or the next one when the point
## lies on the glass. Keys without a word keep the page.
func answer(place: Vector2) -> int:
	var at := (place - Vector2.ONE * .5) * GLASS
	if place.y > 1:
		var column := roundi(at.x / STEP + 2.5)
		return BELOW[column] if column >= 0 and column < BELOW.size() else BLANK
	if place.x >= 0 and place.x <= 1:
		return NEXT if place.y >= 0 else BLANK
	var row := 7 if at.y > (LAST + FIRST + 6 * PITCH) * .5 else roundi((at.y - FIRST) / PITCH)
	if row < 0:
		return BLANK
	var wanted: int = (LEFT if place.x < 0 else BESIDE)[row]
	if wanted == RANGE:
		return RANGE_KEY if page in RANGED or central else BLANK
	return wanted


func _equipment() -> Array:
	return ["JAS 39C", "MISSION COMP", "DISPLAYS", "PS-05/A", "INS + GPS", "DATA LINK", "DFCS"]
