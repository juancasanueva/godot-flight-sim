extends Node3D
## A wheel mechanic on a rolling tool chest. In the mechanic's frame +Z
## points towards the axle and +Y is up, as on the Blender crew models.

const KIT := preload("res://models/service.glb")
const HIP := Vector3(0, .94, 0)
const SEATED := Vector3(0, .54, 0)
const ELBOW := Vector3(-.299, 1.07, .042)
const WRIST := Vector3(.104, -.56, .124)
const LEAN := .53

var worker := Node3D.new()
var body: MeshInstance3D
var arm: MeshInstance3D
var socket := Node3D.new()
var grip: MeshInstance3D
var lamp := SpotLight3D.new()
var home: Vector3
var axle: Vector3
var clock := 0.0


func _ready() -> void:
	position.y = -2
	add_child(worker)
	worker.rotation.y = -PI/2
	var kit := KIT.instantiate()
	body = kit.get_node("Marshaller")
	arm = body.get_node("SignalArm")
	body.owner = null
	arm.owner = null
	body.reparent(worker, false)
	kit.free()
	body.transform = Transform3D.IDENTITY
	body.mesh = _suit(body)
	arm.mesh = _suit(arm)
	arm.position = _lean(arm.position)
	_chest()
	_wrench()
	_headlamp()


func fit(trim: Node3D) -> void:
	var wheel: MeshInstance3D = trim.gear.get_node("StarboardGear/Wheel")
	var hub := to_local(wheel.to_global(Vector3.RIGHT * wheel.get_aabb().end.x))
	# Leave more room for the knees and the extension bar on larger tires.
	axle = Vector3(arm.position.x, hub.y, .81 + .6*(hub.y - .32))
	home = hub - worker.basis * axle
	clock = 0
	advance(0, 1)


func advance(dt: float, amount: float) -> void:
	clock = fmod(clock + dt, 4.8)
	var clear := 1.0 - smoothstep(.78, 1.0, amount)
	worker.position = home + Vector3.RIGHT * (2.45 * (1.0 - smoothstep(0, .85, amount)))
	# Three strokes on the seated socket, then pull it back and inspect.
	var check := smoothstep(2.8, 3.42, clock) - smoothstep(4.18, 4.8, clock)
	var pull := maxf(check, clear)
	var stroke := sin(minf(clock, 2.7)*TAU/.9)
	socket.position = axle - Vector3.BACK * (.1*pull)
	socket.rotation.z = lerpf(.76 * stroke, -1.05, pull)
	body.rotation.x = .036*stroke - .12*pull
	body.position = SEATED - body.basis * SEATED
	lamp.visible = clear < 1
	# Keep the glove on the grip while the shoulder follows the lean.
	var reach := body.transform.affine_inverse() * socket.transform * grip.position - arm.position
	var axis := WRIST.cross(reach).normalized()
	arm.basis = Basis(axis, WRIST.angle_to(reach)).scaled(Vector3.ONE * reach.length()/WRIST.length())


func _lean(p: Vector3) -> Vector3:
	return SEATED + (p - HIP).rotated(Vector3.RIGHT, LEAN)


# Pose the shared uniform once, never editing the original GLB. Bend the
# thigh between hip and knee, keeping boots level and the free hand on the lap.
func _seat(p: Vector3, bend: float) -> Vector3:
	var side := signf(p.x)
	var boot := p + Vector3(0, .045, .39 - side*.122)
	var thigh := p - HIP
	thigh.z -= side * .17 * (.94 - p.y)
	thigh = SEATED + thigh.rotated(Vector3.RIGHT, -PI/2)
	var legs := boot.lerp(thigh, smoothstep(.42, .6, p.y))
	var torso := _lean(ELBOW + (p - ELBOW).rotated(Vector3.RIGHT, -bend))
	return legs.lerp(torso, maxf(smoothstep(.83, .95, p.y), smoothstep(0, 1, bend)))


func _suit(source: MeshInstance3D) -> ArrayMesh:
	var mesh := ArrayMesh.new()
	for i in source.mesh.get_surface_count():
		var material := source.mesh.surface_get_material(i)
		if material.resource_name == "Red lens":
			continue # Leave the two signal batons in the marshalling kit.
		var arrays := source.mesh.surface_get_arrays(i)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		if material.resource_name == "Ivory":
			if source == arm:
				continue
			# Only the helmet and badge share the baton cap's finish.
			var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
			var keep := PackedInt32Array()
			for index in indices:
				if points[index].y > 1:
					keep.append(index)
			arrays[Mesh.ARRAY_INDEX] = keep
		if source == body:
			var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
			for j in points.size():
				var p := points[j]
				var sleeve := smoothstep(.195, .23, -p.x) * smoothstep(.0, .09, p.z)
				var bend := 0.0
				if p.y > .7 and material.resource_name != "Powder coat":
					bend = 1.63 * sleeve * (1 - smoothstep(.99, 1.13, p.y))
				points[j] = _seat(p, bend)
				var thigh := smoothstep(.42, .6, p.y)
				var torso := maxf(smoothstep(.83, .95, p.y), smoothstep(0, 1, bend))
				normals[j] = normals[j].rotated(Vector3.RIGHT, lerpf(-PI/2*thigh, LEAN - bend, torso))
			arrays[Mesh.ARRAY_VERTEX] = points
			arrays[Mesh.ARRAY_NORMAL] = normals
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		mesh.surface_set_material(mesh.get_surface_count()-1, material)
	return mesh


func _chest() -> void:
	var stage := get_parent()
	var enamel: Material = stage.paint("b42221")
	var rubber: Material = stage.paint("141820")
	var steel: Material = stage.paint("9da9b7")
	stage.bar(Vector3(0, .25, 0), Vector3(.56,.27,.39), enamel, worker)
	stage.bar(Vector3(0, .4, 0), Vector3(.58,.06,.41), rubber, worker)
	for y in [.18,.26,.34]:
		stage.bar(Vector3(0,y,-.20), Vector3(.5,.07,.02), rubber, worker)
		stage.bar(Vector3(0,y,-.21), Vector3(.49,.062,.015), enamel, worker)
		stage.bar(Vector3(0,y+.016,-.225), Vector3(.41,.013,.022), steel, worker)
	for x in [-.23,.23]:
		for z in [-.15,.15]:
			stage.bar(Vector3(x,.104,z), Vector3(.055,.078,.045), steel, worker)
			_round(worker, Vector3(x,.063,z), .063, .056, rubber, Vector3.FORWARD)
			_round(worker, Vector3(x,.063,z), .03, .06, steel, Vector3.FORWARD)


func _wrench() -> void:
	var stage := get_parent()
	var steel: Material = stage.paint("c2d0d9")
	var black: Material = stage.paint("292e39")
	var gold: Material = stage.paint("ff9c12")
	worker.add_child(socket)
	_round(socket, Vector3(0,0,-.038), .044, .086, black)
	_round(socket, Vector3(0,0,-.08), .042, .018, steel)
	_round(socket, Vector3(0,0,-.14), .021, .133, steel)
	_round(socket, Vector3(0,0,-.2), .046, .05, black)
	_round(socket, Vector3(0,0,-.222), .035, .02, steel)
	stage.bar(Vector3(0,.086,-.2), Vector3(.034,.12,.026), steel, socket)
	grip = stage.bar(Vector3(0,.205,-.2), Vector3(.042,.17,.036), gold, socket)
	for y in [.13,.27]:
		stage.bar(Vector3(0,y,-.2), Vector3(.046,.015,.04), black, socket)


func _headlamp() -> void:
	var stage := get_parent()
	var mount := Node3D.new()
	body.add_child(mount)
	mount.position = _lean(Vector3(0,1.713,.143))
	mount.rotation.x = .95
	_round(mount, Vector3.ZERO, .048, .068, stage.paint("202936"))
	_round(mount, Vector3.BACK*.036, .038, .01, stage.paint("d8f6ff", 3))
	mount.add_child(lamp)
	lamp.position.z = .052
	lamp.rotation.y = PI
	lamp.light_color = Color("cfe9ff")
	lamp.light_energy = 2.6
	lamp.spot_range = 1.9
	lamp.spot_angle = 33


func _round(base: Node3D, at: Vector3, radius: float, length: float, material: Material,
		axis := Vector3.RIGHT) -> void:
	var cylinder := CylinderMesh.new()
	cylinder.radial_segments = 16
	cylinder.rings = 0
	cylinder.top_radius = radius
	cylinder.bottom_radius = radius
	cylinder.height = length
	cylinder.material = material
	var part := MeshInstance3D.new()
	base.add_child(part)
	part.mesh = cylinder
	part.position = at
	part.basis = Basis(axis, PI/2)
