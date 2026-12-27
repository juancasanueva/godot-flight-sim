extends Node3D
## The campaign inside the game: keeps the one war, opens its screen, hands the player over
## to a sortie and brings the result back into the war.
const War := preload("res://flight/campaign/war.gd")
const Archive := preload("res://flight/campaign/archive.gd")
const Roster := preload("res://flight/campaign/roster.gd")
const Screen := preload("res://flight/campaign/screen/screen.gd")
const Sortie := preload("res://flight/campaign/sortie/sortie.gd")

const ENDS := [KEY_R, KEY_0, KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9, KEY_O] # Keys that throw a sortie away.
const PATIENCE := 3000 # Milliseconds for the second press.

signal launched ## The jet stands ready: start the sortie.
signal left ## Back to the game.
signal won(skill: int)

var war: War
var screen := Screen.new()
var sortie := Sortie.new()
var notice := preload("res://flight/campaign/notice.gd").new()
var game: Node
var flying := false
var _departure := {} # The war at the take-off, for another try.
var _flight := 0
var _seat := 0
var _again := false
var _own := "" # The aircraft the player had before,
var _given := "" # and the one of the flight instead.
var _praised: War # The war whose medal has been given.
var _asked := 0 # The key that has to be pressed again,
var _asked_at := 0 # and when it was pressed, in milliseconds.
var _light := [0.0, false] # Hour and time lapse outside the campaign.


func _ready() -> void:
	add_child(sortie)
	notice.campaign = self
	add_child(notice)
	add_child(screen)
	screen.begin.connect(_begin)
	screen.resumed.connect(func(old: War) -> void:
		war = old
		sortie.order(war))
	screen.fly.connect(fly)
	screen.save.connect(_save)
	screen.leave.connect(_leave)
	screen.steered.connect(func(point: int) -> void: sortie.guide.steer(point))
	screen.returned.connect(func() -> void:
		screen.hide()
		game.move_camera(0))
	# The page covers everything: nothing behind it has to be drawn.
	screen.visibility_changed.connect(func() -> void: get_viewport().disable_3d = screen.is_visible_in_tree())


func _exit_tree() -> void:
	get_viewport().disable_3d = false


func open() -> void:
	screen.open(war)


## One line about the war for the mission board.
func standing() -> String:
	var saved := war if war else Archive.fetch()
	if saved == null:
		return "No war yet. Choose the difficulty and the aircraft of your squadron."
	var held := saved.airfields(War.Theatre.BLUE).size()
	return "%s    /    %s    /    %d of %d airfields ours" % [War.stamp(saved.clock), Roster.SKILLS[saved.skill], held, held + saved.airfields(War.Theatre.RED).size()]


func _begin(skill: int, type: String) -> void:
	war = War.new()
	war.begin(skill, type)
	sortie.order(war)
	_store()
	screen.open(war)


func _save() -> void:
	screen.notice("The war is saved." if Archive.store(war) else "The war could not be saved.")


func _store() -> void:
	if not Archive.store(war):
		screen.notice("The war could not be saved.")


func _leave() -> void:
	screen.hide()
	if war:
		if war.over == War.RUNNING:
			Archive.store(war)
		else:
			Archive.discard()
			war = null
	if _own and _own != game.effects.trim.airframe and _given == game.effects.trim.airframe:
		game.change_aircraft(_own)
	_own = ""
	left.emit()


## Into the cockpit: the flight leaves now, with the player in this seat.
func fly(flight: int, seat: int) -> void:
	_flight = flight
	_seat = seat
	_departure = war.save()
	_again = false
	_store()
	screen.hide()
	if _own == "" or _given != game.effects.trim.airframe:
		_own = game.effects.trim.airframe
	_given = airframe()
	launched.emit()


## What the player's jet must be.
func airframe() -> String:
	return war.flight(_flight).type


## Where the game has to start.
func route() -> int:
	sortie.prepare(war, _flight, _seat)
	return sortie.route(game)


func begin() -> void:
	if _again: # Another try: the war goes back to the take-off.
		war = War.new()
		war.restore(_departure)
	_again = true
	_light = [game.weather.hour, game.weather.cycling]
	flying = true
	sortie.prepare(war, _flight, _seat)
	sortie.begin(game, 0)
	sortie.guide.radio("M    /    Campaign map")


## The sortie is over, however it ended: the war gets its result and the pilot a report.
func debrief(outcome: String, lost: bool, safe: bool) -> void:
	var report := sortie.close(outcome, lost, safe)
	_store()
	screen.war = war
	screen.debrief(report)


## The map for the pilot in the air. The flight waits.
func look() -> void:
	var at: Vector3 = game.plane.position
	var ahead: Vector3 = -game.jet.global_basis.z
	screen.look(war, sortie.mine, Vector2(at.x, at.z), Vector2(ahead.x, ahead.z).angle(), sortie.guide.leg, game.settings.bound(KEY_M))


## The clock of the war while flying, to the second.
func time() -> String:
	var now := int(War.DAWN + war.clock + war._rest)
	return "%02d:%02d:%02d" % [now / 3600 % 24, now / 60 % 60, now % 60]


## Whether a key may end the sortie: a slip must not cost a long flight, so the first press only asks.
func sure(key: int) -> bool:
	if key not in ENDS:
		return true
	var now := Time.get_ticks_msec()
	if key == _asked and asking():
		_asked = 0
		return true
	_asked = key
	_asked_at = now
	game.cinema.notice("Press %s again to %s" % [char(key), "start this sortie over" if key == KEY_R else "leave this sortie"])
	return false


## Whether a question of that kind still stands.
func asking() -> bool:
	return _asked != 0 and Time.get_ticks_msec() - _asked_at < PATIENCE


## Off to something else in the middle of a sortie: the others bring the jet home.
func abandon() -> void:
	if not flying:
		return
	flying = false
	if sortie.mine and sortie.mine.live:
		sortie.finish(false, "")
	sortie.clear()
	game.weather.cycling = _light[1]
	game.weather.set_hour(_light[0])
	game.sync_lights()


func _process(_dt: float) -> void:
	if screen.visible and war and screen.page != "flight":
		sortie.warm(game)
	if war and war != _praised and war.over == War.VICTORY:
		_praised = war
		won.emit(war.skill)
