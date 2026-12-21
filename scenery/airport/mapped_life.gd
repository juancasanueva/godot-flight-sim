extends "res://scenery/airport/airfield_life.gd"
## Place the shared aircraft and ground crew using individual surveyed lead-ins.

const HEADWAY := 120.0
const PER_STRIP := 5

var _second: Circuit


func setup(site: Dictionary) -> void:
	_ramp.name = "Apron"
	_ramp.position = Vector3(site.chart_origin.x, 4.07, site.chart_origin.y)
	add_child(_ramp)
	var buildings := load(site.terminal_model).instantiate() as Node3D
	buildings.name = "Buildings"
	_ramp.add_child(buildings)
	_paint.shader = preload("res://scenery/harbor/paint.gdshader")
	_stands = Stands.new()
	_stands.name = "Parked"
	_ramp.add_child(_stands)
	var stands: Array = site.plan.stands
	var fleet := _stands._batch(_stands, _stands._mesh, stands.size())
	var attached := stands.filter(func(s): return s[3] > 0).size()
	var bridges := _stands._batch(fleet, _stands._jetway, attached)
	bridges.name = "Bridges"
	var vans := _batch(_ramp, "Service", Vehicles.new().patrol(), stands.size(), 3200)
	var buses := _batch(_ramp, "Buses", Vehicles.new().bus(), attached, 3400)
	var gate := 0
	for i in stands.size():
		var s: Array = stands[i]
		var pose := Transform3D(Basis(Vector3.UP, s[2]), Vector3(s[0], .02, s[1]))
		var paint: Color = Stands.PAINT[i % Stands.PAINT.size()]
		fleet.multimesh.set_instance_transform(i, pose)
		fleet.multimesh.set_instance_custom_data(i, paint)
		vans.set_instance_transform(i, pose.translated_local(Vector3(7, 0, -13)))
		if s[3] > 0:
			# Anchor at the door, then extend the walkway back to the facade.
			var bridge := pose.translated_local(Vector3(-5.2, 0, -13.55 - s[3]))
			bridge = bridge.scaled_local(Vector3(1, 1, s[3] / 26.5))
			bridges.multimesh.set_instance_transform(gate, bridge)
			bridges.multimesh.set_instance_custom_data(gate, paint)
			buses.set_instance_transform(gate, pose.translated_local(Vector3(14, 0, -14)))
			gate += 1
	_circuit = Circuit.new(site.strips[1], true)
	if site.has("second_circuit"):
		_second = Circuit.new(site.strips[site.second_circuit], true)
	_spawn(site, fleet.multimesh.mesh, null, true, PER_STRIP * 2 if _second else PER_STRIP)


func advance(schedule: float, day: bool) -> void:
	if not _second:
		super(schedule, day)
		return
	for i in _flights.size():
		var jet := _flights[i]
		jet.visible = day
		if day:
			var second := i >= PER_STRIP
			var route := _second if second else _circuit
			jet.transform = route.pose(schedule + (90 if second else 60) + (i % PER_STRIP) * HEADWAY)
