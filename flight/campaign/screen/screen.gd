extends Control
## The campaign on the screen: a page to begin, the map with its lists, the briefing, the
## debriefing and the end. It moves the clock of the war, and says when it is time to fly.
##
##     screen.open(war)      the campaign, or with null the page for a new one
##     screen.brief(id)      the briefing of a flight
##     screen.debrief(...)   after a sortie: flight, task, outcome, grade 0 to 3, rows, log, note
const Look := preload("res://flight/campaign/screen/look.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
const Ways := preload("res://flight/campaign/screen/ways.gd")
const Card := preload("res://flight/campaign/screen/card.gd")
const Keys := preload("res://flight/campaign/screen/keys.gd")
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Staff := preload("res://flight/campaign/staff.gd")
const Skies := preload("res://flight/campaign/skies.gd")
const Archive := preload("res://flight/campaign/archive.gd")
const FASTEST := 120
const TOP := 56.0
const LOW := 236.0

signal begin(skill: int, type: String)
signal fly(flight: int, seat: int) ## The clock stands at the take-off of the player.
signal save
signal leave
signal steered(point: int) ## In the air: another point of the route is the next one.
signal returned ## From the map to the jet in the air.
signal resumed(war: War) ## The saved war was opened from the first page.

var war: War
var page := "" ## start, campaign, flight, briefing, debrief or end
var speed := 0:
	set(value):
		speed = value
		if value:
			last_speed = value
		bar.show_speed(speed)
var last_speed := 1 ## Before the pause.
var selected := 0

var bar := preload("res://flight/campaign/screen/bar.gd").new()
var map := preload("res://flight/campaign/screen/map.gd").new()
var panel := preload("res://flight/campaign/screen/panel.gd").new()
var strip := preload("res://flight/campaign/screen/strip.gd").new()
var ruler := preload("res://flight/campaign/screen/ruler.gd").new()
var toasts := preload("res://flight/campaign/screen/toasts.gd").new()
var layers := preload("res://flight/campaign/screen/layers.gd").new()
var place_box := Card.new()
var ready_box := Card.new()
var start := preload("res://flight/campaign/screen/start.gd").new()
var briefing := preload("res://flight/campaign/screen/briefing.gd").new()
var debriefing := preload("res://flight/campaign/screen/debrief.gd").new()
var ending := preload("res://flight/campaign/screen/ending.gd").new()
var aloft := preload("res://flight/campaign/screen/aloft.gd").new()

var _campaign := Control.new()
var _buttons := VBoxContainer.new()
var _hider := Look.button("Hide panel")
var _running := false # To the take-off.
var _minute := -1.0
var _tick := -1.0
var _calm := -1.0 # The clock in the frame before.
var _waited := 0
var _due: Array[Callable] = [] # What still has to be brought up to date, one a frame.
var _asked: Callable


func _init() -> void:
	visible = false
	theme = Look.theme()
	process_mode = PROCESS_MODE_ALWAYS # The game behind may stand still.
	mouse_filter = MOUSE_FILTER_STOP
	add_child(_campaign)
	ruler.map = map
	for part: Control in [map, ruler, toasts, _buttons, layers, place_box, panel, strip, bar, ready_box]:
		_campaign.add_child(part)
	for part: Control in [start, briefing, debriefing, ending, aloft]:
		part.hide()
		add_child(part)
	_campaign.hide()
	_wire()
	resized.connect(_layout)


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_layout()


func _wire() -> void:
	_buttons.add_theme_constant_override("separation", 6)
	var more := Look.button("Layers")
	var whole := Look.button("Whole theatre")
	for button: Button in [more, whole, _hider]:
		button.custom_minimum_size = Vector2(132, 36)
		_buttons.add_child(button)
	more.pressed.connect(func():
		layers.visible = not layers.visible
		place_box.hide())
	whole.pressed.connect(func(): map.whole())
	_hider.pressed.connect(func(): show_panel(not panel.visible))
	layers.toggled.connect(func(layer, on): map.toggle(layer, on))
	bar.paced.connect(func(to): pace(to))
	bar.ran.connect(run_to_take_off)
	bar.watched.connect(_show_awacs)
	bar.saved.connect(_save)
	bar.left.connect(func(): go("leave"))
	map.picked.connect(_picked)
	map.dragged.connect(_dragged)
	map.dropped.connect(_dropped)
	toasts.pointed.connect(func(at): map.go_to(at, 34))
	panel.orders.chosen.connect(select)
	panel.orders.opened.connect(brief)
	panel.orders.seated.connect(_seat)
	panel.orders.planning.connect(func(): plan())
	panel.forces.pointed.connect(func(at): map.go_to(at, 34))
	panel.diary.pointed.connect(func(at): map.go_to(at, 34))
	panel.turned.connect(func(tab):
		if tab != "plan" and map.planned:
			map.planned = []
			map.refresh())
	panel.plan.changed.connect(func():
		map.planned = panel.plan.points
		map.arrange()
		map.air.queue_redraw())
	panel.plan.pointed.connect(func(at): map.go_to(at))
	panel.plan.closed.connect(func(): panel.turn("orders"))
	panel.plan.ordered.connect(_ordered)
	strip.briefed.connect(func(): brief(selected))
	strip.located.connect(_show_route)
	strip.cancelled.connect(func():
		var flight := war.flight(selected)
		if flight:
			cancel(flight.package))
	strip.pointed.connect(func(at): map.go_to(at, 40))
	strip.chosen.connect(select)
	place_box.other.pressed.connect(place_box.hide)
	place_box.go.pressed.connect(func():
		place_box.hide()
		_asked.call())
	ready_box.go.pressed.connect(_take_off)
	ready_box.other.pressed.connect(func():
		ready_box.hide()
		var flight := war.mine()
		if flight:
			flight.seat = -1
		refresh())
	start.begun.connect(func(skill, type): begin.emit(skill, type))
	start.resumed.connect(_resume)
	start.left.connect(func(): go("leave"))
	briefing.left.connect(func():
		_show("campaign")
		refresh())
	briefing.flown.connect(_fly_from_briefing)
	debriefing.left.connect(func(): open(war))
	aloft.steered.connect(func(point): steered.emit(point))
	aloft.left.connect(func(): returned.emit())
	ending.again_asked.connect(func(): open(null))
	ending.left.connect(func(): go("leave"))


# -- Pages ----------------------------------------------------------------------------

## The campaign as it stands, or with null the page to begin a new one. Always in pause.
func open(new: War) -> void:
	_stop()
	war = new
	show()
	if war == null:
		start.open()
		_show("start")
		return
	if war.over != War.RUNNING:
		ending.open(war)
		_show("end")
		return
	selected = 0
	_due.clear()
	_minute = war.clock
	_tick = war.clock
	for part in [bar, strip, map, panel, toasts, layers, place_box, ready_box]:
		if part.get("war") != null or part == bar:
			part.set("war", war)
	bar.war = war
	map.show_war(war)
	panel.show_war(war)
	toasts.show_war(war)
	layers.hide()
	place_box.hide()
	ready_box.hide()
	_show("campaign")
	var flight := war.mine()
	if flight == null:
		flight = _next()
	select(flight.id if flight else 0)
	refresh()


# The flight the player is most likely to look for: the next of the own squadron.
func _next() -> Pieces.Flight:
	var best: Pieces.Flight
	for flight in war.flights:
		if Facts.open_seats(war, flight) > 0 and (best == null or [not war.squadron(flight.squadron).own, flight.leave] < [not war.squadron(best.squadron).own, best.leave]):
			best = flight
	return best


func _show(to: String) -> void:
	page = to
	for row in [["start", start], ["campaign", _campaign], ["briefing", briefing], ["debrief", debriefing], ["end", ending], ["flight", aloft]]:
		row[1].visible = row[0] == to


func brief(id: int) -> void:
	var flight := war.flight(id) if war else null
	if flight == null or flight.side != Theatre.BLUE:
		return
	_stop()
	show()
	selected = id
	briefing.open(war, flight)
	_show("briefing")


func debrief(report: Dictionary) -> void:
	_stop()
	show()
	debriefing.open(war, report)
	_show("debrief")


## The map for the pilot in the air. The key closes it again.
func look(at_war: War, flight: Pieces.Flight, at: Vector2, course: float, leg: int, key: Key) -> void:
	_stop()
	war = at_war
	show()
	_show("flight")
	aloft.open(war, flight, at, course, leg, key)


func plan(what := "", target := -1) -> void:
	place_box.hide()
	show_panel(true)
	panel.turn("plan")
	panel.plan.begin(what, target)


func _resume() -> void:
	var old := Archive.fetch()
	if old == null:
		start.resume.text = "The saved war cannot be read"
		start.resume.disabled = true
		return
	open(old)
	resumed.emit(old)


# -- What the player does -------------------------------------------------------------

func select(id: int) -> void:
	selected = id
	var flight := war.flight(id)
	map.selected = id if flight and flight.side == Theatre.BLUE else 0
	panel.orders.selected = map.selected
	panel.orders.refresh()
	panel.orders.show_flight(map.selected)
	strip.show_flight(war, flight if map.selected else null)
	map.refresh()


func _seat(id: int, seat: int) -> void:
	var flight := war.flight(id)
	if flight.seat == seat:
		flight.seat = -1
	else:
		Facts.take(war, flight, seat)
	selected = id
	refresh()


func cancel(id: int) -> void:
	var package := war.package(id)
	if package == null:
		return
	Staff.cancel(war, package)
	toasts.say("%s is called off." % package.title)
	select(selected if war.flight(selected) else 0)
	refresh()


func _ordered(package: Pieces.Package) -> void:
	panel.turn("orders")
	panel.orders.filters.all.set_pressed_no_signal(true)
	panel.orders._filter = "all"
	panel.orders.choose_task(-1)
	select(package.flights[0])
	var words := "%s: %s, take-off %s" % [package.code, package.title, War.hour(war.flight(package.flights[0]).leave)]
	if package.flights.size() < 1 + panel.plan.wish.helpers.size():
		words += ". Not everybody asked for can come"
	toasts.say(words)
	refresh()


func _picked(what: String, id: int) -> void:
	layers.hide()
	place_box.hide()
	if what == "flight":
		var flight := war.flight(id)
		if flight and flight.side == Theatre.BLUE:
			select(id)
		return
	if what == "":
		return
	if what == "place":
		what = "work"
	if panel.tab == "plan" and panel.visible:
		panel.plan.aim(what, id)
		return
	var lines: Array = map.units.about(id) if what == "unit" else map.names.about(id)
	if lines.is_empty():
		return
	var unit := war.unit(id) if what == "unit" else null
	var ours: bool = unit.side == Theatre.BLUE if unit else war.places[id].side == Theatre.BLUE
	_asked = func(): plan(what, id)
	place_box.ask(lines, "" if ours and unit else ("Plan a patrol here" if ours else "Plan a mission against it"))
	var at: Vector2 = map.units.marks[id].position if unit else Theatre.PLACES[id].at / map.metres
	place_box.put(map.position + map.board.position + at, Rect2(map.position, map.size).grow(-8))


func _dragged(i: int, at: Vector2) -> void:
	if map.planned:
		panel.plan.drag(i, at)
		return
	var flight := war.flight(selected)
	Ways.move(war, flight, i, at)
	strip._steps.fill(Facts.steerpoints(flight))
	map.arrange()
	map.air.queue_redraw()


func _dropped() -> void:
	if map.planned:
		panel.plan.dropped()
	else:
		refresh()


func _show_route() -> void:
	var flight := war.flight(selected)
	if flight:
		map.show_route(flight.route)


func _show_awacs() -> void:
	for flight in war.flights:
		if flight.side == Theatre.BLUE and flight.task == Roster.Task.AWACS and flight.status <= Skies.OUT:
			select(flight.id)
			map.go_to(flight.at if flight.status == Skies.OUT else flight.route[-2].at)
			return


func _save() -> void:
	pace(0)
	save.emit()


func go(where: String) -> void:
	_stop()
	emit_signal(where)


## A word over the map, for whoever wires this screen.
func notice(words: String) -> void:
	toasts.say(words)


func show_panel(on: bool) -> void:
	panel.visible = on
	_hider.text = "Hide panel" if on else "Show panel"
	_layout()


# -- The clock ------------------------------------------------------------------------

func pace(to: int) -> void:
	_running = false
	bar.running = false
	ready_box.hide()
	speed = to


func _stop() -> void:
	pace(0)


## As fast as it goes until the player's flight leaves; a second time to stop.
func run_to_take_off() -> void:
	if _running:
		_stop()
		return
	var flight := war.mine()
	if flight == null:
		toasts.say("Take a seat first: click one of the numbers in the tasking order.")
		return
	ready_box.hide()
	_running = true
	bar.running = true
	speed = FASTEST


func _fly_from_briefing(flight: Pieces.Flight) -> void:
	if flight.seat < 0 and not Facts.take(war, flight, 0):
		return
	_show("campaign")
	select(flight.id)
	refresh()
	run_to_take_off()


func _process(delta: float) -> void:
	if war == null or page != "campaign" or not is_visible_in_tree():
		return
	if speed > 0:
		var due := war.run(minf(delta, .1) * speed)
		if war.over != War.RUNNING:
			open(war)
			return
		if due:
			_time_to_go()
		elif _running and war.mine() == null:
			_stop()
			toasts.say("Your flight does not leave. Take another seat.")
	if war.clock != _tick:
		_tick = war.clock
		_follow()
		_waited += 1
	if _due and (war.clock == _calm or _waited > 4): # Not in the frame in which the war moves, if that can be.
		_waited = 0
		_due.pop_front().call()
	_calm = war.clock


# The war has gone on by a step: the sky at once, the rest a piece per frame.
func _follow() -> void:
	map.air.refresh()
	toasts.refresh()
	if floorf(war.clock / 60) == floorf(_minute / 60):
		return
	_minute = war.clock
	bar.refresh()
	if _due.is_empty():
		_due = [panel.refresh, map.refresh, _refresh_strip]


func _refresh_strip() -> void:
	if selected and war.flight(selected) == null: # Long over, and out of the books.
		select(0)
	strip.refresh()


## Everything anew, at once.
func refresh() -> void:
	bar.refresh()
	panel.refresh()
	map.refresh()
	strip.refresh()
	toasts.refresh()


func _time_to_go() -> void:
	var at_once := _running
	_stop()
	refresh()
	if at_once:
		_take_off()
		return
	var flight := war.mine()
	ready_box.ask([["It is time", Look.AMBER], ["%s takes off from %s now." % [flight.title, war.base_title(war.squadron(flight.squadron).base)], Look.WHITE]],
		"Take off", "Give up the seat")
	ready_box.position = (map.position + (map.size - ready_box.size) * .5).round()


func _take_off() -> void:
	ready_box.hide()
	var flight := war.mine()
	if flight:
		fly.emit(flight.id, flight.seat)


# -- Keys -----------------------------------------------------------------------------

func _input(event: InputEvent) -> void:
	if is_visible_in_tree() and event is InputEventKey:
		get_viewport().set_input_as_handled() # The game behind hears no key.
		if event.pressed:
			Keys.press(self, event)


# Whatever nobody here wanted ends here: clicks beside the buttons, sticks and pads. In the
# air the game hears the stick, whose buttons are its business, and tells what they mean.
func _unhandled_input(event: InputEvent) -> void:
	if is_visible_in_tree() and not (page == "flight" and (event is InputEventJoypadButton or event is InputEventJoypadMotion)):
		get_viewport().set_input_as_handled()


## A button of the stick that means a key of the game.
func hear(code: Key) -> void:
	if page == "flight" and code in [KEY_M, KEY_ESCAPE]:
		returned.emit()


# -- Room -----------------------------------------------------------------------------

func _layout() -> void:
	var room := size
	for part: Control in [_campaign, start, briefing, debriefing, ending, aloft]:
		part.position = Vector2.ZERO
		part.size = room
	bar.position = Vector2.ZERO
	bar.size = Vector2(room.x, TOP)
	strip.position = Vector2(0, room.y - LOW)
	strip.size = Vector2(room.x, LOW)
	var middle := room.y - TOP - LOW
	var wide := clampf(room.x * .545, 860, 1040) if panel.visible else 0.0
	panel.position = Vector2(room.x - wide, TOP)
	if panel.visible:
		panel.size = Vector2(wide, middle)
	map.position = Vector2(0, TOP)
	map.margins = Vector4(0, 34, 0, 34)
	map.size = Vector2(room.x - wide, middle)
	ruler.position = map.position
	ruler.size = map.size
	_buttons.position = map.position + Vector2(map.size.x - 146, 14)
	layers.reset_size()
	layers.position = _buttons.position + Vector2(-layers.size.x - 8, 0)
	toasts.position = map.position + Vector2(14, 14)
	toasts.widen(minf(560, map.size.x - 176))
