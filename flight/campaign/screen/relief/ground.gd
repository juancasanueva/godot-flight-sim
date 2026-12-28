extends SceneTree
## Hands the water and the streets of a city that comes district by district to bake.py,
## since the heights alone show rivers and marshes as land.
##     godot --headless --path . -s flight/campaign/screen/relief/ground.gd -- york|cape TILES
## Writes TILES/<city>_water.png, bright afloat, and TILES/<city>_streets.bin: five floats for
## each piece of street, its ends in metres and half its width.
const CITIES := {"york": ["res://scenery/nyc/geo.gd", "res://scenery/nyc/terrain/", ["blocks.res", "south.res"]],
	"cape": ["res://scenery/cape/geo.gd", "res://scenery/cape/terrain/", ["blocks.res"]]}
const River := preload("res://scenery/paris/terrain/river.gd")


func _initialize() -> void:
	var asked := OS.get_cmdline_user_args()
	var geo: GDScript = load(CITIES[asked[0]][0])
	var pack: String = CITIES[asked[0]][1]
	var out := asked[1].path_join(asked[0])
	var water := _sea(load(pack + "blocks.res").get_meta("terrain"), geo.TILES.size * 256)
	if ResourceLoader.exists(pack + "shore.res"):
		water = River.new(load(pack + "shore.res").get_meta("fields"), geo).texture().get_image()
	water.save_png(out + "_water.png")
	var pieces := PackedFloat32Array()
	for part: String in CITIES[asked[0]][2]:
		var cells: Dictionary = load(pack + part).get_meta("cells")
		for key: Vector2i in cells:
			var corner: Vector2 = geo.BOUNDS.position + Vector2(key) * geo.WIDTH / 4.0
			var roads: PackedVector2Array = cells[key][1]
			var i := 0
			while i < roads.size():
				var end := i + int(roads[i].x)
				if roads[i].y > 2.0: # No bridges and no yards.
					for j in range(i + 2, end + 1):
						var a := corner + roads[j - 1]
						var b := corner + roads[j]
						pieces.append_array([a.x, a.y, b.x, b.y, roads[i].y])
				i = end + 1
	FileAccess.open(out + "_streets.bin", FileAccess.WRITE).store_buffer(pieces.to_byte_array())
	print("%d pieces of street" % (pieces.size() / 5))
	quit()


# Without a shoreline of its own the sea is where the ground lies below 0. See Heights.
func _sea(terrain: PackedByteArray, size: Vector2i) -> Image:
	var out := PackedByteArray()
	out.resize(size.x * size.y)
	for i in out.size():
		out[i] = 255 if terrain[i * 4] * 256 + terrain[i * 4 + 1] < 16 * 16 else 0
	return Image.create_from_data(size.x, size.y, false, Image.FORMAT_L8, out)
