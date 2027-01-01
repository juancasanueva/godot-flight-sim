extends RefCounted
## Separate original painted triangles once, then articulate them as rigid
## children. All coordinates remain in the artist's unswept airframe space.

# Inboard and outboard bearings on the right wing (metres, +Z aft).
const HINGES := {
	"Gripen": {
		"Canard": [Vector3(.941,.101,-1.48), Vector3(2.274,.222,-1.48)],
		"Elevon": [Vector3(1.468,-.178,4.065), Vector3(4.077,-.129,4.26)],
		"Rudder": [Vector3(0,.683,6.09), Vector3(0,1.979,6.201)]},
	"Falcon": {"Flaperon": [Vector3(1.036,-.061,2.172), Vector3(3.473,-.021,2.569)]},
	"Barak": {
		"Flaperon": [Vector3(1.090,-.059,1.917), Vector3(3.604,-.053,2.490)],
		"Stabilator": [Vector3(1.066,-.0974,5.2681), Vector3(1.0918,-.102,5.2681)],
		"Rudder": [Vector3(0,1.1809,5.2726), Vector3(0,2.9173,6.4491)]},
	"Flanker": {"Flaperon": [Vector3(2.234,.827,3.783), Vector3(5.297,.771,4.882)]},
	"Kurnass": {
		"Flap": [Vector3(1.386,.003,1.516), Vector3(2.638,.006,1.93)],
		"Aileron": [Vector3(2.62,-.06,2.043), Vector3(3.90,-.06,2.447)],
		"Spoiler": [Vector3(2.62,.101,1.558), Vector3(3.90,.081,2.154)],
		"Airbrake": [Vector3(1.32,-.13,.77), Vector3(2.69,-.12,1.06)],
		"Stabilator": [Vector3(.34,1.19,6.93), Vector3(2.59,.20,6.93)],
		"Rudder": [Vector3(0,1.63,7.197), Vector3(0,3.256,8.017)]},
	"Widow": {
		"Flap": [Vector3(2.4,.29,4.545), Vector3(4.03,.29,3.254)],
		"Aileron": [Vector3(4.292,.285,3.639), Vector3(5.935,.28,2.281)],
		"Ruddervator": [Vector3(2.4,.33,7.78), Vector3(5.04,2.51,7.78)]},
	"Lightning": {
		"Flap": [Vector3(1.75,.363,4.055), Vector3(4.509,.487,3.358)],
		"Aileron": [Vector3(4.525,.473,3.783), Vector3(6.58,.556,3.276)],
		"Stabilator": [Vector3(1.62,.50,6.25), Vector3(4.008,.626,6.25)],
		"FinRudder": [Vector3(1.48,.84,5.51), Vector3(2.36,3.23,6.82)]},
	"Felon": {
		"Flap": [Vector3(3.2,.312,5.489), Vector3(4.986,.396,5.117)],
		"Aileron": [Vector3(4.993,.396,5.117), Vector3(6.385,.365,5.385)],
		"Stabilator": [Vector3(2.057,.26,7.03), Vector3(5.048,.26,7.03)],
		"FinRudder": [Vector3(2.56,.82,6.51), Vector3(3.37,2.567,6.51)]},
	"Raptor": {
		"Flap": [Vector3(2.04,.044,5.10), Vector3(4.494,.067,4.70)],
		"Aileron": [Vector3(4.495,.067,4.74), Vector3(5.862,.008,4.34)],
		"Stabilator": [Vector3(1.892,.109,7.37), Vector3(4.39,.109,7.37)]},
	"Warthog": {
		"Flap": [Vector3(.996,.265,.74), Vector3(2.746,.265,.74)],
		"OuterFlap": [Vector3(2.925,.265,.74), Vector3(4.956,.484,.74)],
		"Aileron": [Vector3(5.02,.55,.52), Vector3(8.02,.855,.52)],
		"Elevator": [Vector3(.33,.544,7.16), Vector3(2.786,.544,7.16)],
		"FinRudder": [Vector3(2.894,.48,7.18), Vector3(2.894,2.59,7.09)]},
	"Fulcrum": {
		"Flap": [Vector3(1.778,-.01,3.58), Vector3(3.60,-.09,4.03)],
		"Aileron": [Vector3(3.602,-.09,4.06), Vector3(4.901,-.15,4.475)]},
	"Eagle": {
		"Flap": [Vector3(2.05,.425,4.364), Vector3(3.913,.425,4.38)],
		"Aileron": [Vector3(3.921,.430,4.382), Vector3(5.634,.421,5.110)]},
	"Strike": {
		"Flap": [Vector3(2.113,.724,4.33), Vector3(3.994,.697,4.33)],
		"Aileron": [Vector3(3.997,.706,4.334), Vector3(5.745,.656,5.072)]},
	"Tomcat": {
		"Flap": [Vector3(2.44,.55,3.23), Vector3(9.36,.584,3.60)],
		"Spoilers": [Vector3(4.52,.628,3.04), Vector3(8.73,.607,3.44)]},
}
# Visual travel limits in degrees: differential roll, landing droop.
const TRAVEL := {"Falcon": Vector2(18,21), "Barak": Vector2(18,21), "Flanker": Vector2(15,24),
	"Fulcrum": Vector2(21,27), "Eagle": Vector2(19,30), "Strike": Vector2(18,30), "Tomcat": Vector2(34,32),
	"Warthog": Vector2(19,30), "Raptor": Vector2(21,27), "Felon": Vector2(20,25), "Lightning": Vector2(20,28),
	"Widow": Vector2(20,28), "Kurnass": Vector2(21,30), "Gripen": Vector2(19,15),
	"Typhoon": Vector2(18,13), "Mirage": Vector2(20,12), "Rafale": Vector2(18,13),
	"Fishbed": Vector2(20,45)}

class WingPanel extends MeshInstance3D:
	var pivot: Vector3
	var axis: Vector3
	var kind: String
	var side: int
	var neutral := 0.0

	func hinge(angle: float) -> void:
		var turn := Basis(axis, neutral + angle)
		transform = Transform3D(turn, pivot - turn * pivot)


var panels: Array[WingPanel] = []
var model: String
var blocked := false ## The belly brake of the MiG-21 stays shut above a tank.


func fit(body: MeshInstance3D, airframe: String) -> void:
	model = airframe
	if model == "Typhoon":
		_import_hinge(body, "Brake", Vector3.RIGHT)
		_import_hinge(body, "Rudder", Vector3(0, 2.188, 1.503))
		for side in [-1, 1]:
			_import_hinge(body, "Canard", Vector3.RIGHT, side)
			_import_hinge(body, "Elevon", Vector3(3.918, .063 * side, .276 * side), side)
	elif model == "Rafale":
		_import_hinge(body, "Rudder", Vector3(0, .857, .515))
		for side in [-1, 1]:
			_import_hinge(body, "Canard", Vector3.RIGHT, side)
			_import_hinge(body, "Elevon", Vector3.RIGHT, side)
	elif model == "Fishbed":
		_import_hinge(body, "Rudder", Vector3(0, 1, .93))
		_import_hinge(body, "BellyBrake", Vector3.RIGHT)
		for side in [-1, 1]:
			_import_hinge(body, "Stabilator", Vector3.RIGHT, side)
			_import_hinge(body, "Aileron", Vector3(1, -.03 * side, .21 * side), side)
			_import_hinge(body, "Flap", Vector3.RIGHT, side)
			_import_hinge(body, "FrontBrake", Vector3(1, .5 * side, 0), side) # Along the slope of the belly.
	elif model == "Mirage":
		_import_hinge(body, "Rudder", Vector3(0, 1, .38))
		for side in [-1, 1]:
			_import_hinge(body, "Elevon", Vector3(1, -.018 * side, .003 * side), side)
	elif model == "Tomcat":
		# The sweep rig owns both wing transforms, including their controls.
		for side in ["PortWing", "StarboardWing"]:
			var wing := body.get_node_or_null(side) as MeshInstance3D
			if wing:
				_split(wing)
	elif model in HINGES:
		_split(body)
		if model in ["Barak", "Kurnass"]:
			# The internal spars are exported in a separate mesh in body space.
			# Attach only those islands, not the nearby fixed fin hardware.
			var path := "../BarakDetails" if model == "Barak" else "../KurnassDeck"
			var details := body.get_node_or_null(path) as MeshInstance3D
			var stabilators := {}
			for panel in panels:
				if panel.kind == "Stabilator":
					stabilators[panel.name] = panel
			if details and not stabilators.is_empty():
				_split(details, stabilators)


func _import_hinge(body: MeshInstance3D, kind: String, axis: Vector3, side := 0) -> void:
	# The GLB already separates these islands at their hinges. Restore body
	# coordinates once so camouflage and lighting match across the seams.
	var key := ("" if side == 0 else ("Port" if side < 0 else "Starboard")) + kind
	var source := body.get_node("../" + model + key) as MeshInstance3D
	var panel := WingPanel.new()
	panel.name = key
	panel.kind = kind
	panel.side = side
	panel.pivot = source.position - body.position
	panel.axis = axis.normalized()
	panel.mesh = ArrayMesh.new()
	for i in source.mesh.get_surface_count():
		var arrays := source.mesh.surface_get_arrays(i)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		for j in points.size():
			points[j] += panel.pivot
		arrays[Mesh.ARRAY_VERTEX] = points
		panel.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	panel.material_override = body.get_active_material(0)
	source.free()
	body.add_child(panel)
	panels.append(panel)


func pose(bank: float, landing: float, speed: float, pitch := 0.0, rudder := 0.0, braking := 0.0) -> void:
	if panels.is_empty():
		return
	var travel: Vector2 = TRAVEL[model]
	for panel in panels:
		var differential := clampf(bank, -1, 1) * panel.side
		var roll := differential * travel.x
		var drop := landing * travel.y
		match panel.kind:
			"Brake": panel.hinge(-.94 * braking)
			"FrontBrake": panel.hinge(.44 * braking)
			"BellyBrake": panel.hinge(0.0 if blocked else .70 * braking)
			"Canard": panel.hinge(.55 * clampf(pitch, -.6, .6) - .55 * braking)
			"Elevon": panel.hinge(deg_to_rad(drop + roll) - .43 * clampf(pitch, -.6, .6))
			"Stabilator": panel.hinge(-.55 * clampf(pitch, -.6, .6) + .22 * .46 * differential)
			"Elevator": panel.hinge(-.55 * clampf(pitch, -.6, .6))
			"Ruddervator":
				# Both axes point right: common travel pitches, differential travel yaws.
				var angle := -.65 * clampf(pitch, -.6, .6) + panel.side * .75 * rudder
				panel.hinge(clampf(angle + .34 * braking, -.48, .48))
			"Rudder", "FinRudder":
				if model in ["Felon", "Lightning"]:
					panel.hinge(.65 * rudder + panel.side * braking * .48)
				else:
					panel.hinge(rudder)
			"Flaperon": panel.hinge(deg_to_rad(drop + roll * (1 - .5 * landing)))
			"Aileron": panel.hinge(deg_to_rad(roll))
			"Flap", "OuterFlap": panel.hinge(deg_to_rad(drop))
			"Airbrake": panel.hinge(.95 * braking)
			"Spoiler": panel.hinge(.87 * minf(0, differential))
			"Spoilers":
				# Spoilers rise on the descending side. Hand roll authority
				# to the differential tails as the wings sweep back.
				panel.hinge(deg_to_rad(minf(0, roll) * (1 - smoothstep(170, 265, speed))))


# With existing hinges, only transfer matching faces to those panels.
func _split(source: MeshInstance3D, hinges: Dictionary = {}) -> void:
	var surfaces: Array[Array] = []
	var candidates: Array[PackedInt32Array] = []
	var graph := {}
	for i in source.mesh.get_surface_count():
		var arrays := source.mesh.surface_get_arrays(i)
		surfaces.append(arrays)
		candidates.append(_collect(arrays, graph))
	var islands := _classify(graph)
	if islands.is_empty() and model != "Falcon":
		return
	var fixed := ArrayMesh.new()
	var overrides: Array[Material] = []
	var parts := hinges.duplicate()
	for i in surfaces.size():
		var arrays := surfaces[i]
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var keep := PackedInt32Array()
		var start := 0
		var groups := {}
		for j in candidates[i]:
			var p := points[indices[j]]
			var kind: String = "Flaperon" if model == "Falcon" else islands.get(p, "")
			if kind.is_empty():
				continue
			# The single rudder straddles the centerline.
			var side := -1 if p.x < 0 and kind != "Rudder" else 1
			var key := kind if kind == "Rudder" else ("Port" if side < 0 else "Starboard") + kind
			if not parts.has(key):
				if not hinges.is_empty():
					continue
				parts[key] = _panel(key, kind, side)
			var group: Array = groups.get_or_add(key, [])
			group.append(j)
			if start < j:
				keep.append_array(indices.slice(start, j))
			start = j + 3
		for key in groups:
			_copy_faces(parts[key].mesh, arrays, groups[key], source.get_active_material(i))
		if start:
			keep.append_array(indices.slice(start))
			if keep.is_empty():
				continue
			arrays[Mesh.ARRAY_INDEX] = keep
		fixed.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		fixed.surface_set_material(overrides.size(), source.mesh.surface_get_material(i))
		overrides.append(source.get_surface_override_material(i))
	source.mesh = fixed
	for i in overrides.size():
		source.set_surface_override_material(i, overrides[i])
	if not hinges.is_empty():
		return
	for panel in parts.values():
		source.add_child(panel)
		panels.append(panel)


func _panel(key: String, kind: String, side: int) -> WingPanel:
	var panel := WingPanel.new()
	panel.name = key
	panel.kind = kind
	panel.side = side
	panel.mesh = ArrayMesh.new()
	var ends: Array = HINGES[model][kind]
	var mirror := Vector3(side, 1, 1)
	panel.pivot = ends[0] * mirror
	# Both lateral hinges point toward +X; all rudders point up.
	panel.axis = panel.pivot.direction_to(ends[1] * mirror)
	if kind != "FinRudder":
		panel.axis *= side
	if model == "Kurnass":
		# Undo the source model's bank about its original hinge lines.
		if key == "PortSpoiler":
			panel.neutral = deg_to_rad(49.92)
		elif key == "StarboardAileron":
			panel.neutral = deg_to_rad(-31)
		panel.hinge(0)
	return panel


# Use matching positions only for connectivity. The Strike's panels span
# several UV maps; their actual vertex indices must stay material-local.
func _collect(arrays: Array, graph: Dictionary) -> PackedInt32Array:
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var result := PackedInt32Array()
	var falcon := model == "Falcon"
	var barak := model == "Barak"
	var fulcrum := model == "Fulcrum"
	var warthog := model == "Warthog"
	var raptor := model == "Raptor"
	var felon := model == "Felon"
	var lightning := model == "Lightning"
	var widow := model == "Widow"
	var kurnass := model == "Kurnass"
	var gripen := model == "Gripen"
	for j in range(0, indices.size(), 3):
		var a := points[indices[j]]
		# Discard the fuselage and forward wing before building adjacency.
		if falcon:
			if not _falcon(a):
				continue
		elif barak:
			if not _barak(a) or not _barak(points[indices[j+1]]) or not _barak(points[indices[j+2]]):
				continue
		elif fulcrum:
			if a.z < 3.5 or a.z > 5 or absf(a.x) < 1.7 or a.y < -.20 or a.y > .10:
				continue
		elif warthog:
			var region := _warthog(a)
			if not region or _warthog(points[indices[j+1]]) != region or _warthog(points[indices[j+2]]) != region:
				continue
		elif raptor:
			var region := _raptor(a)
			if not region or _raptor(points[indices[j+1]]) != region or _raptor(points[indices[j+2]]) != region:
				continue
		elif gripen:
			if not _gripen(a, points[indices[j+1]], points[indices[j+2]]):
				continue
		elif kurnass:
			if a.z < .7 or (a.z < 5 and absf(a.x) < 1.2):
				continue
		elif widow:
			if absf(a.x) < 2.3 or a.z < 2.2:
				continue
		elif lightning:
			var region := _lightning(a)
			if not region or _lightning(points[indices[j+1]]) != region or _lightning(points[indices[j+2]]) != region:
				continue
		elif felon:
			if not _felon(a, points[indices[j+1]], points[indices[j+2]]):
				continue
		elif a.z < 3 or a.z > 5.85 or absf(a.x) < 2 or a.y < .3 or a.y > 1:
			continue
		var b := points[indices[j+1]]
		var c := points[indices[j+2]]
		if falcon:
			# This exporter welded the hinge to the fixed wing. Cut only
			# complete faces bounded by the two rows of seam vertices.
			if not (_falcon(b) and _falcon(c)):
				continue
		else:
			graph.get_or_add(a, []).append(b)
			graph.get_or_add(b, []).append(c)
			graph.get_or_add(c, []).append(a)
		result.append(j)
	return result


# The canards and rudder are separate islands. The delta wing is welded:
# only take skin faces reaching the trailing edge, not the pylon fairings.
func _gripen(a: Vector3, b: Vector3, c: Vector3) -> bool:
	if a.z < .2 and absf(a.x) > .9 and a.y > 0:
		return true
	if a.z > 6 and a.y > .65:
		return true
	return minf(a.z, minf(b.z, c.z)) > 4.02 and maxf(a.z, maxf(b.z, c.z)) > 4.56 \
		and minf(absf(a.x), minf(absf(b.x), absf(c.x))) > 1.25 and minf(a.y, minf(b.y, c.y)) > -.23


func _falcon(p: Vector3) -> bool:
	return absf(p.x) >= 1.03 and absf(p.x) <= 3.474 and p.y >= -.16 and p.y <= .04 and p.z >= 2.12 and p.z <= 2.97


func _barak(p: Vector3) -> bool:
	if p.z < 4.2:
		return p.z >= 1.9 and p.z <= 3 and absf(p.x) >= 1 and p.y >= -.17 and p.y <= .05
	return (absf(p.x) > 1.05 and p.y > -.5 and p.y < .05) or (absf(p.x) < .15 and p.y > .85)


# Only complete faces between the two flap seams move. Separate the regions
# before welding: the fixed wing bridges both flaps and the wheel fairing.
func _warthog(p: Vector3) -> int:
	var x := absf(p.x)
	if p.z > 7 and x > .31:
		return 1
	if p.z > 1.85 or p.z < .48:
		return 0
	if x > 5 and x < 8.05 and p.y > .35:
		return 2
	if p.z > .73 and p.y > .19:
		if x > .99 and x < 2.75 and p.y < .38:
			return 3
		if x > 2.91 and x < 4.97 and p.y < .55:
			return 4
	return 0


# The two swept hinge seams meet at the wing kink. The third cut runs
# through the gap between the inboard flap and the all-moving tail.
func _raptor(p: Vector3) -> int:
	var x := absf(p.x)
	if x < 1.85 or x > 5.863 or p.y > .30 or p.z < 4.3:
		return 0
	if x < 4.4 and p.z > maxf(5.4, minf(6.1, 3.57 + .91*x)):
		return 1
	if x > 4.4946:
		return 2 if p.z > 6.09 - .30*x else 0
	return 3 if x > 2.036 and p.z > 5.65 - .225*x else 0


# The F-35 skin is welded at the hinge lines. Follow the swept seams,
# separating the stabilator root from both the inner flap and the nozzle.
func _lightning(p: Vector3) -> int:
	var x := absf(p.x)
	if p.z < 3.26 or x < .74:
		return 0
	if x > 4.52:
		return 1 if p.z + .245*x > 4.873 else 0
	if p.y > .745:
		return 2 if x > 1.35 and p.z - .55*p.y > 5.005 else 0
	if p.z > minf(6.1, 3.535 + .68*x):
		return 3 if x < 4.02 and p.y < .65 and (x + .087*p.z > 2.173 or p.z + .199*x > 6.536) else 0
	return 4 if x > 1.741 and x < 4.515 and p.y < .56 and p.z + .253*x > 4.494 else 0


# Only the tall fin faces reach above the root fairing. Keep the low
# panels separate so the fin bearing stays on the fixed skin.
func _felon(a: Vector3, b: Vector3, c: Vector3) -> bool:
	if absf(a.x) < 2 or absf(b.x) < 2 or absf(c.x) < 2:
		return false
	var top := maxf(a.y, maxf(b.y, c.y))
	return top > 1 or (top < .73 and minf(a.z, minf(b.z, c.z)) > 5)


func _classify(graph: Dictionary) -> Dictionary:
	var visited := {}
	var kinds := {}
	for seed: Vector3 in graph:
		if visited.has(seed):
			continue
		var box := AABB(seed, Vector3.ZERO)
		var pending := [seed]
		var island: Array[Vector3] = []
		while not pending.is_empty():
			var p: Vector3 = pending.pop_back()
			if visited.has(p):
				continue
			visited[p] = true
			island.append(p)
			box = box.expand(p)
			pending.append_array(graph[p])
		var kind := _identify(box)
		if not kind.is_empty():
			for p in island:
				kinds[p] = kind
	return kinds


func _identify(box: AABB) -> String:
	var inner := minf(absf(box.position.x), absf(box.end.x))
	var outer := inner + box.size.x
	if model == "Gripen":
		if inner > .93 and box.size.x > 1.3 and box.end.z < .11:
			return "Canard"
		if box.position.z > 6.08 and box.end.y < 2 and box.size.y > 1.2:
			return "Rudder"
		if inner > 1.25 and outer < 4.16 and box.size.x > 1 and box.position.z > 4.02:
			return "Elevon"
		return ""
	if model == "Kurnass":
		if box.position.z > 7.1 and box.size.y > 1.5:
			return "Rudder"
		# The skin and long spars span the tail. The short ribs and leading-edge
		# fittings start outboard of the fixed root fairing (|x| < 0.39 m).
		if box.position.z > 5.5 and inner > .22 and outer < 2.61 and (box.size.x > 2 or inner > .4):
			return "Stabilator"
		if box.position.z > 1.5 and box.end.z > 3 and box.size.x > 1.3 and outer < 4:
			return "Aileron" if inner > 2.5 else "Flap"
		# Include the separate rivets below the wing and the spoiler's linkages.
		if inner > 1.29 and outer < 2.72 and box.end.y < -.029 and box.end.z > 1.58:
			return "Airbrake"
		if inner > 2.55 and outer < 4 and box.position.z > 1.54 and box.position.z < 2.1 and box.end.z < 2.46:
			# Exclude the long, low brackets that remain attached to the fixed skin.
			if box.end.y > .05 and (box.position.y > .035 or box.size.z < .22 or box.size.y > .14):
				return "Spoiler"
		return ""
	if model == "Widow":
		# Each moving panel is a separate island. Exclude the fixed wing and fairings.
		if box.position.z > 5.9 and box.size.y > 2.3:
			return "Ruddervator"
		if inner > 4.28 and outer < 6.04 and box.size.z > 2:
			return "Aileron"
		if inner > 2.39 and outer < 4.18 and box.size.z > 2.6:
			return "Flap"
		return ""
	if model == "Lightning":
		if inner > 4.52:
			return "Aileron"
		if box.position.y > .745:
			return "FinRudder"
		return "Stabilator" if box.end.z > 6 else "Flap"
	if model == "Felon":
		# Include the separate hinge fairings and static discharge wicks.
		if box.end.y > 1:
			return "FinRudder"
		if box.end.z > 8.3:
			return "Stabilator"
		if box.end.z > 5.6 and outer < 6.39 and inner > 3.19:
			return "Aileron" if inner > 4.99 else "Flap"
		return ""
	if model == "Raptor":
		if box.end.z > 9:
			return "Stabilator"
		if inner > 4.49 and box.end.z > 5.4:
			return "Aileron"
		if inner > 2.03 and outer < 4.5 and box.end.z > 5.95:
			return "Flap"
		return ""
	if model == "Warthog":
		# Take the trim tabs and fittings with the panels, not the hinge brackets.
		if box.position.z > 7:
			if inner > 2.8 and box.size.y > 2 and box.end.z > 7.8:
				return "FinRudder"
			if outer < 2.8 and box.end.z > 7.5:
				return "Elevator"
			return ""
		if inner > 5:
			if box.position.z > .5 and box.end.z > .8 and (box.size.x > 3 or box.size.x < .07):
				return "Aileron"
			return ""
	if model == "Barak" and box.position.z >= 4.2:
		# Include the separate static discharge wicks along each trailing
		# edge, but leave the hinge pins, fin cap and speed brakes fixed.
		if inner > 1.05 and outer > 1.9:
			return "Stabilator"
		if box.position.z > 5.04 and box.end.z > 6.55 and box.position.y > .9 and box.end.y < 3.04:
			return "Rudder"
		return ""
	if model == "Tomcat":
		# Three flap sections with their slot lips and four upper spoilers.
		if box.position.z > 3.18 and box.size.x > 1.95 and box.size.x < 2.6:
			return "Flap"
		if inner > 4.45 and outer < 8.8 and box.size.x > .8 and box.size.x < 1.2 and box.end.y > .63:
			return "Spoilers"
	else:
		for kind in HINGES[model]:
			var ends: Array = HINGES[model][kind]
			if absf(inner - ends[0].x) < .07 and absf(outer - ends[1].x) < .07 and absf(box.position.z - ends[0].z) < .07:
				return kind
	return ""


# Keep the tiny moving meshes compact instead of duplicating a complete
# airframe's vertex buffer for each hinge. Copy split UVs and tangent signs.
func _copy_faces(mesh: ArrayMesh, source: Array, faces: Array, paint: Material) -> void:
	var data := []
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX] = PackedVector3Array()
	data[Mesh.ARRAY_NORMAL] = PackedVector3Array()
	data[Mesh.ARRAY_TANGENT] = PackedFloat32Array()
	data[Mesh.ARRAY_TEX_UV] = PackedVector2Array()
	data[Mesh.ARRAY_INDEX] = PackedInt32Array()
	var remap := {}
	for j in faces:
		for k in 3:
			var old: int = source[Mesh.ARRAY_INDEX][j+k]
			if not remap.has(old):
				remap[old] = remap.size()
				for channel in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TEX_UV]:
					data[channel].append(source[channel][old])
				for t in 4:
					data[Mesh.ARRAY_TANGENT].append(source[Mesh.ARRAY_TANGENT][4*old+t])
			data[Mesh.ARRAY_INDEX].append(remap[old])
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, data)
	mesh.surface_set_material(mesh.get_surface_count()-1, paint)
