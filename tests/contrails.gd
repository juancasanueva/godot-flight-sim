extends "res://tests/lighting.gd"


func test() -> void:
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	game.set_process(false)
	var trails = game.get("contrails")
	check(trails != null, "Flight scene draws persistent exhaust contrails")
	if not trails:
		quit(1)
		return

	game.start(0, game.FLYING)
	_record(1)
	check(trails.mesh.get_surface_count() == 0, "No exhaust ice on a bridge pass")
	check(trails.airways.mesh.get_surface_count() >= 2, "Overflights trail ice above the bay")
	var sky: PackedVector3Array = trails.airways.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	check(sky[0].y > game.plane.FLIGHT_CEILING and sky[0].distance_to(sky[-1]) > 12000,
		"High airways cross many kilometres of sky")

	game.start(3, game.FLYING)
	game.view = 2
	_record(23)
	check(not game.jet.visible and trails.is_visible_in_tree(), "Cockpit does not hide the wake")
	check(trails.mesh.get_surface_count() == (2 if game.effects.trim.twin else 1),
		"Level flight above the clouds emits once per nozzle")
	if trails.mesh.get_surface_count() == 0:
		quit(1)
		return
	var strip: Array = trails.mesh.surface_get_arrays(0)
	var vertices: PackedVector3Array = strip[Mesh.ARRAY_VERTEX]
	var alpha: PackedColorArray = strip[Mesh.ARRAY_COLOR]
	var plume: MeshInstance3D = game.effects.plume
	var outlet: Vector3 = game.jet.transform * (plume.position + Vector3.FORWARD * plume.get_aabb().size.z * .5)
	check(((vertices[0] + vertices[1]) * .5).distance_to(outlet) < .02, "Recorded nozzle pose")
	check(vertices[0].distance_to(vertices[-1]) > 3600 and vertices.size() < 500,
		"Wrapped recording draws kilometres, not a strip per physics tick")
	check(vertices[-1].distance_to(vertices[-2]) > vertices[0].distance_to(vertices[1]) * 3 and
		alpha[0].a < .05 and alpha[20].a > .28 and alpha[-1].a < .05, "Ice develops, spreads and fades")

	game.cinema.photo = true
	game._process(2)
	# The new camera reorients the billboard edges, not their world centres.
	var frozen: Array = trails.mesh.surface_get_arrays(0)
	var edges: PackedVector3Array = frozen[Mesh.ARRAY_VERTEX]
	check((edges[40] + edges[41]).is_equal_approx(vertices[40] + vertices[41]) and
		frozen[Mesh.ARRAY_TEX_UV] == strip[Mesh.ARRAY_TEX_UV], "Photo freezes the wake")
	game.cinema.photo = false
	game.cinema.enter(game, false)
	game.cinema.seek(0)
	game._process(0)
	check(trails.mesh.get_surface_count() == 0, "No future segments at replay start")
	game.cinema.seek(6)
	game._process(0)
	var past: PackedVector3Array = trails.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	check(absf(past[0].distance_to(past[-1]) - 1200) < 60, "Seek uses only the preceding six seconds")
	game.stop_replay()
	game._process(0)
	check(trails.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX] == vertices, "Live path survives replay")
	if ResourceLoader.exists("res://models/local/hornet.glb"):
		key(KEY_TAB)
		key(KEY_RIGHT)
		key(KEY_SPACE)
		check(trails.mesh.get_surface_count() == 0, "Airframe change clears the old exhaust path")
		_record(1)
		check(trails.mesh.get_surface_count() == 2, "Twin exhausts leave two strips")
	key(KEY_R)
	check(trails.mesh.get_surface_count() == 0, "Retry immediately drops the old route")
	print("Contrails: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func _record(seconds: int) -> void:
	game.plane.speed = 200
	for i in seconds * game.cinema.tick_rate:
		game.plane.position -= game.plane.attitude().z * game.plane.speed / game.cinema.tick_rate
		game.cinema.record(game.plane)
	game.place_jet()
	game._process(0)
