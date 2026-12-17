extends "res://tests/lighting.gd"
## Check the MiG's three native pairs even without the optional airframe.
const Fleet := preload("res://flight/director/fleet.gd")
const Stores := preload("res://flight/airframe/flanker_stores.gd")
const AIRFRAME := "res://models/local/fulcrum.glb"
const PARTS := ["R73", "R77M", "R77", "RVV", "R27R", "R33", "Kh29", "LASM"]
# Forward edge of each flat rail underside, measured on the source model.
const RAILS := [
	Vector3(3.8356, -.5423, 2.3261),
	Vector3(3.1620, -.4313, 1.8190),
	Vector3(2.4123, -.4065, 1.1486),
]
const RADII := [.085, .105, .105, .105, .103, .185, .190, .180]

class Profile extends Node:
	const LIVERIES := preload("res://flight/effects.gd").LIVERIES
	var effects := self
	var settings := {"values": {7: 0}}
	var trim := {"airframe": "Falcon"}
	var livery := 0

	func set_livery(index: int) -> void:
		livery = index


func model(name: String) -> Node3D:
	var jet := Node3D.new()
	var body := Node3D.new()
	body.name = name + "Body"
	jet.add_child(body)
	Stores.fit(jet)
	if not ResourceLoader.exists(Stores.PACK):
		var selection := Fleet.Loadout.new()
		selection.preview(jet)
		check(not selection.available, "Missing pack keeps the original hangar")
		check(OS.get_environment("BAY_REQUIRE_STORES") != "1", "Install the local Russian pack")
		for part in PARTS:
			var placeholder := Node3D.new()
			placeholder.name = part
			jet.add_child(placeholder)
	return jet


func inspect(jet: Node3D, mask: int) -> void:
	for i in PARTS.size():
		check(jet.get_node(PARTS[i]).visible == bool(mask & (1 << i)), "%s: mask %d" % [PARTS[i], mask])


func faces(part: MeshInstance3D) -> PackedVector3Array:
	return part.transform * part.mesh.get_faces()


func contact(rail: PackedVector3Array, store: MeshInstance3D) -> bool:
	var mesh := faces(store)
	for i in range(0, rail.size(), 3):
		if absf(rail[i].x - store.position.x) > .25:
			continue
		var bounds := AABB(rail[i], Vector3.ZERO).expand(rail[i+1]).expand(rail[i+2]).grow(.0001)
		for j in range(0, mesh.size(), 3):
			if not bounds.intersects(AABB(mesh[j], Vector3.ZERO).expand(mesh[j+1]).expand(mesh[j+2])):
				continue
			# Either triangle can pierce the other. Ignore contact away from this pylon.
			for edge in 3:
				var next := (edge + 1) % 3
				var hit = Geometry3D.segment_intersects_triangle(
					rail[i+edge], rail[i+next], mesh[j], mesh[j+1], mesh[j+2])
				if hit != null and absf(hit.x - store.position.x) < .1:
					return true
				hit = Geometry3D.segment_intersects_triangle(
					mesh[j+edge], mesh[j+next], rail[i], rail[i+1], rail[i+2])
				if hit != null and absf(hit.x - store.position.x) < .1:
					return true
	return false


func placement(jet: Node3D, flanker: Node3D) -> void:
	var slope := tan(deg_to_rad(2.5))
	var nose := Vector3(0, -slope, -1).normalized() * .1
	var pylons: Array[PackedVector3Array] = []
	if ResourceLoader.exists(AIRFRAME):
		var raw := (load(AIRFRAME) as PackedScene).instantiate()
		# The outer pylons are part of the wing mesh; the rest share a second mesh.
		for part in ["FulcrumBody", "FulcrumRails"]:
			var source := raw.get_node_or_null(part) as MeshInstance3D
			check(source != null, "Installed pylon mesh: " + part)
			if source:
				pylons.append(faces(source))
		raw.free()
	for i in PARTS.size():
		var pair := jet.get_node(PARTS[i])
		var rail: Vector3 = RAILS[mini(i >> 1, 2)]
		check(pair.get_child_count() == 2, "One store per wing")
		for side in [-1, 1]:
			var path := "Port" if side < 0 else "Starboard"
			var store := pair.get_node(path) as MeshInstance3D
			check(store.mesh == flanker.get_node(PARTS[i] + "/" + path).mesh, "Same mesh as Su-35")
			check(store.has_node("Glass") == (i in [0, 6]), "Shared seeker glass")
			check(absf(store.position.x - rail.x * side) < .001, "Centered across the pylon")
			var offset := store.position.z - rail.z
			check(offset > .75 and offset < .96, "Centered along the rail")
			check(store.basis.x.is_equal_approx(nose),
				"Pack at 1:10, nose parallel to the 2.5 degree rail")
			var height := rail.y + offset * slope - store.position.y
			check(height <= RADII[i] and height > RADII[i] - .008, PARTS[i] + " touches the rail")
			if pylons.size() == 2:
				check(contact(pylons[0 if i < 2 else 1], store), "%s %s: pylon contact" % [PARTS[i], path])


func test() -> void:
	game = Profile.new()
	var fleet := Fleet.new()
	fleet.path = "user://fulcrum-test-%d.json" % Time.get_ticks_usec()
	var preview := model("Fulcrum")
	var flight := model("Fulcrum")
	var flanker := model("Flanker")
	check(fleet.remember_artwork(33, 6, 85), "Save a legacy Flanker selection")
	fleet.restore(game)
	var selection := fleet.loadout()
	selection.preview(preview)
	check(selection.available and selection.kit.name == "Fulcrum", "MiG-29 has its own loadout")
	if selection.available:
		if ResourceLoader.exists(Stores.PACK):
			placement(preview, flanker)
		check(selection.kit.shortcuts == Stores.KIT.shortcuts, "Keep Russian pack shortcuts")
		inspect(preview, 0)
		for i in PARTS.size():
			selection.toggle(i, preview)
			var others := 0 if i < 2 else (2 if i < 4 else 10)
			inspect(preview, others | (1 << i))
		selection.apply(flight)
		inspect(flight, 138)
		selection.preview(flanker)
		inspect(flanker, 85)
		selection.preview(preview)
		inspect(preview, 138)
		check(fleet.remember_artwork(33, 6, 85, selection.masks), "Save both Russian selections")
		check(fleet.remember_paint("Flanker", 1), "Repaint without resetting stores")
		fleet.restore(game)
		selection = fleet.loadout()
		selection.preview(preview)
		inspect(preview, 138)
		selection.toggle(7, preview)
		inspect(preview, 10)
		selection.toggle(PARTS.size(), preview)
		inspect(preview, 0)
		check(fleet.remember_artwork(33, 6, 85, selection.masks), "Save a clean MiG")
		var saved = JSON.parse_string(FileAccess.get_file_as_string(fleet.path))
		check(not saved.has("fulcrum_artwork") and saved.flanker_artwork == 85, "Clear only MiG")
		for invalid in [3, 12, 48, 80, 192, 256, -1, 1.5, "1"]:
			saved.fulcrum_artwork = invalid
			var file := FileAccess.open(fleet.path, FileAccess.WRITE)
			file.store_string(JSON.stringify(saved))
			file.close()
			fleet.restore(game)
			check(fleet.loadout().masks.Fulcrum == 0 and fleet.flanker_artwork == 85
				and fleet.artwork == 33 and fleet.tomcat_artwork == 6, "Ignore invalid MiG selection")
	DirAccess.remove_absolute(fleet.path)
	for node in [preview, flight, flanker, game, screen]:
		node.free()
	print("Fulcrum loadout: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
