extends SceneTree
var failed := false

func check(result: bool, label: String) -> void:
	if not result:
		push_error(label)
		failed = true

func _init() -> void:
	var type = load("res://flight/activity/logbook.gd")
	if not type:
		quit(1)
		return
	var root_path := "user://test-%s" % Time.get_ticks_usec()
	var book = type.new(root_path)
	var plane := preload("res://flight/motion.gd").new()
	var strip := preload("res://flight/runway.gd").new()
	strip.start(plane,true)
	book.begin(plane,9)
	for i in 2400:
		strip.step(plane,1.0/60,Vector3.ZERO,-1)
		book.advance(plane,strip,1.0/60)
	check(book.score > 0 and book.score <= 85 and book.flights == 1, "assisted arrival scores once")
	var again = type.new(root_path)
	check(again.best.get("Dusk",0) == book.score and again.total_m > 1700,"reload score and distance")
	for index in [10,11]:
		strip.reset()
		plane.spawn(Vector3.ZERO,0)
		book.begin(plane,index)
		var stops = book.points()
		plane.position = stops[1]
		book.advance(plane,strip,0.1)
		check(book.gate == 0,"missed gates do not count")
		for target in stops:
			plane.position = target
			book.advance(plane,strip,2.0)
		check(book.gate == stops.size() and book.finished,"tour complete")
	check(book.flights == 3 and book.best.size() == 3, "independent records")
	for file in DirAccess.get_files_at(root_path):
		DirAccess.remove_absolute(root_path.path_join(file))
	DirAccess.remove_absolute(root_path)
	print("Activity checks: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
