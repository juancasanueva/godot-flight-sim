extends "res://flight/cockpit/viper_displays.gd"
## The two tubes of the MiG-29 in one texture: the repeater and the small ЭКРАН.
const Repeater := preload("res://flight/cockpit/fulcrum_pages/repeater.gd")
const Ekran := preload("res://flight/cockpit/fulcrum_pages/ekran.gd")
const WHOLE := Vector2i(896, 488)
const PLACES := [Rect2(0, 0, 640, 488), Rect2(640, 0, 256, 152)]
enum { REPEATER, EKRAN }


func _init(picture: Picture) -> void:
	super(picture, Page, [])
	size = WHOLE
	for kind: GDScript in [Repeater, Ekran]:
		var screen: Page = kind.new()
		screen.see = see
		screen.pod = pod
		screen.position = PLACES[screens.size()].position
		screen.page = 0
		screens.append(screen)


func turn(side: int, steps: int) -> void:
	if side == REPEATER and _borrowed >= 0:
		screens[REPEATER].page = _borrowed
		_borrowed = -1
		_refused = see.shot
	else:
		screens[side].turn(steps)


# Only the repeater can show what the seeker of a missile sees.
func _ride_along() -> void:
	var riding := pod.riding(see) and (see.shot == null or see.shot != _refused)
	var tube := screens[REPEATER]
	if riding and _borrowed < 0 and see.shot and tube.page != tube.pod_page:
		_borrowed = tube.page
		tube.page = tube.pod_page
	elif not riding and _borrowed >= 0:
		tube.page = _borrowed
		_borrowed = -1
	if see.shot == null:
		_refused = null
