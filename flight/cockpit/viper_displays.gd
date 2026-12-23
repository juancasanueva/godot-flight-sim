extends SubViewport
## The multifunction displays side by side in one texture, and the pod behind them.
const Page := preload("res://flight/cockpit/viper_page.gd")
const Pod := preload("res://flight/cockpit/viper_pod.gd")
const Picture := preload("res://flight/cockpit/viper_picture.gd")
const LEFT := 0
const RIGHT := 1

var screens: Array[Page] = []
var pod := Pod.new()
var see: Picture
var _tick := 0
var _borrowed := -1 # Page of the right display while it shows a missile.
var _refused: RefCounted # The missile whose picture the pilot dismissed.


func _init(picture: Picture, kind: GDScript = Page, first := [Page.FCR, Page.HSD]) -> void:
	see = picture
	name = "Displays"
	size = Vector2i(512 * first.size(), 512)
	disable_3d = true
	gui_disable_input = true
	for side in first.size():
		var screen: Page = kind.new()
		screen.see = see
		screen.pod = pod
		screen.position.x = side * 512
		screen.page = first[side]
		screens.append(screen)


func _ready() -> void:
	add_child(pod)
	for screen in screens:
		add_child(screen)


func turn(side: int, steps: int) -> void:
	if side == RIGHT and _borrowed >= 0:
		screens[RIGHT].page = _borrowed
		_borrowed = -1
		_refused = see.shot
		return
	screens[side].turn(steps)


func suspend() -> void:
	pod.suspend()


func refresh(powered: bool, dt: float, ground: Callable) -> void:
	see.ground = ground
	for screen in screens:
		screen.awake = -1.0 if not powered else (screen.awake + dt if screen.awake >= 0 else 0.0)
	_ride_along()
	if screens.any(func(screen: Page) -> bool: return screen.shown() and screen.page == screen.pod_page):
		pod.follow(see, ground)
	else:
		pod.suspend()
	# Redraw one display per frame: none needs the full frame rate.
	_tick += 1
	for side in screens.size():
		if side == _tick % screens.size() or DisplayServer.get_name() == "headless":
			screens[side].refresh()


# A missile leaves: the right display shows its view and returns to its page after the hit.
func _ride_along() -> void:
	var riding := pod.riding(see) and (see.shot == null or see.shot != _refused)
	if riding and _borrowed < 0 and see.shot and screens.all(func(screen: Page) -> bool: return screen.page != screen.pod_page):
		_borrowed = screens[RIGHT].page
		screens[RIGHT].page = screens[RIGHT].pod_page
	elif not riding and _borrowed >= 0:
		screens[RIGHT].page = _borrowed
		_borrowed = -1
	if see.shot == null:
		_refused = null
