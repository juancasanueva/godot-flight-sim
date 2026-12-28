extends SceneTree
## Enemy pilots on their own: hunting, breaking, evading and staying alive.
const Bandit := preload("res://flight/dogfight/bandit.gd")
const Arena := preload("res://flight/dogfight/arena.gd")
const Pilots := preload("res://flight/dogfight/pilots.gd")
const DT := 1.0 / 60
const CLOUDS := 1350.0 # The bottom of the low deck in sky/clouds.gdshaderinc.

var failed := false
var forces := false # Bandits with the limits of their own type.


func check(ok: bool, message: String, detail = "") -> void:
	if not ok:
		push_error("%s %s" % [message, detail])
		failed = true


func _initialize() -> void:
	for realistic in [false, true]:
		forces = realistic
		_hunt()
		_break()
		_evade()
		_ground()
		_clouds()
		_recording()
		_friends()
	_energy()
	print("Bandit flight: ", "FAILED" if failed else "OK")
	quit(int(failed))


func enlist(skill: int, at: Vector3, heading := 0.0, seed := 3) -> Bandit:
	var bandit := Bandit.new()
	bandit.enlist(Pilots.LEVELS[skill], Transform3D(Basis(Vector3.UP, heading), at), seed)
	if forces:
		bandit.envelope = Bandit.Envelope.of(bandit.level.airframe)
	bandit._choose(Bandit.HUNT)
	return bandit


func drop(bandit: Bandit) -> void:
	bandit.glow.free()
	bandit.fire.free()
	bandit.free()


# The player holds a level turn; 0 flies straight.
func lead(arena: Arena, turn: float) -> void:
	arena.velocity = arena.velocity.rotated(Vector3.UP, turn * DT)
	arena.attitude = Basis.looking_at(arena.velocity)
	arena.position += arena.velocity * DT
	arena.now += DT


func arena_at(position: Vector3) -> Arena:
	var arena := Arena.new()
	arena.position = position
	return arena


func _hunt() -> void:
	var on_target := []
	for skill in 3:
		var time := 0.0
		for turn in [0.0, .18, -.3]:
			var arena := arena_at(Vector3(0, 800, 0))
			var bandit := enlist(skill, Vector3(1500, 1000, -7000), PI)
			var first := INF
			for i in 60 * 90:
				bandit.fly(arena, DT)
				lead(arena, turn)
				var offset := arena.position - bandit.frame.origin
				if offset.length() < 1400 and bandit.nose().angle_to(bandit.aim(arena)) < .06:
					time += DT
					first = minf(first, arena.now)
				var most := minf(.52, 84 / bandit.speed)
				if forces:
					most = minf(.6, bandit.envelope.load_at(bandit.speed, bandit.frame.origin.y) * 9.81 / bandit.speed)
				check(bandit.turn_rate <= most + .03, "Turns like the player at most", bandit.turn_rate)
				if failed:
					return
			if turn == 0:
				check(first < 60, "Gets a straight flyer in the sights", [skill, first])
			drop(bandit)
		on_target.append(time)
	print("Seconds with a shot, rookie to ace: ", on_target)
	check(on_target[2] > on_target[1] and on_target[1] > on_target[0], "Better pilots get more shots", on_target)


func _break() -> void:
	for skill in 3:
		var arena := arena_at(Vector3(0, 800, 900))
		var bandit := enlist(skill, Vector3(0, 800, 0))
		var swing := 0.0
		for i in 60 * 7:
			bandit.fly(arena, DT)
			# Stay on the tail with the nose on the bandit.
			var to: Vector3 = bandit.frame.origin - arena.position
			arena.velocity = to.normalized() * 210
			arena.attitude = Basis.looking_at(arena.velocity)
			arena.position = bandit.frame.origin - to.normalized() * 900
			arena.now += DT
			swing = maxf(swing, bandit.nose().angle_to(Vector3.FORWARD))
		check(bandit.mode == Bandit.BREAK, "Breaks with the player on the tail", bandit.mode)
		check(swing > [.8, 1.1, 1.3][skill], "Breaks hard", [skill, swing])
		drop(bandit)


func _evade() -> void:
	var delays := []
	for skill in 3:
		var arena := arena_at(Vector3(0, 800, 5000))
		var bandit := enlist(skill, Vector3(0, 800, 0))
		var beam := INF
		for i in 60 * 9:
			var threat := bandit.frame.origin + Vector3(0, 0, 2500)
			bandit.fly(arena, DT, threat)
			arena.now += DT
			if absf(bandit.nose().dot(Vector3.BACK)) < .35:
				beam = minf(beam, arena.now)
		check(bandit.mode == Bandit.EVADE, "Defends against a missile")
		delays.append(beam)
		bandit.fly(arena, DT)
		check(bandit.mode != Bandit.EVADE, "Returns to the fight afterwards")
		drop(bandit)
	print("Seconds to turn square to a missile: ", delays)
	check(delays[2] < delays[1] and delays[1] < delays[0] and delays[0] < 9, "Better pilots react sooner", delays)


func _ground() -> void:
	# Ridges of up to 900 m, a 300 m tower and a player hugging the ground.
	var arena := arena_at(Vector3(0, 1000, 0))
	arena.bounds = Rect2(-9000, -9000, 18000, 18000)
	arena.ground = func(x: float, z: float): return 450.0 + 450 * sin(x / 900) * cos(z / 1100)
	arena.blocked = func(p: Vector3): return Vector2(p.x, p.z).distance_to(Vector2(2000, 2000)) < 60 and p.y < 1200
	for skill in 3:
		for seed in [1, 2, 5]:
			arena.now = 0
			arena.position = Vector3(0, 1000, 0)
			var bandit := enlist(skill, Vector3(0, 1500, -4000), PI, seed)
			var low := INF
			for i in 60 * 120:
				bandit.fly(arena, DT)
				lead(arena, .12)
				arena.position.y = arena.height_at(arena.position) + 40
				var p: Vector3 = bandit.frame.origin
				low = minf(low, p.y - arena.height_at(p))
				check(not arena.solid(p), "Flew through the tower", p)
				check(arena.bounds.has_point(Vector2(p.x, p.z)), "Left the map", p)
				if failed:
					return
			check(low > 15, "Keeps off the ridges", [skill, seed, low])
			drop(bandit)


# The low cloud deck starts at CLOUDS. Bandits stay in sight below it, wherever the player goes.
func _clouds() -> void:
	for skill in 3:
		for climb in [40.0, 120.0, 219.0]:
			for seed in [2, 3]:
				# A steep zoom from low down, with a bandit in trail, then circles far above.
				var arena := arena_at(Vector3(0, 500, 0))
				arena.velocity = Vector3(0, climb, -140)
				var bandit := enlist(skill, Vector3(200, 350, 500), 0, seed)
				var top := 0.0
				var low := INF
				for i in 60 * 90:
					# Missiles now and then, so that every mode is flown.
					var threat := bandit.frame.origin + Vector3(1800, 400, 900) if fmod(arena.now, 20) > 16 else Vector3.INF
					bandit.fly(arena, DT, threat)
					lead(arena, .1)
					if arena.position.y > 4500:
						arena.velocity = Vector3(170, 0, 170)
					top = maxf(top, bandit.frame.origin.y)
					low = minf(low, bandit.frame.origin.y)
				check(top < CLOUDS, "Stays out of the clouds", [skill, climb, seed, top])
				check(low > 60, "and off the ground", [skill, climb, seed, low])
				drop(bandit)


func _recording() -> void:
	var arena := arena_at(Vector3(0, 800, 0))
	var bandit := enlist(Pilots.VETERAN, Vector3(0, 800, -5000), PI)
	var seen := {}
	for i in 60 * 30:
		bandit.fly(arena, DT)
		lead(arena, .1)
		if i % 100 == 0:
			seen[arena.now] = bandit.frame
	for t in seen:
		check(bandit.pose(t).is_equal_approx(seen[t]), "Replay shows the flown path", t)
	bandit.destroyed = arena.now
	bandit.fall(arena)
	var last := bandit.pose(bandit.destroyed).origin.y
	for i in 20:
		var y := bandit.pose(lerpf(bandit.destroyed, bandit.impact, (i + 1) / 20.0)).origin.y
		check(y < last + 60, "Wrecks come down", [last, y])
		last = y
	check(absf(last) < 25 and bandit.impact < bandit.destroyed + 40, "and reach the surface", [last, bandit.impact])
	drop(bandit)


func _friends() -> void:
	var arena := arena_at(Vector3(0, 800, 0))
	for i in 4:
		arena.flight.append(enlist(Pilots.ACE, Vector3(200 * i, 800, -6000), PI, i + 1))
	var close := INF
	for i in 60 * 60:
		for bandit in arena.flight:
			bandit.fly(arena, DT)
		lead(arena, .2)
		for a in 4:
			for b in a:
				close = minf(close, arena.flight[a].frame.origin.distance_to(arena.flight[b].frame.origin))
	check(close > 18, "Friends keep apart", close)
	for bandit in arena.flight:
		drop(bandit)


# With the limits of its type a bandit pays for its turns, and gets back what its engine gives.
func _energy() -> void:
	forces = true
	for skill in 3:
		var bandit := enlist(skill, Vector3(0, 1000, 0))
		var jet: Bandit.Envelope = bandit.envelope
		bandit.speed = 240
		bandit.turn_rate = 0
		for i in 60:
			bandit._power(400, DT)
		var straight := bandit.speed - 240
		check(straight > 3 and straight < 30, "Gains speed as its engine allows", [skill, straight])
		bandit.speed = 240
		for i in 60:
			bandit.turn_rate = jet.load_at(bandit.speed, 1000) * 9.81 / bandit.speed
			bandit._power(400, DT)
		check(bandit.speed - 240 < straight - 5, "and pays for a hard turn", [skill, bandit.speed - 240, straight])
		for i in 60 * 60:
			bandit._power(0, DT)
		check(bandit.speed > 1.25 * jet.stall(1000) and bandit.speed < 1.35 * jet.stall(1000), "but never stalls", bandit.speed)
		drop(bandit)
