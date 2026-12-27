extends Control
## The chosen flight along the bottom: who, by which way, with what, against what and with
## whom, and the buttons to the briefing and to the map.
const Look := preload("res://flight/campaign/screen/look.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
const Sheet := preload("res://flight/campaign/screen/sheet.gd")
const Symbols := preload("res://flight/campaign/screen/symbols.gd")
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")

signal briefed
signal located
signal cancelled
signal pointed(at: Vector2)
signal chosen(flight: int)

var war: War
var flight: Pieces.Flight
var briefing := Look.button("Go to the briefing", "Primary")
var locate := Look.button("Show on map")
var cancel := Look.button("Call it off")
var _row := HBoxContainer.new()
var _steps := Steps.new()
var _threats := Pairs.new()
var _others := Others.new()
var _cuts: Array[float] = [0, 0, 0, 0, 0]


class Steps extends Sheet:
	func _tall(_row: Variant) -> float:
		return 23.0


	func _live(_i: int, _at: Vector2) -> bool:
		return false


	func _paint(i: int, r: Rect2) -> void:
		var row: Dictionary = rows[i]
		var y := r.position.y + 17
		Look.write(sheet, Vector2(0, y), str(row.n), 17, Look.AMBER, Look.MONO)
		Look.write(sheet, Vector2(24, y), row.name, 18, Look.WHITE, Look.TEXT, 96)
		Look.write(sheet, Vector2(124, y), row.time, 16, Look.WHITE, Look.MONO)
		Look.write(sheet, Vector2(172, y), row.stay if row.stay else row.height, 16, Look.SOFT, Look.MONO)
		Look.write(sheet, Vector2(r.size.x - 84, y), row.leg, 16, Look.MUTED, Look.MONO, 78, Look.RIGHT)


class Pairs extends Sheet:
	func _tall(_row: Variant) -> float:
		return 44.0


	func _paint(i: int, r: Rect2) -> void:
		Look.write(sheet, r.position + Vector2(0, 18), rows[i].words, 18, Look.WHITE if not rows[i].low else Look.SOFT, Look.TEXT, r.size.x - 8)
		Look.write(sheet, r.position + Vector2(0, 37), rows[i].news, 17, Look.MUTED, Look.TEXT, r.size.x - 8)


class Others extends Sheet:
	func _tall(_row: Variant) -> float:
		return 28.0


	func _paint(i: int, r: Rect2) -> void:
		if i == over:
			sheet.draw_rect(r, Color(Look.HOVER, .55))
		Look.write(sheet, r.position + Vector2(0, 19), rows[i].role, 17, Look.MUTED)
		Look.write(sheet, r.position + Vector2(66, 19), rows[i].words, 18, Look.SOFT, Look.TEXT, r.size.x - 72)


func _init() -> void:
	_row.add_theme_constant_override("separation", 6)
	add_child(_row)
	for button: Button in [briefing, locate, cancel]:
		button.custom_minimum_size.y = 38
		_row.add_child(button)
	briefing.pressed.connect(func(): briefed.emit())
	locate.pressed.connect(func(): located.emit())
	cancel.pressed.connect(func(): cancelled.emit())
	cancel.tooltip_text = "Takes your order back"
	for sheet: Sheet in [_steps, _threats, _others]:
		add_child(sheet)
	_threats.pressed.connect(func(i, _at): pointed.emit(_threats.rows[i].at))
	_others.pressed.connect(func(i, _at): chosen.emit(_others.rows[i].id))
	resized.connect(_layout)


func _layout() -> void:
	var x := 0.0
	var shares := [.225, .225, .135, .2, .215]
	for i in 5:
		_cuts[i] = x
		x += roundf(size.x * shares[i])
	var row := 0
	for cell in [[_steps, 1], [_threats, 3], [_others, 4]]:
		var left: float = _cuts[cell[1]]
		var right: float = _cuts[cell[1] + 1] if cell[1] < 4 else size.x
		cell[0].position = Vector2(left + 16, 38)
		cell[0].size = Vector2(right - left - 24, size.y - 44)
		row += 1
	_row.position = Vector2(16, size.y - 50)
	queue_redraw()


func show_flight(new_war: War, new: Pieces.Flight) -> void:
	war = new_war
	flight = new
	refresh()


func refresh() -> void:
	for part: Control in [_row, _steps, _threats, _others]:
		part.visible = flight != null
	if flight:
		_steps.fill(Facts.steerpoints(flight))
		_threats.fill(Facts.threats(war, flight.route))
		_others.fill(Facts.partners(war, flight))
		var package := war.package(flight.package)
		cancel.visible = package != null and package.ours and flight.status < 2
		briefing.disabled = Facts.open_seats(war, flight) == 0
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Look.PANEL)
	draw_line(Vector2(0, .5), Vector2(size.x, .5), Look.LINE)
	if flight == null:
		Look.write(self, Vector2(18, 38), "Choose a flight in the tasking order or on the map.", 20, Look.MUTED)
		return
	for i in range(1, 5):
		draw_line(Vector2(_cuts[i] + .5, 0), Vector2(_cuts[i] + .5, size.y), Look.LINE)
	_who()
	for cell in [[1, "Steerpoints"], [2, "Weapons of each jet"], [3, "Threats on the route"], [4, "Working with you"]]:
		Look.write(self, Vector2(_cuts[cell[0]] + 16, 28), cell[1], 18, Look.MUTED)
	var y := 56.0
	for store in flight.stores:
		Look.write(self, Vector2(_cuts[2] + 16, y), "%d %s" % [store[1], store[0]], 19, Look.WHITE, Look.BOLD)
		Look.write(self, Vector2(_cuts[2] + 16, y + 19), Facts.STORES.get(store[0], ""), 17, Look.MUTED, Look.TEXT, _cuts[3] - _cuts[2] - 24)
		y += 45
	if flight.stores.is_empty():
		Look.write(self, Vector2(_cuts[2] + 16, y), "None", 19, Look.SOFT)
	if _threats.rows.is_empty():
		Look.lines(self, Vector2(_cuts[3] + 16, 56), "No known missiles reach this route.", _cuts[4] - _cuts[3] - 30, 18, Look.BLUE)
	if _others.rows.is_empty():
		Look.write(self, Vector2(_cuts[4] + 16, 56), "Nobody. You are on your own.", 18, Look.SOFT)


func _who() -> void:
	var color := Look.AMBER if flight.seat >= 0 else Look.BLUE
	Symbols.flight(self, Vector2(38, 38), Theatre.BLUE, -PI / 2, color, flight.task, 1.55)
	Look.write(self, Vector2(68, 36), flight.title, 25, Look.WHITE, Look.BOLD, _cuts[1] - 80)
	Look.write(self, Vector2(68, 57), "%s. %s" % [Roster.TASK_TITLES[flight.task], Facts.status(war, flight)], 18, Look.MUTED, Look.TEXT, _cuts[1] - 80)
	var name_: String = Aircraft.NAMES.get(flight.type, "")
	Look.write(self, Vector2(18, 88), "%s %s" % [Facts.aircraft(flight), name_], 19, Look.WHITE, Look.TEXT, _cuts[1] - 30)
	Look.write(self, Vector2(18, 110), Facts.home(war, flight), 18, Look.MUTED, Look.TEXT, _cuts[1] - 30)
	Look.lines(self, Vector2(18, 134), seats(), _cuts[1] - 30, 18, Look.AMBER if Facts.open_seats(war, flight) else Look.MUTED, Look.TEXT, 2)


## What the player can do with this flight.
func seats() -> String:
	var open := Facts.open_seats(war, flight)
	if flight.seat >= 0:
		return "Seat %d is yours. You take off at %s." % [flight.seat + 1, War.hour(flight.leave)]
	if open:
		return "Seats open: %s. Click a number to take one." % Facts.listing(range(1, open + 1))
	if flight.task in Roster.SUPPORT:
		return "No seat for a fighter pilot on this one."
	return "They have left without you." if flight.status in [2, 3] else (flight.note + "." if flight.note else "This flight is over.")
