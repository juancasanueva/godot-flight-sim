extends "res://scenery/airport/mapped_pavement.gd"
## KSFO keeps its live gates, runway circuit and field-wide lamp batch.

const CHART := Rect2(6400, 19968, 4608, 4096)
var _lit: Dictionary[StandardMaterial3D, float] = {}
var _parking: Array


func build(field: Node3D) -> void:
	var plan: Dictionary = load("res://scenery/airport/sfo/airside.json").data
	_parking = plan.stands
	_apron(field, {
		"chart_origin": Vector2.ZERO, "chart": CHART, "plan": plan,
		"pavement_texture": "res://scenery/airport/sfo/airside.png",
	})
	# The six working gate panels start at 4.04 m.
	get_node("Airside").position.y = 4.02
	field.bulbs.append_array(_lamps)
	field.colors.append_array(_tints)
	_lamps.clear()
	_tints.clear()
	setup(field, {"code": "KSFO"})

	var terminal := preload("res://scenery/airport/terminal.glb").instantiate()
	terminal.name = "Terminal"
	terminal.position.y = 4
	field.add_child(terminal)
	# Share an override across the seven groups, never across scene instances.
	var overrides := {}
	for part: MeshInstance3D in terminal.get_children():
		for i in part.mesh.get_surface_count():
			var source := part.mesh.surface_get_material(i) as StandardMaterial3D
			if not source or not source.emission_enabled:
				continue
			if not overrides.has(source):
				var lamp := source.duplicate() as StandardMaterial3D
				overrides[source] = lamp
				_lit[lamp] = lamp.emission_energy_multiplier
			part.set_surface_override_material(i, overrides[source])


func set_night(on: bool) -> void:
	for lamp in _lit:
		lamp.emission_energy_multiplier = _lit[lamp] if on else 0.0


func park(apron: Node3D) -> void:
	# Remote maintenance bays have no passenger bridges. Keep the live gate
	# poses separate so vehicles on the concourses retain their assignments.
	var stands = apron.stands
	var jets: MultiMeshInstance3D = stands._batch(self, stands._mesh, _parking.size())
	jets.name = "Remote"
	var crew = apron._fleet("RemoteService", apron.Vehicles.new().patrol(), _parking.size())
	crew.material_override = apron._paint
	for i in _parking.size():
		var s: Array = _parking[i]
		var pose := Transform3D(Basis(Vector3.UP, s[2]), Vector3(s[0], 4.04, s[1]))
		jets.multimesh.set_instance_transform(i, pose)
		jets.multimesh.set_instance_custom_data(i, stands.PAINT[i % stands.PAINT.size()])
		crew.place(i, pose.translated_local(Vector3(7, 0, -13)))
