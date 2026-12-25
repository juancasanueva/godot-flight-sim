extends "res://flight/cockpit/viper_displays.gd"
## The displays of the Su-35S in one texture: the left large one, the two halves of the right
## one and the small one of the console.
const FlankerPage := preload("res://flight/cockpit/flanker_page.gd")
const Tactical := preload("res://flight/cockpit/flanker_pages/tactical.gd")
const Flight := preload("res://flight/cockpit/flanker_pages/flight.gd")
const Plant := preload("res://flight/cockpit/flanker_pages/plant.gd")
const Side := preload("res://flight/cockpit/flanker_pages/side.gd")
const WHOLE := Vector2i(2460, 768)
const LARGE := Vector2(1024, 768) # Pixels of a large display.
enum { TACTICAL, PLANT, FLIGHT, SIDE } # Windows; LEFT and RIGHT are the first two.
const PLACES := [Vector2(0, 0), Vector2(1536, 0), Vector2(1024, 0), Vector2(2048, 0)]


func _init(picture: Picture) -> void:
	super(picture, Page, [])
	size = WHOLE
	for kind: GDScript in [Tactical, Plant, Flight, Side]:
		var window: FlankerPage = kind.new()
		window.see = see
		window.pod = pod
		window.position = PLACES[screens.size()]
		window.page = 0
		screens.append(window)
	screens[PLANT].other = screens[FLIGHT]


func turn(side: int, steps: int) -> void:
	if steps >= FlankerPage.PRESS and steps < Page.DIRECT:
		screens[side].press(steps - FlankerPage.PRESS)
	else:
		super(side, steps)
