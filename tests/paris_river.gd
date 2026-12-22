extends SceneTree
## Banks, quays and lakes of the shipped survey.

const Geo := preload("res://scenery/paris/geo.gd")
const City := preload("res://scenery/paris/terrain/city.gd")
var failed := false


func _initialize() -> void:
	_run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func _run() -> void:
	var city := City.new()
	root.add_child(city)
	for site in [[2.2911, 48.8599], [2.3097, 48.8637], [2.3410, 48.85794], [2.3690, 48.84274]]:
		var p := Geo.project(site[0], site[1])
		check(city.river.afloat(p) and city.height_at(p.x, p.y) == 0.0, "The Seine at %s" % [site])
	for site in [[2.3461, 48.8556], [2.3567, 48.8515], [2.3522, 48.8566], [2.2945, 48.8583]]:
		var p := Geo.project(site[0], site[1])
		check(not city.river.afloat(p) and city.height_at(p.x, p.y) > 1.5, "Dry land at %s" % [site])
	# From the middle of the channel to the Tuileries: water, one wall, quay.
	var middle := Geo.project(2.3250, 48.86179)
	var steps := 0
	var top := 0.0
	var was_wet := true
	for i in 160:
		var p := middle + Vector2(0.35, -0.94) * i
		var h := city.height_at(p.x, p.y)
		var wet := h == 0.0
		if was_wet and not wet:
			steps += 1
			top = h
		was_wet = wet
	check(steps == 1 and top > 2.0 and top < 9.0, "One clean quay wall: %d steps, %.1f m" % [steps, top])
	var quays := city.find_children("Banks_*", "MeshInstance3D", false, false)
	var lakes := city.find_children("Lakes_*", "MeshInstance3D", false, false)
	check(quays.size() > 100 and lakes.size() > 200, "Quays and lakes: %d, %d" % [quays.size(), lakes.size()])
	for tile in quays + lakes:
		if not tile.mesh.get_aabb().is_finite():
			check(false, "Broken shore in %s" % tile.name)
	check(city.berths.size() > 300, "Moorings along the quays")
	for berth: Vector4 in city.berths:
		if not city.river.afloat(Vector2(berth.x, berth.y)):
			check(false, "A barge is moored ashore at %s" % berth)
			break
	check(city.ground.get_shader_parameter("banks") != null, "The ground is cut along the banks")
	city.free()
	quit(int(failed))
