extends "res://flight/cockpit/viper_page.gd"
## One of the F-22's four displays. White keys stand around the glass: those above and below lead
## to the pages, and MENU puts the whole list beside the keys at the sides.
const Signs := preload("res://flight/cockpit/raptor_pages/signs.gd")
const Situation := preload("res://flight/cockpit/raptor_pages/situation.gd")
const Attack := preload("res://flight/cockpit/raptor_pages/attack.gd")
const Defence := preload("res://flight/cockpit/raptor_pages/defence.gd")
const Bays := preload("res://flight/cockpit/raptor_pages/stores.gd")
const Plant := preload("res://flight/cockpit/raptor_pages/plant.gd")
const Surfaces := preload("res://flight/cockpit/raptor_pages/surfaces.gd")
const Attitude := preload("res://flight/cockpit/strike_pages/attitude.gd")
enum { SIT, ATK, DEF, STORES, POWER, FUEL, CONTROLS, CHART, VIDEO, ADI, MENU }
const NAMES := ["SIT", "ATK", "DEF", "SMS", "ENG", "FUEL", "FCS", "MAP", "VID", "ADI", "MENU"]
const RANGED := [SIT, ATK, CHART]
const RANGE_KEY := 99 # As in station.gd.
const FILM := .84 # Size of the camera picture and the attitude page, in sides of the glass.
## Pages behind the keys above and below the glass.
const ABOVE := [MENU, POWER, FUEL, STORES, CONTROLS]
const BELOW := [SIT, ATK, DEF, CHART, VIDEO]
## The main display has the keypad over its upper keys.
const GRAND := [RANGE_KEY, SIT, MENU, ATK, DEF]
## What the menu lists beside the keys at the left and at the right.
const SIDES := [[SIT, ATK, DEF, CHART, VIDEO], [POWER, FUEL, STORES, CONTROLS, ADI]]

var grand := false # The main display.
var gap := 22.4 / 158.8 * Look.SIZE # Pixels between the keys,
var drop := 14 / 158.8 * Look.SIZE # and how far those at the sides stand below the middle.


func _init() -> void:
	titles = NAMES
	map_page = CHART
	pod_page = VIDEO
	engine_page = POWER
	back = Signs.NIGHT
	alarm_frame = Rect2(3, 3, 506, 506)


func enlarge() -> void:
	grand = true
	gap = 27.6 / 203.2 * Look.SIZE
	drop = 16 / 203.2 * Look.SIZE


func refresh() -> void:
	super()
	# The picture and the box around the target share one scale.
	_video.size = Vector2.ONE * FILM * Look.SIZE
	_video.position = Vector2.ONE * (1 - FILM) * .5 * Look.SIZE
	alarm_tab = Vector2(256, 430) if page in [SIT, CHART] else Vector2(256, 62)


func _lay(chart: Control) -> void:
	Situation.place(chart, see, Situation.HERE, Situation.REACH)


func _body(pen: Look.Stroke) -> void:
	match page:
		SIT: Situation.show(_ink, pen, see, false)
		CHART: Situation.show(_ink, pen, see, true)
		ATK: Attack.show(_ink, pen, see)
		DEF: Defence.show(_ink, pen, see)
		STORES: Bays.show(_ink, pen, see)
		POWER: Plant.engines(_ink, pen, see)
		FUEL: Plant.fuel(_ink, pen, see)
		CONTROLS: Surfaces.show(_ink, pen, see)
		VIDEO:
			# Smaller than the glass, or the legends of the keys would cover its own words.
			_ink.draw_set_transform(Vector2(1, 1) * (1 - FILM) * .5 * Look.SIZE, 0, Vector2(FILM, FILM))
			Camera.draw(_ink, pen, see, pod)
			_ink.draw_set_transform(Vector2.ZERO)
		ADI: Attitude.show(_ink, pen, see, false, FILM)
		MENU: _menu(pen)


## The page behind a point of the bezel, in sides of the glass, or the next one when the point
## lies on the glass. Keys without a legend keep the page.
func answer(place: Vector2) -> int:
	var at := (place - Vector2.ONE * .5) * Look.SIZE
	var column := clampi(roundi(at.x / gap), -2, 2) + 2
	var row := clampi(roundi((at.y - drop) / gap), -2, 2) + 2
	if place.y > 1:
		var wanted: int = (GRAND if grand else BELOW)[column]
		return page if wanted == RANGE_KEY and page not in RANGED else wanted
	if place.y < 0:
		return page if grand else ABOVE[column]
	if place.x >= 0 and place.x <= 1:
		return posmod(page + 1, titles.size())
	var side := 0 if place.x < 0 else 1
	if page == MENU:
		return SIDES[side][row]
	return RANGE_KEY if side == 1 and row == 0 and not grand and page in RANGED else page


func _tabs(_pen: Look.Stroke) -> void:
	var rows := [[GRAND, 488.0]] if grand else [[ABOVE, 24.0], [BELOW, 488.0]]
	for item in rows:
		for i in 5:
			var wanted: int = item[0][i]
			if wanted == RANGE_KEY and page not in RANGED:
				continue
			var words: String = "%d" % see.nav.km if wanted == RANGE_KEY else titles[wanted]
			if wanted == RANGE_KEY:
				Signs.plaque(_ink, Vector2(256 + (i - 2) * gap, item[1] - 23), "RNG", 17, Look.GREEN)
			Signs.plaque(_ink, Vector2(256 + (i - 2) * gap, item[1]), words, 17, Look.WHITE if wanted == page else Look.GREEN, wanted == page)
	if not grand and page in RANGED:
		for line in 2:
			Signs.plaque(_ink, Vector2(484, 256 + drop - 2 * gap + line * 22 - 11), ["RNG", str(see.nav.km)][line], 15, Look.WHITE)


func _menu(pen: Look.Stroke) -> void:
	for side in 2:
		for row in 5:
			var words: String = titles[SIDES[side][row]]
			var x := 14.0 if side == 0 else Look.SIZE - 14
			pen.text(Vector2(x, 256 + drop + (row - 2) * gap + 11), words, 23, side)
	pen.flush(_ink, Look.GREEN, 1, 3.2)
	pen.path(Signs.outline(Signs.HALF, Vector2(256, 236), 0, 92), true)
	pen.flush(_ink, Look.WHITE, 1, 3)
	pen.text(Vector2(256, 372), "F-22A", 26, .5)
	pen.text(Vector2(256, 408), "%02d:%02d" % [int(see.hour), int(see.hour * 60) % 60], 24, .5)
	pen.flush(_ink, Look.WHITE, 1, 3.3)


func _equipment() -> Array:
	return ["F-22A  RAPTOR", "CIP 1", "CIP 2", "AN/APG-77", "AN/ALR-94", "INS + GPS", "STORES"]
