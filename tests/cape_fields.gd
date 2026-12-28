extends "res://tests/destinations.gd"
## Wingfield and Youngsfield: strips on level, dry and empty ground with gentle
## shoulders, playable both ways, with the rest of the city as it was.

const Geo := preload("res://scenery/cape/geo.gd")
const City := preload("res://scenery/cape/terrain/city.gd")
const Sites := preload("res://scenery/cape/airports/sites.gd")
const Field := preload("res://scenery/airport/field.gd")
const Ground := preload("res://scenery/airport/airfield_ground.gd")
const CAPE := "res://flight/destinations/cape.tscn"
const SIDE := Geo.WIDTH / 4.0
const STEP := Geo.WIDTH / 256.0
const THRESHOLD := 15.0 # Height over the end of the runway on a 3 degree approach.
const GLIDE := 0.06 # Traffic of the airfields.
const REACH := 1500.0 # Metres from the new strips beyond which nothing may change.
const STEEPEST := 0.27 # Rise of a shoulder.
const MAJOR := 4.0 # Half width of the M5, the N7, the N1, Voortrekker Road and their like.
## Departure and approach of the first fields, as they were before.
const STARTS := [
	[Vector3(5893.766, 6.18, 4881.447), Vector3(6356.151, 146.0, 6629.321), 0.258617],
	[Vector3(-4260.92, 6.18, -3934.674), Vector3(-4122.042, 146.0, -2132.015), 0.076889],
]
## Ends of the strips, width and length in metres, true bearing and the
## magnetic declination, degrees west, of the years of its numbers.
const STRIPS := {
	"FAWF": [["02", "20", 27, 1298.4, 359.5, 24.0], ["23", "05", 27, 960.1, 202.0, 24.0]],
	"FAYF": [["02", "20", 23, 1000.0, 352.0, 26.0]],
}

var game
var old: City # The same city with its first two fields alone.


func test() -> void:
	var sites := Sites.fields()
	catalogue(sites)
	if failed:
		print("Cape fields: FAILED")
		quit(1)
		return
	change_scene_to_file(CAPE)
	await scene_changed
	game = current_scene
	game.set_physics_process(false)
	old = City.new()
	old.fields = sites.slice(0, 2)
	old.visible = false
	root.add_child(old)
	old.set_process(false)
	for i in 2:
		for j in 2:
			game.start(game.REGIONAL + i * 2 + j, game.FLYING)
			check(game.plane.position.distance_to(STARTS[i][j]) < 0.1 and absf(game.plane.yaw - STARTS[i][2]) < 0.0001,
					"%s start %d moved: %s" % [sites[i].code, j, game.plane.position])
	for i in [2, 3]:
		level(sites[i])
		empty(sites[i])
		glide(sites[i])
		shoulders(sites[i])
		fly(i, sites[i].code)
	chart(sites)
	elsewhere(sites)
	life(sites)
	traffic(sites)
	old.free()
	print("Cape fields: ", "FAILED" if failed else "OK")
	quit(int(failed))


func catalogue(sites: Array) -> void:
	var codes := sites.map(func(site: Dictionary) -> String: return site.code)
	check(codes == ["FACT", "FAYP", "FAWF", "FAYF"], "Order of the fields: %s" % [codes])
	if codes.size() != 4:
		return
	check(sites[2].title == "Wingfield" and sites[3].title == "Youngsfield", "Titles")
	for site in sites.slice(2):
		check(not site.has("gates"), "%s has no airliners" % site.code)
		var expected: Array = STRIPS[site.code]
		check(site.strips.size() == expected.size(), "%s strips" % site.code)
		for i in expected.size():
			var strip: Array = site.strips[i]
			var a: Vector2 = strip[0]
			var b: Vector2 = strip[1]
			var name: String = site.code + " " + strip[3]
			check([strip[3], strip[4], strip[2]] == expected[i].slice(0, 3), "%s numbers and width" % name)
			check(absf(a.distance_to(b) - expected[i][3]) < 8.0, "%s length: %.0f m" % [name, a.distance_to(b)])
			var way := a.direction_to(b)
			var bearing := rad_to_deg(atan2(way.x, -way.y))
			check(absf(wrapf(bearing - expected[i][4], -180, 180)) < 0.3, "%s true bearing: %.1f" % [name, bearing])
			check(absf(wrapf(bearing + expected[i][5] - 10.0 * int(strip[3]), -180, 180)) < 6.0, "%s number fits its bearing" % name)


## Points of the strips and their taxiways, then of the ramp.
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


## Metres from a point to the nearest runway of the new fields.
func away(p: Vector2, sites: Array) -> float:
	var nearest := INF
	for site in sites:
		for strip in site.strips:
			nearest = minf(nearest, p.distance_to(Geometry2D.get_closest_point_to_segment(p, strip[0], strip[1])))
	return nearest


func level(site: Dictionary) -> void:
	for p in pavement(site):
		var height: float = game.bay.height_at(p.x, p.y)
		if not is_equal_approx(height, 4.0):
			check(false, "%s ground at %s: %.2f m" % [site.code, p, height])
			return
		if old.height_at(p.x, p.y) < 4.0:
			check(false, "%s stands on water or a beach at %s" % [site.code, p])
			return


func empty(site: Dictionary) -> void:
	var points := pavement(site)
	for p in points:
		for height in [4.5, 6.2, 12.0]:
			if game._contact(Vector3(p.x, height, p.y)):
				check(false, "%s: solid at %s, %.1f m" % [site.code, p, height])
				return
	# Trees and streets have no collision: look for them in the survey itself,
	# up to 20 m from the pavement.
	var near := Rect2(site.ramp, Vector2.ZERO)
	var marks := {}
	for p in points:
		near = near.expand(p)
		var cell := Vector2i((p / 10.0).floor())
		for y in range(-2, 3):
			for x in range(-2, 3):
				marks[cell + Vector2i(x, y)] = true
	var city: City = game.bay
	for key: Vector2i in city._survey:
		var origin := Geo.BOUNDS.position + Vector2(key) * SIDE
		if not Rect2(origin, Vector2.ONE * SIDE).intersects(near):
			continue
		var found := Vector2.INF
		for road in roads(city._survey[key][1]):
			for j in range(1, road[1].size()):
				var steps := ceili(road[1][j - 1].distance_to(road[1][j]) / 5.0)
				for k in steps + 1:
					var p: Vector2 = origin + road[1][j - 1].lerp(road[1][j], float(k) / maxi(1, steps))
					if marks.has(Vector2i((p / 10.0).floor())):
						found = p
		check(found == Vector2.INF, "%s: a street over the field at %s" % [site.code, found])
		var cover: PackedByteArray = city._survey[key][2]
		for p in points:
			var at := Vector2i(((p - origin) / SIDE * 128.0).floor())
			if Rect2i(0, 0, 128, 128).has_point(at) and cover[at.y * 128 + at.x] in [1, 2]:
				check(false, "%s: woods at %s" % [site.code, p])
				break


## Ground and buildings beyond both ends stay below the approach of the player,
## and below a slope of 6 % that starts at the end of the runway.
func glide(site: Dictionary) -> void:
	for strip in site.strips:
		for end in 2:
			var a: Vector2 = strip[end]
			var out: Vector2 = strip[1 - end].direction_to(a)
			for d in range(0, 3001, 10):
				for across in [-20.0, 0.0, 20.0]:
					var p: Vector2 = a + out * d + out.orthogonal() * across
					var height := 4.0 + THRESHOLD + d * tan(deg_to_rad(3.0))
					var slope := 4.0 + d * GLIDE + 0.1
					var ground: float = game.bay.height_at(p.x, p.y)
					if ground > minf(height - 10.0, slope) or game._contact(Vector3(p.x, height, p.y)) \
							or game._contact(Vector3(p.x, maxf(slope, ground + 0.5), p.y)):
						check(false, "%s: in the way to %s, %d m out, ground %.1f m" % [site.code, strip[3 + end], d, ground])
						return


## No cliff where the ground was changed.
func shoulders(site: Dictionary) -> void:
	var city: City = game.bay
	var box := Rect2(site.ramp, Vector2.ZERO)
	for strip in site.strips:
		box = box.expand(strip[0]).expand(strip[1])
	box = box.grow(REACH)
	var steepest := 0.0
	var raised := 0
	var where := Vector2.ZERO
	for y in range(int(box.position.y), int(box.end.y), 15):
		for x in range(int(box.position.x), int(box.end.x), 15):
			var h := city.height_at(x, y)
			var before := old.height_at(x, y)
			if is_equal_approx(h, before):
				continue
			raised += int(h > before and before < 3.9)
			for way in [Vector2(15, 0), Vector2(0, 15)]:
				var rise := absf(city.height_at(x + way.x, y + way.y) - h) / 15.0
				if rise > maxf(steepest, absf(old.height_at(x + way.x, y + way.y) - before) / 15.0):
					steepest = rise
					where = Vector2(x, y)
	check(steepest < STEEPEST, "%s: a slope of %.2f at %s" % [site.code, steepest, where])
	check(raised == 0, "%s: %d points of water or beach were filled" % [site.code, raised])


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
	check(map.regional and map.sites.size() == 4 and map.airport_routes.size() == 8, "Four airports on the chart")
	for i in sites.size():
		var pin: Rect2 = map.airport_pin(sites[i])
		check(map.MAP.encloses(pin), "%s pin on the chart" % sites[i].code)
		check(map.hit(pin.get_center()) == map.airport_routes[i * 2], "%s pin" % sites[i].code)
		for j in 2:
			var row: Rect2 = map.row(i * 2 + j)
			check(map.hit(row.get_center()) == map.airport_routes[i * 2 + j] and row.end.y < map.LAUNCH.position.y, "Row %d" % (i * 2 + j))
			check(game.start_name(map.airport_routes[i * 2 + j]).begins_with(sites[i].code), "Name of %s" % sites[i].code)
	map.hide()


## Paths of a district as half width and points.
func roads(data: PackedVector2Array) -> Array:
	var paths := []
	var i := 0
	while i < data.size():
		var end := i + 1 + int(data[i].x)
		paths.append([data[i].y, data.slice(i + 1, end)])
		i = end
	return paths


func elsewhere(sites: Array) -> void:
	var fresh := sites.slice(2)
	var city: City = game.bay
	# Heights, pixel by pixel.
	var before: Image = old._heights.image
	var after: Image = city._heights.image
	check(before.get_size() == after.get_size(), "Size of the relief")
	var a := before.get_data()
	var b := after.get_data()
	var changed := 0
	var furthest := 0.0
	for i in range(0, a.size(), 4):
		if a.decode_u32(i) != b.decode_u32(i):
			changed += 1
			var pixel := i / 4
			var p := Geo.BOUNDS.position + (Vector2(pixel % before.get_width(), pixel / before.get_width()) + Vector2.ONE * 0.5) * STEP
			furthest = maxf(furthest, away(p, fresh))
	check(changed > 1000 and furthest < REACH, "%d heights changed, up to %.0f m away" % [changed, furthest])
	# Records of the districts. The packs themselves are whole.
	var zones := Ground.new(fresh).zones
	var ends := zones.duplicate() # With the 250 m beyond each end, where no building stays.
	for site in fresh:
		for strip in site.strips:
			for end in 2:
				var out: Vector2 = strip[1 - end].direction_to(strip[end])
				ends.append(Ground.Zone.new(strip[end] + out * 125.0, out, Vector2(250.0, strip[2])))
	var raw: Dictionary = load("res://scenery/cape/terrain/blocks.res").get_meta("cells")
	var fact := Ground.new(sites.slice(0, 1)).zones
	check(city._survey.size() == old._survey.size(), "Districts")
	for key: Vector2i in old._survey:
		var origin := Geo.BOUNDS.position + Vector2(key) * SIDE
		var cell := Rect2(origin, Vector2.ONE * SIDE)
		if not fact.any(func(zone) -> bool: return zone.bounds.grow(3000.0).intersects(cell)):
			check(old._survey[key] == raw[key], "Pack of %s" % key)
		var mine := zones.filter(func(zone) -> bool: return zone.bounds.grow(400.0).intersects(cell))
		var solid := ends.filter(func(zone) -> bool: return zone.bounds.grow(400.0).intersects(cell))
		if solid.is_empty():
			check(city._survey[key] == old._survey[key], "Survey of %s" % key)
			continue
		# None of the main roads was cut, and nothing else went but what lies in the zones.
		var wide := func(path: Array) -> bool: return absf(path[0]) >= MAJOR
		var paths := roads(old._survey[key][1])
		check(paths.filter(wide) == roads(city._survey[key][1]).filter(wide), "Main roads of %s" % key)
		var left := roads(city._survey[key][1])
		for path in paths:
			var points: PackedVector2Array = Transform2D(0.0, origin) * path[1]
			if not mine.any(func(zone) -> bool: return zone.intersects(points, 0, points.size())):
				check(path in left, "A street of %s, away from the fields" % key)
		for layer in [0, 4]:
			var kept := footprints(old._survey[key][layer], origin).filter(func(ring: PackedVector2Array) -> bool:
				return not solid.any(func(zone) -> bool: return zone.intersects(ring, 0, ring.size())))
			check(footprints(city._survey[key][layer], origin) == kept, "Buildings of %s" % key)
		# The skyline is built with the survey, on the old ground.
		for ring: PackedVector2Array in footprints(city._survey[key][4], origin):
			for p in ring:
				check(is_equal_approx(city.height_at(p.x, p.y), old.height_at(p.x, p.y)), "A tower at %s lost its ground" % p)


func footprints(data: PackedVector3Array, origin: Vector2) -> Array:
	var rings := []
	var i := 0
	while i < data.size():
		var ring := PackedVector2Array()
		for j in range(i + 1, i + 1 + int(data[i].x)):
			ring.append(origin + Vector2(data[j].x, data[j].y))
		rings.append(ring)
		i += ring.size() + 1
	return rings


func life(sites: Array) -> void:
	for i in 4:
		var site: Dictionary = sites[i]
		game.start(game.REGIONAL + i * 2, game.FLYING)
		var camera: Camera3D = root.get_viewport().get_camera_3d()
		camera.global_position = Field.world(site.ramp, 140)
		game.airport.set_hour(10)
		if i < 2:
			continue
		var surface: Node3D = game.airport.get_node(site.code)
		check(surface.visible and surface.lights.multimesh.instance_count > 80, "%s lamps" % site.code)
		for strip in site.strips:
			check(strip[3] in surface.ends and strip[4] in surface.ends, "%s painted numbers" % site.code)
		var details := surface.get_node_or_null("Details")
		check(details != null, "%s ramp" % site.code)
		if not details:
			continue
		var parked: MultiMeshInstance3D = details.get_node("Apron/Parked").get_child(0)
		check(not details.has_node("Apron/Buses"), "%s has no passengers" % site.code)
		if site.code == "FAWF":
			check(parked.name == "Fighters" and parked.multimesh.instance_count == 28, "Fighters at Wingfield")
		else:
			check(parked.name == "Trainers" and parked.multimesh.mesh.get_aabb().size.z < 12, "Light aircraft at Youngsfield")
		var way: Vector2 = site.strips[0][0].direction_to(site.strips[0][1])
		for j in parked.multimesh.instance_count:
			var p: Vector3 = parked.global_transform * parked.multimesh.get_instance_transform(j).origin
			var offset: Vector2 = Vector2(p.x, p.z) - site.ramp
			check(absf(offset.dot(way)) < site.size.x * 0.5 and absf(offset.cross(way)) < site.size.y * 0.5, "%s parked on the ramp" % site.code)
		var jet: Node3D = details.get_node("Traffic")
		var before := jet.position
		game.airport._process(2)
		check(jet.visible and jet.position.distance_to(before) > 5, "%s traffic" % site.code)


## The circuits run for ten minutes on their own clocks. None meets another.
func traffic(sites: Array) -> void:
	var details: Dictionary = game.airport._details
	check(details.size() == 4, "Traffic at every field")
	var nearest := {}
	for tick in 1200:
		for i: int in details:
			details[i].advance(tick * 0.5 + i * 47.0, true)
		for i in [2, 3]:
			for jet: Node3D in details[i]._flights:
				var p := jet.global_position
				if p.y < game.bay.height_at(p.x, p.z) - 0.01 or (p.y > 8.0 and game._contact(p - Vector3.UP * 3.0)):
					check(false, "%s traffic hits something at %s" % [sites[i].code, p])
					return
				for j: int in details:
					if j == i:
						continue
					for other: Node3D in details[j]._flights:
						var pair := Vector2i(mini(i, j), maxi(i, j))
						nearest[pair] = minf(nearest.get(pair, INF), p.distance_to(other.global_position))
	for pair: Vector2i in nearest:
		check(nearest[pair] > 300.0, "%s and %s: aircraft %.0f m apart" % [sites[pair.x].code, sites[pair.y].code, nearest[pair]])
