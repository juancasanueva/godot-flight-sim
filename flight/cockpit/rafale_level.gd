extends "res://flight/cockpit/viper_page.gd"
## The Rafale's display in the middle, just below the head-up one, where the eyes need not focus anew.
## It keeps to the tactical picture; its keys choose what that shows. PIC puts the camera there.
const Situation := preload("res://flight/cockpit/rafale_pages/situation.gd")
const Signs := preload("res://flight/cockpit/rafale_pages/signs.gd")
const Ground := preload("res://flight/cockpit/gripen_chart.gdshader")
enum { SITUATION, PICTURE }
const PAGE := Situation.PAGE
const RANGE_KEY := 99 # As in station.gd.
const FILM := Rect2(104, 90, 560, 560) # The picture of the camera.
const FOOT := 720.0 # Where the word for a missile in the air covers nothing.

## What the keys have switched on.
var layers := {"TD": true, "EW": true, "SRV": true, "MAP": false, "FPL": true, "ZON": true, "MIS": false, "WDE": false}
var _ground := ShaderMaterial.new()


func _init() -> void:
	titles = ["SIT", "PIC"]
	map_page = SITUATION
	pod_page = PICTURE
	engine_page = SITUATION
	back = Signs.NIGHT


func _ready() -> void:
	super()
	size = PAGE
	_video.position = FILM.position
	_video.scale = FILM.size / _video.size
	_ground.shader = Ground
	_chart.material = _ground


## Press one of the keys at the edges.
func press(index: int) -> void:
	var title: String = Situation.EDGE_KEYS[index]
	if title == "PIC":
		page = PICTURE if page == SITUATION else SITUATION
	elif layers.has(title):
		layers[title] = not layers[title]
		page = SITUATION


## The key behind a point of the glass, in its sides.
func answer(place: Vector2) -> int:
	var index := Situation.hit(place * PAGE)
	if index < 0:
		return BLANK
	return RANGE_KEY if Situation.EDGE_KEYS[index] == "RNG" else index


# The survey of the city arrives with its scene. As a map it has colours; without it the shore alone
# shows, as the radar paints it.
func _lay(chart: Control) -> void:
	var survey: ShaderMaterial = see.nav.surface.material
	for title in ["bay", "peninsula", "north_height", "south_height", "bounds"]:
		var here: Variant = survey.get_shader_parameter(title)
		if not is_same(here, _ground.get_shader_parameter(title)):
			_ground.set_shader_parameter(title, here)
	_ground.set_shader_parameter("radar", float(not layers.MAP))
	var middle := Situation.middle(layers)
	Situation.place(chart, see, middle[0], middle[1])


func _body(pen: Look.Stroke) -> void:
	if page == SITUATION:
		alarm_tab = Vector2(PAGE.x * .5, 118)
		Situation.show(_ink, pen, see, layers)
		return
	alarm_tab = Vector2(PAGE.x * .5, FOOT)
	_ink.draw_set_transform(FILM.position, 0, FILM.size / Look.SIZE)
	Camera.draw(_ink, pen, see, pod)
	_ink.draw_set_transform(Vector2.ZERO)
	Signs.say(_ink, pen, Vector2(26, 42), "OPTICS", 23, Signs.YELLOW)
	Signs.say(_ink, pen, Vector2(384, 42), "%03d" % Look.degrees(see.heading), 26, Signs.PAPER, .5)
	Signs.say(_ink, pen, Vector2(742, 42), "%d KT" % see.panel.speed_kt, 23, Signs.YELLOW, 1)
	Situation.keys(_ink, pen, see, {"PIC": true})


# Its keys stand on the glass and are part of the page.
func _tabs(_pen: Look.Stroke) -> void:
	pass


# The frame follows the glass, which narrows downward.
func _alert(_pen: Look.Stroke) -> void:
	if see.warning == 0:
		return
	var launch := see.warning > 1
	if launch and fposmod(see.now, .36) > .24:
		return
	var frame := PackedVector2Array()
	for corner: Vector2 in [Vector2(-1, 5), Vector2(1, 5), Vector2(1, PAGE.y - 5), Vector2(-1, PAGE.y - 5), Vector2(-1, 5)]:
		frame.append(Vector2(PAGE.x * .5 + corner.x * (Situation.half(corner.y) - 5), corner.y))
	_ink.draw_polyline(frame, Look.RED, 8 if launch else 4)
	if launch:
		Look.tab(_ink, alarm_tab, "MISSILE", 28, Look.RED)


func _self_test(pen: Look.Stroke) -> void:
	if awake >= .7:
		_ink.draw_set_transform(Vector2(128, 120))
	super(pen)
	_ink.draw_set_transform(Vector2.ZERO)


func _equipment() -> Array:
	return ["HEAD LEVEL DISPLAY", "SYMBOLS", "TERRAIN MODEL", "TRACK FUSION", "DATA LINK", "SELF PROTECTION", "SIDE VIEW"]
