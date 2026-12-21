extends SceneTree

class Bay extends "res://scenery/bay.gd":
	func _ready() -> void:
		pass


const Ground := preload("res://scenery/airport/airfield_ground.gd")
var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var bay := Bay.new()
	root.add_child(bay)
	var field := preload("res://scenery/airport/field.gd").new()
	root.add_child(field)
	field.setup(bay)
	# Check the actual wing and fuselage, not just the stand centre.
	var hall := AABB(Vector3(7792.9888, 4, 22445.58), Vector3(88, 11.4, 154))
	var stands := field.apron.stands
	var vertices: PackedVector3Array = stands._mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	for pose in stands.poses:
		if not hall.intersects(pose * stands._mesh.get_aabb()):
			continue
		for v in vertices:
			if hall.has_point(pose * v):
				check(false, "Parked jet inside International hall: %s" % pose.origin)
				break
	var plan: Dictionary = load("res://scenery/airport/sfo/airside.json").data
	var layer := field.get_node_or_null("KSFO/Airside") as MeshInstance3D
	check(layer != null, "SFO mapped pavement")
	if layer:
		check(layer.position.is_equal_approx(Vector3(8704, 4.02, 22016)), "Chart below gate panels")
		check(layer.mesh.size == Vector2(4608, 4096), "SFO chart extent")
		check(field.pavement[4] == layer.mesh.material, "Only four physical strips before chart")
		check(layer.mesh.material.get_shader_parameter("chart") != null, "Offline chart texture")
	var jets := field.get_node_or_null("KSFO/Remote") as MultiMeshInstance3D
	var crew := field.get_node_or_null("Apron/RemoteService") as MultiMeshInstance3D
	check(jets != null and crew != null, "Maintenance stands and service vehicles")
	if jets and crew:
		check(jets.multimesh.instance_count == 17 and crew.multimesh.instance_count == 17,
				"One airliner and service vehicle per occupied remote stand")
	var gaps := 0
	for p in plan.lights + plan.stands:
		if absf(bay.height_at(p[0], p[1]) - 4.0) > .05:
			gaps += 1
	check(gaps == 0, "%d SFO taxi lights or stands above ungraded terrain" % gaps)
	# Regional scenery is streamed separately from the apron. It must not
	# plant trees or generic building footprints over the maintenance bays.
	var ground := Ground.new()
	for s in plan.stands:
		var p := Vector2(s[0], s[1])
		if p.y >= 21000:
			continue
		var cell := Vector2i(((p - Ground.FIRST) / (32 * Ground.PIXEL)).floor())
		var records := PackedVector2Array([Vector2(2, 0), p, p + Vector2.ONE])
		check(ground.filter(cell, records).is_empty(), "Obstruction at maintenance bay %s" % p)
		check(ground.near_cell(cell).any(func(zone): return zone.distance_to(p) <= 8),
				"No tree exclusion at %s" % p)
	var green := 0
	for tint in field.colors:
		if tint.is_equal_approx(Color(.04, .65, .44)):
			green += 1
	check(green == plan.lights.size(), "Taxiway lights follow the surveyed paths")
	var tower := field.get_node_or_null("Terminal/Tower") as MeshInstance3D
	check(tower != null, "Tower installed")
	if tower:
		var lit := 0
		field.set_night(true)
		for i in tower.mesh.get_surface_count():
			var mat := tower.get_active_material(i) as StandardMaterial3D
			if mat.emission_enabled:
				lit += 1
				check(mat.emission_energy_multiplier > 0, "Tower lit at night")
				check(mat != tower.mesh.surface_get_material(i), "Local lighting overrides")
		check(lit > 0 and field.lights.visible, "Airport lighting at night")
		field.set_night(false)
		for i in tower.mesh.get_surface_count():
			var mat := tower.get_active_material(i) as StandardMaterial3D
			if mat.emission_enabled:
				check(mat.emission_energy_multiplier == 0, "Daylight switches off tower glow")

	var roads := preload("res://scenery/terrain/freeways.gd").new()
	roads.build(bay, true)
	var junction := Vector3(8093 - 186, 6, 22622)
	var connections := 0
	for route in roads._routes:
		var points: PackedVector3Array = route.get_baked_points()
		if points[-1].distance_to(junction) < 2:
			connections += 1
			if points[0].distance_to(junction) < 2:
				check(route.get_baked_length() > 1150, "Complete circuit of garage")
				for p in points:
					var radius := Vector2(p.x - 8093, p.z - 22622).length()
					check(radius > 180 and radius < 192, "Curb loop clear of garage and AirTrain")
	check(connections == 2, "Bayshore ramp reaches terminal loop")
	field.free()
	bay.free()
	print("SFO integration: ", "FAILED" if failed else "OK")
	quit(int(failed))
