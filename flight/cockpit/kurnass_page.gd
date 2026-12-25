extends "res://flight/cockpit/viper_page.gd"
## The F-4E's radar scope, a round tube that only glows green: targets ahead by bearing and range,
## the ground as the antenna paints it, or the picture of the camera pod and of guided weapons.
const Search := preload("res://flight/cockpit/kurnass_pages/search.gd")
const Ground := preload("res://flight/cockpit/kurnass_pages/ground.gd")
const Sector := preload("res://flight/cockpit/strike_pages/sector.gd")
enum { RADAR, MAP, TV }
const NAMES := ["RADAR", "MAP", "TV"]
const TUBE := .7 # Share of the round tube that a square page fills.

var _sector := Sector.new()
var _fan := ColorRect.new()


func _init() -> void:
	titles = NAMES
	map_page = -1 # No moving map.
	pod_page = TV
	engine_page = RADAR # The engines have dials of their own.


func _ready() -> void:
	super()
	pod.part = TUBE
	_video.material.set_shader_parameter("level", .42) # Symbols have to stand out from one colour.
	_fan.size = size
	_fan.mouse_filter = MOUSE_FILTER_IGNORE
	_fan.material = ShaderMaterial.new()
	_fan.material.shader = preload("res://flight/cockpit/strike_pages/fan.gdshader")
	_fan.material.set_shader_parameter("echoes", _sector.texture)
	_fan.material.set_shader_parameter("apex", Ground.APEX)
	_fan.material.set_shader_parameter("radius", Ground.RADIUS)
	add_child(_fan)
	move_child(_fan, 0)


func refresh() -> void:
	super()
	_fan.visible = shown() and page == MAP and see.nav.radar
	if _fan.visible and see.ground.is_valid():
		_sector.sweep(3, see.position, see.heading, see.nav.km * 1000.0, see.ground)
		_fan.material.set_shader_parameter("beam", _sector.beam())


func _body(pen: Look.Stroke) -> void:
	match page:
		RADAR: Search.show(_ink, pen, see)
		MAP: Ground.show(_ink, pen, see)
		TV:
			_ink.draw_set_transform(Vector2.ONE * (1 - TUBE) * .5 * Look.SIZE, 0, Vector2.ONE * TUBE)
			Camera.draw(_ink, pen, see, pod)
			_ink.draw_set_transform(Vector2.ZERO)


func _tabs(_pen: Look.Stroke) -> void:
	pass


func _alert(_pen: Look.Stroke) -> void:
	pass


# The tube warms up, and the test pattern stays for a moment.
func _self_test(pen: Look.Stroke) -> void:
	if awake < .7:
		return
	var light := clampf((awake - .7) * 1.6, 0, 1)
	Search.grid(pen)
	pen.flush(_ink, Color(Look.GREEN, light), 1, 3)
	for radius in [120, 200]:
		pen.arc(Vector2(256, 256), radius, 0, TAU, 60)
	pen.text(Vector2(256, 268), "TEST", 30, .5)
	pen.flush(_ink, Color(Look.WHITE, light), 1, 3)
