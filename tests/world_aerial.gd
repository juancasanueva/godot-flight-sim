extends SceneTree

const Aerial := preload("res://scenery/world/aerial.gd")
const BASE := Vector2i(-1, -1)
const WIDTH := 7800.0

var failed := false


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	var source := Image.create_empty(256, 256, false, Image.FORMAT_RGB8)
	source.fill(Color.WHITE)
	check(Aerial.decode(source.save_jpg_to_buffer()) == null, "Blank tile keeps relief shading")
	source.fill_rect(Rect2i(0, 0, 128, 128), Color.RED)
	source.fill_rect(Rect2i(128, 0, 128, 128), Color.GREEN)
	source.fill_rect(Rect2i(0, 128, 128, 128), Color.BLUE)
	var jpeg := source.save_jpg_to_buffer()
	check(Aerial.decode(jpeg.slice(0, 32)) == null, "Reject truncated image")
	check(Aerial.decode(source.save_png_to_buffer()) == null, "Only JPEG tiles are supported")
	source.resize(512, 256)
	check(Aerial.decode(source.save_jpg_to_buffer()) == null, "Reject wrong JPEG dimensions")

	var photo := Aerial.decode(jpeg)
	if not photo:
		push_error("Expected a valid aerial tile")
		quit(1)
		return
	check(photo.has_mipmaps() and photo.get_pixel(10, 10).r > 0.9
		and photo.get_pixel(200, 10).g > 0.9 and photo.get_pixel(10, 200).b > 0.9,
		"Mipmapped imagery retains NW origin, east along X and south along Y")

	var first := Aerial.new(WIDTH)
	var second := Aerial.new(WIDTH)
	var mat := first.material
	check(mat != second.material and mat.shader == second.material.shader
		and mat.get_shader_parameter("micro") == second.material.get_shader_parameter("micro"),
		"Per-tile state shares the shader and procedural texture")
	check(mat.get_shader_parameter("tile_width") == WIDTH and mat.get_shader_parameter("micro")
		and not mat.get_shader_parameter("has_base") and not mat.get_shader_parameter("detail_mask"),
		"Start with relief shading on the DEM grid")
	first.apply(photo, Vector2i(2, 1))
	var detail: Texture2DArray = mat.get_shader_parameter("detail")
	check(detail and detail.has_mipmaps() and detail.get_layers() == 16
		and mat.get_shader_parameter("detail_mask") == 1 << 6 and not mat.get_shader_parameter("has_base"),
		"Detail can arrive before base, with only the requested row-major cell visible")
	first.apply(photo, BASE)
	first.apply(photo, Vector2i(3, 3))
	check(mat.get_shader_parameter("has_base") and mat.get_shader_parameter("base_photo")
		and mat.get_shader_parameter("detail") == detail
		and mat.get_shader_parameter("detail_mask") == (1 << 6 | 1 << 15),
		"Base arrival and updates preserve resident layers")
	first.clear_detail()
	check(not mat.get_shader_parameter("detail") and not mat.get_shader_parameter("detail_mask")
		and mat.get_shader_parameter("has_base") and mat.get_shader_parameter("base_photo"),
		"Retiring detail releases the array but retains coarse imagery")
	check(not second.material.get_shader_parameter("has_base")
		and not second.material.get_shader_parameter("detail"), "A neighbor stays on relief")
	second.apply(photo, BASE)
	second.apply(photo, Vector2i.ZERO)
	check(second.material.get_shader_parameter("has_base")
		and second.material.get_shader_parameter("detail_mask") == 1,
		"Detail can also refine the NW corner after the base")
	quit(1 if failed else 0)
