extends RefCounted
## San Francisco and the towns around the Bay. Three layers share one survey:
## the skyline and plain shells of the city are always there, and every cell
## near the camera is replaced by its detailed blocks (see region.gd).

const Geo := preload("res://scenery/sf/geo.gd")
const Near := preload("res://scenery/sf/city/block.gd")
const Distant := preload("res://scenery/sf/city/distant.gd")
const Fittings := preload("res://scenery/sf/city/fittings.gd")
const PACKS := ["res://scenery/sf/city/north.res", "res://scenery/sf/city/south.res"]
const SPLIT := 27 # First row of cells in the southern pack.
const BINS := 16
const BIN := Geo.STEP / BINS
const HORIZON := 20000.0
const SHELLS := 8000.0
const STREETS := 2300.0 # Beyond this San Francisco's own shells do as well.

static var _survey := {}

var facades := ShaderMaterial.new()
var distant := ShaderMaterial.new()
var fittings := ShaderMaterial.new()
var _meshes := Fittings.models()
var _shells: Dictionary[Vector2i, MeshInstance3D] = {}
var _hidden: Dictionary[Vector2i, bool] = {}


static func survey() -> Dictionary:
	if _survey.is_empty():
		for path: String in PACKS:
			if ResourceLoader.exists(path):
				_survey.merge(load(path).get_meta("cells"))
	return _survey


func _init() -> void:
	facades.shader = preload("res://scenery/sf/city/facades.gdshader")
	distant.shader = preload("res://scenery/sf/city/distant.gdshader")
	fittings.shader = preload("res://scenery/sf/city/fittings.gdshader")


## The permanent layers, built on every core before the first frame.
func install(bay: Node3D) -> void:
	var cells := survey()
	var keys := cells.keys()
	var shells := []
	var towers := []
	shells.resize(keys.size())
	towers.resize(keys.size())
	var job := WorkerThreadPool.add_group_task(func(i: int) -> void:
		var records: Array = cells[keys[i]]
		shells[i] = Distant.new().shell(records[0], _downtown(keys[i]))
		if not records[1].is_empty():
			var block := Near.new(keys[i])
			block.raise(records[1])
			towers[i] = block.arrays, keys.size())
	WorkerThreadPool.wait_for_group_task_completion(job)
	for i in keys.size():
		if shells[i]:
			_shells[keys[i]] = _instance(bay, keys[i], shells[i], distant, SHELLS)
			_shells[keys[i]].name = "Shell_%d_%d" % [keys[i].x, keys[i].y]
		if towers[i]:
			var tower := _instance(bay, keys[i], towers[i], facades, HORIZON)
			tower.name = "Skyline_%d_%d" % [keys[i].x, keys[i].y]


# Everything within San Francisco stays in sight; elsewhere only what is big
# enough to stand out against the photograph.
static func _downtown(cell: Vector2i) -> bool:
	var at := Geo.corner(cell) + Vector2.ONE * Geo.STEP * 0.5
	return at.x > -3400.0 and at.x < 11200.0 and at.y > -1700.0 and at.y < 14000.0


func _instance(bay: Node3D, cell: Vector2i, arrays: Array, material: Material, reach: float) -> MeshInstance3D:
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = material
	var corner := Geo.corner(cell)
	node.position = Vector3(corner.x, 0, corner.y)
	node.visibility_range_end = reach
	bay.register_scenery(node)
	bay.add_child(node)
	return node


## Detailed blocks of one cell. Runs on a worker.
func build(cell: Vector2i, _height_at := Callable()) -> Variant:
	var cells := survey()
	if not cells.has(cell):
		return null
	var block := Near.new(cell)
	block.raise(cells[cell][0])
	block.furnish(cells[cell][1])
	return block if block.arrays or block.furnished() else null


func mount(parent: Node3D, block: Near) -> void:
	var tile := Node3D.new()
	tile.name = "Buildings"
	var corner := Geo.corner(block.cell)
	tile.position = Vector3(corner.x, 0, corner.y)
	if block.arrays:
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, block.arrays)
		var walls := MeshInstance3D.new()
		walls.name = "Walls"
		walls.mesh = mesh
		walls.material_override = facades
		tile.add_child(walls)
	Fittings.mount(tile, _meshes, block.fittings, fittings)
	tile.set_meta("cell", block.cell)
	parent.add_child(tile)


## The plain shells return when a detailed cell is dropped.
func dismiss(cell: Vector2i) -> void:
	_hidden.erase(cell)
	_show(cell)


func _show(cell: Vector2i) -> void:
	var shell: MeshInstance3D = _shells.get(cell)
	if is_instance_valid(shell):
		shell.visible = not _hidden.has(cell)


func detail(tile: Node3D, distance: float, scale: float) -> void:
	var cell: Vector2i = tile.get_meta("cell")
	tile.visible = distance < STREETS * scale or not _shells.has(cell) or not _downtown(cell)
	if tile.visible:
		_hidden[cell] = true
	else:
		_hidden.erase(cell)
	_show(cell)
	for layer: GeometryInstance3D in tile.get_children():
		var near := distance < 1800.0
		if layer.has_meta("reach"):
			var reach: float = layer.get_meta("reach")
			layer.visible = distance < (reach + Geo.STEP * 0.7) * scale
			near = distance < 900.0 and layer.get_meta("shadow")
		layer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if near else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func light(night: float, hour: float, haze: Variant = null, wetness := 0.0) -> void:
	for material in [facades, distant, fittings]:
		material.set_shader_parameter("night", night)
		material.set_shader_parameter("hour", hour)
		material.set_shader_parameter("distance_haze", haze)
		material.set_shader_parameter("wetness", wetness)


## Every building touching an area, as [bounds, [outline, bottom, top]].
func prisms(area: Rect2, from_height := 0.0) -> Array:
	var cells := survey()
	var seen := {}
	var result := []
	var first := Vector2i(((area.position + Geo.ORIGIN) / BIN).floor())
	var last := Vector2i(((area.end + Geo.ORIGIN) / BIN).floor())
	for y in range(maxi(0, first.y), last.y + 1):
		for x in range(maxi(0, first.x), last.x + 1):
			var home := Vector2i(x / BINS, y / BINS)
			if not cells.has(home):
				continue
			var offsets: PackedInt32Array = cells[home][2]
			if offsets.is_empty():
				continue
			var bin := (y % BINS) * BINS + x % BINS
			for j in range(offsets[bin], offsets[bin + 1]):
				var address := ~offsets[j] if offsets[j] < 0 else offsets[j]
				var owner := home + Vector2i(address % 9 % 3 - 1, address % 9 / 3 - 1)
				var key := Vector4i(owner.x, owner.y, address / 9, int(offsets[j] < 0))
				if seen.has(key):
					continue
				seen[key] = true
				var shapes: PackedVector3Array = cells[owner][1 if offsets[j] < 0 else 0]
				var head := address / 9
				if shapes[head].y < from_height:
					continue
				var corner := Geo.corner(owner)
				var level := shapes[head + 1]
				var ring := PackedVector2Array()
				var box := Rect2(Vector2(shapes[head + 2].x, shapes[head + 2].y) + corner, Vector2.ZERO)
				for k in int(shapes[head].x):
					ring.append(Vector2(shapes[head + 2 + k].x, shapes[head + 2 + k].y) + corner)
					box = box.expand(ring[k])
				var bottom := level.x + shapes[head].z if shapes[head].z > 0.0 else level.y - 1.0
				var top := level.x + shapes[head].y
				result.append([AABB(Vector3(box.position.x, bottom, box.position.y),
						Vector3(box.size.x, top - bottom, box.size.y)), [ring, bottom, top]])
	return result
