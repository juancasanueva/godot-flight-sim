extends "res://scenery/nyc/terrain/city.gd"
## Same survey, collision and worker pipeline, with the Paris frame and pack.

const Paris := preload("res://scenery/paris/geo.gd")
const Cover := preload("res://scenery/world/canopy.gd").Cover
const Clearance := preload("res://scenery/paris/airports/clearance.gd")
const River := preload("res://scenery/paris/terrain/river.gd")
const Highways := preload("res://scenery/rio/terrain/highways.gd")
const ParisBlock := preload("res://scenery/paris/terrain/block.gd")
const Planes := preload("res://scenery/paris/terrain/planes.gd")
const Chimneys := preload("res://scenery/paris/terrain/chimneys.gd")

var river: River
var berths: PackedVector4Array
var _quays := ShaderMaterial.new()
var _lakes := ShaderMaterial.new()
var _approaches: Dictionary
var _stack := Chimneys.model()
var _avenues: Dictionary


func _init() -> void:
	super(Paris, "res://scenery/paris/terrain/", "central.jpg", Rect2i(44, 52, 32, 24))
	_trees = Planes.new()


func _ready() -> void:
	super()
	facades.shader = preload("res://scenery/paris/terrain/facades.gdshader")
	for key in ["region", "core_photo", "core_origin", "core_size", "tile_span", "micro", "origin", "span"]:
		facades.set_shader_parameter(key, ground.get_shader_parameter(key))
	# Don't change the cached district resources when returning to Paris.
	_survey = _survey.duplicate()
	_survey.merge(load(_pack + "south.res").get_meta("cells"))
	var crowns: Dictionary = load(_pack + "groves.res").get_meta("crowns")
	for cell in crowns:
		var records: Array = _survey[cell].duplicate()
		var mask: PackedByteArray = records[2].duplicate()
		for i in crowns[cell]:
			if mask[i] != Cover.BLOCKED:
				mask[i] = Cover.WOOD
		records[2] = mask
		_survey[cell] = records
	Clearance.apply(self)
	ground.set_shader_parameter("cover", _cover_map())
	_avenues = load(_pack + "avenues.res").get_meta("trees")
	_approaches = Highways.bridge_grades(_survey, _side)
	_open_river()


func _open_river() -> void:
	var pack: Resource = load(_pack + "river.res")
	river = River.new(pack.get_meta("fields"))
	berths = pack.get_meta("berths")
	ground.shader = preload("res://scenery/paris/terrain/ground.gdshader")
	ground.set_shader_parameter("banks", river.texture())
	_quays.shader = preload("res://scenery/paris/terrain/quay.gdshader")
	_quays.set_shader_parameter("micro", preload("res://scenery/terrain/micro.png"))
	_lakes.shader = preload("res://scenery/paris/terrain/lake.gdshader")
	for layer in [["walls", "Banks", _quays, 9000.0], ["lakes", "Lakes", _lakes, 16000.0]]:
		var tiles: Dictionary = pack.get_meta(layer[0])
		for key: Vector2i in tiles:
			var mesh := ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, tiles[key])
			var tile := _instance(key, mesh)
			tile.name = "%s_%d_%d" % [layer[1], key.x, key.y]
			tile.material_override = layer[2]
			tile.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			tile.visibility_range_end = layer[3]
			register_scenery(tile)


# One texel for each tree site: open, park, wood or cleared for a path.
func _cover_map() -> ImageTexture:
	var side := 128
	var map := Image.create_empty(32 * side, 32 * side, false, Image.FORMAT_R8)
	for cell: Vector2i in _survey:
		var tile := Image.create_from_data(side, side, false, Image.FORMAT_R8, _survey[cell][2])
		map.blit_rect(tile, Rect2i(0, 0, side, side), cell * side)
	return ImageTexture.create_from_image(map)


func _new_block(key: Vector2i) -> Block:
	var block := ParisBlock.new(key, Paris)
	block.approaches = _approaches
	block.river = river
	block.avenues = _avenues.get(key, PackedVector4Array())
	return block


func _mount(job: Block) -> void:
	super(job)
	Chimneys.mount(_resident[job.cell][0], _stack, (job as ParisBlock).stacks)


# Stacks and pots blur into the roofline beyond a district or two.
func _cell_detail(cell: Vector2i) -> void:
	super(cell)
	var stacks := _resident[cell][0].get_node_or_null("Chimneys") as Node3D
	if stacks:
		stacks.visible = _wanted[cell] < Chimneys.REACH


func set_street_weather(wetness: float, night: float) -> void:
	super(wetness, night)
	var haze = ground.get_shader_parameter("distance_haze")
	for surface in [_quays, _lakes]:
		surface.set_shader_parameter("distance_haze", haze)
		surface.set_shader_parameter("night", night)
	_quays.set_shader_parameter("wetness", wetness)
	_lakes.set_shader_parameter("field", ground.get_shader_parameter("field"))


## The terrain continues under the river's edge; the water itself is at zero.
func height_at(x: float, z: float) -> float:
	if river and _bounds.has_point(Vector2(x, z)) and river.afloat(Vector2(x, z)):
		return 0.0
	return super(x, z)


func set_world_mode(mode: int) -> void:
	super(mode)
	if stream:
		stream.source.french_ortho = true
		stream._material.set_shader_parameter("paris", true)


func contact(p: Vector3) -> bool:
	if p.y < 104:
		var local := Vector2(p.x, p.z) - Paris.project(2.56762, 49.0041)
		if Rect2(-3500, -1700, 6200, 2200).has_point(local):
			for box in preload("res://models/paris/cdg_bounds.json").data:
				if p.y > 4 + box[4]:
					continue
				var offset := (local - Vector2(box[0], box[1])).rotated(-box[5]).abs()
				if offset.x < box[2] * 0.5 and offset.y < box[3] * 0.5:
					return true
	return super(p)
