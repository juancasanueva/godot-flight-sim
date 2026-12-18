extends RefCounted
## G in replay: attach to one recorded round, hold on its impact, then
## return to the director. Never simulate a second flight while scrubbing.
const Rounds := preload("res://flight/gunnery/rounds.gd")
enum { OFF, FOLLOW, IMPACT }
var mode := OFF
var subject: Rounds.Round
var prior_rate := 1.0

func clear() -> void:
	mode = OFF
	subject = null

func cycle(reel: RefCounted, gun: Rounds) -> void:
	if mode == IMPACT:
		clear()
		reel.rate = prior_rate
		reel.notice("Replay director")
		return
	if mode == OFF:
		prior_rate = reel.rate
		mode = FOLLOW
	else:
		mode = IMPACT
	var now: float = reel.gun_time
	var best := INF
	var start: float = reel.frames[reel.cursor].gun_time
	var pick: Rounds.Round
	for i in range(gun.first, gun.count):
		var shot := gun.at_index(i)
		if shot.stop < start or (mode == IMPACT and shot.hit.is_empty()):
			continue
		var distance := absf(now - (shot.time if mode == FOLLOW else shot.stop))
		if mode == IMPACT and shot.hit.surface == "explosion":
			distance -= 1.5
		if distance < best:
			pick = shot
			best = distance
	if not pick:
		reel.notice("No recorded hits" if mode == IMPACT else "No recorded rounds")
		clear()
		reel.rate = prior_rate
		return
	subject = pick
	reel.rate = .25
	reel.notice("Round camera   /   G   Impact" if mode == FOLLOW else "Impact camera   /   G   Director")
	if not reel.edit:
		reel.seek((pick.time if mode == FOLLOW else pick.stop-.22)-start)
		reel.paused = false

func frame(camera: Camera3D, t: float, bay: Node3D) -> bool:
	if not subject or mode == OFF:
		return false
	var focus: Vector3
	var forward := subject.velocity.normalized()
	var right := forward.cross(Vector3.UP).normalized()
	var back := clampf(t-subject.stop,0,1.3)
	if mode == FOLLOW and t >= subject.time and t <= subject.stop:
		focus = subject.point(t)
		camera.position = focus - forward*9 + right*4 + Vector3.UP*1.6
		camera.fov = 46.0
	elif not subject.hit.is_empty() and t >= subject.stop-.75 and t < subject.stop+2.7:
		focus = subject.hit.position
		var normal: Vector3 = subject.hit.normal
		var boom: bool = subject.hit.surface == "explosion"
		var dist := (81.0 if boom else 23.0) + back*7
		camera.position = focus + (normal*.68 - forward + right*.82 + Vector3.UP*.43).normalized()*dist
		focus.y += 3.5 if boom else 1.2
		camera.fov = 42.0
	else:
		return false
	camera.near = .14
	camera.position.y = maxf(camera.position.y, bay.height_at(camera.position.x,camera.position.z)+1.2)
	camera.look_at(focus, Vector3.UP)
	return true
