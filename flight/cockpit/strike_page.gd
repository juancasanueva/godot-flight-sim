extends "res://flight/cockpit/viper_page.gd"
## One of the F-15E's three displays. Twenty keys stand around the glass: M, at the lower
## right, brings the menu that lists the pages, and the lower row leads to those used most.
const Attitude := preload("res://flight/cockpit/strike_pages/attitude.gd")
const Arms := preload("res://flight/cockpit/strike_pages/arms.gd")
const Rose := preload("res://flight/cockpit/strike_pages/rose.gd")
const Profile := preload("res://flight/cockpit/strike_pages/profile.gd")
const Chart := preload("res://flight/cockpit/strike_pages/chart.gd")
const Air := preload("res://flight/cockpit/strike_pages/air.gd")
const Ground := preload("res://flight/cockpit/strike_pages/ground.gd")
const Sector := preload("res://flight/cockpit/strike_pages/sector.gd")
const Status := preload("res://flight/cockpit/strike_pages/status.gd")
const NAMES := ["ADI", "ARMT", "HSI", "TF", "TSD", "A/A RDR", "A/G RDR", "TEWS", "TPOD", "ENG", "HUD", "BIT", "MENU"]
enum { ADI, ARMT, HSI, TF, TSD, AIR, GROUND, TEWS, TPOD, ENGINES, HUD, BIT, MENU }
const GAP := 512.0 / 6 # Pixels between the keys.
const LOWER := [AIR, TSD, HSI, ARMT, TPOD]
const SHORT := ["A/A", "TSD", "HSI", "ARMT", "TPOD"]
## Pages of the menu beside the left, right and upper keys; -1 for a key without one.
const SIDES := [[ADI, ARMT, HSI, TF, TSD], [AIR, GROUND, TEWS, TPOD]]
const UPPER := [BIT, -1, ENGINES, HUD, -1]
const RANGED := [HSI, TSD, AIR, GROUND] # Their fifth upper key changes the range.
const RANGE_KEY := 99 # As in station.gd.
const LAST := 4

var mono := false # The tubes beside the up-front controller only show green.
var advises := false # This one spells out the cautions.
var mirror: Texture2D # The head-up display, for the page that repeats it.
var mirror_region: Rect2
var _sector := Sector.new()
var _fan := ColorRect.new()


func _init() -> void:
	titles = NAMES
	map_page = TSD
	pod_page = TPOD
	engine_page = ENGINES
	alarm_frame = Rect2(3, 3, 506, 506)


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
	alarm_tab = Vector2(320, 444) if page == TEWS else Vector2(256, 92) # Clear of the threats and of ARM.
	if _fan.visible and see.nav.radar and see.ground.is_valid():
		_sector.sweep(3, see.position, see.heading, see.nav.km * 1000.0, see.ground)
		_fan.material.set_shader_parameter("beam", _sector.beam())
	_fan.modulate.a = float(see.nav.radar)
	_video.modulate = Color(.5, .5, .5) if mono else Color.WHITE # Symbols have to stand out from one colour.


## The page behind a point of the bezel, in sides of the glass, or the next one when the
## point lies on the glass. Keys without a legend keep the page.
func answer(place: Vector2) -> int:
	var at := (place - Vector2.ONE * .5) * Look.SIZE / GAP
	var column := clampi(roundi(at.x), -2, 2) + 2
	var row := clampi(roundi(at.y), -2, 2) + 2
	if place.y > 1:
		return LOWER[column]
	if place.y < 0:
		if page == MENU:
			return UPPER[column] if UPPER[column] >= 0 else page
		return RANGE_KEY if column == LAST and page in RANGED else page
	if place.x > 1 and row == LAST:
		return MENU
	if place.x >= 0 and place.x <= 1:
		return posmod(page + 1, titles.size())
	var side := 0 if place.x < 0 else 1
	return SIDES[side][row] if page == MENU and row < SIDES[side].size() else page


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
		MENU: _menu(pen)


# The head-up display again, for the crew member who looks down.
func _repeat() -> void:
	if not mirror:
		return
	var wide := Look.SIZE - 8
	var tall := wide * mirror_region.size.y / mirror_region.size.x
	_ink.draw_texture_rect_region(mirror, Rect2(4, 244 - tall * .5, wide, tall), mirror_region)


func _tabs(pen: Look.Stroke) -> void:
	_ink.draw_rect(Rect2(0, 476, Look.SIZE, 36), Color(Look.BACK, .85))
	for i in LOWER.size():
		var at := Vector2(256 + (i - 2) * GAP, 503)
		pen.text(at, SHORT[i], 18, .5)
		if LOWER[i] == page:
			var half := Look.Stroke.width(SHORT[i], 18) * .5 + 7
			pen.box(Rect2(at + Vector2(-half, -24), Vector2(half * 2, 30)))
	pen.text(Vector2(500, 256 + 2 * GAP + 9), "M", 20, 1)
	if page in RANGED:
		var at := Vector2(256 + 2 * GAP, 24)
		pen.text(at, "RNG %d" % see.nav.km, 18, .5)
		pen.path([at + Vector2(-8, 7), at + Vector2(8, 7), at + Vector2(0, 15)], true)
	pen.flush(_ink, Look.GREEN, 1, 2.8)


func _alert(pen: Look.Stroke) -> void:
	if advises and page != MENU:
		Status.cautions(_ink, pen, see)
	super(pen)


func _menu(pen: Look.Stroke) -> void:
	for side in 2:
		for row: int in SIDES[side].size():
			var x := 14.0 if side == 0 else Look.SIZE - 14
			pen.text(Vector2(x, 256 + (row - 2) * GAP + 11), titles[SIDES[side][row]], 23, side)
	for i in UPPER.size():
		if UPPER[i] >= 0:
			pen.text(Vector2(256 + (i - 2) * GAP, 34), titles[UPPER[i]], 23, .5)
	pen.flush(_ink, Look.GREEN, 1, 3.2)
	pen.text(Vector2(256, 222), "F-15E", 32, .5)
	pen.text(Vector2(256, 268), "%02d:%02d" % [int(see.hour), int(see.hour * 60) % 60], 30, .5)
	pen.flush(_ink, Look.WHITE, 1, 3.6)
	pen.text(Vector2(256, 316), "FUEL %d" % (roundi(see.systems.fuel / 10) * 10), 20, .5)
	pen.flush(_ink, Look.CYAN, 1, 2.8)


func _equipment() -> Array:
	return ["F-15E  STRIKE EAGLE", "CENTRAL COMPUTER", "AN/APG-70", "INS + GPS", "PACS", "TEWS", "ENGINES"]
