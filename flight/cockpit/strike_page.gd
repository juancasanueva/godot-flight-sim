extends "res://flight/cockpit/f15_page.gd"
## One of the F-15E's three displays. Twenty keys stand around the glass: M, at the lower
## right, brings the menu that lists the pages, and the lower row leads to those used most.
const NAMES := ["ADI", "ARMT", "HSI", "TF", "TSD", "A/A RDR", "A/G RDR", "TEWS", "TPOD", "ENG", "HUD", "BIT", "MENU"]
const LOWER := [AIR, TSD, HSI, ARMT, TPOD]
const SHORT := ["A/A", "TSD", "HSI", "ARMT", "TPOD"]
## Pages of the menu beside the left, right and upper keys; -1 for a key without one.
const SIDES := [[ADI, ARMT, HSI, TF, TSD], [AIR, GROUND, TEWS, TPOD]]
const UPPER := [BIT, -1, ENGINES, HUD, -1]
const GAP := 512.0 / 6.4 # Pixels between the keys.

var advises := false # This one spells out the cautions.
## What another jet with the same frame of keys puts beside them.
var lower := LOWER
var short := SHORT
var sides := SIDES
var upper := UPPER
var badge := "F-15E"


func _init() -> void:
	super()
	titles = NAMES
	alarm_frame = Rect2(3, 3, 506, 506)


func refresh() -> void:
	super()
	alarm_tab = Vector2(320, 444) if page == TEWS else Vector2(256, 92) # Clear of the threats and of ARM.


## The page behind a point of the bezel, in sides of the glass, or the next one when the
## point lies on the glass. Keys without a legend keep the page.
func answer(place: Vector2) -> int:
	var at := (place - Vector2.ONE * .5) * Look.SIZE / GAP
	var column := clampi(roundi(at.x), -2, 2) + 2
	var row := clampi(roundi(at.y), -2, 2) + 2
	if place.y > 1:
		return lower[column]
	if place.y < 0:
		if page == MENU:
			return upper[column] if upper[column] >= 0 else BLANK
		return RANGE_KEY if column == LAST and page in RANGED else BLANK
	if place.x > 1 and row == LAST:
		return MENU
	if place.x >= 0 and place.x <= 1:
		return NEXT
	var side := 0 if place.x < 0 else 1
	return sides[side][row] if page == MENU and row < sides[side].size() else BLANK


func _body(pen: Look.Stroke) -> void:
	if page == MENU:
		_menu(pen)
	else:
		super(pen)


func _tabs(pen: Look.Stroke) -> void:
	_ink.draw_rect(Rect2(0, 476, Look.SIZE, 36), Color(Look.BACK, .85))
	for i in lower.size():
		var at := Vector2(256 + (i - 2) * GAP, 503)
		pen.text(at, short[i], 18, .5)
		if lower[i] == page:
			var half := Look.Stroke.width(short[i], 18) * .5 + 7
			pen.box(Rect2(at + Vector2(-half, -24), Vector2(half * 2, 30)))
	pen.text(Vector2(500, 256 + 2 * GAP + 9), "M", 20, 1)
	if page in RANGED:
		var at := Vector2(256 + 2 * GAP, 24)
		pen.text(at, "RNG %d" % see.nav.km, 18, .5)
		pen.path([at + Vector2(-8, 7), at + Vector2(8, 7), at + Vector2(0, 15)], true)
	pen.flush(_ink, Look.GREEN, 1, 2.8)


func _alert(pen: Look.Stroke) -> void:
	if advises and page != MENU:
		Status.cautions(_ink, pen, see)
	super(pen)


func _menu(pen: Look.Stroke) -> void:
	for side in 2:
		for row: int in sides[side].size():
			var x := 14.0 if side == 0 else Look.SIZE - 14
			pen.text(Vector2(x, 256 + (row - 2) * GAP + 11), titles[sides[side][row]], 23, side)
	for i in upper.size():
		if upper[i] >= 0:
			pen.text(Vector2(256 + (i - 2) * GAP, 34), titles[upper[i]], 23, .5)
	pen.flush(_ink, Look.GREEN, 1, 3.2)
	pen.text(Vector2(256, 222), badge, 32, .5)
	pen.text(Vector2(256, 268), "%02d:%02d" % [int(see.hour), int(see.hour * 60) % 60], 30, .5)
	pen.flush(_ink, Look.WHITE, 1, 3.6)
	pen.text(Vector2(256, 316), "FUEL %d" % (roundi(see.systems.fuel / 10) * 10), 20, .5)
	pen.flush(_ink, Look.CYAN, 1, 2.8)


func _equipment() -> Array:
	return ["F-15E  STRIKE EAGLE", "CENTRAL COMPUTER", "AN/APG-70", "INS + GPS", "PACS", "TEWS", "ENGINES"]
