extends "res://scenery/nyc/terrain/bake.gd"
## Preserve coastal relief and ocean masks. Bridges and landmarks use
## the same reserves as the models.

const Rio := preload("res://scenery/rio/geo.gd")
const Landmarks := preload("res://scenery/rio/landmarks/landmarks.gd")
const Airports := preload("res://scenery/rio/airports/sites.gd")
const Reserves := preload("res://scenery/rio/landmarks/reserves.gd")
const Infill := preload("res://scenery/rio/terrain/infill.gd")
const WALKS := preload("res://scenery/rio/beach/walks.json")
const Peaks := preload("res://scenery/rio/terrain/peaks.gd")

var _photo := Image.new()


func _init() -> void:
	geo = Rio
	fields = Airports.fields()
	output = "res://scenery/rio/terrain/"


func _prepare() -> void:
	zones.append_array(Airports.approach_zones())
	_photo.load_jpg_from_buffer(FileAccess.get_file_as_bytes(output + "region.jpg"))


func _survey() -> Survey:
	var survey := Infill.new(Rio, Reserves.SITES, Reserves.BRIDGES)
	survey.dem = dem
	survey.photo = _photo
	return survey


func _compile(i: int) -> void:
	super(i)
	var cell := cells[i]
	if not cell:
		return
	# Keep the mountain forest, but leave room for crowns around the
	# custom station platforms and statue not present in the survey.
	for site in cell._sites:
		var mask: PackedByteArray = cell.records[2]
		for index in mask.size():
			if cell.cover._point(index).distance_to(site[0]) < site[1] + 5.0:
				mask[index] = Survey.Block.Canopy.Cover.BLOCKED


func _grade(elevation: Image) -> void:
	Peaks.restore(elevation)
	Airports.grade_approaches(elevation)
	_clear_decks(elevation)
	# The 35 m DEM averages over precipitous rock faces and places the
	# statue and summit station well below their actual ridgelines.
	_summit(elevation, Reserves.SITES[0], 710.0, 36.0, 100.0)
	_summit(elevation, Reserves.SITES[1], 390.0, 24.0, 80.0)
	# Rooflines spill into the model along the beachfront avenues too.
	for walk: Dictionary in WALKS.data:
		var flat: Array = walk.points
		for i in range(18, flat.size(), 18):
			var a := Rio.project(flat[i - 18], flat[i - 17])
			_level(elevation, a, Rio.project(flat[i], flat[i + 1]), 4.0, 45.0)
	# The model also contains the roofs of the stadiums and the cathedral.
	for pad: Array in [
			[-43.23015, -22.91218, -43.23015, -22.91218, 9.0, 185.0], # Maracanã
			[-43.19760, -22.90850, -43.19590, -22.91420, 6.0, 85.0], # Sambadrome
			[-43.18069, -22.91080, -43.18069, -22.91080, 12.0, 75.0], # Cathedral
			[-43.17960, -22.91175, -43.18016, -22.91385, 7.0, 40.0], # Arcos da Lapa
			[-43.12587, -22.90793, -43.12587, -22.90793, 14.0, 34.0], # MAC
			[-43.19415, -22.89311, -43.19415, -22.89311, 4.0, 70.0], # Rio Star
			[-43.29245, -22.89330, -43.29245, -22.89330, 28.0, 185.0]]: # Nilton Santos
		_level(elevation, Rio.project(pad[0], pad[1]), Rio.project(pad[2], pad[3]), pad[4], pad[5])


func _store(data: Dictionary, elevation: Image) -> int:
	var blocks := Resource.new()
	blocks.set_meta("cells", data)
	blocks.set_meta("terrain", elevation.get_data())
	blocks.set_meta("peaks", Peaks.insets(elevation, data))
	return ResourceSaver.save(blocks, output + "blocks.res", ResourceSaver.FLAG_COMPRESS)


func _summit(image: Image, site: Array, height: float, top: float, radius: float) -> void:
	var pitch := Rio.WIDTH / 256
	var center := (Rio.project(site[0], site[1]) - Rio.BOUNDS.position) / pitch - Vector2.ONE * 0.5
	var steps := ceili(radius / pitch)
	for j in range(-steps, steps + 1):
		for i in range(-steps, steps + 1):
			var p := Vector2i(center.round()) + Vector2i(i, j)
			var d := center.distance_to(Vector2(p)) * pitch
			var c := image.get_pixelv(p)
			var h := c.r8 * 256 + c.g8
			if h > 256 and d < radius:
				var code := roundi(lerpf((height + 16) * 16, h, smoothstep(top, radius, d)))
				image.set_pixelv(p, Color8(code >> 8, code & 255, c.b8, c.a8))


func _level(image: Image, a: Vector2, b: Vector2, level: float, radius: float) -> void:
	var pitch := Rio.WIDTH / 256.0
	var extent := radius + 70.0
	var box := Rect2(a - Rio.BOUNDS.position, Vector2.ZERO).expand(b - Rio.BOUNDS.position).grow(extent)
	for y in range(floori(box.position.y / pitch), ceili(box.end.y / pitch)):
		for x in range(floori(box.position.x / pitch), ceili(box.end.x / pitch)):
			var c := image.get_pixel(x, y)
			var h := c.r8 * 256 + c.g8
			if h <= 256:
				continue
			var point := Rio.BOUNDS.position + (Vector2(x, y) + Vector2.ONE * 0.5) * pitch
			var near := Geometry2D.get_closest_point_to_segment(point, a, b) if a != b else a
			var code := roundi(lerpf((level + 16) * 16, h, smoothstep(radius, extent, point.distance_to(near))))
			image.set_pixel(x, y, Color8(code >> 8, code & 255, c.b8, c.a8))


func _clear_decks(image: Image) -> void:
	# Grade against the same exported curves used by traffic. Include the
	# neighbouring DEM samples that interpolate across the outermost lanes.
	var kit := Landmarks.Kit.instantiate()
	var west: Array = Reserves.BRIDGES[0]
	var pitch := Rio.WIDTH / 256.0
	for art: MeshInstance3D in kit.get_children():
		if not art.get_meta("extras", {}).has("path"):
			continue
		art.position = Rio.world(west[0], west[1], 0)
		var deck := Landmarks.Deck.new(art)
		for along in range(0, ceili(deck.length) + 8, 8):
			var center := deck.path.sample_baked(along)
			var grid := (Vector2(center.x, center.z) - Rio.BOUNDS.position) / pitch - Vector2.ONE * 0.5
			for y in range(-3, 4):
				for x in range(-3, 4):
					var p := Vector2i(grid.round()) + Vector2i(x, y)
					var shoulder := maxf(0, grid.distance_to(Vector2(p)) * pitch - deck.half - pitch)
					var ceiling := center.y - 0.6 + 0.006 * shoulder * shoulder
					var c := image.get_pixelv(p)
					var code := roundi((ceiling + 16) * 16)
					if code < c.r8 * 256 + c.g8:
						image.set_pixelv(p, Color8(code >> 8, code & 255, c.b8, c.a8))
	kit.free()
