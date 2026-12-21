extends "res://scenery/nyc/terrain/city.gd"
## One Sentinel-2 scene covers the whole region. Place the optional fine
## inset outside the playable rectangle so the shader samples it only once.

const Rio := preload("res://scenery/rio/geo.gd")
const Cover := preload("res://scenery/world/canopy.gd").Cover
const MappedTerrain := preload("res://scenery/airport/mapped_terrain.gd")
const BOXES := preload("res://models/rio/galeao_bounds.json")
const MASK := preload("res://scenery/rio/airports/road_mask.res")

var _airport: MappedTerrain


func _init() -> void:
	super(Rio, "res://scenery/rio/terrain/", "region.jpg", Rect2i(-1, -1, 1, 1))
	_relief_margin = 1200.0


func _ready() -> void:
	super()
	# Don't change the cached survey when leaving and re-entering Rio.
	_survey = _survey.duplicate()
	var patches: Dictionary = load(_pack + "groves.res").get_meta("patches")
	for key in patches:
		var records: Array = _survey[key].duplicate()
		var mask: PackedByteArray = records[2].duplicate()
		for i in patches[key][0]:
			mask[i] = Cover.BLOCKED
		for i in patches[key][1]:
			if mask[i] != Cover.BLOCKED:
				mask[i] = Cover.WOOD
		records[2] = mask
		_survey[key] = records
	# Reserve the pavement after applying tree patches, not before.
	if not fields.is_empty() and fields[0].code == "SBGL":
		_airport = MappedTerrain.new(self, fields[0], MASK, BOXES.data)


func contact(p: Vector3) -> bool:
	return (_airport != null and _airport.contact(p)) or super(p)


func _new_block(key: Vector2i) -> Block:
	var block := super(key)
	# Let the densest forests use the full offline survey grid.
	block.tree_limit = 128 * 128
	return block


func set_world_mode(mode: int) -> void:
	super(mode)
	if stream:
		stream.source.sentinel_2016 = true
