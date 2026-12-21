extends SceneTree

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	var city := preload("res://scenery/rio/terrain/city.gd").new()
	var landmarks := preload("res://scenery/rio/landmarks/landmarks.gd").new()
	root.add_child(city)
	root.add_child(landmarks)
	landmarks.setup(city)
	var failed := false
	for deck in landmarks._decks:
		var low := INF
		var point := Vector3.ZERO
		for i in range(0, int(deck.length), 5):
			var center: Vector3 = deck.path.sample_baked(i)
			var side: Vector3 = (deck.path.sample_baked(i + 1) - center).cross(Vector3.UP).normalized()
			for lane in deck.lanes:
				var p: Vector3 = center + side * (lane - (deck.lanes - 1) * 0.5) * 3.55
				var clearance: float = p.y - city.height_at(p.x, p.z)
				if clearance < low:
					low = clearance
					point = p
		if low < 0:
			printerr("Buried deck at ", point, ": ", low, " m")
			failed = true
	landmarks.free()
	city.free()
	quit(int(failed))
