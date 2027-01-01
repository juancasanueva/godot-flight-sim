extends "res://tests/controls.gd"

# Moving glass and trim triangle counts for the inspected local exports.
# Excludes the windscreen, lights, instruments and both Tomcat seat backs.
const MOVING := {
	"Falcon": Vector2i(354, 442), "Hornet": Vector2i(958, 1153),
	"Eagle": Vector2i(1754, 6826), "Strike": Vector2i(906, 2236),
	"Tomcat": Vector2i(1820, 4745), "Flanker": Vector2i(188, 691),
	"Barak": Vector2i(2800, 3750), "Fulcrum": Vector2i(272, 762),
	"Flagon": Vector2i(224, 739), "Warthog": Vector2i(312, 662), "Raptor": Vector2i(136, 58),
	"Felon": Vector2i(326, 965), "Lightning": Vector2i(622, 985), "Widow": Vector2i(292, 799),
	"Kurnass": Vector2i(606, 4491), "Gripen": Vector2i(484, 1452),
	"Typhoon": Vector2i(492, 1162), "Mirage": Vector2i(444, 1475), "Rafale": Vector2i(568, 1308), "Fishbed": Vector2i(172, 4473)
}


func test() -> void:
	screen.size = Vector2i(1600, 900)
	screen.use_taa = true
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	game = load("res://flight.tscn").instantiate()
	screen.add_child(game)
	game.set_physics_process(false)
	key(KEY_TAB)
	var room = game.hangar
	key(KEY_2)
	for i in room.choices.size():
		var jet: Node3D = room.effects.get_parent()
		var plane: String = room.effects.trim.airframe
		var source := plane if room.effects.trim.local_body else "Bundled"
		room.advance(1.0)
		await shot(source + "-closed")
		key(KEY_O)
		room.advance(.2)
		var hinge := jet.get_node_or_null("CanopyHinge") as Node3D
		if not hinge:
			check(false, source + ": no hinged assembly")
		else:
			var axis := Vector3.RIGHT
			if source == "Lightning":
				axis = Vector3.LEFT
			elif source in ["Gripen", "Rafale", "Fishbed"]:
				axis = Vector3.FORWARD
			var first := axis.dot(hinge.rotation)
			var pivot := hinge.position
			room.advance(.25)
			check(first > 0 and axis.dot(hinge.rotation) > 2.25 * first, source + ": ease into lift")
			room.advance(.55)
			check(axis.dot(hinge.rotation) > .4 and hinge.position == pivot, source + ": pivot stays fixed")
			var glass := 0
			var frame := 0
			for piece in hinge.get_children():
				for surface in piece.mesh.get_surface_count():
					var triangles: int = piece.mesh.surface_get_array_index_len(surface) / 3
					if piece.get_active_material(surface) == room.effects.trim.glass:
						glass += triangles
					else:
						frame += triangles
			print(source, ": glass ", glass, ", frame ", frame)
			if source == "Bundled":
				check(glass == 920 and frame > 50, "Bundled: frame and bubble lift together")
			else:
				check(Vector2i(glass, frame) == MOVING[source], source + ": only panes and frame lift")
		room.advance(1.0)
		await shot(source + "-open")
		key(KEY_O)
		room.advance(1.0)
		if hinge:
			check(hinge.rotation.is_zero_approx(), source + ": closes flush")
		key(KEY_RIGHT)
	check(not game.jet.has_node("CanopyHinge"), "Flight model stays intact")
	bundled()
	quit(1 if failed else 0)


func bundled() -> void:
	var jet := preload("res://models/jet.glb").instantiate()
	root.add_child(jet)
	var effects := preload("res://flight/effects.gd").new()
	jet.add_child(effects)
	var hinge := preload("res://flight/director/canopy.gd").new()
	hinge.fit(jet, effects.trim)
	var piece := hinge.get_node("jetMoving") as MeshInstance3D
	check(piece != null and piece.mesh.get_surface_count() == 3, "Bundled: frame, gasket and bubble")
	if piece and piece.mesh.get_surface_count() == 3:
		check(piece.mesh.surface_get_array_index_len(2) == 920 * 3, "Bundled: HUD stays in cockpit")
	jet.free()
