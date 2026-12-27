extends Control
## The map for the pilot in the air: where the jet is, the way ahead, the front and all that
## is known. The flight waits meanwhile. A click on a point of the route makes it the next
## one, and the turns ahead can be dragged. Orders are given on the ground.
const Look := preload("res://flight/campaign/screen/look.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
const Ways := preload("res://flight/campaign/screen/ways.gd")
const Map := preload("res://flight/campaign/screen/map.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const War := preload("res://flight/campaign/war.gd")
const TOP := 56.0
const LOW := 44.0

signal steered(point: int) ## The next point of the route from now on.
signal left

var war: War
var flight: Pieces.Flight
var key := KEY_M ## Opens and closes the map.
var map := Map.new()
var layers := preload("res://flight/campaign/screen/layers.gd").new()
var ruler := preload("res://flight/campaign/screen/ruler.gd").new()
var back := Look.button("Back to the jet", "Primary")
var _buttons := VBoxContainer.new()


func _init() -> void:
	ruler.map = map
	for part: Control in [map, ruler, _buttons, layers, back]:
		add_child(part)
	_buttons.add_theme_constant_override("separation", 6)
	for row in [["Layers", func(): layers.visible = not layers.visible], ["My jet", func(): map.go_to(map.ship, 34)],
			["My route", show_way], ["Whole theatre", func(): map.whole()]]:
		var button := Look.button(row[0])
		button.custom_minimum_size = Vector2(132, 36)
		button.pressed.connect(row[1])
		_buttons.add_child(button)
	layers.toggled.connect(map.toggle)
	back.pressed.connect(func(): left.emit())
	map.picked.connect(func(what: String, id: int):
		if what == "point":
			pick(id))
	map.dragged.connect(func(i: int, at: Vector2):
		Ways.bend(flight, i, at, map.leg)
		_changed())
	resized.connect(_layout)


## Where the jet is and heads, the point it flies to, and the key that brought the pilot here.
func open(new_war: War, new: Pieces.Flight, at: Vector2, course: float, leg: int, closes: Key) -> void:
	war = new_war
	flight = new
	key = closes
	layers.hide()
	map.ship = at
	map.course = course
	map.leg = clampi(leg, 1, flight.route.size() - 1)
	map.show_war(war)
	map.selected = flight.id
	map.refresh()
	show_way()
	_layout()


## What is still to be flown.
func show_way() -> void:
	map.show_route(flight.route.slice(map.leg) + [{"at": map.ship}], true)


func pick(point: int) -> void:
	map.leg = clampi(point, 1, flight.route.size() - 1)
	steered.emit(map.leg)
	_changed()


## The next point, and after the last one the first again.
func step(by: int) -> void:
	pick(wrapi(map.leg + by, 1, flight.route.size()))


func _changed() -> void:
	map.arrange()
	map.air.queue_redraw()
	queue_redraw()


func _layout() -> void:
	map.position = Vector2(0, TOP)
	map.size = Vector2(size.x, maxf(50, size.y - TOP - LOW))
	map.margins = Vector4(40, 40, 160, 50)
	ruler.position = map.position
	ruler.size = map.size
	_buttons.position = map.position + Vector2(size.x - 146, 14)
	layers.reset_size()
	layers.position = _buttons.position + Vector2(-layers.size.x - 8, 0)
	back.position = Vector2(size.x - 176, 8)
	back.size = Vector2(162, TOP - 16)
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Look.PANEL)
	draw_line(Vector2(0, TOP - .5), Vector2(size.x, TOP - .5), Look.LINE)
	draw_line(Vector2(0, size.y - LOW + .5), Vector2(size.x, size.y - LOW + .5), Look.LINE)
	if flight == null:
		return
	var stamp := War.stamp(war.clock)
	Look.write(self, Vector2(18, 37), stamp, 27, Look.WHITE, Look.MONO)
	var x := 18 + Look.wide(stamp, 27, Look.MONO) + 32
	var package := war.package(flight.package)
	var title := "%s, %s" % [flight.title, package.title] if package else flight.title
	Look.write(self, Vector2(x, 36), title, 20, Look.SOFT, Look.TEXT, size.x * .3)
	x += minf(Look.wide(title, 20), size.x * .3) + 32
	draw_rect(Rect2(x, 18, 3, 20), Look.AMBER)
	Look.write(self, Vector2(x + 12, 36), "Next: %d %s, %s" % [map.leg + 1, flight.route[map.leg].name, map.air.way_to(map.leg)],
		20, Look.AMBER, Look.TEXT, back.position.x - x - 24)
	Look.write(self, Vector2(18, size.y - 15), "Click a point of your route to fly to it next, or Tab.   Drag a square one to move it.   %s or Esc: back to the jet." \
		% OS.get_keycode_string(key), 18, Look.MUTED, Look.TEXT, size.x - 36)
