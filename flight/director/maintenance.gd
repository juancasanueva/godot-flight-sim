extends Node3D
## A wheel mechanic on a rolling stool. In the mechanic's frame +Z points
## towards the axle and +Y is up, as for everybody of the ground crew.

const Crew := preload("res://flight/director/crew.gd")
const Stores := preload("res://flight/airframe/station_stores.gd")
const ROLL := 2.45
## How much lower he keeps his head where a tank or a bomb hangs beside the wheel.
const LOW := {Strike = .7, Barak = .85, Kurnass = .15, Gripen = .15, Mirage = .38, Fishbed = .55, Bundled = .85}
## The station above the wheel where something can hang that leaves him no room at all, and those stores.
const ABOVE := {Mirage = "MiragePylon8", Fishbed = "FishbedPylon4"}
const BULKY := {Mirage = [Stores.JDAM_L, Stores.GBU24], Fishbed = [Stores.POD]} # Large bombs, the large rocket pod.
const ASIDE := .33 # How much of the way to the wheel is left to him then.

var worker := Node3D.new()
var person: Node3D
var socket := Node3D.new()
## The middle of the handle, where the right hand closes.
var grip := Node3D.new()
var lamp: SpotLight3D
var home: Vector3
var axle: Vector3
var clock := 0.0
var bow := 0.0
var above: Node3D
var bulky := []
var aside := 0.0


func _ready() -> void:
	position.y = -2
	add_child(worker)
	worker.rotation.y = -PI/2
	person = Crew.person("mechanic")
	worker.add_child(person)
	lamp = person.lamp
	worker.add_child(socket)
	socket.add_child(Crew.item("Wrench"))
	socket.add_child(grip)
	grip.position = Crew.GRIP


func fit(trim: Node3D) -> void:
	var wheel: MeshInstance3D = trim.gear.get_node("StarboardGear/Wheel")
	var hub := to_local(wheel.to_global(Vector3.RIGHT * wheel.get_aabb().end.x))
	bow = LOW.get(trim.airframe if trim.local_body else "Bundled", 0.0)
	# Leave more room for the knees in front of larger tires.
	axle = Vector3(0, hub.y, .77 + .5*(hub.y - .32))
	home = hub - worker.basis * axle
	clock = 0
	above = trim.get_node("../..").get_node_or_null(ABOVE.get(trim.airframe, "None"))
	bulky = BULKY.get(trim.airframe, [])
	aside = float(crowded())
	advance(0, 1)


func crowded() -> bool:
	return above != null and above.get_children().any(func(store): return store.visible and store.get_meta("store_code") in bulky)


func advance(dt: float, amount: float) -> void:
	clock = fmod(clock + dt, 4.8)
	aside = move_toward(aside, float(crowded()), dt / 1.2)
	amount = minf(amount, lerpf(1, ASIDE, aside))
	var clear := 1.0 - smoothstep(.78, 1.0, amount)
	var rolled := ROLL * (1.0 - smoothstep(0, .85, amount))
	worker.position = home + Vector3.RIGHT * rolled
	# Three strokes on the seated socket, then pull it back and inspect.
	var check := smoothstep(2.8, 3.42, clock) - smoothstep(4.18, 4.8, clock)
	var pull := maxf(check, clear)
	var stroke := sin(minf(clock, 2.7)*TAU/.9)
	# Out of the wheel first, then up and around to where the eyes can see it.
	var lift := smoothstep(.45, 1.0, pull)
	socket.position = axle + Vector3(.02*lift, ((.66 - axle.y)*.7 - .3*bow)*lift, -.12*pull - .06*lift)
	socket.rotation = Vector3(.32*lift, .22*lift, lerpf(.62*stroke, -.55, pull))
	person.wrench = socket.transform
	# A low hub needs a deeper bend; he sits up to look at the socket.
	person.stoop = lerpf(1.06 - 1.4*(axle.y - .32) + .04*stroke, .50, lift) + bow
	person.gaze = axle.lerp(socket.position, lift)
	person.rolled = rolled
	person.lit = clear < 1
	person.advance(dt)
