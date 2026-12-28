extends Control
## The briefing: what is going on, the task, the target as far as it is known, the way with
## its threats on a map and from the side, weapons, company and the runway. Then: fly.
const Look := preload("res://flight/campaign/screen/look.gd")
const Facts := preload("res://flight/campaign/screen/facts.gd")
const Map := preload("res://flight/campaign/screen/map.gd")
const Profile := preload("res://flight/campaign/screen/profile.gd")
const Symbols := preload("res://flight/campaign/screen/symbols.gd")
const War := preload("res://flight/campaign/war.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Pieces := preload("res://flight/campaign/pieces.gd")
const Intel := preload("res://flight/campaign/intel.gd")
const Skies := preload("res://flight/campaign/skies.gd")
const Strip := preload("res://flight/campaign/screen/strip.gd")
const Task := Roster.Task
const LEFT := 500.0
const JOBS := {
	Task.CAP: "Hold the station over %s and shoot down whoever comes through.", Task.SWEEP: "Fly towards %s ahead of the others and clear the sky of fighters.",
	Task.ESCORT: "Stay with the package to %s and keep the fighters off it.", Task.SEAD: "Destroy the radar of %s, or keep it off the air while the others pass.",
	Task.STRIKE: "Destroy the installations of %s.", Task.OCA: "Close the runways of %s, then hit what stands beside them.",
	Task.CAS: "Our troops are in battle. Destroy the vehicles of %s.", Task.INTERDICT: "Destroy the vehicles of %s before they reach the front.",
	Task.SHIPS: "Sink the ships of %s.", Task.RECON: "Bring pictures of %s. Pass over it and come home.",
	Task.INTERCEPT: "Find the intruder near %s and shoot it down."}

signal flown(flight: Pieces.Flight)
signal left

var war: War
var flight: Pieces.Flight
var map := Map.new()
var flying := Look.button("Fly", "Primary")
var back := Look.button("Back to the map")
var _profile := Profile.new()
var _steps := Strip.Steps.new()
var _scroll := ScrollContainer.new()
var _page := Control.new()
var _seats := HBoxContainer.new()


func _init() -> void:
	add_child(map)
	add_child(_profile)
	add_child(_steps)
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_page.size_flags_horizontal = SIZE_EXPAND_FILL
	_page.draw.connect(_draw_page)
	_page.mouse_filter = MOUSE_FILTER_PASS
	_scroll.add_child(_page)
	add_child(_scroll)
	_seats.add_theme_constant_override("separation", 6)
	add_child(_seats)
	add_child(flying)
	add_child(back)
	flying.add_theme_font_size_override("font_size", 23)
	flying.pressed.connect(func(): flown.emit(flight))
	back.pressed.connect(func(): left.emit())
	map.margins = Vector4(40, 40, 40, 40)
	resized.connect(_layout)


func open(new_war: War, new: Pieces.Flight) -> void:
	war = new_war
	flight = new
	map.show_war(war)
	map.selected = flight.id
	map.refresh()
	for old in _seats.get_children():
		_seats.remove_child(old)
		old.queue_free()
	var group := ButtonGroup.new()
	for seat in Facts.open_seats(war, flight):
		var button := Look.button("Seat %d" % (seat + 1), "Choice", true)
		button.button_group = group
		button.custom_minimum_size.y = 40
		button.button_pressed = flight.seat == seat
		button.pressed.connect(func():
			Facts.take(war, flight, seat)
			_page.queue_redraw())
		_seats.add_child(button)
	flying.disabled = Facts.open_seats(war, flight) == 0
	_steps.fill(Facts.steerpoints(flight))
	_profile.take(flight.route, Facts.threats(war, flight.route))
	_scroll.scroll_vertical = 0
	_layout()
	map.show_route(flight.route, true)


func _layout() -> void:
	var low := 190.0
	map.position = Vector2(LEFT, 0)
	map.size = Vector2(size.x - LEFT, size.y - low)
	var table := 400.0
	_profile.position = Vector2(LEFT, size.y - low)
	_profile.size = Vector2(size.x - LEFT - table, low)
	_steps.position = Vector2(size.x - table + 18, size.y - low + 38)
	_steps.size = Vector2(table - 26, low - 44)
	_scroll.position = Vector2(28, 104)
	_scroll.size = Vector2(LEFT - 40, size.y - 104 - 130)
	_seats.position = Vector2(28, size.y - 116)
	flying.position = Vector2(28, size.y - 66)
	flying.size = Vector2(190, 46)
	back.position = Vector2(228, size.y - 66)
	back.size = Vector2(170, 46)
	if flight:
		_page.custom_minimum_size.y = _write_page(false)
		map.show_route(flight.route, true)
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Look.PANEL)
	draw_line(Vector2(LEFT + .5, 0), Vector2(LEFT + .5, size.y), Look.LINE)
	draw_line(Vector2(LEFT, size.y - 190.5), Vector2(size.x, size.y - 190.5), Look.LINE)
	draw_line(Vector2(size.x - 400.5, size.y - 190), Vector2(size.x - 400.5, size.y), Look.LINE)
	Look.write(self, Vector2(size.x - 382, size.y - 164), "Steerpoints", 18, Look.MUTED)
	if flight == null:
		return
	Symbols.flight(self, Vector2(50, 54), Theatre.BLUE, -PI / 2, Look.AMBER, flight.task, 1.8)
	Look.write(self, Vector2(86, 52), flight.title, 34, Look.WHITE, Look.BOLD, LEFT - 100)
	Look.write(self, Vector2(86, 78), "%s, %s" % [Roster.TASK_TITLES[flight.task], War.stamp(flight.leave)], 19, Look.AMBER, Look.TEXT, LEFT - 100)
	draw_line(Vector2(28, size.y - 128.5), Vector2(LEFT - 28, size.y - 128.5), Look.LINE)


func _draw_page() -> void:
	if flight:
		_write_page(true)


# Head lines and paragraphs, one below the other. Gives the height of them all.
func _write_page(for_real: bool) -> float:
	var y := 0.0
	var wide := LEFT - 66
	for part in texts():
		if for_real:
			Look.write(_page, Vector2(0, y + 18), part[0], 18, Look.MUTED)
		y += 26
		for words: Variant in part.slice(1):
			var line: String = words[0] if words is Array else words
			var color: Color = words[1] if words is Array else Look.WHITE
			if for_real:
				Look.lines(_page, Vector2(0, y + 17), line, wide, 19, color)
			y += Look.tall(line, wide, 19) + 1
		y += 13
	return y


## Everything there is to say, in parts of a head line and its lines.
func texts() -> Array:
	var package := war.package(flight.package)
	var squadron := war.squadron(flight.squadron)
	var out := [["Situation", _situation()]]
	out.append(["Task", JOBS.get(flight.task, "Fly to %s.") % _target(package)])
	var target := ["Target"] + _about(package)
	out.append(target)
	var field := war.base_title(squadron.base)
	var strip := "Its catapults are ready." if squadron.base == War.CARRIER else ("The runway is open." if war.open_field(squadron.base) else "The runway is closed: you wait for the engineers.")
	out.append(["Take-off and landing", "%s at %s, home at %s. %s" % [field, War.hour(flight.leave), War.hour(flight.home), strip]])
	out.append(["Weapons", ["%s %s, each with" % [Facts.aircraft(flight), squadron.title], Look.WHITE]]
		+ flight.stores.map(func(s): return ["%d %s. %s" % [s[1], s[0], Facts.STORES.get(s[0], "")], Look.SOFT]))
	var threats := Facts.threats(war, flight.route)
	out.append(["Threats on the route"] + (_threats(threats) if threats
		else [["No known missiles reach this route.", Look.BLUE]]))
	var others := Facts.partners(war, flight)
	out.append(["Working with you"] + (others.map(func(o): return ["%s: %s" % [o.role, o.words], Look.SOFT]) if others else [["Nobody. You are on your own.", Look.SOFT]]))
	return out


func _threats(list: Array[Dictionary]) -> Array:
	var out := []
	for row in list:
		out.append([row.words + ".", Look.SOFT if row.low else Look.RED])
		out.append([row.news[0].to_upper() + row.news.substr(1) + ".", Look.MUTED])
	return out


func _target(package: Pieces.Package) -> String:
	if package == null:
		return "the target"
	if package.what == "work":
		return Theatre.PLACES[package.target].title
	if package.what == "unit":
		var unit := war.unit(package.target)
		return unit.title if unit else "the enemy near " + Theatre.name_near(package.at)
	return Theatre.name_near(package.at)


func _about(package: Pieces.Package) -> Array:
	if package == null:
		return ["Unknown"]
	if package.what == "work":
		var site := war.places[package.target]
		var pictures := "Last pictures %s." % Facts.ago(maxf(0, war.clock - site.scouted))
		# A place without buildings has no damage to tell.
		if site.works:
			pictures = "%s. %s" % [Facts.damage(war, package.target), pictures]
		return ["%s, %s." % [Theatre.PLACES[package.target].title, Theatre.KIND_NAMES[Theatre.PLACES[package.target].kind].to_lower()],
			[pictures, Look.SOFT]]
	if package.what == "unit":
		var unit := war.unit(package.target)
		if unit == null or not Facts.knows(war, unit):
			return ["Nobody has seen them lately. They were near %s." % Theatre.name_near(package.at)]
		var words := "Seen near %s %s." % [Theatre.name_near(Intel.spot(war, Theatre.BLUE, unit)), Facts.ago(war.clock - unit.seen)]
		if war.clock - unit.seen < Facts.COUNTED:
			words += " %s of %d left." % [Facts.many(unit.vehicles.size(), "vehicle"), unit.full]
		return ["%s, %s." % [unit.title, Facts.kind_title(unit.kind)], [words, Look.SOFT]]
	return ["The sky over %s." % Theatre.name_near(package.at)]


func _situation() -> String:
	var ours := war.held(Theatre.BLUE)
	var out := "We hold %d of %d places." % [ours, Theatre.PLACES.size()]
	var battles := {}
	for row in Facts.units(war):
		if row.fighting:
			battles[Theatre.name_near(row.at if row.to < 0 else Theatre.PLACES[row.to].at)] = true
	if battles:
		out += " There is fighting near %s." % Facts.listing(battles.keys())
	else:
		out += " The front is quiet."
	var closed := war.airfields(Theatre.RED).filter(func(i): return not Facts.airfield(war, i).open).size()
	var all := war.airfields(Theatre.RED).size()
	out += " The invasion has %s, %s." % [Facts.many(all, "airfield"), "all open" if closed == 0 else ("none of them open" if closed == all else "%d closed" % closed)]
	return out
