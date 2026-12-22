extends "res://tests/lighting.gd"

const Rounds := preload("res://flight/gunnery/rounds.gd")
const Aircraft := preload("res://flight/airframe/aircraft.gd")
var wall := -INF
var damage := 0

func trace(a: Vector3, b: Vector3, _start: float, _end: float) -> Dictionary:
	if a.z < wall or b.z > wall:
		return {}
	var fraction := inverse_lerp(a.z, b.z, wall)
	return {"position":a.lerp(b, fraction), "fraction":fraction, "normal":Vector3.BACK,
		"target_id":0, "surface":"metal"}

func strike(id: int, _time: float) -> bool:
	check(id == 0, "Strike the traced target")
	damage += 1
	return damage == 1

func test() -> void:
	root.add_child(screen)
	var gun := Rounds.new()
	var pose := Transform3D.IDENTITY
	for model in Aircraft.PATHS:
		if model == "Mirage":
			continue # Unarmed; checked separately after a live burst.
		gun.reset(model)
		check(gun.ammo > 0 and gun.muzzle.z < 0 and gun.rate > 0, "Gun profile: " + model)
		check(gun.ammo == 10 * Rounds.PROFILES[model][2], "Ten belts per sortie: " + model)
		var count := gun.ammo
		for i in 60:
			gun.step(1.0/60, pose, Vector3.ZERO, true, trace, strike)
		check(count - gun.ammo == gun.rate, "One second cadence: " + model)
		check(gun.latest().velocity != gun.at_index(0).velocity, "Spread varies per round")
	gun.reset("Warthog")
	var speed := Vector3(5, 0, -180)
	gun.step(.016, pose, speed, true, trace, strike)
	var round_one := gun.latest()
	check(round_one.origin.is_equal_approx(gun.muzzle - speed*.016), "Fire from the moving barrel")
	check((round_one.velocity-speed).length() > 700 and absf(round_one.velocity.x-5) < 3, "Velocity and bounded spread")
	check(round_one.point(1).y < round_one.origin.y-2 and round_one.point(1).z > round_one.origin.z+round_one.velocity.z, "Drop and drag")
	wall = -30
	gun.step(.05, pose, speed, false, trace, strike)
	check(gun.hits.size() == 1 and damage == 1 and gun.hits[0].surface == "explosion", "Thin wall stops a round between ticks")
	check(absf(round_one.point(round_one.stop).z-wall)<.01, "Clip tracer at contact")
	check(gun.hits[0].time < gun.elapsed and gun.hits[0].time > .016, "Sub-tick collision time")
	gun.ammo = 2
	for i in 30:
		gun.step(.016, pose, speed, true, trace, strike)
	check(gun.ammo == 0 and damage == 3 and gun.hits[1].surface == "metal", "No repeating damage after empty")
	gun.reset("Flagon")
	check(gun.hits.is_empty() and not gun.latest(), "Reset history on swap")
	wall = -INF
	var intervals := []
	var record := func(_a, _b, start, end):
		intervals.append(Vector2(start, end))
		return {}
	gun.step(.1, pose, speed, true, record, strike)
	check(intervals.has(Vector2(0, .1)) and intervals.has(Vector2(1.0/gun.rate, .1)),
		"Each sweep starts at its own emission time within the tick")
	check(gun.at_index(0).origin.x * gun.at_index(1).origin.x < 0, "Alternate between fitted pods")
	gun.reset("Mirage")
	gun.step(.1, pose, speed, true, trace, strike)
	check(gun.ammo == 0 and gun.rate == 0 and gun.count == 0 and not gun.latest(),
		"Mirage has no cannon and inherits no rounds")
	check(is_equal_approx(gun.elapsed, .1), "Unarmed sorties still advance the replay clock")
	gun.reset("Warthog")
	var capacity := gun.ammo
	for i in ceili(60.0 * capacity / gun.rate) + 60:
		gun.step(1.0/60, pose, Vector3.ZERO, true, trace, strike)
	check(gun.ammo == 0 and gun.first > 0 and gun.count == capacity, "Reuse pool while preserving the replay window")
	if DisplayServer.get_name() != "headless":
		await empty_sight()
		await single_lock()
	print("Cannon rounds: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)

func empty_sight() -> void:
	# Check the actual drawing: the ammo readout and reticle share a Control.
	screen.size = Vector2i(320,180)
	screen.transparent_bg = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var sight := preload("res://flight/gunnery/sight.gd").new()
	sight.aim = Vector2(220,100)
	sight.bore = sight.aim
	screen.add_child(sight)
	for available in [true, false]:
		sight.available = available
		sight.ammo = 0
		sight.queue_redraw()
		await RenderingServer.frame_post_draw
		var center := screen.get_texture().get_image().get_pixel(220,100)
		check((center.g > .8 and center.a > .8) == available, "Empty guns retain the green sight; missing pods do not")

func single_lock() -> void:
	# Render two separated contacts without scenery behind the HUD.
	screen.size = Vector2i(800, 450)
	var camera := Camera3D.new()
	screen.add_child(camera)
	var field := preload("res://flight/gunnery/range.gd").new()
	root.add_child(field)
	for x in [-500, 500]:
		var target := field.Target.new()
		target.mesh = BoxMesh.new()
		target.layers = 0 # Eligible for a lock, but not drawn behind the HUD.
		target.position = Vector3(x, -200, -1000 if x < 0 else -1100)
		field.add_child(target)
		target.add_child(target.fire)
		target.fire.add_child(target.glow)
		field.targets.append(target)
	var sight := preload("res://flight/gunnery/sight.gd").new()
	screen.add_child(sight)
	for id in 2:
		sight.targets.update(field, camera, Vector3.ZERO, 0, screen.size, .85)
		sight.queue_redraw()
		await RenderingServer.frame_post_draw
		var image := screen.get_texture().get_image()
		check(sight.targets.contacts.size() == 2, "Both targets are eligible")
		for contact in sight.targets.contacts:
			var center := Vector2i(contact.box.get_center())
			var visible := false
			for y in range(center.y + 11, center.y + 17):
				var pixel := image.get_pixel(center.x, y)
				visible = visible or (pixel.g > .5 and pixel.a > .3)
			check(visible == (contact.id == id), "Only the locked target has a full-size box")
		sight.targets.cycle()
