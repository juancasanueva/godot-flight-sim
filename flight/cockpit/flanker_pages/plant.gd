extends "res://flight/cockpit/flanker_page.gd"
## Right half of the right display: the engines above, and one system of the jet below.
## A missile in flight takes the whole window for the view of its seeker.
const Systems := preload("res://flight/cockpit/flanker_systems.gd")
enum { LG, HYD, FUE, AEP, WPN, SYS, OLS }
const SPLIT := 418.0
const GLOW := Color("ff5a48")
const RAILS := 12 # Points for stores under a Su-35.

var other: Control # The flight instruments beside it, whose page two of its keys turn.


func _init() -> void:
	titles = ["LG", "HYD", "FUE", "AEP", "WPN", "SYS", "OLS"]
	map_page = -1
	pod_page = OLS
	engine_page = LG
	area = Vector2(512, 768)
	super()
	alarm_tab = Vector2(256, 714)
	first = Vector2(43, 26) # Its first key is the seventh of the display.


func legends() -> Array:
	var list := [[TOP, 5, "OLS", to(OLS), page == OLS]]
	if other:
		list += [[TOP, 2, "PFD", PRESS, other.page == 0], [TOP, 3, "TSD", PRESS + 1, other.page == 1]]
	for item in [[0, AEP], [1, HYD], [2, LG], [3, FUE], [4, WPN], [5, SYS]]:
		list.append([BOTTOM, item[0], titles[item[1]], to(item[1]), page == item[1]])
	return list


func press(key: int) -> void:
	if other:
		other.page = key


func refresh() -> void:
	super()
	_video.position.y = 128


func _body(pen: Look.Stroke) -> void:
	if page == OLS:
		Optic.show(_ink, pen, see, pod, Vector2(256, 384), 512)
		return
	_engines(pen)
	pen.line(Vector2(0, SPLIT), Vector2(area.x, SPLIT))
	pen.flush(_ink, Look.GREEN, 1, 2.6)
	match page:
		LG: _gear(pen)
		HYD: _hydraulics(pen)
		FUE: _fuel(pen)
		AEP: _avionics(pen)
		WPN: _weapons(pen)
		SYS: _faults(pen)


# --- Engines ----------------------------------------------------------------------------

func _engines(pen: Look.Stroke) -> void:
	var jet := see.systems as Systems
	for i in 2:
		var x := 78.0 if i == 0 else 290.0
		var running: bool = jet.core[i] > 40
		var word := "FIRE" if jet.lit("FIRE " + "LR"[i]) else ("AFB" if jet.nozzles[i] > 45 and see.throttle > jet.MILITARY else ("RUN" if running else ("START" if jet.core[i] > 3 else "OFF")))
		_cell(pen, Vector2(x, 72), 92, word, 20, GLOW if word == "FIRE" else (Look.AMBER if word in ["START", "OFF"] else Look.GREEN))
		say(pen, Vector2(x, 112), "N2%", 16, Look.GREEN, .5)
		_cell(pen, Vector2(x, 136), 76, str(roundi(jet.core[i])), 24, Look.WHITE)
		say(pen, Vector2(x, 196), "T'", 16, Look.GREEN, .5)
		var hot: bool = jet.egt[i] > 1000
		_cell(pen, Vector2(x, 220), 88, str(roundi(jet.egt[i])), 24, GLOW if hot else Look.CYAN)
		say(pen, Vector2(x, 280), "FF", 16, Look.GREEN, .5)
		_cell(pen, Vector2(x, 304), 100, str(roundi(jet.supply[i] / 10) * 10), 21, Look.WHITE)
		say(pen, Vector2(x, 362), "OIL %.1f" % (jet.pressure[i] * .0689), 17, GLOW if jet.lit("LR"[i] + " OIL") else Look.GREEN, .5)
	# Both nozzles from above: the petals open and the flame grows.
	var middle := Vector2(184, 210)
	for s in [-1, 1]:
		var i := int(s > 0)
		var open := clampf(jet.nozzles[i] / 100, 0, 1)
		var throat := middle + Vector2(s * 26, 90)
		var way := Vector2(0, 1).rotated(-s * lerpf(-.10, .42, open))
		pen.path([middle + Vector2(s * 10, -128), middle + Vector2(s * 24, 40), throat, throat + way * 54])
		for k in 10:
			var at := (middle + Vector2(s * 10, -128)).lerp(middle + Vector2(s * 24, 40), k / 9.0)
			pen.line(at, at + Vector2(s * (13 if k % 3 == 0 else 7), 0))
		var mark := (middle + Vector2(s * 10, -128)).lerp(middle + Vector2(s * 24, 40), 1 - clampf(jet.core[i] / 100, 0, 1))
		pen.flush(_ink, Look.GREEN, 1, 2.8)
		_ink.draw_colored_polygon([mark + Vector2(s * 4, 0), mark + Vector2(s * 26, -9), mark + Vector2(s * 26, 9)], GLOW)
		if see.throttle > jet.MILITARY and jet.core[i] > 60:
			var long := 44 + 50 * (see.throttle - jet.MILITARY) / (1 - jet.MILITARY) + 4 * sin(see.now * 40 + s)
			_ink.draw_colored_polygon([throat + Vector2(-s * 18, 6), throat + Vector2(s * 4, 6), throat + Vector2(-s * 7, 6 + long)], Color(Look.AMBER, .8))
	# Throttles at the right, with the detent of the afterburner.
	say(pen, Vector2(424, 66), "PANELS", 16, Look.GREEN, .5)
	for i in 2:
		var x := 396.0 + i * 56
		var bar := Rect2(x - 11, 96, 22, 250)
		pen.box(bar)
		pen.line(Vector2(x - 17, bar.end.y - bar.size.y * jet.MILITARY), Vector2(x + 17, bar.end.y - bar.size.y * jet.MILITARY))
		pen.flush(_ink, Look.GREEN, 1, 2.4)
		var full_ := bar.size.y * see.throttle * smoothstep(20, 60, jet.core[i])
		_ink.draw_rect(Rect2(x - 8, bar.end.y - full_, 16, full_), Look.AMBER if see.throttle > jet.MILITARY else Look.GREEN)
	say(pen, Vector2(424, 378), "%d%%" % roundi(see.throttle * 100), 20, Look.WHITE, .5)


func _cell(pen: Look.Stroke, at: Vector2, wide: float, words: String, height: float, tone: Color) -> void:
	pen.box(Rect2(at - Vector2(wide * .5, height * .5 + 7), Vector2(wide, height + 14)))
	pen.flush(_ink, Color(tone, .8), 1, 2.4)
	say(pen, at + Vector2(0, height * .5), words, height, tone, .5, 3)


# --- LG ---------------------------------------------------------------------------------

func _gear(pen: Look.Stroke) -> void:
	var jet := see.systems as Systems
	var middle := Vector2(256, 512)
	# The jet from the front.
	pen.path([middle + Vector2(-214, 22), middle + Vector2(-96, 10), middle + Vector2(-46, 2), middle + Vector2(-26, -20), middle + Vector2(0, -34),
		middle + Vector2(26, -20), middle + Vector2(46, 2), middle + Vector2(96, 10), middle + Vector2(214, 22)])
	pen.path([middle + Vector2(-60, 6), middle + Vector2(-60, 34), middle + Vector2(-22, 34), middle + Vector2(-22, 12), middle + Vector2(22, 12), middle + Vector2(22, 34), middle + Vector2(60, 34), middle + Vector2(60, 6)])
	pen.path([middle + Vector2(-58, 2), middle + Vector2(-66, -50)])
	pen.path([middle + Vector2(58, 2), middle + Vector2(66, -50)])
	pen.flush(_ink, Look.GREEN, 1, 3)
	var turned := jet.surfaces()
	for s in [-1, 1]:
		var side := int(s > 0)
		# Flaperons under each wing.
		var drop := clampf(turned.AIL[side] * .5 + jet.flaps * .5, -24, 30)
		_ink.draw_rect(Rect2(middle + Vector2(s * 142 - 40, 30 + minf(0, drop)), Vector2(80, maxf(5, absf(drop)))), Look.GREEN)
		say(pen, middle + Vector2(s * 142, 88), "FLAP %d" % roundi(jet.flaps), 15, Look.GREEN, .5)
		var hot := see.gear and jet.wheels >= 1
		var brake := Vector2(256 + s * 208, 636)
		pen.line(brake, brake + Vector2(0, 74))
		for k in 5:
			pen.line(brake + Vector2(0, k * 18.5), brake + Vector2(-s * 9, k * 18.5))
		pen.flush(_ink, Look.GREEN, 1, 2.4)
		var on := brake + Vector2(-s * 4, 0 if jet.parked and hot else 70)
		_ink.draw_colored_polygon([on, on + Vector2(-s * 15, -8), on + Vector2(-s * 15, 8)], Look.AMBER if jet.parked and hot else Look.WHITE)
	say(pen, Vector2(34, 626), "BRAKE", 14, Look.GREEN)
	say(pen, Vector2(478, 626), "BRAKE", 14, Look.GREEN, 1)
	# Legs: green when locked down, amber on their way, gone when up.
	for x in [0.0, -72.0, 72.0]:
		var top := middle + Vector2(x, 40 if x else 18)
		var down := jet.wheels
		if down <= 0:
			pen.line(top + Vector2(-13, 6), top + Vector2(13, 6))
			pen.flush(_ink, GRAY, 1, 2.6)
			continue
		var tone := Look.GREEN if down >= 1 else Look.AMBER
		var foot := top + Vector2(0, 62 * down)
		_ink.draw_line(top, foot, tone, 5, true)
		_ink.draw_rect(Rect2(foot - Vector2(8, 5), Vector2(16, 30)), tone)
	var word := "GEAR UP" if jet.wheels <= 0 else ("GEAR DOWN" if jet.wheels >= 1 else "GEAR MOVING")
	_cell(pen, Vector2(256, 666), 190, word, 18, Look.AMBER if word == "GEAR MOVING" else Look.GREEN)


# --- The other pages --------------------------------------------------------------------

func _hydraulics(pen: Look.Stroke) -> void:
	var jet := see.systems as Systems
	for i in 2:
		var x := 130.0 + i * 252
		var bad: bool = jet.hydraulic[i] < 2000
		var tone := Look.AMBER if bad else Look.GREEN
		say(pen, Vector2(x, 458), "SYSTEM %d" % (i + 1), 19, Look.GREEN, .5)
		var tank := Rect2(x - 46, 476, 92, 84)
		pen.box(tank)
		pen.flush(_ink, tone, 1, 2.8)
		var level := .82 if not bad else .35
		_ink.draw_rect(Rect2(tank.position + Vector2(4, tank.size.y * (1 - level)), Vector2(84, tank.size.y * level - 4)), Color(tone, .4))
		pen.line(Vector2(x, 560), Vector2(x, 588))
		pen.arc(Vector2(x, 606), 18, 0, TAU, 28)
		pen.line(Vector2(x, 624), Vector2(x, 648))
		pen.flush(_ink, tone, 1, 3)
		say(pen, Vector2(x, 613), "P", 15, tone, .5)
		_cell(pen, Vector2(x, 672), 140, "%d BAR" % jet.bars(i), 18, tone)
		say(pen, Vector2(x + 74, 612), "GEAR" if i == 0 else "BRAKE", 14, Look.GREEN, .5)
	say(pen, Vector2(256, 722), "NORMAL 280", 14, GRAY, .5)


func _fuel(pen: Look.Stroke) -> void:
	var jet := see.systems as Systems
	var held := jet.held()
	var tone := Look.AMBER if jet.lit("BINGO") else Look.GREEN
	var boxes := [Rect2(212, 440, 88, 74), Rect2(196, 522, 120, 92), Rect2(212, 622, 88, 66), Rect2(66, 540, 110, 62), Rect2(336, 540, 110, 62)]
	for i in 5:
		var share: float = (held[mini(i, 3)] as float) / (jet.INTERNAL * jet.PARTS[mini(i, 3)])
		var box: Rect2 = boxes[i]
		_ink.draw_rect(Rect2(box.position + Vector2(0, box.size.y * (1 - share)), Vector2(box.size.x, box.size.y * share)), Color(tone, .38))
		pen.box(box)
		pen.flush(_ink, tone, 1, 2.8)
		say(pen, box.get_center() + Vector2(0, 9), str(roundi(held[mini(i, 3)] * (.5 if i > 2 else 1.0) / 10) * 10), 18, Look.WHITE, .5)
	field(pen, Vector2(20, 462), "TOTAL", str(roundi(jet.fuel / 10) * 10), 178, 16, Look.AMBER if jet.lit("BINGO") else Look.WHITE)
	field(pen, Vector2(20, 490), "FLOW", str(roundi(jet.flow / 10) * 10), 178, 16, Look.WHITE)
	field(pen, Vector2(330, 462), "BINGO", str(roundi(jet.bingo)), 166, 16, Look.WHITE)
	var hours := jet.fuel / maxf(jet.flow, 100)
	field(pen, Vector2(20, 700), "TIME", "%d:%02d" % [mini(int(hours), 9), int(fposmod(hours, 1) * 60)], 178, 16, Look.WHITE)
	field(pen, Vector2(322, 700), "RANGE", "%d KM" % mini(4500, roundi(hours * see.speed * 3.6 / 10) * 10), 172, 15, Look.WHITE)


# Boxes of the avionics: green when they work.
func _avionics(pen: Look.Stroke) -> void:
	var jet := see.systems as Systems
	var hurt := jet.condition
	var boxes := [["RADAR", see.nav.radar], ["OLS", hurt > .45], ["BINS 1", true], ["BINS 2", hurt > .3], ["SDU", hurt > .6], ["RWR", hurt > .45],
		["ECM", hurt > .6], ["CMDS", see.flares != 0], ["TKS", hurt < 1.01], ["NAV", true], ["RALT", see.panel.clearance_ft < 4900], ["SUV", see.nav.armed]]
	for i in boxes.size():
		var at := Vector2(92 + i % 3 * 164, 462 + i / 3 * 66)
		var on: bool = boxes[i][1]
		_cell(pen, at, 142, boxes[i][0], 19, Look.GREEN if on else Look.AMBER)
		say(pen, at + Vector2(0, 33), "OK" if on else "OFF", 12, Look.GREEN if on else Look.AMBER, .5, 2)


func _weapons(pen: Look.Stroke) -> void:
	var middle := Vector2(256, 470)
	# The jet from above, one half and its mirror.
	for s in [-1, 1]:
		var half := []
		for at in [Vector2(0, -42), Vector2(5, -30), Vector2(10, -8), Vector2(20, 12), Vector2(34, 22), Vector2(48, 32), Vector2(214, 74), Vector2(214, 86),
				Vector2(56, 84), Vector2(54, 96), Vector2(96, 122), Vector2(96, 132), Vector2(44, 130), Vector2(38, 142), Vector2(18, 142), Vector2(14, 122), Vector2(0, 126)]:
			half.append(middle + Vector2(at.x * s, at.y))
		pen.path(half)
		pen.line(middle + Vector2(s * 40, 96), middle + Vector2(s * 46, 126)) # Fin.
	pen.flush(_ink, Look.GREEN, 1, 2.8)
	# Heat seekers hang outside, the long ones under the fuselage, bombs and the like between.
	var left := {}
	for item in see.weapons:
		left[Picture.rack(item.code)] = item.count if item.count >= 0 else 4
	for i in RAILS:
		var out := absf(i - 5.5)
		var code: String = "AIM9X" if out > 4 else ("AIM120" if out < 3 else "AGM65")
		var have: int = left.get(code, 0)
		if have > 0:
			left[code] = have - 1
		var at := middle + Vector2((i - 5.5) * 38, 50 + out * 8 - (12 if out < 3 else 0))
		var chosen := see.weapons.any(func(item) -> bool: return item.selected and Picture.rack(item.code) == code)
		var tone := (Look.AMBER if chosen else Look.GREEN) if have > 0 else Color(GRAY, .5)
		pen.path([at + Vector2(-5, 30), at + Vector2(-5, 6), at, at + Vector2(5, 6), at + Vector2(5, 30)], true)
		pen.flush(_ink, tone, 1, 2.8)
	for i in see.weapons.size():
		var item: Dictionary = see.weapons[i]
		var y := 627 + i * 21
		var tone := Look.AMBER if item.selected else (Look.GREEN if item.carried else GRAY)
		say(pen, Vector2(70, y), item.name, 16, tone)
		say(pen, Vector2(290, y), str(item.count) if item.count >= 0 else "RDY", 16, tone, 1)
		if item.selected:
			pen.path([Vector2(46, y - 15), Vector2(58, y - 7), Vector2(46, y)], true)
			pen.flush(_ink, tone, 1, 2.8)
	_cell(pen, Vector2(400, 668), 130, "ARMED" if see.nav.armed else "SAFE", 21, GLOW if see.nav.armed else Look.GREEN)


func _faults(pen: Look.Stroke) -> void:
	var jet := see.systems as Systems
	field(pen, Vector2(24, 456), "AIRFRAME", "%d%%" % roundi(jet.condition * 100), 230, 19, Look.WHITE if jet.condition > .6 else GLOW)
	field(pen, Vector2(290, 456), "APU", "%d%%" % roundi(jet.apu), 190, 19, Look.WHITE)
	pen.line(Vector2(20, 470), Vector2(492, 470))
	pen.flush(_ink, Color(Look.GREEN, .5), 1, 2)
	var list := jet.faults.keys()
	for i in mini(list.size(), 16):
		var grave: bool = String(list[i]).contains("FIRE") or list[i] in ["HYDRAULIC", "CRITICAL"]
		say(pen, Vector2(24 + i / 8 * 250, 498 + i % 8 * 29), list[i], 18, GLOW if grave else Look.AMBER)
	if list.is_empty():
		say(pen, Vector2(256, 600), "ALL SYSTEMS NORMAL", 22, Look.GREEN, .5)
