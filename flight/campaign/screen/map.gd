extends Control
## The map of the theatre: relief, front, units, flights and routes, with the wheel to come
## closer and the mouse to move it. What stands still is drawn once per scale and only
## carried along; what moves are nodes of their own.
const Look := preload("res://flight/campaign/screen/look.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
const Ways := preload("res://flight/campaign/screen/ways.gd")
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Front := preload("res://flight/campaign/front.gd")
const HOME := "res://flight/campaign/screen/relief/"
const NEAR := Vector4(-12999.81, -20007.22, 43006.17, 57995.68) # As relief/bake.py made them.
const WIDE := Vector4(-69984.11, -39993.24, 156023.78, 99990.47)
const STREETS := Vector4(-11354.435, -19644.94, 38643.66, 54101.12) # As in scenery/region/glow.gdshaderinc.
const CLOSEST := 5.0 # Metres per unit.
const RETRACE := 240.0 # Seconds of war between two looks at the front.
const LAYERS := {"tint": "Ground held", "front": "Front line", "ways": "Roads", "names": "Names", "ground": "Ground units", "defences": "Air defences",
	"reach": "Reach of missiles", "flights": "Flights", "routes": "Routes"}

signal picked(what: String, id: int) ## "flight", "place", "unit", "point" in the air, or "" for the open field.
signal dragged(point: int, at: Vector2) ## A turning point of the route in amber.
signal dropped

var war: War
var front := Front.new()
var fronts := 0 ## How often the front has been traced.
var center := Theatre.BOUNDS.get_center()
var metres := 80.0 ## Per unit of the screen,
var aim := 80.0 ## and where the wheel wants it.
var selected := 0
var planned: Array = [] ## The way of a mission that is only a thought yet.
var shown := {}
var grain := 1.0 ## Size of the symbols: a little smaller when all of them are in view.
var still := false ## Without units and flights, and deaf to the mouse.
var leg := 0 ## In the air the point that the player flies to,
var ship := Vector2.ZERO ## where the jet is,
var course := 0.0 ## and its heading.
var margins := Vector4(20, 20, 20, 20) # What lies over the map: left, top, right, bottom.

var ground := ColorRect.new()
var board := Control.new()
var land := preload("res://flight/campaign/screen/map_ground.gd").new()
var units := preload("res://flight/campaign/screen/map_units.gd").new()
var names := preload("res://flight/campaign/screen/map_names.gd").new()
var air := preload("res://flight/campaign/screen/map_air.gd").new()
var tag := preload("res://flight/campaign/screen/tag.gd").new()

var _anchor := Vector2.ZERO # The wheel turns around this point of the control.
var _grip := Vector2.INF
var _moved := false
var _point := -1
var _job := -1
var _coming: Front
var _sides: ImageTexture
var _traced := -INF
var _changed := -1
var _fit := true # Until the player moves the map it shows everything.


func _init() -> void:
	clip_contents = true
	mouse_default_cursor_shape = Control.CURSOR_ARROW
	for layer in LAYERS:
		shown[layer] = true
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://flight/campaign/screen/relief.gdshader")
	for part in ["near", "near_coast", "wide", "wide_coast"]:
		paint.set_shader_parameter(part, load(HOME + part + ".png"))
	paint.set_shader_parameter("streets", load("res://scenery/region/glow.png"))
	paint.set_shader_parameter("near_rect", NEAR)
	paint.set_shader_parameter("wide_rect", WIDE)
	paint.set_shader_parameter("street_rect", STREETS)
	var cells := Vector2(Front.SIZE) * Front.CELL
	var corner := Theatre.BOUNDS.position - Vector2.ONE * Front.CELL * .5
	paint.set_shader_parameter("front_rect", Vector4(corner.x, corner.y, cells.x, cells.y))
	paint.set_shader_parameter("tint", 0.0)
	ground.material = paint
	ground.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(ground)
	board.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(board)
	for layer in [land, units, names, air]:
		layer.map = self
		board.add_child(layer)
	tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(tag)
	resized.connect(_resized)
	mouse_exited.connect(func(): tag.show_lines([], Vector2.ZERO))


func _exit_tree() -> void:
	if _job != -1:
		WorkerThreadPool.wait_for_task_completion(_job)
		_job = -1


func show_war(new: War) -> void:
	war = new
	selected = 0
	planned = []
	_traced = -INF
	_changed = -1
	units.clear()
	air.clear()
	whole(true)
	refresh()


# -- Where things are -----------------------------------------------------------------

## Of a point of the world, in this control.
func on_map(at: Vector2) -> Vector2:
	return board.position + at / metres


func to_world(at: Vector2) -> Vector2:
	return (at - board.position) * metres


func _resized() -> void:
	ground.size = size
	if _fit:
		whole(true)
	else:
		_place()


## The front and everything around it.
func whole(at_once := false) -> void:
	_fit = true
	var all := Rect2(-9200, -15200, 35600, 50200)
	look(all, at_once)


func look(area: Rect2, at_once := false) -> void:
	var room := Vector2(size.x - margins.x - margins.z, size.y - margins.y - margins.w).max(Vector2.ONE * 50)
	aim = maxf(maxf(area.size.x / room.x, area.size.y / room.y), CLOSEST)
	var shift := Vector2(margins.x - margins.z, margins.y - margins.w) * .5
	_target = area.get_center() - shift * aim
	_anchor = size * .5
	if at_once or not is_inside_tree():
		metres = aim
		center = _target
		_target = Vector2.INF
		_scaled()


## Brings a point into view, and closer if it is far away.
func go_to(at: Vector2, near := 0.0) -> void:
	_fit = false
	_target = at
	_anchor = size * .5
	if near:
		aim = minf(aim, near)


## A route, whole.
func show_route(route: Array, at_once := false) -> void:
	if route.is_empty():
		return
	var area := Rect2(route[0].at, Vector2.ZERO)
	for point in route:
		area = area.expand(point.at)
	_fit = false
	look(area.grow(3500), at_once)


var _target := Vector2.INF


func _place() -> void:
	board.position = (size * .5 - center / metres).round()
	var paint: ShaderMaterial = ground.material
	paint.set_shader_parameter("center", center)
	paint.set_shader_parameter("extent", size)
	paint.set_shader_parameter("scale", metres)


# Another scale: symbols keep their size, so that everything finds its place anew.
func _scaled() -> void:
	_place()
	arrange()


func arrange() -> void:
	if war == null:
		return
	grain = clampf(remap(metres, 25, 75, 1.0, .8), .8, 1.0)
	names.begin()
	air.claim(names.room)
	units.arrange(names.room)
	names.arrange()
	land.arrange()
	if metres != air.scaled:
		air.queue_redraw()


# -- Time -----------------------------------------------------------------------------

## The war has gone on: units, news and flights as they are now.
func refresh() -> void:
	if war == null:
		return
	units.refresh()
	air.refresh()
	arrange()
	_trace()


func _process(delta: float) -> void:
	if war == null or not is_visible_in_tree():
		return
	var turned := false
	if absf(aim - metres) > metres * .002:
		var under := to_world(_anchor)
		metres = lerpf(metres, aim, 1 - exp(-14 * delta))
		if absf(aim - metres) <= metres * .002:
			metres = aim
		if _target == Vector2.INF:
			center = _kept(under - (_anchor - size * .5) * metres)
		turned = true
	if _target != Vector2.INF:
		center = center.lerp(_target, 1 - exp(-9 * delta))
		if center.distance_to(_target) < metres * .5:
			center = _target
			_target = Vector2.INF
		if not turned:
			_place()
	if turned:
		_scaled()
	if _job != -1 and WorkerThreadPool.is_task_completed(_job):
		WorkerThreadPool.wait_for_task_completion(_job)
		_job = -1
		_publish()
	units.move(delta)
	air.move(delta)
	_trace()


func _kept(at: Vector2) -> Vector2:
	return at.clamp(Theatre.BOUNDS.position, Theatre.BOUNDS.end)


# The front takes a while to find, so somebody else does it from a copy of the board.
func _trace() -> void:
	if _job != -1 or war.changed == _changed and war.clock - _traced < RETRACE and war.clock >= _traced:
		return
	_changed = war.changed
	_traced = war.clock
	var copy := Board.new()
	for site in war.places:
		copy.places.append({"side": site.side})
	for unit in war.battalions:
		copy.battalions.append({"next": unit.next, "side": unit.side, "spot": war.spot(unit)})
	_coming = Front.new()
	_job = WorkerThreadPool.add_task(_coming.trace.bind(copy))


class Board:
	var places := []
	var battalions := []

	func spot(unit: Dictionary) -> Vector2:
		return unit.spot


func _publish() -> void:
	front = _coming
	fronts += 1
	var paint: ShaderMaterial = ground.material
	if _sides: # The picture stays the same one: a new one now and then costs a frame.
		_sides.update(front.image)
	else:
		_sides = ImageTexture.create_from_image(front.image)
		paint.set_shader_parameter("front", _sides)
	paint.set_shader_parameter("tint", 1.0 if shown.tint else 0.0)
	land.queue_redraw.call_deferred()


func toggle(layer: String, on: bool) -> void:
	shown[layer] = on
	(ground.material as ShaderMaterial).set_shader_parameter("tint", 1.0 if shown.tint and fronts else 0.0)
	refresh()


# -- The mouse ------------------------------------------------------------------------

func _gui_input(event: InputEvent) -> void:
	if war == null:
		return
	if event is InputEventMouseButton:
		accept_event()
		var step: float = {MOUSE_BUTTON_WHEEL_UP: .8, MOUSE_BUTTON_WHEEL_DOWN: 1.25}.get(event.button_index, 0.0)
		if step and event.pressed:
			var farthest := maxf(Theatre.BOUNDS.size.x / size.x, Theatre.BOUNDS.size.y / size.y) * 1.25
			aim = clampf(aim * step, CLOSEST, farthest)
			_anchor = event.position
			_target = Vector2.INF
			_fit = false
		elif event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
			_grip = event.position
			_moved = false
			_point = air.handle_at(event.position - board.position)
		elif event.button_index == MOUSE_BUTTON_LEFT and _grip != Vector2.INF:
			_grip = Vector2.INF
			if _point >= 0:
				if leg and not _moved:
					picked.emit("point", _point)
				else:
					dropped.emit()
				_point = -1
			elif not _moved and not still:
				var hit := _hit(event.position - board.position)
				picked.emit(hit[0], hit[1])
	elif event is InputEventMouseMotion:
		accept_event()
		if _grip == Vector2.INF:
			_hover(event.position)
			return
		if _point >= 0 and (leg == 0 or _moved or event.position.distance_to(_grip) >= 5):
			_moved = true
			dragged.emit(_point, to_world(event.position))
			return
		if _point >= 0 or not _moved and event.position.distance_to(_grip) < 5:
			return
		_moved = true
		_fit = false
		_target = Vector2.INF
		center = _kept(center - (event.position - _grip) * metres)
		_grip = event.position
		tag.show_lines([], Vector2.ZERO)
		_place()


# What lies under a point of the board: the pilot's way, and flights, for they are on top.
func _hit(at: Vector2) -> Array:
	var id: int = air.point_at(at)
	if id > 0:
		return ["point", id]
	id = air.flight_at(at)
	if id:
		return ["flight", id]
	id = units.unit_at(at)
	if id:
		return ["unit", id]
	id = names.place_at(at)
	return ["place", id] if id >= 0 else ["", 0]


func _hover(at: Vector2) -> void:
	if still:
		return
	var here := at - board.position
	if leg == 0 and air.handle_at(here) >= 0:
		mouse_default_cursor_shape = Control.CURSOR_MOVE
		tag.show_lines([["Drag to move this point", Look.AMBER]], at)
		return
	var hit := _hit(here)
	mouse_default_cursor_shape = Control.CURSOR_ARROW if hit[0] == "" else Control.CURSOR_POINTING_HAND
	match hit[0]:
		"point": tag.show_lines(air.about_point(hit[1]), at)
		"flight": tag.show_lines(air.about(hit[1]), at)
		"unit": tag.show_lines(units.about(hit[1]), at)
		"place": tag.show_lines(names.about(hit[1]), at)
		_: tag.show_lines([], at)
