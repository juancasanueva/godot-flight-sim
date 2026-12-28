extends "res://flight/campaign/survey/land.gd"
## San Francisco Bay: two detailed districts, and the region around them.
const Trees := preload("res://scenery/region/trees.gd")
const Region := preload("res://scenery/region/region.gd")
const Roads := preload("res://scenery/region/roads.res")
const SQUARE := 100.0 # Of the grid the columns find their way on.
var _grown := {} # Squares of the regional forest read so far.
var _grid: AStarGrid2D
var _size: Vector2i


# What the scenery has planted and paved around the two detailed districts, and every road
# outside them.
func open() -> void:
	for wood: MultiMeshInstance3D in game.bay.find_children("*", "MultiMeshInstance3D", true, false):
		if not Trees.Detail.SPECIES.any(func(species: String) -> bool: return wood.name.begins_with(species)):
			continue
		for i in wood.multimesh.instance_count:
			var at := wood.global_transform * wood.multimesh.get_instance_transform(i).origin
			note(woods, Vector2(at.x, at.z), Vector2(at.x, at.z))
	for road in ["CityFreeway", "AirportFreeway"]:
		var deck := game.bay.find_child(road, true, false) as MeshInstance3D
		var faces := deck.mesh.get_faces()
		for i in range(0, faces.size(), 3):
			var middle := deck.global_transform * ((faces[i] + faces[i + 1] + faces[i + 2]) / 3)
			for k in 3:
				var corner := deck.global_transform * faces[i + k]
				pave(Vector2(middle.x, middle.z), Vector2(corner.x, corner.z), 3)
	for cell in Roads.get_meta("cells").values():
		var paths: PackedVector2Array = cell
		var start := 0
		while start < paths.size():
			var end := start + int(paths[start].x)
			for i in range(start + 1, end):
				pave(paths[i], paths[i + 1], absf(paths[start].y))
			start = end + 1


func reach(p: Vector2, room: float) -> void:
	for corner in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
		var cell := Vector2i(((p + corner * room + Trees.ORIGIN) / Trees.STEP).floor())
		if not _grown.has(cell) and Region.BOUNDS.has_point(cell):
			_grown[cell] = true
			var stands = game.bay._region.trees.build(cell, game.bay.height_at)
			for row: PackedFloat32Array in stands if stands else []:
				for i in range(0, row.size(), 16):
					note(woods, Vector2(row[i + 3], row[i + 11]), Vector2(row[i + 3], row[i + 11]))


func built(p: Vector2, room: float, height: float) -> bool:
	for x in range(floori((p.x - room) / 128), floori((p.x + room) / 128) + 1):
		for y in range(floori((p.y - room) / 128), floori((p.y + room) / 128) + 1):
			for entry in game.obstacles.near(Vector2i(x, y)):
				var box: AABB = entry[0]
				if box.end.y > height + .5 and Rect2(box.position.x, box.position.z, box.size.x, box.size.z).grow(room).has_point(p):
					return true
	return false


## Straight over the land, water and steep slopes left out.
func way(from: int, to: int) -> PackedVector2Array:
	if _grid == null:
		_size = Vector2i((Theatre.BOUNDS.size / SQUARE).floor())
		_grid = AStarGrid2D.new()
		_grid.region = Rect2i(Vector2i.ZERO, _size)
		_grid.update()
		for y in _size.y:
			for x in _size.x:
				var p := _middle(Vector2i(x, y))
				var h: float = game.bay.height_at(p.x, p.y)
				var steep := maxf(absf(game.bay.height_at(p.x + 50, p.y) - h), absf(game.bay.height_at(p.x, p.y + 50) - h))
				_grid.set_point_weight_scale(Vector2i(x, y), 45.0 if h < 1.2 else 1 + steep * .25)
	var cells := _grid.get_id_path(_cell(Theatre.PLACES[from].at), _cell(Theatre.PLACES[to].at))
	var out := PackedVector2Array()
	for k in range(0, cells.size(), 3):
		out.append(_middle(cells[k]))
	out.append(Theatre.PLACES[to].at)
	var curve := Curve2D.new()
	for p in out:
		curve.add_point(p)
	return curve.tessellate()


func _middle(cell: Vector2i) -> Vector2:
	return Theatre.BOUNDS.position + (Vector2(cell) + Vector2(.5, .5)) * SQUARE


func _cell(at: Vector2) -> Vector2i:
	return Vector2i(((at - Theatre.BOUNDS.position) / SQUARE).floor()).clamp(Vector2i.ZERO, _size - Vector2i.ONE)
