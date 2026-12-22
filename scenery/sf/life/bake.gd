extends SceneTree
## Compile the Bay's railways: joined tracks set on the ground or on viaducts.
## usage: godot --headless --path . -s scenery/sf/life/bake.gd -- <tile directory>

const Geo := preload("res://scenery/sf/geo.gd")
const Survey := preload("res://scenery/sf/life/survey.gd")
const Rails := preload("res://scenery/nyc/city/rails.gd")
const Relief := preload("res://scenery/bay.gd").ReliefSampler
const Kind := Survey.Kind
const OUTPUT := "res://scenery/sf/life/rails.res"
const SIDE := Geo.WIDTH / 4.0
const STATION := Rails.STATION
# Rails above the street, or above the ground beside it.
const LEVEL := {Kind.STREET: 0.34, Kind.METRO: 0.40, Kind.BART: 0.8, Kind.RAIL: 0.8}
const VIADUCT := {Kind.STREET: 0.34, Kind.METRO: 5.0, Kind.BART: 8.2, Kind.RAIL: 4.5}
const STEEPEST := {Kind.STREET: 3.0, Kind.METRO: 1.1, Kind.BART: 0.48, Kind.RAIL: 0.36}
# The cable cars' hills, apart from Market Street and the waterfront.
const HILLS := [-122.4240, 37.7853, -122.3965, 37.8062]
# Avenues of palms: beside the tracks of the Embarcadero, on the median of
# Dolores Street and along both sides of the Avenue of the Palms.
const PROMENADE := [-122.4110, 37.8083, -122.4060, 37.8066, -122.4030, 37.8049, -122.3933, 37.7942,
	-122.3881, 37.7886, -122.3882, 37.7818, -122.3978, 37.7731]
const DOLORES := [-122.426833, 37.7690, -122.426675, 37.7675, -122.425960, 37.7600, -122.425187, 37.7520, -122.424228, 37.7420]
const ISLAND := [-122.37446, 37.82154, -122.37237, 37.81850]
const MARKET := [-122.4360, 37.7622, -122.3946, 37.7946]

var dir: String
var grid := Geo.TILES.size * 4
var relief := Relief.new()
var tiles: Array[Survey] = []


func _initialize() -> void:
	if OS.get_cmdline_user_args().size() != 1:
		printerr("Expected -- <tile directory>")
		quit(2)
		return
	dir = OS.get_cmdline_user_args()[0]
	tiles.resize(grid.x * grid.y)
	var job := WorkerThreadPool.add_group_task(_compile, tiles.size(), 8)
	WorkerThreadPool.wait_for_group_task_completion(job)
	var bridges := {}
	for tile in tiles:
		if not tile:
			quit(1)
			return
		for p in tile.raised:
			bridges[Vector2i((p / 4.0).floor())] = true
	var pack := Resource.new()
	var beds := {}
	var spans := {}
	var piers := {}
	var all := []
	for kind: int in Kind.values():
		var pieces: Array[PackedVector2Array] = []
		for tile in tiles:
			tile.rails.assign(tile.tracks[kind])
			pieces.append_array(Rails.gather(tile))
		var lines: Array[PackedVector2Array] = []
		for line in Rails.join(pieces):
			lines.append(Rails.resample(line))
		var bins := {}
		for i in lines.size():
			for k in lines[i].size():
				bins.get_or_add(Vector2i((lines[i][k] / 16.0).floor()), []).append([i, k])
		var metres := 0.0
		for i in lines.size():
			var path := _lay(lines[i], kind, bridges, beds, spans, piers)
			metres += (path.size() - 1) * STATION
			# Keep right: the other track of a pair lies on the left.
			var last := path.size() - 1
			var ahead := lines[i][mini(last / 2 + 1, last)] - lines[i][last / 2]
			var hand := Vector2(-ahead.y, ahead.x).normalized()
			if Rails._beside(lines, bins, i, lines[i][last / 2], hand, 0.0) and not Rails._beside(lines, bins, i, lines[i][last / 2], -hand, 0.0):
				path.reverse()
			all.append([kind if kind != Kind.STREET or not _cable(lines[i]) else -1, path])
		print(Kind.keys()[kind], ": ", lines.size(), " lines, ", roundi(metres / 1000.0), " km")
	pack.set_meta("palms", _palms(all))
	pack.set_meta("lines", all)
	pack.set_meta("beds", beds)
	pack.set_meta("spans", spans)
	pack.set_meta("piers", piers)
	quit(ResourceSaver.save(pack, OUTPUT, ResourceSaver.FLAG_COMPRESS))


func _compile(i: int) -> void:
	var index := Vector2i(i % grid.x, i / grid.x)
	var tile := Survey.new()
	if tile.compile(index, dir, []):
		tiles[i] = tile
	else:
		printerr("Invalid tile: ", Geo.TILES.position * 4 + index)


static func _line(degrees: Array) -> PackedVector2Array:
	var line := PackedVector2Array()
	for i in range(0, degrees.size(), 2):
		line.append(Geo.project(degrees[i], degrees[i + 1]))
	return line


static func _away(p: Vector2, line: PackedVector2Array) -> float:
	var away := INF
	for i in range(1, line.size()):
		away = minf(away, Geometry2D.get_closest_point_to_segment(p, line[i - 1], line[i]).distance_to(p))
	return away


# Rows of palms, clear of lanes, crossings, rails and one another.
func _palms(lines: Array) -> PackedVector3Array:
	var rows := []
	var promenade := _line(PROMENADE)
	var rails: Array[PackedVector2Array] = []
	for entry in lines:
		if entry[0] > Kind.METRO:
			continue
		var track := PackedVector2Array()
		for p: Vector3 in entry[1]:
			if _away(Vector2(p.x, p.z), promenade) < 60.0:
				track.append(Vector2(p.x, p.z))
			elif not track.is_empty():
				rails.append(track)
				track = PackedVector2Array()
		if not track.is_empty():
			rails.append(track)
	for track in rails:
		rows.append([track, 3.4, 5.6])
		rows.append([track, -3.4, 5.6])
	rows.append([_line(DOLORES), 0.0, 4.4])
	rows.append([_line(ISLAND), 7.5, 5.6])
	rows.append([_line(ISLAND), -7.5, 5.6])
	var streets: Array[PackedVector2Array] = []
	for tile in tiles:
		for street in tile.streets:
			for row in [promenade, _line(DOLORES), _line(ISLAND)]:
				if _away(street[street.size() / 2], row) < 900.0:
					streets.append(street)
					break
	var palms := PackedVector3Array()
	for row in rows:
		var line: PackedVector2Array = row[0]
		var next := 6.0
		for i in range(1, line.size()):
			var way := line[i] - line[i - 1]
			while next < way.length():
				var p := line[i - 1] + way.normalized() * next + way.normalized().orthogonal() * float(row[1])
				next += 12.0
				var clear := true
				for palm in palms:
					clear = clear and Vector2(palm.x, palm.z).distance_to(p) > 8.0
				for street in streets:
					clear = clear and _away(p, street) > row[2]
				for track in rails:
					clear = clear and _away(p, track) > 2.9
				if clear:
					palms.append(Vector3(p.x, maxf(relief.height_at(p.x, p.y), 1.5), p.y))
			next -= way.length()
	print("PALMS: ", palms.size())
	return palms


static func _cable(line: PackedVector2Array) -> bool:
	var a := Geo.project(MARKET[0], MARKET[1])
	var b := Geo.project(MARKET[2], MARKET[3])
	var inside := 0
	for p in line:
		var at := Geo.lon_lat(p)
		var hill: bool = at.x > HILLS[0] and at.y > HILLS[1] and at.x < HILLS[2] and at.y < HILLS[3]
		inside += int(hill and Geometry2D.get_closest_point_to_segment(p, a, b).distance_to(p) > 90.0)
	return inside * 3 > line.size() * 2


func _lay(line: PackedVector2Array, kind: int, bridges: Dictionary, beds: Dictionary, spans: Dictionary, piers: Dictionary) -> PackedVector3Array:
	var last := line.size() - 1
	var levels := PackedFloat32Array()
	var high := PackedByteArray()
	for p in line:
		var up := false
		for y in range(-1, 2):
			for x in range(-1, 2):
				up = up or bridges.has(Vector2i((p / 4.0).floor()) + Vector2i(x, y))
		high.append(int(up))
		levels.append(maxf(relief.height_at(p.x, p.y), 1.5) + (VIADUCT[kind] if up else LEVEL[kind]))
	# Streetcars follow the hill; trains even it out, as their earthworks do.
	for pass_index in (1 if kind == Kind.STREET else 4):
		var source := levels.duplicate()
		var reach := 1 if kind == Kind.STREET else 4
		for k in line.size():
			var total := 0.0
			for j in range(-reach, reach + 1):
				total += source[clampi(k + j, 0, last)]
			levels[k] = total / (2 * reach + 1)
	var limit: float = STEEPEST[kind]
	for order in [range(1, line.size()), range(last - 1, -1, -1)]:
		for k: int in order:
			var from := levels[k - 1] if order[0] == 1 else levels[k + 1]
			levels[k] = maxf(levels[k], from - limit)
	var path := PackedVector3Array()
	for k in line.size():
		path.append(Vector3(line[k].x, levels[k], line[k].y))
	if kind == Kind.STREET:
		return path
	for k in last:
		var middle := (path[k] + path[k + 1]) * 0.5
		var over := middle.y - relief.height_at(middle.x, middle.z)
		var frame := Basis.looking_at(path[k + 1] - path[k])
		if high[k] or over > 3.6:
			_row(spans, middle, frame)
			if k % 2 == 0:
				_row(piers, path[k], Basis(Vector3.UP, frame.get_euler().y))
		else:
			_row(beds, middle, frame)
	return path


static func _row(cells: Dictionary, at: Vector3, frame: Basis) -> void:
	var key := Vector2i(((Vector2(at.x, at.z) - Geo.BOUNDS.position) / SIDE).floor())
	var corner := Geo.BOUNDS.position + Vector2(key) * SIDE
	if not cells.has(key):
		cells[key] = PackedFloat32Array()
	cells[key].append_array(PackedFloat32Array([frame.x.x, frame.y.x, frame.z.x, at.x - corner.x,
			frame.x.y, frame.y.y, frame.z.y, at.y, frame.x.z, frame.y.z, frame.z.z, at.z - corner.y]))
