extends "res://scenery/nyc/terrain/city.gd"
## Keep relief and skyline resident, deriving the denser districts as needed.
const Cape := preload("res://scenery/cape/geo.gd")
const Highways := preload("res://scenery/rio/terrain/highways.gd")
const MappedTerrain := preload("res://scenery/airport/mapped_terrain.gd")
const BOXES := preload("res://scenery/cape/airports/fact_bounds.json")
const MASK := preload("res://scenery/cape/airports/road_mask.res")

var _approaches: Dictionary
var _airport: MappedTerrain


func _init() -> void:
	# A single scene covers the whole extent. Disable the fine inset.
	super(Cape, "res://scenery/cape/terrain/", "region.jpg", Rect2i(-1, -1, 1, 1))
	_relief_margin = 1200.0


func _ready() -> void:
	super()
	ground.shader = preload("res://scenery/cape/terrain/ground.gdshader")
	facades.set_shader_parameter("cape", true)
	var terraces := Cape.project(18.4140, -33.9205)
	facades.set_shader_parameter("painted", Vector3(terraces.x, terraces.y, 290.0))
	if not fields.is_empty() and fields[0].code == "FACT":
		# Airport grading replaces affected records; never change the cached pack.
		_survey = _survey.duplicate()
		_airport = MappedTerrain.new(self, fields[0], MASK, BOXES.data)
	_approaches = Highways.bridge_grades(_survey, _side)


func contact(p: Vector3) -> bool:
	return (_airport != null and _airport.contact(p)) or super(p)


func _new_block(key: Vector2i) -> Block:
	var block := Highways.new(key, Cape)
	block.approaches = _approaches
	block.tree_limit = 128 * 128
	return block


func set_world_mode(mode: int) -> void:
	super(mode)
	if stream:
		stream.source.sentinel_2016 = true
