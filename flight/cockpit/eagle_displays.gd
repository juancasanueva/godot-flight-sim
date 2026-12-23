extends "res://flight/cockpit/viper_displays.gd"
## The F-15EX's large touch display: up to eight windows under a strip of status boxes, all
## in one texture. Windows 0 to 2 are large in the first format, 3 to 7 stand below them.
const EaglePage := preload("res://flight/cockpit/eagle_page.gd")
const Strip := preload("res://flight/cockpit/eagle_strip.gd")
enum { EIGHT, FIVE, TWO }
const GLASS := Vector2i(1920, 1010) # Pixels of the whole display.
const STRIP := 104 # Pixels of the status strip.
const ROW := 906.0 # Pixels below it.
const FIRST := [EaglePage.ADI, EaglePage.FCS, EaglePage.CAMERA, EaglePage.AIR, EaglePage.TSD, EaglePage.TEWS, EaglePage.ARMT, EaglePage.HSI]
## Left edge, height below the strip and side of each window.
const PLACES := [
	[[50, 2, 540], [1330, 2, 540], [690, 2, 540], [12, 544, 360], [396, 544, 360], [780, 544, 360], [1164, 544, 360], [1548, 544, 360]],
	[[31, 2, 448], [1441, 2, 448], [510, 3, 900], [31, 455, 448], [1441, 455, 448]],
	[[30, 3, 900], [990, 3, 900]]]
const MAIN := [2, 2, 0] # The window that stays selected when its own disappears.
const GRAND := 500 # Windows from this side up take part in the selection.
## What a tap asks for besides the steps to turn a page.
const SWAP := 97
const PICK := 98
## The boxes of the strip that take taps, numbered after the windows, and what they show.
const TAPS := ["CAUTION", "SSB", "HUD", "NF", "TCN"]
const SHORTCUTS := {"HUD": EaglePage.HUD, "NF": EaglePage.CAMERA, "TCN": EaglePage.HSI}

var format := EIGHT
var chosen := 2
var strip := Strip.new()


func _init(picture: Picture) -> void:
	super(picture, EaglePage, FIRST)
	size = GLASS
	strip.see = picture
	strip.size = Vector2(GLASS.x, STRIP)
	for i in screens.size():
		screens[i].place = i
	arrange(EIGHT)


func _ready() -> void:
	var glass := ColorRect.new() # Between the windows.
	glass.size = GLASS
	glass.color = Color("040a16")
	add_child(glass)
	super()
	add_child(strip)


func arrange(to: int) -> void:
	format = to
	strip.format = to
	for i in screens.size():
		var window: EaglePage = screens[i]
		window.visible = i < PLACES[to].size()
		if window.visible:
			var spot: Array = PLACES[to][i]
			window.position = Vector2(spot[0], STRIP + spot[1])
			window.scale = Vector2.ONE * spot[2] / 512
			window.grand = spot[2] > GRAND
	if not grand(chosen):
		chosen = MAIN[to]


## True for a window large enough to be selected.
func grand(side: int) -> bool:
	return screens[side].visible and screens[side].grand


func turn(side: int, steps: int) -> void:
	if side >= screens.size():
		_tap(TAPS[side - screens.size()])
	elif steps == SWAP:
		_restore()
		var page := screens[side].page
		screens[side].page = screens[chosen].page
		screens[chosen].page = page
	else:
		if grand(side):
			chosen = side
		if steps != PICK:
			super(side, steps)


func _tap(title: String) -> void:
	match title:
		"CAUTION": strip.toggle()
		"SSB": arrange((format + 1) % PLACES.size())
		_:
			_restore()
			screens[chosen].page = SHORTCUTS[title]


# The pilot takes back the window that shows a missile's view.
func _restore() -> void:
	if _borrowed >= 0:
		screens[RIGHT].page = _borrowed
		_borrowed = -1
		_refused = see.shot


func refresh(powered: bool, dt: float, ground: Callable) -> void:
	see.ground = ground
	for i in screens.size():
		screens[i].awake = -1.0 if not powered else (screens[i].awake + dt if screens[i].awake >= 0 else 0.0)
		screens[i].chosen = i == chosen
	strip.powered = powered
	_ride_along()
	var open := screens.filter(func(window: Page) -> bool: return window.visible)
	if open.any(func(window: Page) -> bool: return window.shown() and window.page == EaglePage.TPOD):
		pod.follow(see, ground)
	elif open.any(func(window: Page) -> bool: return window.shown() and window.page == EaglePage.CAMERA):
		pod.look_ahead(see, EaglePage.LENS)
	else:
		pod.suspend()
	# One large window per frame, a small one every other frame, and the strip now and then.
	_tick += 1
	var large := open.filter(func(window: Page) -> bool: return window.grand)
	var small := open.filter(func(window: Page) -> bool: return not window.grand)
	if DisplayServer.get_name() == "headless":
		for window: Page in open:
			window.refresh()
		strip.queue_redraw()
		return
	large[_tick % large.size()].refresh()
	if _tick % 2 == 0 and small:
		small[_tick / 2 % small.size()].refresh()
	if _tick % 8 == 0:
		strip.queue_redraw()
