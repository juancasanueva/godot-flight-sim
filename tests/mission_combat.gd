extends SceneTree

const Field := preload("res://flight/gunnery/range.gd")
const World := preload("res://flight/gunnery/world.gd")
var game
var combat
var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	run.call_deferred()


func start(id: int) -> void:
	game.start(game.RANGE, game.FLYING)
	combat.begin(game, id)
	game.place_jet()
	game.move_camera(0)
	game.cannon.present(game, true)


func tick(seconds: int) -> void:
	var velocity := Vector3.FORWARD * float(game.plane.speed)
	for i in seconds * 60:
		game.plane.position += velocity / 60
		game.place_jet()
		combat.advance(game, 1.0/60)
		game.cannon.advance(1.0/60, game.jet.transform, velocity)
	game.move_camera(0)
	game.cannon.present(game, true)


func run() -> void:
	var script = load("res://flight/missions/combat.gd")
	if not script or not script.can_instantiate():
		quit(1)
		return
	combat = script.new()
	root.size = Vector2i(1600, 900)
	game = load("res://flight.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	game.set_physics_process(false)
	start(0)
	var gun = game.cannon
	var field: Field = gun.training
	check(gun.mode == gun.Weapon.LONG and combat.goal() == 3 and field.total() == 3, "Air brief arms three drones")
	check(field.trace(Field.START, Field.START + Vector3.FORWARD * 1500, 0).is_empty(), "No hidden board collisions")
	var drone := field.targets[0]
	check(combat.marker() == drone.position, "Marker starts on the lead")
	tick(4)
	var patrol := drone.pose(4)
	check(absf(patrol.origin.z - drone.station.z) > 270 and patrol.basis != Basis.IDENTITY, "Drones maneuver beyond their stations")
	var ray := patrol.basis.z * 20
	check(field.trace(patrol.origin - ray, patrol.origin + ray, 4).get("target_id") == 0, "Cannon can hit a displaced drone")
	start(0)
	drone = field.targets[0]
	game.plane.position = drone.station + Vector3(100, 0, 900)
	tick(4)
	var breakaway := drone.pose(4)
	check(breakaway.origin.x < patrol.origin.x - 50, "A close pursuer on the right provokes a left break")
	game.cinema.scrubbing = true
	field.show_time(1)
	combat.advance(game, 1.0)
	check(drone.pose(5).is_equal_approx(breakaway), "No extra simulation during scrubbing")
	field.show_time(4)
	game.cinema.scrubbing = false
	check(drone.transform.is_equal_approx(breakaway), "Replay recovers the recorded evasion")

	for id in 2:
		start(id)
		var count := 3 + id
		check(combat.goal() == count and combat.progress() == 0 and field.total() == count, "Fresh objectives")
		if id == 1:
			check(gun.mode == gun.Weapon.MAVERICK, "Ground mission arms Mavericks")
			for tank in field.targets:
				var p := tank.position
				var floor_y: float = game.bay.height_at(p.x, p.z)
				check(tank.kind == Field.TANK and floor_y > 0 and absf(p.y + tank.get_aabb().position.y - floor_y) < .1, "Tracks meet dry ground")
				check(World.trace(game, game.plane.position, tank.transform * tank.lock_center).is_empty(), "Open approach to armor")
		for i in count:
			var lock = gun.sight.targets
			check(lock.shoot and lock.locked == i, "Target %d in launch envelope" % i)
			gun.trigger(true)
			gun.trigger(false)
			tick(4)
			check(combat.progress() == i + 1 and field.targets[i].fire.visible, "One kill per launch")
		field.show_time(0)
		check(field.score(0) == 0 and combat.progress() == count, "Scrubbing never rolls back live progress")

	game.start(game.RANGE, game.FLYING)
	check(field.total() == 22 and field.score(100) == 0 and field.targets[0].visible
		and field.trace(Field.START, Field.START + Vector3.FORWARD * 1500, 0).get("target_id") == 0, "Normal range restored")
	print("Mission combat: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
