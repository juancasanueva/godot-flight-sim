extends "res://flight/cockpit/viper_displays.gd"
## The displays of the Su-57 in one texture: the wide one across the panel with its three windows, the
## one above it, and the small one of the right console.
const FlankerPage := preload("res://flight/cockpit/flanker_page.gd")
const Scope := preload("res://flight/cockpit/felon_pages/scope.gd")
const Plant := preload("res://flight/cockpit/felon_pages/plant.gd")
const Flight := preload("res://flight/cockpit/felon_pages/flight.gd")
const Arms := preload("res://flight/cockpit/felon_pages/arms.gd")
const Side := preload("res://flight/cockpit/felon_pages/side.gd")
const WHOLE := Vector2i(2240, 1414)
const WIDE := Rect2(0, 0, 2240, 822) # Pixels of the wide display.
enum { SCOPE, PLANT, FLIGHT, ARMS, SIDE } # Windows; LEFT and RIGHT are the first two.
const PLACES := [Rect2(0, 0, 1120, 822), Rect2(1120, 0, 568, 822), Rect2(1688, 0, 552, 822), Rect2(0, 822, 640, 480), Rect2(640, 822, 442, 592)]
## Attitude and radar move all the time, so they have more turns than the others.
const TURNS := [FLIGHT, SCOPE, PLANT, FLIGHT, SCOPE, ARMS, FLIGHT, SCOPE, SIDE]


func _init(picture: Picture) -> void:
	super(picture, Page, [])
	size = WHOLE
	for kind: GDScript in [Scope, Plant, Flight, Arms, Side]:
		var window: FlankerPage = kind.new()
		window.see = see
		window.pod = pod
		window.position = PLACES[screens.size()].position
		window.scale = PLACES[screens.size()].size / window.area
		if kind != Scope:
			window.page = 0
		screens.append(window)


func turn(side: int, steps: int) -> void:
	if steps >= FlankerPage.PRESS and steps < Page.DIRECT:
		screens[side].press(steps - FlankerPage.PRESS)
	else:
		super(side, steps)


func refresh(powered: bool, dt: float, ground: Callable) -> void:
	see.ground = ground
	for screen in screens:
		screen.awake = -1.0 if not powered else (screen.awake + dt if screen.awake >= 0 else 0.0)
	_ride_along()
	if screens.any(func(screen: Page) -> bool: return screen.shown() and screen.page == screen.pod_page):
		pod.follow(see, ground)
	else:
		pod.suspend()
	_tick += 1
	if DisplayServer.get_name() == "headless":
		for screen in screens:
			screen.refresh()
	else:
		screens[TURNS[_tick % TURNS.size()]].refresh()
