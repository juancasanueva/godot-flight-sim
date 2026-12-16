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
var tabs: Array[MeshInstance3D] = []
var tails: Array[MeshInstance3D] = []

func _ready() -> void:
	finish.shader = preload("res://flight/airframe/finish.gdshader")
	for name in ["jet", "PortTail", "StarboardTail", "PortTab", "StarboardTab"]:
		var part := get_node_or_null("../../" + name) as MeshInstance3D
		if not part:
			continue
		if name.ends_with("Tab"):
			tabs.append(part)
		elif name.ends_with("Tail"):
			tails.append(part)
		for i in part.mesh.get_surface_count():
			var paint := part.mesh.surface_get_material(i) as StandardMaterial3D
			if paint.resource_name == "Pacific haze":
				finish.set_shader_parameter("livery", paint.albedo_texture)
				finish.set_shader_parameter("wear", paint.roughness_texture)
				finish.set_shader_parameter("rivets", paint.normal_texture)
				part.set_surface_override_material(i, finish)
			elif paint.resource_name == "Amber smoke":
				var glass := ShaderMaterial.new()
				glass.shader = preload("res://flight/airframe/bubble.gdshader")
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
	wheel(Vector3(0,-0.5,-3.04),0.22)
	for side in [-1,1]:
		beacon(flash, Vector3(4.91*side,0.06,3.65), Color("dbefff"), 1.47)
		wheel(Vector3(0.98*side,0,1.3),0.31)
		var sheet := QuadMesh.new()
		sheet.size = Vector2(4.56,6.5)
		var veil := piece(mist, sheet, Vector3(2.37*side,0.25,2.4), vapor)
		veil.rotation.x = -PI/2
		veil.scale.x = side
		veil.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func pose(pitch: float, bank: float) -> void:
	# Pose directly from arcade attitude so replays don't need an animation clock.
	for part in tabs:
		part.rotation.x = signf(part.position.x) * clampf(bank, -1.0, 1.0) * 0.47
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

func wheel(hinge: Vector3, radius: float) -> void:
	var arm := Node3D.new()
	gear.add_child(arm)
	arm.position = hinge
	var point := Vector3.DOWN * (2.0 + hinge.y - radius)
	var steel := StandardMaterial3D.new()
	steel.albedo_color = Color("acb8c2")
	steel.metallic = 0.6
	var rubber := StandardMaterial3D.new()
	rubber.albedo_color = Color("20232b")
	var leg := CylinderMesh.new()
	leg.top_radius = 0.089
	leg.bottom_radius = 0.054
	leg.height = -point.y
	piece(arm, leg, point + Vector3.UP*leg.height*0.5, steel)
	for hub in [false,true]:
		var cylinder := CylinderMesh.new()
		cylinder.top_radius = radius * (0.55 if hub else 1.0)
		cylinder.bottom_radius = cylinder.top_radius
		cylinder.height = 0.24 if hub else 0.2
		var disc := piece(arm, cylinder, point, steel if hub else rubber)
		disc.rotation.z = PI/2

func update(dt: float, down: bool, strength: float, night: bool) -> void:
	# A double pulse, independent of the two steady position lights.
	clock = fmod(clock + dt, 1.45)
	flash.visible = clock < 0.078 or (clock > 0.184 and clock < 0.243)
	extension = move_toward(extension, float(down), dt * 1.45)
	gear.visible = extension > 0.0
	for arm in gear.get_children():
		arm.rotation.x = lerpf(-PI/2, 0.0, smoothstep(0,1,extension))
	mist.visible = strength > 0.01
	if mist.visible:
		vapor.set_shader_parameter("strength", strength)
		vapor.set_shader_parameter("tint", Color("657ba3") if night else Color("def2ff"))
