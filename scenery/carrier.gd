extends Node3D
## The ship is on station. Deck machinery is driven by the recorded flight tick.
const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Trim := preload("res://flight/airframe/trim.gd")
const Deck := preload("res://flight/deck.gd")
const KIT := preload("res://models/deck_kit.glb")
const SHIP := preload("res://models/carrier.glb")
const Progress := preload("res://flight/progress.gd")
const SHIRTS := [Color("ffbf16"), Color("3caa67"), Color("d94435"), Color("418bf4"), Color("f1eee1")]
var lifts: Array[Node3D] = []
var crew: Array[Node3D] = []
var jets: Array[Node3D] = []
var cables: Array[MeshInstance3D] = []
var anchors: Array[Vector3] = []
var scanner: Node3D
var deflector: Node3D
var enterprise: bool
# Time, raised fraction, caught wire, distance drawn forward.
var sample := Vector4(0, 0, -1, 0)
var hook := Vector3.ZERO
var hinge := Vector3.RIGHT
var fired := -100.0
var steam: MultiMeshInstance3D
var mist := ShaderMaterial.new()

func setup(deck: Deck, field: Texture2D = null) -> void:
	position = Deck.CENTER
	enterprise = deck.enterprise
	hinge = Vector3.RIGHT.rotated(Vector3.UP,deck.rail_angle)
	var _held := Progress.fetch([Deck.ENTERPRISE, Aircraft.HORNET] if enterprise else [Aircraft.HORNET], .9)
	var scene := load(Deck.ENTERPRISE) as PackedScene if enterprise else SHIP
	var ship := scene.instantiate()
	add_child(ship)
	lifts.assign([ship.get_node("LiftForward"), ship.get_node("LiftAft")])
	scanner = ship.get_node_or_null("Scanner")
	deflector = ship.get_node("Deflector")
	var kit := KIT.instantiate()
	var parked := _parked_jet(kit)
	for lift in lifts:
		_park(parked, lift, Vector3.ZERO, 0)
	# Keep the landing lane, catapult track and the lift cutouts clear.
	var spots := [Vector3(26,0,12), Vector3(23,0,101), Vector3(-32,0,48),
		Vector3(-31,0,72), Vector3(-30,0,98), Vector3(-21,0,121)] if enterprise else [
		Vector3(22,0,-51), Vector3(22,0,58), Vector3(22,0,81),
		Vector3(22,0,104), Vector3(22,0,127), Vector3(-24,0,98)]
	for p in spots:
		_park(parked, self, p + Vector3.UP*Deck.DECK, .11 * signf(p.x))
	for p in [Vector3(13,20,62), Vector3(14,20,-7), Vector3(-16,20,134)]:
		_place(kit, "Tug", self, p, .34)
	for p in [Vector3(-12,0,-8), Vector3(-11,0,6), Vector3(12,0,16)]:
		_director(kit, deck.shuttle + p, atan2(p.x,p.z), 0)
	for i in spots.size():
		var p: Vector3 = spots[i]
		var side := signf(p.x)
		_director(kit, Vector3(p.x - 6*side, 20, p.z-4), -side*1.35, 1+i%4)
	_director(kit, Vector3(13,20,54), PI, 3)
	_director(kit, Vector3(12,20,-11), PI, 1)
	kit.free()
	_rig_lane(deck)
	_steam(deck, field)
	seek(sample, hook, fired)

# Prepare one static rig. Copies share its meshes and parked materials, not
# the player's flight controls, crew, lights or engine effects.
func _parked_jet(kit: Node3D) -> Node3D:
	var fallback := kit.get_node("DeckJet") as MeshInstance3D
	fallback.visibility_range_end = 2300
	if not ResourceLoader.exists(Aircraft.HORNET):
		return fallback
	var jet := Aircraft.create("Hornet")
	var body := jet.get_node_or_null("HornetBody") as MeshInstance3D
	if not body:
		jet.free()
		return fallback
	kit.add_child(jet)
	jet.position.y = Deck.FLOOR - Deck.DECK
	for part in ["Pilot", "Helmet", "RearPilot", "RearHelmet", "HornetClosed"]:
		jet.get_node(part).hide()
	for part in jet.find_children("*", "MeshInstance3D", true, false):
		part.visibility_range_end = 2300
	var glass := ShaderMaterial.new()
	glass.shader = preload("res://flight/airframe/bubble.gdshader")
	jet.get_node("HornetCanopy").material_override = glass
	for i in body.mesh.get_surface_count():
		var skin := body.mesh.surface_get_material(i) as StandardMaterial3D
		var paint := ShaderMaterial.new()
		paint.shader = preload("res://flight/airframe/falcon.gdshader")
		paint.set_shader_parameter("twin", true)
		paint.set_shader_parameter("fold_pivot", Trim.FOLD_PIVOT)
		paint.set_shader_parameter("fold", deg_to_rad(95))
		paint.set_shader_parameter("livery", skin.albedo_texture)
		paint.set_shader_parameter("wear", skin.roughness_texture)
		paint.set_shader_parameter("rivets", skin.normal_texture)
		body.set_surface_override_material(i, paint)
	return jet

func _park(template: Node3D, parent: Node3D, at: Vector3, yaw: float) -> void:
	var jet := template.duplicate() as Node3D
	parent.add_child(jet)
	jet.position = at + Vector3.UP * template.position.y
	jet.rotation.y = yaw
	jets.append(jet)

func _place(kit: Node, part: String, parent: Node3D, at: Vector3, yaw: float) -> Node3D:
	var copy := kit.get_node(part).duplicate() as MeshInstance3D
	parent.add_child(copy)
	copy.position = at
	copy.rotation.y = yaw
	copy.visibility_range_end = 900
	return copy

func _director(kit: Node, at: Vector3, yaw: float, color: int) -> void:
	at.y = Deck.DECK  # The shuttle position includes aircraft gear clearance.
	var worker := _place(kit, "Director", self, at, yaw)
	crew.append(worker)
	var shirt: StandardMaterial3D
	for part: MeshInstance3D in [worker, worker.get_node("LeftArm"), worker.get_node("RightArm")]:
		part.visibility_range_end = 550
		for i in part.mesh.get_surface_count():
			var material := part.mesh.surface_get_material(i) as StandardMaterial3D
			if material.resource_name == "Jersey":
				if not shirt:
					shirt = material.duplicate()
					shirt.albedo_color = SHIRTS[color]
				part.set_surface_override_material(i, shirt)

func _rig_lane(deck: Deck) -> void:
	var steel := StandardMaterial3D.new()
	steel.albedo_color = Color("25292c")
	steel.metallic = .58
	var strand := BoxMesh.new()
	strand.size = Vector3(.105,.105,1)
	strand.material = steel
	for z in Deck.WIRES:
		for side in [-1,1]:
			var end := Vector3(deck.lane(z) + side*deck.wire_width(), 20.12, z)
			anchors.append(end)
			var line := MeshInstance3D.new()
			line.mesh = strand
			line.visibility_range_end = 650
			add_child(line)
			cables.append(line)
	# Flush lights define the angled landing area at dusk and in low cloud.
	var inset := StandardMaterial3D.new()
	inset.emission_enabled = true
	inset.emission = Color("abf7ff")
	inset.emission_energy_multiplier = 4
	var lamp := BoxMesh.new()
	lamp.size = Vector3(.22,.085,.48)
	lamp.material = inset
	var lights := MultiMeshInstance3D.new()
	lights.multimesh = MultiMesh.new()
	lights.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	lights.multimesh.mesh = lamp
	lights.multimesh.instance_count = 64
	for i in 64:
		var z := 156 - 6 * (i / 2)
		var x := deck.lane(z) + (2*(i%2)-1) * (9 if enterprise else 13)
		lights.multimesh.set_instance_transform(i, Transform3D(Basis(Vector3.UP,deck.angle),Vector3(x,20.07,z)))
	add_child(lights)

func _steam(deck: Deck, field: Texture2D) -> void:
	steam = MultiMeshInstance3D.new()
	mist.shader = preload("res://scenery/steam.gdshader")
	mist.set_shader_parameter("field", field)
	mist.set_shader_parameter("stroke", 151 + deck.shuttle.z)
	steam.multimesh = MultiMesh.new()
	steam.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	steam.multimesh.mesh = QuadMesh.new()
	steam.multimesh.instance_count = 96
	for i in 96:
		steam.multimesh.set_instance_transform(i, Transform3D.IDENTITY)
	steam.material_override = mist
	steam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	steam.extra_cull_margin = 120
	steam.position = deck.shuttle + Vector3(0,-2,-4).rotated(Vector3.UP,deck.rail_angle)
	steam.rotation.y = deck.rail_angle
	add_child(steam)

func advance(deck: Deck, p: Vector3, dt: float) -> void:
	var local := p - position
	var raised := float(deck.restrained or deck.launching)
	var shield := move_toward(sample.y, raised, 1.1 * dt) if dt else raised
	var tip := local + Vector3(0,0,5).rotated(Vector3.UP,deck.angle)
	tip.y = 20.14
	var pull := 0.0
	if deck.arresting:
		pull = maxf(0, Deck.WIRES[deck.wire]-tip.z)
	elif deck.landed:
		pull = maxf(0, sample.w-dt*42)
		tip = hook + Vector3(deck.lane(1)-deck.lane(0),0,1)*(sample.w-pull)
	if not dt or deck.restrained:
		fired = -100
	elif deck.launching and fired < 0:
		fired = sample.x
	seek(Vector4(sample.x + dt, shield, deck.wire, pull), tip, fired)

func seek(frame: Vector4, tip: Vector3, launch: float) -> void:
	var refresh := frame.w != sample.w or frame.z != sample.z or frame.x == 0
	sample = frame
	hook = tip
	fired = launch
	var t := frame.x
	steam.visible = t-fired < 5
	if steam.visible:
		mist.set_shader_parameter("time_since_launch", t-fired)
	for i in lifts.size():
		var phase := fmod(t + 15*i, 30)
		lifts[i].position.y = Deck.DECK - 9 * (smoothstep(3,10,phase)-smoothstep(16,23,phase))
	if scanner:
		scanner.rotation.y = t*1.4
	deflector.basis = Basis(hinge, -frame.y*1.03)
	for i in crew.size():
		var worker := crew[i]
		var phase := t * (1.7 + .13*i) + i*2.7
		var point := smoothstep(-.45,.65,sin(phase))
		var cue := frame.y if i < 3 else 0.0
		worker.rotation.x = .055 * cos(phase) - .14*cue
		worker.get_node("RightArm").rotation = Vector3(.32+point,0,.31+point*.75+cue*1.55)
		worker.get_node("LeftArm").rotation = Vector3(.24+.54*point,0,-.24-.6*point-cue*1.46)
	if refresh:
		for i in cables.size():
			var end := anchors[i]
			var center := (end+anchors[i^1])*.5
			if frame.w > 0 and int(frame.z) == i/2:
				center = tip
			var line := cables[i]
			line.transform = Transform3D(Basis.looking_at(center-end,Vector3.UP).scaled_local(
				Vector3(1,1,end.distance_to(center))), (end+center)*.5)
