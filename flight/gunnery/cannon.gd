extends Node3D

enum Weapon { SAFE, GUN, SHORT, LONG, MAVERICK }
enum Trigger { MOUSE, SPACE, JOYSTICK }

const WEAPON_NOTICES := ["Weapons safe", "Guns armed", "Short-range missiles", "Long-range missiles", "AGM-65 Maverick"]
const Missiles := preload("res://flight/gunnery/missiles.gd")
const Field := preload("res://flight/gunnery/range.gd")
const World := preload("res://flight/gunnery/world.gd")
const Aircraft := preload("res://flight/airframe/aircraft.gd")
var rounds := preload("res://flight/gunnery/rounds.gd").new()
var flash := preload("res://flight/gunnery/flash.gd").new()
var impacts := preload("res://flight/gunnery/impacts.gd").new()
var training := Field.new()
var lens := preload("res://flight/gunnery/shot_camera.gd").new()
var sight := preload("res://flight/gunnery/sight.gd").new()
var missiles := Missiles.new()
var combat := preload("res://flight/gunnery/combat_hud.gd").new()
static var MAVERICK := Missiles.Profile.new("AGM65", "AGM-65", 6, .15, [Field.TANK, Field.SHIP])
var _profiles := { # The missiles get the names of the jet.
	Weapon.SHORT: Missiles.Profile.new("AIM9X", "AIM-9X", 3, .15, [Field.DRONE]),
	Weapon.LONG: Missiles.Profile.new("AIM120", "AIM-120", 9, .18, [Field.DRONE]),
	Weapon.MAVERICK: MAVERICK,
}
var mode := Weapon.SAFE
var armed: bool:
	get: return mode != Weapon.SAFE
var missile: Missiles.Profile:
	get: return _profiles.get(mode)
var missile_range: float:
	get: return missile.reach if missile else 0.0
## Missiles left per weapon; a weapon that is not listed never runs out.
var stock := {}
## Nothing runs out, but unlike an empty list this keeps the full numbers on the displays of the jet.
var endless := false
var _held := [false, false, false]
var tapped := false

func _ready() -> void:
	var game := get_parent()
	World.prepare(game.bridge)
	training.field = game.weather.ocean.get_shader_parameter("field")
	impacts.ocean = game.weather.ocean
	add_child(training)
	add_child(missiles)
	add_child(impacts)
	add_child(flash)
	flash.material.set_shader_parameter("field", training.field)
	add_child(sight)
	add_child(combat)
	sight.hide()

func reset(model: String, on_range: bool) -> void:
	mode = Weapon.SAFE
	stock.clear()
	endless = false
	carry(MAVERICK)
	christen(Aircraft.missiles(model))
	missiles.reset()
	release()
	lens.clear()
	rounds.reset(model)
	sight.reset()
	flash.fit(rounds)
	impacts.draw_hits(rounds.hits,0)
	training.visible = on_range
	if on_range:
		training.reset()

func profile(weapon: Weapon) -> Missiles.Profile:
	return _profiles.get(weapon)

## The weapon against ground targets for this flight.
func carry(store: Missiles.Profile) -> void:
	_profiles[Weapon.MAVERICK] = store

## What the pilot calls the heat seeker and the long missile.
func christen(names: Array) -> void:
	for i in 2:
		_profiles[[Weapon.SHORT, Weapon.LONG][i]].name = names[i]

func fitted() -> bool:
	return rounds.model != "Flagon" or get_parent().jet.get_node("FlagonGunPods").visible

func cycle_weapon() -> String:
	release()
	mode = (mode + 1) % Weapon.size()
	if mode != Weapon.LONG:
		sight.targets.clear()
	return WEAPON_NOTICES[mode] if mode != Weapon.MAVERICK or missile == MAVERICK else missile.name

func cycle_target() -> void:
	if armed and training.visible and (missile_range > 0 or fitted()):
		sight.targets.cycle()

func trigger(pressed: bool, source := Trigger.MOUSE) -> void:
	if not armed:
		return
	var fresh: bool = pressed and not _held[source]
	_held[source] = pressed
	if mode == Weapon.GUN:
		tapped = tapped or pressed
	elif fresh and sight.visible and training.visible and sight.targets.shoot and stock.get(mode, 1) > 0:
		var id := sight.targets.locked
		if missiles.launch(training.targets[id], rounds.elapsed, get_parent().jet.transform, missile):
			if stock.has(mode) and not endless:
				stock[mode] -= 1
			sight.targets.shoot = false
			sight.queue_redraw()

func release() -> void:
	_held.fill(false)
	tapped = false
	flash.sound.stop()
	sight.hide()
	combat.hide()

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		release()

func _trace(a: Vector3, b: Vector3, start: float, end: float) -> Dictionary:
	var hit := World.trace(get_parent(),a,b)
	if training.visible:
		var target := training.trace(a, b, start, end)
		if not target.is_empty() and target.fraction < hit.get("fraction",INF):
			return target
	return hit

func advance(dt: float, pose: Transform3D, speed: Vector3) -> void:
	sight.record(rounds, dt, pose, speed)
	var firing := mode == Weapon.GUN and (tapped or _held.has(true)) and fitted()
	rounds.step(dt, pose, speed, firing, _trace, training.strike)
	if endless:
		rounds.load_up()
	missiles.advance(rounds, training)
	tapped = false

func present(game: Node, moving: bool) -> void:
	var reel = game.cinema
	var live: bool = game.state == game.FLYING and not reel.replay and not reel.photo
	var t: float = reel.gun_time if reel.replay else rounds.elapsed
	if training.visible:
		training.show_time(t)
		missiles.present(t, game.camera)
	impacts.draw_hits(rounds.hits,t)
	var inside: bool = live and game.instruments and not game.profile_view and not reel.tracking
	var eye_offset := Vector3.ZERO
	if inside and rounds.model in game.panel.STATIONS:
		# The cockpit camera is at the aircraft origin, not at the pilot's seat.
		eye_offset = game.effects.trim.helmet.global_position - game.jet.global_position
	flash.visible = game.state != game.CRASH or reel.replay
	flash.rotor.visible = rounds.model == "Warthog" and game.jet.visible
	flash.present(rounds,t,game.jet.transform,game.camera,inside,game.weather.night_amount,
		moving and (armed or reel.replay) and not reel.movie and not reel.scrubbing, eye_offset)
	# Leaning in to read the panel takes the eyes off the target.
	var reading: bool = inside and game.panel.closeness > .5
	sight.visible = armed and live and game.show_hud and not reel.tracking and not reading
	# A mission with enemies needs its radar and warnings even with weapons safe.
	var hunted: bool = game.missions.id >= 0 and training.visible
	combat.visible = (armed or hunted) and live and game.show_hud and not reel.tracking and not game.panel.switches.active and not reading
	if sight.visible:
		sight.update_sight(game,self)
	if combat.visible:
		combat.refresh(game, self)
		sight.color = combat.ink
	if training.visible:
		var reveal := mode == Weapon.MAVERICK and sight.visible
		training.reveal_surface(game.camera.global_position, sight.targets.locked if reveal else -1)
	if live and flash.kick > 0 and not reel.tracking:
		var shake := Vector3(sin(211*t),cos(149*t),.55)
		game.panel.jolt(game.camera, shake*flash.kick*(.009 if inside else .054))
