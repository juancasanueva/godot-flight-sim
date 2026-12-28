extends SceneTree

var failed := false

class Listener extends Node:
	var instruments := false
	var profile_view := false
	var cinema := {"tracking": true, "replay": false}
	var runway := {"rolling": false}
	var camera := Camera3D.new()
	var effects := preload("res://flight/effects.gd").new()


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func _initialize() -> void:
	call_deferred("_test")


func _test() -> void:
	var game := Listener.new()
	root.add_child(game)
	var jet := preload("res://models/jet.glb").instantiate()
	game.add_child(jet)
	jet.add_child(game.effects)
	game.add_child(game.camera)
	var plane := preload("res://flight/motion.gd").new()
	plane.spawn(Vector3(0, 250, 0), 0)
	var trim := game.effects.trim
	trim.pose(0.2, 0.8)
	var left = trim.finish.get_shader_parameter("rudder")
	trim.pose(0.2, -0.8)
	var right = trim.finish.get_shader_parameter("rudder")
	check(trim.joints.get_shader_parameter("rudder") == right, "Trailing trim follows the fin")
	trim.pose(0.2, 0)
	check(left is float and right is float and left * right < 0 and
		trim.finish.get_shader_parameter("rudder") == 0.0, "Fin reverses in a bank and centers")
	check(jet.get_node("PortTail").rotation.x > 0.0, "Pitch still moves the tail")
	jet.visible = false
	var dash = preload("res://flight/cockpit/interior.gd").new()
	game.add_child(dash)
	var sun := Vector3(0.7, 0.65, 0.3).normalized()
	plane.pitch = 0.2
	game.camera.basis = plane.attitude()
	dash.update_flight(plane, 250, false, game.camera, 0.1, sun)
	var binnacle: MeshInstance3D = dash.find_child("Binnacle", true, false)
	var metal: ShaderMaterial
	for i in binnacle.mesh.get_surface_count():
		if binnacle.mesh.surface_get_material(i).resource_name == "Chamfer":
			metal = binnacle.get_surface_override_material(i) as ShaderMaterial
	check(metal != null and metal.get_shader_parameter("metallic") > 0.5, "Brushed metal")
	check(metal != null and metal.get_shader_parameter("sun_local").is_equal_approx(
		plane.attitude().inverse() * sun), "Cockpit shadow follows the sun in aircraft space")
	var wear = dash.glass.get_shader_parameter("dust")
	check(wear is float and wear > 0, "Dry canopy catches dust highlights")
	var toggle := dash.get_node_or_null("Lights") as Node3D
	var angle := toggle.rotation.x if toggle else 0.0
	var boost := dash.get_node_or_null("Boost") as Node3D
	var idle := boost.rotation.x if boost else 0.0
	check("climb" in dash.panel and dash.panel.climb > 0, "Live climb indicator")
	await process_frame
	await process_frame
	plane.roll = -0.7
	plane.pitch = -0.3
	plane.throttle = 0.8
	dash.update_flight(plane, 250, true, game.camera, 0.1, sun)
	check(toggle != null and toggle.rotation.x * angle < 0, "Night lighting throws the switch")
	check(boost != null and boost.rotation.x * idle < 0, "Amber toggle rises at 80% power")
	check("climb" in dash.panel and dash.panel.climb < 0, "Descent reverses the indicator")
	check(metal != null and metal.get_shader_parameter("sun_local") == Vector3.ZERO,
		"No solar shadow after dark")

	var sound := preload("res://flight/pilot/soundscape.gd").new()
	game.add_child(sound)
	plane.spawn(Vector3(0, 250, 0), 0)
	if not game.effects.sound.stream:
		game.effects.sound.stream = preload("res://flight/dogfight/alarms.gd").clip(.2, true, func(t: float) -> float: return sin(TAU * 200 * t))
	game.camera.position = plane.position + Vector3.FORWARD * 850
	sound.update(game, plane, true, 0, 0.1)
	var roar := sound.get_node_or_null("Roar") as AudioStreamPlayer
	var peak := 0
	if roar and roar.stream is AudioStreamWAV:
		var data: PackedByteArray = roar.stream.data
		for i in range(0, data.size(), 128):
			peak = maxi(peak, absi(data.decode_s16(i)))
	check(roar != null and roar.playing and peak > 1000 and peak < 32767,
		"Synthesized distant pass has signal and headroom")
	var approaching := roar.pitch_scale if roar else 0.0
	var distant := game.effects.sound.volume_db
	game.camera.position = plane.position + Vector3.BACK * 250
	sound.update(game, plane, true, 0, 0.1)
	check(roar != null and roar.pitch_scale < approaching and roar.volume_db >
		game.effects.sound.volume_db and game.effects.sound.volume_db > distant,
		"Lower, bass-heavy receding pass and distance falloff")
	sound.update(game, plane, false, 0, 0.1)
	check(roar != null and not roar.playing, "Pause silences the pass")
	# Let the audio mixer release the stopped playback before teardown.
	await create_timer(0.13).timeout
	game.queue_free()
	await process_frame
	await process_frame
	print("Show flight: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
