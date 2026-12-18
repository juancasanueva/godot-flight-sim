extends SceneTree
## Exercise the same imported geometry and poses as the player and escorts.

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const ROLL := {"Falcon":"Flaperon", "Barak":"Flaperon", "Flanker":"Flaperon", "Eagle":"Aileron",
	"Fulcrum":"Aileron", "Strike":"Aileron", "Tomcat":"Spoilers", "Warthog":"Aileron", "Raptor":"Aileron", "Felon":"Aileron",
	"Lightning":"Aileron", "Widow":"Aileron", "Kurnass":"Aileron"}
# Include all sections, even where an artist split a panel across materials.
const FACES := {"Falcon":[46,44], "Barak":[226,226], "Flanker":[22,22], "Eagle":[239,239],
	"Fulcrum":[74,62], "Strike":[165,165], "Tomcat":[294,294], "Warthog":[1100,1100], "Raptor":[310,310], "Felon":[255,255],
	"Lightning":[226,226], "Widow":[36,36], "Kurnass":[285,285]}
var failed := false


func _initialize() -> void:
	test.call_deferred()


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func triangles(mesh: Mesh) -> int:
	var count := 0
	for i in mesh.get_surface_count():
		count += mesh.surface_get_array_index_len(i) / 3
	return count


func test() -> void:
	for model in ROLL:
		if ResourceLoader.exists(Aircraft.PATHS[model]):
			exercise(model)
	quit(1 if failed else 0)


func exercise(model: String) -> void:
	var jet := Aircraft.create(model)
	root.add_child(jet)
	var body := jet.get_node(model + "Body") as MeshInstance3D
	var total := triangles(body.mesh)
	var original_spars := {}
	if model == "Barak":
		total += triangles(jet.get_node("BarakDetails").mesh)
		original_spars = surface_faces(jet.get_node("BarakDetails").mesh, 7)
	elif model == "Kurnass":
		total += triangles(jet.get_node("KurnassDeck").mesh)
		original_spars = surface_faces(jet.get_node("KurnassDeck").mesh, 3)
	elif model == "Felon":
		total += triangles(jet.get_node("FelonTailLens").mesh)
	var fx := preload("res://flight/effects.gd").new()
	jet.add_child(fx)
	var trim := fx.trim
	var tip := trim.trail_tip
	trim.pose(0, 1.36)
	check(trim.trail_tip.is_equal_approx(tip) and trim.finish.get_shader_parameter("flex") == 0.0,
		model + ": banking leaves the fixed wing and emitter in place")
	check(trim.finish.get_shader_parameter("flap_span") == Vector4.ZERO, model + ": no second skin deflection")
	if model == "Flanker":
		check(trim.finish.get_shader_parameter("tail_span") == 4.9, "Su-35: wingtip clear of stabilator mask")
	if model == "Barak":
		barak_tail(body, trim, original_spars)
	elif model == "Kurnass":
		check(trim.finish.get_shader_parameter("rigid_tail") == true, "No shader deflection of F-4E panels")
		trim.pose(.35, 1)
		var rudder := body.get_node_or_null("Rudder") as MeshInstance3D
		check(rudder and triangles(rudder.mesh) == 420 and rudder.rotation.y > .2, "Single F-4E rudder")
		for side in ["Port", "Starboard"]:
			var tail := body.get_node_or_null(side + "Stabilator") as MeshInstance3D
			var flap := body.get_node_or_null(side + "Flap") as MeshInstance3D
			var spoiler := body.get_node_or_null(side + "Spoiler") as MeshInstance3D
			check(tail and tail.rotation.x < -.07, side + ": anhedral stabilator")
			check(flap and triangles(flap.mesh) == 258, side + ": complete F-4E flap")
			check(spoiler and triangles(spoiler.mesh) == 840, side + ": spoiler moves without fixed brackets")
		kurnass_tail(body, trim, original_spars)
	elif model == "Widow":
		check(trim.finish.get_shader_parameter("rigid_tail") == true, "No shader deflection of the V-tail")
		for side in ["Port", "Starboard"]:
			var tail := body.get_node_or_null(side + "Ruddervator") as MeshInstance3D
			var flap := body.get_node_or_null(side + "Flap") as MeshInstance3D
			check(flap and triangles(flap.mesh) == 68, side + ": complete YF-23 flap")
			check(tail and triangles(tail.mesh) == 130, side + ": complete YF-23 ruddervator")
			if not tail:
				continue
			var sign_x := -1 if side == "Port" else 1
			trim.pose(.35, 0)
			check(tail.rotation.x < -.12, side + ": V-tail pitches together")
			var light := trim.flash.get_child(int(sign_x > 0)) as Node3D
			var pin := Vector3(sign_x * 5.04, 2.51, 8.65)
			check(light.position.is_equal_approx(tail.transform * pin), side + ": beacon rides the tail")
			trim.pedals = 1.0
			trim.pose(0, 0)
			check(tail.rotation.y > .15 and tail.rotation.x * sign_x > .15,
				side + ": opposite travel produces coordinated pedal yaw")
			trim.pedals = 0.0
			trim.pose(0, 0, 220, 0)
			check(tail.rotation.y * sign_x > .15, side + ": V-tail spreads for braking")
	elif model in ["Felon", "Lightning"]:
		var lightning := model == "Lightning"
		check(trim.finish.get_shader_parameter("rigid_tail") == true, model + ": no second tail deflection")
		if not lightning:
			check(body.has_node("PortFinRudder/FelonTailLens"), "Port lens follows the fin")
		trim.pose(.35, 0, 220, 0)
		for side in ["Port", "Starboard"]:
			var tail := body.get_node_or_null(side + "Stabilator") as MeshInstance3D
			var fin := body.get_node_or_null(side + "FinRudder") as MeshInstance3D
			var sign_x := -1 if side == "Port" else 1
			check(tail and triangles(tail.mesh) == (315 if lightning else 351) and tail.rotation.x < -.15,
				side + ": all-moving stabilator pitches as a unit")
			check(fin and triangles(fin.mesh) == (106 if lightning else (242 if sign_x < 0 else 128))
				and fin.rotation.y * sign_x > .2, side + ": canted fins spread for braking")
		trim.pedals = 1.0
		trim.pose(0, 0)
		for side in ["Port", "Starboard"]:
			var fin := body.get_node_or_null(side + "FinRudder") as MeshInstance3D
			check(fin and fin.rotation.y > .2, side + ": pedal yaw drives both fins together")
		trim.pedals = 0.0
	elif model == "Raptor":
		trim.pose(.35, 0)
		for side in ["Port", "Starboard"]:
			var tail := body.get_node_or_null(side + "Stabilator") as MeshInstance3D
			check(tail and triangles(tail.mesh) == 208 and tail.rotation.x < -.15,
				side + ": all-moving F-22 stabilator pitches as a unit")
	elif model == "Warthog":
		check(trim.finish.get_shader_parameter("rigid_tail") == true, "No second A-10 tail deflection")
		trim.pose(.35, 1)
		for side in ["Port", "Starboard"]:
			var elevator := body.get_node_or_null(side + "Elevator") as MeshInstance3D
			var rudder := body.get_node_or_null(side + "FinRudder") as MeshInstance3D
			check(elevator and elevator.rotation.x < -.15 and rudder and rudder.rotation.y > .2,
				side + ": both A-10 elevators pitch together and both rudders turn together")
	else:
		check(trim.finish.get_shader_parameter("rigid_tail") != true, model + ": keep original tail animation")
	var count := triangles(body.mesh)
	if model == "Barak":
		count += triangles(jet.get_node("BarakDetails").mesh)
	elif model == "Kurnass":
		count += triangles(jet.get_node("KurnassDeck").mesh)
	for child in body.find_children("*", "MeshInstance3D", true, false):
		count += triangles(child.mesh)
	check(count == total, model + ": every original triangle drawn once")
	for side: String in ["Port", "Starboard"]:
		var wing := body.get_node(side + "Wing") if model == "Tomcat" else body
		var panel := wing.get_node_or_null(side + ROLL[model]) as MeshInstance3D
		check(panel != null, model + ": independent " + side + ROLL[model])
		if not panel:
			continue
		for i in panel.mesh.get_surface_count():
			var a := panel.mesh.surface_get_arrays(i)
			check(panel.get_active_material(i) in trim.paints and a[Mesh.ARRAY_TEX_UV].size() == a[0].size()
				and a[Mesh.ARRAY_TANGENT].size() == 4 * a[0].size(), model + ": retain paint and tangent space")
		var sign_x := -1 if side == "Port" else 1
		check(triangles(panel.mesh) == FACES[model][0 if sign_x < 0 else 1],
			model + ": complete " + side + " roll surface")
		var edge := panel.get_aabb().get_center()
		edge.z = panel.get_aabb().end.z
		trim.pose(0, 0)
		var neutral := panel.transform
		if model == "Kurnass":
			# The exported starboard aileron is already lowered. Use the actual
			# trailing vertex rather than a corner of its tilted bounding box.
			edge = panel.get_aabb().position
			for point in panel.mesh.get_faces():
				if point.z > edge.z:
					edge = point
			check(absf((neutral * edge).y) < .09, side + ": level both ailerons despite the banked source pose")
		else:
			check(neutral.is_equal_approx(Transform3D.IDENTITY), model + ": level at the original pose")
		var level := neutral * edge
		trim.pose(0, -sign_x)
		var raised := panel.transform
		for bearing in trim.controls.HINGES[model][ROLL[model]]:
			var point: Vector3 = bearing * Vector3(sign_x, 1, 1)
			check((raised * point).is_equal_approx(point), model + ": hinge stays fixed")
		check((raised * edge).y > level.y + .05 and is_equal_approx(raised.basis.determinant(), 1),
			model + ": rigid upward deflection on dropping wing")
		trim.pose(0, sign_x)
		if model == "Tomcat":
			check(panel.transform.is_equal_approx(Transform3D.IDENTITY), "Only lower wing spoilers rise")
			trim.pose(0, -sign_x, 220)
			check(wing.transform != Transform3D.IDENTITY and (panel.transform * edge).y > edge.y
				and (panel.transform * edge).y < (raised * edge).y, "Spoilers ease off during sweep")
			trim.pose(0, -sign_x, 325)
			check(wing.transform != Transform3D.IDENTITY and panel.transform.is_equal_approx(Transform3D.IDENTITY),
				"Swept spoilers stowed")
		else:
			check((panel.transform * edge).y < level.y - .05, model + ": opposing deflection")
		trim.pose(0, 0)
		check(panel.transform.is_equal_approx(neutral), model + ": no drift when level")
		var flap := panel if ROLL[model] == "Flaperon" else wing.get_node(side + "Flap") as MeshInstance3D
		trim.extension = 1
		trim.pose(0, 0, 70)
		check(flap != null and flap.rotation.x > .25, model + ": landing droop")
		if model == "Warthog":
			var outer := wing.get_node_or_null(side + "OuterFlap") as MeshInstance3D
			check(outer and outer.rotation.x > .25, "Separate droop beyond the wheel fairing")
		if flap != panel:
			check(panel.transform.is_equal_approx(neutral), model + ": roll and flap panels independent")
		trim.pose(0, 0)
	jet.free()


func drawn_points(mesh: Mesh) -> Dictionary:
	var points := {}
	for surface in mesh.get_surface_count():
		var data := mesh.surface_get_arrays(surface)
		for i in data[Mesh.ARRAY_INDEX]:
			points[data[Mesh.ARRAY_VERTEX][i]] = true
	return points


func surface_faces(mesh: Mesh, surface: int) -> Dictionary:
	var arrays := mesh.surface_get_arrays(surface)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var faces := {}
	for i in range(0, indices.size(), 3):
		faces[[points[indices[i]], points[indices[i+1]], points[indices[i+2]]]] = true
	return faces


func kurnass_tail(body: MeshInstance3D, trim: Node3D, original: Dictionary) -> void:
	var deck := body.get_node("../KurnassDeck") as MeshInstance3D
	var fixed := drawn_points(deck.mesh)
	for side in ["Port", "Starboard"]:
		var tail := body.get_node(side + "Stabilator") as MeshInstance3D
		# Painted skin and nine separate leading-edge fittings, plus the internal frame.
		check(tail.mesh.surface_get_array_index_len(0) == (1010 + 9 * 14) * 3,
			side + ": all F-4E leading-edge fittings follow the tail")
		check(tail.mesh.get_surface_count() == 2, side + ": F-4E internal frame attached")
		if tail.mesh.get_surface_count() != 2:
			continue
		var frame := surface_faces(tail.mesh, 1)
		check(frame.size() == 414, side + ": all F-4E ribs and spars")
		for face in frame:
			check(original.has(face) and not fixed.has(face[0]) and (face[0].x < 0) == (side == "Port"),
				side + ": frame removed from fixed deck and attached on the correct side")
		for pitch in [-.6, .6]:
			trim.pose(pitch, 0)
			check(tail.rotation.x * pitch < -.15, side + ": complete F-4E tail pitches both ways")


func barak_tail(body: MeshInstance3D, trim: Node3D, original: Dictionary) -> void:
	var left := body.get_node_or_null("PortStabilator") as MeshInstance3D
	var right := body.get_node_or_null("StarboardStabilator") as MeshInstance3D
	var rudder := body.get_node_or_null("Rudder") as MeshInstance3D
	check(left != null and right != null, "Barak: two independent stabilators")
	check(rudder != null, "Barak: single centerline rudder")
	if not left or not right or not rudder:
		return
	check(trim.finish.get_shader_parameter("rigid_tail") == true, "Barak: no second shader deflection")
	var details := body.get_node("../BarakDetails") as MeshInstance3D
	check(details.mesh.surface_get_array_index_len(7) == 3472 * 3, "Barak: neither spar stays in the fixed details")
	var remaining := surface_faces(details.mesh, 7)
	for tail in [left, right]:
		var spar: int = tail.mesh.get_surface_count() - 1
		var faces := surface_faces(tail.mesh, spar)
		check(tail.get_active_material(spar) == details.get_active_material(7) and faces.size() == 28,
			"Barak: original internal spar follows " + tail.name)
		for face in faces:
			check(original.has(face) and not remaining.has(face) and (face[0].x < 0) == (tail == left),
				"Barak: spar transfers once to the correct hinge")
	var fixed := drawn_points(body.mesh)
	for panel in [left,right,rudder]:
		check(triangles(panel.mesh) == (1281 if panel == rudder else 974 + 28), "Barak: complete " + panel.name)
		check(panel.get_active_material(0) == trim.finish, "Barak: retain original tail paint")
		check(not drawn_points(panel.mesh).keys().any(func(point): return fixed.has(point)), "Barak: moving surfaces do not tear welded faces")
	for bank in [-1,1]:
		trim.pose(0,bank)
		for panel in [left,right,rudder]:
			check(panel.basis.is_equal_approx(panel.basis.orthonormalized()), "Barak: no stretch or shear")
		for pin in [Vector3(0,1.1809,5.2726), Vector3(0,2.9173,6.4491)]:
			check(pin.distance_to(rudder.transform * pin) < .001, "Barak: rudder stays on the fin pins")
		check((rudder.transform * Vector3(0,2,6.4)).x * bank > .1, "Barak: rudder follows bank")
		for side in [-1,1]:
			var tail := left if side < 0 else right
			var pin := Vector3(1.066*side,-.0974,5.2681)
			var edge := Vector3(2.5*side,-.33,6.7)
			check(pin.distance_to(tail.transform * pin) < .001, "Barak: stabilator pivot fixed")
			check((edge.y - (tail.transform * edge).y)*bank*side > .1, "Barak: opposing stabilator travel")
	for pitch in [-.6, .6]:
		trim.pose(pitch, 0)
		for tail in [left, right]:
			check(tail.rotation.x * pitch < -.1, "Barak: both tails pitch together")
	trim.pedals = 1.0
	trim.pose(.32,-1.36)
	check(rudder.transform.is_equal_approx(Transform3D.IDENTITY), "Barak: opposite pedal cancels bank yaw")
	check(right.rotation.x < left.rotation.x and left.rotation.x < 0,
		"Barak: differential travel during a pitching turn")
	trim.pose(0,0)
	check(rudder.rotation.y > .1 and left.transform == Transform3D.IDENTITY and right.transform == Transform3D.IDENTITY,
		"Barak: pedals move only the rudder")
	trim.pedals = 0.0
	trim.pose(0,0)
	check(rudder.transform.is_equal_approx(Transform3D.IDENTITY), "Barak: neutral pose after a turn")
