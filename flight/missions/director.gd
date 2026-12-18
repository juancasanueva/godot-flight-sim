extends Node3D
## Mission state advances only on live physics ticks, never while seeking replay.
const Board := preload("res://flight/missions/board.gd")
const Course := preload("res://flight/missions/course.gd")
const Combat := preload("res://flight/missions/combat.gd")
const RECORDS := ["breakaway", "iron-valley", "guardian", "ravine"]
var board := Board.new()
var course := Course.new()
var combat := Combat.new()
var id := -1
var selected := 0
var finished := false
var bests := [0, 0, 0, 0]
var folder := "user://bay-medals"
var game: Node


func _ready() -> void:
	game = get_parent()
	add_child(course)
	add_child(board)
	board.hints = game.settings.hints
	board.launch.connect(launch)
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


func launch(index: int) -> void:
	game.show_hud = true
	game.start(game.RANGE if index < Course.ESCORT else game.CUSTOM, game.FLYING, index)


func reset() -> void:
	board.close()
	course.clear()
	finished = false
	id = -1


func begin(index: int) -> void:
	id = index
	selected = id
	if id < Course.ESCORT:
		combat.begin(game, id)
	else:
		course.begin(game, id)


func _grade(seconds: float, count: int) -> int:
	# Escort rewards time on station; the other missions reward a quick finish.
	for tier in [3, 2]:
		var cutoff: int = Board.GOLD[id] if tier == 3 else Board.SILVER[id]
		if (count >= cutoff if id == Course.ESCORT else seconds <= cutoff + .000001):
			return tier
	return 1


func progress() -> int:
	return combat.progress() if id < Course.ESCORT else course.progress()


func _finish(reason: String) -> void:
	finished = true
	var seconds: float = game.cannon.rounds.elapsed
	var count := progress()
	var tier := _grade(seconds, count) if reason.is_empty() else 0
	var saved := _award(tier)
	game.prepare_overlay()
	game.hud.hide()
	board.debrief(id, count, seconds, tier, reason, bests, saved)


func advance(dt: float) -> void:
	if id < 0 or finished:
		return
	if game.state == game.CRASH:
		return # Let the impact play before presenting the debrief.
	if game.state == game.LIMIT:
		_finish("Left the flight area")
		return
	if id >= Course.ESCORT:
		course.advance(game, dt)
		if course.failure():
			_finish(course.failure())
			return
	var seconds: float = game.cannon.rounds.elapsed
	var complete := combat.progress() == combat.goal() if id < Course.ESCORT else course.complete()
	if complete and seconds <= Board.LIMITS[id] + .000001:
		_finish("")
	elif seconds >= Board.LIMITS[id]:
		_finish("Time expired")


func present() -> void:
	if id < 0 or finished:
		return
	var reel = game.cinema
	var now: float = game.cannon.rounds.elapsed
	if id >= Course.ESCORT:
		course.present(reel.gun_time if reel.replay else now)
	if reel.photo or reel.replay:
		board.hide()
	elif game.state == game.CRASH and game.impact.age >= 1.3:
		_finish("Aircraft lost")
	elif game.state == game.FLYING and game.show_hud and not reel.tracking and not game.panel.switches.active:
		var point := combat.marker() if id < Course.ESCORT else course.marker()
		board.live(id, progress(), now, point, game.camera, game.plane.position)
	else:
		board.hide()
