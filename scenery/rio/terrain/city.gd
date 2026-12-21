extends "res://scenery/nyc/terrain/city.gd"
## One Sentinel-2 scene covers the whole region. Place the optional fine
## inset outside the playable rectangle so the shader samples it only once.

const Rio := preload("res://scenery/rio/geo.gd")
const Cover := preload("res://scenery/world/canopy.gd").Cover
const Highways := preload("res://scenery/rio/terrain/highways.gd")
const MappedTerrain := preload("res://scenery/airport/mapped_terrain.gd")
const BOXES := preload("res://models/rio/galeao_bounds.json")
const MASK := preload("res://scenery/rio/airports/road_mask.res")

var _airport: MappedTerrain
var _approaches: Dictionary


func _init() -> void:
	super(Rio, "res://scenery/rio/terrain/", "region.jpg", Rect2i(-1, -1, 1, 1))
	_relief_margin = 1200.0


func _ready() -> void:
	super()
	_repair_channel_bank(_heights.image)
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
	else:
		elevation.update(_heights.image)
	_approaches = Highways.bridge_grades(_survey, _side)


# The 35 m survey has two isolated 166–226 m spikes on the mainland
# opposite the cargo apron. Limit the bank to 4 m at the water's edge,
# allowing another 3 m per cell inland. Keep the water and road channels.
func _repair_channel_bank(image: Image) -> void:
	for y in range(523, 535):
		for x in range(758, 766):
			var c := image.get_pixel(x, y)
			var code := c.r8 * 256 + c.g8
			if code <= (16 + 4) * 16:
				continue
			var distance := 4
			for j in range(-3, 4):
				for i in range(-3, 4):
					if image.get_pixel(x + i, y + j).r8 == 0:
						distance = mini(distance, maxi(absi(i), absi(j)))
			var ceiling := (16 + 4 + 3 * (distance - 1)) * 16
			if code > ceiling:
				image.set_pixel(x, y, Color8(ceiling >> 8, ceiling & 255, c.b8, c.a8))


func contact(p: Vector3) -> bool:
	return (_airport != null and _airport.contact(p)) or super(p)


func _new_block(key: Vector2i) -> Block:
	var block := Highways.new(key, Rio)
	block.approaches = _approaches
	# Let the densest forests use the full offline survey grid.
	block.tree_limit = 128 * 128
	return block


func set_world_mode(mode: int) -> void:
	super(mode)
	if stream:
		stream.source.sentinel_2016 = true
