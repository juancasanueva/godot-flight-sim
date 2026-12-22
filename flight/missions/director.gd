extends Node3D
## Mission state advances only on live physics ticks, never while seeking replay.
const Board := preload("res://flight/missions/board.gd")
const Course := preload("res://flight/missions/course.gd")
const Combat := preload("res://flight/missions/combat.gd")
const Duel := preload("res://flight/dogfight/duel.gd")
const Invasion := preload("res://flight/missions/invasion.gd")
const Field := preload("res://flight/gunnery/range.gd")
const RECORDS := ["breakaway", "iron-valley", "guardian", "ravine", "total-war", "dogfight"]
const LINGER := 2.0 # Seconds with every wreck at rest before the debrief.
const WATCH := 20.0 # A wreck that takes longer to come down does not hold it up.
var board := Board.new()
var course := Course.new()
var combat := Combat.new()
var invasion := Invasion.new()
var duel := Duel.new()
var route := PackedVector2Array()
var leg := 0
var id := -1
var selected := 0
var finished := false
var won := INF # The last kill, on the sortie clock. The debrief follows once the wreck is down.
var bests := [0, 0, 0, 0, 0, 0]
var folder := "user://bay-medals"
var game: Node


func _ready() -> void:
	game = get_parent()
	add_child(course)
	add_child(duel)
	add_child(board)
	board.hints = game.settings.hints
	if game.regional_city:
		board.choices = [Board.DUEL]
		selected = Board.DUEL
	board.launch.connect(_briefed)
	board.planner.confirmed.connect(_fly_plan)
	board.planner.cancelled.connect(board.show_board.bind(Board.WAR, bests))
	board.leave.connect(_leave)
	load_medals()


# Each earned tier is a permanent marker. A new award never modifies older ones.
func _path(index: int, tier: int) -> String:
	return folder.path_join("%s-%d.medal" % [RECORDS[index], tier])


func load_medals() -> void:
	for i in RECORDS.size():
		for tier in [3, 2, 1]:
			var path := _path(i, tier)
			if FileAccess.file_exists(path) and FileAccess.get_file_as_string(path) == RECORDS[i]:
				bests[i] = tier
				break


func _award(tier: int) -> bool:
	if tier <= bests[id]:
		return true
	if DirAccess.make_dir_recursive_absolute(folder) != OK:
		return false
	var record := FileAccess.open(_path(id, tier), FileAccess.WRITE)
	if not record or not record.store_string(RECORDS[id]):
		return false
	record.close()
	bests[id] = tier
	return true


func open() -> void:
	game.prepare_overlay()
	game.hud.hide()
	board.show_board(selected, bests)


func _leave() -> void:
	board.close()
	if finished:
		game.start(0)
	else:
		game.move_camera(0)


func _briefed(index: int) -> void:
	if index == Board.WAR:
		board.planner.plan(Invasion.START, Invasion.groups(), route)
	else:
		launch(index)


func _fly_plan(points: PackedVector2Array) -> void:
	route = points
	launch(Board.WAR)


func launch(index: int) -> void:
	game.show_hud = true
	var use_range := index < Course.ESCORT or index == Board.WAR
	game.start(game.RANGE if use_range else game.CUSTOM, game.FLYING, index)


func reset() -> void:
	board.close()
	course.clear()
	duel.clear()
	finished = false
	won = INF
	id = -1


func begin(index: int) -> void:
	id = index
	selected = id
	if id == Board.WAR:
		leg = 0
		invasion.begin(game)
	elif id == Board.DUEL:
		duel.begin(game, board.skill)
	elif id < Course.ESCORT:
		combat.begin(game, id)
	else:
		course.begin(game, id)


## A mission can end the jet without touching the ground.
func exploded() -> bool:
	return id == Board.DUEL and duel.exploded()


func _grade(seconds: float, count: int) -> int:
	if id == Board.DUEL:
		return duel.skill + 1 # Better pilots are worth more than a quick win.
	# Escort rewards time on station; the other missions reward a quick finish.
	for tier in [3, 2]:
		var cutoff: int = Board.GOLD[id] if tier == 3 else Board.SILVER[id]
		if (count >= cutoff if id == Course.ESCORT else seconds <= cutoff + .000001):
			return tier
	return 1


func progress() -> int:
	if id == Board.WAR:
		return invasion.progress()
	if id == Board.DUEL:
		return duel.progress()
	return combat.progress() if id < Course.ESCORT else course.progress()


func _finish(reason: String) -> void:
	finished = true
	var seconds: float = minf(won, game.cannon.rounds.elapsed)
	if won < INF:
		reason = "" # Nothing that happens to the jet afterwards takes the win away.
	var count := progress()
	var tier := _grade(seconds, count) if reason.is_empty() else 0
	var saved := _award(tier)
	game.prepare_overlay()
	game.hud.hide()
	board.debrief(id, count, seconds, tier, reason, bests, saved)


# Wrecks fall, sink or burn on the spot; all of them have come to rest.
func _settled(now: float) -> bool:
	if now - won < LINGER or now - won > WATCH:
		return now - won > WATCH
	return game.cannon.training.targets.all(func(target):
		return target.pose(now).origin.is_equal_approx(target.pose(now - LINGER).origin))


func advance(dt: float) -> void:
	if id < 0 or finished:
		return
	if game.state == game.CRASH:
		return # Let the impact play before presenting the debrief.
	if game.state == game.LIMIT:
		_finish("Left the flight area")
		return
	if won < INF:
		if _settled(game.cannon.rounds.elapsed):
			_finish("")
		return
	var complete: bool
	if id == Board.WAR:
		var p: Vector3 = game.plane.position
		if leg < route.size() and Vector2(p.x, p.z).distance_to(route[leg]) <= 450:
			leg += 1
		complete = invasion.progress() == Invasion.TOTAL
	elif id == Board.DUEL:
		complete = duel.progress() == Duel.COUNT
	elif id >= Course.ESCORT:
		course.advance(game, dt)
		if course.failure():
			_finish(course.failure())
			return
		complete = course.complete()
	else:
		complete = combat.progress() == combat.goal()
	var seconds: float = game.cannon.rounds.elapsed
	if complete and seconds <= Board.LIMITS[id] + .000001:
		if id in [Course.ESCORT, Course.RAVINE]:
			_finish("")
			return
		won = seconds
		_award(_grade(seconds, progress()))
		game.cinema.notice("Mission complete")
	elif seconds >= Board.LIMITS[id]:
		_finish("Time expired")


func _guidance() -> Vector3:
	board.waypoint = ""
	if won < INF and id != Board.WAR:
		return Vector3.INF
	if id == Board.DUEL:
		return duel.marker()
	if id != Board.WAR:
		return combat.marker() if id < Course.ESCORT else course.marker()
	var counts := [0, 0, 0, 0]
	for contact in game.cannon.training.targets:
		if contact.destroyed == INF:
			counts[contact.kind] += 1
	board.remaining = "AIR %02d     LAND %02d     SEA %02d" % [counts[Field.DRONE], counts[Field.TANK], counts[Field.SHIP]]
	if won < INF:
		return Vector3.INF
	if leg >= route.size():
		if game.cannon.sight.visible and game.cannon.sight.targets.locked >= 0:
			return Vector3.INF
		return invasion.marker()
	# A chart fix is horizontal: never direct the pilot down into a hill.
	var point := route[leg]
	var height := maxf(game.plane.position.y, game.bay.height_at(point.x, point.y) + 300)
	board.waypoint = "WP %02d/%02d" % [leg+1, route.size()]
	return Vector3(point.x, height, point.y)


func present() -> void:
	if id < 0 or finished:
		return
	var reel = game.cinema
	var now: float = game.cannon.rounds.elapsed
	if id in [Course.ESCORT, Course.RAVINE]:
		course.present(reel.gun_time if reel.replay else now)
	elif id == Board.DUEL:
		duel.present(game, reel.gun_time if reel.replay else now)
	if reel.photo or reel.replay:
		board.hide()
	elif game.state == game.CRASH and (game.ejection.over(now) if game.ejection.active else game.impact.age >= 1.3):
		_finish("Ejected safely" if game.ejection.active else "Aircraft lost")
	elif game.state == game.FLYING and game.show_hud and not reel.tracking \
			and not game.panel.switches.active and game.panel.closeness < .5:
		board.framed = not game.cannon.combat.visible
		board.live(id, progress(), minf(now, won), _guidance(), game.camera, game.plane.position)
	else:
		board.hide()
