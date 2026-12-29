extends "res://flight/cockpit/viper_page.gd"
## One of the Rafale's two side displays, which take touches. The words along the top lead to the
## rose, the stores, the systems and the camera; the blue ones below lead from one system to the next.
const Signs := preload("res://flight/cockpit/rafale_pages/signs.gd")
const Compass := preload("res://flight/cockpit/rafale_pages/compass.gd")
const Wings := preload("res://flight/cockpit/rafale_pages/stores.gd")
const Plant := preload("res://flight/cockpit/rafale_pages/plant.gd")
enum { COMPASS, STORES, ENGINE, MISC, HYDRO, FUEL, WARNINGS, SENSOR }
const NAMES := ["HSI", "STO", "ENG", "MISC", "HYDR", "FUEL", "WDNS", "SNSR"]
const SYSTEMS := [ENGINE, MISC, HYDRO, FUEL, WARNINGS] # The blue words, from the left.
const TOP := 46.0 # Height of the row above, in pixels,
const FOOT := 458.0 # and where the lower one begins.
const WORDS := 484.0 # The housing hides what lies below this line.
const FILM := Rect2(38, 46, 436, 436) # The picture of the camera.

var _system := ENGINE # The one that SYS brings back.


func _init() -> void:
	titles = NAMES
	map_page = -1 # The map lies on the display in the middle.
	pod_page = SENSOR
	engine_page = ENGINE
	back = Signs.NIGHT
	alarm_frame = Rect2(3, 3, 506, 486)
	alarm_tab = Vector2(256, 66)


func _ready() -> void:
	super()
	_video.position = FILM.position
	_video.scale = FILM.size / _video.size


func _body(pen: Look.Stroke) -> void:
	if page in SYSTEMS:
		_system = page
	match page:
		COMPASS: Compass.show(_ink, pen, see)
		STORES: Wings.show(_ink, pen, see)
		ENGINE: Plant.engines(_ink, pen, see)
		MISC: Plant.misc(_ink, pen, see)
		HYDRO: Plant.hydraulics(_ink, pen, see)
		FUEL: Plant.fuel(_ink, pen, see)
		WARNINGS: Plant.warnings(_ink, pen, see)
		SENSOR:
			_ink.draw_set_transform(FILM.position, 0, FILM.size / Look.SIZE)
			Camera.draw(_ink, pen, see, pod)
			_ink.draw_set_transform(Vector2.ZERO)


## The words along the top: what they say, the page they open and whether it is in force.
func menu() -> Array:
	return [["HSI", COMPASS, page == COMPASS], ["STO", STORES, page == STORES], ["SYS", _system, page in SYSTEMS], ["SNSR", SENSOR, page == SENSOR]]


func _tabs(pen: Look.Stroke) -> void:
	var words := menu()
	for i in words.size():
		Signs.key(_ink, pen, Rect2(12 + i * 124, 10, 116, 28), words[i][0], words[i][2], 17)
	if page not in SYSTEMS:
		return
	for i in SYSTEMS.size():
		if SYSTEMS[i] != page: # The word of the page itself gives way.
			pen.text(Vector2(64 + i * 96, WORDS), titles[SYSTEMS[i]], 19, .5)
	pen.flush(_ink, Signs.MENU, 1, 2.8)
	if page != WARNINGS and (see.systems as Signs.Systems).messages().any(func(row) -> bool: return row[1] < 2) and Signs.flash(see, 1.0):
		Signs.say(_ink, pen, Vector2(64 + 4 * 96, WORDS), titles[WARNINGS], 19, Signs.AMBER, .5)


## The page behind a point of the glass, in its sides, or the next one where no word stands.
func answer(place: Vector2) -> int:
	var at := place * Look.SIZE
	if page in SYSTEMS:
		_system = page
	if at.y < TOP:
		return menu()[clampi(int((at.x - 8) / 124), 0, 3)][1]
	if page in SYSTEMS and at.y > FOOT:
		var column := roundi((at.x - 64) / 96)
		return SYSTEMS[clampi(column, 0, SYSTEMS.size() - 1)]
	return NEXT


func _equipment() -> Array:
	return ["RAFALE M", "MISSION COMP", "RBE2", "FRONT OPTICS", "INS + GPS", "STORES", "ENGINES"]
