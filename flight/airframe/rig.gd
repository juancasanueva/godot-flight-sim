extends Node3D
## Visual landing leg. The strut and tire ride a common pivot, but only
## the strut shortens under load. The door hinge stays fixed to the hull.

var strut: MeshInstance3D
var wheel: MeshInstance3D
var door: MeshInstance3D
var axle: float
var radius: float
var velocity := 0.0
var hinge_y: float
var swing := -1.34 # Of a main leg on its way up: aft, or forward when positive.


func attach(jet: Node3D, trim: Node3D, label: String) -> void:
	name = label + "Gear"
	strut = jet.get_node(NodePath(name))
	wheel = jet.get_node(label + "Wheel")
	door = jet.get_node(label + "Door")
	position = strut.position
	# Regional airliners and parked aircraft borrow these legs without a trim of their own.
	if trim.get("airframe") == "Rafale":
		swing = 1.42
	hinge_y = position.y
	strut.reparent(self)
	strut.name = "Strut"
	wheel.reparent(self)
	wheel.name = "Wheel"
	axle = wheel.position.y
	radius = wheel.get_aabb().size.y * 0.5
	door.reparent(trim)
	deploy(0.0)


func deploy(extension: float) -> void:
	var nose := is_zero_approx(position.x)
	var hinge := 1.65 if nose else signf(position.x) * 2.0
	door.visible = extension > 0.0
	door.rotation.z = -hinge * (1.0 - smoothstep(0.0, 0.25, extension))
	var travel := smoothstep(0.23 if nose else 0.16, 1.0, extension)
	# Fold the mains inboard as they swing back, keeping the tires and
	# braces below the wing skins. The forward assembly tucks the other way.
	var folded := 1.0 - travel
	rotation.x = (PI/2 if nose else swing) * folded
	rotation.y = signf(position.x * swing) * 0.59 * folded
	position.y = hinge_y + (0.46 if nose else -0.10) * folded
	visible = travel > 0.0
	if not visible:
		velocity = 0.0


func roll(dt: float, speed: float, loaded: bool, squat: float) -> void:
	velocity = speed if loaded else move_toward(velocity, 0.0, dt * 32.0)
	wheel.rotation.x = wrapf(wheel.rotation.x - velocity * dt / radius, -PI, PI)
	wheel.position.y = axle + squat
	strut.scale.y = wheel.position.y / axle
