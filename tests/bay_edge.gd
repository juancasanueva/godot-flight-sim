extends SceneTree
## The bundled south mesh has one vertex per relief pixel, not every other pixel.

const Bay := preload("res://scenery/bay.gd")
const WIDTH := 256 * Bay.PIXEL
const ORIGIN := Vector2.ONE * (Bay.PIXEL * .5) - Bay.ORIGIN

func _initialize() -> void:
	var bay := Bay.new()
	bay.set_world_mode(1)
	var s := bay.stream
	var key := Vector3i(655,1587,12)
	var image := Image.create_empty(256,256,false,Image.FORMAT_RGB8)
	image.fill(Color8(128,205,0))
	var tile := s.Terrain.new()
	if not tile.build(image.save_png_to_buffer(), WIDTH, s._edges(key)):
		quit(2)
		return
	s._terrain[key] = tile
	var p := ORIGIN + Vector2(611,1792) * Bay.PIXEL
	var inside := bay.height_at(p.x, p.y - .1)
	var outside := bay.height_at(p.x, p.y + .1)
	bay.free()
	print("South seam: ", inside, " vs ", outside)
	quit(int(absf(inside - outside) > .5))
