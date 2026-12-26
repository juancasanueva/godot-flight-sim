extends "res://flight/cockpit/viper_displays.gd"
## Two tubes of different kinds in one texture, those of the MiG-29 if not told otherwise: the
## repeater and the small ЭКРАН. kurnass.gd has the two of the F-4E.
const Repeater := preload("res://flight/cockpit/fulcrum_pages/repeater.gd")
const Ekran := preload("res://flight/cockpit/fulcrum_pages/ekran.gd")
const WHOLE := Vector2i(896, 488)
const PLACES := [Rect2(0, 0, 640, 488), Rect2(640, 0, 256, 152)]
enum { REPEATER, EKRAN }


func _init(picture: Picture, kinds := [Repeater, Ekran], places := PLACES, whole := WHOLE) -> void:
	super(picture, Page, [])
	size = whole
	for kind: GDScript in kinds:
		var screen: Page = kind.new()
		screen.see = see
		screen.pod = pod
		screen.position = places[screens.size()].position
		screen.page = 0
		screens.append(screen)


func turn(side: int, steps: int) -> void:
	side = mini(side, screens.size() - 1) # The Su-15 has one scope for both keys.
	if side == REPEATER and _borrowed >= 0:
		screens[REPEATER].page = _borrowed
		_borrowed = -1
		_refused.append(see.shot)
	else:
		screens[side].turn(steps)


# Only the repeater can show what the seeker of a missile sees.
func _ride_along() -> void:
	var riding := pod.riding(see) and (see.shot == null or see.shot not in _refused)
	var tube := screens[REPEATER]
	if riding and _borrowed < 0 and see.shot and tube.page != tube.pod_page:
		_borrowed = tube.page
		tube.page = tube.pod_page
	elif not riding and _borrowed >= 0:
		tube.page = _borrowed
		_borrowed = -1
	if see.shot == null:
		_refused.clear()
