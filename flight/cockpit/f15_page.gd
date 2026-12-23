extends "res://flight/cockpit/viper_page.gd"
## One display of an F-15: the pages that the F-15E and the F-15EX share, and their layers.
## strike_page.gd and eagle_page.gd add the legends around the glass.
const Attitude := preload("res://flight/cockpit/strike_pages/attitude.gd")
const Arms := preload("res://flight/cockpit/strike_pages/arms.gd")
const Rose := preload("res://flight/cockpit/strike_pages/rose.gd")
const Profile := preload("res://flight/cockpit/strike_pages/profile.gd")
const Chart := preload("res://flight/cockpit/strike_pages/chart.gd")
const Air := preload("res://flight/cockpit/strike_pages/air.gd")
const Ground := preload("res://flight/cockpit/strike_pages/ground.gd")
const Sector := preload("res://flight/cockpit/strike_pages/sector.gd")
const Status := preload("res://flight/cockpit/strike_pages/status.gd")
enum { ADI, ARMT, HSI, TF, TSD, AIR, GROUND, TEWS, TPOD, ENGINES, HUD, BIT, MENU }
const GAP := 512.0 / 6 # Pixels between the keys.
const RANGED := [HSI, TSD, AIR, GROUND] # Their fifth upper key changes the range.
const RANGE_KEY := 99 # As in station.gd.
const LAST := 4

var mono := false # A tube that only shows green.
var mirror: Texture2D # The head-up display, for the page that repeats it.
var mirror_region: Rect2
var _sector := Sector.new()
var _fan := ColorRect.new()


func _init() -> void:
	map_page = TSD
	pod_page = TPOD
	engine_page = ENGINES


func _ready() -> void:
	super()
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
	_fan.visible = shown() and page == GROUND
	if _fan.visible and see.nav.radar and see.ground.is_valid():
		_sector.sweep(3, see.position, see.heading, see.nav.km * 1000.0, see.ground)
		_fan.material.set_shader_parameter("beam", _sector.beam())
	_fan.modulate.a = float(see.nav.radar)
	_video.modulate = Color(.5, .5, .5) if mono else Color.WHITE # Symbols have to stand out from one colour.


func _lay(chart: Control) -> void:
	Chart.place(chart, see, Chart.HERE, Chart.REACH)


func _body(pen: Look.Stroke) -> void:
	match page:
		ADI: Attitude.show(_ink, pen, see, mono)
		ARMT: Arms.show(_ink, pen, see)
		HSI: Rose.show(_ink, pen, see)
		TF: Profile.show(_ink, pen, see)
		TSD: Chart.show(_ink, pen, see)
		AIR: Air.show(_ink, pen, see)
		GROUND: Ground.show(_ink, pen, see)
		TEWS: Rose.threats(_ink, pen, see)
		TPOD: Camera.draw(_ink, pen, see, pod)
		ENGINES: Status.engines(_ink, pen, see)
		HUD: _repeat()
		BIT: Status.tests(_ink, pen, see)


# The head-up display again, for the crew member who looks down.
func _repeat() -> void:
	if not mirror:
		return
	var wide := Look.SIZE - 8
	var tall := wide * mirror_region.size.y / mirror_region.size.x
	_ink.draw_texture_rect_region(mirror, Rect2(4, 244 - tall * .5, wide, tall), mirror_region)
