extends SceneTree
## Finishes, setbacks, roofs, waterfront and planting of the shipped survey.

const Geo := preload("res://scenery/nyc/geo.gd")
const City := preload("res://scenery/nyc/city/city.gd")
const District := preload("res://scenery/nyc/city/block.gd")
const Survey := preload("res://scenery/nyc/city/survey.gd")
const Styles := preload("res://scenery/nyc/city/styles.gd")
const Shore := preload("res://scenery/nyc/city/shore.gd")
const MVT := preload("res://scenery/world/mvt.gd")
var failed := false


## Elevated tracks: pieces join end to end, bridges cut them, and a line
## climbs from its portal to a level viaduct with one column on each side.
func railways() -> void:
	var rails := preload("res://scenery/nyc/city/rails.gd")
	var geo := preload("res://scenery/nyc/geo.gd")
	var start: Vector2 = geo.project(-73.80, 40.72)
	var pieces: Array[PackedVector2Array] = [
		PackedVector2Array([start + Vector2(900, 0), start + Vector2(450, 0)]),
		PackedVector2Array([start, start + Vector2(450.4, 0.2)]),
		PackedVector2Array([start + Vector2(450, 0), start + Vector2(450, 300)])]
	var lines := rails.join(pieces)
	check(lines.size() == 2, "a straight joint is followed, a right angle is not")
	var longest := 0.0
	for line in lines:
		longest = maxf(longest, rails.length(line))
	check(absf(longest - 900.0) < 2.0, "joined track length")
	var track: Array[PackedVector2Array] = [rails.resample(PackedVector2Array([start, start + Vector2(1200, 0)]))]
	var laid := rails.lay(track, func(_x: float, _z: float) -> float: return 10.0, [] as Array[Callable])
	var path: PackedVector3Array = laid.lines[0]
	check(path.size() == 101 and path[50].distance_to(path[51]) < 12.01, "stations every twelve metres")
	check(path[0].y < 12.5 and absf(path[50].y - 10.0 - rails.CLEARANCE) < 0.01, "ramps down to the portal")
	var spans := 0
	var legs := 0
	for key in laid.spans:
		spans += laid.spans[key].size() / 12
	for key in laid.legs:
		legs += laid.legs[key].size() / 12
	check(spans == 100 and legs == 202, "a span between stations and a pair of columns at each")
	var bridge: Array = rails.Reserves.BRIDGES[0]
	var a: Vector2 = geo.project(bridge[0], bridge[1])
	var b: Vector2 = geo.project(bridge[2], bridge[3])
	var over: Array[PackedVector2Array] = [PackedVector2Array([a - (b - a) * 0.3, b + (b - a) * 0.3])]
	check(rails.outside_bridges(over).size() == 2, "no viaduct over the Brooklyn Bridge")


func _initialize() -> void:
	_run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func finishes() -> void:
	for kind in 8:
		for i in 8:
			var code := Styles.encode(kind, hash(i * 77 + kind), null) if kind > 0 else 0
			# The code shares a single-precision number with a three-bit flag.
			var packed := Vector3(0, 0, 3 + 8 * code)
			check(int(packed.z) & 7 == 3 and int(packed.z) >> 3 == code, "Finish %d survives packing" % kind)
			check(Styles.kind(code) == kind, "Kind %d" % kind)
	var red := Color.from_string("#a03020", Color.WHITE)
	check(Styles.kind_of(Vector2.ZERO, 20, 300, 5, red) == Styles.Kind.BRICK, "Mapped red walls are brick")
	check(Styles.kind_of(Vector2.ZERO, 180, 900, 5, Color.from_string("#334455", Color.WHITE)) == Styles.Kind.GLASS,
			"Mapped slate-blue towers are glass")
	# Halves of a building cut by a district edge agree on their identity.
	var west := PackedVector2Array([Vector2(1840, 100), Vector2(1855, 100), Vector2(1855, 130), Vector2(1840, 130)])
	var east := PackedVector2Array([Vector2(0, 100), Vector2(9, 100), Vector2(9, 130), Vector2(0, 130)])
	check(Styles.identity(west, 1855, Vector2.ZERO) == Styles.identity(east, 1855, Vector2(1855, 0)), "One building, one finish")
	check(Styles.manhattan(Vector2(-73.985, 40.75)) and not Styles.manhattan(Vector2(-73.95, 40.70)), "Manhattan is an island")


func survey_rules() -> void:
	var survey := Survey.new()
	survey._bins.resize(Survey.Block.BINS * Survey.Block.BINS)
	survey.tile = Survey.Block.new(Vector2i(12, 10), Geo)
	survey.water.resize(64 * 64)
	var lot := PackedVector2Array([Vector2(100, 100), Vector2(160, 100), Vector2(160, 150), Vector2(100, 150)])
	survey._collect(MVT.POLYGON, lot, {"layer": "building", "render_height": "150", "hide_3d": "1"})
	survey._flush()
	survey._settle()
	check(survey.towers.is_empty(), "Outlines give way to their mapped parts")
	survey._collect(MVT.POLYGON, lot, {"layer": "building", "render_height": "150"})
	survey._flush()
	survey._settle()
	var steps := 0
	var top := 0.0
	var i := 0
	while i < survey.towers.size():
		check(survey.towers[i].z <= top, "Every step stands on the one below")
		top = survey.towers[i].y
		steps += 1
		i += int(survey.towers[i].x) + 1
	check(top == 150.0, "The tower keeps its surveyed height")
	check(steps >= 2 or Styles.kind(int(survey.towers[1].z)) == Styles.Kind.SLAB, "Setbacks: %d" % steps)
	# Two overlapping waters and a pier: only the outer edge is a shore.
	var sea := PackedVector2Array([Vector2(0, 0), Vector2(1000, 0), Vector2(1000, 400), Vector2(0, 400)])
	var bay := PackedVector2Array([Vector2(500, 0), Vector2(1500, 0), Vector2(1500, 400), Vector2(500, 400)])
	var pier := PackedVector2Array([Vector2(700, 300), Vector2(730, 300), Vector2(730, 420), Vector2(700, 420)])
	survey._collect(MVT.POLYGON, sea, {"layer": "water", "class": "ocean"})
	survey._collect(MVT.POLYGON, bay, {"layer": "water", "class": "ocean"})
	survey._collect(MVT.POLYGON, pier, {"layer": "transportation", "class": "pier"})
	check(survey.afloat(Vector2(750, 200)) and not survey.afloat(Vector2(715, 350)), "Water around a pier")
	for edge in survey.shores():
		check(not (edge[0].x == edge[1].x and edge[0].x in [500.0, 1000.0]), "No shore where the waters overlap")
	var field := survey._distance_field()
	check(field[50 * 256 + 90] > 128 and field[int(350 / 7.246) * 256 + int(715 / 7.246)] < 128, "Piers are ashore")


func shipped(city: City) -> void:
	var kinds := {}
	var skipped := 0
	for site in [[-73.9850, 40.7560], [-74.0100, 40.7080], [-73.9780, 40.6720], [-73.9500, 40.7800],
			[-73.8600, 40.7300], [-74.0350, 40.7180], [-73.8900, 40.8500]]:
		var key := Vector2i((Geo.project(site[0], site[1]) - Geo.BOUNDS.position) / (Geo.WIDTH / 4))
		var records: Array = city._survey[key]
		for shapes: PackedVector3Array in [records[0], records[4]]:
			var i := 0
			while i < shapes.size():
				kinds[Styles.kind(int(shapes[i + 1].z) >> 3)] = true
				i += int(shapes[i].x) + 1
		var district := city._new_block(key) as District
		district.build_tile(records, city._heights)
		skipped += district.skipped
		var points: PackedVector3Array = district.arrays[Mesh.ARRAY_VERTEX]
		check(points.size() < District.WALLS + 80000, "Vertex budget in %s: %d" % [key, points.size()])
		check(not district.fittings[0].is_empty() or site[0] > -73.87, "Water tanks over %s" % key)
		for row in district.fittings:
			check(row.size() % 16 == 0, "Whole rooftop instances")
	check(kinds.size() == 7, "Every finish is in use: %s" % [kinds.keys()])
	check(skipped <= 12, "Solid buildings are visible: %d are not" % skipped)


func waterfront(city: City) -> void:
	for site in [[-74.0450, 40.6600], [-74.0200, 40.7400], [-73.9700, 40.7350]]:
		var p := Geo.project(site[0], site[1])
		check(city.harbor.afloat(p) and city.height_at(p.x, p.y) == 0.0, "Afloat at %s" % [site])
	for site in [[-74.0445, 40.6892], [-74.0168, 40.6892], [-73.9510, 40.7610], [-74.0115, 40.7293]]:
		var p := Geo.project(site[0], site[1])
		check(city.height_at(p.x, p.y) > 1.5, "Islands and piers at %s" % [site])
	var reservoir := Geo.project(-73.9625, 40.7855)
	check(city.height_at(reservoir.x, reservoir.y) > 15.0, "The reservoir stays above the sea")
	check(Shore.exposed(Geo.project(-73.980, 40.570)) and not Shore.exposed(Geo.project(-74.03, 40.68)), "Surf only on the ocean side")
	var edges := city.find_children("Shore_*", "MeshInstance3D", false, false)
	var lakes := city.find_children("Lakes_*", "MeshInstance3D", false, false)
	check(edges.size() > 150 and lakes.size() > 200, "Waterfront and lakes: %d, %d" % [edges.size(), lakes.size()])
	for tile in edges + lakes:
		if not tile.mesh.get_aabb().is_finite():
			check(false, "Broken shore in %s" % tile.name)


func trees(city: City) -> void:
	var count := 0
	var wet := 0
	for key: Vector2i in city._planted:
		var origin := Geo.BOUNDS.position + Vector2(key) * (Geo.WIDTH / 4)
		var row: PackedVector4Array = city._planted[key]
		count += row.size()
		for i in range(0, row.size(), 97):
			wet += int(city.harbor.afloat(origin + Vector2(row[i].x, row[i].y)))
	check(count > 1000000, "Street and park trees: %d" % count)
	check(wet == 0, "%d trees in the harbour" % wet)


func _run() -> void:
	finishes()
	survey_rules()
	railways()
	var city := City.new()
	root.add_child(city)
	shipped(city)
	waterfront(city)
	trees(city)
	city.free()
	print("New York city: ", "FAILED" if failed else "OK")
	quit(int(failed))
