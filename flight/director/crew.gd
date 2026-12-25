extends Node3D
## One person of the ground crew: a scanned body that breathes with recorded
## movement, while the arms, the head and the eyes follow the job at hand.
##
## Origin on the floor between the feet, facing +Z, in metres. Only the driver
## has the origin at the hip point on the seat. Nothing runs by itself: every
## movement comes from advance().

const ROLES := ["marshaller", "inspector", "mechanic", "driver", "fitter"]
const FOLDER := "res://models/hangar/crew/"
const CLOTH := preload("res://flight/director/crew_cloth.gdshader")
const GEAR := preload("res://flight/director/crew_gear.gdshader")
const FINGERS := ["Finger1", "Finger2", "Finger3", "Finger4"]
const LAMP := Color("ffe9cf")
const WAND := Color("ff3a10")
## Steering wheel of the driver: centre, radius and tilt towards the face.
const WHEEL := Vector3(0, .21, .42)
const WHEEL_RADIUS := .19
const WHEEL_TILT := deg_to_rad(35)

## Where the hands hold the wrench: the handle and the bar, from the wheel nut.
const GRIP := Vector3(0, .215, -.316)
const BAR := Vector3(0, 0, -.255)

static var paints := {}

var role := ""
var skeleton: Skeleton3D
var player: AnimationPlayer
var clock := 0.0
## Seconds after which the whole movement repeats.
var period := 1.0
## What the hands hold, by name.
var held := {}
## Materials that shine while lit: the wands or the head lamp.
var glow: Array[StandardMaterial3D] = []
var lit := true: set = light
## The head lamp of the mechanic.
var lamp: SpotLight3D
## What the mechanic does, set from outside before advance(): the wrench in the
## frame of the person, how far the body leans, where it looks and how far the
## stool has rolled back. Without a wrench the arms hang.
var wrench: Variant = null
var stoop := .30
var gaze := Vector3(0, .5, 1.2)
var rolled := 0.0
var lens := Transform3D()
var bones := {}
var rest := {}
var grips := {}
## How far the last goal of a limb lay beyond its length.
var short := 0.0


static func person(kind: String) -> Node3D:
	var made: Node3D = load("res://flight/director/crew.gd").new()
	made._build(kind)
	return made


## One object of the kit, painted: Wand, Wrench, Board, Pen, Screwdriver, Valve or Stool.
static func item(label: String) -> MeshInstance3D:
	var kit: Node = load(FOLDER + "kit.glb").instantiate()
	var part: MeshInstance3D = kit.get_node(label)
	part.owner = null
	kit.remove_child(part)
	kit.free()
	_paint(part, "")
	return part


func _build(kind: String) -> void:
	role = kind
	name = kind.capitalize()
	var scene: Node = load(FOLDER + role + ".glb").instantiate()
	add_child(scene)
	skeleton = scene.find_child("Skeleton3D", true, false)
	player = scene.find_child("AnimationPlayer", true, false)
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var life: String = player.get_animation_list()[0]
	player.get_animation(life).loop_mode = Animation.LOOP_LINEAR
	period = player.get_animation(life).length
	player.play(life)
	for i in skeleton.get_bone_count():
		var label := skeleton.get_bone_name(i).trim_prefix("Bip01").strip_edges().trim_prefix("_").replace("_", " ")
		bones[label] = i
		rest[label] = skeleton.get_bone_global_rest(i)
	for side in ["L", "R"]:
		grips[side] = _palm(side)
	for mesh: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		glow.append_array(_paint(mesh, role))
	match role:
		"marshaller":
			for side in ["L", "R"]:
				_give("Wand" + side, item("Wand"))
		"inspector":
			_give("Board", item("Board"))
			_give("Pen", item("Pen"))
		"mechanic":
			_give("Stool", item("Stool"))
			_head_lamp(scene)
		"fitter":
			_give("Screwdriver", item("Screwdriver"))
			_give("Valve", item("Valve"))
	light(true)
	advance(0)


func _give(label: String, thing: MeshInstance3D) -> void:
	thing.name = label
	skeleton.add_child(thing)
	held[label] = thing
	for i in thing.get_surface_override_material_count():
		if thing.mesh.surface_get_material(i).resource_name == "glow":
			var own: StandardMaterial3D = thing.get_surface_override_material(i).duplicate()
			thing.set_surface_override_material(i, own)
			own.emission = WAND
			own.albedo_color = WAND
			glow.append(own)


func light(on: bool) -> void:
	lit = on
	if lamp:
		lamp.visible = on
	for material in glow:
		material.emission_energy_multiplier = (1.3 if role == "marshaller" else 5.0) if on else 0.0


func _head_lamp(scene: Node) -> void:
	lamp = SpotLight3D.new()
	lamp.light_color = LAMP
	lamp.light_energy = 2.6
	lamp.spot_range = 2.2
	lamp.spot_angle = 27
	lamp.spot_angle_attenuation = 2.0
	skeleton.add_child(lamp)
	for mesh: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		for i in mesh.mesh.get_surface_count():
			if mesh.mesh.surface_get_material(i).resource_name == "glow":
				var sum := Vector3.ZERO
				var points: PackedVector3Array = mesh.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
				for p in points:
					sum += p
				lens = rest["Head"].affine_inverse() * Transform3D(Basis(), sum / points.size())


# ------------------------------------------------------------- materials

static func _paint(mesh: MeshInstance3D, kind: String) -> Array[StandardMaterial3D]:
	var shining: Array[StandardMaterial3D] = []
	for i in mesh.mesh.get_surface_count():
		var surface := mesh.mesh.surface_get_material(i).resource_name
		var key := surface
		if surface in ["body", "head", "tools"]:
			key = kind + "_" + surface
		if not paints.has(key):
			paints[key] = _material(surface, key)
		var material: Material = paints[key]
		if surface == "glow":
			material = material.duplicate()
			shining.append(material)
		mesh.set_surface_override_material(i, material)
		if surface == "lens":
			mesh.set_surface_override_material(i, material)
	return shining


static func _material(surface: String, file: String) -> Material:
	match surface:
		"lens":
			var glass := StandardMaterial3D.new()
			glass.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			glass.albedo_color = Color(.70, .78, .78, .10)
			glass.roughness = .05
			glass.cull_mode = BaseMaterial3D.CULL_DISABLED
			return glass
		"glow":
			var lamp := StandardMaterial3D.new()
			lamp.vertex_color_use_as_albedo = true
			lamp.roughness = .3
			lamp.emission_enabled = true
			lamp.emission = LAMP
			return lamp
		"paper":
			var paper := StandardMaterial3D.new()
			paper.albedo_texture = load(FOLDER + "paper.webp")
			paper.roughness = .9
			paper.cull_mode = BaseMaterial3D.CULL_DISABLED
			return paper
		"ratchet", "board", "driver_tool":
			var scan := ORMMaterial3D.new()
			scan.albedo_texture = load(FOLDER + file + ".webp")
			scan.orm_texture = load(FOLDER + file + "_orm.webp")
			scan.normal_enabled = true
			scan.normal_texture = load(FOLDER + file + "_normal.webp")
			return scan
	var material := ShaderMaterial.new()
	material.shader = GEAR if surface == "gear" else CLOTH
	material.set_shader_parameter("cloth", load(FOLDER + "cloth.webp"))
	if surface != "gear":
		material.set_shader_parameter("albedo", load(FOLDER + file + ".webp"))
		material.set_shader_parameter("normal", load(FOLDER + file + "_normal.webp"))
		material.set_shader_parameter("orm", load(FOLDER + file + "_orm.webp"))
		if surface == "head":
			material.set_shader_parameter("flush", Color(.08, .022, .014))
	return material


# ------------------------------------------------------------- movement

func advance(dt: float) -> void:
	clock = fposmod(clock + dt, period)
	short = 0
	# The recording does not touch every bone: without this, corrections pile up.
	skeleton.reset_bone_poses()
	player.seek(clock, true)
	match role:
		"marshaller":
			_marshal()
		"inspector":
			_inspect()
		"mechanic":
			_mend()
		"driver":
			_drive()
		"fitter":
			_fit()
	_blink()


## A wave that repeats a whole number of times in the loop of the body.
func beat(times: int, phase := 0.0) -> float:
	return sin(TAU * (times * clock / period + phase))


## 0 to 1 and back between two moments, given as parts of the loop.
func during(from: float, to: float, ease_ := .05) -> float:
	var t := clock / period
	return smoothstep(from, from + ease_, t) - smoothstep(to - ease_, to, t)


func _marshal() -> void:
	# The shoulders hang from the neck in this skeleton: the head moves first.
	look(Vector3(sin(clock * TAU / period) * .5, 2.0, 5), .7)
	# "Come ahead": raised wands swing from the elbows, then the arms rest.
	var up := during(.04, .46, .07) + during(.56, .94, .07)
	for side: String in ["L", "R"]:
		var s := 1.0 if side == "L" else -1.0
		var swing := beat(14) * .5 + .5
		var low := at(side)
		low.origin += Vector3(s * .05, .04, .10)
		low.basis = Basis(Vector3(s * .10, .35, 1).normalized().cross(Vector3.UP).normalized(), .2) * low.basis
		var wave := Transform3D(_wand(s, swing), Vector3(s * (.36 - .03 * swing), 1.50 + .05 * swing, .30 - .13 * swing))
		var hand := low.interpolate_with(wave, up)
		hand.origin.z += .10 * sin(PI * up)
		reach(side, hand, Vector3(s * 1.0, -.45, -.25))
		curl(side, [66, 78, 46], 1.0)
		held["Wand" + side].transform = at(side)


func _wand(s: float, swing: float) -> Basis:
	# The wand points up and forward, then back over the shoulder.
	var along := Vector3(s * (.12 - .10 * swing), 1, .75 - 1.0 * swing).normalized()
	var ahead := Vector3(-s * .25, 0, 1)
	ahead = (ahead - along * ahead.dot(along)).normalized()
	return Basis(along.cross(ahead), along, ahead)


func _inspect() -> void:
	var up := during(.30, .52, .06) + during(.76, .90, .06)
	var chest: Transform3D = skeleton.get_bone_global_pose(bones["Spine2"]) * rest["Spine2"].affine_inverse()
	var board := Transform3D(Basis(Vector3.UP, -.12) * Basis(Vector3.RIGHT, deg_to_rad(48 - 8 * up)), Vector3(.035, 1.10 - .03 * up, .240))
	board = Transform3D(chest.basis.orthonormalized() * board.basis, chest * board.origin)
	held["Board"].transform = board
	# The face of the board looks towards the reader, its own -Z.
	# The right hand writes while she reads and waits while she looks up.
	var write := 1.0 - up
	var line := Vector3(-.02 + .045 * beat(9) * write, .05 - .03 * sin(clock * TAU / period) * write, -.007 - .05 * up)
	var tip := board * line
	look(tip.lerp(Vector3(-.4, 3.0, 4.5), up), 1.0)
	# The left hand holds the edge, fingers behind the board and thumb in front.
	var thumb := (board.basis * Vector3(.65, .75, -.15)).normalized()
	var fingers := (board.basis * Vector3(-.75, .65, 0)).normalized()
	reach("L", Transform3D(_frame(thumb, fingers), board * Vector3(.094, -.085, .003)), Vector3(.8, -1, -.3))
	curl("L", [16, 22, 18], .35)
	thumb = (board.basis * Vector3(-.40, -.15, -.90)).normalized()
	fingers = _frame(thumb, board.basis * Vector3(.70, .62, 0)).z
	reach("R", Transform3D(_frame(thumb, fingers), tip - fingers * .052 + thumb * .046), Vector3(-1, -.25, .15))
	curl("R", [48, 58, 30], .75)
	var hand := at("R")
	var nib := (tip - (hand.origin + hand.basis.y * .050 - hand.basis.z * .030)).normalized()
	held["Pen"].transform = Transform3D(_frame(-nib, hand.basis.z), tip - nib * .070)


func _mend() -> void:
	sit(Vector3(0, .475, -.03), .08 + .3 * stoop)
	# The deeper he bends, the more the left shoulder goes down to the wheel.
	lean(.7 * stoop, .55 * clampf(stoop - .4, 0, .5))
	# The feet push the stool back in steps: planted, then lifted and set behind.
	var going := smoothstep(0, .2, rolled) * (1.0 - smoothstep(2.25, 2.44, rolled))
	for side: String in ["L", "R"]:
		var s := 1.0 if side == "L" else -1.0
		var u := fposmod(rolled / .46 + .25 * s, 1.0)
		var shift := lerpf(-.12, .12, u / .65) if u < .65 else lerpf(.12, -.12, (u - .65) / .35)
		var lift := 0.0 if u < .65 else sin(PI * (u - .65) / .35)
		stand(side, Vector3(s * .235, .035 * lift * going, .36 + (.03 if side == "R" else -.02) + shift * going), s * .34, -.12 * lift * going)
	look(gaze, 1.0)
	if wrench is Transform3D:
		var tool: Transform3D = wrench
		# The right hand works the handle, the left one steadies the bar from below.
		reach("R", tool * Transform3D(_frame(Vector3.UP, Vector3(.45, 0, .9)), GRIP), Vector3(-1, -.55, -.35))
		curl("R", [54, 70, 42], 1.0)
		var bar := Transform3D(tool.basis * Basis(Vector3.BACK, -tool.basis.get_euler().z), tool * BAR)
		reach("L", bar * Transform3D(_frame(Vector3.BACK, Vector3(-.88, -.45, 0)), Vector3.ZERO), Vector3(1, -.6, -.3))
		curl("L", [60, 78, 50], .9)
	var head: Transform3D = skeleton.get_bone_global_pose(bones["Head"])
	var from := head * lens.origin
	lamp.transform = Transform3D(Basis.looking_at(gaze - from), from).translated_local(Vector3.FORWARD * .02)


## Bend the back forward and bring the left shoulder ahead, spread over the spine.
func lean(angle: float, turn := 0.0) -> void:
	for bone in ["Spine", "Spine1", "Spine2"]:
		var pose := skeleton.get_bone_global_pose(bones[bone])
		pose.basis = Basis(Vector3.UP, -turn / 3) * Basis(Vector3.BACK, -turn / 6) * Basis(Vector3.RIGHT, angle / 3) * pose.basis
		skeleton.set_bone_global_pose(bones[bone], pose)


func _drive() -> void:
	sit(Vector3.ZERO, -.03)
	lean(.20)
	# The knees go out to both sides of the steering wheel.
	stand("L", Vector3(.15, -.36, .60), .30, -.12, 1.5)
	stand("R", Vector3(-.14, -.36, .63), -.26, -.16 + .03 * beat(5), 1.5)
	look(Vector3(1.1 * beat(1), .60 + .15 * beat(2, .1), 4), .8)
	var turn := .07 * beat(3) + .035 * beat(7, .2)
	var ring := Basis(Vector3.RIGHT, -WHEEL_TILT)
	for side: String in ["L", "R"]:
		var s := 1.0 if side == "L" else -1.0
		# Hands at a quarter to three; both go with the rim.
		var a := deg_to_rad(14) + s * turn
		var out := ring * Vector3(s * cos(a), 0, sin(a))
		var rim := ring * Vector3(-s * sin(a), 0, cos(a))
		# The palm lies on the rim from outside, the fingers close behind it.
		reach(side, Transform3D(_frame(rim, ring * Vector3(s * .30, -.95, 0)), WHEEL + out * WHEEL_RADIUS), Vector3(s * 1.0, -.9, -.2))
		curl(side, [54, 66, 40], .8)


# How the screwdriver lies in the hand: across the palm, blade ahead.
const TOOL := Transform3D(Basis(Vector3(1, 0, 0), Vector3(0, .55, .835), Vector3(0, -.835, .55)), Vector3(0, .008, .012))

func _fit() -> void:
	# A valve housing lies on the bench. The left hand holds it, the right one
	# turns a screw a little at a time and lifts the blade now and then.
	var axis := Vector3(-.66, .40, -.64).normalized()
	var off := during(.44, .58, .05)
	var valve := Transform3D(_frame(axis, Vector3(-.45, -.55, .6)), Vector3(.06, 1.000 + .003 * beat(2), .44))
	var tip := valve * Vector3(.012, .038, -.012) + axis * .05 * off
	var spin := .45 * beat(9) * (1.0 - off)
	var tool := Transform3D(_frame(-axis, Vector3(.55, -.35, .6)).rotated(axis, .5 + spin), tip + axis * .208)
	look(valve.origin.lerp(Vector3(.5, 1.05, .6), off), .9)
	reach("L", valve, Vector3(1, -.35, -.2))
	curl("L", [46, 56, 36], .8)
	reach("R", tool * TOOL.affine_inverse(), Vector3(-1, -.45, -.2))
	curl("R", [52, 66, 40], .9)
	held["Valve"].transform = at("L")
	held["Screwdriver"].transform = at("R") * TOOL


## Seat the hips at a place, leaning back by an angle; the recorded sway stays.
func sit(hips: Vector3, lean: float) -> void:
	var i: int = bones["Pelvis"]
	var pose := skeleton.get_bone_global_pose(i)
	var home: Vector3 = rest["Pelvis"].origin
	var sway := pose.origin - home
	pose.origin = hips + sway.limit_length(.03)
	pose.basis = Basis(Vector3.RIGHT, lean) * pose.basis
	skeleton.set_bone_global_pose(i, pose)


## Put a sole on a place: the point of the floor under the ankle, how far the
## toes turn out and point up, and how far the knee goes out.
func stand(side: String, sole: Vector3, turn: float, pitch := 0.0, knee := .15) -> void:
	var foot: Transform3D = rest[side + " Foot"]
	var under := Vector3(foot.origin.x, 0, foot.origin.z)
	step(side, Transform3D(Basis(Vector3.UP, turn) * Basis(Vector3.RIGHT, pitch), sole) * Transform3D(Basis(), -under),
		Vector3(knee if side == "L" else -knee, 1, .6))


## Where something held in a hand is now: origin inside the closed hand, +Y
## towards the thumb, +Z along the fingers. In the frame of the person.
func at(side: String) -> Transform3D:
	return skeleton.get_bone_global_pose(bones[side + " Hand"]) * grips[side]


static func _frame(thumb: Vector3, fingers: Vector3) -> Basis:
	var ahead := (fingers - thumb * fingers.dot(thumb)).normalized()
	return Basis(thumb.cross(ahead), thumb, ahead)


# The hollow of the hand, relative to its bone.
func _palm(side: String) -> Transform3D:
	var wrist: Transform3D = rest[side + " Hand"]
	var knuckle: Vector3 = (rest[side + " Finger2"].origin + rest[side + " Finger3"].origin) / 2
	var ahead: Vector3 = (knuckle - wrist.origin).normalized()
	var thumb: Vector3 = rest[side + " Finger1"].origin - rest[side + " Finger4"].origin
	thumb = (thumb - ahead * thumb.dot(ahead)).normalized()
	var palm := ahead.cross(thumb) * (1.0 if side == "L" else -1.0)
	return wrist.affine_inverse() * Transform3D(Basis(thumb.cross(ahead), thumb, ahead), knuckle + palm * .031 - ahead * .019)


## Put the hollow of a hand at a place, the elbow towards the given side.
func reach(side: String, goal: Transform3D, elbow: Vector3) -> void:
	_bend([side + " UpperArm", side + " Forearm", side + " Hand"], goal * grips[side].affine_inverse(), elbow)


## Put a foot at a place: the pose of its bone relative to the standing one.
func step(side: String, move: Transform3D, knee: Vector3) -> void:
	_bend([side + " Thigh", side + " Calf", side + " Foot"], move * rest[side + " Foot"], knee)


# Two bones towards an end pose. Both turn around the natural hinge of the elbow or
# knee, and the second takes half of the twist of the hand, so that sleeves do not wring.
func _bend(chain: Array, goal: Transform3D, pole: Vector3) -> void:
	var a: Transform3D = rest[chain[0]]
	var b: Transform3D = rest[chain[1]]
	var c: Transform3D = rest[chain[2]]
	var root := skeleton.get_bone_global_pose(bones[chain[0]]).origin
	var upper := a.origin.distance_to(b.origin)
	var lower := b.origin.distance_to(c.origin)
	var way := goal.origin - root
	var far := clampf(way.length(), absf(upper - lower) + .01, upper + lower - .002)
	short = maxf(short, absf(way.length() - far))
	way = way.normalized()
	var along := (upper * upper - lower * lower + far * far) / (2 * far)
	var side := (pole - way * pole.dot(way)).normalized()
	var bend := root + way * along + side * sqrt(maxf(upper * upper - along * along, 0))
	var tip := root + way * far
	var hinge := side.cross(way)
	var still := (b.origin - a.origin).cross(c.origin - b.origin).normalized()
	var first := _limb(bend - root, hinge) * _limb(b.origin - a.origin, still).inverse() * a.basis
	var second := _limb(tip - bend, hinge) * _limb(c.origin - b.origin, still).inverse() * b.basis
	var straight := second * b.basis.inverse() * c.basis
	var axis := (tip - bend).normalized()
	var spin := Quaternion((goal.basis * straight.inverse()).orthonormalized())
	var twist := 2 * atan2(Vector3(spin.x, spin.y, spin.z).dot(axis), spin.w)
	second = Basis(axis, wrapf(twist, -PI, PI) * .5) * second
	skeleton.set_bone_global_pose(bones[chain[0]], Transform3D(first, root))
	skeleton.set_bone_global_pose(bones[chain[1]], Transform3D(second, bend))
	skeleton.set_bone_global_pose(bones[chain[2]], Transform3D(goal.basis, tip))


static func _limb(along: Vector3, hinge: Vector3) -> Basis:
	var y := along.normalized()
	var x := (hinge - y * hinge.dot(y)).normalized()
	return Basis(x, y, x.cross(y))


## Close the fingers: degrees at the three joints, and how far the thumb folds in.
func curl(side: String, joints: Array, thumb: float) -> void:
	var hand: Transform3D = rest[side + " Hand"] * grips[side]
	var s := 1.0 if side == "L" else -1.0
	# Fingers bend around the line of the knuckles, towards the palm.
	var hinge := hand.basis.y * -s
	for f in 4:
		for j in 3:
			var angle: float = joints[j] * (1.0 + .05 * f) - 8.0
			_turn(side + " " + FINGERS[f] + ["", "1", "2"][j], hinge, deg_to_rad(angle))
	# The thumb first turns into the palm, then closes over the fingers.
	_turn(side + " Finger0", (hand.basis.z * s + hinge * .3).normalized(), deg_to_rad(34 * thumb))
	_turn(side + " Finger01", hand.basis.x, deg_to_rad(26 * thumb))
	_turn(side + " Finger02", hand.basis.x, deg_to_rad(34 * thumb))


# Turn a bone from its rest pose around an axis given in the resting body.
func _turn(bone: String, axis: Vector3, angle: float) -> void:
	var i: int = bones[bone]
	var parent := skeleton.get_bone_global_rest(skeleton.get_bone_parent(i)).basis.orthonormalized()
	skeleton.set_bone_pose_rotation(i, Quaternion((parent.inverse() * axis).normalized(), angle) * skeleton.get_bone_rest(i).basis.get_rotation_quaternion())


## Turn head and eyes towards a point in the frame of the person.
func look(target: Vector3, amount: float) -> void:
	for part in [["Neck", .35], ["Head", .75]]:
		var i: int = bones[part[0]]
		var pose := skeleton.get_bone_global_pose(i)
		var head: Transform3D = skeleton.get_bone_global_pose(bones["Head"])
		var facing: Basis = head.basis * rest["Head"].basis.inverse()
		var eye := head.origin + facing * Vector3(0, .09, .08)
		var from := facing.z.normalized()
		var to := (target - eye).normalized()
		var angle := minf(from.angle_to(to), .95) * amount * float(part[1])
		var axis := from.cross(to)
		if axis.length() > .001:
			pose.basis = Basis(axis.normalized(), angle) * pose.basis
			skeleton.set_bone_global_pose(i, pose)
	var skull: Transform3D = skeleton.get_bone_global_pose(bones["Head"])
	var turned: Basis = skull.basis * rest["Head"].basis.inverse()
	for side in ["L", "R"]:
		var i: int = bones[side + "Eye"]
		var pose := skeleton.get_bone_global_pose(i)
		var ahead := turned.z.normalized()
		var to := (target - pose.origin).normalized()
		var axis := ahead.cross(to)
		if axis.length() > .001:
			pose.basis = Basis(axis.normalized(), minf(ahead.angle_to(to), .35) * amount) * (turned * rest[side + "Eye"].basis)
			skeleton.set_bone_global_pose(i, pose)


func _blink() -> void:
	# Four times in a loop, at uneven moments.
	var shut := 0.0
	for moment: float in [.07, .31, .48, .83]:
		shut = maxf(shut, 1.0 - absf(clock - moment * period) / .09)
	for side in ["L", "R"]:
		for lid in [["Top", -.0095], ["Bottom", .0015]]:
			var i: int = bones[side + "EyeBlink" + lid[0]]
			var parent := skeleton.get_bone_global_rest(skeleton.get_bone_parent(i)).basis
			skeleton.set_bone_pose_position(i, skeleton.get_bone_rest(i).origin + parent.inverse() * Vector3(0, lid[1], .002) * smoothstep(0, 1, shut))
