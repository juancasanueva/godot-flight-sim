extends "res://flight/cockpit/f15_page.gd"
## One window of the F-15EX's large display. A tap on a legend brings its page, M brings the
## menu, and a tap in the middle turns the page. Small windows show the page alone.
const Ball := preload("res://flight/cockpit/eagle_pages/attitude.gd")
const Controls := preload("res://flight/cockpit/eagle_pages/controls.gd")
const Situation := preload("res://flight/cockpit/eagle_pages/situation.gd")
const Search := preload("res://flight/cockpit/eagle_pages/search.gd")
const Warfare := preload("res://flight/cockpit/eagle_pages/warfare.gd")
const Night := preload("res://flight/cockpit/eagle_pages/night.gd")
## The F-15E's pages have the names that the F-15EX gives them, and more follow.
const TITLES_ := ["ADI", "ARMT", "HSI", "TF", "TSD", "ATTACK", "A/G RDR", "EW-P", "TGT IR", "ENG", "HUD", "BIT", "MENU", "FCS", "SIT-P", "IRST", "N-F"]
const FCS := MENU + 1
const SIT := MENU + 2
const SEARCH := MENU + 3
const CAMERA := MENU + 4
const LOWER := [AIR, TSD, TEWS, ARMT, TPOD]
## Pages of the menu beside each edge of the window; -1 where nothing stands.
const SIDES := [[ADI, ARMT, HSI, TF, TSD], [AIR, GROUND, TEWS, TPOD]]
const UPPER := [BIT, -1, ENGINES, HUD, -1]
const UNDER := [CAMERA, -1, SIT, FCS, SEARCH]
const LENS := 18.1 # Degrees across the head-up display, so that its symbols fit the camera's picture.
const GAP := 512.0 / 6 # Pixels between the legends.
const EDGE := .11 # Share of the window beside each edge that belongs to the legends.
const CHOSEN := Color("59b8ff")
const BOXES := Color(.62, .74, .92, .13)
## What reports in each window at power up.
const UNITS := [["ADCP II", "SOFTWARE S9", "MEMORY"], ["FCC CH 1", "FCC CH 2", "FCC CH 3", "FCC CH 4"], ["F-15EX  EAGLE II", "LARGE DISPLAY", "TOUCH", "EGI 1", "EGI 2", "DATA LINK"],
	["AN/APG-82", "BEAM", "COOLING"], ["CHART", "TERRAIN"], ["EPAWSS", "RECEIVERS", "CMWS"], ["PACS", "STATIONS", "GUN"], ["TACAN", "ILS", "RALT"]]

var grand := true # Large enough for its legends.
var chosen := false # Small windows swap their page with this one.
var place := 0 # Among the windows.


func _init() -> void:
	super()
	titles = TITLES_
	back = Color("060f1f")
	alarm_frame = Rect2(3, 3, 506, 506)
	alarm_tab = Vector2(256, 440)


func refresh() -> void:
	super()
	if page == SIT:
		_chart.visible = shown()
		Situation.lay(_chart, see)
	_chart.modulate = Color(.62, .66, .74) if page == SIT else Color.WHITE
	if page == CAMERA:
		_video.visible = shown() and pod.mode == Pod.AHEAD
		_video.material.set_shader_parameter("clock", fposmod(see.now, 10))
		_video.material.set_shader_parameter("lost", 0.0)
		_video.modulate = Color(.25, .34, .20)


## The page behind a point of the window, in shares of its side.
func answer(at: Vector2) -> int:
	var column := clampi(roundi((at.x - .5) * 6), -2, 2) + 2
	var row := clampi(roundi((at.y - .5) * 6), -2, 2) + 2
	if at.y > 1 - EDGE:
		var under: int = UNDER[column] if page == MENU else LOWER[column]
		return under if under >= 0 else page
	if at.y < EDGE:
		if page == MENU:
			return UPPER[column] if UPPER[column] >= 0 else page
		return RANGE_KEY if column == LAST and (page in RANGED or page == SIT) else page
	if at.x > 1 - EDGE and row == LAST:
		return MENU
	if page == MENU and (at.x < EDGE or at.x > 1 - EDGE):
		var side := int(at.x > .5)
		return SIDES[side][row] if row < SIDES[side].size() else page
	return posmod(page + 1, titles.size())


## True for the middle of the window, away from every legend.
func inside(at: Vector2) -> bool:
	return Rect2(EDGE, EDGE, 1 - 2 * EDGE, 1 - 2 * EDGE).has_point(at)


func _body(pen: Look.Stroke) -> void:
	if grand and page != MENU:
		_boxes()
	match page:
		ADI: Ball.show(_ink, pen, see)
		TEWS: Warfare.show(_ink, pen, see)
		FCS: Controls.show(_ink, pen, see)
		SIT: Situation.show(_ink, pen, see)
		SEARCH: Search.show(_ink, pen, see)
		CAMERA: Night.show(_ink, pen, see, mirror, mirror_region, pod.mode == Pod.AHEAD)
		MENU: _menu(pen)
		_: super(pen)


# Where a finger may press.
func _boxes() -> void:
	const SIDE := 62.0
	for i in 5:
		var at := 256 + (i - 2) * GAP - SIDE * .5
		for corner in [Vector2(at, 446), Vector2(at, 4), Vector2(4, at), Vector2(446, at)]:
			_ink.draw_rect(Rect2(corner, Vector2.ONE * SIDE), BOXES, false, 1.5)


func _tabs(pen: Look.Stroke) -> void:
	if not grand:
		return
	if page != MENU:
		_ink.draw_rect(Rect2(0, 480, Look.SIZE, 32), Color(back, .8))
		for i in LOWER.size():
			var at := Vector2(256 + (i - 2) * GAP, 505)
			var title: String = titles[LOWER[i]]
			pen.text(at, title, 15, .5)
			if LOWER[i] == page:
				var half := Look.Stroke.width(title, 15) * .5 + 6
				pen.box(Rect2(at + Vector2(-half, -21), Vector2(half * 2, 26)))
	pen.text(Vector2(502, 256 + 2 * GAP + 9), "M", 18, 1)
	if page in RANGED or page == SIT:
		var at := Vector2(256 + 2 * GAP, 24)
		pen.text(at, "RNG %d" % see.nav.km, 16, .5)
		pen.path([at + Vector2(-8, 7), at + Vector2(8, 7), at + Vector2(0, 15)], true)
	pen.flush(_ink, Look.WHITE, 1, 2.6)


func _alert(pen: Look.Stroke) -> void:
	if page == TEWS: # The strip above says the same to the other windows.
		super(pen)
	if chosen and grand:
		for i in 64:
			for run in [Vector2(i * 8, 1), Vector2(i * 8, 508)]:
				_ink.draw_rect(Rect2(run, Vector2(5, 3)), CHOSEN)
				_ink.draw_rect(Rect2(Vector2(run.y, run.x), Vector2(3, 5)), CHOSEN)


func _menu(pen: Look.Stroke) -> void:
	for side in 2:
		for row: int in SIDES[side].size():
			pen.text(Vector2(14.0 if side == 0 else Look.SIZE - 14, 256 + (row - 2) * GAP + 11), titles[SIDES[side][row]], 21, side)
	for row in [[UPPER, 32], [UNDER, 500]]:
		for i in 5:
			if row[0][i] >= 0:
				pen.text(Vector2(256 + (i - 2) * GAP, row[1]), titles[row[0][i]], 21, .5)
	pen.flush(_ink, Look.WHITE, 1, 3)
	pen.text(Vector2(256, 236), "F-15EX", 34, .5)
	pen.text(Vector2(256, 280), "EAGLE II", 20, .5)
	pen.flush(_ink, CHOSEN, 1, 3.4)


func _equipment() -> Array:
	return UNITS[place].duplicate()
