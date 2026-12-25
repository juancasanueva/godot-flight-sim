extends Control
## The words on the window keys around the three displays. They change with the pages only, so
## their texture is drawn anew only then.
const Page := preload("res://flight/cockpit/typhoon_page.gd")
const Signs := preload("res://flight/cockpit/typhoon_pages/signs.gd")
const SCALE := 7.0 # Pixels per millimetre.
const SHEET := Vector2i(1624, 1156)
const COLUMN := Vector2(126, 1155) # The keys at one side of a display: 18 by 165 mm,
const ROW := Vector2(840, 126) # and those below it: 120 by 18 mm.
const LETTER := 25.0

var screens: Array
var _shown := []


## Where the words of a display stand in the texture; part 0 is the left column, 1 the right one
## and 2 the row below.
static func place(side: int, part: int) -> Rect2:
	if part == 2:
		return Rect2(Vector2(784, side * 130), ROW)
	return Rect2(Vector2(side * 260 + part * 130, 0), COLUMN)


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## Draw again if any word has changed.
func refresh() -> void:
	var words := []
	for screen: Page in screens:
		words.append(screen.legends() if screen.awake >= 0 else [])
	if words == _shown:
		return
	_shown = words
	queue_redraw()
	(get_viewport() as SubViewport).render_target_update_mode = SubViewport.UPDATE_ONCE


func _draw() -> void:
	var pen := Signs.Stroke.new()
	for side in _shown.size():
		for part in _shown[side].size():
			var face := place(side, part)
			var keys: Array = _shown[side][part]
			for i in keys.size():
				if keys[i].is_empty():
					continue
				var off := (i - (keys.size() - 1) * .5) * SCALE
				var at := face.get_center() + (Vector2(off * Page.STEP, 0) if part == 2 else Vector2(0, off * Page.PITCH))
				Signs.legend(self, pen, at, keys[i][0], keys[i][1], LETTER)
