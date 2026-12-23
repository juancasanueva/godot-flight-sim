extends "res://flight/cockpit/viper_pages/look.gd"
## N-F: the camera along the nose with the symbols of the head-up display over it.
const Rose := preload("res://flight/cockpit/strike_pages/rose.gd")
const PURE := Color(2.1, 1.1, 2.2) # Turns the green symbols white.


static func show(on: Control, pen: Stroke, see: Picture, mirror: Texture2D, region: Rect2, seeing: bool) -> void:
	on.draw_rect(Rect2(0, 0, SIZE, SIZE), Color(.05, .09, .05, .42)) # The picture must not drown them.
	if mirror:
		on.draw_texture_rect_region(mirror, Rect2(0, 0, SIZE, SIZE), region, PURE)
	pen.text(Vector2(96, 26), "N-F", 18, .5)
	pen.text(Vector2(416, 26), "CAM", 18, .5)
	pen.text(Vector2(10, 414), "LG", 16)
	pen.text(Vector2(10, 436), "RET", 16)
	pen.flush(on, WHITE, 1, 2.8)
	if not seeing:
		tab(on, Vector2(256, 420), "CAMERA IN USE", 20, AMBER)
