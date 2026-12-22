extends SceneTree
## A city block must leave memory once it is out of reach: a flight over a city builds hundreds of them.

var failed := false


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	for place in ["nyc", "paris", "rio", "cape"]:
		var city = load("res://scenery/%s/terrain/city.gd" % place).new()
		city.set_process(false)
		root.add_child(city)
		var cell: Vector2i = city._survey.keys()[city._survey.size() / 2]
		var block = city._new_block(cell)
		block.build_tile(city._survey[cell], city._heights)
		var trace: WeakRef = weakref(block)
		block = null
		if trace.get_ref():
			failed = true
			push_error("A block of %s stays in memory for ever" % place)
		city.free()
		await process_frame
	print("City release: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
