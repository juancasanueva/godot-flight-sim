extends Node3D
## Ground activity belongs to the private hangar set, not the live simulation.

const KIT := preload("res://models/service.glb")
const LOADER := "res://models/local/weapons_loader.glb"
const Pack := preload("res://flight/airframe/us_pack.gd")
const WHEEL_RADIUS := .317
const LINK_LENGTH := 1.72
const BASE_TRACK := .514
const BASKET_TRACK := .086

var tug: Node3D
var arm: Node3D
var beacon: Node3D
var platform: Node3D
var clock := 0.0
var rollers: Array[Node3D] = []
var lower: Array[Node3D]
var upper: Array[Node3D]
var loader_bounds := Rect2()


func _ready() -> void:
	position.y = -2
	var kit := KIT.instantiate()
	add_child(kit)
	tug = kit.get_node("Tractor")
	beacon = tug.get_node("Beacon")
	arm = kit.get_node("Marshaller/SignalArm")
	platform = kit.get_node("Lift/Basket")
	for wheel in tug.find_children("Wheel*", "MeshInstance3D", false):
		rollers.append(wheel)
	var lift := kit.get_node("Lift")
	lower = [lift.get_node("LowerInner"), lift.get_node("LowerOuter")]
	upper = [lift.get_node("UpperInner"), lift.get_node("UpperOuter")]
	_park_loader()
	advance(0)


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


func advance(dt: float) -> void:
	clock += dt
	tug.position.z = 2.4 + sin(clock*.145)*13
	for wheel in rollers:
		wheel.rotation.x = tug.position.z/WHEEL_RADIUS
	beacon.rotation.y = clock*7.0
	arm.rotation.z = 2.45 + .43*sin(clock*3.2)

	# Two stacked X frames. End pins slide in the base and basket tracks.
	platform.position.y = 1.83 + sin(clock*.32)*.83
	var rise := (platform.position.y - BASKET_TRACK - BASE_TRACK)/2
	var angle := asin(rise/LINK_LENGTH)
	for i in 2:
		lower[i].position.y = BASE_TRACK + .5*rise
		upper[i].position.y = BASE_TRACK + 1.5*rise
		lower[i].rotation.x = angle if i else -angle
		upper[i].rotation.x = lower[i].rotation.x
