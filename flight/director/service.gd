extends Node3D
## Ground activity belongs to the private hangar set, not the live simulation.

const KIT := preload("res://models/service.glb")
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

	advance(0)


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
