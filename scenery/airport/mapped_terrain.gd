extends RefCounted
## Apply the airside survey once, before the city streams its first district.
## Building contact and grading use the same local datum as the apron mesh.

const Ground := preload("res://scenery/airport/airfield_ground.gd")
const Clearance := preload("res://scenery/airport/mapped_clearance.gd")

var _boxes: Array
var _chart: Rect2
var _origin: Vector2


func _init(city: Node3D, airport: Dictionary, mask: BitMap, boxes: Array) -> void:
	_boxes = boxes
	_origin = airport.chart_origin
	_chart = Rect2(_origin + airport.chart.position, airport.chart.size)
	var zones: Array[Ground.Zone] = []
	for strip: Rect2 in mask.get_meta("grading"):
		zones.append(Ground.Zone.new(_chart.position + strip.get_center(), Vector2.RIGHT, strip.size))
	city._heights.grade(zones)
	city.elevation.update(city._heights.image)
	Clearance.apply(city, zones, mask, _chart)


func contact(p: Vector3) -> bool:
	var point := Vector2(p.x, p.z)
	if p.y < 120 and _chart.has_point(point):
		var local := point - _origin
		for box in _boxes:
			if p.y > Ground.GRADE + box[4]:
				continue
			var offset := (local - Vector2(box[0], box[1])).rotated(-box[5]).abs()
			if offset.x < box[2] * .5 and offset.y < box[3] * .5:
				return true
	return false
