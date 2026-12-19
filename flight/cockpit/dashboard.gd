extends Node3D
## Remount the outer four faces of the same live instrument atlas. The
## original center horizon, compass and two toggles stay in the pilot's scan.

const SEAL := Color("0d131b")
const STEEL := Color("687d8c")
const BODY := Color("273440")
const TrimKit := preload("res://flight/cockpit/trim_kit.gd")
var screens := ImmediateMesh.new()
var materials := {}
var kit: TrimKit

func fit(aircraft: String, displays: ShaderMaterial) -> void:
	name = aircraft
	if aircraft in TrimKit.STATIONS:
		kit = TrimKit.new(aircraft)
	for s in [-1, 1]:
		match aircraft:
			"Hornet": _hornet(s)
			"Eagle": _eagle(s)
			"Strike": _strike(s)
			"Tomcat": _tomcat(s)
			"Flanker": _flanker(s)
			"Fulcrum": _fulcrum(s)
			"Flagon": _flagon(s)
			"Warthog": _warthog(s)
			"Raptor": _raptor(s)
			"Felon": _felon(s)
			"Lightning": _lightning(s)
			"Widow": _widow(s)
			"Kurnass": _kurnass(s)
			"Mirage": _mirage(s)
			"Gripen": _gripen(s)
			"Typhoon": _typhoon(s)
	if screens.get_surface_count():
		_part(screens, Vector3.ZERO, displays)
	if kit:
		var alloy := StandardMaterial3D.new()
		alloy.vertex_color_use_as_albedo = true
		alloy.vertex_color_is_srgb = true
		alloy.metallic = .35
		alloy.roughness = .4
		alloy.emission_enabled = true
		alloy.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
		alloy.emission = Color.WHITE
		alloy.emission_energy_multiplier = .27
		_part(kit.build(), Vector3.ZERO, alloy).name = "TrimKit"
		kit = null

func _hornet(s: int) -> void:
	# Raised green display pods with a recessed button bank and outboard clocks.
	var accent := Color("72f4ba")
	_box(s*.272, -.307, -.638, .333, .214, .059, BODY)
	_box(s*.191, -.243, -.634, .171, .207, .063, STEEL)
	_box(s*.191, -.243, -.603, .164, .199, .018, SEAL)
	_box(s*.191, -.144, -.604, .178, .012, .075, BODY)
	_face(s, true, .191, -.235, .136)
	for i in 6:
		var x := s*(.127+i*.025)
		for y in [-.166, -.307]:
			_box(x, y, -.589, .017, .015, .016, BODY)
			_box(x, y+.002, -.580, .009, .003, .003, accent if i%3 == 0 else STEEL)
	_round(s, .357, -.281, .137, accent)
	for i in 4:
		_knob(s*(.302+i*.037), -.38, .011, STEEL)

func _eagle(s: int) -> void:
	# A broad flush glass strip with a chamfered shoulder and ice-blue edge.
	var accent := Color("6ccaf7")
	_box(s*.274, -.291, -.637, .34, .236, .061, BODY)
	_box(s*.274, -.266, -.608, .332, .183, .016, SEAL)
	_box(s*.274, -.166, -.625, .34, .016, .075, STEEL)
	_box(s*.274, -.166, -.586, .314, .003, .004, accent)
	_box(s*.461, -.214, -.625, .018, .112, .055, BODY, s*.37)
	_face(s, false, .192, -.263, .157)
	_face(s, true, .354, -.262, .157)
	for i in 9:
		var x := s * (.132+i*.035)
		_box(x, -.374, -.602, .028, .022, .018, SEAL)
		_box(x, -.369, -.592, .014, .003, .003, accent if i%4 == 0 else STEEL)

func _strike(s: int) -> void:
	# Stepped sun shades and brass-rimmed clocks sit above low side trays.
	var brass := Color("cc9c61")
	_box(s*.273, -.312, -.639, .335, .201, .065, Color("383935"))
	_box(s*.199, -.239, -.636, .185, .2, .073, SEAL)
	_box(s*.199, -.143, -.626, .188, .016, .101, BODY)
	_box(s*.34, -.188, -.63, .146, .017, .076, BODY, -s*.69)
	_round(s, .199, -.238, .159, brass)
	_box(s*.367, -.307, -.606, .147, .126, .017, SEAL)
	_face(s, true, .367, -.307, .137)
	for i in 3:
		_knob(s*(.146+i*.052), -.362, .017, brass)
	for i in 5:
		_box(s*(.313+i*.025), -.385, -.598, .014, .007, .019,
			Color("ffad48") if i < 2 else SEAL)

func _tomcat(s: int) -> void:
	# A low sea-gray panel with large, proud clock rims and outboard annunciators.
	var gray := Color("506567")
	var ivory := Color("e6deba")
	_box(s*.271, -.292, -.638, .33, .239, .06, gray)
	_box(s*.271, -.174, -.629, .337, .013, .081, SEAL)
	_round(s, .201, -.263, .168, ivory)
	_box(s*.364, -.279, -.608, .14, .12, .024, SEAL)
	_face(s, true, .364, -.279, .128)
	for i in 4:
		var x := s*(.316+i*.032)
		_box(x, -.2, -.605, .025, .014, .011, Color("efab4e") if i == 0 else BODY)
		_knob(x, -.37, .013, STEEL)

func _flanker(s: int) -> void:
	var teal := Color("376f76")
	_box(s*.271, -.29, -.636, .338, .235, .059, teal)
	_box(s*.27, -.262, -.605, .324, .175, .017, SEAL)
	_box(s*.271, -.173, -.61, .347, .015, .082, BODY)
	_face(s, true, .19, -.26, .15)
	_face(s, false, .352, -.26, .15)
	for i in 6:
		_box(s*(.154+i*.046), -.37, -.601, .03, .018, .014, STEEL if i else SEAL)
	_knob(s*.412, -.37, .015, SEAL)

func _fulcrum(s: int) -> void:
	# Round instruments flank the horizon; the auxiliary faces sit in
	# recessed boxes under the sloped shoulders of the blue-green panel.
	var enamel := Color("44797a")
	_box(s*.271, -.292, -.638, .336, .224, .059, enamel)
	_box(s*.195, -.173, -.615, .186, .016, .07, SEAL)
	_box(s*.36, -.194, -.625, .161, .016, .067, BODY, -s*.24)
	_round(s, .195, -.269, .144, STEEL)
	_box(s*.361, -.285, -.607, .138, .126, .023, SEAL)
	_face(s, true, .361, -.285, .122)
	for i in 4:
		_knob(s*(.139+i*.038), -.371, .011, SEAL)
	for i in 3:
		_box(s*(.314+i*.044), -.372, -.60, .034, .012, .012, Color("f6ae45") if i == 0 else STEEL)

func _flagon(s: int) -> void:
	var enamel := Color("437d79")
	_box(s*.271, -.292, -.638, .337, .239, .06, enamel)
	_box(s*.28, -.17, -.62, .32, .012, .078, SEAL)
	_round(s, .196, -.257, .15, BODY)
	_box(s*.357, -.28, -.61, .14, .119, .022, BODY)
	_face(s, true, .357, -.28, .126)
	for i in 4:
		_box(s*(.299+i*.039), -.2, -.60, .027, .011, .012, Color("fab75f") if i == 0 else SEAL)
		_knob(s*(.146+i*.045), -.367, .012, STEEL)

func _kurnass(s: int) -> void:
	# Round instruments under a deep glare shield, with amber caution lights.
	var graphite := Color("394244")
	_box(s*.271, -.294, -.638, .34, .235, .06, graphite)
	_box(s*.264, -.174, -.623, .325, .018, .096, SEAL)
	_round(s, .198, -.266, .158, STEEL)
	_box(s*.361, -.297, -.609, .146, .129, .023, SEAL)
	_face(s, true, .361, -.297, .131)
	for i in 4:
		_box(s*(.313+i*.032), -.207, -.603, .024, .012, .012, Color("ffa846") if i < 2 else SEAL)
		_knob(s*(.146+i*.039), -.371, .012, STEEL)

func _warthog(s: int) -> void:
	# Square displays beside the center instruments, analog gauges outboard.
	_box(s*.271, -.292, -.638, .336, .224, .059, BODY)
	_box(s*.199, -.255, -.605, .18, .18, .024, SEAL)
	_face(s, true, .199, -.255, .144)
	for i in 5:
		for y in [-.181, -.329]:
			_box(s*(.139+i*.03), y, -.589, .015, .012, .009, STEEL)
	_round(s, .364, -.263, .128, STEEL)
	for i in 3:
		_knob(s*(.314+i*.049), -.368, .014, Color("f5ac42") if i == 0 else STEEL)

func _raptor(s: int) -> void:
	# Raised inboard displays with smaller side repeaters under stepped brows.
	_box(s*.271, -.292, -.638, .34, .232, .06, BODY)
	_box(s*.202, -.251, -.611, .187, .208, .03, SEAL)
	_box(s*.202, -.144, -.62, .197, .014, .088, BODY)
	_face(s, true, .202, -.25, .162)
	_box(s*.368, -.291, -.61, .14, .16, .025, SEAL)
	_box(s*.368, -.208, -.616, .145, .013, .071, BODY)
	_face(s, false, .368, -.29, .129)
	for i in 6:
		var x := s*(.132+i*.028)
		for y in [-.159, -.344]:
			_box(x, y, -.592, .017, .011, .012, STEEL)
		_box(s*(.313+i*.021), -.186, -.604, .015, .007, .01, Color("7de2cd") if i < 2 else SEAL)

func _felon(s: int) -> void:
	# Two wide glass panels flank the horizon under blue-gray glare shields.
	var enamel := Color("36555d")
	_box(s*.271, -.292, -.638, .34, .232, .06, enamel)
	_box(s*.271, -.262, -.607, .334, .187, .024, SEAL)
	_box(s*.271, -.165, -.624, .346, .015, .087, BODY)
	_face(s, true, .19, -.261, .158)
	_face(s, false, .352, -.261, .158)
	for i in 7:
		var x := s*(.164+i*.035)
		_box(x, -.371, -.598, .029, .019, .016, SEAL)
		_box(x, -.369, -.589, .015, .003, .003, Color("7de2cd") if i%3 == 0 else STEEL)
	for x in [.13, .412]:
		_knob(s*x, -.371, .014, STEEL)

func _lightning(s: int) -> void:
	# Two flush display strips with touch targets below the shared brow.
	_box(s*.271, -.289, -.636, .344, .244, .06, BODY)
	_box(s*.271, -.277, -.603, .338, .214, .028, SEAL)
	_box(s*.271, -.165, -.622, .348, .012, .094, BODY)
	_face(s, false, .195, -.268, .166)
	_face(s, true, .355, -.253, .146)
	for i in 4:
		var x := s*(.302+i*.035)
		_box(x, -.337, -.588, .029, .025, .004, BODY)
		_box(x, -.337, -.585, .012, .003, .002, Color("82dacf"))
	_knob(s*.41, -.37, .012, STEEL)

func _typhoon(s: int) -> void:
	_box(s*.271, -.301, -.649, .34, .243, .07, BODY)
	_box(s*.208, -.279, -.608, .197, .201, .030, SEAL)
	_box(s*.377, -.309, -.608, .133, .143, .030, SEAL)
	_face(s, false, .208, -.279, .169)
	_face(s, true, .377, -.309, .113)
	for i in 6:
		_box(s*(.139+.027*i), -.389, -.589, .018, .009, .011, STEEL)
		_box(s*(.322+.022*i), -.219, -.594, .016, .009, .009, Color("86e2cf") if i < 2 else SEAL)
	_knob(s*.391, -.394, .013, STEEL)

func _mirage(s: int) -> void:
	# Round flight instruments flank the central panel; recessed scopes sit outboard.
	_box(s*.271, -.297, -.643, .34, .245, .066, BODY)
	_round(s, .192, -.278, .151, STEEL)
	_box(s*.352, -.274, -.608, .153, .170, .029, SEAL)
	_face(s, true, .352, -.274, .134)
	for i in 5:
		_box(s*(.299+.026*i), -.369, -.596, .017, .011, .012, STEEL)
		_box(s*(.14+.025*i), -.191, -.605, .018, .008, .015, Color("8fffc1") if i == 0 else SEAL)
	for x in [.148, .233, .412]:
		_knob(s*x, -.39, .012, STEEL)

func _gripen(s: int) -> void:
	_box(s*.27, -.30, -.64, .342, .254, .06, BODY)
	_box(s*.20, -.277, -.61, .184, .194, .035, SEAL)
	_box(s*.365, -.277, -.61, .138, .149, .035, SEAL)
	_face(s, false, .20, -.274, .163)
	_face(s, true, .365, -.271, .124)
	for i in 5:
		_box(s*(.139+.030*i), -.359, -.588, .017, .011, .009, STEEL)
		_box(s*(.309+.027*i), -.19, -.598, .021, .006, .012, Color("8fffc8"))
	_knob(s*.365, -.377, .016, STEEL)

func _widow(s: int) -> void:
	# Stepped display banks with a narrow annunciator strip above each outer screen.
	_box(s*.271, -.297, -.638, .34, .246, .06, BODY)
	_box(s*.195, -.253, -.606, .181, .197, .028, SEAL)
	_box(s*.363, -.303, -.606, .147, .136, .028, SEAL)
	_face(s, false, .195, -.253, .159)
	_face(s, true, .363, -.303, .129)
	for i in 5:
		_box(s*(.313+i*.025), -.214, -.602, .019, .008, .015, Color("f5bd74") if i == 0 else STEEL)
		_box(s*(.131+i*.032), -.37, -.599, .023, .017, .024, SEAL)
	_knob(s*.364, -.394, .014, STEEL)

func _round(s: int, x: float, y: float, size: float, rim: Color) -> void:
	_knob(x*s, y, size*.54, rim)
	_face(s, false, x, y, size, true)

func _knob(x: float, y: float, r: float, rim: Color) -> void:
	for i in 2:
		var shape := CylinderMesh.new()
		shape.top_radius = r - i*.004
		shape.bottom_radius = shape.top_radius
		shape.height = .014
		shape.radial_segments = 48 if r > .05 else 16
		var part := _part(shape, Vector3(x,y,-.601+i*.007), _paint(SEAL if i else rim))
		part.rotation.x = PI * .5
	if r < .05:
		kit.dial_cap(Vector2(x,y), r)

func _box(x: float, y: float, z: float, w: float, h: float, d: float, tint: Color, tilt := 0.0) -> void:
	var shape := BoxMesh.new()
	shape.size = Vector3(w,h,d)
	_part(shape, Vector3(x,y,z), _paint(tint)).rotation.z = tilt

func _paint(tint: Color) -> StandardMaterial3D:
	if not materials.has(tint):
		var mat := StandardMaterial3D.new()
		mat.albedo_color = tint
		mat.metallic = .44
		mat.roughness = .36
		mat.emission_enabled = true
		mat.emission = tint
		mat.emission_energy_multiplier = .38 if tint.v > .85 else .13
		materials[tint] = mat
	return materials[tint]

func _part(shape: Mesh, position3: Vector3, paint: Material) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.mesh = shape
	part.material_override = paint
	part.position = position3
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(part)
	return part

func _face(s: int, auxiliary: bool, x: float, y: float, width: float, round_face := false) -> void:
	var center := Vector2(512+s*430,194) if auxiliary else Vector2(512+s*240,162)
	var size := Vector2(148,125) if auxiliary else Vector2(190,196)
	kit.bezel(Vector2(s*x, y), width, width*size.y/size.x, round_face)
	screens.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for corner in [Vector2(-1,-1), Vector2(-1,1), Vector2(1,-1), Vector2(1,1)]:
		var offset: Vector2 = corner * size * .5
		screens.surface_set_uv((center + offset) / Vector2(1024,268))
		var p := Vector2(s*x,y) + offset * Vector2(1,-1) * width / size.x
		screens.surface_add_vertex(Vector3(p.x,p.y,-.584))
	screens.surface_end()
