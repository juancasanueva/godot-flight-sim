extends VBoxContainer
## The tasking order: our flights by package, with filters, and seats to take.
const Look := preload("res://flight/campaign/screen/look.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
const Sheet := preload("res://flight/campaign/screen/sheet.gd")
const War := preload("res://flight/campaign/war.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Skies := preload("res://flight/campaign/skies.gd")
const SEAT := Vector2(25, 23)

signal chosen(flight: int)
signal opened(flight: int)
signal seated(flight: int, seat: int) ## Clicked: taken if it was free, left if it was mine.
signal planning

var war: War
var selected := 0
var filters := {}
var planner := Look.button("Plan a mission")
var tasks := OptionButton.new()
var list := List.new()
var _filter := "all"
var _task := -1
var _was := []


class List extends Sheet:
	const HEAD := 28.0
	var war: War
	var selected := 0


	## Left edges of the columns for a width: callsign, aircraft, squadron, task, take-off, target, status, seats.
	static func columns(wide: float) -> Array[float]:
		var seats := wide - 4 * 26 - 4
		var middle := seats - 536
		return [12, 116, 212, 212 + middle, 298 + middle, 368 + middle, 440 + middle, seats]


	func _tall(row: Variant) -> float:
		return 31.0 if row is Pieces.Flight else 38.0


	func _fussy() -> bool:
		return true


	func seat_box(row: Rect2, seat: int) -> Rect2:
		return Rect2(row.position.x + columns(row.size.x)[7] + seat * 26, row.position.y + (row.size.y - SEAT.y) * .5, SEAT.x, SEAT.y)


	func seat_at(i: int, at: Vector2) -> int:
		if i < 0 or not rows[i] is Pieces.Flight:
			return -1
		for seat in Facts.open_seats(war, rows[i]):
			if seat_box(Rect2(Vector2.ZERO, box(i).size), seat).grow(1).has_point(at):
				return seat
		return -1


	func _live(i: int, _at: Vector2) -> bool:
		return rows[i] is Pieces.Flight


	func _paint(i: int, r: Rect2) -> void:
		if rows[i] is Pieces.Flight:
			_flight(rows[i], r, i == over)
		else:
			_package(rows[i], r)


	func _package(row: Dictionary, r: Rect2) -> void:
		var x := columns(r.size.x)
		sheet.draw_rect(Rect2(r.position + Vector2(0, 6), r.size - Vector2(0, 6)), Color(Look.RAISED, .45 if row.over else 1.0))
		var y := r.position.y + 28
		Look.write(sheet, Vector2(x[0], y), row.code, 17, Color(Look.AMBER, .5 if row.over else 1.0), Look.MONO)
		Look.write(sheet, Vector2(76, y), row.title, 20, Look.MUTED if row.over else Look.WHITE, Look.BOLD, x[6] - 90)
		Look.write(sheet, Vector2(x[6], y), row.when, 16, Look.MUTED, Look.MONO)


	func _flight(flight: Pieces.Flight, r: Rect2, hover: bool) -> void:
		var x := columns(r.size.x)
		var y := r.position.y + 21.5
		var done := flight.status >= Skies.LANDED
		var mine := flight.id == selected
		if mine:
			sheet.draw_rect(r, Look.GLOW)
			sheet.draw_rect(Rect2(r.position, Vector2(3, r.size.y)), Look.AMBER)
		elif hover:
			sheet.draw_rect(r, Color(Look.HOVER, .55))
		sheet.draw_line(Vector2(0, r.end.y - .5), Vector2(r.size.x, r.end.y - .5), Color(Look.LINE, .6))
		var main := Look.FAINT if done else Look.WHITE
		var soft := Look.FAINT if done else Look.MUTED
		var squadron := war.squadron(flight.squadron)
		Look.write(sheet, Vector2(x[0], y), flight.title, 19, main, Look.BOLD, x[1] - x[0] - 6)
		Look.write(sheet, Vector2(x[1], y), Facts.aircraft(flight), 19, main, Look.TEXT, x[2] - x[1] - 6)
		Look.write(sheet, Vector2(x[2], y), "%s, %s" % [squadron.title, Facts.base(war, squadron.base)], 18, Color(Look.AMBER, .85) if squadron.own and not done else soft,
			Look.TEXT, x[3] - x[2] - 10)
		Look.write(sheet, Vector2(x[3], y), Roster.TASKS[flight.task], 18, main, Look.TEXT, x[4] - x[3] - 4)
		Look.write(sheet, Vector2(x[4], y), War.hour(flight.leave), 17, soft, Look.MONO)
		Look.write(sheet, Vector2(x[5], y), War.hour(flight.on), 17, soft, Look.MONO)
		var words := Facts.status(war, flight)
		Look.write(sheet, Vector2(x[6], y), words, 18, Look.RED if flight.status == Skies.LOST or words == "Delayed" else (main if flight.status in [Skies.TAXI, Skies.OUT] else soft),
			Look.TEXT, x[7] - x[6] - 4)
		var open := Facts.open_seats(war, flight)
		if open == 0:
			Look.write(sheet, Vector2(x[7], y), "Yours" if flight.seat >= 0 else "AI only", 17, Look.AMBER if flight.seat >= 0 else Look.FAINT)
		for seat in open:
			var b := seat_box(r, seat)
			var lit := hover and b.has_point(spot + r.position)
			if flight.seat == seat:
				sheet.draw_rect(b, Look.AMBER)
			else:
				sheet.draw_rect(b, Color(Look.AMBER, .25) if lit else Look.INK)
				sheet.draw_rect(b.grow(-.8), Look.AMBER, false, 1.6)
			Look.write(sheet, Vector2(b.position.x, b.position.y + 17.5), str(seat + 1), 17, Look.INK if flight.seat == seat else Look.AMBER, Look.BOLD, b.size.x, Look.MIDDLE)


	func _get_tooltip(_at: Vector2) -> String:
		if over < 0 or not rows[over] is Pieces.Flight:
			return ""
		var seat := seat_at(over, spot)
		if seat < 0:
			return ""
		return "Leave this seat" if rows[over].seat == seat else "Take seat %d of %s" % [seat + 1, rows[over].title]


func _init() -> void:
	add_theme_constant_override("separation", 0)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	add_child(row)
	var group := ButtonGroup.new()
	for words in [["all", "All flights"], ["own", "My squadron"], ["open", "Open seats"], ["support", "Support"]]:
		var button := Look.button(words[1], "Speed", true)
		button.button_group = group
		button.pressed.connect(func():
			_filter = words[0]
			refresh())
		filters[words[0]] = button
		row.add_child(button)
	filters.all.set_pressed_no_signal(true)
	tasks.focus_mode = FOCUS_NONE
	tasks.size_flags_horizontal = SIZE_EXPAND_FILL
	tasks.fit_to_longest_item = false
	tasks.clip_text = true
	tasks.add_item("Every task", 0)
	for task in Roster.TASKS.size():
		tasks.add_item(Roster.TASK_TITLES[task], task + 1)
	tasks.item_selected.connect(func(i): choose_task(tasks.get_item_id(i) - 1))
	row.add_child(tasks)
	planner.pressed.connect(func(): planning.emit())
	row.add_child(planner)
	for button in row.get_children():
		button.custom_minimum_size.y = 36
	var head := Control.new()
	head.custom_minimum_size.y = 36
	head.draw.connect(_draw_head.bind(head))
	add_child(head)
	add_child(list)
	list.pressed.connect(_on_pressed)
	list.opened.connect(func(i):
		if list.rows[i] is Pieces.Flight and list.seat_at(i, list.spot) < 0:
			opened.emit(list.rows[i].id))


func _draw_head(head: Control) -> void:
	var x := List.columns(head.size.x - 8)
	var titles := ["Callsign", "Aircraft", "Squadron, base", "Task", "Take-off", "Target", "Status", "Seats"]
	for i in 8:
		Look.write(head, Vector2(x[i], 25), titles[i], 17, Look.MUTED)
	head.draw_line(Vector2(0, 35.5), Vector2(head.size.x, 35.5), Look.LINE)


func show_war(new: War) -> void:
	war = new
	list.war = new
	list.scroll_vertical = 0
	_was = []
	refresh()


func choose_task(task: int) -> void:
	_task = task
	tasks.select(tasks.get_item_index(task + 1))
	refresh()


func _wanted(flight: Pieces.Flight) -> bool:
	if _task >= 0 and flight.task != _task:
		return false
	match _filter:
		"own": return war.squadron(flight.squadron).own
		"open": return Facts.open_seats(war, flight) > 0
		"support": return flight.task in Roster.SUPPORT
	return true


func refresh() -> void:
	var now := [selected, _filter, _task]
	var rows := []
	for package in Facts.packages(war, _wanted):
		rows.append(package)
		now.append([package.id, package.when])
		for flight: Pieces.Flight in package.flights:
			rows.append(flight)
			now.append([flight.id, flight.status, flight.jets, flight.seat, flight.leave, Facts.status(war, flight)])
	if now == _was:
		return
	_was = now
	list.selected = selected
	list.fill(rows)


## The flights in view, in their order.
func listed() -> Array:
	return list.rows.filter(func(row): return row is Pieces.Flight).map(func(flight): return flight.id)


func row_of(id: int) -> int:
	for i in list.rows.size():
		if list.rows[i] is Pieces.Flight and list.rows[i].id == id:
			return i
	return -1


func show_flight(id: int) -> void:
	list.reveal(row_of(id))


## Middle of a seat on the screen.
func seat_spot(id: int, seat: int) -> Vector2:
	var i := row_of(id)
	return list.sheet.global_position + list.seat_box(list.box(i), seat).get_center() if i >= 0 else Vector2.ZERO


func _on_pressed(i: int, at: Vector2) -> void:
	if not list.rows[i] is Pieces.Flight:
		chosen.emit(list.rows[i].flights[0].id)
		return
	var flight: Pieces.Flight = list.rows[i]
	var seat := list.seat_at(i, at)
	if seat >= 0:
		seated.emit(flight.id, seat)
	chosen.emit(flight.id)
