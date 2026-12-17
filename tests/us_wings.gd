extends SceneTree

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Pack := preload("res://flight/airframe/us_pack.gd")
const Trim := preload("res://flight/airframe/trim.gd")
const PARTS := ["OuterA", "OuterB", "MidA", "MidB", "InnerA", "InnerB"]
const CODES := ["AIM9X", "AIM120", "AIM7", "AGM88", "AGM65", "GBU24"]
const EAGLE_PARTS := PARTS + ["InnerAim7", "InnerAgm88"]
const EAGLE_CODES := ["AIM9X", "AIM120", "AIM9X", "AIM120", "AGM65", "GBU24", "AIM7", "AGM88"]
const EAGLE_PYLONS := "res://models/local/eagle_pylons.glb"
const FALCON_PYLONS := "res://models/local/falcon_pylons.glb"
const BLK52_PYLONS := "res://models/local/falcon_blk52_pylons.glb"
const BLK52_PODS := "res://models/local/falcon_blk52_pods.glb"
const HORNET_PYLONS := "res://models/local/hornet_pylons.glb"
var wings = load("res://flight/airframe/us_wings.gd")
var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func _initialize() -> void:
	if not wings or not wings.can_instantiate():
		quit(1)
		return
	if OS.get_environment("BAY_REQUIRE_EAGLE_PYLONS") == "1":
		check(ResourceLoader.exists(Aircraft.EAGLE) and Pack.available() and ResourceLoader.exists(EAGLE_PYLONS),
			"Install the Eagle II, its original pylons and the US pack")
	if OS.get_environment("BAY_REQUIRE_FALCON_PYLONS") == "1":
		check(ResourceLoader.exists(Aircraft.LOCAL) and Pack.available() and ResourceLoader.exists(FALCON_PYLONS),
			"Install the local Falcon, its original pylons and the US pack")
	if OS.get_environment("BAY_REQUIRE_BLK52_PYLONS") == "1":
		check(ResourceLoader.exists(Aircraft.LOCAL) and Pack.available() and ResourceLoader.exists(BLK52_PYLONS),
			"Install the local Falcon, Block 52 pylons and the US pack")
	if OS.get_environment("BAY_REQUIRE_BLK52_PODS") == "1":
		check(ResourceLoader.exists(BLK52_PODS) and ResourceLoader.exists(BLK52_PYLONS)
			and ResourceLoader.exists(Aircraft.LOCAL) and Pack.available(), "Install both Block 52 pods")
	if OS.get_environment("BAY_REQUIRE_HORNET_PYLONS") == "1":
		check(ResourceLoader.exists(Aircraft.HORNET) and Pack.available() and ResourceLoader.exists(HORNET_PYLONS),
			"Install the Hornet, its original pylons and the US pack")
	_exercise("Falcon", "res://models/jet.glb")
	for prefix in ["Falcon", "Hornet", "Eagle"]:
		if ResourceLoader.exists(Aircraft.PATHS[prefix]):
			_exercise(prefix, Aircraft.PATHS[prefix])
	quit(1 if failed else 0)


func _exercise(prefix: String, path: String) -> void:
	var jet := (load(path) as PackedScene).instantiate() as Node3D
	var count := jet.get_child_count()
	wings.fit(jet, prefix)
	wings.fit(jet, prefix)
	if not Pack.available():
		wings.pose(jet, Trim.FOLD_PIVOT, 0, 0)
		check(jet.get_child_count() == count, "Leave the original jet intact: " + path)
		jet.free()
		return
	var eagle := prefix == "Eagle" and (ResourceLoader.exists(EAGLE_PYLONS) or OS.get_environment("BAY_REQUIRE_EAGLE_PYLONS") == "1")
	var block52 := path == Aircraft.LOCAL and ResourceLoader.exists(BLK52_PYLONS)
	if block52:
		_block52(jet, count)
		jet.free()
		return
	var parts := EAGLE_PARTS if prefix == "Eagle" else PARTS
	var codes := EAGLE_CODES if prefix == "Eagle" else CODES
	check(jet.get_child_count() == count + parts.size() + int(eagle), "Fit once: " + path)
	if eagle:
		_eagle_pylons(jet)
	for i in parts.size():
		var pair := jet.get_node_or_null(parts[i]) as Node3D
		var label: String = path + " " + parts[i]
		if not pair or pair.visible or pair.get_child_count() != 2:
			check(false, "Expected a hidden pair: " + label)
			continue
		var port := pair.get_node("Port") as Node3D
		var starboard := pair.get_node("Starboard") as Node3D
		var left := port.get_node(codes[i]) as MeshInstance3D
		var right := starboard.get_node(codes[i]) as MeshInstance3D
		var center := starboard.transform * right.position
		check(left.mesh == right.mesh and center.x > 2 and
			(port.transform * left.position).is_equal_approx(center * Vector3(-1, 1, 1)), label)
		if eagle:
			check(not starboard.has_node("Pylon") and not port.has_node("Pylon"), "No duplicated pylons: " + label)
			var stations := [Vector3(3.335,.077,1.10), Vector3(3.387,.077,.8),
				Vector3(2.533,.077,1.10), Vector3(2.481,.077,.8),
				Vector3(2.934,-.379,1.4), Vector3(2.934,-.445,1),
				Vector3(2.934,-.377,1.2), Vector3(2.934,-.379,1.2)]
			check(center.distance_to(stations[i]) < .001, "Eagle rail contact: " + label)
			var roll := PI / 2 if i < 2 else (-PI / 2 if i < 4 else 0.0)
			check(is_equal_approx(starboard.rotation.z, roll) and is_equal_approx(port.rotation.z, -roll),
				"Mirrored Eagle mounts: " + label)
		elif i < 2 and prefix != "Eagle":
			var edge := 6.52 if prefix == "Hornet" else (4.98 if jet.has_node("jet") else 4.70)
			check(center.x > edge and center.x < edge + .16, "Outside the tip rail: " + label)
			if prefix == "Hornet":
				for mount in [port, starboard]:
					_check_tip(jet.get_node("HornetBody"), mount, mount.get_node(CODES[i]), 6.4)
		else:
			check(starboard.has_node("Pylon") and port.has_node("Pylon"), "Pylons: " + label)
			if path == Aircraft.LOCAL and (ResourceLoader.exists(FALCON_PYLONS) or OS.get_environment("BAY_REQUIRE_FALCON_PYLONS") == "1"):
				for mount in [port, starboard]:
					_falcon_pylon(jet, mount, i)
			if prefix == "Hornet":
				check(center.x < Trim.FOLD_PIVOT.x, "Inboard of hinge: " + label)
				if ResourceLoader.exists(HORNET_PYLONS) or OS.get_environment("BAY_REQUIRE_HORNET_PYLONS") == "1":
					for mount in [port, starboard]:
						_original_pylon(jet, mount, i)
			if jet.has_node("jet"):
				check(center.x > 2.95, "Clear of bundled travel tanks: " + label)
		if prefix == "Hornet" or jet.has_node("jet"):
			_motion(jet, pair, prefix == "Hornet" and i < 2)
	jet.free()


func _eagle_pylons(jet: Node3D) -> void:
	var rails := jet.get_node_or_null("EaglePylons") as MeshInstance3D
	if not rails:
		check(false, "Missing shared Eagle saddle and side rails")
		return
	check(not rails.visible and rails.mesh.get_surface_count() == 2, "Two original Eagle materials, initially clean")
	check(rails.mesh.get_faces().size() == 43190 * 3, "Two original pylons and four launchers")
	var bounds := rails.transform * rails.mesh.get_aabb()
	check(bounds.position.distance_to(Vector3(-3.275954, -.210436, -.285611)) < .001
		and bounds.end.distance_to(Vector3(3.276094, .375454, 4.411070)) < .001,
		"Original Eagle hardware stays aligned with both wings")
	for i in rails.mesh.get_surface_count():
		var paint := rails.mesh.surface_get_material(i) as StandardMaterial3D
		check(paint and paint.albedo_texture and paint.normal_texture, "Original Eagle mount paint and normals")
	var selection := preload("res://flight/director/loadout.gd").new()
	selection.preview(jet)
	for i in EAGLE_PARTS.size():
		selection.toggle(i, jet)
		check(rails.visible, "Show shared pylons for " + EAGLE_PARTS[i])
		selection.toggle(i, jet)
		check(not rails.visible, "Remove pylons with last pair")
	selection.toggle(0, jet)
	selection.toggle(3, jet)
	selection.toggle(0, jet)
	check(rails.visible, "One pair still needs the saddle")
	selection.toggle(EAGLE_PARTS.size(), jet)
	check(not rails.visible, "Clean hides the Eagle assembly")


func _check_tip(skin: MeshInstance3D, mount: Node3D, store: MeshInstance3D, rail_x: float) -> void:
	var rail_end := -INF
	var local := mount.transform.affine_inverse()
	var side := signf(mount.position.x)
	for vertex in skin.mesh.get_faces():
		var point := skin.transform * vertex
		if point.x * side > rail_x:
			rail_end = maxf(rail_end, (local * point).z)
	var tail := -INF
	for vertex in store.mesh.get_faces():
		tail = maxf(tail, (store.transform * vertex).z)
	check(absf(tail - rail_end) < .001, "Tail flush with wingtip rail: " + str(skin.name, " ", mount.name, " ", store.name))


func _block52(jet: Node3D, count: int) -> void:
	var skin := jet.get_node("FalconBody") as MeshInstance3D
	var selection := preload("res://flight/director/loadout.gd").new()
	selection.preview(jet)
	var parts: Array = selection.kit.parts
	var equipped := ResourceLoader.exists(BLK52_PODS)
	var expected := 14 if equipped else 12
	check(jet.get_child_count() == count + expected and parts.size() == expected, "Fit Block 52 artwork once")
	if parts.size() != expected:
		return
	if equipped:
		for i in 2:
			var pod := jet.get_node(parts[12 + i]) as MeshInstance3D
			var triangles := 9401 if i == 0 else 14836
			var pivot := Vector3(-.60, -.71, -2.25) if i == 0 else Vector3(.58, -.70, -2.11)
			check(pod and not pod.visible and pod.position.distance_to(pivot) < .001
				and pod.mesh.get_faces().size() == 3 * triangles, "Original pod and mount: " + parts[12 + i])
	var codes := ["AIM9X", "AIM120", "AIM9X", "AIM120", "AIM7", "GBU24", "AGM88", "AGM65",
		"Tank", "GBU24", "AGM88", "AGM65"]
	var drops := [0, 0, .064, .111, .1215, .265, .130, .147, 0, .537, .402, .419]
	var axis := Basis(Vector3.RIGHT, -deg_to_rad(2.5))
	for i in codes.size():
		var pair := jet.get_node(parts[i]) as Node3D
		check(not pair.visible and pair.get_child_count() == 2, "Clean pair: " + parts[i])
		for side in [-1, 1]:
			var mount := pair.get_node("Port" if side < 0 else "Starboard") as Node3D
			var store := mount.get_node_or_null(codes[i]) as MeshInstance3D
			var label := str(parts[i], " ", mount.name)
			check(store != null, "Station artwork: " + label)
			if not store:
				continue
			if i < 2:
				check(mount.has_node("Shoe") and absf((mount.transform * store.position).x) > 4.7, "Tip: " + label)
				_check_tip(skin, mount, store, 4.52)
				continue
			var pylon := mount.get_node("Pylon") as MeshInstance3D
			var triangles := 3107 if i < 5 else (10237 if i < 8 else 3709)
			check(pylon.mesh.get_faces().size() == 3 * triangles and not pylon.material_override,
				"Complete Block 52 pylon: " + label)
			for surface in pylon.mesh.get_surface_count():
				var paint := pylon.mesh.surface_get_material(surface) as StandardMaterial3D
				check(paint and paint.albedo_texture, "Original paint: " + label)
			var pivot := Vector3(4.056, -.4107, 2.101925) if i < 5 else Vector3(3.094, -.6786, 1.572)
			if i >= 8:
				pivot = Vector3(1.845, -.429, 1.043)
			pivot.x *= side
			check(mount.position.distance_to(pivot) < .001, "Donor position: " + label)
			var adapter := mount.get_node_or_null("Adapter") as MeshInstance3D
			check((adapter != null) == (i > 8), "Extra adapter only on inner weapons: " + label)
			if adapter:
				var middle := jet.get_node("MiddleGbu24/" + str(mount.name) + "/Pylon") as MeshInstance3D
				check(adapter.position.distance_to(Vector3(0, -.264544, .176707)) < .001 and
					adapter.basis.is_equal_approx(Basis.IDENTITY), "Inner adapter position: " + label)
				var matched := false
				for surface in middle.mesh.get_surface_count():
					var source := middle.mesh.surface_get_arrays(surface)
					if source[Mesh.ARRAY_INDEX].size() == 5679 * 3:
						var copy := adapter.mesh.surface_get_arrays(0)
						matched = (copy[Mesh.ARRAY_VERTEX] == source[Mesh.ARRAY_VERTEX]
							and copy[Mesh.ARRAY_INDEX] == source[Mesh.ARRAY_INDEX]
							and adapter.mesh.surface_get_material(0) == middle.mesh.surface_get_material(surface))
				check(matched and adapter.mesh.get_surface_count() == 1, "Only the middle launcher: " + label)
			if i == 8:
				var bounds := (mount.transform * store.transform) * store.get_aabb()
				check(store.mesh.get_faces().size() == 12865 * 3 and
					bounds.get_center().distance_to(Vector3(side * 1.845, -.7915, .01632)) < .002,
					"Unshifted original tank: " + label)
			else:
				var offset := axis.inverse() * store.position
				var forward := .781 if i < 5 else (.865 if i < 8 else .70)
				check(store.basis.x.normalized().distance_to(axis * Vector3.FORWARD) < .001 and
					offset.distance_to(Vector3(0, -drops[i], -forward)) < .001,
					"Rail clearance and forward shift: " + label)


func _falcon_pylon(jet: Node3D, mount: Node3D, index: int) -> void:
	var pylon := mount.get_node("Pylon") as MeshInstance3D
	var weapon := mount.get_node(CODES[index]) as MeshInstance3D
	var label := str(PARTS[index], " ", mount.name)
	var vertices := {}
	for vertex in pylon.mesh.get_faces():
		vertices[vertex] = true
	check(vertices.size() == 122 and pylon.get_aabb().size.z > 2.62, "Complete Falcon rail: " + label)
	# A landmark at the launcher nose checks the placement and the paint mapping together.
	var arrays := pylon.mesh.surface_get_arrays(0)
	var uvs = arrays[Mesh.ARRAY_TEX_UV]
	var expected_tip := Vector3(3.98953, -.44029, .31172) if index < 4 else Vector3(3.04418, -.44732, -.29998)
	expected_tip.x *= signf(mount.position.x)
	var expected_uv := Vector2(.25146, .90576 if index < 4 else .96631)
	var matched := false
	if uvs != null:
		for i in uvs.size():
			var point: Vector3 = mount.transform * pylon.transform * arrays[Mesh.ARRAY_VERTEX][i]
			if point.distance_to(expected_tip) < .001 and uvs[i].distance_to(expected_uv) < .001:
				matched = true
				break
	check(matched, "Original Falcon launcher nose and UV: " + label)
	var skin := jet.get_node("FalconBody") as MeshInstance3D
	check(pylon.material_override == skin.mesh.surface_get_material(0) and pylon.material_override != null,
		"Falcon paint atlas: " + label)
	var contact := Vector3(3.9833, -.4303, 1.7069) if index < 4 else Vector3(3.038, -.4373, 1.0952)
	contact.x *= signf(mount.position.x)
	check(mount.position.distance_to(contact) < .001, "Original Falcon station: " + label)
	var axis := weapon.basis.x.normalized()
	check(axis.distance_to(Vector3(0, -.05234, -.99863)) < .001, "Follow rail pitch: " + label)
	var drop: float = [.121, .137, .148, .277][index - 2]
	var expected := Vector3(0, -.99863, .05234) * drop
	check(weapon.position.distance_to(expected) < .001, "Seated below the Falcon guide strips: " + label)


func _original_pylon(jet: Node3D, mount: Node3D, index: int) -> void:
	var pylon := mount.get_node("Pylon") as MeshInstance3D
	var weapon := mount.get_node(CODES[index]) as MeshInstance3D
	var skin := jet.get_node("HornetBody") as MeshInstance3D
	var bounds := (mount.transform * pylon.transform) * pylon.get_aabb()
	var label := str(PARTS[index], " ", mount.name)
	var vertices := {}
	for vertex in pylon.mesh.get_faces():
		vertices[vertex] = true
	check(vertices.size() == 424, "Complete source pylon assembly: " + label)
	check(bounds.size.z > 3.3 and bounds.size.y > .74,
		"Original saddle and fittings: " + label)
	check(pylon.material_override == skin.mesh.surface_get_material(0) and pylon.material_override != null,
		"Hornet paint atlas: " + label)
	var contact := Vector3(3.475, -.099, .949) if index < 4 else Vector3(2.296, -.059, .738)
	contact.x *= signf(mount.position.x)
	var axis := weapon.basis.x.normalized()
	var delta := contact - (mount.transform * weapon.position)
	var clearance: float = delta.slide(axis).length() - wings.RADII[index]
	check(clearance >= 0 and clearance < .035 and absf(delta.dot(axis)) < .41, "Seated on rail: " + label)


func _motion(jet: Node3D, pair: Node3D, moving_tip: bool) -> void:
	for side in [-1, 1]:
		var mount := pair.get_node("Port" if side < 0 else "Starboard") as Node3D
		var rest := mount.transform
		var pivot := Vector3(side * Trim.FOLD_PIVOT.x, Trim.FOLD_PIVOT.y, 0)
		var angle := deg_to_rad(95) if jet.has_node("HornetBody") else 0.0
		var rotation := Basis(Vector3.BACK, side * angle if moving_tip else 0.0)
		for repeat in 2:
			wings.pose(jet, Trim.FOLD_PIVOT, angle, 0)
			check(mount.position.is_equal_approx(pivot + rotation * (rest.origin - pivot)) and
				mount.basis.is_equal_approx(rotation * rest.basis), "Absolute wing fold")
		wings.pose(jet, Trim.FOLD_PIVOT, 0, .039)
		check(mount.position.y > rest.origin.y, "Stay attached while banking")
		wings.pose(jet, Trim.FOLD_PIVOT, 0, 0)
		check(mount.transform.is_equal_approx(rest), "Return to rest")
