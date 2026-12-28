extends "res://scenery/nyc/terrain/bake.gd"
## Cape survey adjustments run before the shared skyline and collision bake.
const Cape := preload("res://scenery/cape/geo.gd")
const Airports := preload("res://scenery/cape/airports/sites.gd")
const Reserves := preload("res://scenery/cape/landmarks/reserves.gd")
const Cover := preload("res://scenery/world/canopy.gd").Cover
const STEP := Cape.WIDTH / 256.0
var campus: Array


class CapeSurvey extends Survey:
	const PITCH := 3.0
	# Match the densest fully mapped district, in Khayelitsha.
	const HOUSES := 7600
	const HOMES := ["minor", "residential", "living_street", "tertiary"]
	const OPEN := ["wood", "grass", "wetland", "sand", "rock", "farmland"]
	var _homes: Array[PackedVector2Array] = []
	var _streets := []
	var _taken := PackedByteArray()
	var _wide: int
	var _campus: Array
	var campus: Array

	# Leave mountain reservoirs at their surveyed height in the photograph.
	# Excavating an upland lake to match the ocean creates a 750 m pit.
	func _collect(kind: int, path: PackedVector2Array, props: Dictionary) -> void:
		if props.layer == "water" and props.get("class") not in ["ocean", "dock"]:
			cover.record(kind, path, props)
			_claim(path, 1)
			return
		var label: String = props.get("class", "")
		match props.layer:
			"landuse":
				if label == "residential":
					_homes.append(path)
				elif label not in ["suburb", "neighbourhood", "quarter"]:
					_claim(path, 1)
			"park", "water", "aeroway", "building":
				if kind == MVT.POLYGON:
					_claim(path, 1)
			"landcover":
				if label in OPEN:
					_claim(path, 1)
			"transportation":
				if kind == MVT.LINE and props.get("brunnel") != "tunnel":
					var width: float = MVT.WIDTH.get(label, 4)
					_pave(_taken, path, 1.8 if label == "path" else width * 0.5 + 1.5)
					if label in HOMES and props.get("brunnel") != "bridge":
						_streets.append([path, width * 0.5])
		super(kind, path, props)


	func compile(index: Vector2i, dir: String, zones: Array) -> bool:
		_wide = ceili(_side / PITCH)
		tile = Block.new(index, _geo)
		var anchor: Array = Reserves.SITES[5]
		var middle := Cape.project(anchor[0], anchor[1]) - tile.origin
		var near := Rect2(Vector2.ZERO, Vector2.ONE * _side).grow(400.0).has_point(middle)
		for plot in campus if near else []:
			_campus.append(Transform2D(0.0, middle) * (plot[2] as PackedVector2Array))
		_taken.resize(_wide * _wide)
		if not super(index, dir, zones):
			return false
		_settle()
		records[0] = buildings
		records[2] = cover._mask
		records[5] = _collision_index()
		return true


	# OpenStreetMap has the streets and residential areas of the Cape Flats,
	# but few of the houses. Line those streets with plots wherever nothing
	# else is mapped. The plots are plausible, not surveyed.
	func _settle() -> void:
		var zone := PackedByteArray()
		zone.resize(_taken.size())
		for path in _homes:
			_scan(zone, path, 1 if not Geometry2D.is_polygon_clockwise(path) else 0)
		_neighbourhoods(zone)
		var rng := RandomNumberGenerator.new()
		rng.seed = hash(tile.cell)
		var middle := (tile.origin + Vector2.ONE * _side * 0.5)
		# Small plots on the Flats, gardens below the mountain and inland.
		var flats: Vector2 = Cape.project(18.492, -33.925)
		var dense := middle.x > flats.x and middle.y > flats.y
		cover._visits = 300000
		cover._edges = 24000000
		var built := 0
		for street in _streets:
			var path: PackedVector2Array = street[0]
			for side: float in [-1.0, 1.0]:
				var along := rng.randf_range(4.0, 12.0)
				for i in range(1, path.size()):
					var span := path[i - 1].distance_to(path[i])
					var axis := path[i - 1].direction_to(path[i])
					while along < span and built < HOUSES and count < 8400:
						var front := rng.randf_range(7.0, 10.5) if dense else rng.randf_range(12.0, 19.0)
						var depth := rng.randf_range(7.5, 11.0) if dense else rng.randf_range(9.0, 14.0)
						var yard := rng.randf_range(3.0, 4.5) if dense else rng.randf_range(6.0, 10.0)
						var out: Vector2 = axis.orthogonal() * side
						var center: Vector2 = path[i - 1] + axis * along + out * (street[1] + yard + depth * 0.5)
						if _plot(center, axis * front * 0.5, out * depth * 0.5, zone, rng):
							built += 1
							along += front + (rng.randf_range(2.5, 5.0) if dense else rng.randf_range(6.0, 12.0))
						else:
							along += 4.0
					along -= span
		# Garden trees between the houses, from the canopy's own candidates.
		for index in cover._mask.size():
			var p := cover._point(index)
			if cover._mask[index] != Cover.NONE or _taken[_cell(p)] != 0:
				continue
			var share := (14 if dense else 55) if zone[_cell(p)] == 1 else 0
			for outline: PackedVector2Array in _campus:
				if outline[0].distance_squared_to(p) < 90.0 * 90.0:
					share = 85 # Oaks and pines shade the terraces at UCT.
					break
			if hash(index * 31) % 100 < share:
				cover._mask[index] = Cover.PARK


	func _plot(center: Vector2, half: Vector2, deep: Vector2, zone: PackedByteArray, rng: RandomNumberGenerator) -> bool:
		if not _vacant(center, half, deep, zone):
			return false
		var two := rng.randf() < 0.16
		return _build(center, half, deep, snappedf(rng.randf_range(5.6, 6.8) if two else rng.randf_range(3.2, 4.3), 0.25))


	func _vacant(center: Vector2, half: Vector2, deep: Vector2, zone: PackedByteArray) -> bool:
		if not Rect2(Vector2.ZERO, Vector2.ONE * _side).grow(-12.0).has_point(center):
			return false
		for u: float in [-1.0, -0.33, 0.33, 1.0]:
			for v: float in [-1.0, -0.33, 0.33, 1.0]:
				var index := _cell(center + half * u + deep * v)
				if zone[index] != 1 or _taken[index] != 0:
					return false
		return true


	func _build(center: Vector2, half: Vector2, deep: Vector2, height: float) -> bool:
		var ring := PackedVector2Array()
		# An eighth of a metre keeps the pack compressible.
		for corner: Vector2 in [-half - deep, half - deep, half + deep, deep - half]:
			ring.append(((center + corner) * 8.0).round() / 8.0)
		if Geometry2D.is_polygon_clockwise(ring):
			ring.reverse()
		var before := count
		_footprint(ring, {"render_height": height})
		if count == before:
			return false
		_claim(ring, 1)
		cover.record(MVT.POLYGON, ring, {"layer": "building"})
		return true


	func _cell(p: Vector2) -> int:
		var c := Vector2i(p / PITCH).clamp(Vector2i.ZERO, Vector2i.ONE * (_wide - 1))
		return c.y * _wide + c.x


	func _claim(path: PackedVector2Array, value: int) -> void:
		_scan(_taken, path, value)
		# Narrow shapes can fall between the rows.
		for p in path:
			if Rect2(0, 0, _side, _side).has_point(p):
				_taken[_cell(p)] = value


	# Many suburbs have streets but no residential outline. A dense grid of
	# minor roads is one; a lone farm road or an estate road isn't.
	func _neighbourhoods(zone: PackedByteArray) -> void:
		const BLOCK := 8
		var lengths := PackedFloat32Array()
		lengths.resize(BLOCK * BLOCK)
		for street in _streets:
			var path: PackedVector2Array = street[0]
			for i in range(1, path.size()):
				var c := Vector2i((path[i - 1] + path[i]) * 0.5 / _side * BLOCK)
				if Rect2i(0, 0, BLOCK, BLOCK).has_point(c):
					lengths[c.y * BLOCK + c.x] += path[i - 1].distance_to(path[i])
		for street in _streets:
			var path: PackedVector2Array = street[0]
			for i in range(1, path.size()):
				var c := Vector2i((path[i - 1] + path[i]) * 0.5 / _side * BLOCK).clamp(Vector2i.ZERO, Vector2i.ONE * (BLOCK - 1))
				if lengths[c.y * BLOCK + c.x] > 520.0:
					_pave(zone, path.slice(i - 1, i + 1), 34.0)


	func _pave(target: PackedByteArray, path: PackedVector2Array, radius: float) -> void:
		var reach := ceili(radius / PITCH)
		for i in range(1, path.size()):
			var n := maxi(1, ceili(path[i - 1].distance_to(path[i]) / maxf(PITCH, radius * 0.4)))
			for j in n + 1:
				var p := path[i - 1].lerp(path[i], float(j) / n)
				var c := Vector2i((p / PITCH).floor())
				for y in range(maxi(0, c.y - reach), mini(_wide, c.y + reach + 1)):
					for x in range(maxi(0, c.x - reach), mini(_wide, c.x + reach + 1)):
						if ((Vector2(x, y) + Vector2.ONE * 0.5) * PITCH).distance_to(p) <= radius:
							target[y * _wide + x] = 1


	func _scan(target: PackedByteArray, path: PackedVector2Array, value: int) -> void:
		var top := INF
		var low := -INF
		for p in path:
			top = minf(top, p.y)
			low = maxf(low, p.y)
		for y in range(maxi(0, floori(top / PITCH)), mini(_wide, ceili(low / PITCH) + 1)):
			var row := (y + 0.5) * PITCH
			var crossings := PackedFloat32Array()
			for i in path.size():
				var a := path[i - 1]
				var b := path[i]
				if (a.y > row) != (b.y > row):
					crossings.append(lerpf(a.x, b.x, inverse_lerp(a.y, b.y, row)) / PITCH)
			crossings.sort()
			for i in range(0, crossings.size() - 1, 2):
				for x in range(maxi(0, roundi(crossings[i])), mini(_wide, roundi(crossings[i + 1]))):
					target[y * _wide + x] = value


	# The model replaces a building when most of the footprint is shared.
	func _modelled(path: PackedVector2Array) -> bool:
		for outline: PackedVector2Array in _campus:
			var shared := 0.0
			for part in Geometry2D.intersect_polygons(path, outline):
				shared += absf(_area(part))
			if shared > 0.4 * absf(_area(path)):
				return true
		return false


	func _area(path: PackedVector2Array) -> float:
		var area := 0.0
		for i in path.size():
			area += path[i - 1].cross(path[i]) * 0.5
		return area


	func _footprint(path: PackedVector2Array, props: Dictionary) -> void:
		if not _campus.is_empty() and _modelled(path):
			return
		# The Flats include a 2672 m warehouse. Use a normal low-rise
		# fallback before compiling both mesh and collision records.
		var height := float(props.get("render_height", 8))
		if height > 300 or height <= 0:
			props = {"render_height": 8}
		super(path, props)


func _init() -> void:
	geo = Cape
	fields = Airports.fields().slice(0, Airports.SURVEYED) # The city makes room for the others.
	output = "res://scenery/cape/terrain/"


func _prepare() -> void:
	campus = Reserves.campus()
	zones.append_array(Airports.approach_zones())


func _survey() -> Survey:
	var survey := CapeSurvey.new(Cape, Reserves.SITES, Reserves.BRIDGES)
	survey.campus = campus
	return survey


func _compile(i: int) -> void:
	super(i)
	var cell := cells[i]
	if not cell:
		return
	var mask: PackedByteArray = cell.records[2]
	var photo := Image.new()
	var key := Cape.TILES.position * 4 + cell.tile.cell
	var path := dir.path_join("%d-%d.jpg" % [key.x, key.y])
	if photo.load_jpg_from_buffer(FileAccess.get_file_as_bytes(path)) != OK:
		cells[i] = null
		return
	for index in mask.size():
		if mask[index] == Cover.BLOCKED:
			continue
		var point := cell.cover._point(index)
		var pixel := Vector2i(point * (4.0 / STEP))
		var relief := cell.relief.get_pixelv(pixel / 4)
		var h := (relief.r8 * 256 + relief.g8) / 16.0 - 16
		var c := photo.get_pixelv(pixel)
		# Don't turn coastal sand, upland rock or the exposed fynbos plateau
		# into a forest just because a whole national park is tagged green.
		var sand := h < 16 and c.r8 > 135 and c.g8 > 120 and c.b8 > 85
		var green := c.g8 > c.r8 + 1 and c.g8 > c.b8 + 5 and c.g8 < 135
		if h < 1.5 or h > 730 or sand or (h < 6 and not green):
			mask[index] = Cover.BLOCKED
		elif green:
			mask[index] = Cover.WOOD
		elif mask[index] == Cover.PARK and h > 220:
			mask[index] = Cover.NONE
		for site in cell._sites:
			if point.distance_to(site[0]) < site[1] + 5.0:
				mask[index] = Cover.BLOCKED
		for span in cell._spans:
			var near := Geometry2D.get_closest_point_to_segment(point, span[0], span[1])
			if point.distance_to(near) < span[2] * 0.5 + 6.0:
				mask[index] = Cover.BLOCKED


# Run after the entire relief is available, including adjacent tiles.
# The canopy samples the DEM directly, whereas the mesh interpolates the
# corners of its triangles. The difference can reach 13 m on coastal cliffs.
func _extrude(i: int) -> void:
	var cell := cells[i]
	var origin := cell.tile.origin
	var sample := func(x: float, z: float) -> float:
		return heights.sample(origin.x + x, origin.y + z)
	cell.tile._height = sample
	var mask: PackedByteArray = cell.records[2]
	for index in mask.size():
		if mask[index] == Cover.BLOCKED:
			continue
		var point := cell.cover._point(index)
		var visible := cell.tile._surface(point)
		if visible < 1.5 or sample.call(point.x, point.y) > visible + 1.0:
			mask[index] = Cover.BLOCKED
	super(i)


func _grade(elevation: Image) -> void:
	Airports.grade_approaches(elevation)
	# Level both stadiums, the castle and two station pads. The raw DEM has
	# the roofs of Newlands in it, 20 m above the streets. At the summit the
	# coarse DEM averages the cliff and the top station into a steep ramp.
	var levels := [8.0, 5.0, 1067.0, 364.0, 25.0]
	var radii := [195.0, 165.0, 40.0, 40.0, 150.0]
	for i in levels.size(): # UCT and the harbour keep their mapped ground.
		var site: Array = Reserves.SITES[i]
		var point := Cape.project(site[0], site[1])
		_grade_strip(elevation, point, point, levels[i], radii[i], i == 2)
	for span in Reserves.BRIDGES:
		var a := Cape.project(span[0], span[1])
		var b := Cape.project(span[2], span[3])
		_grade_strip(elevation, a, b, 4.0, 55.0)


# Include the samples interpolated by the deck edges; leave all water,
# airport blend strength and the survey's road lighting channel intact.
func _grade_strip(image: Image, a: Vector2, b: Vector2, level: float, radius: float, summit := false) -> void:
	var extent := radius + 65.0
	var box := Rect2(a - Cape.BOUNDS.position, Vector2.ZERO).expand(b - Cape.BOUNDS.position).grow(extent)
	for y in range(floori(box.position.y / STEP), ceili(box.end.y / STEP)):
		for x in range(floori(box.position.x / STEP), ceili(box.end.x / STEP)):
			var c := image.get_pixel(x, y)
			if c.r8 == 0:
				continue
			var point := Cape.BOUNDS.position + (Vector2(x, y) + Vector2.ONE * 0.5) * STEP
			var near := Geometry2D.get_closest_point_to_segment(point, a, b) if a != b else a
			var weight := smoothstep(radius, extent, point.distance_to(near))
			# Keep the approach below the last 80 m of the cableway.
			var grade := level + 0.8 * minf(point.y - a.y, 10.0) if summit else level
			var code := roundi(lerpf((grade + 16) * 16, c.r8 * 256 + c.g8, weight))
			image.set_pixel(x, y, Color8(code >> 8, code & 255, c.b8, c.a8))
