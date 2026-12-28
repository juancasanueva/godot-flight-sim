extends "res://tests/destinations.gd"
## Floyd Bennett Field and Teterboro: strips on dry, level and empty ground,
## playable both ways, with the rest of the city as it was.

const Geo := preload("res://scenery/nyc/geo.gd")
const Sites := preload("res://scenery/nyc/airports/sites.gd")
const Field := preload("res://scenery/airport/field.gd")
const Ground := preload("res://scenery/airport/airfield_ground.gd")
const Motion := preload("res://flight/motion.gd")
const NYC := "res://flight/destinations/new_york.tscn"
const PACK := "res://scenery/nyc/terrain/"
const SIDE := Geo.WIDTH / 4.0
const THRESHOLD := 15.0 # Height over the end of the runway on a 3 degree approach.
## Departure and approach of the first fields, as they were before.
const STARTS := [
	[Vector3(19546.96, 6.18, 9538.446), Vector3(21099.15, 146.0, 10465.59), 1.032355],
	[Vector3(12343.8, 6.18, -6506.67), Vector3(13873.05, 146.0, -5542.162), 1.008102],
	[Vector3(-14794.66, 6.18, 4242.917), Vector3(-15579.71, 146.0, 5871.588), -0.449157],
]
## Ends of the strips, width in metres, length in feet and true bearing.
const STRIPS := {
	"KNOP": [["01", "19", 91, 7000, 2.9], ["06", "24", 91, 6000, 49.6]],
	"KTEB": [["06", "24", 46, 6014, 48.1], ["01", "19", 46, 6997, 3.2]],
}

var game


func test() -> void:
	var sites := Sites.fields()
	catalogue(sites)
	if failed:
		print("New York fields: FAILED")
		quit(1)
		return
	change_scene_to_file(NYC)
	await scene_changed
	game = current_scene
	game.set_physics_process(false)
	for i in 3:
		for j in 2:
			game.start(game.REGIONAL + i * 2 + j, game.FLYING)
			check(game.plane.position.distance_to(STARTS[i][j]) < 0.1 and absf(game.plane.yaw - STARTS[i][2]) < 0.0001,
					"%s start %d moved: %s" % [sites[i].code, j, game.plane.position])
	for i in [3, 4]:
		level(sites[i])
		empty(sites[i])
		coast(sites[i])
		fly(i, sites[i].code)
	chart(sites)
	elsewhere(sites)
	life(sites)
	print("New York fields: ", "FAILED" if failed else "OK")
	quit(int(failed))


func catalogue(sites: Array) -> void:
	var codes := sites.map(func(site: Dictionary) -> String: return site.code)
	check(codes == ["KJFK", "KLGA", "KEWR", "KNOP", "KTEB"], "Order of the fields: %s" % [codes])
	if codes.size() != 5:
		return
	check(sites[3].title == "Floyd Bennett Field" and sites[4].title == "Teterboro", "Titles")
	for site in sites.slice(3):
		check(not site.has("gates"), "%s has no airliners" % site.code)
		var expected: Array = STRIPS[site.code]
		check(site.strips.size() == expected.size(), "%s strips" % site.code)
		for i in expected.size():
			var strip: Array = site.strips[i]
			var a: Vector2 = strip[0]
			var b: Vector2 = strip[1]
			var name: String = site.code + " " + strip[3]
			check([strip[3], strip[4], strip[2]] == expected[i].slice(0, 3), "%s numbers and width" % name)
			check(absf(a.distance_to(b) - expected[i][3] * 0.3048) < 12.0, "%s length: %.0f m" % [name, a.distance_to(b)])
			var way := a.direction_to(b)
			var bearing := rad_to_deg(atan2(way.x, -way.y))
			check(absf(bearing - expected[i][4]) < 0.2, "%s true bearing: %.1f" % [name, bearing])
			# Numbers are magnetic: the declination here is about 12 degrees west.
			check(absf(wrapf(bearing + 12.0 - 10.0 * int(strip[3]), -180, 180)) < 7.0, "%s number fits its bearing" % name)


## Points of the strips and their taxiways, then of the ramp, with the height of a wheel.
func pavement(site: Dictionary) -> PackedVector2Array:
	var points := PackedVector2Array()
	for strip in site.strips:
		var a: Vector2 = strip[0]
		var b: Vector2 = strip[1]
		var side := a.direction_to(b).orthogonal()
		for i in 101:
			var p := a.lerp(b, i / 100.0)
			for across in [-0.5 * strip[2], 0.0, 0.5 * strip[2], strip[5] - 11.0, strip[5], strip[5] + 11.0]:
				points.append(p + side * across)
	var way: Vector2 = site.strips[0][0].direction_to(site.strips[0][1])
	for x in range(-10, 11):
		for y in range(-10, 11):
			points.append(site.ramp + way * site.size.x * x * 0.05 + way.orthogonal() * site.size.y * y * 0.05)
	return points


func level(site: Dictionary) -> void:
	for p in pavement(site):
		var height: float = game.bay.height_at(p.x, p.y)
		if not is_equal_approx(height, 4.0):
			check(false, "%s ground at %s: %.2f m" % [site.code, p, height])
			return


func empty(site: Dictionary) -> void:
	var points := pavement(site)
	for p in points:
		for height in [4.5, 6.2, 12.0]:
			if game._contact(Vector3(p.x, height, p.y)):
				check(false, "%s: solid at %s, %.1f m" % [site.code, p, height])
				return
	for strip in site.strips:
		for end in 2:
			var a: Vector2 = strip[end]
			var out: Vector2 = strip[1 - end].direction_to(a)
			for d in range(0, 3001, 10):
				for across in [-20.0, 0.0, 20.0]:
					var p: Vector2 = a + out * d + out.orthogonal() * across
					var height := 4.0 + THRESHOLD + d * tan(deg_to_rad(3.0))
					if game._contact(Vector3(p.x, height, p.y)) or game.bay.height_at(p.x, p.y) > height - 10.0:
						check(false, "%s: in the way to %s, %d m out" % [site.code, strip[3 + end], d])
						return
	# Trees and streets have no collision: look for them in the survey itself,
	# up to 20 m from the pavement.
	var near := Rect2(site.ramp, Vector2.ZERO)
	for p in points:
		near = near.expand(p)
	var city = game.bay
	var marks := {}
	for p in points:
		var cell := Vector2i((p / 10.0).floor())
		for y in range(-2, 3):
			for x in range(-2, 3):
				marks[cell + Vector2i(x, y)] = true
	for key: Vector2i in city._survey:
		var origin := Geo.BOUNDS.position + Vector2(key) * SIDE
		if not Rect2(origin, Vector2.ONE * SIDE).intersects(near):
			continue
		for tree: Vector4 in city._planted.get(key, PackedVector4Array()):
			if marks.has(Vector2i(((origin + Vector2(tree.x, tree.y)) / 10.0).floor())):
				check(false, "%s: a tree at %s" % [site.code, origin + Vector2(tree.x, tree.y)])
				break
		var streets: PackedVector2Array = city._survey[key][1]
		var i := 0
		var found := Vector2.INF
		while i < streets.size():
			var end := i + int(streets[i].x)
			for j in range(i + 2, end + 1):
				var steps := ceili(streets[j - 1].distance_to(streets[j]) / 5.0)
				for k in steps + 1:
					var p := origin + streets[j - 1].lerp(streets[j], float(k) / maxi(1, steps))
					if marks.has(Vector2i((p / 10.0).floor())):
						found = p
			i = end + 1
		check(found == Vector2.INF, "%s: a street over the field at %s" % [site.code, found])
		var cover: PackedByteArray = city._survey[key][2]
		for p in points:
			var at := Vector2i(((p - origin) / SIDE * 128.0).floor())
			if Rect2i(0, 0, 128, 128).has_point(at) and cover[at.y * 128 + at.x] in [1, 2]:
				check(false, "%s: woods at %s" % [site.code, p])
				break


## The bay keeps its shoreline, and the bank meets the level ground above it.
func coast(site: Dictionary) -> void:
	var city = game.bay
	var filled := 0
	var bounds := Rect2(site.ramp, Vector2.ZERO)
	for zone in Ground.new([site]).zones:
		bounds = bounds.merge(zone.bounds.grow(150.0))
	for y in range(int(bounds.position.y), int(bounds.end.y), 20):
		for x in range(int(bounds.position.x), int(bounds.end.x), 20):
			filled += int(city.harbor.afloat(Vector2(x, y)) and city.height_at(x, y) != 0.0)
	check(filled == 0, "%s: %d points of the water were filled" % [site.code, filled])
	var gaps := 0
	for tile: MeshInstance3D in city.find_children("Shore_*", "MeshInstance3D", false, false):
		if not Rect2(tile.position.x, tile.position.z, SIDE, SIDE).intersects(bounds):
			continue
		for p: Vector3 in tile.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
			var at := p + tile.position
			if p.y > 0.0 and bounds.has_point(Vector2(at.x, at.z)):
				gaps += int(p.y < city._heights.sample(at.x, at.z))
	check(gaps == 0, "%s: the ground stands clear of its bank at %d points" % [site.code, gaps])


func fly(index: int, code: String) -> void:
	for approach in 2:
		game.start(game.REGIONAL + index * 2 + approach, game.FLYING)
		var runway = game.runway
		check(runway.code == code and runway.arrival == bool(approach), "%s start %d" % [code, approach])
		check(runway.strip_index(game.plane.position) == game.airport.active_strip_index(game.plane.position),
				"%s: field and flight agree on the strip" % code)
		for step in 2900:
			var p: Vector3 = game.plane.position
			if game._contact(p) or p.y < game.bay.height_at(p.x, p.z) + 1.99:
				check(false, "%s: obstacle at %s" % [code, p])
				break
			runway.step(game.plane, 1.0 / 60, Vector3.ZERO if approach else Vector3.UP, -1 if approach else 1)
			if runway.landed or (not approach and not runway.rolling):
				break
		check(not runway.hard_contact, "%s: hard contact" % code)
		check(runway.landed if approach else not runway.rolling, "%s: %s" % [code, "landing" if approach else "take-off"])


func chart(sites: Array) -> void:
	game.start(0, game.FLYING)
	var map = game.chart
	map.open()
	map._switch_page()
	check(map.regional and map.sites.size() == 5 and map.airport_routes.size() == 10, "Five airports on the chart")
	for i in sites.size():
		var pin: Rect2 = map.airport_pin(sites[i])
		check(map.MAP.encloses(pin), "%s pin on the chart" % sites[i].code)
		check(map.hit(pin.get_center()) == map.airport_routes[i * 2], "%s pin" % sites[i].code)
		for j in i:
			check(not pin.intersects(map.airport_pin(sites[j])), "%s covers %s" % [sites[i].code, sites[j].code])
		for j in 2:
			var row: Rect2 = map.row(i * 2 + j)
			check(map.hit(row.get_center()) == map.airport_routes[i * 2 + j] and row.end.y < map.LAUNCH.position.y, "Row %d" % (i * 2 + j))
			check(game.start_name(map.airport_routes[i * 2 + j]).begins_with(sites[i].code), "Name of %s" % sites[i].code)
	map.hide()


## Only what stands on the new fields has gone, and the cached packs are whole.
func elsewhere(sites: Array) -> void:
	var zones := Ground.new(sites.slice(3)).zones
	var older := Ground.new(sites.slice(0, 3)).zones
	var raw: Dictionary = load(PACK + "blocks.res").get_meta("cells").duplicate()
	raw.merge(load(PACK + "south.res").get_meta("cells"))
	var planted: Dictionary = load(PACK + "trees.res").get_meta("trees")
	var removed := 0
	for key: Vector2i in raw:
		var origin := Geo.BOUNDS.position + Vector2(key) * SIDE
		var cell := Rect2(origin, Vector2.ONE * SIDE)
		var mine := zones.filter(func(zone) -> bool: return zone.bounds.grow(400.0).intersects(cell))
		if mine.is_empty():
			if not older.any(func(zone) -> bool: return zone.bounds.grow(3000.0).intersects(cell)):
				check(is_same(game.bay._survey[key], raw[key]) or game.bay._survey[key] == raw[key], "Survey of %s" % key)
			check(game.bay._planted.get(key) == planted.get(key), "Trees of %s" % key)
			continue
		var kept := 0
		var shapes: PackedVector3Array = raw[key][0]
		var i := 0
		while i < shapes.size():
			var ring := PackedVector2Array()
			for j in int(shapes[i].x):
				ring.append(origin + Vector2(shapes[i + 1 + j].x, shapes[i + 1 + j].y))
			var inside := mine.any(func(zone) -> bool: return zone.intersects(ring, 0, ring.size()))
			kept += int(not inside)
			removed += int(inside)
			i += ring.size() + 1
		var left := 0
		shapes = game.bay._survey[key][0]
		i = 0
		while i < shapes.size():
			left += 1
			i += int(shapes[i].x) + 1
		check(left == kept, "Buildings of %s: %d left, %d expected" % [key, left, kept])
	check(removed > 20, "Buildings stood on the fields: %d" % removed)


func life(sites: Array) -> void:
	for i in [3, 4]:
		var site: Dictionary = sites[i]
		game.start(game.REGIONAL + i * 2, game.FLYING)
		var camera: Camera3D = root.get_viewport().get_camera_3d()
		camera.global_position = Field.world(site.ramp, 140)
		game.airport.set_hour(10)
		var surface: Node3D = game.airport.get_node(site.code)
		check(surface.visible and surface.lights.multimesh.instance_count > 200, "%s lamps" % site.code)
		for strip in site.strips:
			check(strip[3] in surface.ends and strip[4] in surface.ends, "%s painted numbers" % site.code)
		var details := surface.get_node_or_null("Details")
		check(details != null, "%s ramp" % site.code)
		if not details:
			continue
		var parked: MultiMeshInstance3D = details.get_node("Apron/Parked").get_child(0)
		check(not details.has_node("Apron/Buses"), "%s has no passengers" % site.code)
		if site.code == "KNOP":
			check(parked.name == "Fighters" and parked.multimesh.instance_count == 28, "Fighters at Floyd Bennett")
		else:
			check(parked.name == "Trainers" and parked.multimesh.mesh.get_aabb().size.z < 12, "Light aircraft at Teterboro")
		var way: Vector2 = site.strips[0][0].direction_to(site.strips[0][1])
		for j in parked.multimesh.instance_count:
			var p: Vector3 = parked.global_transform * parked.multimesh.get_instance_transform(j).origin
			var offset: Vector2 = Vector2(p.x, p.z) - site.ramp
			check(absf(offset.dot(way)) < site.size.x * 0.5 and absf(offset.cross(way)) < site.size.y * 0.5, "%s parked on the ramp" % site.code)
		var jet: Node3D = details.get_node("Traffic")
		var before := jet.position
		game.airport._process(2)
		check(jet.visible and jet.position.distance_to(before) > 5, "%s traffic" % site.code)
