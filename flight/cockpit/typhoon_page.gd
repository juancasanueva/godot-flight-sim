extends "res://flight/cockpit/viper_page.gd"
## One of the Typhoon's three displays. The window keys around the glass say what they do, and
## those without a word stay dark. The column at the right and the row below lead to the pages.
const Signs := preload("res://flight/cockpit/typhoon_pages/signs.gd")
const Cue := preload("res://flight/cockpit/typhoon_pages/cue.gd")
const Attack := preload("res://flight/cockpit/typhoon_pages/attack.gd")
const Awareness := preload("res://flight/cockpit/typhoon_pages/pilot_awareness.gd")
const Defence := preload("res://flight/cockpit/typhoon_pages/dass.gd")
const Wings := preload("res://flight/cockpit/typhoon_pages/stores.gd")
const Plant := preload("res://flight/cockpit/typhoon_pages/plant.gd")
const BallPage := preload("res://flight/cockpit/typhoon_pages/ball.gd")
const Waypoints := preload("res://flight/cockpit/typhoon_pages/waypoints.gd")
enum { CUE, ATTACK, CHART, TACTICS, DEFENCE, STORES, FUEL, POWER, HYDRO, BALL, POINTS, VIDEO }
const NAMES := ["ACUE", "ATCK", "MAP", "TAC", "DASS", "STOR", "FUEL", "ENG", "HYD", "HUD", "WYPT", "FLIR"]
const RANGED := [ATTACK, CHART, TACTICS]
const RANGE_KEY := 99 # As in station.gd.
## Pages behind the keys at the right of the glass, from the top, and below it.
const BESIDE := [ATTACK, DEFENCE, CHART, VIDEO, BALL, STORES]
const BELOW := [FUEL, POWER, HYDRO, POINTS, CUE]
## The keys, in millimetres from the middle of the glass; typhoon_front.py has the same.
const GLASS := 158.8
const PITCH := 28.7
const DROP := 4.0
const STEP := 25.5

var central := false # This one always has the key for the range of the map.


func _init() -> void:
	titles = NAMES
	map_page = CHART
	pod_page = VIDEO
	engine_page = POWER
	back = Signs.NIGHT
	alarm_frame = Rect2(3, 3, 506, 506)


func refresh() -> void:
	super()
	alarm_tab = Vector2(256, 116) if page in [CHART, TACTICS] else Vector2(256, 66)


func _lay(chart: Control) -> void:
	Awareness.place(chart, see, Awareness.HERE, Awareness.RIM)


func _body(pen: Look.Stroke) -> void:
	match page:
		CUE: Cue.show(_ink, pen, see)
		ATTACK: Attack.show(_ink, pen, see)
		CHART: Awareness.show(_ink, pen, see, true)
		TACTICS: Awareness.show(_ink, pen, see, false)
		DEFENCE: Defence.show(_ink, pen, see)
		STORES: Wings.show(_ink, pen, see)
		FUEL: Plant.fuel(_ink, pen, see)
		POWER: Plant.engines(_ink, pen, see)
		HYDRO: Plant.hydraulics(_ink, pen, see)
		BALL: BallPage.show(_ink, pen, see)
		POINTS: Waypoints.show(_ink, pen, see)
		VIDEO: Camera.draw(_ink, pen, see, pod)


# Their words stand on the keys.
func _tabs(_pen: Look.Stroke) -> void:
	pass


## Words of the keys at the left, at the right and below, each as [lines, which one is in force].
## An empty list stands for a dark key.
func legends() -> Array:
	var left := [[], [], [], [], [], []]
	var ranged := page in RANGED or central
	if ranged:
		left[0] = [["RNG", str(see.nav.km)], -1]
	if page in [CHART, TACTICS]:
		left[1] = [["MAP", "TAC"], int(page == TACTICS)]
	var right := BESIDE.map(func(wanted: int) -> Array: return [["PA" if wanted == CHART else titles[wanted]], 0 if _on(wanted) else -1])
	var below := BELOW.map(func(wanted: int) -> Array: return [[titles[wanted]], 0 if _on(wanted) else -1])
	return [left, right, below]


func _on(wanted: int) -> bool:
	return page == wanted or wanted == CHART and page == TACTICS


## The page behind a point of the bezel, in sides of the glass, or the next one when the point
## lies on the glass. Dark keys keep the page.
func answer(place: Vector2) -> int:
	var at := (place - Vector2.ONE * .5) * GLASS
	if place.y > 1:
		var column := roundi(at.x / STEP) + 2
		return BELOW[column] if column >= 0 and column < 5 else BLANK
	if place.x >= 0 and place.x <= 1:
		return NEXT if place.y >= 0 else BLANK
	var row := roundi((at.y - DROP) / PITCH + 2.5)
	if row < 0 or row > 5:
		return BLANK
	if place.x > 1:
		return BESIDE[row]
	if row == 0 and (page in RANGED or central):
		return RANGE_KEY
	if row == 1 and page in [CHART, TACTICS]:
		return CHART if page == TACTICS else TACTICS
	return BLANK


func _equipment() -> Array:
	return ["TYPHOON", "NAV COMPUTER", "ATTACK COMP", "CAPTOR", "DASS", "LINS + GPS", "STORES"]
