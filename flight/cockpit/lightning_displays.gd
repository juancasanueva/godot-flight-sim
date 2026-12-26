extends "res://flight/cockpit/viper_displays.gd"
## The F-35's display, 20 by 8 inches in one piece of glass that takes touches. Below the strip stand
## four windows, 0 to 3, each with two small ones below it, 4 to 11. A triangle closes the small ones,
## and another joins two large windows into one.
const LightningPage := preload("res://flight/cockpit/lightning_page.gd")
const Strip := preload("res://flight/cockpit/lightning_strip.gd")
const Frame := preload("res://flight/cockpit/lightning_frame.gd")
const GLASS := Vector2i(2240, 896) # Pixels of the whole display.
const PORTAL := Vector2(560, 784)
const MAINS := 4
const LOW := 196.0 # Height of the small windows,
const TABS := 44.0 # and of their names when they are closed.
## Pages at power up: the large windows, then the small ones from the left.
const FIRST := [LightningPage.TACTICAL, LightningPage.SURFACES, LightningPage.POWER, LightningPage.TANKS,
	LightningPage.THREATS, LightningPage.TFLIR, LightningPage.VISOR, LightningPage.STORES,
	LightningPage.ALERTS, LightningPage.SEARCH, LightningPage.ATTITUDE, LightningPage.CHART]
## What a touch asks for besides the steps to turn a page.
const FOLD := 94
const JOIN := 95
const SWAP := 96
const PICK := 98
const TAPS := ["ENG", "FUEL", "SMS", "FCS", "ICAWS", "SWAP", "MENU"] # Boxes of the strip, numbered after the windows.
const SHORTCUTS := {"ENG": LightningPage.POWER, "FUEL": LightningPage.TANKS, "SMS": LightningPage.STORES, "FCS": LightningPage.SURFACES,
	"ICAWS": LightningPage.ALERTS, "MENU": LightningPage.MENU}

var open := [true, true, true, false] # Which large windows leave room for their small ones.
var wide := [false, false] # Which halves of the glass are one window.
var chosen := 0
var strip := Strip.new()
var frame := Frame.new()


func _init(picture: Picture) -> void:
	super(picture, LightningPage, FIRST)
	size = GLASS
	strip.see = picture
	strip.size = Vector2(GLASS.x, Strip.TALL)
	frame.stage = self
	frame.size = GLASS
	arrange()


func _ready() -> void:
	super()
	add_child(strip)
	add_child(frame)


## Number of a small window: `k` is 0 or 1.
func below(main: int, k: int) -> int:
	return MAINS + main * 2 + k


## The place of a large window with what belongs to it.
func portal(main: int) -> Rect2:
	return Rect2(main * PORTAL.x, Strip.TALL, PORTAL.x * (2 if wide[main / 2] else 1), PORTAL.y)


func arrange() -> void:
	for i in MAINS:
		var whole := portal(i)
		screens[i].visible = i % 2 == 0 or not wide[i / 2]
		(screens[i] as LightningPage).fit(Rect2(whole.position, Vector2(whole.size.x, whole.size.y - (LOW if open[i] else TABS))), false)
		for k in 2:
			var small: LightningPage = screens[below(i, k)]
			small.visible = open[i] and screens[i].visible
			small.fit(Rect2(whole.position.x + k * whole.size.x * .5, whole.end.y - LOW, whole.size.x * .5, LOW), true)
	if not screens[chosen].visible:
		chosen -= 1


## The triangle that opens or closes the small windows,
func fold_key(main: int) -> Rect2:
	var whole := portal(main)
	return Rect2(whole.position.x + 4 if main % 2 == 0 else whole.end.x - 68, whole.end.y - 48, 64, 44)


## and the one that joins two windows or parts them.
func join_key(main: int) -> Rect2:
	var whole := portal(main)
	return Rect2(whole.end.x - 44 if main % 2 == 0 else whole.position.x + 4, whole.end.y - 70, 40, 66)


## Where the name of a small window stands.
func tab(main: int, k: int) -> Rect2:
	var whole := portal(main)
	var middle := whole.get_center().x + ((k - .5) * whole.size.x * .5 if open[main] else (k - .5) * 118)
	return Rect2(middle - 58, whole.end.y - 38, 116, 36)


func lit() -> bool:
	return screens[0].awake >= 0


## The window or box under a point of the glass, in pixels, and what a touch there asks for.
func find(at: Vector2) -> Vector2i:
	if at.y < 0 or at.x < 0 or at.x > size.x or at.y > size.y:
		return Vector2i(-1, 0)
	if at.y < Strip.TALL:
		for i in TAPS.size():
			if Strip.box(TAPS[i]).has_point(at):
				return Vector2i(screens.size() + i, 1)
		return Vector2i(-1, 0)
	for i in MAINS:
		if not screens[i].visible or not portal(i).has_point(at):
			continue
		if fold_key(i).has_point(at):
			return Vector2i(i, FOLD)
		if join_key(i).has_point(at):
			return Vector2i(i, JOIN)
		var window: LightningPage = screens[i]
		if at.y > window.position.y + window.room.y:
			for k in 2:
				if open[i] and at.x < portal(i).position.x + portal(i).size.x * (k + 1) * .5 or not open[i] and tab(i, k).has_point(at):
					return Vector2i(below(i, k), SWAP)
			return Vector2i(i, 0)
		var wanted := window.answer(at - window.position)
		if i != chosen and wanted == Page.NEXT:
			return Vector2i(i, PICK)
		return Vector2i(i, {Page.NEXT: 1, Page.BLANK: 0, LightningPage.RANGE_KEY: LightningPage.RANGE_KEY}.get(wanted, Page.DIRECT + wanted))
	return Vector2i(-1, 0)


## The place of what find() answered with, in pixels.
func area(side: int) -> Rect2:
	if side >= screens.size():
		return Strip.box(TAPS[side - screens.size()])
	if side >= MAINS and not screens[side].visible:
		return tab((side - MAINS) / 2, (side - MAINS) % 2)
	return Rect2(screens[side].position, (screens[side] as LightningPage).room)


func turn(side: int, steps: int) -> void:
	if side >= screens.size():
		_tap(TAPS[side - screens.size()])
		return
	match steps:
		FOLD:
			open[side] = not open[side]
			arrange()
		JOIN:
			wide[side / 2] = not wide[side / 2]
			arrange()
		SWAP:
			_exchange(side, (side - MAINS) / 2)
			chosen = (side - MAINS) / 2
		_:
			if side < MAINS and not screens[side].visible:
				side -= 1 # Its neighbour covers it.
			if side < MAINS and steps:
				chosen = side
			if steps != PICK:
				super(side, steps)


func _exchange(a: int, b: int) -> void:
	_restore()
	var page := screens[a].page
	screens[a].page = screens[b].page
	screens[b].page = page


func _tap(title: String) -> void:
	_restore()
	if title != "SWAP":
		screens[chosen].page = SHORTCUTS[title]
		return
	for i in 2:
		_exchange(i, i + 2)
		for k in 2:
			_exchange(below(i, k), below(i + 2, k))
		var was: bool = open[i]
		open[i] = open[i + 2]
		open[i + 2] = was
	wide.reverse()
	chosen = (chosen + 2) % MAINS
	arrange()


# The small windows do not count: a missile's view belongs on a large one.
func _ride_along() -> void:
	var all := screens
	screens = all.slice(0, MAINS)
	super()
	screens = all


func refresh(powered: bool, dt: float, ground: Callable) -> void:
	see.ground = ground
	for screen in screens:
		screen.awake = -1.0 if not powered else (screen.awake + dt if screen.awake >= 0 else 0.0)
	strip.powered = powered
	_ride_along()
	_tick += 1
	var shown := screens.filter(func(window: Page) -> bool: return window.visible)
	_film(shown.filter(func(window: Page) -> bool: return window.shown() and window.page in [LightningPage.TFLIR, LightningPage.DAS]))
	if DisplayServer.get_name() == "headless":
		for window: Page in shown:
			window.refresh()
		strip.queue_redraw()
		frame.queue_redraw()
		return
	# One large window and one small one per frame, the rest now and then.
	var large := shown.filter(func(window: LightningPage) -> bool: return not window.small)
	var small := shown.filter(func(window: LightningPage) -> bool: return window.small)
	large[_tick % large.size()].refresh()
	if small:
		small[_tick % small.size()].refresh()
	if _tick % 8 == 0:
		strip.queue_redraw()
	if _tick % 8 == 4 or see.warning > 1 and _tick % 3 == 0:
		frame.queue_redraw()


# One camera serves both infrared pages, the one on a target first. A small picture is enough at a
# quarter of the rate.
func _film(windows: Array) -> void:
	if windows.any(func(window: Page) -> bool: return window.page == LightningPage.TFLIR):
		pod.follow(see, see.ground)
	elif windows:
		pod.look_ahead(see, LightningPage.LENS)
	else:
		pod.suspend()
		return
	if pod.view.render_target_update_mode == UPDATE_ALWAYS and windows.all(func(window: LightningPage) -> bool: return window.small):
		pod.view.render_target_update_mode = UPDATE_ONCE if _tick % 4 == 0 else UPDATE_DISABLED
