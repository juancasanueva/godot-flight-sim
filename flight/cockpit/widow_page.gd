extends "res://flight/cockpit/strike_page.gd"
## One of the YF-23's three displays. The prototypes flew with parts of the F-15E, and the
## keys around the upper two work as they do there. The flat screen on the pedestal has none:
## it shows the middle of a page, a tap turns it, and HOME brings the tiles to choose from.
const Signs := preload("res://flight/cockpit/widow_pages/signs.gd")
const Ball := preload("res://flight/cockpit/widow_pages/attitude.gd")
const Compass := preload("res://flight/cockpit/widow_pages/compass.gd")
const Situation := preload("res://flight/cockpit/widow_pages/situation.gd")
const Airframe := preload("res://flight/cockpit/widow_pages/airframe.gd")
const Bays := preload("res://flight/cockpit/widow_pages/bays.gd")
const TITLES_ := ["ADI", "ARMT", "HSI", "VMS", "SIT", "ATTACK", "SAR", "DEFEND", "EOS", "FUEL", "HUD", "TEST", "MENU"]
const VMS := TF # In the place of the F-15E's terrain page.
const TILES := [TSD, VMS, ENGINES, ARMT, HUD, BIT] # Pages of the flat screen.
const TILE := Rect2(28, 124, 456, 296) # All of them, in two rows.
const HOME := Rect2(6, 417, 72, 27)

var low := false # The flat screen.


func _init() -> void:
	super()
	titles = TITLES_
	lower = [AIR, TSD, HSI, ARMT, VMS]
	short = ["ATTK", "SIT", "HSI", "ARMT", "VMS"]
	sides = [[ADI, HSI, TSD, VMS, ENGINES], [AIR, GROUND, TEWS, TPOD]]
	upper = [BIT, -1, ARMT, -1, HUD]
	badge = "YF-23"


## Make this the flat screen of the pedestal.
func flatten() -> void:
	low = true
	alarm_frame = Signs.FRAME.grow(-4)
	alarm_tab = Vector2(256, 420)


func turn(steps: int) -> void:
	if low:
		page = TILES[posmod(TILES.find(page) + steps, TILES.size())]
	else:
		super(steps)


func answer(place: Vector2) -> int:
	if not low:
		return super(place)
	if not Rect2(0, 0, 1, 1).has_point(place):
		return BLANK
	var at := Signs.FRAME.position + place * Signs.FRAME.size
	if page != MENU:
		return MENU if HOME.grow(8).has_point(at) else NEXT
	for i in TILES.size():
		if tile(i).has_point(at):
			return TILES[i]
	return BLANK


## Place of a tile on the flat screen.
static func tile(i: int) -> Rect2:
	var room := TILE.size / Vector2(3, 2)
	return Rect2(TILE.position + Vector2(i % 3, i / 3) * room, room).grow(-7)


func _lay(chart: Control) -> void:
	Situation.place(chart, see, Situation.HERE, Situation.REACH)


func _body(pen: Look.Stroke) -> void:
	match page:
		ADI: Ball.show(_ink, pen, see)
		ARMT: Bays.show(_ink, pen, see)
		HSI: Compass.rose(_ink, pen, see)
		VMS: Airframe.surfaces(_ink, pen, see)
		TSD: Situation.show(_ink, pen, see)
		ENGINES: Airframe.fuel(_ink, pen, see)
		BIT: Airframe.tests(_ink, pen, see)
		_: super(pen)


func _tabs(pen: Look.Stroke) -> void:
	if not low:
		super(pen)
	elif page != MENU:
		_ink.draw_rect(HOME, Color(Look.BACK, .9))
		pen.box(HOME)
		pen.text(HOME.get_center() + Vector2(0, 7), "HOME", 15, .5)
		pen.flush(_ink, Signs.ICE, 1, 2.6)


func _menu(pen: Look.Stroke) -> void:
	if not low:
		super(pen)
		return
	pen.text(Vector2(36, 104), badge, 24)
	pen.text(Vector2(476, 104), "%02d:%02d" % [int(see.hour), int(see.hour * 60) % 60], 24, 1)
	pen.flush(_ink, Look.WHITE, 1, 3.4)
	for i in TILES.size():
		var box := tile(i)
		_ink.draw_rect(box, Color("0c4a63"))
		_ink.draw_rect(Rect2(box.position, Vector2(box.size.x, 7)), Signs.ICE)
		pen.text(box.get_center() + Vector2(0, 14), titles[TILES[i]], 25, .5)
	pen.flush(_ink, Look.WHITE, 1, 3.4)


func _equipment() -> Array:
	if low:
		return ["", "FLAT PANEL", "CHART", "DATA LINK", "MAINTENANCE"]
	return ["YF-23", "VMS CH 1", "VMS CH 2", "VMS CH 3", "INS + GPS", "WEAPON BAYS", "ENGINES"]
