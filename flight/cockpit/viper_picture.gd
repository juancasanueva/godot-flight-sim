extends RefCounted
## Everything the displays of a modelled cockpit show, gathered once per refresh. The pages only draw it.
const Systems := preload("res://flight/cockpit/viper_systems.gd")
const FlightPanel := preload("res://flight/cockpit/panel.gd")
const Avionics := preload("res://flight/cockpit/avionics.gd")
const Field := preload("res://flight/gunnery/range.gd")
const Bandit := preload("res://flight/dogfight/bandit.gd")
const NAMES := {"AIM9X": "AIM-9X", "AIM120": "AIM-120", "AGM65": "AGM-65", "GBU24": "GBU-24", "AGM88": "AGM-88"}
const AIR := ["GUN", "AIM-9X", "AIM-120"] # Names of the weapons against aircraft; all others are for the ground.
enum { TRAFFIC, ALLY, HOSTILE, SURFACE, MISSILE }


class Contact:
	var kind: int
	var label := ""
	var place: Vector3
	var course: float # Radians, clockwise from north.
	var speed := 0.0 # Metres per second; 0 when unknown.
	var bearing: float # From the nose, clockwise.
	var distance: float # Along the ground.
	var locked := false
	var hunting := false # This one has a lock on us.


var panel: FlightPanel
var nav: Avionics
var systems: Systems
var contacts: Array[Contact] = []
var target: Contact
var now := 0.0
var position: Vector3
var eye := Vector3.ZERO # Of the pilot, in the aircraft frame.
var slip := 0.0 # Sideways load, in g.
var frame := Basis.IDENTITY
var heading := 0.0 # Radians, clockwise from north.
var speed := 0.0
var indicated := 0.0 # The speed on the gauges, which falls behind with height in the realistic model.
var realistic := false # The speeds come from the force model.
var braking := false # The airbrake is out.
var path := Vector3.FORWARD # Flight path in the aircraft frame.
var throttle := 0.0
var warning := 0 # As in alarms.gd: quiet, lock, launch.
var weapons: Array[Dictionary] = [] # name, code, count (-1 without limit), selected
var weapon := ""
## The weapon in the hand is for targets on the ground. The campaign also hands out bombs, whose names tell nothing.
var strikes: bool:
	get: return weapon != "" and weapon not in AIR
var stations := PackedInt32Array() # Store on each of the A-10's pylons, left to right.
var reach := 0.0 # Range of the selected missile, metres.
var shoot := false
var flares := -1
var chaff := -1
var shot: RefCounted # The player's latest missile in the air.
var gear := false
var hour := 12.0
var ground: Callable # Height of the terrain at x and z, for the pages that look at it.
var _chosen := -1 # Index of the designated target.


func _init(engine := Systems.new()) -> void:
	systems = engine


func gather(game: Node, dt: float, spool: float) -> void:
	var cannon = game.cannon
	var plane = game.plane
	var duel = game.missions.fight
	now = cannon.rounds.elapsed
	position = plane.position
	frame = plane.attitude()
	heading = -plane.yaw
	speed = plane.speed
	indicated = plane.indicated
	realistic = plane.aero != null
	braking = plane.braking
	eye = game.panel.eye
	slip = plane.seat_acceleration.x / 9.81 if plane.rate_flight or plane.aero else 0.0
	throttle = plane.throttle
	hour = game.weather.hour
	gear = game.effects.gear_down
	systems.warn(panel.low, panel.sink_warning)
	systems.step(plane, duel.hull if duel else null, now, dt, spool)
	path = frame.transposed() * _velocity(plane)
	warning = duel.warning() if duel else 0
	flares = duel.flares if duel else -1
	chaff = duel.chaff if duel else -1
	shot = null
	for round: RefCounted in cannon.missiles.shots:
		if not round.resolved and round.start <= now:
			shot = round
	_stores(cannon)
	_sweep(game, cannon, duel)


# The jet goes where its climb says, along the heading of its nose.
func _velocity(plane: RefCounted) -> Vector3:
	if plane.aero:
		return plane.path()
	var rise := clampf(plane.climb / maxf(plane.speed, 1), -1, 1)
	var level := Vector3(-frame.z.x, 0, -frame.z.z)
	if level.length() < .05:
		return -frame.z
	return level.normalized() * sqrt(1 - rise * rise) + Vector3.UP * rise


## The weapon whose places on the jet this one takes: all those for the ground hang where the Maverick does.
static func rack(code: String) -> String:
	return code if code in ["GUN", "AIM9X", "AIM120"] else "AGM65"


func _stores(cannon: Node) -> void:
	weapons.clear()
	weapon = ""
	weapons.append({"name": "GUN", "code": "GUN", "count": cannon.rounds.ammo if cannon.fitted() else 0, "carried": cannon.fitted(),
		"selected": cannon.mode == cannon.Weapon.GUN})
	for mode in [cannon.Weapon.SHORT, cannon.Weapon.LONG, cannon.Weapon.MAVERICK]:
		var profile = cannon.profile(mode)
		weapons.append({"name": NAMES.get(profile.code, profile.code), "code": profile.code, "title": profile.name,
			"count": cannon.stock[mode] if cannon.stock.has(mode) else -1,
			"carried": cannon.stock.is_empty() or cannon.stock.has(mode), "selected": cannon.mode == mode})
	for item in weapons:
		if item.selected:
			weapon = item.name
	reach = cannon.missile_range
	shoot = cannon.sight.visible and cannon.sight.targets.shoot


func _sweep(game: Node, cannon: Node, duel) -> void:
	contacts.clear()
	target = null
	for jet in game.life.flights.get_children() + game.life.helicopters + [game.airport.coastal]:
		if jet.is_visible_in_tree():
			_add(TRAFFIC, jet.global_position, jet.global_basis)
	for jet in game.formation.wingmen.jets:
		if jet.is_visible_in_tree():
			_add(ALLY, jet.global_position, jet.global_basis)
	if cannon.training.visible:
		_designate(game, cannon)
		for i in cannon.training.targets.size():
			var item: Field.Target = cannon.training.targets[i]
			if item.destroyed <= now or not item.visible or (item.friend and item.kind != Field.DRONE):
				continue
			var pose := item.global_transform
			var contact := _add((ALLY if item.friend else HOSTILE) if item.kind == Field.DRONE else SURFACE, pose * item.lock_center, pose.basis)
			contact.label = String(item.get_meta("contact_name", ["BOARD", "SHIP", "DRONE", "TANK", "SITE", "RADAR"][item.kind])).to_upper()
			if "velocity" in item:
				contact.speed = (item.velocity as Vector3).length()
			contact.hunting = duel != null and item is Bandit and item in duel.bandits and item.locking > item.level.lock * .3
			if i == _chosen:
				contact.locked = true
				target = contact
	if duel:
		for round in duel.threats.incoming():
			_add(MISSILE, round.place, Basis.looking_at(round.velocity)).speed = round.velocity.length()


# The sight drops its target when the pilot looks away from it; the radar does not.
func _designate(game: Node, cannon: Node) -> void:
	var seen: int = cannon.sight.targets.locked if cannon.sight.visible else -1
	var looking_away: bool = cannon.armed and (game.panel.closeness > 0 or game.orbit.length() > .15)
	if seen >= 0 and game.panel.closeness == 0 or not looking_away:
		_chosen = seen


func _add(kind: int, place: Vector3, basis: Basis) -> Contact:
	var contact := Contact.new()
	var offset := place - position
	contact.kind = kind
	contact.place = place
	contact.course = atan2(-basis.z.x, basis.z.z)
	contact.bearing = wrapf(atan2(offset.x, -offset.z) - heading, -PI, PI)
	contact.distance = Vector2(offset.x, offset.z).length()
	contacts.append(contact)
	return contact


## Seconds until the player's missile arrives, or -1.
func impact() -> float:
	return maxf(0, shot.end - now) if shot else -1.0


## How fast the gap to a contact shrinks, in knots.
func closure(contact: Contact) -> int:
	var line := (contact.place - position).normalized()
	var own := (frame * path).dot(line) * speed
	var other := Vector3(sin(contact.course), 0, -cos(contact.course)).dot(line) * contact.speed
	return roundi((own - other) * 1.94384)
