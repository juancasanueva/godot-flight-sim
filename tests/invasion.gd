extends SceneTree

const Field := preload("res://flight/gunnery/range.gd")
var failed := false
var game


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	run.call_deferred()


func check_course(target: Field.Target) -> void:
	var opening := target.position
	var moved := target.pose(15)
	check(opening.distance_to(moved.origin) > 60, "Contact advances")
	check(moved.origin.distance_to(Vector3(4500, 0, 5000)) < opening.distance_to(Vector3(4500, 0, 5000)),
		"Advance toward San Francisco")
	for t in range(0, 721, 2):
		var p := target.pose(t).origin
		var floor_y: float = game.bay.height_at(p.x, p.z)
		if target.kind == Field.TANK:
			if floor_y <= 0 or absf(p.y + target.mesh.get_aabb().position.y - floor_y) > .1:
				check(false, "Tank tracks must stay on dry terrain: %s to %s" % [opening, p])
				break
			if game.obstacles.contact(p + Vector3.UP * 4, game.bridge):
				check(false, "Tank route obstructed: %s to %s" % [opening, p])
				break
		elif target.kind == Field.SHIP:
			if floor_y > 0 or p.y != 0:
				check(false, "Ship leaves navigable water: %s to %s" % [opening, p])
				break
		else:
			check(p.y > floor_y + 500 and p.distance_to(Vector3(4500, 0, 5000)) < 15000,
				"Fighters remain airborne and in theater")
			check(p.y < 1350, "Fighters stay below the low cloud deck")
	check(moved.is_equal_approx(target.pose(15)), "Seek restores the same formation")


func run() -> void:
	var script = load("res://flight/missions/invasion.gd")
	if not script or not script.can_instantiate():
		quit(1)
		return
	var invasion = script.new()
	root.size = Vector2i(1600, 900)
	game = load("res://flight.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	game.set_physics_process(false)
	game.start(game.RANGE, game.FLYING)
	invasion.begin(game)
	game.place_jet()
	game.move_camera(0)
	var gun = game.cannon
	gun.present(game, true)
	var field: Field = gun.training
	check(game.plane.position == invasion.START and gun.mode == gun.Weapon.LONG and gun.sight.targets.shoot,
		"Launch airborne within missile range of the first squadron")
	check(field.total() == 48 and field.total() == invasion.TOTAL and invasion.progress() == 0,
		"Fresh invasion, no range targets")
	var counts := {Field.DRONE: 0, Field.SHIP: 0, Field.TANK: 0}
	var index := 0
	for group in invasion.groups():
		var center := Vector2.ZERO
		for i in group.count:
			var target := field.targets[index]
			check(group.kind == target.kind and target.hull != null, "Planned target deployed with collision")
			counts[target.kind] += 1
			center += Vector2(target.position.x, target.position.z)
			check_course(target)
			if target.kind == Field.DRONE:
				check(target.get_meta("contact_name", "") == "Su-35" and target.mesh == field.targets[0].mesh,
					"Fighters share the Su-35 airframe")
			if i == 0:
				var frame := target.pose(15)
				var point := frame * target.lock_center
				var ray := Vector3.UP * 45
				check(field.trace(point - ray, point + ray, 15).get("target_id") == index, "Moving contact can be hit")
			index += 1
		check((center / group.count).is_equal_approx(group.center), "Plan reports the actual starting center")
	check(counts == {Field.DRONE: 16, Field.SHIP: 8, Field.TANK: 24}, "Combined air, sea and ground forces")
	var lead := field.targets[gun.sight.targets.locked]
	check(invasion.marker() == lead.position, "Nearest compatible fighter marked")
	var predicted := lead.pose(8)
	gun.trigger(true)
	gun.trigger(false)
	gun.advance(4, game.jet.transform, Vector3.FORWARD * game.plane.speed)
	check(invasion.progress() == 1 and lead.destroyed < INF and lead.pose(8).origin.y < predicted.origin.y,
		"A missile kill replaces the predicted patrol with a falling wreck")
	gun.mode = gun.Weapon.MAVERICK
	var closest := INF
	for i in field.total():
		var target := field.targets[i]
		if target.kind == Field.DRONE:
			continue
		closest = minf(closest, game.plane.position.distance_to(target.pose(4).origin))
	check(is_equal_approx(game.plane.position.distance_to(invasion.marker()), closest), "Maverick guides to nearest surface contact")
	for i in field.total():
		if field.targets[i].kind != Field.DRONE:
			for hit in field.targets[i].armor:
				field.strike(i, 4)
	check(invasion.progress() == 33 and invasion.marker() != Vector3.ZERO, "Fall back to remaining fighters")
	for i in field.total():
		for hit in field.targets[i].armor:
			field.strike(i, 4)
	field.show_time(0)
	check(field.score(0) == 0 and invasion.progress() == 48 and invasion.marker() == Vector3.ZERO,
		"All contacts destroyed; replay does not reset progress")
	game.start(game.RANGE, game.FLYING)
	check(field.total() == 22 and field.score(100) == 0 and field.targets[0].kind == Field.BOARD,
		"Range roster restored")
	print("Invasion: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
