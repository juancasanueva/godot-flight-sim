extends Node3D
## Sightseeing helicopters on the Hudson corridor and an airship over the
## East River. Presentation only, without contact.

const Geo := preload("res://scenery/nyc/geo.gd")
const Channel := preload("res://scenery/nyc/harbor.gd").Channel
# Ends of each racetrack, turn radius, height, speed and head start in metres.
const TOURS := [
	[[-74.0330, 40.6960], [-73.9790, 40.7920], 330.0, 345.0, 52.0, 5200.0],
	[[-74.0400, 40.6800], [-74.0170, 40.7260], 420.0, 265.0, 46.0, 900.0],
	[[-74.0050, 40.7560], [-73.9560, 40.8420], 300.0, 410.0, 55.0, 14300.0],
]
const PORT := Vector2(-73.9500, 40.7600) # The airship circles Roosevelt Island.
const ORBIT := 1150.0
const LEVEL := 430.0

var craft: Array[MeshInstance3D] = []
var airship := MeshInstance3D.new()
var _tours: Array[Channel] = []


func setup(_bay: Node3D, parts: Dictionary) -> void:
	name = "Air"
	for i in TOURS.size():
		var tour: Array = TOURS[i]
		_tours.append(Channel.new(Geo.project(tour[0][0], tour[0][1]), Geo.project(tour[1][0], tour[1][1]),
				tour[2], 0.0, 1.0))
		var body := MeshInstance3D.new()
		body.name = "Helicopter_%d" % (i + 1)
		body.mesh = parts.Helicopter
		body.visibility_range_end = 5000
		var rotor := MeshInstance3D.new()
		rotor.name = "Rotor"
		rotor.mesh = parts.Rotor
		rotor.position = Vector3(0, 3.5, 0.3)
		rotor.visibility_range_end = 1500
		body.add_child(rotor)
		add_child(body)
		craft.append(body)
	airship.name = "Airship"
	airship.mesh = parts.Airship
	airship.visibility_range_end = 14000
	add_child(airship)
	seek(0.0)


func seek(seconds: float) -> void:
	for i in craft.size():
		var tour: Array = TOURS[i]
		var route := _tours[i]
		route.distance = tour[5] + tour[4] * seconds
		var pose := route.sample(0.0)
		# Roll into the turns: the heading a second away says how tight they are.
		var later := route.sample(-tour[4])
		var turn := pose.basis.z.signed_angle_to(later.basis.z, Vector3.UP)
		pose.basis = pose.basis * Basis(Vector3.RIGHT, -0.07) * Basis(Vector3.BACK, turn * 1.8)
		pose.origin.y = tour[3] + 9.0 * sin(seconds * 0.09 + i * 2.0)
		craft[i].transform = pose
		(craft[i].get_child(0) as Node3D).rotation.y = fposmod(seconds * 41.0, TAU)
	var angle := seconds * 13.0 / ORBIT + 2.1
	var mid := Geo.project(PORT.x, PORT.y)
	airship.position = Vector3(mid.x + cos(angle) * ORBIT, LEVEL + 12.0 * sin(seconds * 0.05), mid.y + sin(angle) * ORBIT)
	airship.basis = Basis.looking_at(Vector3(-sin(angle), 0.03 * cos(seconds * 0.05), cos(angle)))
