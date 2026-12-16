extends RefCounted
## Share a few grids across all tiles, including the inset. The vertex shader
## collapses alternate rows before a swap, so neighbours need no skirts.

const FINE := Rect2i(6, 10, 9, 22) # zoom-15 tiles relative to the bay
const MOVEMENT := 80.0
const TRANSITIONS := [520.0, 1400.0, 3200.0, 7800.0, 15600.0]
# For each row of gate.png, columns whose maximum elevation is below
# -3 m, including a 12-sample halo. No need to tessellate the sea floor.
const SUBMERGED := [
	[8], [], [], [], [],
	[], [6, 7], [7, 8], [7, 8], [7, 8],
	[2, 6, 7, 8], [0, 2, 3, 4], [0, 1, 2, 3, 4], [0, 1], [0, 1],
	[0, 1], [0, 1], [0, 1], [0, 1], [0, 1], [0, 1], [0, 1],
]


class Patch extends MeshInstance3D:
	var width: int
	var first_level: int


var _patches: Array[Patch] = []
var _grids: Dictionary[Vector2i, PlaneMesh] = {}
var _previous := Vector3.INF


func build(bay: Node3D, material: ShaderMaterial) -> void:
	var tile: float = bay.SPAN / 40.0
	var origin: Vector2 = bay.ORIGIN - Vector2.ONE * bay.PIXEL * 0.5
	material.set_shader_parameter("lod_limits", PackedFloat32Array(TRANSITIONS))
	# Keep large patches for the distant hills; subdivide across the high-resolution corridor.
	for y in range(0, 40, 4):
		for x in range(0, 40, 4):
			var block := Rect2i(x, y, 4, 4)
			var width := 1 if FINE.intersects(block) else 4
			for j in range(y, y + 4, width):
				for i in range(x, x + 4, width):
					var cell := Vector2i(i, j)
					var patch := _patch(cell, width, tile, origin, material)
					bay.add_child(patch)
					_patches.append(patch)


func _patch(cell: Vector2i, width: int, tile: float, origin: Vector2, material: ShaderMaterial) -> Patch:
	var side := tile * width
	var center := (Vector2(cell) + Vector2.ONE * width * 0.5) * tile - origin
	var patch := Patch.new()
	patch.width = width
	patch.first_level = 3
	if FINE.has_point(cell):
		var local := cell - FINE.position
		if local.x in SUBMERGED[local.y]:
			patch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		else:
			patch.first_level = 0
	patch.position = Vector3(center.x, 0, center.y)
	patch.custom_aabb = AABB(Vector3(-side / 2, -16, -side / 2), Vector3(side, 850, side))
	patch.mesh = _grid(width, 3, side, material)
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


func update(camera: Vector3) -> void:
	if camera.distance_squared_to(_previous) < MOVEMENT * MOVEMENT:
		return
	_previous = camera
	for patch in _patches:
		var grid: PlaneMesh = patch.mesh
		var side := grid.size.x
		# A lower bound on distance to any vertex, including movement
		# between updates. Never retire vertices still mid-transition.
		var relative := (camera - patch.position).abs()
		var gap := relative - Vector3(side * 0.5, 0, side * 0.5)
		var nearest := gap.max(Vector3.ZERO).length() - MOVEMENT
		var level := patch.first_level
		while level < TRANSITIONS.size() and nearest > TRANSITIONS[level]:
			level += 1
		var next := _grid(patch.width, level, side, grid.material)
		if grid != next:
			patch.mesh = next
