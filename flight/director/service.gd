extends Node3D
## Ground activity belongs to the private hangar set, not the live simulation.

const TRACTOR := preload("res://models/hangar/vehicles/tractor.glb")
const LIFT := preload("res://models/hangar/vehicles/lift.glb")
const LOADER := "res://models/local/weapons_loader.glb"
const Pack := preload("res://flight/airframe/us_pack.gd")
const Crew := preload("res://flight/director/crew.gd")
## Where the people stand and what they face, in metres on the floor. The driver sits in the tractor.
const POSTS := {
	"marshaller": [Vector3(-6.4, 0, -3.9), Vector3(0, 0, -5.2)],
	"inspector": [Vector3(5, 0, 4.1), Vector3(1.2, 0, 2.6)],
	"fitter": [Vector3(17.5, 0, -11.5), Vector3(19, 0, -11.5)], # At the bench of the starboard wall.
}
const ELBOW_ROOM := 1.1
const WHEEL_RADIUS := .317
const LINK_LENGTH := 1.72
const BASE_TRACK := .514
const BASKET_TRACK := .086
# The cylinder of the lift hangs between eyes on the lower and the upper inner links.
const LOWER_EYE := Vector3(0, .060, -.62)
const UPPER_EYE := Vector3(0, -.060, .62)

var tug: Node3D
var beacon: Node3D
var platform: Node3D
var staff := {} # The crew by role; the mechanic belongs to the aircraft.
var clock := 0.0
var rollers: Array[Node3D] = []
var lower: Array[Node3D]
var upper: Array[Node3D]
var loader_bounds := Rect2()
var _body: Node3D
var _antenna: Node3D
var _barrel: Node3D
var _piston: Node3D
var _rests: Array[Basis] = []
var _lamps := {}


func _ready() -> void:
	position.y = -2
	tug = _place(TRACTOR, "Tractor", Vector3(11.85, 0, 2.4))
	_body = tug.get_node("Body")
	beacon = _body.get_node("Beacon")
	_antenna = _body.get_node("Antenna")
	for wheel in tug.find_children("Wheel*", "MeshInstance3D", false):
		rollers.append(wheel)
		_rests.append(wheel.basis)
	_lamps = {"Stop lamp": _lamp("Stop lamp"), "Reversing lamp": _lamp("Reversing lamp")}
	var lift := _place(LIFT, "Lift", Vector3(-11.85, 0, 6))
	platform = lift.get_node("Basket")
	lower = [lift.get_node("LowerInner"), lift.get_node("LowerOuter")]
	upper = [lift.get_node("UpperInner"), lift.get_node("UpperOuter")]
	_barrel = lift.get_node("Barrel")
	_piston = lift.get_node("Piston")
	_park_loader()
	for role: String in POSTS:
		var person := Crew.person(role)
		add_child(person)
		person.position = POSTS[role][0]
		var ahead: Vector3 = POSTS[role][1] - POSTS[role][0]
		person.rotation.y = atan2(ahead.x, ahead.z)
		staff[role] = person
	staff.driver = Crew.person("driver")
	tug.find_child("Seat", true, false).add_child(staff.driver)
	advance(0)


func _place(scene: PackedScene, part: String, at: Vector3) -> Node3D:
	var root := scene.instantiate()
	add_child(root)
	var node := root.get_node(part) as Node3D
	node.position = at
	return node


## A material of its own, so that only this lamp of this tractor lights up.
func _lamp(called: String) -> BaseMaterial3D:
	var mesh: Mesh = _body.mesh
	for i in mesh.get_surface_count():
		if mesh.surface_get_material(i).resource_name == called:
			var own := mesh.surface_get_material(i).duplicate()
			_body.set_surface_override_material(i, own)
			return own
	return null


func _park_loader() -> void:
	if not ResourceLoader.exists(LOADER):
		return
	var scene := load(LOADER) as PackedScene
	if not scene:
		return
	var loader := Node3D.new()
	loader.name = "WeaponsLoader"
	# The axles sit at slightly different heights in the source model.
	loader.position = Vector3(-7.25, .571453, 1.12)
	loader.basis = Basis(Vector3.UP, PI / 2) * Basis(Vector3.BACK, -.0112363)
	add_child(loader)
	loader.add_child(scene.instantiate())
	var center := Vector2(loader.position.x, loader.position.z)
	loader_bounds = Rect2(center - Vector2(1.05, 2.25), Vector2(2.1, 4.5))

	# This gallery piece is display-only, independent of the selected jet and its loadout.
	if not ResourceLoader.exists(Pack.PATH):
		return
	var gallery := load(Pack.PATH) as PackedScene
	if not gallery:
		return
	var source := gallery.instantiate()
	var group := source.find_child("us_aim-54", true, false)
	if group and group.get_child_count() and group.get_child(0) is MeshInstance3D:
		var phoenix := MeshInstance3D.new()
		phoenix.name = "AIM54"
		phoenix.mesh = group.get_child(0).mesh
		phoenix.scale = Vector3.ONE * .1
		phoenix.position = Vector3(1.785, .572, -.009)
		loader.add_child(phoenix)
		# The nose overhangs the front axle towards the hangar doors.
		loader_bounds = loader_bounds.grow_side(SIDE_TOP, 1.74)
	source.free()


## What keeps its place low over the floor: the people, the parked loader and the wheels and body of the lift.
func standing() -> Array[MeshInstance3D]:
	var parts: Array[MeshInstance3D] = [platform.get_parent()]
	parts.append_array(platform.get_parent().find_children("Drive*", "MeshInstance3D", false))
	for thing: Node in [staff.marshaller, staff.inspector, staff.fitter, get_node_or_null("WeaponsLoader")]:
		if thing:
			parts.append_array(thing.find_children("*", "MeshInstance3D", true, false))
	return parts


## Room that a visitor on foot has to leave, in x and z. The lanes of the vehicles are out of reach.
func footprints() -> Array[Rect2]:
	var areas: Array[Rect2] = []
	for role in ["marshaller", "inspector"]:
		var at: Vector3 = POSTS[role][0]
		areas.append(Rect2(at.x - ELBOW_ROOM/2, at.z - ELBOW_ROOM/2, ELBOW_ROOM, ELBOW_ROOM))
	if loader_bounds.has_area():
		areas.append(loader_bounds)
	return areas


func advance(dt: float) -> void:
	clock += dt
	_drive()
	for role: String in staff:
		staff[role].advance(dt)

	# Two stacked X frames. End pins slide in the base and basket tracks.
	platform.position.y = 1.83 + sin(clock*.32)*.83
	var rise := (platform.position.y - BASKET_TRACK - BASE_TRACK)/2
	var angle := asin(rise/LINK_LENGTH)
	for i in 2:
		lower[i].position.y = BASE_TRACK + .5*rise
		upper[i].position.y = BASE_TRACK + 1.5*rise
		lower[i].rotation.x = angle if i else -angle
		upper[i].rotation.x = lower[i].rotation.x
	# Barrel and rod slide into each other along the line between their eyes.
	var foot := lower[0].transform * LOWER_EYE
	var head := upper[0].transform * UPPER_EYE
	_barrel.transform = Transform3D(Basis.looking_at(head - foot), foot)
	_piston.transform = Transform3D(Basis.looking_at(foot - head), head)


func _drive() -> void:
	var phase := clock*.145
	tug.position.z = 2.4 + sin(phase)*13
	var pace := cos(phase) # Share of the top speed; it drives nose first to -z.
	var pull := -sin(phase)
	beacon.rotation.y = clock*7.0
	# Small corrections at the wheel, and none when it stands.
	var steer := .022*sin(clock*.83)*sin(clock*.37)*absf(pace)
	for i in rollers.size():
		var turned := steer if rollers[i].position.z < 0 else 0.0
		rollers[i].basis = Basis(Vector3.UP, turned)*Basis(Vector3.RIGHT, tug.position.z/WHEEL_RADIUS)*_rests[i]
	# The body nods on its springs as it brakes, rocks over the joints of the floor and shakes with
	# the engine. All of it follows the clock, so a picture of one moment never changes.
	var rough := absf(pace)
	_body.position.y = .0022*rough*sin(clock*8.7) + .0004*sin(clock*61.0)
	_body.rotation.x = .0075*pull + .0016*rough*sin(clock*6.1 + .8)
	_body.rotation.z = .0024*rough*sin(clock*3.9)
	_antenna.rotation.x = .035*pull + .045*(.25 + rough)*sin(clock*9.3)
	_antenna.rotation.z = .030*(.25 + rough)*sin(clock*7.7 + 1.1)
	var braking := pace*pull < 0 and rough < .55
	_lamps["Stop lamp"].emission_energy_multiplier = 3.0 if braking else 0.0
	_lamps["Reversing lamp"].emission_energy_multiplier = 1.6 if pace > .03 else 0.0
