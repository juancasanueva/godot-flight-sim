extends SceneTree

var failed := false

func _initialize() -> void:
	call_deferred("test")

class Shore extends Node3D:
	var elevation := GradientTexture2D.new()
	var map_texture := GradientTexture2D.new()

func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)

## Every boat keeps to water deep enough for its beam all the way round.
func _test_channels(harbor: Node3D) -> void:
	var geo := preload("res://scenery/nyc/geo.gd")
	var pack: Resource = load("res://scenery/nyc/terrain/shore.res")
	var river = preload("res://scenery/paris/terrain/river.gd").new(pack.get_meta("fields"), geo)
	for i in harbor.routes.size():
		var route = harbor.routes[i]
		var hull: MeshInstance3D = harbor.fleet.get_child(i)
		var beam: float = hull.mesh.get_aabb().size.x * 0.5 + 4.0
		var lap: float = 2.0 * (route.straight + PI * route.radius)
		for step in 200:
			var p: Vector3 = route.sample(-lap * step / 200.0 / route.speed).origin
			if river.depth(Vector2(p.x, p.z)) < beam:
				check(false, "%s runs aground at %s" % [hull.name, geo.lon_lat(Vector2(p.x, p.z))])
				break


func test() -> void:
	var script = load("res://scenery/nyc/life/fleet.gd")
	if script == null:
		quit(1)
		return
	var harbor = script.new()
	var bay := Shore.new()
	var weather := preload("res://sky/weather.gd").new()
	root.add_child(weather)
	root.add_child(harbor)
	harbor.setup(bay, weather)
	check(weather.ocean.get_shader_parameter("relief") == bay.elevation, "NY shoreline")
	check(not harbor.has_node("Traffic"), "No Golden Gate road")
	check(harbor.fleet.get_child_count() == 16, "Full harbor fleet")
	_test_channels(harbor)
	harbor.set_night(true)
	var initial: Vector3 = harbor.fleet.get_node("Cargo_1").position
	harbor.seek(10,10)
	check(harbor.fleet.get_node("Cargo_1").position.distance_to(initial) > 60, "Moving cargo")
	for boat in harbor.fleet.get_children():
		check(boat.has_node("Wake") and boat.has_node("Trail"), "Vessel wakes")
		check(boat.material_override.get_shader_parameter("night") == 1.0, "Night lighting")
	harbor.seek(0,0)
	check(harbor.fleet.get_node("Cargo_1").position.distance_to(initial) < 0.1, "Replay position")
	bay.free()
	quit(int(failed))
