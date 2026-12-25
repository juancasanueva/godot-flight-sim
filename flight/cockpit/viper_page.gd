extends Control
## One multifunction display: a chart or camera layer, and the page drawn over it.
## The pages are those of the F-16; warthog_page.gd has the A-10's.
const Look := preload("res://flight/cockpit/viper_pages/look.gd")
const Radar := preload("res://flight/cockpit/viper_pages/radar.gd")
const Map := preload("res://flight/cockpit/viper_pages/map.gd")
const Stores := preload("res://flight/cockpit/viper_pages/stores.gd")
const Engine_ := preload("res://flight/cockpit/viper_pages/engine.gd")
const Flight := preload("res://flight/cockpit/viper_pages/flight.gd")
const Camera := preload("res://flight/cockpit/viper_pages/camera.gd")
const Pod := preload("res://flight/cockpit/viper_pod.gd")
const Picture := preload("res://flight/cockpit/viper_picture.gd")
const TITLES := ["FCR", "HSD", "SMS", "ENG", "PFD", "TGP"]
const TEST := 2.6 # Seconds of self-test after power up.
enum { FCR, HSD, SMS, ENG, PFD, TGP }
const NEXT := -1 # Stands for the page after this one, where a click has no key,
const BLANK := -2 # and for a key without a legend.
const DIRECT := 200 # Requests from here up name a page to open.

var alarm_frame := Rect2(4, 4, 504, 458) # Around the page while a radar holds the jet.
var alarm_tab := Vector2(256, 444) # The word for a missile in the air.
var back := Look.BACK # Colour of the empty glass.
var see: Picture
var pod: Pod
var page: int = FCR
var titles := TITLES
var map_page: int = HSD
var pod_page: int = TGP
var engine_page: int = ENG
var awake := INF # Seconds since the power came on; negative without power.
var _chart := ColorRect.new()
var _video := TextureRect.new()
var _ink := Control.new()


func _ready() -> void:
	size = Vector2.ONE * Look.SIZE
	clip_contents = true
	_video.texture = pod.view.get_texture()
	_video.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_video.size = size
	_video.material = ShaderMaterial.new()
	_video.material.shader = preload("res://flight/cockpit/viper_infrared.gdshader")
	_chart.material = see.nav.surface.material
	for layer: Control in [_chart, _video, _ink]:
		layer.mouse_filter = MOUSE_FILTER_IGNORE
		add_child(layer)
	_ink.draw.connect(_draw_page)


func turn(steps: int) -> void:
	page = posmod(page + steps, titles.size())


func shown() -> bool:
	return awake > TEST


func refresh() -> void:
	_chart.visible = shown() and page == map_page
	_video.visible = shown() and page == pod_page
	if _chart.visible:
		_lay(_chart)
	if _video.visible:
		_video.material.set_shader_parameter("clock", fposmod(see.now, 10))
		_video.material.set_shader_parameter("lost", float(not pod.sees()))
	_ink.queue_redraw()
	queue_redraw()


# Put the chart picture where the map page wants it.
func _lay(chart: Control) -> void:
	Map.place(chart, see)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color.BLACK if awake < 0 else back)


func _draw_page() -> void:
	if awake < 0:
		return
	var pen := Look.Stroke.new()
	if not shown():
		_self_test(pen)
		return
	_body(pen)
	_tabs(pen)
	_alert(pen)


func _body(pen: Look.Stroke) -> void:
	match page:
		FCR: Radar.draw(_ink, pen, see)
		HSD: Map.draw(_ink, pen, see)
		SMS: Stores.draw(_ink, pen, see)
		ENG: Engine_.draw(_ink, pen, see)
		PFD: Flight.draw(_ink, pen, see)
		TGP: Camera.draw(_ink, pen, see, pod)


# The five buttons below: the current page in the middle, its neighbours beside it.
func _tabs(pen: Look.Stroke) -> void:
	_ink.draw_rect(Rect2(0, 466, Look.SIZE, 46), Look.BACK)
	for i in range(-2, 3):
		var at := Vector2(256 + i * Look.KEYS, 490)
		var title: String = titles[posmod(page + i, titles.size())]
		if i == 0:
			Look.tab(_ink, at, title, 22, Look.GREEN)
		else:
			pen.text(at + Vector2(0, 11), title, 19, .5)
	pen.flush(_ink, Look.GREEN, 1, 2.8)


# Whatever the page shows, a missile matters more.
func _alert(pen: Look.Stroke) -> void:
	if see.warning == 0:
		return
	var launch := see.warning > 1
	if launch and fposmod(see.now, .36) > .24:
		return
	_ink.draw_rect(alarm_frame, Look.RED, false, 8 if launch else 4)
	if launch:
		Look.tab(_ink, alarm_tab, "MISSILE", 28, Look.RED)


func _self_test(pen: Look.Stroke) -> void:
	if awake < .35:
		return
	if awake < .7:
		_ink.draw_rect(Rect2(Vector2.ZERO, size), Color(.35, .8, .55)) # The backlight warms up.
		return
	var lines := _equipment()
	pen.text(Vector2(256, 66), lines.pop_front(), 27, .5)
	pen.flush(_ink, Look.WHITE, 1, 3.2)
	for i in lines.size():
		var since := awake - .8 - i * .22
		if since < 0:
			break
		pen.text(Vector2(70, 140 + i * 46), lines[i], 23)
		if since > .18:
			pen.text(Vector2(440, 140 + i * 46), "OK", 23, 1)
	pen.flush(_ink, Look.GREEN, 1, 3)
	var rail := Rect2(70, 416, 372, 22)
	_ink.draw_rect(Rect2(rail.position, Vector2(rail.size.x * clampf((awake - .7) / (TEST - .7), 0, 1), rail.size.y)), Look.GREEN)
	pen.box(rail)
	pen.flush(_ink, Look.GREEN, 1, 2.6)


# The jet and the computers that report at power up.
func _equipment() -> Array:
	return ["F-16C  BLOCK 50", "MMC", "FCR", "INS", "SMS", "DATA LINK", "ENGINE"]
