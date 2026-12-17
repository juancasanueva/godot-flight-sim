extends SceneTree

const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Pack := preload("res://flight/airframe/us_pack.gd")
var failed := false


func check(ok: bool, label: String) -> void:
	if not ok:
		push_error(label)
		failed = true


func pair(group: Node3D, code: String, station: Vector3) -> void:
	var sample := Pack.item(code)
	for side in [-1, 1]:
		var part := group.get_node_or_null(code + ("Port" if side < 0 else "Starboard")) as MeshInstance3D
		check(part != null and part.mesh == sample.mesh, "Use pack artwork: " + code)
		if not part:
			continue
		var bounds := group.transform * part.transform * part.get_aabb()
		check(bounds.get_center().distance_to(station * Vector3(side, 1, 1)) < .025,
			"Center on native rail: " + part.name)
		check(part.basis.x.distance_to(Vector3.FORWARD * .1) < .003, "Keep heading and scale")
		if code == "AIM7":
			check(part.basis.x.y < 0, "Sparrow tail rises with the Tomcat pylon")
	sample.free()


func _initialize() -> void:
	var native = load("res://flight/airframe/us_native.gd")
	if not native or not native.can_instantiate():
		quit(1)
		return
	for prefix in ["Strike", "Tomcat"]:
		if not ResourceLoader.exists(Aircraft.PATHS[prefix]):
			continue
		var jet := Aircraft.create(prefix)
		var wing := jet.get_node_or_null("WingArt") as MeshInstance3D
		if not wing or not wing.mesh:
			print(prefix, ": no separate native wing artwork")
			jet.free()
			continue
		var keep := ["BodyArt", "WingArt", "RailArt", "Tanks"] if prefix == "Tomcat" else [
			"BodyArt", "PodArt", "TankLeft", "TankCenter", "TankRight"]
		var meshes := {}
		for part in keep:
			meshes[part] = jet.get_node(part).mesh
		wing.hide()
		native.fit(jet, prefix)
		var count := jet.get_child_count()
		native.fit(jet, prefix)
		check(count == jet.get_child_count(), "Repeated fits do not duplicate stations")
		for part in keep:
			check(jet.get_node(part).mesh == meshes[part], "Keep native " + part)
		if not Pack.available():
			check(jet.get_node("WingArt") == wing and not jet.has_node("Sparrows"), "Native fallback")
		elif prefix == "Strike":
			var group := jet.get_node("WingArt") as Node3D
			check(not group is MeshInstance3D and not group.visible and group.get_child_count() == 4,
				"Replace the complete Strike wing set without changing its visibility")
			pair(group, "AIM9X", Vector3(2.50, .36, 1.26))
			pair(group, "AIM120", Vector3(3.26, .36, 1.15))
		else:
			var group := jet.get_node_or_null("Sparrows") as Node3D
			check(group != null and not group.visible and group.get_child_count() == 2,
				"Tomcat has one optional pair, hidden until selected")
			if group:
				pair(group, "AIM7", Vector3(3.26, -.36, 1.20))
		print(prefix, ": checked ", "pack fit" if Pack.available() else "native fallback")
		jet.free()
	quit(1 if failed else 0)
