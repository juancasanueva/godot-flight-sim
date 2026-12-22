extends SceneTree
## The surveyed Bay: current skyline, solid streets, clear airfields, and the
## bay windows that make San Francisco.

const Bay := preload("res://scenery/bay.gd")
const Geo := preload("res://scenery/sf/geo.gd")
const City := preload("res://scenery/sf/city/city.gd")
const Styles := preload("res://scenery/sf/city/styles.gd")
const Fittings := preload("res://scenery/sf/city/fittings.gd")
const Sites := preload("res://scenery/airport/sites.gd")

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	_test.call_deferred()


func _test() -> void:
	for site in [[-122.4783, 37.8199], [-122.2, 37.6], [-122.5, 37.9]]:
		check(Geo.lon_lat(Geo.project(site[0], site[1])).distance_to(Vector2(site[0], site[1])) < 0.0001, "Projection round trip")
	check(Geo.project(-122.4783, 37.8199).length() < 60.0, "The frame starts at the Golden Gate")
	_survey()
	var bay := Bay.new()
	root.add_child(bay)
	_solid(bay)
	_streets(bay)
	await _layers(bay)
	bay.free()
	quit(1 if failed else 0)


func _survey() -> void:
	var cells := City.survey()
	check(cells.size() > 1000, "Cells around the whole Bay")
	var buildings := 0
	var tall := 0
	for cell: Vector2i in cells:
		check(Geo.CELLS.has_point(cell), "Inside the region")
		for sky in 2:
			var shapes: PackedVector3Array = cells[cell][sky]
			var i := 0
			while i < shapes.size():
				buildings += 1
				tall += sky
				i += int(shapes[i].x) + 2
			check(i == shapes.size(), "Whole records")
	print(buildings, " buildings, ", tall, " on the skyline")
	check(buildings > 550000 and tall > 700, "The survey is complete")


func _at(lon: float, lat: float, altitude: float, bay: Bay) -> Vector3:
	var p := Geo.project(lon, lat)
	return Vector3(p.x, bay.height_at(p.x, p.y) + altitude, p.y)


func _solid(bay: Bay) -> void:
	var obstacles := preload("res://flight/obstacles.gd").new()
	obstacles.build(bay)
	var gate := bay as Node3D # Its own bridge model is checked elsewhere.
	for tower in [["181 Fremont", -122.39536, 37.78965, 180.0, 260.0], ["Millennium Tower", -122.39607, 37.79055, 150.0, 210.0],
			["Ordway Building, Oakland", -122.26421, 37.80887, 90.0, 140.0], ["a house in the Sunset", -122.48480, 37.75500, 2.0, 30.0]]:
		var found := false
		for x in range(-3, 4):
			for y in range(-3, 4):
				var p := _at(tower[1], tower[2], tower[3], bay) + Vector3(x * 4, 0, y * 4)
				found = found or obstacles.contact(p, gate)
				check(not obstacles.contact(p + Vector3.UP * tower[4], gate), "Clear above " + tower[0])
		check(found, tower[0] + " is solid")
	# Nothing may stand on the runways that a flight can use.
	for field in Sites.FIELDS:
		for strip in field.strips:
			for step in 21:
				var p: Vector2 = strip[0].lerp(strip[1], step / 20.0)
				check(not obstacles.contact(Vector3(p.x, bay.height_at(p.x, p.y) + 3.0, p.y), gate), "Clear runway at " + field.code)


func _streets(bay: Bay) -> void:
	var alamo := Geo.cell_at(Geo.project(-122.4330, 37.7763))
	var block = bay.city.build(alamo)
	check(block.fittings[Fittings.CANTED].size() / 20 > 800, "Bay windows around Alamo Square")
	check(block.fittings[Fittings.GABLE].size() / 20 > 80, "Queen Anne gables")
	check(block.fittings[Fittings.CORNICE].size() / 20 > 400, "Cornices")
	check(block.skipped < 12, "Roofs that cannot be drawn: %d" % block.skipped)
	var walls: PackedVector3Array = block.arrays[Mesh.ARRAY_VERTEX]
	print("Alamo Square: ", walls.size(), " vertices, ", block.fittings.map(func(rows: PackedFloat32Array) -> int: return rows.size() / 20))
	var sunset = bay.city.build(Geo.cell_at(Geo.project(-122.4900, 37.7540)))
	check(sunset.fittings[Fittings.PENT].size() / 20 > 200, "Tiled fronts in the Sunset")
	# Attached houses hide the walls between them.
	var hidden := 0
	var shapes: PackedVector3Array = City.survey()[alamo][0]
	var i := 0
	while i < shapes.size():
		for k in int(shapes[i].x):
			hidden += int(shapes[i + 2 + k].z == 3.0)
		i += int(shapes[i].x) + 2
	check(hidden > 900, "Shared walls are not drawn twice")


func _layers(bay: Bay) -> void:
	var camera := Camera3D.new()
	root.add_child(camera)
	bay.set_quality(0)
	var p := Geo.project(-122.4330, 37.7763)
	var cell := Geo.cell_at(p)
	var shell: MeshInstance3D = bay.city._shells[cell]
	check(shell.visible, "Plain shells until the streets arrive")
	camera.position = Vector3(p.x, 200, p.y)
	var region := bay.get_node("Region")
	for step in 240:
		await process_frame
		if region.has_node("Cell_%d_%d" % [cell.x, cell.y]):
			break
	check(region.has_node("Cell_%d_%d/Buildings/Bays" % [cell.x, cell.y]), "Detailed streets")
	check(not shell.visible, "Never both layers")
	camera.position = Vector3(90000, 200, 0)
	for step in 6:
		await process_frame
	check(shell.visible, "Shells return")
	bay.set_street_weather(0.5, 1.0)
	for material in [bay.city.facades, bay.city.distant, bay.city.fittings]:
		check(material.get_shader_parameter("night") == 1.0, "Every layer lights up")
	camera.free()
