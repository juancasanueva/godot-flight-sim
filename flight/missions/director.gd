extends Node3D
## Mission state advances only on live physics ticks, never while seeking replay.
const Progress := preload("res://flight/progress.gd")
const Board := preload("res://flight/missions/board.gd")
const Course := preload("res://flight/missions/course.gd")
const Combat := preload("res://flight/missions/combat.gd")
const Duel := preload("res://flight/dogfight/duel.gd")
const Campaign := preload("res://flight/campaign/command.gd")
const Theatre := preload("res://flight/campaign/theatre.gd")
const ENDS := [KEY_R, KEY_0, KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9, KEY_O] # Keys that throw a sortie away; elsewhere only R asks.
const RECORDS := ["breakaway", "iron-valley", "guardian", "ravine", "total-war", "dogfight"]
const PILOTS := ["rookies", "veterans", "aces"]
const EJECTED := "Ejected safely"
const LOST := "Aircraft lost"
const MARGIN := 4500.0
const LINGER := 2.0 # Seconds with every wreck at rest before the debrief.
const WATCH := 20.0 # A wreck that takes longer to come down does not hold it up.
var board := Board.new()
var course := Course.new()
var combat := Combat.new()
var duel := Duel.new()
var question := preload("res://flight/missions/question.gd").new()
var notice := preload("res://flight/missions/notice.gd").new()
var campaign: Campaign # Only in a city that has a war, see campaign/theatre.gd.
var id := -1
var selected := 0
var finished := false
var won := INF # The last kill, on the sortie clock. The debrief follows once the wreck is down.
var bests := [0, 0, 0, 0, 0, 0]
var tops := [0, 0, 0, 0, 0, 0] # Most bandits shot down in one Dogfight, see Board.rank().
var previous := 0 # The one of them that this flight has to beat.
var folder := "user://bay-medals"
var _down := 0 # Bandits that count already.
var _kept := true # And are on the disk.
var game: Node
## The battle around the player's jet, with its damage, decoys and warnings; or null.
var fight: Duel:
	get: return duel if id == Board.DUEL else (campaign.sortie if id == Board.WAR else null)
## A sortie of the campaign is under way, also while its jet falls or its pilot hangs on the parachute.
var sortied: bool:
	get: return id == Board.WAR and not finished
## A page of the missions covers the game.
var modal: bool:
	get: return board.modal or campaign != null and campaign.screen.visible


func _ready() -> void:
	game = get_parent()
	add_child(course)
	add_child(duel)
	notice.missions = self
	add_child(notice)
	add_child(board)
	board.tops = tops
	board.hints = game.settings.hints
	var city := _theatre()
	if game.regional_city:
		board.choices = [Board.DUEL, Board.WAR] if city else [Board.DUEL]
		selected = Board.DUEL
	if city:
		Theatre.use(city)
		campaign = Campaign.new()
		campaign.game = game
		add_child(campaign)
		campaign.launched.connect(launch.bind(Board.WAR))
		campaign.left.connect(_leave)
		campaign.won.connect(func(skill: int) -> void: _award(skill + 1, Board.WAR))
	board.launch.connect(_briefed)
	board.leave.connect(_leave)
	load_medals()


# The name of the city among the theatres of the war, or nothing.
func _theatre() -> String:
	if not game.regional_city:
		return "bay"
	return "york" if game.nyc else ("cape" if game.cape else "")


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
	for i in tops.size():
		var path := _tops_path(i)
		tops[i] = maxi(0, FileAccess.get_file_as_string(path).to_int()) if FileAccess.file_exists(path) else 0


func _tops_path(rank: int) -> String:
	var count := PILOTS.size()
	return folder.path_join("dogfight-%s%s.best" % [PILOTS[rank % count], "-unlimited" if rank >= count else ""])


func _award(tier: int, index := id) -> bool:
	if tier <= bests[index]:
		return true
	if DirAccess.make_dir_recursive_absolute(folder) != OK:
		return false
	var record := FileAccess.open(_path(index, tier), FileAccess.WRITE)
	if not record or not record.store_string(RECORDS[index]):
		return false
	record.close()
	bests[index] = tier
	return true


# The Dogfight goes on until the jet is lost, so whatever goes down counts at once.
func _tally() -> void:
	var kills := duel.progress()
	if kills == _down:
		return
	_down = kills
	_kept = true
	if kills >= Duel.COUNT: # The first wave. Better pilots are worth more.
		_kept = _award(duel.skill + 1)
	var rank := Board.rank(duel.skill, duel.unlimited)
	if kills > tops[rank]:
		tops[rank] = kills
		_kept = _record(rank, kills) and _kept


func _record(rank: int, kills: int) -> bool:
	if DirAccess.make_dir_recursive_absolute(folder) != OK:
		return false
	var path := _tops_path(rank)
	var file := FileAccess.open(path + ".new", FileAccess.WRITE)
	if not file or not file.store_string(str(kills)):
		return false
	file.close()
	return DirAccess.rename_absolute(path + ".new", path) == OK


## Whether a key may do what it does: a slip must not cost a long flight, so the first press of one
## that throws the flight away only asks. Without a flight under way there is nothing to lose.
func sure(key: int) -> bool:
	if key not in ENDS or not sortied and (key != KEY_R or game.state not in [game.FLYING, game.PAUSED]):
		return true
	if question.again(key):
		return true
	var what := "restart the mission" if id >= 0 else "restart the flight"
	if sortied:
		what = "start this sortie over" if key == KEY_R else "leave this sortie"
	game.cinema.notice("Press %s again to %s" % [char(key), what])
	return false


## The campaign has a map of its own for the pilot in the air. False where the game shows its own.
func chart() -> bool:
	if not sortied:
		return false
	game.prepare_overlay()
	campaign.look()
	return true


## What a page of the missions hears. The keyboard goes straight to the campaign, the stick comes this way.
func handle(event: InputEvent) -> void:
	if campaign and campaign.screen.visible:
		if event is InputEventKey and event.pressed:
			campaign.screen.hear(event.keycode)
	else:
		board.handle(event)


func open() -> void:
	game.prepare_overlay()
	game.hud.hide()
	board.flying = sortied
	if campaign:
		board.standing = campaign.standing()
	board.show_board(selected, bests)


func _leave() -> void:
	board.close()
	if finished:
		game.start(0)
	else:
		game.move_camera(0)


func _briefed(index: int) -> void:
	if index != Board.WAR:
		launch(index)
	elif sortied: # The others bring the jet home, if there still is one.
		_finish(_loss() if game.state == game.CRASH else "Handed over")
	else:
		board.close()
		campaign.open()


func launch(index: int) -> void:
	Progress.during(Board.TITLES[index], _depart.bind(index))


func _depart(index: int) -> void:
	game.show_hud = true
	if index == Board.WAR:
		if campaign.airframe() != game.effects.trim.airframe:
			game.change_aircraft(campaign.airframe())
		game.start(campaign.route(), game.FLYING, index)
	else:
		game.start(game.RANGE if index < Course.ESCORT else game.CUSTOM, game.FLYING, index)


func reset() -> void:
	if id == Board.DUEL:
		_tally() # Whoever does not wait for the page keeps the last kill all the same.
	board.close()
	course.clear()
	duel.clear()
	if campaign:
		campaign.abandon()
	question.clear()
	finished = false
	won = INF
	id = -1


func begin(index: int) -> void:
	id = index
	selected = id
	if id == Board.WAR:
		campaign.begin()
	elif id == Board.DUEL:
		duel.unlimited = board.unlimited
		duel.begin(game, board.skill)
		previous = tops[Board.rank(duel.skill, duel.unlimited)]
		_down = 0
		_kept = true
	elif id < Course.ESCORT:
		combat.begin(game, id)
	else:
		course.begin(game, id)


## Metres that the player may fly past the edge of the map: two airfields of the campaign
## lie right beside it, and nobody turns on the spot after an attack.
func margin() -> float:
	return MARGIN if campaign and campaign.flying else 0.0


## No more noise from the battle, for whatever covers the flight.
func quiet() -> void:
	duel.quiet()
	if campaign and campaign.flying:
		campaign.sortie.quiet()


## A mission can end the jet without touching the ground.
func exploded() -> bool:
	return fight != null and fight.exploded()


func _grade(seconds: float, count: int) -> int:
	# Escort rewards time on station; the other missions reward a quick finish.
	for tier in [3, 2]:
		var cutoff: int = Board.GOLD[id] if tier == 3 else Board.SILVER[id]
		if (count >= cutoff if id == Course.ESCORT else seconds <= cutoff + .000001):
			return tier
	return 1


func progress() -> int:
	if fight:
		return fight.progress()
	return combat.progress() if id < Course.ESCORT else course.progress()


func _finish(reason: String) -> void:
	finished = true
	if id == Board.WAR:
		game.prepare_overlay()
		game.hud.hide()
		board.close()
		var lost := reason in [EJECTED, LOST]
		campaign.debrief(reason, lost, reason != LOST)
		return
	var seconds: float = minf(won, game.cannon.rounds.elapsed)
	if won < INF:
		reason = "" # Nothing that happens to the jet afterwards takes the win away.
	var count := progress()
	var tier := _grade(seconds, count) if reason.is_empty() else 0
	var saved := _award(tier)
	if id == Board.DUEL:
		_tally()
		tier = duel.skill + 1 if count >= Duel.COUNT else 0
		saved = _kept
		board.waves = duel.cleared()
		board.foes = duel.skill
		board.endless = duel.unlimited
		board.previous = previous
	game.prepare_overlay()
	game.hud.hide()
	board.debrief(id, count, seconds, tier, reason, bests, saved)


func _loss() -> String:
	return EJECTED if game.ejection.active else LOST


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
	if id == Board.WAR:
		if campaign.sortie.home:
			_finish("Landed at %s" % campaign.sortie.home)
		return
	if id == Board.DUEL:
		_tally()
		return
	if won < INF:
		if _settled(game.cannon.rounds.elapsed):
			_finish("")
		return
	var complete: bool
	if id >= Course.ESCORT:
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
	if won < INF:
		return Vector3.INF
	if fight:
		return fight.marker()
	return combat.marker() if id < Course.ESCORT else course.marker()


func present() -> void:
	if id < 0 or finished:
		return
	var reel = game.cinema
	var now: float = game.cannon.rounds.elapsed
	if id in [Course.ESCORT, Course.RAVINE]:
		course.present(reel.gun_time if reel.replay else now)
	elif fight:
		fight.present(game, reel.gun_time if reel.replay else now)
	if reel.photo or reel.replay:
		board.hide()
	elif game.state == game.CRASH and (game.ejection.over(now) if game.ejection.active else game.impact.age >= 1.3):
		_finish(_loss())
	elif game.state == game.FLYING and game.show_hud and not reel.tracking \
			and not game.panel.switches.active and game.panel.closeness < .5:
		board.framed = not game.cannon.combat.visible and id != Board.WAR
		board.live(id, progress(), minf(now, won), _guidance(), game.camera, game.plane.position)
	else:
		board.hide()
