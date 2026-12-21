extends SceneTree
## Test the carriageway, not the folded kerbs or the underside of the deck.

class Bay extends "res://scenery/bay.gd":
	func _ready() -> void:
		pass


var bay := Bay.new()
var failed := false
var nodes := {}


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	root.add_child(bay)
	for airport in [false, true]:
		var freeway := preload("res://scenery/terrain/freeways.gd").new()
		freeway.build(bay, airport)
		var road := bay.get_node("AirportFreeway" if airport else "CityFreeway") as MeshInstance3D
		_decks(road)
		_traffic(road, airport)
		if airport:
			_crossings(freeway)
	bay.free()
	quit(int(failed))


func _node(k: Vector2i) -> float:
	if not nodes.has(k):
		var p := (Vector2(k) / 4.0 + Vector2.ONE * 0.5) * bay.PIXEL - bay.ORIGIN
		nodes[k] = bay.height_at(p.x, p.y)
	return nodes[k]


func _gap(point: Vector3) -> float:
	var ground := bay.height_at(point.x, point.z)
	# City tiles collapse from quarter-texel spacing to four texels.
	# SFO's southern plane stays at one texel. Both use a NE-SW diagonal.
	var grid := ((Vector2(point.x, point.z) + bay.ORIGIN) / bay.PIXEL - Vector2.ONE * 0.5) * 4
	for step: int in ([4] if grid.y >= 1280 * 4 else [1, 2, 4, 8, 16]):
		var corner := Vector2i((grid / step).floor()) * step
		var f := (grid - Vector2(corner)) / step
		if f.x + f.y > 1:
			corner += Vector2i.ONE * step
			step = -step
			f = Vector2.ONE - f
		var level := _node(corner) * (1 - f.x - f.y)
		level += _node(corner + Vector2i.RIGHT * step) * f.x
		level += _node(corner + Vector2i.DOWN * step) * f.y
		ground = maxf(ground, level)
	return point.y - ground


func _decks(road: MeshInstance3D) -> void:
	var arrays := road.mesh.surface_get_arrays(0)
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var styles: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV2]
	var lowest := INF
	var faces := 0
	for i in range(0, vertices.size(), 3):
		if styles[i].y < 0.5:
			continue
		faces += 1
		var a := vertices[i]
		var b := vertices[i+1]
		var c := vertices[i+2]
		for p: Vector3 in [a, b, c, (a+b)/2, (b+c)/2, (c+a)/2, (a+b+c)/3]:
			lowest = minf(lowest, _gap(p))
	print("%s: %d top triangles, minimum clearance %.3f m" % [road.name, faces, lowest])
	if faces < 1000 or lowest <= 0:
		push_error("%s must clear the Bay relief" % road.name)
		failed = true


func _traffic(road: MeshInstance3D, airport: bool) -> void:
	var cars := road.get_node("FreewayTraffic") as MultiMeshInstance3D
	var routes: Texture2D = cars.material_override.get_shader_parameter("routes")
	var atlas := routes.get_image()
	for z in atlas.get_height():
		for x in atlas.get_width():
			var c := atlas.get_pixel(x, z)
			if _gap(Vector3(c.r, c.g, c.b)) <= 0:
				push_error("%s traffic must follow the raised deck" % road.name)
				failed = true
				return
	if not airport:
		var link := atlas.get_pixel(atlas.get_width() - 1, 0)
		if not Vector3(link.r, link.g, link.b).is_equal_approx(Vector3(7740, 72, 3700)):
			push_error("Downtown freeway lost its elevated Bay Bridge connection")
			failed = true


func _crossings(freeway: RefCounted) -> void:
	# The dummy renderer does not retain per-instance transforms. Check
	# the exact boxes passed to the hardware batch before upload.
	var lowest := INF
	var roads := 0
	for i in freeway._hardware.size():
		var box: Transform3D = freeway._hardware[i]
		if minf(box.basis.x.length(), box.basis.z.length()) < 17.9:
			continue
		roads += 1
		var nx := ceili(box.basis.x.length() / 4)
		var nz := ceili(box.basis.z.length() / 4)
		for x in nx + 1:
			for z in nz + 1:
				var p := box * Vector3(float(x)/nx - 0.5, 0.5, float(z)/nz - 0.5)
				lowest = minf(lowest, _gap(p))
	print("SFO crossing: %d road boxes, minimum clearance %.3f m" % [roads, lowest])
	if roads < 3 or lowest <= 0:
		push_error("SFO crossing pavement must clear the peninsula")
		failed = true
