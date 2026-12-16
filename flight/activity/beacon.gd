extends Node3D
## A dotted ring always faces the player. A smaller muted ring previews the next gate.
var rings: Array[MultiMeshInstance3D] = []

func _ready() -> void:
	for i in 2:
		var dots := MultiMesh.new()
		dots.transform_format = MultiMesh.TRANSFORM_3D
		var segment := BoxMesh.new()
		segment.size = Vector3(15,4,4) if i == 0 else Vector3(8,3,3)
		var paint := StandardMaterial3D.new()
		paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		paint.albedo_color = Color("ffc364") if i == 0 else Color("8fd4da")
		paint.emission_enabled = true
		paint.emission = paint.albedo_color
		paint.emission_energy_multiplier = 1.55
		segment.material = paint
		dots.mesh = segment
		dots.instance_count = 52
		for j in dots.instance_count:
			var spin := Basis(Vector3.BACK,TAU*j/dots.instance_count)
			dots.set_instance_transform(j,Transform3D(spin,spin.y*185.0))
		var ring := MultiMeshInstance3D.new()
		ring.multimesh = dots
		ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(ring)
		rings.append(ring)
		ring.hide()

func refresh(book: RefCounted, eye: Vector3) -> void:
	var gates: Array = book.points()
	for i in rings.size():
		var ring := rings[i]
		ring.visible = book.gate+i < gates.size()
		if ring.visible:
			ring.position = gates[book.gate+i]
			if Vector2(eye.x-ring.position.x,eye.z-ring.position.z).length() > 0.01:
				ring.look_at(eye,Vector3.UP)
