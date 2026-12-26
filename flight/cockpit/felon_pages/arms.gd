extends "res://flight/cockpit/flanker_page.gd"
## The display above the wide one: stores and how they leave the jet (WPN), the list for start, take-off
## and landing (CHK), and what is wrong (ALR). Its words stand beside green keys.
const Signs := preload("res://flight/cockpit/felon_pages/signs.gd")
const Jet := preload("res://flight/cockpit/felon_systems.gd")
const FRAME := Rect2(5, 5, 630, 470)
const LONG := ["AIM120", "AGM65"] # Stores of the two large bays; the small ones hold the heat seekers.
enum { WPN, CHK, ALR }


func _init() -> void:
	titles = ["WPN", "CHK", "ALR"]
	map_page = -1
	pod_page = -1
	engine_page = CHK
	area = Vector2(640, 480)
	first = Vector2(103.5, 93.2)
	step = Vector2(108.2, 73.4)
	print = 17
	foot = 34
	super()
	alarm_tab = Vector2(320, 416)
	back = Color("0b0c0e")


func _ready() -> void:
	super()
	Signs.border(self)


func legends() -> Array:
	return [[BOTTOM, 0, "WPN", to(WPN), page == WPN], [BOTTOM, 1, "CHK", to(CHK), page == CHK], [BOTTOM, 2, "ALR", to(ALR), page == ALR]]


func _tabs(pen: Look.Stroke) -> void:
	var edge := PackedVector2Array() # A white frame with round corners.
	for corner in 4:
		var hub: Vector2 = [FRAME.position + Vector2(34, 34), Vector2(FRAME.end.x - 34, FRAME.position.y + 34), FRAME.end - Vector2(34, 34), Vector2(FRAME.position.x + 34, FRAME.end.y - 34)][corner]
		for i in 9:
			edge.append(hub + Vector2.from_angle(PI + corner * PI / 2 + i * PI / 16) * 34)
	edge.append(edge[0])
	_ink.draw_polyline(edge, Signs.LINE, 3.4, true)
	for item in legends():
		var at := Vector2(spot(item[0], item[1]).x, 458)
		say(pen, at, item[2], 20, Look.WHITE if item[4] else Color(Signs.LINE, .72), .5, 3.4)
		if item[4]:
			pen.line(at + Vector2(-30, 9), at + Vector2(30, 9))
			pen.flush(_ink, Signs.LIME, 1, 3)
	say(pen, Vector2(spot(BOTTOM, 4).x, 458), clock(see.hour * 3600).left(5), 17, Signs.LINE, .5)


func _body(pen: Look.Stroke) -> void:
	match page:
		WPN: _stores(pen)
		CHK: _list(pen)
		ALR: _alerts(pen)


# --- WPN --------------------------------------------------------------------------------

func _stores(pen: Look.Stroke) -> void:
	var chosen := {}
	for item in see.weapons:
		if item.selected:
			chosen = item
	var armed: bool = see.nav.armed
	var ground: bool = not chosen.is_empty() and chosen.code == "AGM65"
	# Master arm at the corner, hatched while it is safe.
	var master := Rect2(20, 26, 86, 46)
	if not armed:
		for i in 12:
			var x := master.position.x + i * 8 - 8
			pen.line(Vector2(clampf(x, 20, 106), 72 if x > 20 else 72 - (20 - x) * 5), Vector2(minf(x + 10, 106), 26))
		pen.flush(_ink, Color(Signs.LINE, .32), 1, 1.8)
	else:
		_ink.draw_rect(master, Color(Look.RED, .85))
	say(pen, Vector2(63, 46), "MASTER", 13, Look.WHITE, .5)
	say(pen, Vector2(63, 65), "ARM" if armed else "SAFE", 14, Look.WHITE, .5, 3)
	for item in [[1, "OLS", "UNCAGE"], [2, "HMS", "ON"], [3, "N036", "ACT" if see.nav.radar else "STBY"], [4, "AUTO", "TURN"]]:
		say(pen, Vector2(spot(TOP, item[0]).x + 10, 34), item[1], 13, Signs.LINE, .5)
		say(pen, Vector2(spot(TOP, item[0]).x + 10, 52), item[2], 13, Signs.LINE, .5)
	# Kinds of stores, beside the keys at the left.
	for i in see.weapons.size():
		var item: Dictionary = see.weapons[i]
		var y := 100.0 + i * 50
		var tone: Color = Signs.YELLOW if item.selected else (Look.WHITE if item.carried else Signs.GRAY)
		say(pen, Vector2(20, y + 8), Signs.STORES.get(item.code, item.name), 16, tone, 0, 3)
		say(pen, Vector2(162, y + 8), Signs.left(item), 16, tone, 1, 3)
		if item.selected:
			pen.box(Rect2(13, y - 18, 156, 34))
			pen.flush(_ink, tone, 1, 2.4)
	pen.path([Vector2(160, 76), Vector2(178, 76), Vector2(178, 280), Vector2(160, 280)])
	pen.flush(_ink, Signs.GRAY, 1, 2)
	_jet(pen, chosen)
	# At the right: what goes overboard, and the fuze.
	pen.path([Vector2(620, 84), Vector2(516, 84), Vector2(516, 180), Vector2(620, 180)])
	pen.text(Vector2(612, 116), "BAYS", 16, 1)
	pen.text(Vector2(612, 160), "STORES", 16, 1)
	for i in 8:
		pen.text(Vector2(504, 94 + i * 13), "JETTISON"[i], 10, .5)
	pen.flush(_ink, Look.RED, 1, 2.8)
	pen.path([Vector2(620, 198), Vector2(516, 198), Vector2(516, 290), Vector2(620, 290)])
	pen.flush(_ink, Signs.LINE, 1, 2)
	for i in 2:
		var on := ground == (i == 1)
		say(pen, Vector2(612, 228 + i * 44), ["A/A", "A/S"][i], 17, Signs.YELLOW if on else Signs.LINE, 1)
	for i in 4:
		say(pen, Vector2(504, 216 + i * 18), "FUZE"[i], 11, Signs.GRAY, .5)
	_solution(pen, chosen)


# The jet from ahead with its bays, and a round missile in each place that is loaded.
func _jet(pen: Look.Stroke, chosen: Dictionary) -> void:
	var middle := Vector2(336, 178)
	const UNIT := 20.5
	Signs.from_ahead(pen, middle, UNIT)
	pen.flush(_ink, Look.WHITE, 1, 3)
	var left := {}
	for item in see.weapons:
		left[item.code] = int(Signs.left(item))
	var heavy: String = chosen.code if not chosen.is_empty() and chosen.code in LONG else "AIM120"
	for i in 4:
		var loaded: bool = i < left.get(heavy, 0)
		_round(pen, middle + Vector2((i - 1.5) * 15, 26), loaded, not chosen.is_empty() and chosen.code == heavy)
	for s in [-1, 1]:
		_round(pen, middle + Vector2(s * 66, 14), left.get("AIM9X", 0) > int(s > 0), not chosen.is_empty() and chosen.code == "AIM9X")
		say(pen, middle + Vector2(s * 104, 20), "2" if s < 0 else "3", 11, Signs.GRAY, .5)
	say(pen, middle + Vector2(0, 58), "1", 11, Signs.GRAY, .5)


func _round(pen: Look.Stroke, at: Vector2, loaded: bool, chosen: bool) -> void:
	var tone := Signs.YELLOW if chosen else Signs.LIME
	if loaded:
		_ink.draw_circle(at, 6, tone, true, -1, true)
	pen.arc(at, 6.6, 0, TAU, 16)
	pen.flush(_ink, tone if loaded else Signs.GRAY, 1, 2)


func _solution(pen: Look.Stroke, chosen: Dictionary) -> void:
	var gun: bool = chosen.is_empty() or chosen.code == "GUN"
	for i in 2:
		var y := 324.0 + i * 42
		pen.line(Vector2(20, y - 7), Vector2(150, y - 7))
		pen.flush(_ink, Signs.GRAY, 1, 2)
		say(pen, Vector2(164, y), ["RATE", "BURST"][i] if gun else ["R MAX", "TARGET"][i], 15, Signs.LINE)
		var words: String = ["1800", "0.5 S"][i] if gun else [("%s KM" % Look.range_text(see.reach)) if see.reach > 0 else "----",
			("%s KM" % Look.range_text(see.target.distance)) if see.target else "NONE"][i]
		Signs.framed(_ink, pen, Rect2(250, y - 25, 130, 34), words, 18, Look.WHITE, .5, 3)
	var state := "LAUNCH" if see.shoot else ("READY" if see.nav.armed else "SAFE")
	if state != "LAUNCH" or Signs.flash(see):
		Signs.framed(_ink, pen, Rect2(410, 306, 204, 62), state, 32, Look.RED if state == "LAUNCH" else (Signs.YELLOW if state == "READY" else Signs.LIME), .5, 4.6)
	pen.line(Vector2(20, 396), Vector2(620, 396))
	pen.flush(_ink, Color(Signs.LINE, .5), 1, 1.8)
	say(pen, Vector2(20, 422), "BAYS CLOSED" if not see.shoot else "BAY OPEN", 14, Signs.LINE)
	say(pen, Vector2(620, 422), "CH %d  FL %d" % [see.chaff if see.chaff >= 0 else 120, see.flares if see.flares >= 0 else 60], 14, Signs.LINE, 1)


# --- CHK and ALR ------------------------------------------------------------------------

## Lines of the list: what, how it stands, and whether that is as it should be.
static func lines(see: Picture) -> Array:
	var jet := see.systems as Jet
	if see.panel.clearance_ft < 30:
		return [["GENERATOR 1", "ON" if not jet.lit("L GEN") else "OFF", not jet.lit("L GEN")], ["GENERATOR 2", "ON" if not jet.lit("R GEN") else "OFF", not jet.lit("R GEN")],
			["HYDRAULICS", "%d BAR" % jet.bars(0), not jet.lit("HYDRAULIC")], ["FLY BY WIRE", "NORM" if not jet.lit("FCS") else "DIRECT", not jet.lit("FCS")],
			["N036 RADAR", "ON" if see.nav.radar else "STBY", see.nav.radar], ["PARK BRAKE", "ON" if jet.parked else "OFF", not jet.parked],
			["MASTER ARM", "ARM" if see.nav.armed else "SAFE", not see.nav.armed], ["CANOPY", "LOCKED", true]]
	return [["GEAR", "DOWN" if jet.wheels >= 1 else ("UP" if jet.wheels <= 0 else "MOVING"), jet.wheels >= 1], ["FLAPS", "%d" % roundi(jet.flaps), jet.flaps >= 30],
		["SPEED", "%d" % roundi(see.speed * 3.6), see.speed * 3.6 < 330], ["ALPHA", "%.1f" % jet.alpha, jet.alpha < 13],
		["FUEL", "%d" % (roundi(jet.fuel / 10) * 10), not jet.lit("FUEL LOW")], ["HYDRAULICS", "%d BAR" % jet.bars(0), not jet.lit("HYDRAULIC")],
		["MASTER ARM", "ARM" if see.nav.armed else "SAFE", not see.nav.armed], ["CHUTE", "READY", true]]


func _list(pen: Look.Stroke) -> void:
	say(pen, Vector2(320, 44), "TAKE-OFF" if see.panel.clearance_ft < 30 else "LANDING", 21, Look.WHITE, .5, 3.4)
	var rows := lines(see)
	for i in rows.size():
		var y := 86.0 + i * 42
		var tone := Signs.LIME if rows[i][2] else Signs.YELLOW
		pen.line(Vector2(24, y + 12), Vector2(616, y + 12))
		pen.flush(_ink, Color(Signs.LINE, .25), 1, 1.4)
		say(pen, Vector2(34, y), rows[i][0], 20, Signs.LINE, 0, 3)
		say(pen, Vector2(560, y), rows[i][1], 20, tone, 1, 3)
		var box := Rect2(578, y - 21, 22, 22)
		pen.box(box)
		if rows[i][2]:
			pen.path([box.position + Vector2(4, 11), box.position + Vector2(10, 18), box.position + Vector2(22, -4)])
		pen.flush(_ink, tone, 1, 2.8)


func _alerts(pen: Look.Stroke) -> void:
	var jet := see.systems as Jet
	say(pen, Vector2(320, 44), "ALERTS", 21, Look.WHITE, .5, 3.4)
	var list := jet.faults.keys()
	list.sort_custom(func(a, b) -> bool: return jet.faults[a] > jet.faults[b])
	for i in mini(list.size(), 14):
		var grave: bool = String(list[i]).contains("FIRE") or list[i] in ["HYDRAULIC", "CRITICAL"]
		say(pen, Vector2(34 + i / 7 * 300, 92 + i % 7 * 46), list[i], 23, Look.RED if grave else Signs.YELLOW, 0, 3.6)
	if list.is_empty():
		say(pen, Vector2(320, 240), "ALL SYSTEMS NORMAL", 26, Signs.LIME, .5, 3.8)
	say(pen, Vector2(620, 424), "AIRFRAME %d%%" % roundi(jet.condition * 100), 16, Signs.LINE, 1)
