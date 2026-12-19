extends SceneTree

var failed := false

func check(result: bool, label: String) -> void:
	if not result:
		push_error(label)
		failed = true

func _init() -> void:
	var type = load("res://flight/runway.gd")
	if not type:
		quit(1)
		return
	var plane := preload("res://flight/motion.gd").new()
	var field = type.new()
	var dt := 1.0/60
	field.start(plane,false)
	var spawn := plane.position
	field.step(plane,dt,Vector3.ZERO,0)
	check(plane.position == spawn and plane.speed == 0, "parked until throttle")
	for i in 480:
		field.step(plane,dt,Vector3(0,1,0),1)
	check(not field.rolling and plane.position.y > 10, "takeoff")
	field.start(plane,true)
	for i in 2400:
		field.step(plane,dt,Vector3.ZERO,-1)
	check(field.rolling and field.landed and plane.speed == 0, "assisted landing and stop")
	field.start(plane,true)
	for i in 14:
		plane.select_controls(Vector3.DOWN, Vector3.ZERO, true)
		plane.step(dt, Vector3.DOWN, 0)
	plane.position = spawn + Vector3.UP * .01
	plane.select_controls(Vector3.ZERO, Vector3.ZERO, true)
	field.step(plane, dt, Vector3.ZERO, 0)
	check(field.landed and plane.climb == 0 and plane.seat_acceleration == Vector3.ZERO,
		"Touchdown clears descent and cockpit load")
	field.start(plane,true)
	plane.position = spawn + Vector3.UP*0.02
	plane.roll = 1.0
	plane.pitch = -0.5
	field.step(plane,dt,Vector3.ZERO,0)
	check(field.hard_contact and not field.landed, "hard contact is not a landing")
	field.reset()
	check(not field.hard_contact and not field.rolling, "restart resets flags")
	print("Runway: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
