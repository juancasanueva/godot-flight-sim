extends "res://flight/cockpit/viper_page.gd"
## The square radar display of the Mirage 2000, which only glows green: the air ahead by bearing and
## range (RDR), the situation around the jet (SIT) and the ground as the antenna paints it (SOL).
const Scan := preload("res://flight/cockpit/mirage_pages/scan.gd")
const Air := preload("res://flight/cockpit/mirage_pages/air.gd")
const Around := preload("res://flight/cockpit/mirage_pages/around.gd")
const Ground := preload("res://flight/cockpit/mirage_pages/ground.gd")
const Sector := preload("res://flight/cockpit/strike_pages/sector.gd")
enum { RDR, SIT, SOL }
const NAMES := ["RDR", "SIT", "SOL"]

var _sector := Sector.new()
var _fan := ColorRect.new()


func _init() -> void:
	titles = NAMES
	map_page = -1 # No moving map,
	pod_page = -1 # no camera,
	engine_page = RDR # and the engine has dials of its own.


func _ready() -> void:
	super()
	_fan.size = size
	_fan.mouse_filter = MOUSE_FILTER_IGNORE
	_fan.material = ShaderMaterial.new()
	_fan.material.shader = preload("res://flight/cockpit/strike_pages/fan.gdshader")
	_fan.material.set_shader_parameter("echoes", _sector.texture)
	_fan.material.set_shader_parameter("apex", Scan.APEX)
	_fan.material.set_shader_parameter("radius", Scan.RADIUS)
	add_child(_fan)
	move_child(_fan, 0)


func refresh() -> void:
	super()
	_fan.visible = shown() and page == SOL and see.nav.radar
	if _fan.visible and see.ground.is_valid():
		_sector.sweep(3, see.position, see.heading, see.nav.km * 1000.0, see.ground)
		_fan.material.set_shader_parameter("beam", _sector.beam())


func _body(pen: Look.Stroke) -> void:
	match page:
		RDR: Air.show(_ink, pen, see)
		SIT: Around.show(_ink, pen, see)
		SOL: Ground.show(_ink, pen, see)


func _tabs(_pen: Look.Stroke) -> void:
	pass


func _alert(_pen: Look.Stroke) -> void:
	pass


# The tube warms up behind its test pattern: the frame of the scan, a square and all the figures.
func _self_test(pen: Look.Stroke) -> void:
	if awake < .7:
		return
	var light := clampf((awake - .7) * 1.6, 0, 1)
	Scan.arcs(pen)
	pen.box(Rect2(20, 20, 472, 472))
	pen.flush(_ink, Color(Look.GREEN, light), 1, 3)
	pen.text(Vector2(256, 252), "TEST", 40, .5)
	pen.text(Vector2(256, 300), "0123456789", 24, .5)
	pen.flush(_ink, Color(Look.WHITE, light), 1, 3.4)
