extends "res://scenery/nyc/terrain/bake.gd"
## Cape survey adjustments run before the shared skyline and collision bake.
const Cape := preload("res://scenery/cape/geo.gd")
const Airports := preload("res://scenery/cape/airports/sites.gd")
const Reserves := preload("res://scenery/cape/landmarks/reserves.gd")
const Cover := preload("res://scenery/world/canopy.gd").Cover
const STEP := Cape.WIDTH / 256.0


class CapeSurvey extends Survey:
	# Leave mountain reservoirs at their surveyed height in the photograph.
	# Excavating an upland lake to match the ocean creates a 750 m pit.
	func _collect(kind: int, path: PackedVector2Array, props: Dictionary) -> void:
		if props.layer == "water" and props.get("class") not in ["ocean", "dock"]:
			cover.record(kind, path, props)
			return
		super(kind, path, props)

	func _footprint(path: PackedVector2Array, props: Dictionary) -> void:
		# The Flats include a 2672 m warehouse. Use a normal low-rise
		# fallback before compiling both mesh and collision records.
		var height := float(props.get("render_height", 8))
		if height > 300 or height <= 0:
			props = {"render_height": 8}
		super(path, props)


func _init() -> void:
	geo = Cape
	fields = Airports.fields()
	output = "res://scenery/cape/terrain/"


func _prepare() -> void:
	zones.append_array(Airports.approach_zones())


func _survey() -> Survey:
	return CapeSurvey.new(Cape, Reserves.SITES, Reserves.BRIDGES)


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
	for i in levels.size():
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
