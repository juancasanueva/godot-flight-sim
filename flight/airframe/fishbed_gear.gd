extends "res://flight/airframe/rig.gd"
## Landing leg of the MiG-21bis. The main leg folds inward about a slanted pin while its wheel stays
## upright all the way, hung from the heel of the leg, and ends between the intake and the tanks. Rams, torque
## links and doors follow from where their pins are. Every node comes from the model in the parked pose.

const MAIN_FOLD := PI/2 # About the pin of the leg.
const NOSE_FOLD := deg_to_rad(114.0) # Forward.
const MAIN_PIN := Vector3(.70711, 0, -.70711) # Of the starboard leg.
const KNEE := Vector3(1.5963, -1.4055, 1.2413) # Of its torque links.
const DOOR_SWING := deg_to_rad(125.0)
const NOSE_DOOR_SWING := deg_to_rad(95.0)
const NOSE_STROKE := .0252 # How far the nose strut closes to fit its bay.
const DOORS_OPEN := .22 # Share of the travel. The legs wait for them.

var nose: bool
var side: float # 1 for starboard.
var parts := {} # Everything else that moves, by its name without the side.
var rest := {} # Where each part lies with the gear down, from the hinge of the leg.
var folded := 0.0 # 0 down, 1 up.
var turn := 0.0 # Of the wheel about its axle.
var sink := 0.0 # How far the strut is pressed in.
var wells: Node3D


func attach(jet: Node3D, trim: Node3D, label: String) -> void:
	name = label + "Gear"
	nose = label == "Nose"
	side = -1.0 if label == "Port" else 1.0
	strut = jet.get_node(NodePath(name))
	position = strut.position
	hinge_y = position.y
	wheel = strut.find_child(label + "Wheel", true, false)
	door = jet.get_node(label + "Door")
	var loose := ["Ram", "Rod"] if nose else ["Ram", "Rod", "DoorRam", "DoorRod", "Carrier", "UpperLink", "LowerLink"]
	for part: String in loose:
		parts[part] = jet.find_child(label + part, true, false)
	parts.Piston = strut.get_node(label + "Piston")
	strut.reparent(self)
	strut.name = "Strut"
	wheel.reparent(self)
	wheel.name = "Wheel"
	for part: String in loose:
		parts[part].reparent(self)
		rest[part] = parts[part].position
	rest.Piston = parts.Piston.position
	rest.Wheel = wheel.position
	axle = wheel.position.y
	radius = wheel.get_aabb().size.y * .5
	if nose:
		parts.Leaf = jet.get_node("NoseDoorPort")
		parts.Leaf.reparent(trim)
		wells = jet.get_node_or_null("FishbedWells")
	door.reparent(trim)
	rest.Door = door.position - position
	deploy(0.0)


## Extension runs from 0, closed, to 1, down and locked. The doors open first. They and the plates on
## the leg are the skin of the closed bays, so they never disappear.
func deploy(extension: float) -> void:
	var closed := 1.0 - smoothstep(0.0, DOORS_OPEN, extension)
	folded = 1.0 - smoothstep(DOORS_OPEN - .02, 1.0, extension)
	if nose:
		door.rotation.z = -NOSE_DOOR_SWING * closed
		parts.Leaf.rotation.z = NOSE_DOOR_SWING * closed
	else:
		door.rotation.z = side * DOOR_SWING * closed
	for part in parts:
		if part not in ["Piston", "Leaf"]:
			parts[part].visible = extension > 0.0
	wheel.visible = extension > 0.0
	if wells:
		wells.visible = extension > 0.0
	if extension == 0.0:
		velocity = 0.0
	if extension < 1.0:
		sink = 0.0
	_fold()


func _fold() -> void:
	var lean := Basis(Vector3.RIGHT, NOSE_FOLD * folded) if nose \
		else Basis(MAIN_PIN * Vector3(1, side, side), MAIN_FOLD * folded)
	strut.basis = lean
	var rise := Vector3.UP * (sink + (NOSE_STROKE * folded if nose else 0.0))
	parts.Piston.position = rest.Piston + rise
	_aim(parts.Ram, parts.Rod, rest.Ram, rest.Rod, lean * rest.Rod)
	if nose:
		wheel.position = lean * (rest.Wheel + rise)
		wheel.rotation.x = wrapf(NOSE_FOLD * folded + turn, -PI, PI)
		return
	# The heel hangs from the leg, the wheel from the heel.
	parts.Carrier.position = lean * (rest.Carrier + rise)
	wheel.position = parts.Carrier.position + rest.Wheel - rest.Carrier
	wheel.rotation.x = turn
	var lug: Vector3 = rest.DoorRod - rest.Door
	_aim(parts.DoorRam, parts.DoorRod, rest.DoorRam, rest.DoorRod, rest.Door + door.basis * lug)
	_scissor(lean)


## A ram turns in its pin to face the lug, and its rod goes along with the lug.
func _aim(ram: Node3D, rod: Node3D, pin: Vector3, from: Vector3, to: Vector3) -> void:
	ram.basis = Basis(Quaternion((from - pin).normalized(), (to - pin).normalized()))
	rod.basis = ram.basis
	rod.position = to


## Two links of fixed length between the leg and its piston. Their knee gives way outward.
func _scissor(lean: Basis) -> void:
	var top: Vector3 = rest.UpperLink
	var heel: Vector3 = rest.LowerLink + Vector3.UP * sink
	var knee := KNEE * Vector3(side, 1, 1) - position * Vector3(1, 0, 1) - Vector3.UP * hinge_y
	var long := top.distance_to(knee)
	var short: float = knee.distance_to(rest.LowerLink)
	var span := minf(top.distance_to(heel), long + short)
	var along := (span * span + long * long - short * short) / (2 * span)
	var out := Vector3(side, 0, 1).normalized()
	var bent := top + top.direction_to(heel) * along + out * sqrt(maxf(0, long * long - along * along))
	parts.UpperLink.position = lean * top
	parts.UpperLink.basis = lean * Basis(Quaternion((knee - top).normalized(), (bent - top).normalized()))
	parts.LowerLink.position = lean * heel
	parts.LowerLink.basis = lean * Basis(Quaternion((knee - rest.LowerLink).normalized(), (bent - heel).normalized()))


func roll(dt: float, speed: float, loaded: bool, squat: float) -> void:
	velocity = speed if loaded else move_toward(velocity, 0.0, dt * 32.0)
	turn = wrapf((wheel.rotation.x if folded == 0.0 else turn) - velocity * dt / radius, -PI, PI)
	sink = squat
	_fold()
