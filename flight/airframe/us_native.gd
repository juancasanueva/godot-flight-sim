extends RefCounted
## Upgrade only the stations with less detailed artwork in the aircraft GLB.
const Pack := preload("res://flight/airframe/us_pack.gd")


static func fit(jet: Node3D, prefix: String) -> void:
	if prefix not in ["Strike", "Tomcat"] or not jet.has_node(prefix + "Body"):
		return
	var wing := jet.get_node_or_null("WingArt") as MeshInstance3D
	if not wing or not wing.mesh or jet.has_node("Sparrows") or not Pack.available():
		return

	var group := Node3D.new()
	if prefix == "Strike":
		# The four missiles share one mesh; their rails are part of StrikeBody.
		group.name = wing.name
		group.visible = wing.visible
		_pair(group, "AIM9X", Vector3(2.49, .36, 1.26))
		_pair(group, "AIM120", Vector3(3.275, .36, 1.15))
		wing.free()
	else:
		# Keep the Tomcat's Phoenix set. The slimmer Sparrow sits closer to
		# the same pylon, which rises about 2 cm per metre towards the tail.
		group.name = "Sparrows"
		group.hide()
		_pair(group, "AIM7", Vector3(3.255, -.36, 1.20), -.02)
	jet.add_child(group)


static func _pair(group: Node3D, code: String, station: Vector3, pitch := 0.0) -> void:
	for side in [-1, 1]:
		var part := Pack.item(code)
		part.name = code + ("Port" if side < 0 else "Starboard")
		part.position = station * Vector3(side, 1, 1)
		part.basis = Basis(Vector3.RIGHT, pitch) * part.basis
		group.add_child(part)
