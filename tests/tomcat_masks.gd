extends "res://tests/controls.gd"


func test() -> void:
	screen.size = Vector2i(1600, 900)
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	var path := "user://tomcat-masks-%d.json" % Time.get_ticks_usec()
	var fleet = game.fleet
	fleet.path = path
	for value in [-1, 16, 1.5, "2", false, null, [], {}, 0, 15]:
		var data := {"Strike":3, "artwork":37, "tomcat_artwork":value}
		var file := FileAccess.open(path, FileAccess.WRITE)
		file.store_string(JSON.stringify(data))
		file.close()
		var old := FileAccess.get_sha256(path)
		fleet.restore(game)
		check(fleet.tomcat_artwork == (15 if value is int and value == 15 else 0)
			and fleet.artwork == 37 and fleet.paint_for("Strike", 0) == 3
			and FileAccess.get_sha256(path) == old, "Restore mask: %s" % [value])
	var before := FileAccess.get_sha256(path)
	check(DirAccess.make_dir_absolute(path + ".tmp") == OK, "Block temporary save location")
	check(not fleet.remember_artwork(1, 0) and not fleet.remember_paint("Strike", 1)
		and fleet.artwork == 37 and fleet.tomcat_artwork == 15 and fleet.paint_for("Strike", 0) == 3
		and FileAccess.get_sha256(path) == before, "Failed writes preserve disk and in-memory selections")
	DirAccess.remove_absolute(path + ".tmp")
	DirAccess.remove_absolute(path)
	quit(1 if failed else 0)
