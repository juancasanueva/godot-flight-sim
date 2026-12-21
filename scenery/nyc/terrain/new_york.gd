extends "res://scenery/nyc/terrain/city.gd"
## JFK-specific grading stays out of the survey base shared by Paris and Rio.

const Ground := preload("res://scenery/airport/airfield_ground.gd")
const Clearance := preload("res://scenery/airport/mapped_clearance.gd")
const BOXES := preload("res://models/nyc/jfk_bounds.json")
const MASK := preload("res://scenery/nyc/airports/road_mask.res")

var _chart: Rect2
var _origin: Vector2


func _ready() -> void:
	super()
	var airport: Dictionary = fields[0]
	_origin = airport.chart_origin
	_chart = Rect2(_origin + airport.chart.position, airport.chart.size)
	var zones: Array[Ground.Zone] = []
	for strip: Rect2 in MASK.get_meta("grading"):
		zones.append(Ground.Zone.new(_chart.position + strip.get_center(), Vector2.RIGHT, strip.size))
	_heights.grade(zones)
	elevation.update(_heights.image)
	_survey = _survey.duplicate()
	Clearance.apply(self, zones, MASK, _chart)


func contact(p: Vector3) -> bool:
	var point := Vector2(p.x, p.z)
	if p.y < 120 and _chart.has_point(point):
		var local := point - _origin
		for box in BOXES.data:
			if p.y > Ground.GRADE + box[4]:
				continue
			var offset := (local - Vector2(box[0], box[1])).rotated(-box[5]).abs()
			if offset.x < box[2] * .5 and offset.y < box[3] * .5:
				return true
	return super(p)
