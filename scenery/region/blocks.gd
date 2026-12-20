extends RefCounted
## One immutable footprint survey. Only a resident cell gets a mesh.

const SURVEY := preload("res://scenery/region/blocks.res")

var _cells: Dictionary = SURVEY.get_meta("cells")
var _origins: Dictionary = SURVEY.get_meta("origins")
var _material := ShaderMaterial.new()
var _airfields := preload("res://scenery/airport/airfield_ground.gd").new()


class Batch extends "res://scenery/world/vectors.gd":
	func extrude(records: PackedVector2Array, origin: Vector2, height_at: Callable) -> Array:
		# Local positive coordinates keep the area test precise. A footprint
		# belongs to one cell even if a wall crosses its edge: do not clip it
		# or apply network tile budgets to this prevalidated survey.
		_size = INF
		_height = func(x: float, z: float): return height_at.call(x + origin.x, z + origin.y)
		var local := Transform2D(0.0, -origin)
		var i := 0
		while i < records.size():
			var end := i + 1 + int(records[i].x)
			_building(local * records.slice(i + 1, end), {"render_height": records[i].y})
			i = end
		var world := Transform3D(Basis.IDENTITY, Vector3(origin.x, 0, origin.y))
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = world * _vertices
		arrays[Mesh.ARRAY_NORMAL] = _normals
		arrays[Mesh.ARRAY_COLOR] = _colors
		arrays[Mesh.ARRAY_TEX_UV] = _uv
		arrays[Mesh.ARRAY_TEX_UV2] = _styles
		arrays[Mesh.ARRAY_INDEX] = _indices
		return arrays


func _init() -> void:
	_material.shader = preload("res://scenery/world/architecture.gdshader")


func build(cell: Vector2i, height_at: Callable) -> Variant:
	if not _cells.has(cell):
		return null
	var records := _airfields.filter(cell, _cells[cell])
	if records.is_empty():
		return null
	return Batch.new().extrude(records, _origins[cell], height_at)


func mount(parent: Node3D, data) -> void:
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, data)
	var instance := MeshInstance3D.new()
	instance.name = "Buildings"
	instance.mesh = mesh
	instance.material_override = _material
	parent.add_child(instance)


func light(night: float, hour: float, haze = null) -> void:
	_material.set_shader_parameter("night", night)
	_material.set_shader_parameter("hour", hour)
	_material.set_shader_parameter("distance_haze", haze)
