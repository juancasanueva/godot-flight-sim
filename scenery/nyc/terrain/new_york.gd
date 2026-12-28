extends "res://scenery/nyc/city/city.gd"
## JFK-specific grading stays out of the survey base shared by Paris and Rio.

const MappedTerrain := preload("res://scenery/airport/mapped_terrain.gd")
const BOXES := preload("res://models/nyc/jfk_bounds.json")
const MASK := preload("res://scenery/nyc/airports/road_mask.res")
const Sites := preload("res://scenery/nyc/airports/sites.gd")
const Clearing := preload("res://scenery/nyc/airports/clearing.gd")

var _airport: MappedTerrain


func _ready() -> void:
	super()
	_survey = _survey.duplicate()
	_airport = MappedTerrain.new(self, fields[0], MASK, BOXES.data)
	Clearing.apply(self, fields.slice(Sites.SURVEYED))


func contact(p: Vector3) -> bool:
	return (_airport != null and _airport.contact(p)) or super(p)
