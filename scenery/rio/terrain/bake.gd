extends "res://scenery/nyc/terrain/bake.gd"
## Preserve coastal relief and ocean masks. Bridges and landmarks use
## the same reserves as the models.

const Rio := preload("res://scenery/rio/geo.gd")
const Landmarks := preload("res://scenery/rio/landmarks/landmarks.gd")
const Airports := preload("res://scenery/rio/airports/sites.gd")
const Reserves := preload("res://scenery/rio/landmarks/reserves.gd")
const Peaks := preload("res://scenery/rio/terrain/peaks.gd")


func _init() -> void:
	geo = Rio
	fields = Airports.fields()
	output = "res://scenery/rio/terrain/"


func _prepare() -> void:
	zones.append_array(Airports.approach_zones())


func _survey() -> Survey:
	return Survey.new(Rio, Reserves.SITES, Reserves.BRIDGES)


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
