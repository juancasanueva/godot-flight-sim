extends SceneTree

func _initialize() -> void:
	call_deferred("_test")


func _test() -> void:
	var bay := preload("res://scenery/bay.gd").new()
	root.add_child(bay)
	var obstacles := preload("res://flight/obstacles.gd").new()
	obstacles.build(bay)
	var flank := Vector3(6657, bay.height_at(6641, 2749) + 100, 2749)
	# DataSF area 769: the high-rise at 555 California Street.
	var base := bay.height_at(6555, 3094)
	var hits := [
		obstacles.contact(flank, bay),
		obstacles.contact(flank, bay),
		obstacles.contact(Vector3(6555, base + 200, 3094), bay),
		obstacles.contact(Vector3(6555, base + 250, 3094), bay),
		obstacles.contact(Vector3(7157, 310, 3362), bay),
		obstacles.contact(Vector3(6641, 200, 2749), bay),
		obstacles.contact(Vector3(6641, bay.height_at(6641, 2749) + 243, 2749), bay),
		obstacles.contact(Vector3(6641, 200, 2775), bay),
		obstacles.contact(Vector3(0, 70, 0), bay),
	]
	var passed := hits == [true, true, true, false, true, true, true, false, true]
	print("City contacts: ", hits)
	bay.queue_free()
	await process_frame
	quit(0 if passed else 1)
