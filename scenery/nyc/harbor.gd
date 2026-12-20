extends "res://scenery/harbor/harbor.gd"
## The Hudson, Upper Bay and the Narrows. Reuse the hulls, lighting, wakes
## and replay clock, but orient each two-way circuit along its own channel.
const Geo := preload("res://scenery/nyc/geo.gd")

class Channel extends Route:
	var heading: Basis

	func _init(a: Vector2, b: Vector2, turn: float, phase: float, rate: float) -> void:
		super(a.lerp(b, .5), a.distance_to(b), turn, phase, rate)
		heading = Basis(Vector3.UP, -a.angle_to_point(b))

	func sample(age: float) -> Transform3D:
		var pose := super.sample(age)
		var mid := Vector3(center.x, 0, center.y)
		return Transform3D(heading * pose.basis, mid + heading * (pose.origin - mid))

func _shore(bay: Node3D) -> void:
	ocean.set_shader_parameter("regional_map", Geo.BOUNDS.size)
	ocean.set_shader_parameter("relief", bay.elevation)
	ocean.set_shader_parameter("shore_photo", bay.map_texture)
	ocean.set_shader_parameter("span", Geo.BOUNDS.size.x)
	ocean.set_shader_parameter("gate_uv", -Geo.BOUNDS.position / Geo.BOUNDS.size.x)

func _lanes() -> Array[Route]:
	var lower := Geo.project(-74.031,40.698)
	var upper := Geo.project(-74.047,40.648)
	var narrows := Geo.project(-74.047,40.591)
	var hudson := Geo.project(-74.024,40.713)
	var pier := Geo.project(-74.011,40.767)
	var liberty := Geo.project(-74.040,40.687)
	var battery := Geo.project(-74.020,40.699)
	var lanes: Array[Route] = [
		Channel.new(lower,upper,180,1200,7.5),
		Channel.new(upper,narrows,135,4300,7.5),
		Channel.new(hudson,pier,96,650,14),
		Channel.new(hudson,pier,96,8140,14),
		Channel.new(liberty,battery,85,350,12),
		Channel.new(liberty,battery,85,2890,12),
	]
	for i in 4:
		lanes.append(Channel.new(Geo.project(-74.025,40.704),Geo.project(-74.028,40.685),
				130, 260 + i*1230, 5.3))
	return lanes
