extends "res://flight/cockpit/flanker_pages/plant.gd"
## The middle window of the wide display: engines and fuel above, and one system of the jet below, first of
## all the landing gear with what moves on the wings. A missile in flight takes the window for its seeker.
const Signs := preload("res://flight/cockpit/felon_pages/signs.gd")
const Jet := preload("res://flight/cockpit/felon_systems.gd")
const SHARE := 306.0 # Between engines and fuel.
const WARM := 1000.0 # Degrees where the red part of the scale begins.


func _init() -> void:
	super()
	area = Vector2(530.7, 768)
	alarm_tab = Vector2(152, 15) # Above the engines, where every page has room.
	back = Signs.NIGHT


func legends() -> Array:
	var list := [[TOP, 4, "OLS", to(OLS), page == OLS]]
	for item in [[0, LG], [1, HYD], [2, FUE], [3, AEP], [4, WPN], [5, SYS]]:
		list.append([BOTTOM, item[0], titles[item[1]], to(item[1]), page == item[1]])
	return list


func spot(edge: int, i: int) -> Vector2:
	match edge:
		TOP: return Vector2(94.1 + i * 87.33, 0)
		BOTTOM: return Vector2(87.4 + i * 87.33, area.y)
	return Vector2(-999, 0) # Its neighbours have the keys of the sides.


func _ready() -> void:
	super()
	Signs.border(self)


func refresh() -> void:
	super()
	_video.position.x = (area.x - 512) * .5


func _body(pen: Look.Stroke) -> void:
	if page == OLS:
		Optic.show(_ink, pen, see, pod, Vector2(area.x * .5, 384), 512)
		return
	_engines(pen)
	_quantity(pen)
	pen.line(Vector2(0, 8), Vector2(0, 740))
	pen.line(Vector2(SHARE, 34), Vector2(SHARE, SPLIT))
	pen.line(Vector2(8, SPLIT), Vector2(area.x - 8, SPLIT))
	pen.flush(_ink, Color(Signs.LINE, .75), 1, 1.8)
	if page == LG:
		_wheels(pen)
		return
	_ink.draw_set_transform(Vector2((area.x - 512) * .5, 0)) # These pages come from a narrower glass.
	match page:
		HYD: _hydraulics(pen)
		FUE: _fuel(pen)
		AEP: _avionics(pen)
		WPN: _weapons(pen)
		SYS: _faults(pen)
	_ink.draw_set_transform(Vector2.ZERO)


# --- Engines ----------------------------------------------------------------------------

func _engines(pen: Look.Stroke) -> void:
	var jet := see.systems as Jet
	say(pen, Vector2(152, 54), "ENGINE DATA", 18, Signs.CYAN_, .5)
	for i in 2:
		var x := 72.0 + i * 160
		var fire: bool = jet.lit("FIRE " + "LR"[i])
		var tone := Look.RED if fire else Signs.LIME
		_scale(pen, Vector2(x, 112), 48, jet.core[i] / 110, .95, str(roundi(jet.core[i])), tone)
		_scale(pen, Vector2(x, 292), 48, jet.egt[i] / 1100, WARM / 1100, str(roundi(jet.egt[i])), Look.RED if jet.egt[i] > WARM else tone)
		say(pen, Vector2(x, 384), "%d" % (roundi(jet.supply[i] / 10) * 10), 18, Look.WHITE, .5)
		say(pen, Vector2(x, 407), "OIL %.1f" % (jet.pressure[i] * .0689), 13, Look.RED if jet.lit("LR"[i] + " OIL") else Signs.LIME, .5, 2.4)
	say(pen, Vector2(152, 94), "RPM", 20, Signs.LINE, .5)
	say(pen, Vector2(152, 274), "EGT", 20, Signs.LINE, .5)
	say(pen, Vector2(152, 384), "KG/H", 14, Signs.LINE, .5, 2.3)
	# Throttle in the middle, with the detent of the afterburner.
	var hub := Vector2(152, 196)
	var wet: bool = see.throttle > jet.MILITARY
	for k in 11:
		var way := Vector2.from_angle(PI + PI * k / 10)
		pen.line(hub + way * 38, hub + way * (30 if k % 5 == 0 else 33))
	pen.arc(hub, 38, PI, TAU, 30)
	pen.flush(_ink, Signs.LINE, 1, 1.8)
	var limit := Vector2.from_angle(PI + PI * jet.MILITARY)
	_ink.draw_line(hub + limit * 28, hub + limit * 41, Look.RED, 3.4, true)
	var hand := Vector2.from_angle(PI + PI * see.throttle)
	_ink.draw_line(hub, hub + hand * 35, Signs.YELLOW if wet else Signs.LIME, 3.4, true)
	Signs.framed(_ink, pen, Rect2(116, 202, 72, 26), "%d" % roundi(see.throttle * 100), 17, Signs.YELLOW if wet else Signs.LIME, 1, 3)
	if wet and jet.core[0] > 60:
		say(pen, Vector2(152, 246), "AFB", 14, Signs.YELLOW, .5, 2.6)


# A round scale that opens at the top, where its figure stands in a box.
func _scale(pen: Look.Stroke, hub: Vector2, r: float, share: float, red: float, words: String, tone: Color) -> void:
	const FROM := PI * 1.02
	const TO := -PI * .14
	for k in 11:
		var way := Vector2.from_angle(lerpf(FROM, TO, k / 10.0))
		pen.line(hub + way * r, hub + way * (r - (9 if k % 5 == 0 else 5)))
	pen.arc(hub, r, lerpf(FROM, TO, red), FROM, 40)
	pen.flush(_ink, Signs.LINE, 1, 1.9)
	_ink.draw_arc(hub, r, TO, lerpf(FROM, TO, red), 10, Look.RED, 4, true)
	var hand := Vector2.from_angle(lerpf(FROM, TO, clampf(share, 0, 1.02)))
	_ink.draw_line(hub, hub + hand * (r - 3), tone, 3.6, true)
	var box := Rect2(hub.x - 44, hub.y - 46, 88, 32)
	_ink.draw_rect(box, back)
	pen.box(box)
	pen.flush(_ink, Signs.LINE, 1, 2)
	say(pen, Vector2(box.end.x - 8, box.end.y - 6), words, 21, tone, 1, 3.4)
	_ink.draw_colored_polygon([Vector2(hub.x, box.position.y), Vector2(hub.x - 6, box.position.y - 9), Vector2(hub.x + 6, box.position.y - 9)], tone)


func _quantity(pen: Look.Stroke) -> void:
	var jet := see.systems as Jet
	say(pen, Vector2(420, 54), "FUEL DATA", 18, Signs.CYAN_, .5)
	var bar := Rect2(326, 70, 16, 300)
	var level := func(kilograms: float) -> float: return bar.end.y - bar.size.y * kilograms / jet.LOADED
	for part in [[0, 1000, Look.RED], [1000, jet.bingo, Signs.YELLOW], [jet.bingo, jet.LOADED, Color("1fc234")]]:
		var top: float = level.call(minf(part[1], jet.fuel))
		var foot: float = level.call(part[0])
		var full_: float = level.call(part[1])
		_ink.draw_rect(Rect2(bar.position.x, full_, bar.size.x, foot - full_), Color(part[2], .20))
		if foot > top:
			_ink.draw_rect(Rect2(bar.position.x, top, bar.size.x, foot - top), part[2])
	for mark in [[0.0, "0"], [1000.0, "1"], [jet.bingo, "%.1f" % (jet.bingo / 1000)], [jet.LOADED, "%.1f" % (jet.LOADED / 1000)]]:
		var y: float = level.call(mark[0])
		pen.line(Vector2(bar.position.x - 5, y), Vector2(bar.end.x + 5, y))
		pen.text(Vector2(bar.end.x + 9, y + 6), mark[1], 13)
	pen.flush(_ink, Signs.LINE, 1, 2)
	var at: float = level.call(jet.fuel)
	_ink.draw_colored_polygon([Vector2(bar.position.x - 1, at), Vector2(bar.position.x - 15, at - 8), Vector2(bar.position.x - 15, at + 8)], Look.WHITE)
	var hours := jet.fuel / maxf(jet.flow, 100)
	var tone := Look.RED if jet.lit("FUEL LOW") else (Signs.YELLOW if jet.lit("BINGO") else Look.WHITE)
	var rows := [[str(roundi(jet.fuel / 10) * 10), "KG REM"], [str(roundi((jet.LOADED - jet.fuel) / 10) * 10), "KG CONS"], [str(roundi(jet.flow / 10) * 10), "KG/H"],
		["%d:%02d" % [mini(int(hours), 9), int(fposmod(hours, 1) * 60)], "TIME"], [str(mini(3500, roundi(hours * see.speed * 3.6 / 10) * 10)), "KM REM"]]
	for i in 5:
		var y := 98.0 + i * 64
		say(pen, Vector2(452, y), rows[i][0], 23 if i == 0 else 19, tone if i == 0 else Look.WHITE, .5, 3.4 if i == 0 else 2.8)
		say(pen, Vector2(452, y + 20), rows[i][1], 13, Signs.LINE, .5, 2.2)


# --- LG ---------------------------------------------------------------------------------

func _wheels(pen: Look.Stroke) -> void:
	var jet := see.systems as Jet
	_wings(pen, jet)
	const X := 318.0
	const END := 516.0
	pen.path([Vector2(X, 452), Vector2(X, 440), Vector2(X + 22, 440)])
	pen.path([Vector2(END, 452), Vector2(END, 440), Vector2(END - 22, 440)])
	pen.flush(_ink, Signs.LINE, 1, 2)
	say(pen, Vector2((X + END) * .5, 447), "LDG GEAR", 17, Signs.LINE, .5)
	var down: float = jet.wheels
	var word := "DN" if down >= 1 else ("UP" if down <= 0 else "--")
	var tone := Signs.LIME if down >= 1 else (Signs.GRAY if down <= 0 else Signs.YELLOW)
	for i in 3:
		Signs.framed(_ink, pen, Rect2(X + 6 + i * 66, 462, 54, 32), word, 20, tone, .5, 3.2)
	var rows := [["FLAPS", "%d" % roundi(jet.flaps)], ["LEVCON", "%d" % roundi(jet.vortex())], ["BRAKE", "ON" if jet.parked and down >= 1 else "OFF"]]
	for i in 3:
		var y := 526.0 + i * 38
		say(pen, Vector2(X, y), rows[i][0], 17, Signs.LINE)
		Signs.framed(_ink, pen, Rect2(END - 72, y - 24, 72, 30), rows[i][1], 17, Signs.YELLOW if rows[i][1] == "ON" else Look.WHITE, 1)
	pen.line(Vector2(X - 6, 618), Vector2(END + 8, 618))
	pen.flush(_ink, Color(Signs.LINE, .75), 1, 1.8)
	# What the hands ask for: roll above, pitch beside it.
	var hub := Vector2(X + 48, 690)
	say(pen, Vector2(hub.x, 640), "ROLL", 14, Signs.LINE, .5, 2.4)
	pen.arc(hub, 40, -PI * .86, -PI * .14, 24)
	for k in 5:
		var way := Vector2.from_angle(lerpf(-PI * .86, -PI * .14, k / 4.0))
		pen.line(hub + way * 40, hub + way * 47)
	pen.flush(_ink, Signs.LINE, 1, 2)
	var way := Vector2.UP.rotated(jet.stick.x * 1.1)
	_ink.draw_colored_polygon([hub + way * 38, hub + way * 24 + way.orthogonal() * 8, hub + way * 24 - way.orthogonal() * 8], Signs.LIME)
	say(pen, Vector2(hub.x, 712), "%+d" % roundi(jet.stick.x * 20), 15, Signs.LIME, .5)
	var rail := X + 128
	say(pen, Vector2(rail + 34, 640), "PITCH", 14, Signs.LINE, .5, 2.4)
	pen.path([Vector2(rail + 9, 652), Vector2(rail, 652), Vector2(rail, 724), Vector2(rail + 9, 724)])
	pen.line(Vector2(rail, 688), Vector2(rail + 7, 688))
	pen.flush(_ink, Signs.LINE, 1, 2)
	var at := 688 + jet.stick.y * 32
	_ink.draw_colored_polygon([Vector2(rail + 2, at), Vector2(rail + 15, at - 7), Vector2(rail + 15, at + 7)], Signs.LIME)
	Signs.framed(_ink, pen, Rect2(rail + 20, 674, 54, 28), "%+d" % roundi(-jet.stick.y * 14), 16, Signs.LIME, 1)


# The jet from above with its surfaces, and what is wrong with it.
func _wings(pen: Look.Stroke, jet: Jet) -> void:
	var middle := Vector2(152, 548)
	const UNIT := 10.6
	Signs.from_above(pen, middle, UNIT)
	pen.flush(_ink, Color(Signs.LINE, .85), 1, 2)
	var turned := jet.surfaces()
	var top := middle - Vector2(0, 10.6 * UNIT)
	var full_ := {"LEV": Jet.DROOP, "AIL": 30.0, "STAB": 22.0}
	for s in [-1, 1]:
		var i := int(s > 0)
		for item in [["LEV", [Vector2(1.35, 4.9), Vector2(2.15, 7), Vector2(1.5, 7), Vector2(1.2, 5.6)], jet.vortex()], ["AIL", [Vector2(6.9, 13.3), Vector2(6.8, 14.2), Vector2(3.4, 14.8), Vector2(3.4, 13.9)], turned.AIL[i]],
				["STAB", [Vector2(3.4, 15.5), Vector2(5.2, 17.7), Vector2(5.2, 18.3), Vector2(3.4, 18.1)], turned.STAB[i]]]:
			var share: float = clampf(absf(item[2]) / full_[item[0]], 0, 1)
			var shape := Signs.half(item[1], top, UNIT, s)
			_ink.draw_colored_polygon(shape, Color(Signs.LIME if share < .85 else Signs.YELLOW, .22 + .6 * share))
	var list := jet.faults.keys()
	list.sort_custom(func(a, b) -> bool: return jet.faults[a] > jet.faults[b])
	for i in mini(list.size(), 3):
		var grave: bool = String(list[i]).contains("FIRE") or list[i] in ["HYDRAULIC", "CRITICAL"]
		say(pen, Vector2(14, 690 + i * 22), list[i], 16, Look.RED if grave else Signs.YELLOW)
	if list.is_empty():
		say(pen, Vector2(14, 690), "SYSTEMS NORMAL", 15, Signs.LIME)
		say(pen, Vector2(14, 712), "ENGINES %s" % ("RUN" if jet.core[0] > 40 and jet.core[1] > 40 else ("START" if jet.apu > 3 else "OFF")), 15, Signs.LIME)


# --- The other pages --------------------------------------------------------------------

func _fuel(pen: Look.Stroke) -> void:
	var jet := see.systems as Jet
	var held := jet.held()
	var tone := Signs.YELLOW if jet.lit("BINGO") else Signs.LIME
	Signs.from_above(pen, Vector2(256, 578), 14)
	pen.flush(_ink, Color(Signs.LINE, .4), 1, 1.8)
	var boxes := [Rect2(214, 470, 84, 60), Rect2(196, 540, 120, 74), Rect2(214, 624, 84, 52), Rect2(84, 574, 98, 50), Rect2(330, 574, 98, 50)]
	for i in 5:
		var share: float = (held[mini(i, 3)] as float) / (jet.LOADED * Jet.CELLS[mini(i, 3)])
		var box: Rect2 = boxes[i]
		_ink.draw_rect(box, back)
		_ink.draw_rect(Rect2(box.position + Vector2(0, box.size.y * (1 - share)), Vector2(box.size.x, box.size.y * share)), Color(tone, .38))
		pen.box(box)
		pen.flush(_ink, tone, 1, 2.6)
		say(pen, box.get_center() + Vector2(0, 9), str(roundi(held[mini(i, 3)] * (.5 if i > 2 else 1.0) / 10) * 10), 18, Look.WHITE, .5)
	field(pen, Vector2(14, 456), "TOTAL", str(roundi(jet.fuel / 10) * 10), 178, 17, tone)
	field(pen, Vector2(330, 456), "BINGO", str(roundi(jet.bingo)), 172, 17, Look.WHITE)
	field(pen, Vector2(14, 706), "FLOW", str(roundi(jet.flow / 10) * 10), 178, 17, Look.WHITE)


func _weapons(pen: Look.Stroke) -> void:
	var middle := Vector2(150, 578)
	Signs.from_above(pen, middle, 14)
	pen.flush(_ink, Color(Signs.LINE, .8), 1, 2)
	# Two long bays one behind the other, and a small one under each wing root.
	var bays := [[Rect2(-12, -52, 24, 58), "AIM120"], [Rect2(-12, 14, 24, 58), "AIM120"], [Rect2(-44, 0, 11, 44), "AIM9X"], [Rect2(33, 0, 11, 44), "AIM9X"]]
	for bay in bays:
		var chosen := see.weapons.any(func(item) -> bool: return item.selected and (item.code == bay[1] or (see.strikes and bay[1] == "AIM120")))
		var box := Rect2(middle + bay[0].position, bay[0].size)
		_ink.draw_rect(box, Color(Signs.YELLOW if chosen else Signs.LIME, .3))
		pen.box(box)
		pen.flush(_ink, Signs.YELLOW if chosen else Signs.LIME, 1, 2.4)
	for i in see.weapons.size():
		var item: Dictionary = see.weapons[i]
		var y := 478 + i * 44
		var tone := Signs.YELLOW if item.selected else (Signs.LIME if item.carried else Signs.GRAY)
		say(pen, Vector2(290, y), Signs.STORES.get(item.code, item.name), 21, tone, 0, 3)
		say(pen, Vector2(496, y), Signs.left(item), 21, tone, 1, 3)
		if item.selected:
			pen.box(Rect2(280, y - 30, 226, 40))
			pen.flush(_ink, tone, 1, 2.2)
	_cell(pen, Vector2(394, 682), 190, "ARMED" if see.nav.armed else "SAFE", 24, GLOW if see.nav.armed else Look.GREEN)
