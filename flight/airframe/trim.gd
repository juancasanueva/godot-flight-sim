extends Node3D
## Visual-only details on the Pacific Haze mesh, in airframe coordinates.

var gear := Node3D.new()
var flash := Node3D.new()
var mist := Node3D.new()
var port: MeshInstance3D
var starboard: MeshInstance3D
var vapor := ShaderMaterial.new()
var clock := 0.0
var extension := 0.0
var finish := ShaderMaterial.new()
var joints := ShaderMaterial.new()
var glass := ShaderMaterial.new()
var tabs: Array[MeshInstance3D] = []
var tails: Array[MeshInstance3D] = []
var wings: Array[MeshInstance3D] = []
var tip_flashes: Array[MeshInstance3D] = []
var rest_height: Dictionary[Node3D, float] = {}
var sky: Node3D
var pilot: Node3D
var helmet: Node3D
var elapsed := 0.0
var squat := 0.0

func _ready() -> void:
	var jet := get_node("../..")
	pilot = jet.get_node("Pilot")
	helmet = jet.get_node("Helmet")
	helmet.reparent(pilot)
	finish.shader = preload("res://flight/airframe/finish.gdshader")
	joints.shader = preload("res://flight/airframe/surfaces.gdshader")
	glass.shader = preload("res://flight/airframe/bubble.gdshader")
	for name in ["jet", "PortTail", "StarboardTail", "PortTab", "StarboardTab", "PortWing", "StarboardWing"]:
		var part := jet.get_node(name) as MeshInstance3D
		if name.ends_with("Tab"):
			part.rotation_order = EULER_ORDER_ZXY
			tabs.append(part)
		elif name.ends_with("Tail"):
			tails.append(part)
		elif name.ends_with("Wing"):
			wings.append(part)
		for i in part.mesh.get_surface_count():
			var paint := part.mesh.surface_get_material(i) as StandardMaterial3D
			if paint.resource_name == "Pacific haze":
				finish.set_shader_parameter("livery", paint.albedo_texture)
				finish.set_shader_parameter("wear", paint.roughness_texture)
				finish.set_shader_parameter("rivets", paint.normal_texture)
				part.set_surface_override_material(i, finish)
			elif name == "jet" and paint.resource_name == "Joints":
				joints.set_shader_parameter("tint", paint.albedo_color)
				part.set_surface_override_material(i, joints)
			elif paint.resource_name == "Amber smoke":
				part.set_surface_override_material(i, glass)
	add_child(gear)
	gear.visible = false
	add_child(flash)
	add_child(mist)
	mist.visible = false
	vapor.shader = preload("res://flight/airframe/mist.gdshader")
	port = beacon(self, Vector3(-4.93,0.045,1.82), Color("ff2115"), 0.96)
	starboard = beacon(self, Vector3(4.93,0.045,1.82), Color("17ff94"), 0.96)
	beacon(flash, Vector3(0,3.37,5.86), Color("ff2612"), 1.82)
	for label in ["Nose", "Port", "Starboard"]:
		var leg := preload("res://flight/airframe/rig.gd").new()
		gear.add_child(leg)
		leg.attach(jet, self, label)
	for part in jet.get_children():
		if part is MeshInstance3D or part == get_parent():
			rest_height[part as Node3D] = part.position.y
	for side in [-1,1]:
		tip_flashes.append(beacon(flash, Vector3(4.91*side,0.06,3.65), Color("dbefff"), 1.47))
		var veil := piece(mist, preload("res://flight/airframe/airflow.gd").wing(side), Vector3.ZERO, vapor)
		veil.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func environment(weather: Node3D, bay: Node3D) -> void:
	sky = weather
	for material in [glass, finish]:
		material.set_shader_parameter("field", sky.atmosphere.get_shader_parameter("field"))
	glass.set_shader_parameter("bay", bay.BAY)
	glass.set_shader_parameter("south", preload("res://scenery/airport/peninsula.jpg"))
	glass.set_shader_parameter("gate_uv", bay.GATE_UV)
	glass.set_shader_parameter("map_span", bay.SPAN)


func animate(plane: RefCounted, dt: float) -> void:
	if sky:
		finish.set_shader_parameter("sun", sky.direction)
		finish.set_shader_parameter("cloud_time", sky.drift)
		glass.set_shader_parameter("sun", sky.direction)
		glass.set_shader_parameter("drift", sky.drift)
		glass.set_shader_parameter("storm", sky.storm)
		glass.set_shader_parameter("night", sky.night_amount)

	elapsed += dt
	var lean := clampf(plane.roll, -1.0, 1.0)
	var follow := 1.0 - exp(-5.0 * dt)
	pilot.rotation.z = lerpf(pilot.rotation.z, 0.076 * lean, follow)
	pilot.rotation.x = 0.017 * sin(elapsed * 1.8)
	helmet.rotation.y = lerpf(helmet.rotation.y, 0.48 * lean + 0.12 * sin(elapsed * 1.1), follow)
	helmet.rotation.x = -0.22 * plane.pitch + 0.045 * sin(elapsed * 2.2)

	# Let the shell settle on the tires without changing the flight transform.
	const Runway := preload("res://flight/runway.gd")
	var contact: bool = extension == 1.0 and plane.position.y <= Runway.FLOOR + 0.01 \
		and Runway.Field.runway(plane.position) >= 0
	var load_height := 0.105 - 0.036 * smoothstep(0, 85, plane.speed) if contact else 0.0
	if not contact and squat == 0.0 and extension == 0.0:
		return
	squat = lerpf(squat, load_height, 1.0 - exp(-12.0 * dt))
	if squat < 0.0001:
		squat = 0.0
	for part in rest_height:
		part.position.y = rest_height[part] - squat
	for leg in gear.get_children():
		leg.roll(dt, plane.speed, contact, squat)


func pose(pitch: float, bank: float) -> void:
	# Pose directly from arcade attitude so replays don't need an animation clock.
	var rudder := 0.46 * clampf(bank, -1.0, 1.0)
	finish.set_shader_parameter("rudder", rudder)
	joints.set_shader_parameter("rudder", rudder)
	var flex := 0.039 * smoothstep(0.0, 1.36, absf(bank))
	vapor.set_shader_parameter("flex", flex)
	for i in wings.size():
		var side := signf(wings[i].position.x)
		wings[i].rotation.z = side * flex
		tabs[i].rotation = Vector3(side * clampf(bank, -1.0, 1.0) * 0.47, 0, side * flex)
		tip_flashes[i].position.y = 0.06 + flex * (4.91 - 1.54)
	port.position.y = 0.045 + flex * (4.93 - 1.54)
	starboard.position.y = port.position.y
	for part in tails:
		part.rotation.x = clampf(pitch, -0.6, 0.6) * 0.55


func piece(parent: Node3D, shape: Mesh, point: Vector3, paint: Material) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.mesh = shape
	part.material_override = paint
	part.position = point
	parent.add_child(part)
	return part

func beacon(parent: Node3D, point: Vector3, tint: Color, size: float) -> MeshInstance3D:
	var glow := ShaderMaterial.new()
	glow.shader = preload("res://flight/airframe/light.gdshader")
	glow.set_shader_parameter("tint", tint)
	var shape := QuadMesh.new()
	shape.size = Vector2.ONE * size
	var light := piece(parent, shape, point, glow)
	light.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return light

func update(dt: float, down: bool, strength: float, night: bool) -> void:
	# A double pulse, independent of the two steady position lights.
	clock = fmod(clock + dt, 1.45)
	flash.visible = clock < 0.078 or (clock > 0.184 and clock < 0.243)
	extension = move_toward(extension, float(down), dt * 1.45)
	gear.visible = extension > 0.0
	for arm in gear.get_children():
		arm.deploy(extension)
	mist.visible = strength > 0.01
	if mist.visible:
		vapor.set_shader_parameter("strength", strength)
		vapor.set_shader_parameter("tint", Color("657ba3") if night else Color("def2ff"))
