extends SceneTree

const DT := 1.0 / 60.0
var plane := preload("res://flight/motion.gd").new()
var field := preload("res://flight/runway.gd").new()
var deck
var failed := false

func check(result: bool, label: String) -> void:
	if not result:
		push_error(label)
		failed = true

func tick(thrust: float, stick := Vector3.ZERO) -> void:
	var previous := plane.position
	if not deck.drive(plane, DT, stick, thrust):
		field.step(plane, DT, stick, thrust)
	deck.contact(plane, previous)

func _init() -> void:
	var type = load("res://flight/deck.gd")
	if not type or not type.can_instantiate():
		quit(1)
		return
	deck = type.new()
	check(not deck.nearby(deck.CENTER + Vector3(1500,22,10)), "passing beside ship keeps gear up")
	deck.start(plane, false)
	var shuttle := plane.position
	check(shuttle == Vector3(-7794, 22, 3454) and deck.nearby(shuttle), "hooked on catapult")
	for i in 45:
		tick(1)
	check(deck.restrained and plane.speed == 0 and plane.position == shuttle, "hold during spool")
	for i in 60:
		tick(1)
	check(deck.launching and not deck.restrained and plane.position.z < shuttle.z, "catapult stroke")
	for i in 180:
		tick(0)
	check(not deck.launching and not deck.hard_contact and plane.position.y > 25
			and plane.position.z < 3335, "safe departure even after releasing power mid-stroke")

	deck.start(plane, true)
	tick(-1)
	check(deck.assist, "aligned approach enables assist")
	tick(-1, Vector3.RIGHT)
	check(not deck.assist, "steering cancels assist")
	deck.start(plane, true)
	for i in 2400:
		tick(-1)
		if deck.arresting or deck.hard_contact:
			break
	check(deck.arresting and deck.wire == 1 and plane.speed > 0, "assisted trap on wire two")
	for i in 240:
		tick(-1)
	check(deck.landed and not deck.hard_contact and plane.speed == 0 and plane.position.y == 22
			and plane.position.z > 3500 and plane.position.z < 3600, "stopped on deck")
	tick(1)
	check(deck.restrained and deck.wire == -1 and plane.position == shuttle, "ready to relaunch")

	# Manual approaches from free flight use the same contact test.
	for i in 4:
		descend(125 - i * 14 + 0.5)
		check(deck.wire == i and deck.arresting and not deck.assist, "manual wire %d" % (i + 1))
	descend(82)
	check(deck.wire == -1 and not deck.hard_contact and plane.pitch > 0, "late touchdown goes around")
	descend(126, 160)
	check(deck.hard_contact and not deck.arresting, "unsafe speed")
	for p in [Vector3(24, 45, 0), Vector3(38, 21, -55), Vector3(38, 21, 85), Vector3(0, 10, 160)]:
		deck.reset()
		plane.position = deck.CENTER + p
		deck.contact(plane, plane.position)
		check(deck.hard_contact, "collision at %s" % p)
	deck.reset()
	plane.spawn(Vector3(0, 100, 0), 0)
	check(not deck.drive(plane, DT, Vector3.ZERO, -1) and not deck.nearby(plane.position)
			and not deck.hard_contact, "ordinary flight belongs to the runway integrator")
	deck = type.new(true)
	deck.start(plane, false)
	check(absf(plane.position.x - deck.CENTER.x - 10.4) < .1 and plane.yaw > 0,
		"Enterprise starboard rail")
	for i in 200:
		tick(1)
	check(plane.position.y > 22 and plane.position.x < deck.CENTER.x + 4, "angled launch")
	deck.start(plane, true)
	for i in 2100:
		tick(-1)
	check(deck.landed and deck.wire == 1 and absf(plane.position.x - deck.CENTER.x
		- deck.lane(plane.position.z - deck.CENTER.z)) < .1, "Enterprise angled recovery")
	print("Carrier deck: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)

func descend(z: float, speed := 80.0) -> void:
	deck.reset()
	plane.spawn(deck.CENTER + Vector3(deck.lane(z), 22.01, z), -rad_to_deg(atan(0.13)))
	plane.pitch = -0.05
	plane.speed = speed
	tick(0)
