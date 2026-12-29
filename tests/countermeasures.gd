extends "res://tests/bandit_flight.gd"
## Flares against heat seekers, chaff against radar, for both sides.
const Threats := preload("res://flight/dogfight/threats.gd")
const Decoys := preload("res://flight/dogfight/decoys.gd")
const Missiles := preload("res://flight/gunnery/missiles.gd")
const Field := preload("res://flight/gunnery/range.gd")
const TRIES := 60


func _initialize() -> void:
	_salvos()
	_seekers()
	_players_missile()
	await process_frame # A launch makes a noise, and that needs the scene.
	_pairs()
	print("Countermeasures: ", "FAILED" if failed else "OK")
	quit(int(failed))


func _salvos() -> void:
	var decoys := Decoys.new()
	var frame := Transform3D(Basis.IDENTITY, Vector3(0, 1000, 0))
	var salvo = decoys.release(Decoys.FLARE, 5, frame, Vector3(0, 0, -200))
	check(salvo.centre(5).distance_to(frame.origin) < 8, "Leaves from the jet")
	var later: Vector3 = salvo.centre(7)
	check(later.z < -60 and later.z > -300 and later.y < 1000, "Slows down and falls behind", later)
	check(salvo.centre(7) == later, "The same at any replay of that moment")
	check(salvo.burning(8) and not salvo.burning(4.9) and not salvo.burning(12), "Burns for a few seconds")
	decoys.free()


# Share of missiles that hit a turning player who releases two salvos.
func hit_rate(heat: bool, kind: int, throttle := .5, beam := true, skill := 1) -> float:
	var hits := [0]
	for i in TRIES:
		var arena := arena_at(Vector3(0, 2500, 0))
		arena.velocity = Vector3(200, 0, 0) if beam else Vector3(0, 0, -200)
		arena.attitude = Basis.looking_at(arena.velocity)
		var threats := Threats.new()
		threats.rng.seed = i * 7919
		var decoys := Decoys.new()
		var bandit := enlist(skill, Vector3(0, 2500, -2500), PI)
		threats.fire(bandit, heat, arena)
		var salvos := 0
		for tick in roundi(18 / DT):
			var shot = threats.shots[0]
			if shot.resolved:
				break
			if kind >= 0 and salvos < 2 and shot.place.distance_to(arena.position) < 1400 - 500 * salvos:
				var salvo = decoys.release(kind, arena.now, Transform3D(arena.attitude, arena.position), arena.velocity)
				threats.tempt(salvo, arena, throttle)
				salvos += 1
			lead(arena, 0)
			arena.now -= DT
			threats.step(DT, func(_amount, _now): hits[0] += 1)
			arena.now += DT
		for item in threats.shots:
			item.model.free()
		threats.sound.free()
		threats.free()
		decoys.free()
		drop(bandit)
	return hits[0] / float(TRIES)


func _seekers() -> void:
	var bare := hit_rate(true, -1)
	var flares := hit_rate(true, Decoys.FLARE)
	var chaff := hit_rate(false, Decoys.CHAFF)
	print("Hit rate bare %.2f, flares on heat %.2f, chaff on radar %.2f" % [bare, flares, chaff])
	check(bare == 1, "Nothing else saves a jet flying straight", bare)
	check(flares < .5 and flares > .05, "Flares work, not always", flares)
	check(chaff < .5 and chaff > .05, "So does chaff on the beam", chaff)
	check(hit_rate(true, Decoys.CHAFF) > .8, "Chaff does not fool a heat seeker")
	check(hit_rate(false, Decoys.FLARE) > .8, "Nor flares a radar")
	check(hit_rate(true, Decoys.FLARE, 0) < hit_rate(true, Decoys.FLARE, 1), "A cool engine helps flares")
	check(chaff < hit_rate(false, Decoys.CHAFF, .5, false), "Chaff needs the beam")
	check(hit_rate(true, Decoys.FLARE, .5, true, 0) < hit_rate(true, Decoys.FLARE, .5, true, 2), "Better squadrons carry better seekers")


func _players_missile() -> void:
	var missiles := Missiles.new()
	var field := Field.new()
	var bandit := enlist(1, Vector3(0, 2000, -4000), PI)
	field.targets.append(bandit)
	var gun := preload("res://flight/gunnery/rounds.gd").new()
	var arena := arena_at(Vector3(0, 2000, 0))
	missiles.shots.clear()
	var shot := Missiles.Shot.new()
	shot.target = bandit
	shot.start = 0
	shot.origin = Vector3(0, 2000, 0)
	shot.bend = Vector3(0, 2000, -400)
	shot.end = 2.4
	missiles.shots.append(shot)
	var before := shot.point(1)
	shot.lure(1.2, Vector3(300, 1900, -3900))
	check(shot.point(1) == before, "The replay keeps the flight before the decoy")
	check(shot.point(2.4).distance_to(Vector3(300, 1900, -3900)) < 1, "The missile follows the decoy")
	gun.elapsed = 2.5
	missiles.advance(gun, field)
	check(shot.resolved and bandit.destroyed == INF, "The bandit survives")
	arena.now = 0
	field.targets.clear()
	field.free()
	shot.model.free()
	missiles.sound.free()
	missiles.free()
	drop(bandit)


# Two missiles at the same jet.
func _pairs() -> void:
	var field := Field.new()
	var bandit := enlist(1, Vector3(0, 2000, -4000), PI)
	field.targets.append(bandit)
	var gun := preload("res://flight/gunnery/rounds.gd").new()
	# Another one may follow while the first is still on its way.
	var rack := Missiles.new()
	root.add_child(rack)
	var store := Missiles.Profile.new("AIM120", "AIM-120", 9, .18, [Field.DRONE])
	for i in 2:
		check(rack.launch(bandit, 2.5 + i * .2, Transform3D(Basis.IDENTITY, Vector3(0, 2000, 0)), store), "Missile %d leaves" % i)
	check(rack.inbound(bandit) == rack.shots[0], "The pilot turns against the first")
	rack.shots[0].lure(3, Vector3(300, 1900, -3900))
	check(rack.inbound(bandit) == rack.shots[1], "and then against the second")
	gun.elapsed = rack.shots[1].end + .01
	rack.advance(gun, field)
	check(bandit.destroyed < INF and rack.shots.all(func(s): return s.resolved), "A decoy saves from one, not from both")
	# The jets that the computer flies share their targets out.
	var other := enlist(1, Vector3(0, 2000, -4000), PI)
	rack.allied = true
	check(rack.launch(other, 5, Transform3D.IDENTITY, store) and not rack.launch(other, 5.2, Transform3D.IDENTITY, store),
		"One of them is enough")
	rack.free()
	field.targets.clear()
	field.free()
	for jet in [bandit, other]:
		drop(jet)
