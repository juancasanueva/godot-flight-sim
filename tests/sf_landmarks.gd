extends SceneTree
## The San Francisco kits stand on their sites, replace the surveyed shells
## there, take the light of the hour, and are as solid as they look.

const Reserves := preload("res://scenery/sf/landmarks/reserves.gd")
const Obstacles := preload("res://flight/obstacles.gd")
const Gunnery := preload("res://flight/gunnery/world.gd")

var failed := false


func check(ok: bool, message: String, value = null) -> void:
	if not ok:
		push_error("%s %s" % [message, "" if value == null else value])
		failed = true


func _initialize() -> void:
	call_deferred("_test")


func _test() -> void:
	var bay = load("res://scenery/bay.gd").new()
	root.add_child(bay)
	var marks: Node3D = bay.get_node_or_null("Landmarks")
	if not marks:
		check(false, "No landmark kits")
		quit(1)
		return
	for title in Reserves.SITES:
		var model := marks.get_node_or_null(title) as MeshInstance3D
		check(model != null, "Missing", title)
		if not model:
			continue
		var place: Transform2D = Reserves.frame(title)
		check(Vector2(model.position.x, model.position.z).distance_to(place.origin) < 0.1, "Off its site", title)
		check(model.global_basis.x.angle_to(Vector3(place.x.x, 0, place.x.y)) < 0.01, "Turned", title)
	for model in marks.get_children():
		check(Reserves.SITES.has(str(model.name)), "No site for", model.name)
	var bridge := preload("res://models/gate.glb").instantiate()
	bridge.rotation.y = 0.10
	root.add_child(bridge)
	var index := Obstacles.new()
	index.build(bay)
	_contact(bay, marks, index, bridge)
	_gate(index, bridge)
	_survey(bay)
	await _lighting(bay, marks)
	bridge.free()
	bay.free()
	print("SF landmarks: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


# Points in each model's own frame: east, height over its ground, south.
func _contact(bay: Node3D, marks: Node3D, index: RefCounted, bridge: Node3D) -> void:
	var solid := {
		"SalesforceTower": [Vector3(0, 300, 0), Vector3(20, 100, 0)], "Transamerica": [Vector3(0, 230, 0), Vector3(12, 150, 0)],
		"CityHall": [Vector3(0, 85, 0), Vector3(40, 15, 40)], "PalaceOfFineArts": [Vector3(0, 40, 0)],
		"OraclePark": [Vector3(-52, 17, -4)], "FerryBuilding": [Vector3(-21, 60, 0)],
		"SutroTower": [Vector3(-27, 3, 0)], "Coliseum": [Vector3(130, 12, 0), Vector3(0, 12, 130)],
		"USSHornet": [Vector3(0, 12, 0)], "GraceCathedral": [Vector3(40, 35, 14)], "Alcatraz": [Vector3(0, 8, 4)],
	}
	var open := {
		"SalesforceTower": [Vector3(45, 100, 0)], "Transamerica": [Vector3(24, 180, 0)], "CityHall": [Vector3(30, 60, 0)],
		"PalaceOfFineArts": [Vector3(0, 12, 0)], "OraclePark": [Vector3(30, 14, 0)], "SutroTower": [Vector3(0, 90, 0)],
		"Coliseum": [Vector3(0, 12, 0)], "StMary": [Vector3(30, 45, 30)],
	}
	for expected in [true, false]:
		var points: Dictionary = solid if expected else open
		for title in points:
			for point in points[title]:
				check(index.contact(marks.get_node(title).to_global(point), bridge) == expected,
						"Solid" if expected else "Open", "%s %s" % [title, point])
	# Bullets meet the same shapes.
	var tower := marks.get_node("CoitTower") as Node3D
	var hit := {}
	var a := tower.to_global(Vector3(-60, 35, 0))
	var b := tower.to_global(Vector3(60, 35, 0))
	Gunnery._buildings(hit, index, a, b, AABB(a, Vector3.ZERO).expand(b))
	check(absf(hit.get("fraction", 0.0) * 120.0 - 54.0) < 1.5, "Shell on Coit Tower", hit)


func _gate(index: RefCounted, bridge: Node3D) -> void:
	var shape := (bridge.get_node("gate") as MeshInstance3D).get_aabb()
	check(shape.size.z > 3090.0 and shape.end.y > 224.0 and shape.end.y < 230.0, "Bridge dimensions", shape)
	for point in [Vector3(0, 70, 0), Vector3(16, 150, 640), Vector3(-16, 40, -640), Vector3(0, 116, 640), Vector3(0, 219, -640),
			Vector3(14.6, 30, 984), Vector3(14.6, 30, -1120), Vector3(11.6, 56, 1050)]:
		check(index.contact(bridge.to_global(point), bridge), "Bridge solid", point)
	for point in [Vector3(0, 40, 0), Vector3(0, 95, 640), Vector3(0, 135, -640), Vector3(0, 200, 640), Vector3(26, 100, 640),
			Vector3(0, 30, 800), Vector3(0, 30, 1050)]:
		check(not index.contact(bridge.to_global(point), bridge), "Bridge opening", point)


# The survey leaves the sites free, and only the sites.
func _survey(bay: Node3D) -> void:
	for title in ["SalesforceTower", "Transamerica", "CityHall", "Coliseum", "StMary", "PaintedLady4"]:
		var at: Vector2 = Reserves.frame(title).origin
		for shell in bay.city.prisms(Rect2(at - Vector2.ONE, Vector2.ONE * 2), 1.0):
			check(not Geometry2D.is_point_in_polygon(at, shell[1][0]), "A surveyed shell inside", title)
	# The map also draws the bridges' towers as buildings, a few metres from ours.
	for tower in [Vector2(-82, -624), Vector2(36, 655), Vector2(10534, 516)]:
		var foot := Rect2(tower - Vector2.ONE * 22, Vector2.ONE * 44)
		for shell in bay.city.prisms(foot, 1.0):
			var box: AABB = shell[0]
			check(not foot.intersects(Rect2(box.position.x, box.position.z, box.size.x, box.size.z)),
					"A surveyed bridge tower", tower)


func _lighting(bay: Node3D, marks: Node3D) -> void:
	for night in [1.0, 0.0]:
		bay.city.light(night, 22.0, 0.0001, 0.0)
		bay.set_street_weather(0.0, night)
		await process_frame
		for wall in marks.dress.walls:
			check(is_equal_approx(wall.get_shader_parameter("night"), night), "Windows follow the hour", night)
	var wheel := marks.get_node("SkyStar/SkyStarWheel") as Node3D
	marks.follow(bay.facades, 0.0)
	var start := wheel.rotation.z
	marks.follow(bay.facades, 10.0)
	check(not is_equal_approx(wheel.rotation.z, start), "The wheel turns with the replay clock")
