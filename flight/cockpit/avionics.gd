extends Control
## North-up moving chart, with a heading-up radar at the same metres per pixel.
const Bay := preload("res://scenery/bay.gd")
const Field := preload("res://scenery/airport/field.gd")
const Deck := preload("res://flight/deck.gd")
const City := preload("res://scenery/sf/landmarks/reserves.gd")
const RADIUS := 37.0
const CYAN := Color("71e4ff")
const GOLD := Color("ffcb51")
const INK := Color("051320")
const COURSE := Color("ff96ef")

var surface := ColorRect.new()
var overlay := Control.new()
var center := Vector2.ZERO
var yaw := 0.0
var km := 10
var traffic := PackedVector2Array()
var escorts := PackedVector2Array()
var targets := {}
var selected := -1
var radar := false
var sweep := 0.0
var armed := false
var route := PackedVector2Array()
var guidance := ""

func _ready() -> void:
	# Clip both layers to the UV island. Beyond the survey, leave the dark
	# glass exposed rather than stretching the edge texels into false land.
	clip_contents = true
	size = Vector2(134, 83)
	for layer in [self, surface, overlay]:
		layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://flight/activity/basemap.gdshader")
	mat.set_shader_parameter("bay", Bay.BAY)
	mat.set_shader_parameter("peninsula", preload("res://scenery/airport/peninsula.jpg"))
	mat.set_shader_parameter("north_height", Bay.RELIEF)
	mat.set_shader_parameter("south_height", Bay.SOUTH)
	mat.set_shader_parameter("bounds", Vector4(0, 0, 1, 1.4))
	surface.material = mat
	add_child(surface)
	add_child(overlay)
	overlay.draw.connect(_chart)
	hide()

var regional_fields: Array = []
var bounds := Rect2(-Bay.ORIGIN, Vector2(1,1.4) * Bay.SPAN)

func flat(point: Vector3) -> Vector2:
	return Vector2(point.x, point.z)

func project(point: Vector2) -> Vector2:
	return size * .5 + (point - center) * (RADIUS / (km * 1000.0))

func sync(game: Node, powered: bool, radar_on: bool, range_km: int) -> void:
	visible = powered
	armed = powered and game.cannon.armed
	radar = powered and radar_on
	traffic.clear()
	escorts.clear()
	targets.clear()
	selected = -1
	if not powered:
		return
	center = flat(game.plane.position)
	yaw = game.plane.yaw
	km = range_km
	if game.get("regional_city") and regional_fields.is_empty():
		regional_fields = game.regional_fields
		bounds = game.flight_bounds
		surface.material.set_shader_parameter("bay", game.bay.map_texture)
		surface.material.set_shader_parameter("north_height", game.bay.elevation)
		surface.material.set_shader_parameter("bounds", Vector4(0,0,1,1))
	surface.position = project(bounds.position)
	surface.size = bounds.size * (RADIUS / (km * 1000.0))
	_route(game)
	overlay.queue_redraw()
	if not radar:
		return
	sweep = fposmod(game.clock * PI, TAU)
	for jet in game.life.flights.get_children():
		_plot(jet, traffic)
	for craft in game.life.helicopters:
		_plot(craft, traffic)
	_plot(game.airport.coastal, traffic)
	for jet in game.formation.wingmen.jets:
		_plot(jet, escorts)
	var field = game.cannon.training
	if field.visible:
		for i in field.targets.size():
			var target = field.targets[i]
			if not target.visible or target.destroyed <= game.cannon.rounds.elapsed:
				continue
			var point := _bearing(target.global_transform * target.lock_center)
			if point.length() <= RADIUS:
				targets[i] = point
		var lock: int = game.cannon.sight.targets.locked
		if armed and targets.has(lock):
			selected = lock

func _bearing(point: Vector3) -> Vector2:
	return (project(flat(point)) - size * .5).rotated(yaw)

func _plot(jet: Node3D, contacts: PackedVector2Array) -> void:
	if jet.is_visible_in_tree():
		var point := _bearing(jet.global_position)
		if point.length() <= RADIUS:
			contacts.append(point)

func _route(game: Node) -> void:
	route.clear()
	guidance = ""
	var gates: Array = game.book.points()
	if game.book.gate < gates.size():
		guidance = "G%d" % (game.book.gate + 1)
		for i in range(game.book.gate, gates.size()):
			route.append(flat(gates[i]))
	elif game.runway.arrival and not game.book.finished:
		guidance = game.runway.code
		route.append(game.runway.threshold + game.runway.axis * 240)
	elif regional_fields.is_empty() and game.route == game.RECOVERY and not game.deck.landed:
		guidance = "CV"
		route.append(flat(Deck.CENTER) + Vector2(game.deck.lane(Deck.AIM), Deck.AIM))
	if not route.is_empty():
		var delta := route[0] - center
		guidance += " %03d°" % wrapi(roundi(rad_to_deg(atan2(delta.x, -delta.y))), 0, 360)

func _text(at: Vector2, text: String, tint: Color) -> void:
	var font: Font = get_parent().face
	overlay.draw_string_outline(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, 4, INK)
	overlay.draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, tint)

## Every named place on the chart, and every runway as a pair of ends.
func places() -> Dictionary:
	var named := {}
	if regional_fields.is_empty():
		named = {"GG": Vector2.ZERO, "SF": City.frame("OraclePark").origin, "SFO": Field.STRIPS[0][0],
			"CV": flat(Deck.CENTER)}
	for site in _sites():
		named[site.code] = site.strips[0][0]
	return named

func runways() -> Array:
	var strips: Array = Field.STRIPS.duplicate() if regional_fields.is_empty() else []
	for site in _sites():
		strips.append_array(site.strips)
	return strips

func _sites() -> Array:
	return preload("res://scenery/airport/sites.gd").FIELDS if regional_fields.is_empty() else regional_fields

func _chart() -> void:
	for strip in runways():
		overlay.draw_line(project(strip[0]), project(strip[1]), Color.WHITE, 2, true)
	if regional_fields.is_empty():
		var gate := Vector2.DOWN.rotated(-.10) * 1360
		overlay.draw_line(project(-gate), project(gate), GOLD, 2, true)
	var locations := places()
	for name_tag in locations:
		var point := project(locations[name_tag])
		overlay.draw_circle(point, 2.5, CYAN)
		if km <= 10 or name_tag != "GG":
			_text(point + Vector2(3, -3), name_tag, CYAN)
	var here := size * .5
	var last := here
	for waypoint in route:
		var p := project(waypoint)
		overlay.draw_line(last, p, COURSE, 2, true)
		overlay.draw_circle(p, 3, COURSE)
		last = p
	if not route.is_empty():
		overlay.draw_arc(project(route[0]), 6, 0, TAU, 16, Color.WHITE, 2, true)
		_text(Vector2(68, 13), guidance, COURSE)
	else:
		_text(Vector2(86, 13), "%d km" % km, Color.WHITE)
	_text(Vector2(4, 13), "↑N", CYAN)
	var nose := Vector2.UP.rotated(-yaw)
	var wing := nose.orthogonal() * 6
	var tail := here - nose * 6
	overlay.draw_colored_polygon([here + nose * 9, tail + wing, here - nose * 3, tail - wing], GOLD)
