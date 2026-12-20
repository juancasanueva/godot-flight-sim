extends "res://scenery/harbor/harbor.gd"
## Two-way river services along the Seine, using the existing ferry at launch
## scale. Keep both lanes between the banks and turn within the channel.
const Geo := preload("res://scenery/paris/geo.gd")
const CENTRAL := [
	[2.2905,48.8588], [2.293,48.86061], [2.295,48.86194], [2.297,48.86269],
	[2.299,48.86325], [2.301,48.86348], [2.305,48.86353], [2.309,48.86361],
	[2.315,48.86370], [2.317,48.86381], [2.319,48.86359], [2.321,48.86296],
	[2.325,48.86179], [2.329,48.86039], [2.331,48.85979], [2.335,48.85887],
	[2.339,48.85804], [2.341,48.85794], [2.343,48.85759], [2.345,48.85713],
	[2.349,48.85601], [2.351,48.85527],
]
const BERCY := [
	[2.363,48.84717], [2.369,48.84274], [2.373,48.83972], [2.375,48.83794],
	[2.379,48.83448], [2.385,48.82970], [2.391,48.82513],
]

class RiverRoute extends Route:
	var course := Curve2D.new()

	func _init(points: Array, phase: float, rate: float) -> void:
		var path := PackedVector2Array()
		for ll in points:
			path.append(Geo.project(ll[0],ll[1]))
		for i in path.size():
			var tangent := (path[mini(i+1,path.size()-1)] - path[maxi(0,i-1)]) / 6.0
			course.add_point(path[i],-tangent,tangent)
		super(Vector2.ZERO,course.get_baked_length(),13.0,0.0,rate)
		distance = 2 * (straight + PI * radius) * phase

	func sample(age: float) -> Transform3D:
		# Wrap the shared racetrack around the curved channel. The turn
		# extends beyond each endpoint, so continue along its tangent.
		var pose := super.sample(age)
		var along := pose.origin.x + straight * 0.5
		var station := clampf(along,0,straight)
		var mid := course.sample_baked(station)
		var tangent := course.sample_baked(station-1).direction_to(course.sample_baked(station+1))
		mid += tangent * (along-station)
		var frame := Basis(Vector3.UP,-tangent.angle())
		pose.origin = Vector3(mid.x,0,mid.y) + frame.z * pose.origin.z
		pose.basis = frame * pose.basis
		return pose

func _shore(bay: Node3D) -> void:
	ocean.set_shader_parameter("regional_map", Geo.BOUNDS.size)
	ocean.set_shader_parameter("relief", bay.elevation)
	ocean.set_shader_parameter("shore_photo", bay.map_texture)
	ocean.set_shader_parameter("span", Geo.BOUNDS.size.x)
	ocean.set_shader_parameter("gate_uv", -Geo.BOUNDS.position / Geo.BOUNDS.size.x)
	ocean.set_shader_parameter("river_fleet",true)

func _populate_fleet() -> void:
	# Scale the shared mesh once so wakes, steering and buoyancy also use
	# its river dimensions, not those of the full 52 m catamaran.
	var ferry := preload("res://models/ferry.glb").instantiate()
	var source: Mesh = ferry.get_node("Tideline").mesh
	var launch := ArrayMesh.new()
	for i in source.get_surface_count():
		var arrays := source.surface_get_arrays(i)
		arrays[Mesh.ARRAY_VERTEX] = Transform3D.IDENTITY.scaled(Vector3.ONE * 0.26) * arrays[Mesh.ARRAY_VERTEX]
		launch.add_surface_from_arrays(source.surface_get_primitive_type(i),arrays)
	ferry.free()
	for i in 7:
		_launch("Seine_%d" % i,launch,RiverRoute.new(CENTRAL,(i+0.25)/7.0,4.7))
	for i in 3:
		_launch("Bercy_%d" % i,launch,RiverRoute.new(BERCY,(i+0.4)/3.0,5.2))
