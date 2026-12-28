extends Control
## What hard flying does to the pilot in the realistic model: sight that narrows under
## load, the stall horn, and the words for a stall and for the edge of the area.
const Alarms := preload("res://flight/dogfight/alarms.gd")
const Hud := preload("res://flight/hud.gd")
const WARNING := 12.0 # Seconds before the edge.
const RED := Color("ff5a45")

var veil := ColorRect.new()
var shade := ShaderMaterial.new()
var horn := AudioStreamPlayer.new()
var message := ""
var _bold := FontVariation.new()
var _clock := 0.0
var _slow := 0.0 # Seconds near the stall: a moment of it is no news.


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	shade.shader = preload("res://flight/pilot/strain.gdshader")
	veil.material = shade
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	veil.show_behind_parent = true
	add_child(veil)
	veil.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_bold.base_font = ThemeDB.fallback_font
	_bold.variation_embolden = .9
	horn.stream = Alarms.clip(.36, true, func(t: float) -> float:
		return .4 * tanh(2 * sin(TAU * 392 * t)) * smoothstep(0, .012, t) * (1 - smoothstep(.2, .22, t)))
	horn.volume_db = -17
	add_child(horn)
	hide()


func present(game: Node, dt: float) -> void:
	var aero = game.plane.aero
	var live: bool = aero != null and game.state == game.FLYING and not game.cinema.replay and not game.cinema.photo \
		and not game.panel.switches.cold and not game.missions.modal
	visible = live
	if not live:
		quiet()
		return
	_clock += dt
	var dark: float = aero.blackout()
	veil.visible = dark > 0 or aero.redness > 0
	shade.set_shader_parameter("dark", dark)
	shade.set_shader_parameter("red", aero.redness)
	var flying: bool = not game.runway.rolling and not (game.deck.restrained or game.deck.launching or game.deck.arresting or game.deck.landed)
	_slow = _slow + dt if flying and aero.slow else 0.0
	var stalling := _slow > .25
	if stalling != horn.playing:
		if stalling:
			horn.play()
		else:
			horn.stop()
	var text := ""
	if stalling:
		text = "STALL"
	elif flying and to_edge(game) < WARNING:
		text = "TURN BACK    /    %d S TO THE EDGE" % ceili(to_edge(game))
	if game.instruments and not game.profile_view and stalling:
		text = "" # The horn and the shaking say it inside the cockpit.
	if not game.show_hud:
		text = ""
	if text != message or not text.is_empty():
		message = text
		queue_redraw()


## No horn and no words: a menu covers the flight.
func quiet() -> void:
	_slow = 0
	horn.stop()
	hide()


## Seconds until the jet leaves the area on its present course.
func to_edge(game: Node) -> float:
	if game.bay.stream:
		return INF
	var area: Rect2 = game.flight_bounds.grow(game.missions.margin())
	var way: Vector3 = game.plane.path() * game.plane.speed
	var time := INF
	for axis in [[game.plane.position.x, way.x, area.position.x, area.end.x], [game.plane.position.z, way.z, area.position.y, area.end.y]]:
		if absf(axis[1]) > 1:
			time = minf(time, ((axis[3] if axis[1] > 0 else axis[2]) - axis[0]) / axis[1])
	return maxf(time, 0)


func _draw() -> void:
	if message.is_empty() or (message == "STALL" and fposmod(_clock, .5) > .34):
		return
	var px := 30 if message == "STALL" else 20
	var wide := _bold.get_string_size(message, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var at := Vector2((size.x - wide) * .5, size.y * .27)
	draw_string_outline(_bold, at, message, HORIZONTAL_ALIGNMENT_LEFT, -1, px, 6, Color(0, 0, 0, .55))
	draw_string(_bold, at, message, HORIZONTAL_ALIGNMENT_LEFT, -1, px, RED if message == "STALL" else Hud.GOLD)
