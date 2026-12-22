extends "res://flight/cockpit/viper_page.gd"
## One of the Hornet's three displays. Twenty keys stand around the glass: the lower row
## leads to the pages used most, and MENU lists them all.
const Situation := preload("res://flight/cockpit/hornet_pages/situation.gd")
const Attack := preload("res://flight/cockpit/hornet_pages/attack.gd")
const Racks := preload("res://flight/cockpit/hornet_pages/racks.gd")
const Attitude := preload("res://flight/cockpit/hornet_pages/attitude.gd")
const Status := preload("res://flight/cockpit/hornet_pages/status.gd")
const Checklist := preload("res://flight/cockpit/hornet_pages/checklist.gd")
const NAMES := ["HSI", "RDR", "STORES", "FLIR", "ADI", "ENG", "FCS", "CHKLST", "MENU"]
enum { HSI, RDR, STORES, FLIR, ADI, ENGINES, CONTROLS, CHECKS, MENU }
const GAP := 80.0 # Pixels between the keys.
const LOWER := [HSI, RDR, MENU, STORES, FLIR]
const SHORT := ["HSI", "RDR", "MENU", "STRS", "FLIR"]
## Pages of the menu beside the left and the right keys, from the top.
const SIDES := [[HSI, RDR, STORES, FLIR, ADI], [ENGINES, CONTROLS, CHECKS]]


func _init() -> void:
	titles = NAMES
	map_page = HSI
	pod_page = FLIR
	engine_page = ENGINES


## The page behind a point of the bezel, in sides of the glass, or the next one when the
## point lies on the glass. Keys without a legend keep the page.
func answer(place: Vector2) -> int:
	var at := (place - Vector2.ONE * .5) * Look.SIZE / GAP
	if place.y > .9:
		return LOWER[clampi(roundi(at.x), -2, 2) + 2]
	var side := 0 if place.x < .1 else (1 if place.x > .9 else -1)
	if side < 0 or place.y < .06:
		return page if place.y < .06 else posmod(page + 1, titles.size())
	var row := clampi(roundi(at.y), -2, 2) + 2
	return SIDES[side][row] if page == MENU and row < SIDES[side].size() else page


func _lay(chart: Control) -> void:
	Situation.place(chart, see, Situation.OWN_, Situation.ROSE)


func _body(pen: Look.Stroke) -> void:
	match page:
		HSI: Situation.show(_ink, pen, see)
		RDR: Attack.show(_ink, pen, see)
		STORES: Racks.show(_ink, pen, see)
		FLIR: Camera.draw(_ink, pen, see, pod)
		ADI: Attitude.show(_ink, pen, see)
		ENGINES: Status.engines(_ink, pen, see)
		CONTROLS: Status.controls(_ink, pen, see)
		CHECKS: Checklist.show(_ink, pen, see)
		MENU: _menu(pen)


func _tabs(pen: Look.Stroke) -> void:
	_ink.draw_rect(Rect2(0, 470, Look.SIZE, 42), Color(Look.BACK, .85))
	for i in LOWER.size():
		var at := Vector2(256 + (i - 2) * GAP, 492)
		if LOWER[i] == page:
			Look.tab(_ink, at, SHORT[i], 18, Look.GREEN)
		else:
			pen.text(at + Vector2(0, 9), SHORT[i], 18, .5)
	pen.flush(_ink, Look.GREEN, 1, 2.8)


func _menu(pen: Look.Stroke) -> void:
	for side in 2:
		for row: int in SIDES[side].size():
			var y: float = 256.0 + (row - 2) * GAP
			var x := 16.0 if side == 0 else Look.SIZE - 16
			pen.text(Vector2(x, y + 13), titles[SIDES[side][row]], 27, side)
	pen.flush(_ink, Look.GREEN, 1, 3.4)
	pen.text(Vector2(256, 52), "F/A-18F", 34, .5)
	pen.text(Vector2(256, 236), "%02d:%02d" % [int(see.hour), int(see.hour * 60) % 60], 30, .5)
	pen.flush(_ink, Look.WHITE, 1, 3.6)
	pen.text(Vector2(256, 316), "FUEL %d" % (roundi(see.systems.fuel / 10) * 10), 20, .5)
	pen.flush(_ink, Look.CYAN, 1, 2.8)


func _equipment() -> Array:
	return ["F/A-18F  SUPER HORNET", "MISSION COMPUTER", "AN/APG-79", "INS + GPS", "STORES", "LINK 16", "ENGINES"]
