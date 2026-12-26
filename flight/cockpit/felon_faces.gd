extends "res://flight/cockpit/flanker_faces.gd"
## The head-up display of the Su-57 in one transparent texture. It speaks the language of the other
## Sukhoi fighters; everything else of the jet stands on its displays.


## Lines that stand out before bright clouds.
class Bold extends Look.Stroke:
	func flush(canvas: CanvasItem, ink: Color, scale: float, thickness := 1.6) -> void:
		super(canvas, Color(.17, .98, .34, ink.a), scale, thickness * 1.45)


func _init() -> void:
	_pen = Bold.new()


func _draw() -> void:
	draw_set_transform(Vector2.ZERO)
	if panel.powered:
		_combiner()
