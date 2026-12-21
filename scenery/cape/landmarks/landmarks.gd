extends "res://scenery/rio/landmarks/landmarks.gd"
## Reuse the Rio deck paths, fleet, lamps and flight clock. Cape's two
## one-way carriageways each carry three lanes in the exported direction.

const Cape := preload("res://scenery/cape/geo.gd")
const Survey := preload("res://scenery/cape/landmarks/reserves.gd")
const CapeKit := preload("res://models/cape/landmarks.glb")
const Newlands := preload("res://models/cape/newlands.glb")

var _fort := PackedVector2Array()
var _newlands := PackedVector2Array()
var _stands: Array
var _campus: Array
var _courts: Array[PackedVector2Array]


func setup(city: Node3D) -> void:
	var kit := CapeKit.instantiate()
	add_child(kit)
	for scene in [Newlands, Survey.Campus]:
		var place: Node = scene.instantiate()
		var art := place.get_child(0)
		art.owner = null
		art.reparent(kit, false)
		place.free()
	_lights.name = "BridgeLights"
	add_child(_lights)
	_sites.resize(Survey.SITES.size())
	var count := 0
	for art: MeshInstance3D in kit.get_children():
		var data: Dictionary = art.get_meta("extras", {})
		if data.has("path"):
			var west: Array = Survey.BRIDGES[0]
			art.position = Cape.world(west[0], west[1], 0)
			var lights := kit.get_node(str(art.name) + "Lights") as MeshInstance3D
			lights.reparent(_lights, false)
			lights.position = art.position
			var deck := Deck.new(art)
			_decks.append(deck)
			count += deck.lanes * deck.per_lane
		elif data.has("site"):
			var site: Array = Survey.SITES[data.site]
			art.position = Cape.world(site[0], site[1], 0)
			art.position.y = city.height_at(art.position.x, art.position.z)
			_sites[data.site] = art
			for i in art.mesh.get_surface_count():
				var material := art.mesh.surface_get_material(i).duplicate() as StandardMaterial3D
				var glow := .9 if data.site == 0 else .44
				if data.site == 4:
					# Floodlights are the only exported light source. They
					# wash the turf and seats, leaving the outer walls dim.
					var bowl_part := "turf" in material.resource_name or "seats" in material.resource_name
					glow = 6.0 if material.emission_enabled else .55 if bowl_part else .1
				material.emission = material.albedo_color * Color("ffedce")
				if data.site == 5:
					var window := "window" in material.resource_name
					glow = .5 if window else .6 if "portico" in material.resource_name else .05
					if window:
						material.emission = Color("ffbe73")
				material.emission_energy_multiplier = glow
				art.set_surface_override_material(i, material)
				_glow.append(material)
	_fort = _plan(_sites[1].get_meta("extras").perimeter)
	_newlands = _plan(_sites[4].get_meta("extras").outline)
	_stands = _sites[4].get_meta("extras").stands
	_campus = Survey.campus()
	_courts = Survey.courts()
	_sites[0].rotation_degrees.y = -12
	_sites[4].rotation_degrees.y = -25.66
	_span(kit)
	_fleet(kit.get_node("Sedan"), count)
	seek(0)
	set_night(false)


func _plan(outline: Array) -> PackedVector2Array:
	var path := PackedVector2Array()
	for i in range(0, outline.size(), 2):
		path.append(Vector2(outline[i], outline[i + 1]))
	return path


func _span(kit: Node3D) -> void:
	var top := _sites[2]
	var bottom := _sites[3]
	top.position.y += 20
	bottom.position.y += 2
	var axis := bottom.position - top.position
	var side := axis.cross(Vector3.UP).normalized()
	var platform := Vector3.UP.cross(side) * 12
	top.rotation.y = -atan2(axis.z, axis.x)
	bottom.rotation.y = top.rotation.y
	# Match the inclined mesh to the platform edges without scaling the sag.
	var rope := kit.get_node("Cable") as MeshInstance3D
	rope.transform = Transform3D(Basis((axis - 2*platform) / 1000, Vector3.UP, side),
			top.position + platform + Vector3.UP * 9.5)
	_ropes.append(rope)
	var car := kit.get_node("Cabin") as MeshInstance3D
	car.rotation.y = top.rotation.y
	_cabins.append(car)
	var other := car.duplicate() as MeshInstance3D
	add_child(other)
	_cabins.append(other)


func seek(seconds: float) -> void:
	_time = seconds
	var index := 0
	for deck in _decks:
		index = deck.move(_traffic, index, seconds)
	for i in 2:
		var side := 1.0 if i else -1.0
		var t := .5 + side * .499 * cos(seconds * PI / 150)
		var cabin := _cabins[i]
		cabin.position = _ropes[0].transform * Vector3(1000*t, -4 - 96*t*(1-t), side*4.5)


# The bowl is open; solid terraces rise beneath four cantilevered roofs.
func _newlands_contact(p: Vector3) -> bool:
	if not _sites[4].get_aabb().has_point(p):
		return false
	var plan := Vector2(p.x, p.z)
	if not Geometry2D.is_point_in_polygon(plan, _newlands):
		return false
	if p.y < 0.4:
		return true
	var side := 0
	var d := absf(p.x)
	if absf(p.z) > 66 and d < 57:
		side = 2 if p.z > 0 else 3
		d = absf(p.z)
	elif absf(p.z) < 79:
		side = 1 if p.x > 0 else 0
	else:
		return p.y < 22 # Offices and suites close the corners.
	var stand := _stands.slice(side * 6, side * 6 + 6)
	if d >= stand[0] and p.y <= remap(d, stand[0], stand[1], 2.0, stand[2]):
		return true
	var top := remap(d, stand[3], stand[1], stand[4], stand[5])
	return d >= stand[3] and p.y <= top and (p.y >= top - 1.5 or d > stand[1] - 5)


# Each hall is solid below its ridge. The residence quads stay open.
func _campus_contact(p: Vector3) -> bool:
	if not _sites[5].get_aabb().has_point(p):
		return false
	var plan := Vector2(p.x, p.z)
	for plot in _campus:
		if p.y <= plot[1] and Geometry2D.is_point_in_polygon(plan, plot[2]):
			for court in _courts:
				if Geometry2D.is_point_in_polygon(plan, court):
					return false
			return true
	return false


func contact(p: Vector3) -> bool:
	var stadium := _sites[0]
	if stadium.get_aabb().has_point(stadium.to_local(p)):
		var local := stadium.to_local(p)
		var rim := Vector2(local.x / 131, local.z / 142)
		var opening := Vector2(local.x / 42, local.z / 62)
		if rim.length_squared() <= 1 and (local.y < 1.2 or opening.length_squared() >= 1):
			var saddle := 50 + 7*cos(2*rim.angle())
			return local.y <= saddle
	var fort := _sites[1].to_local(p)
	if fort.y >= 0 and fort.y <= 24 and _sites[1].get_aabb().has_point(fort):
		var plan := Vector2(fort.x, fort.z)
		if fort.y > 14:
			return plan.distance_squared_to(Vector2(-44.5, -58.5)) < 100
		if Geometry2D.is_point_in_polygon(plan, _fort):
			return true
	if _newlands_contact(_sites[4].to_local(p)) or _campus_contact(_sites[5].to_local(p)):
		return true
	for i in [2, 3]:
		if _sites[i].get_aabb().has_point(_sites[i].to_local(p)):
			return true
	for cabin in _cabins:
		if cabin.get_aabb().has_point(cabin.to_local(p)):
			return true
	if p.y < 25:
		for deck in _decks:
			if deck.contact(p):
				return true
	return false
