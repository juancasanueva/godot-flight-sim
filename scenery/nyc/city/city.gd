extends "res://scenery/nyc/terrain/city.gd"
## New York's own buildings, harbour edge and planting over the shared survey
## pipeline.

const NewYorkBlock := preload("res://scenery/nyc/city/block.gd")
const Highways := preload("res://scenery/rio/terrain/highways.gd")
const Rooftops := preload("res://scenery/nyc/city/rooftops.gd")

var _fittings := Rooftops.models()
const River := preload("res://scenery/paris/terrain/river.gd")
const Planes := preload("res://scenery/paris/terrain/planes.gd")
const Shore := preload("res://scenery/nyc/city/shore.gd")

const CABS := Rect2i(11, 7, 5, 6) # Manhattan below 96th Street hails its taxis.

var harbor: River
var _planted: Dictionary
var _approaches: Dictionary
var _edges := ShaderMaterial.new()
var _lakes := ShaderMaterial.new()


func _ready() -> void:
	super()
	facades.shader = preload("res://scenery/nyc/city/facades.gdshader")
	for key in ["region", "core_photo", "core_origin", "core_size", "tile_span", "origin", "span"]:
		facades.set_shader_parameter(key, ground.get_shader_parameter(key))
	# Leave the cached district resources as they were loaded.
	_survey = _survey.duplicate()
	_survey.merge(load(_pack + "south.res").get_meta("cells"))
	_approaches = Highways.bridge_grades(_survey, _side)
	ground.shader = preload("res://scenery/nyc/city/ground.gdshader")
	ground.set_shader_parameter("cover", _cover_map())
	_planted = load(_pack + "trees.res").get_meta("trees")
	_trees = Planes.new()
	_open_harbor()


func _open_harbor() -> void:
	var pack: Resource = load(_pack + "shore.res")
	harbor = River.new(pack.get_meta("fields"), _geo)
	ground.set_shader_parameter("banks", harbor.texture())
	_edges.shader = preload("res://scenery/nyc/city/shore.gdshader")
	_edges.set_shader_parameter("micro", preload("res://scenery/terrain/micro.png"))
	_lakes.shader = preload("res://scenery/paris/terrain/lake.gdshader")
	for layer in [["walls", "Shore", _edges, 9000.0], ["lakes", "Lakes", _lakes, 18000.0]]:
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
	var map := Image.create_empty(_geo.TILES.size.x * 4 * side, _geo.TILES.size.y * 4 * side, false, Image.FORMAT_R8)
	for cell: Vector2i in _survey:
		var tile := Image.create_from_data(side, side, false, Image.FORMAT_R8, _survey[cell][2])
		map.blit_rect(tile, Rect2i(0, 0, side, side), cell * side)
	return ImageTexture.create_from_image(map)


func set_street_weather(wetness: float, night: float) -> void:
	super(wetness, night)
	var haze = ground.get_shader_parameter("distance_haze")
	for surface in [_edges, _lakes]:
		surface.set_shader_parameter("distance_haze", haze)
		surface.set_shader_parameter("night", night)
	_edges.set_shader_parameter("wetness", wetness)
	_lakes.set_shader_parameter("field", ground.get_shader_parameter("field"))


## The terrain carries on under the harbour's edge; the water is at zero.
func height_at(x: float, z: float) -> float:
	var p := Vector2(x, z)
	if harbor and _bounds.has_point(p) and harbor.afloat(p) and _heights.graded(p) < 0.5:
		return 0.0
	return super(x, z)


func _new_block(key: Vector2i) -> Block:
	var block := NewYorkBlock.new(key, _geo)
	block.approaches = _approaches
	block.river = harbor
	block.avenues = _planted.get(key, PackedVector4Array())
	return block


func _mount(job: Block) -> void:
	super(job)
	Rooftops.mount(_resident[job.cell][0], _fittings, (job as NewYorkBlock).fittings)
	if job.streets._paint:
		job.streets._paint.set_shader_parameter("cabs", 0.34 if CABS.has_point(job.cell) else 0.05)


func _cell_detail(cell: Vector2i) -> void:
	super(cell)
	for i in Rooftops.NAMES.size():
		var group := _resident[cell][0].get_node_or_null(Rooftops.NAMES[i]) as Node3D
		if group:
			group.visible = _wanted[cell] < Rooftops.REACH[i]
