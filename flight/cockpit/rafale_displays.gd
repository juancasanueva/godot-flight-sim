extends "res://flight/cockpit/viper_displays.gd"
## Two square displays and the large one between them, which is taller than wide and has keys of its
## own. The small touch panel below the left one counts as a fourth, though its picture lies elsewhere.
const RafalePage := preload("res://flight/cockpit/rafale_page.gd")
const Level := preload("res://flight/cockpit/rafale_level.gd")
const MIDDLE := 2
const TOUCH := 3 # Side of the touch panel in the answers of touch().
const LEVEL := Rect2(1024, 0, 768, 834)

var level := Level.new()
var pressed := -1 # Key of the touch panel that waits for the cockpit.


func _init(picture: Picture, first: Array) -> void:
	super(picture, RafalePage, first)
	size = Vector2i(LEVEL.end)
	level.see = picture
	level.pod = pod
	level.position = LEVEL.position
	screens.append(level)


func turn(side: int, steps: int) -> void:
	var wanted := steps - Page.DIRECT
	match side:
		MIDDLE:
			if wanted >= 0:
				level.press(wanted)
		TOUCH:
			if wanted >= 0:
				pressed = wanted
		_:
			super(side, steps)
