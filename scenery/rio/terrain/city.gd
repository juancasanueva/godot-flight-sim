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
	# Low waterfront roads in the survey rise to 226 m opposite Galeão
	# and 99 m around Lagoa Rodrigo de Freitas. The lagoon has steeper
	# inland slopes. Do not apply either grade to Rio's coastal cliffs.
	_grade_bank(_heights.image, Rect2i(758, 523, 8, 12), 3)
	_grade_bank(_heights.image, Rect2i(838, 908, 45, 39), 8)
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


# Grade only the first three dry samples from the water mask. Heights
# occupy RG in sixteenths of a metre; leave grading and lighting intact.
func _grade_bank(image: Image, area: Rect2i, rise_per_cell: int) -> void:
	for y in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			var c := image.get_pixel(x, y)
			var code := c.r8 * 256 + c.g8
			if code <= (16 + 4) * 16:
				continue
			var distance := 4
			for j in range(-3, 4):
				for i in range(-3, 4):
					if image.get_pixel(x + i, y + j).r8 == 0:
						distance = mini(distance, maxi(absi(i), absi(j)))
			if distance > 3:
				continue
			var ceiling := (16 + 4 + rise_per_cell * (distance - 1)) * 16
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
