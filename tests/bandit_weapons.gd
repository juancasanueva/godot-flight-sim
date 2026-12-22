extends "res://tests/bandit_flight.gd"
## Enemy cannon and missiles against a scripted player, and what hits do to the jet.
const Hull := preload("res://flight/dogfight/hull.gd")
const Threats := preload("res://flight/dogfight/threats.gd")


func _initialize() -> void:
	_guns()
	_missiles()
	_hull()
	print("Bandit weapons: ", "FAILED" if failed else "OK")
	quit(int(failed))


# Seconds of fire on the player from a good position behind them.
func gun_hits(skill: int, weave: float) -> int:
	var arena := arena_at(Vector3(0, 2000, 0))
	arena.velocity = Vector3(0, 0, -200)
	var bandit := enlist(skill, Vector3(30, 2030, 560))
	var hits := 0
	for i in roundi(20 / DT):
		var turn := weave * signf(sin(arena.now * 1.3))
		var before := Transform3D(arena.attitude, arena.position)
		lead(arena, turn)
		arena.now -= DT
		bandit.fly(arena, DT)
		var after := Transform3D(arena.attitude, arena.position)
		hits += bandit.shoot(arena, DT, before, after, func(_a, _b): return {})
		arena.now += DT
	drop(bandit)
	return hits


func _guns() -> void:
	var straight := []
	var weaving := []
	for skill in 3:
		straight.append(gun_hits(skill, 0))
		weaving.append(gun_hits(skill, .4))
	print("Gun hits in 20 s, straight %s, weaving %s" % [straight, weaving])
	check(straight[0] > 0 and straight[0] < straight[1] and straight[1] < straight[2], "Better pilots shoot better", straight)
	check(straight[2] >= 15, "An ace kills a jet that does not evade", straight)
	for skill in 3:
		check(weaving[skill] < straight[skill], "Weaving spoils the aim", [straight[skill], weaving[skill]])


# Fly one missile at a player who turns at the given rate once it is close.
func launch(distance: float, turn: float, react: float, heat := false, skill := 1) -> Dictionary:
	var arena := arena_at(Vector3(0, 2500, 0))
	arena.velocity = Vector3(200, 0, 0)
	arena.attitude = Basis.looking_at(arena.velocity)
	var threats := Threats.new()
	var bandit := enlist(skill, Vector3(0, 2500, -distance), PI)
	var damage := [0.0]
	threats.fire(bandit, heat, arena)
	for i in roundi(20 / DT):
		var left: float = threats.shots[0].place.distance_to(arena.position) / 500
		lead(arena, turn if left < react else 0.0)
		arena.now -= DT
		threats.step(DT, arena, func(amount, _now): damage[0] += amount)
		arena.now += DT
		if threats.shots[0].resolved:
			break
	var shot = threats.shots[0]
	var result := {"damage": damage[0], "time": shot.end - shot.start, "resolved": shot.resolved, "shot": shot}
	result.path = [shot.point(shot.start), shot.point(shot.start + 1), shot.point(shot.end)]
	for item in threats.shots:
		item.model.free()
	threats.sound.free() # Never entered the tree, so nothing owns it.
	threats.free()
	drop(bandit)
	return result


func _missiles() -> void:
	for distance in [1500, 3000, 5500]:
		var hit := launch(distance, 0, 0, distance < 2600)
		check(hit.damage >= 30 and hit.damage <= 62, "A jet flying straight is hit", [distance, hit.damage])
		check(hit.time > distance / 900.0 and hit.time < 14, "At a believable speed", hit.time)
		check(hit.path[0].distance_to(hit.path[1]) > 200, "The recorded path replays", hit.path)
	var spent := launch(6400, .42, 14)
	check(spent.resolved, "Every missile ends")
	check(spent.damage == 0, "A long hard turn exhausts a distant missile", spent)
	var late := 0
	for turn in [-.42, .42]:
		for react in [1.5, 2.5, 4.0]:
			late += int(launch(3000, turn, react).damage > 0)
	print("Turning without decoys: hit %d of 6" % late)
	check(late >= 3, "Turning alone is not enough at close range", late)


func _hull() -> void:
	var hull := Hull.new()
	check(hull.power() == 1 and hull.authority() == 1 and not hull.burning(0), "Healthy")
	hull.hit(20, 1)
	check(hull.power() == 1 and not hull.burning(1), "A scratch costs nothing")
	hull.hit(40, 2)
	check(hull.burning(2) and not hull.burning(1.9), "Heavy damage lights the engine")
	check(hull.power() < .9 and hull.authority() < 1, "And costs thrust and control", [hull.power(), hull.authority()])
	for i in 60:
		hull.advance(DT, .8, 2 + i * DT)
	check(hull.health < 39 and hull.health > 35, "The fire keeps eating the jet", hull.health)
	for i in 240:
		hull.advance(DT, .1, 3 + i * DT)
	check(not hull.burning(7), "Closing the throttle starves it")
	var left := hull.health
	hull.advance(1, 1, 8)
	check(hull.health == left, "It stays out", hull.health)
	hull.hit(5, 9)
	check(hull.burning(9), "Until the next hit")
	hull.hit(90, 10)
	check(hull.health == 0 and hull.lost == 10 and hull.power() == 0, "Lost")
	check(not hull.gone(16) and hull.gone(17.1), "With a few seconds to get out")
	check(hull.condition(0) == 100 and hull.condition(1.5) == 80 and hull.condition(9.5) < 40, "Replay sees each moment")
