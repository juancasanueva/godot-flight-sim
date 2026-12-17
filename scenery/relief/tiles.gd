extends RefCounted
## Share a few grids across all tiles, including the inset. The vertex shader
## collapses alternate rows before a swap, so neighbours need no skirts.

const FINE := Rect2i(6, 10, 9, 22) # zoom-15 tiles relative to the bay
const CITY := Rect2i(12, 16, 12, 12) # downtown and Bay Bridge
const MOVEMENT := 80.0
const TRANSITIONS := [295.0, 520.0, 1400.0, 3200.0, 10200.0, 19600.0]
# A remote camera still owns the horizon. Keep only a compact set of
# transition rings under the aircraft, scaled by the graphics preset.
const AIRCRAFT_LIMITS := [340.0, 610.0, 920.0, 1320.0, 1850.0, 2600.0]
# For each row of gate.png, columns whose maximum elevation is below
# -3 m, including a 12-sample halo. No need to tessellate the sea floor.
const SUBMERGED := [
	[8], [], [], [], [],
	[], [6, 7], [7, 8], [7, 8], [7, 8],
	[2, 6, 7, 8], [0, 2, 3, 4], [0, 1, 2, 3, 4], [0, 1], [0, 1],
	[0, 1], [0, 1], [0, 1], [0, 1], [0, 1], [0, 1], [0, 1],
]


class Patch extends MeshInstance3D:
	var half_tiles: int
	var first_level: int


var _patches: Array[Patch] = []
var _grids: Dictionary[Vector2i, PlaneMesh] = {}
var _previous := Vector3.INF
var _previous_aircraft := Vector3.INF
var _previous_scale := 0.0


func build(bay: Node3D, material: ShaderMaterial) -> void:
	var tile: float = bay.SPAN / 40.0
	var origin: Vector2 = bay.ORIGIN - Vector2.ONE * bay.PIXEL * 0.5
	material.set_shader_parameter("lod_limits", PackedFloat32Array(TRANSITIONS))
	material.set_shader_parameter("aircraft_limits", PackedFloat32Array(AIRCRAFT_LIMITS))
	material.set_shader_parameter("city_bounds", Vector4(CITY.position.x, CITY.position.y,
		CITY.end.x, CITY.end.y) * tile)
	# Keep large patches for the distant hills; subdivide across the high-resolution corridor.
	for y in range(0, 40, 4):
		for x in range(0, 40, 4):
			var block := Rect2i(x, y, 4, 4)
			var width := 1 if FINE.intersects(block) or CITY.intersects(block) else 4
			for j in range(y, y + 4, width):
				for i in range(x, x + 4, width):
					_cell(bay, material, Vector2i(i, j), width, tile, origin)


func _cell(bay: Node3D, material: ShaderMaterial, cell: Vector2i,
		width: int, tile: float, origin: Vector2) -> void:
	var local := cell - FINE.position
	var submerged: bool = FINE.has_point(cell) and local.x in SUBMERGED[local.y]
	var fine := FINE.has_point(cell) and not submerged
	var first := 0 if fine else (2 if CITY.has_point(cell) else 4)
	# Half-tiles cap the closest mesh at 256² quads, even at 1.89 m.
	var count := 2 if fine else 1
	var half_tiles := 1 if fine else width * 2
	for dy in count:
		for dx in count:
			var corner := Vector2(cell) + Vector2(dx, dy) * 0.5
			var patch := _patch(corner * tile - origin, half_tiles, first, tile, material)
			if submerged:
				patch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			bay.add_child(patch)
			_patches.append(patch)


func _patch(corner: Vector2, width: int, first: int, tile: float, material: ShaderMaterial) -> Patch:
	var side := tile * width * 0.5
	var patch := Patch.new()
	patch.half_tiles = width
	patch.first_level = first
	patch.position = Vector3(corner.x + side / 2, 0, corner.y + side / 2)
	patch.custom_aabb = AABB(Vector3(-side / 2, -16, -side / 2), Vector3(side, 850, side))
	patch.mesh = _grid(width, 4, side, material)
	return patch


func _grid(width: int, level: int, side: float, material: ShaderMaterial) -> PlaneMesh:
	var key := Vector2i(width, level)
	if not _grids.has(key):
		var grid := PlaneMesh.new()
		grid.size = Vector2.ONE * side
		grid.subdivide_width = (256 * width >> level) - 1
		grid.subdivide_depth = grid.subdivide_width
		grid.material = material
		_grids[key] = grid
	return _grids[key]


func update(camera: Vector3, aircraft := Vector3.ONE * 100000.0, scale := 1.0) -> void:
	if (scale == _previous_scale and camera.distance_squared_to(_previous) < MOVEMENT * MOVEMENT
			and aircraft.distance_squared_to(_previous_aircraft) < MOVEMENT * MOVEMENT):
		return
	_previous = camera
	_previous_aircraft = aircraft
	_previous_scale = scale
	for patch in _patches:
		var grid: PlaneMesh = patch.mesh
		var side := grid.size.x
		# A lower bound on distance to any vertex, including movement
		# between updates. Never retire vertices still mid-transition.
		var half := Vector3(side * 0.5, 0, side * 0.5)
		var camera_gap := (camera - patch.position).abs() - half
		var aircraft_gap := (aircraft - patch.position).abs() - half
		var nearest := camera_gap.max(Vector3.ZERO).length() - MOVEMENT
		var jet_nearest := (aircraft_gap.max(Vector3.ZERO).length() - MOVEMENT) / scale
		var level := patch.first_level
		while (level < TRANSITIONS.size() and nearest > TRANSITIONS[level]
				and jet_nearest > AIRCRAFT_LIMITS[level]):
			level += 1
		var next := _grid(patch.half_tiles, level, side, grid.material)
		if grid != next:
			patch.mesh = next
