extends Node3D
## Visual-only details on the active aircraft, in airframe coordinates.

const Aircraft := preload("res://flight/airframe/aircraft.gd")

const Wings := preload("res://flight/airframe/us_wings.gd")
const Sweep := preload("res://flight/airframe/sweep.gd")
const FOLD_PIVOT := Vector2(4.35, .675)
const WIDOW_BEACON := Vector3(5.04,2.51,8.65)
# Tail limits and pivot, then rudder line, in local metres (+Z aft).
const TAILS := {
	"Falcon": [Vector4(1.04,4.1,-.22,5.55), Vector3.ZERO],
	"Barak": [Vector4.ZERO, Vector3.ZERO], # Rigid hinges in wing_panels.gd.
	"Hornet": [Vector4(1,5.25,.52,7.23), Vector3(5.04,.52,3.26)],
	"Eagle": [Vector4(1.76,6.35,-.02,8.0), Vector3(7.42,.09,3.42)],
	"Strike": [Vector4(1.79,6.31,.25,8.0), Vector3(7.42,.09,3.83)],
	"Tomcat": [Vector4(2.02,5.30,.03,7.75), Vector3(8.15,.22,3.11)],
	"Flanker": [Vector4(1.8,5.64,.40,7.47), Vector3(6.34,.10,3.92)],
	"Fulcrum": [Vector4(1.74,5.32,-.15,6.42), Vector3(6.64,.27,1.72)],
	"Flagon": [Vector4(1.08,6.0,-.75,7.44), Vector3(7.59,1.04,2.38)],
	"Warthog": [Vector4.ZERO, Vector3.ZERO], # Rigid elevators and rudders.
	"Lightning": [Vector4.ZERO, Vector3.ZERO], # Rigid stabilators and rudders.
	"Widow": [Vector4.ZERO, Vector3.ZERO], # All-moving V-tail.
	"Kurnass": [Vector4.ZERO, Vector3.ZERO], # Rigid stabilators and rudder.
	"Typhoon": [Vector4.ZERO, Vector3.ZERO],
	"Mirage": [Vector4.ZERO, Vector3.ZERO],
	"Rafale": [Vector4.ZERO, Vector3.ZERO],
	"Gripen": [Vector4.ZERO, Vector3.ZERO],
	"Fishbed": [Vector4.ZERO, Vector3.ZERO],
	"Felon": [Vector4.ZERO, Vector3.ZERO], # Rigid stabilators and fins.
	"Raptor": [Vector4(0,10,0,0), Vector3(6.31,-.44,3.2)], # Rigid stabilators; canted rudders.
}
# How the crew sits: recline in degrees, then up and aft in metres from the exported seat, with
# the back pressed into the cushion and the helmet clear of the headrest and the glass.
const SEATS := {
	"Falcon": Vector3(18, 0, -.27),
	"Barak": Vector3(14, 0, .025),
	"Hornet": Vector3(8, -.02, -.215),
	"Eagle": Vector3(9, 0, .070),
	"Strike": Vector3(6, 0, .035),
	"Tomcat": Vector3(9, -.055, -.090),
	"Flanker": Vector3(18, 0, -.080),
	"Fulcrum": Vector3(18, -.015, .045),
	"Flagon": Vector3(5, 0, .035),
	"Warthog": Vector3(16, 0, .120),
	"Raptor": Vector3(20, 0, .038),
	"Felon": Vector3(18, 0, .015),
	"Lightning": Vector3(18, 0, .024),
	"Widow": Vector3(14, 0, .070),
	"Kurnass": Vector3(6, -.03, .033),
	"Gripen": Vector3(8, 0, -.080),
	"Typhoon": Vector3(18, 0, .014),
	"Mirage": Vector3(8, 0, -.095),
	"Rafale": Vector3(29, 0, -.198),
	"Fishbed": Vector3(13, -.03, -.16),
}
const REAR_SEATS := {
	"Hornet": Vector3(12, 0, -.24),
	"Eagle": Vector3(9, 0, .080),
	"Strike": Vector3(6, 0, .040),
	"Tomcat": Vector3(12, -.045, -.040),
	"Kurnass": Vector3(6, -.03, .034),
}
static var _unpainted: Shader
const LEVEL := .92 # The share of the recline that the head takes back.

var controls := preload("res://flight/airframe/wing_panels.gd").new()
var sweep := Sweep.new()
var brakes := preload("res://flight/airframe/airbrakes.gd").new()
const Runway := preload("res://flight/runway.gd")
var strip_test := Runway.Field.strip_index
var main_wheels := 0.0
var pedals := 0.0
var rest_tip: Vector3
var rest_trail: Vector3
var airframe := "Falcon"
var twin := false
var aircraft_label: String:
	get: return Aircraft.LABELS[airframe]
var closed_covers: MeshInstance3D
var gear_rate := 1.45 ## Share of the travel per second.
var own_legs := false ## The legs of the MiG-21 hide themselves: their doors are the skin of the closed bays.
## Doors that shut again once the leg is down, and how far they swing, in radians.
const SHUTTERS := {"NoseCover": 1.5, "PortCover": 1.3, "StarboardCover": -1.3}
var shutters := {}
const HOOK_TRAVEL := .82
var tail_hook: MeshInstance3D ## Only the naval Rafale has one that moves.
var trap := 0.0 ## How far it is asked down, 0 to 1. It comes with the gear.
var local_body := false
var gear := Node3D.new()
var flash := Node3D.new()
var mist := Node3D.new()
var port: MeshInstance3D
var starboard: MeshInstance3D
var vapor := ShaderMaterial.new()
var airbrake := -1.0 # From 0 to 1, or below 0 to go by the power.
var clock := 0.0
var extension := 0.0
var on_deck := false
var finish := ShaderMaterial.new()
var paints: Array[ShaderMaterial] = [finish]
var joints := ShaderMaterial.new()
var glass := ShaderMaterial.new()
var tabs: Array[MeshInstance3D] = []
var tails: Array[MeshInstance3D] = []
var wings: Array[MeshInstance3D] = []
var flash_height := 0.06
var trail_tip := Vector3(4.89, 0.045, 3.64)
var tip_flashes: Array[MeshInstance3D] = []
var rest_height: Dictionary[Node3D, float] = {}
var sky: Node3D
var pilot: MeshInstance3D
var helmet: MeshInstance3D
var recline := 0.0 # Of the pilot against the seat.
var elapsed := 0.0
var squat := 0.0


# Reuse the exported neck pivot, including in previously imported aircraft.
func _fit_seat(body: MeshInstance3D, head: MeshInstance3D, crew: Node3D, seat: Vector3) -> void:
	head.reparent(body)
	settle(body, head, crew, seat)


## Dress a body, with the head as its child, and lean it back in the seat.
static func settle(body: MeshInstance3D, head: MeshInstance3D, crew: Node3D, seat: Vector3) -> void:
	body.mesh = crew.get_node("FlightSuit").mesh
	head.mesh = crew.get_node("FlightHelmet").mesh
	body.position += Vector3(0, seat.y, seat.z)
	body.rotation.x = deg_to_rad(seat.x)
	head.rotation.x = -LEVEL * body.rotation.x
	_plug(head)


# The hose of the mask stays plugged in at the chest.
static func _plug(head: MeshInstance3D) -> void:
	head.set_instance_shader_parameter("turn", Vector2(head.rotation.x, head.rotation.y))


func _ready() -> void:
	var jet := get_node("../..")
	var crew := preload("res://models/aircrew.glb").instantiate()
	pilot = jet.get_node("Pilot")
	helmet = jet.get_node("Helmet")
	joints.shader = preload("res://flight/airframe/surfaces.gdshader")
	glass.shader = preload("res://flight/airframe/bubble.gdshader")
	for prefix in Aircraft.PATHS:
		if jet.has_node(prefix + "Body"):
			airframe = prefix
			break
	# Engine count, seats and fins are independent on the Su-15TM and F-35.
	var two_seats := airframe in ["Hornet", "Eagle", "Strike", "Tomcat", "Kurnass"]
	twin = two_seats or airframe in ["Flanker", "Fulcrum", "Flagon", "Warthog", "Raptor", "Felon", "Widow", "Typhoon", "Rafale"]
	_fit_seat(pilot, helmet, crew, SEATS[airframe] if jet.has_node(airframe + "Body") else Vector3.ZERO)
	recline = pilot.rotation.x
	if two_seats:
		var rear := jet.get_node("RearPilot")
		_fit_seat(rear, jet.get_node("RearHelmet"), crew, REAR_SEATS[airframe])
		rear.reparent(pilot)
	crew.free()
	closed_covers = jet.get_node_or_null(airframe + "Closed")
	local_body = jet.has_node(airframe + "Body")
	if local_body:
		_paint_body(jet.get_node(airframe + "Body"))
		if airframe == "Tomcat":
			sweep.fit(jet)
		controls.fit(jet.get_node(airframe + "Body"), airframe)
		jet.get_node(airframe + "Canopy").material_override = glass
		if airframe == "Kurnass":
			jet.get_node("KurnassRearCanopy").material_override = glass
		if airframe in ["Felon", "Widow", "Kurnass", "Gripen", "Typhoon", "Mirage", "Rafale", "Fishbed"]:
			jet.get_node(airframe + "Windscreen").material_override = glass
		if airframe == "Rafale":
			jet.get_node("RafaleRearGlass").material_override = glass
			tail_hook = jet.get_node("RafaleHook")
			for door in SHUTTERS:
				shutters[jet.get_node("Rafale" + door)] = SHUTTERS[door]
		if airframe == "Fishbed":
			_share_skin(jet)
		if airframe == "Felon":
			jet.get_node("FelonTailLens").reparent(jet.get_node("FelonBody/PortFinRudder"))
	else:
		_pacific(jet)
	add_child(brakes)
	brakes.setup(airframe, local_body)
	add_child(gear)
	own_legs = airframe == "Fishbed"
	if own_legs:
		gear_rate = .4
	gear.visible = own_legs
	add_child(flash)
	add_child(mist)
	mist.visible = false
	vapor.shader = preload("res://flight/airframe/mist.gdshader")
	var tip := Vector3(4.93,0.045,1.82)
	var tail := Vector3(0,3.37,5.86)
	if airframe == "Typhoon":
		tip = Vector3(5.36,.129,3.396)
		trail_tip = Vector3(5.31,.2,5.43)
		tail = Vector3(0,3.56,7.92)
	elif airframe == "Rafale":
		tip = Vector3(5.25,-.07,3.09)
		trail_tip = Vector3(5.29,.14,5.31)
		tail = Vector3(0,3.94,7.2)
	elif airframe == "Fishbed":
		tip = Vector3(3.577,-.42,2.70)
		trail_tip = Vector3(3.577,-.42,3.36)
		tail = Vector3(0,2.27,7.44)
	elif airframe == "Mirage":
		tip = Vector3(4.535,-.28,4.405)
		trail_tip = tip
		tail = Vector3(0,3.404,6.6)
	elif airframe == "Gripen":
		tip = Vector3(4.265,-.119,2.85)
		trail_tip = Vector3(4.265,-.125,4.58)
		tail = Vector3(0,2.714,6.45)
	elif airframe == "Widow":
		tip = Vector3(6.634,.269,1.90)
		trail_tip = Vector3(6.634,.277,2.40)
		tail = WIDOW_BEACON
	elif airframe == "Lightning":
		tip = Vector3(6.54,.56,3.124)
		trail_tip = Vector3(6.58,.521,3.97)
		tail = Vector3(2.36,3.23,6.43)
	elif airframe == "Felon":
		tip = Vector3(7.085,.325,4.466)
		trail_tip = Vector3(7.085,.335,5.021)
		tail = Vector3(3.37,2.567,6.51)
	elif airframe == "Raptor":
		tip = Vector3(6.31,-.02,3.82)
		trail_tip = Vector3(6.75,-.04,4.23)
		tail = Vector3(2.98,3.17,6.06)
	elif airframe == "Warthog":
		tip = Vector3(8.59,.78,-.35)
		trail_tip = Vector3(8.68,.83,1.48)
		tail = Vector3(2.89,2.84,6.8)
	elif airframe == "Kurnass":
		tip = Vector3(5.90,.40,2.50)
		trail_tip = Vector3(5.90,.40,3.83)
		tail = Vector3(0,3.49,8.35)
	elif airframe == "Flagon":
		tip = Vector3(4.67,-.64,3.67)
		trail_tip = Vector3(4.67,-.64,4.52)
		tail = Vector3(0,2.61,8.5)
	elif airframe == "Fulcrum":
		tip = Vector3(5.665,-.184,4.32)
		trail_tip = Vector3(5.62,-.182,5.05)
		tail = Vector3(1.98,2.72,6.84)
	elif airframe == "Flanker":
		tip = Vector3(7.37,.745,5.40)
		trail_tip = Vector3(7.29,.66,6.095)
		tail = Vector3(2.14,4.14,7.23)
	elif airframe == "Tomcat":
		tip = Vector3(10.08,.56,3.4)
		trail_tip = Vector3(10.08,.56,4.10)
		tail = Vector3(1.55,3.18,8.9)
	elif airframe == "Strike":
		tip = Vector3(6.64,.54,4.12)
		trail_tip = Vector3(6.63,.54,4.45)
		tail = Vector3(1.76,3.91,8.35)
	elif airframe == "Eagle":
		tip = Vector3(6.45,.34,4.12)
		trail_tip = Vector3(6.40,.32,4.71)
		tail = Vector3(1.73,3.52,8.26)
	elif airframe == "Hornet":
		tip = Vector3(6.48,0.53,3.3)
		trail_tip = Vector3(6.40,0.52,4.04)
		tail = Vector3(1.83,3.42,6.46)
	elif airframe == "Barak":
		tip = Vector3(4.682,-.111,2.51)
		trail_tip = Vector3(4.682,.009,2.52)
		tail = Vector3(0,3.218,6.26)
	elif local_body:
		tip = Vector3(4.56,-0.03,2.42)
		trail_tip = Vector3(4.60,0.006,3.13)
		tail = Vector3(0,3.14,6.27)
	rest_tip = tip
	rest_trail = trail_tip
	if local_body:
		flash_height = trail_tip.y
	port = beacon(self, Vector3(-tip.x,tip.y,tip.z), Color("ff2115"), 0.96)
	starboard = beacon(self, tip, Color("17ff94"), 0.96)
	if tail.x != 0:
		beacon(flash, Vector3(-tail.x,tail.y,tail.z), Color("ff2612"), 1.82)
	beacon(flash, tail, Color("ff2612"), 1.82)
	for label in ["Nose", "Port", "Starboard"]:
		var leg: Node3D = preload("res://flight/airframe/fishbed_gear.gd").new() if own_legs \
			else preload("res://flight/airframe/rig.gd").new()
		gear.add_child(leg)
		leg.attach(jet, self, label)
		# These legs are folded by now, and their wheels lie elsewhere.
		main_wheels = leg.position.z + (leg.rest.Wheel.z if own_legs else leg.wheel.position.z)
	# Fit before recording ground compression, including multi-mesh groups.
	Wings.fit(jet, airframe)
	preload("res://flight/airframe/us_native.gd").fit(jet, airframe)
	var wing_parts := Wings.EAGLE_PARTS if airframe == "Eagle" else Wings.PARTS
	if airframe == "Fulcrum":
		wing_parts = preload("res://flight/airframe/flanker_stores.gd").KIT.parts
	elif airframe == "Typhoon":
		wing_parts = preload("res://flight/airframe/typhoon_stores.gd").KIT.parts
	elif airframe == "Gripen":
		wing_parts = preload("res://flight/airframe/gripen_stores.gd").KIT.parts
	elif airframe == "Mirage":
		wing_parts = preload("res://flight/airframe/mirage_stores.gd").KIT.parts
	elif airframe == "Rafale":
		wing_parts = preload("res://flight/airframe/rafale_stores.gd").KIT.parts
	elif airframe == "Fishbed":
		wing_parts = preload("res://flight/airframe/fishbed_stores.gd").KIT.parts
	elif airframe == "Warthog":
		wing_parts = preload("res://flight/airframe/warthog_stores.gd").KIT.parts
	for part in jet.get_children():
		if (part is MeshInstance3D or part == get_parent() or part.name in wing_parts
				or part.name in Wings.Block52.kit.parts or part.name in ["WingArt", "Sparrows"]):
			rest_height[part as Node3D] = part.position.y
	for side in [-1,1]:
		var aft := trail_tip * Vector3(side,1,1) if local_body else Vector3(4.91*side,flash_height,3.65)
		tip_flashes.append(beacon(flash, aft, Color("dbefff"), 1.47))
		var veil := piece(mist, preload("res://flight/airframe/airflow.gd").wing(side), Vector3.ZERO, vapor)
		if airframe == "Widow":
			# The diamond wing narrows toward the tip on both edges.
			veil.basis = Basis(Vector3(.94,0,-.32*side), Vector3.UP, Vector3.BACK*1.44)
			veil.position = Vector3(1.86*side,.27,.8)
		elif airframe == "Typhoon":
			veil.scale = Vector3(1.05,1,1.35)
			veil.position = Vector3(0,.11,1.25)
		elif airframe == "Rafale":
			veil.scale = Vector3(1.03,1,1.24)
			veil.position = Vector3(0,.12,1.35)
		elif airframe == "Fishbed":
			veil.scale = Vector3(.71,1,1.0)
			veil.position = Vector3(0,-.28,.75)
		elif airframe == "Mirage":
			veil.scale = Vector3(.91,1,1.08)
			veil.position = Vector3(0,-.17,1.6)
		elif airframe == "Gripen":
			veil.scale = Vector3(.81,1,1.05)
			veil.position = Vector3(0,-.132,1.52)
		elif airframe == "Lightning":
			veil.scale = Vector3(1.31,1,1.20)
			veil.position = Vector3(0,.55,.42)
		elif airframe == "Felon":
			veil.scale = Vector3(1.4,1,1.52)
			veil.position = Vector3(0,.41,.83)
		elif airframe == "Raptor":
			veil.scale = Vector3(1.33,1,1.39)
			veil.position = Vector3(0,.10,.46)
		elif airframe == "Warthog":
			# Flatten the fighter's swept leading edge and follow the rising outer wing.
			veil.basis = Basis(Vector3(1.71, .15 * side, -.39 * side), Vector3.UP, Vector3.BACK * .69)
			veil.position = Vector3(0,.15,.25)
		elif airframe == "Kurnass":
			veil.basis = Basis(Vector3(1.18,.08*side,0), Vector3.UP, Vector3.BACK*1.07)
			veil.position.y = -.03
		elif airframe == "Flagon":
			veil.scale = Vector3(.92,1,1.04)
			veil.position = Vector3(0,-.55,.91)
		elif airframe == "Fulcrum":
			veil.scale = Vector3(1.12,1,1.25)
			veil.position = Vector3(0,-.075,.91)
		elif airframe == "Flanker":
			veil.scale = Vector3(1.46,1,1.52)
			veil.position = Vector3(0,.82,.59)
		elif airframe == "Tomcat":
			veil.scale = Vector3(2.04,1,1.15)
			veil.position = Vector3(0,.56,.61)
		elif airframe in ["Eagle", "Strike"]:
			veil.scale = Vector3(1.31,1,1.37)
			veil.position.y = .58 if airframe == "Strike" else .42
		elif airframe == "Hornet":
			veil.scale = Vector3(1.31,1,1.15)
			veil.position.y = 0.55
		veil.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## The camouflage reaches the end of the MiG-21, where its engine opens into the same surface. Nobody paints that.
static func _bare_engine(paint: Shader) -> Shader:
	if not _unpainted:
		const MASK := "if (scheme > 0 && "
		assert(MASK in paint.code)
		_unpainted = Shader.new()
		_unpainted.code = paint.code.replace(MASK, MASK + "!(shell.z > 3.5 && length(shell.xy - vec2(0.0, 0.005)) < 0.535) && ")
	return _unpainted


func _paint_body(body: MeshInstance3D) -> void:
	# Local models can split their skin across separate UV maps. Share
	# animation and paint controls without replacing the artist's textures.
	for i in body.mesh.get_surface_count():
		var paint := body.mesh.surface_get_material(i) as StandardMaterial3D
		# The second surface of both Dassaults is beacon glass, not a second skin.
		if airframe in ["Mirage", "Rafale"] and paint.resource_name == "Glass":
			continue
		if i > 0:
			paints.append(ShaderMaterial.new())
		var material := paints[i]
		material.shader = preload("res://flight/airframe/falcon.gdshader")
		if airframe == "Fishbed":
			material.shader = _bare_engine(material.shader)
		# Both exports weld the trailing edges to the wing skin.
		if airframe == "Hornet":
			material.set_shader_parameter("flap_span", Vector4(1.25,6.38,4.35,.67))
			material.set_shader_parameter("flap_line", Vector3(2.82,.135,4.48))
		elif airframe == "Flagon":
			material.set_shader_parameter("flap_span", Vector4(1.03,4.31,2.70,-.61))
			material.set_shader_parameter("flap_line", Vector3(4.01,0,4.58))
		else:
			material.set_shader_parameter("flap_span", Vector4.ZERO)
		if airframe == "Flanker":
			# The tip rail extends aft of the stabilator's leading edge.
			material.set_shader_parameter("tail_span", 4.9)
		material.set_shader_parameter("stabilator", TAILS[airframe][0])
		material.set_shader_parameter("rigid_tail", airframe in ["Barak", "Warthog", "Felon", "Lightning", "Widow", "Kurnass", "Gripen", "Typhoon", "Mirage", "Rafale", "Fishbed"])
		material.set_shader_parameter("fin_line", TAILS[airframe][1])
		material.set_shader_parameter("toe_brake", airframe in ["Hornet", "Flanker", "Raptor"])
		material.set_shader_parameter("tomcat", airframe == "Tomcat")
		material.set_shader_parameter("fulcrum", airframe == "Fulcrum")
		material.set_shader_parameter("flagon", airframe == "Flagon")
		material.set_shader_parameter("fold_pivot", FOLD_PIVOT)
		material.set_shader_parameter("twin", twin)
		material.set_shader_parameter("livery", paint.albedo_texture)
		material.set_shader_parameter("wear", paint.roughness_texture)
		material.set_shader_parameter("rivets", paint.normal_texture)
		material.set_shader_parameter("diffuse_only", airframe in ["Strike", "Tomcat"])
		body.set_surface_override_material(i, material)


## The frame of the canopy and the plates of the gear are cut from the skin of the MiG-21. The import makes dull
## paint of their bare metal. The frame gets the camouflage as well: it lies still, so it can share the frame of the body.
func _share_skin(jet: Node3D) -> void:
	var body := jet.get_node(airframe + "Body") as MeshInstance3D
	var skin := body.mesh.surface_get_material(0) as StandardMaterial3D
	var metal := skin.duplicate() as StandardMaterial3D
	metal.metallic = 1.0
	var hood := jet.get_node(airframe + "Frame") as MeshInstance3D
	for part: MeshInstance3D in jet.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count() if part != body else 0:
			if part.mesh.surface_get_material(i) == skin:
				part.set_surface_override_material(i, finish if part == hood else metal)
	var offset := hood.position - body.position
	var shifted := ArrayMesh.new()
	for i in hood.mesh.get_surface_count():
		var arrays := hood.mesh.surface_get_arrays(i)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		for j in points.size():
			points[j] += offset
		arrays[Mesh.ARRAY_VERTEX] = points
		shifted.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		shifted.surface_set_material(i, hood.get_active_material(i))
	hood.mesh = shifted
	hood.position = body.position


func _pacific(jet: Node3D) -> void:
	finish.shader = preload("res://flight/airframe/finish.gdshader")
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


func environment(weather: Node3D, bay: Node3D) -> void:
	sky = weather
	var field: Texture2D = sky.atmosphere.get_shader_parameter("field")
	glass.set_shader_parameter("field", field)
	for material in paints:
		material.set_shader_parameter("field", field)
	glass.set_shader_parameter("bay", bay.BAY)
	glass.set_shader_parameter("south", preload("res://scenery/airport/peninsula.jpg"))
	glass.set_shader_parameter("gate_uv", bay.GATE_UV)
	glass.set_shader_parameter("map_span", bay.SPAN)


func animate(plane: RefCounted, dt: float) -> void:
	if sky:
		for material in paints:
			material.set_shader_parameter("sun", sky.direction)
			material.set_shader_parameter("cloud_time", sky.drift)
			material.set_shader_parameter("front_cycle", sky.front_cycle)
		glass.set_shader_parameter("sun", sky.direction)
		glass.set_shader_parameter("drift", sky.drift)
		glass.set_shader_parameter("front_cycle", sky.front_cycle)
		glass.set_shader_parameter("storm", sky.storm)
		glass.set_shader_parameter("night", sky.night_amount)

	elapsed += dt
	var lean := clampf(plane.roll, -1.0, 1.0)
	var follow := 1.0 - exp(-5.0 * dt)
	pilot.rotation.z = lerpf(pilot.rotation.z, 0.076 * lean, follow)
	pilot.rotation.x = recline + 0.017 * sin(elapsed * 1.8)
	helmet.rotation.y = lerpf(helmet.rotation.y, 0.48 * lean + 0.12 * sin(elapsed * 1.1), follow)
	helmet.rotation.x = -LEVEL * recline - 0.22 * plane.pitch + 0.045 * sin(elapsed * 2.2)
	_plug(helmet)

	# Let the shell settle on the tires without changing the flight transform.

	var contact: bool = extension == 1.0 and (on_deck or plane.position.y <= Runway.FLOOR + 0.01 \
		+ main_wheels * sin(maxf(plane.pitch, 0)) \
		and strip_test.call(plane.position) >= 0)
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


func pose(pitch: float, bank: float, speed := 160.0, power := .5, fold := 0.0) -> void:
	# Pose directly from arcade attitude so replays don't need an animation clock.
	var aileron := 0.46 * clampf(bank, -1.0, 1.0)
	var rudder := clampf(aileron + pedals * .46, -.46, .46)
	var landing := (1.0 - smoothstep(90, 157, speed)) * (.35 + .65 * extension)
	var braking := (1.0 - smoothstep(.04, .25, power) if airbrake < 0 else airbrake) * smoothstep(80, 145, speed)
	brakes.pose(braking)
	if airframe == "Fishbed":
		controls.blocked = get_node("../../FishbedPylon3").is_visible_in_tree() if has_node("../../FishbedPylon3") else false
	var lift := deg_to_rad(95) * fold if airframe == "Hornet" else 0.0
	if not local_body:
		finish.set_shader_parameter("rudder", rudder)
	joints.set_shader_parameter("rudder", rudder)
	# Keep the hinge, fixed skin, lights and vapor in the same frame.
	var flex := 0.0
	if not local_body or airframe == "Hornet":
		flex = 0.039 * smoothstep(0.0, 1.36, absf(bank))
		Wings.pose(get_node("../.."), FOLD_PIVOT, lift, flex)
	else:
		controls.pose(bank, landing, speed, pitch, rudder, braking)
	vapor.set_shader_parameter("flex", flex)
	if local_body:
		for material in paints:
			material.set_shader_parameter("aileron", aileron)
			material.set_shader_parameter("landing", landing)
			material.set_shader_parameter("braking", braking)
			material.set_shader_parameter("rudder", rudder)
			material.set_shader_parameter("fold", lift)
			material.set_shader_parameter("pitch", pitch)
			material.set_shader_parameter("flex", flex)
	var tip := rest_tip
	tip.y += flex * (tip.x - 1.54)
	trail_tip = rest_trail
	trail_tip.y += flex * (trail_tip.x - 1.54) if local_body else tip.y - rest_tip.y
	if airframe == "Tomcat":
		var angle := deg_to_rad(46) * smoothstep(170, 310, speed)
		sweep.pose(angle)
		var turn := Sweep.hinge(1, angle)
		tip = turn * tip
		trail_tip = turn * trail_tip
		for i in 2:
			var veil := mist.get_child(i) as MeshInstance3D
			veil.transform = Sweep.hinge(2*i-1, angle) * Transform3D(
				Basis.from_scale(Vector3(2.04,1,1.15)), Vector3(0,.56,.61))
	elif airframe == "Widow":
		# The port and starboard fin lights precede the wingtip strobes.
		for panel in controls.panels:
			if panel.kind == "Ruddervator":
				var pin := WIDOW_BEACON * Vector3(panel.side,1,1)
				flash.get_child(int(panel.side > 0)).position = panel.transform * pin
	elif lift > 0:
		var pivot := Vector3(FOLD_PIVOT.x, FOLD_PIVOT.y, 0)
		var turn := Basis(Vector3.BACK, lift)
		tip = pivot + turn * (tip - pivot)
		trail_tip = pivot + turn * (trail_tip - pivot)
	starboard.position = tip
	port.position = tip * Vector3(-1,1,1)
	if local_body:
		tip_flashes[1].position = trail_tip
		tip_flashes[0].position = trail_tip * Vector3(-1,1,1)
	else:
		for light in tip_flashes:
			light.position.y = flash_height + flex * (absf(light.position.x) - 1.54)
	for i in wings.size():
		var side := signf(wings[i].position.x)
		wings[i].rotation.z = side * flex
		tabs[i].rotation = Vector3(landing * .45 + side * clampf(bank, -1.0, 1.0) * 0.47, 0, side * flex)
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
	extension = move_toward(extension, float(down), dt * gear_rate)
	gear.visible = extension > 0.0 or own_legs
	if closed_covers:
		closed_covers.visible = not gear.visible
	for door: Node3D in shutters:
		door.visible = gear.visible
		door.rotation.z = shutters[door] * smoothstep(0, .2, extension) * (1 - smoothstep(.8, 1, extension))
	if tail_hook:
		tail_hook.rotation.x = HOOK_TRAVEL * trap * extension
	for arm in gear.get_children():
		arm.deploy(extension)
	mist.visible = strength > 0.01
	if mist.visible:
		vapor.set_shader_parameter("strength", strength)
		vapor.set_shader_parameter("tint", Color("657ba3") if night else Color("def2ff"))
