extends SceneTree
## The Bay's mapped waterfront: dry piers, open water, lakes and moored boats.

const Bay := preload("res://scenery/bay.gd")
const Geo := preload("res://scenery/sf/geo.gd")
const Port := preload("res://scenery/sf/shore/port.gd")

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func _initialize() -> void:
	var bay := Bay.new()
	root.add_child(bay)
	await process_frame
	var level := func(lon: float, lat: float) -> float:
		var p := Geo.project(lon, lat)
		return bay.height_at(p.x, p.y)
	# Decks and quays, about three metres above the sea.
	for spot in [["Pier 39", -122.4103, 37.8104], ["Pier 45", -122.4188, 37.8107],
			["Pier 48", -122.3868, 37.7756], ["Ferry Building", -122.3936, 37.7956],
			["Middle Harbor", -122.3180, 37.7990], ["Pier 70", -122.38138, 37.76376], ["USS Hornet's pier", -122.3015, 37.7722]]:
		var h: float = level.call(spot[1], spot[2])
		check(h > 2.2 and h < 6.0, "%s is dry: %.2f m" % [spot[0], h])
	# Water right beside them, and inside the harbours.
	for spot in [["South Beach Harbor", -122.3868, 37.7805], ["McCovey Cove", -122.3885, 37.7772],
			["Oakland estuary", -122.2900, 37.7935], ["Marina", -122.4450, 37.8063], ["Off the Ferry Building", -122.3910, 37.7965]]:
		check(level.call(spot[1], spot[2]) == 0.0, "%s is water: %.2f m" % [spot[0], level.call(spot[1], spot[2])])
	# Lakes belong to the terrain, not to the sea.
	check(level.call(-122.2560, 37.8045) > 0.5, "Lake Merritt keeps its level")
	check(level.call(-122.4930, 37.7230) > 2.0, "Lake Merced keeps its level")
	# Open coasts keep the terrain's own slope.
	for spot in [["Ocean Beach", -122.5120, 37.7600], ["Baker Beach", -122.4840, 37.7930], ["Angel Island", -122.4300, 37.8600]]:
		var p := Geo.project(spot[1], spot[2])
		check(not Port.sheltered(p), "%s is left alone" % spot[0])
		check(bay._relief._shore.depth(p) < 0.0, "%s is not cut" % spot[0])
	# What is drawn matches what is touched, across the edge of a pier.
	var a := Geo.project(-122.4125, 37.8104)
	var b := Geo.project(-122.4085, 37.8104)
	var steps := 0
	for i in 200:
		var p := a.lerp(b, i / 199.0)
		var wet: bool = bay._relief._shore.depth(p) > 0.0
		check((bay.height_at(p.x, p.y) == 0.0) == wet, "Edge at %s" % p)
		steps += int(wet)
	check(steps > 20 and steps < 190, "Pier 39 stands in the water")
	for parameter in ["banks", "shelter"]:
		check(bay.ground.get_shader_parameter(parameter) is Texture2D and bay.peninsula.get_shader_parameter(parameter) is Texture2D,
				"Terrain without its " + parameter)
	check(bay.ground.get_shader_parameter("relief") != Bay.RELIEF, "The map keeps the sea bed")
	var walls := 0
	var boats := 0
	for node in bay.shore.get_children():
		if node is MultiMeshInstance3D:
			boats += node.multimesh.instance_count
		else:
			walls += 1
	check(walls > 150 and boats > 8000, "%d shore pieces, %d boats" % [walls, boats])
	bay.free()
	print("SF shore: ", "FAILED" if failed else "OK")
	quit(int(failed))
