extends VBoxContainer
## A mission of the player's own: what, by whom, when and with whom. The way, its times and
## its threats are shown before anything is ordered; its turns can be dragged on the map.
const Look := preload("res://flight/campaign/screen/look.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
const Ways := preload("res://flight/campaign/screen/ways.gd")
const Sheet := preload("res://flight/campaign/screen/sheet.gd")
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Staff := preload("res://flight/campaign/staff.gd")
const Intel := preload("res://flight/campaign/intel.gd")
const Task := Roster.Task
const SOONEST := 600.0
const STEP := 300.0

signal ordered(package: Pieces.Package)
signal closed
signal changed ## Another way, for the map.
signal pointed(at: Vector2)

var war: War
var ideas: Array[Dictionary] = []
var wish := {} ## As Staff.order() wants it.
var points: Array[Dictionary] = []
var confirm := Look.button("Order the mission", "Primary")
var closer := Look.button("Close")
var _list := Ideas.new()
var _units := Squadrons.new()
var _tasks := HBoxContainer.new()
var _facts := Control.new()
var _side := preload("res://flight/campaign/screen/profile.gd").new()
var _jets := Label.new()
var _leave := Label.new()
var _escort := Look.button("Escort", "Choice", true)
var _sead := Look.button("SEAD", "Choice", true)
var _problem := ""
var _threats: Array[Dictionary] = []


class Ideas extends Sheet:
	var picked := {}


	func _tall(_row: Variant) -> float:
		return 48.0


	func _paint(i: int, r: Rect2) -> void:
		var row: Dictionary = rows[i]
		if row.what == picked.get("what") and row.target == picked.get("target") and row.task == picked.get("task"):
			sheet.draw_rect(r, Look.GLOW)
			sheet.draw_rect(Rect2(r.position, Vector2(3, r.size.y)), Look.AMBER)
		elif i == over:
			sheet.draw_rect(r, Color(Look.HOVER, .55))
		sheet.draw_line(Vector2(0, r.end.y - .5), Vector2(r.size.x, r.end.y - .5), Color(Look.LINE, .6))
		Look.write(sheet, r.position + Vector2(12, 21), row.title, 19, Look.WHITE, Look.BOLD, r.size.x - 74)
		Look.write(sheet, r.position + Vector2(12, 40), row.words, 17, Look.MUTED, Look.TEXT, r.size.x - 24)
		for k in 4: # How much the staff would give for it.
			sheet.draw_rect(Rect2(r.end.x - 52 + k * 11, r.position.y + 10, 8, 8), Look.AMBER if row.value > .5 * k else Look.LINE)


class Squadrons extends Sheet:
	var picked := 0


	func _tall(_row: Variant) -> float:
		return 32.0


	func _paint(i: int, r: Rect2) -> void:
		var row: Dictionary = rows[i]
		if row.id == picked:
			sheet.draw_rect(r, Look.GLOW)
			sheet.draw_rect(Rect2(r.position, Vector2(3, r.size.y)), Look.AMBER)
		elif i == over:
			sheet.draw_rect(r, Color(Look.HOVER, .55))
		sheet.draw_line(Vector2(0, r.end.y - .5), Vector2(r.size.x, r.end.y - .5), Color(Look.LINE, .6))
		var y := r.position.y + 22
		var wide := r.size.x
		Look.write(sheet, Vector2(12, y), row.title, 19, Look.AMBER if row.own else Look.WHITE, Look.BOLD, wide * .38 - 16)
		Look.write(sheet, Vector2(wide * .38, y), row.type, 18, Look.SOFT, Look.TEXT, 70)
		Look.write(sheet, Vector2(wide * .52, y), row.words, 18, Look.SOFT if row.ready else Look.RED, Look.TEXT, wide * .30)
		for k in 5:
			sheet.draw_rect(Rect2(wide - 74 + k * 13, y - 10, 10, 8), Look.BLUE if row.fit > .2 * k + .1 else Look.LINE)


func _init() -> void:
	add_theme_constant_override("separation", 8)
	var head := HBoxContainer.new()
	var title := Label.new()
	title.text = "Plan a mission"
	title.add_theme_font_override("font", Look.BOLD)
	title.add_theme_font_size_override("font_size", 24)
	title.size_flags_horizontal = SIZE_EXPAND_FILL
	head.add_child(title)
	closer.pressed.connect(func(): closed.emit())
	head.add_child(closer)
	add_child(head)
	var halves := HBoxContainer.new()
	halves.size_flags_vertical = SIZE_EXPAND_FILL
	halves.add_theme_constant_override("separation", 16)
	add_child(halves)
	var left := VBoxContainer.new()
	left.size_flags_horizontal = SIZE_EXPAND_FILL
	left.size_flags_stretch_ratio = .68
	left.add_child(_caption("Targets worth a mission, or click one on the map"))
	left.add_child(_list)
	halves.add_child(left)
	var right := VBoxContainer.new()
	right.size_flags_horizontal = SIZE_EXPAND_FILL
	right.add_theme_constant_override("separation", 7)
	halves.add_child(right)
	_facts.size_flags_vertical = SIZE_EXPAND_FILL
	_facts.draw.connect(_draw_facts)
	_facts.custom_minimum_size.y = 190
	_facts.add_child(_side)
	_facts.resized.connect(_settle)
	_tasks.add_theme_constant_override("separation", 6)
	right.add_child(_tasks)
	_units.size_flags_vertical = SIZE_FILL
	_units.custom_minimum_size.y = 97
	right.add_child(_units)
	right.add_child(_numbers())
	right.add_child(_facts)
	confirm.custom_minimum_size.y = 40
	confirm.pressed.connect(_order)
	right.add_child(confirm)
	_list.pressed.connect(func(i, _at):
		var idea: Dictionary = _list.rows[i]
		aim(idea.what, idea.target, idea.task, idea.at)
		pointed.emit(idea.at))
	_units.pressed.connect(func(i, _at):
		wish.squadron = _units.rows[i].id
		_think())


func _caption(words: String) -> Label:
	var out := Label.new()
	out.text = words
	out.add_theme_font_size_override("font_size", 17)
	out.add_theme_color_override("font_color", Look.MUTED)
	return out


func _numbers() -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 5)
	for part in [[_jets, 58, func(by): set_jets(wish.jets + by)], [_leave, 96, func(by): set_leave(wish.leave + by * STEP)]]:
		for by in [-1, 1]:
			var button := Look.button("−" if by < 0 else "+")
			button.custom_minimum_size = Vector2(32, 34)
			button.pressed.connect(func(): part[2].call(by))
			row.add_child(button)
			if by < 0:
				part[0].custom_minimum_size.x = part[1]
				part[0].horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
				row.add_child(part[0])
		var space := Control.new()
		space.custom_minimum_size.x = 12
		row.add_child(space)
	var gap := Control.new()
	gap.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(gap)
	for button: Button in [_escort, _sead]:
		button.custom_minimum_size.y = 34
		button.toggled.connect(func(_on): _tell())
		row.add_child(button)
	_escort.tooltip_text = "Two fighters go with you"
	_sead.tooltip_text = "Two jets keep the radars down"
	return row


func show_war(new: War) -> void:
	war = new
	wish = {}
	points = []


## Opens the page: with a target, or with the best idea of the staff.
func begin(what := "", target := -1) -> void:
	_find()
	if what:
		aim(what, target)
	elif ideas:
		aim(ideas[0].what, ideas[0].target, ideas[0].task, ideas[0].at)


func _find() -> void:
	ideas.clear()
	for idea in Staff.ideas(war, Theatre.BLUE):
		if idea.value > .3:
			idea.title = "%s: %s" % [Roster.TASK_TITLES[idea.task] if idea.task != Task.SEAD else "SEAD", _name(idea.what, idea.target, idea.at)]
			idea.words = _known(idea.what, idea.target, idea.at)
			ideas.append(idea)
	ideas.sort_custom(func(a, b): return a.value > b.value)
	_list.fill(ideas)


func _name(what: String, target: int, at: Vector2) -> String:
	if what == "work":
		return Theatre.PLACES[target].title
	if what == "unit":
		var unit := war.unit(target)
		return unit.title if unit else "nobody"
	return Theatre.name_near(at)


func _known(what: String, target: int, at: Vector2) -> String:
	if what == "work":
		var site := war.places[target]
		return "%s. Pictures %s" % [Facts.damage(war, target) if site.works else Theatre.KIND_NAMES[Theatre.PLACES[target].kind], Facts.ago(maxf(0, war.clock - site.scouted))]
	if what == "unit":
		var unit := war.unit(target)
		if unit:
			return "%s near %s, seen %s" % [Facts.kind_title(unit.kind), Theatre.name_near(at), Facts.ago(war.clock - unit.seen)]
	return "Fighters of the enemy are about"


## The tasks that make sense against a target.
func tasks_for(what: String, target: int) -> Array:
	if what == "area":
		return [Task.SWEEP, Task.CAP]
	if what == "unit":
		var unit := war.unit(target)
		if unit is Pieces.Battery:
			return [Task.SHIPS, Task.RECON] if unit.kind == "Fleet" else [Task.SEAD, Task.RECON]
		return [Task.CAS, Task.INTERDICT, Task.RECON]
	match Theatre.PLACES[target].kind:
		Theatre.Kind.AIRFIELD: return [Task.OCA, Task.STRIKE, Task.RECON]
		Theatre.Kind.TOWN: return [Task.RECON]
	return [Task.STRIKE, Task.RECON]


## Another target. A place of ours is one to protect.
func aim(what: String, target: int, task := -1, at := Vector2.INF) -> void:
	if what == "work" and war.places[target].side == Theatre.BLUE:
		at = Theatre.PLACES[target].at
		what = "area"
		target = -1
		task = Task.CAP
	if what == "unit":
		var unit := war.unit(target)
		if unit == null or not Facts.knows(war, unit) or unit.side == Theatre.BLUE:
			return
		at = Intel.spot(war, Theatre.BLUE, unit)
	elif what == "work":
		at = Theatre.PLACES[target].at
	var tasks := tasks_for(what, target)
	var old := wish
	wish = {"what": what, "target": target, "at": at, "task": task if task in tasks else tasks[0], "squadron": old.get("squadron", 0), "jets": old.get("jets", 2),
		"leave": maxf(old.get("leave", 0.0), _soonest() + STEP), "helpers": [], "ours": true}
	for button in _tasks.get_children():
		_tasks.remove_child(button)
		button.queue_free()
	var group := ButtonGroup.new()
	for one: int in tasks:
		var button := Look.button(Roster.TASK_TITLES[one] if one != Task.SEAD else "Suppress it", "Choice", true)
		button.button_group = group
		button.custom_minimum_size.y = 34
		button.button_pressed = one == wish.task
		button.pressed.connect(func():
			wish.task = one
			_choose())
		_tasks.add_child(button)
	_choose()


func _soonest() -> float:
	return ceilf((war.clock + SOONEST + War.DAWN) / STEP) * STEP - War.DAWN


# Another task: the squadrons that can fly it, the player's own first.
func _choose() -> void:
	var rows := []
	for squadron: Pieces.Squadron in war.squadrons:
		var fit := Roster.fitness(squadron.type, wish.task)
		if squadron.side != Theatre.BLUE or fit <= 0:
			continue
		var free := Staff.available(war, squadron)
		var open := war.open_field(squadron.base)
		rows.append({"id": squadron.id, "title": squadron.title, "type": Roster.label(squadron.type), "own": squadron.own, "fit": fit, "ready": free > 0 and open,
			"words": "%s, %d ready" % [Facts.base(war, squadron.base), free] if open else Facts.base(war, squadron.base) + " is closed"})
	rows.sort_custom(func(a, b): return [not a.own, not a.ready, -a.fit] < [not b.own, not b.ready, -b.fit])
	_units.fill(rows)
	if not rows.any(func(r): return r.id == wish.squadron and r.ready) and rows:
		var best: Array = rows.filter(func(r): return r.ready)
		wish.squadron = (best if best else rows)[0].id
	_units.reveal(rows.find_custom(func(r): return r.id == wish.squadron))
	_escort.set_pressed_no_signal(wish.task in [Task.STRIKE, Task.OCA])
	_think()


# Another squadron or task: another way.
func _think() -> void:
	var squadron := war.squadron(wish.squadron)
	if squadron == null:
		return
	points = Staff._points(war, Theatre.BLUE, wish.task, war.base_at(squadron.base, Theatre.BLUE), wish.at)
	for point in points:
		if point.name in ["Target", "Station"]:
			point.stay = 1500.0 if wish.task == Task.CAP else (300.0 if wish.task == Task.SWEEP else 0.0)
	_threats = Facts.threats(war, points)
	_sead.set_pressed_no_signal(wish.task in [Task.STRIKE, Task.OCA] and _threats.any(func(t): return t.floor > 40))
	wish.jets = clampi(wish.jets, 1, maxi(1, mini(4, Staff.available(war, squadron))))
	_tell()


func _tell() -> void:
	if points.is_empty():
		return
	wish.leave = maxf(wish.leave, _soonest())
	Ways.time(points, wish.leave + _way_out())
	wish.helpers = []
	if _escort.button_pressed:
		wish.helpers.append(Task.ESCORT)
	if _sead.button_pressed:
		wish.helpers.append(Task.SEAD)
	_jets.text = Facts.many(wish.jets, "jet")
	_leave.text = "Leave " + War.hour(wish.leave)
	_problem = ""
	var squadron := war.squadron(wish.squadron)
	if not war.open_field(squadron.base):
		_problem = "The runway of %s is closed." % war.base_title(squadron.base)
	elif Staff.available(war, squadron) < wish.jets:
		_problem = "%s has no aircraft to spare." % squadron.title
	confirm.disabled = _problem != ""
	_list.picked = wish
	_list.sheet.queue_redraw()
	_units.picked = wish.squadron
	_units.sheet.queue_redraw()
	_facts.queue_redraw()
	_side.take(points, _threats)
	_settle()
	changed.emit()


# Seconds from the brakes to the target along the points as they are now.
func _way_out() -> float:
	return -Ways.time(points, 0.0)


func set_jets(n: int) -> void:
	wish.jets = clampi(n, 1, maxi(1, mini(4, Staff.available(war, war.squadron(wish.squadron)))))
	_tell()


func set_leave(time: float) -> void:
	wish.leave = clampf(time, _soonest(), war.clock + 6 * 3600)
	_tell()


## A turn dragged on the map.
func drag(i: int, at: Vector2) -> void:
	if Ways.turn(points, i):
		points[i].at = Ways.inside(at)
		_tell()


func dropped() -> void:
	_threats = Facts.threats(war, points)
	_facts.queue_redraw()
	_side.take(points, _threats)
	_settle()


## The clock goes on while somebody plans.
func refresh() -> void:
	if wish.is_empty() or not is_visible_in_tree():
		return
	if wish.what == "unit" and war.unit(wish.target) == null or wish.what == "work" and war.places[wish.target].side == Theatre.BLUE:
		begin() # Gone, or ours by now.
	elif wish.leave < _soonest():
		_tell()


# The flight from the side, where the words leave room for it.
func _settle() -> void:
	var y := 142.0 + 22 * clampi(_threats.size(), 1, 2)
	_side.visible = _facts.size.y - y > 96 and points.size() > 0
	_side.position = Vector2(0, y)
	_side.size = Vector2(_facts.size.x, minf(180, _facts.size.y - y))


func _draw_facts() -> void:
	if points.is_empty():
		return
	var wide := _facts.size.x
	_facts.draw_line(Vector2(0, 2), Vector2(wide, 2), Look.LINE)
	Look.write(_facts, Vector2(0, 28), _name(wish.what, wish.target, wish.at), 21, Look.AMBER, Look.BOLD, wide)
	Look.write(_facts, Vector2(0, 49), _known(wish.what, wish.target, wish.at), 17, Look.MUTED, Look.TEXT, wide)
	var far := 0.0
	var on := points[-1]
	for i in points.size():
		far += points[i].at.distance_to(points[i - 1].at) if i else 0.0
		if points[i].name in ["Target", "Station"]:
			on = points[i]
	var x := 0.0
	for cell in [["Take-off", War.hour(points[0].time)], ["On station" if on.name == "Station" else "On target", War.hour(on.time)], ["Home", War.hour(points[-1].time)],
			["Way", Facts.miles(far)], ["Height", Facts.feet(on.height)]]:
		Look.write(_facts, Vector2(x, 76), cell[0], 16, Look.MUTED)
		Look.write(_facts, Vector2(x, 97), cell[1], 17, Look.WHITE, Look.MONO)
		x += wide / 5
	var stores := Roster.stores(war.squadron(wish.squadron).type, wish.task, Theatre.BLUE)
	Look.write(_facts, Vector2(0, 122), "Each jet: " + Facts.listing(stores.map(func(s): return "%d %s" % [s[1], s[0]])), 18, Look.SOFT, Look.TEXT, wide)
	var y := 146.0
	if _problem:
		Look.write(_facts, Vector2(0, y), _problem, 19, Look.RED, Look.BOLD, wide)
		return
	if _threats.is_empty():
		Look.write(_facts, Vector2(0, y), "No known missiles reach this route.", 18, Look.BLUE, Look.TEXT, wide)
	var most := 2 if _side.visible else int((_facts.size.y - y) / 22) + 1
	for row in _threats:
		if y > 146 + 22 * (most - 1) - 1 and _threats.size() > most:
			Look.write(_facts, Vector2(0, y), "And %d more on the way" % (_threats.size() - most + 1), 18, Look.RED)
			break
		Look.write(_facts, Vector2(0, y), row.words, 18, Look.SOFT if row.low else Look.RED, Look.TEXT, wide)
		y += 22


func _order() -> void:
	var made: Variant = Staff.order(war, wish)
	if made is String:
		_problem = made
		_facts.queue_redraw()
		return
	var package: Pieces.Package = made
	var flight := war.flight(package.flights[0])
	if flight.route.size() == points.size():
		for i in points.size():
			if Ways.turn(points, i) and flight.route[i].at != points[i].at:
				flight.route[i].at = points[i].at
		Ways.time(flight.route, flight.on)
		Ways.take_times(flight)
	Facts.take(war, flight, 0)
	points = []
	ordered.emit(package)
