extends SceneTree
## Exercise both Bay materials, including the actual photo lookup on Forward+.

const Bay := preload("res://scenery/bay.gd")
const Pages := preload("res://scenery/terrain/pages.gd")

var failed := false
var bay := Bay.new()
var pages := bay._pages


func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failed = true


func _initialize() -> void:
	call_deferred("_probe")


func _probe() -> void:
	pages.setup(bay, bay.peninsula)
	var seen := {}
	for center in pages._centers:
		var tile: Vector2 = (center + bay.ORIGIN) / Pages.SIZE
		var cell := Vector2i(floori(tile.x), roundi(tile.y * 2.0) - 1)
		check(not seen.has(cell) and Rect2i(0, 0, 20, 56).has_point(cell), "Unique in-bounds grid")
		seen[cell] = true
	var point := Vector2(57, 17) * (Pages.SIZE / 4) - Bay.ORIGIN
	var camera := Vector3(point.x, 100, point.y)
	for quality in 3:
		for i in 9:
			pages.update(camera, quality)
		check(_count() == 2 << quality, "Default page budget")
		check(not bay.ground.get_shader_parameter("far_pages"), "No extra storage on Normal")
		for scale: float in [1.5, 2.0, 3.0]:
			var capacity := ceili((2 << quality) * scale * scale)
			var before := _count()
			pages.update(camera, quality, scale)
			check(_count() == mini(before, 8) + 1, "Keep near pages and admit one new page")
			for i in capacity:
				pages.update(camera, quality, scale)
				await process_frame
			var layers: TextureLayered = bay.ground.get_shader_parameter("far_pages")
			check(_count() == capacity, "Scaled photo capacity")
			check_grid()
			if capacity > 8:
				check(layers and layers.get_layers() >= capacity - 8
					and layers.get_width() == 1024 and layers.has_mipmaps(), "Far photo storage")
			else:
				check(not layers, "No extra storage within the direct sampler budget")
			check(bay.peninsula.get_shader_parameter("far_pages") == layers
				and bay.peninsula.get_shader_parameter("page_reach") == [2000, 3500, 4800][quality] * scale,
				"Both terrain materials use the same range and storage")
	check(pages._resident.back().distance_to(point) > 9000, "Further photos are retained")

	if DisplayServer.get_name() != "headless":
		await _render_photo(pages._resident.back())
	# Peninsula pages start halfway down the usual page row.
	var south := Vector2(28, 64) * (Pages.SIZE / 4) - Bay.ORIGIN
	camera = Vector3(south.x, 100, south.y)
	for i in 72:
		pages.update(camera, 2, 3.0)
		await process_frame
	check_grid()
	if DisplayServer.get_name() != "headless":
		await _render_photo(Vector2(18, 60) * (Pages.SIZE / 4) - Bay.ORIGIN)

	var storage: WeakRef = weakref(bay.ground.get_shader_parameter("far_pages"))
	pages.update(camera, 1, 1.0)
	await process_frame
	check(_count() <= 4 and not bay.ground.get_shader_parameter("far_pages")
		and not bay.peninsula.get_shader_parameter("far_pages")
		and not storage.get_ref() and bay.ground.get_shader_parameter("page_reach") == 3500,
		"Switching down at rest restores Normal")
	pages.update(Vector3(0, 20000, 0), 2, 3.0)
	check(_count() == 0, "Mosaic fallback at altitude")
	# Tear the scene down while an overflow upload may still be queued.
	for i in 9:
		pages.update(camera, 2, 3.0)
	bay.free()
	pages = null
	await process_frame
	await process_frame
	print("Page distance: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)


func _count() -> int:
	return pages._resident.size() - pages._resident.count(Pages.EMPTY)


func check_grid() -> void:
	check(pages._pending.is_empty(), "No lingering loads")
	var count := 0
	for i in range(8, pages._resident.size()):
		var center = pages._resident[i]
		if center == Pages.EMPTY:
			continue
		count += 1
		var grid: Vector2 = (center + bay.ORIGIN) / Pages.SIZE
		var half_row := roundi(grid.y * 2.0) - 1
		var index := (half_row >> 1) * 20 + floori(grid.x)
		check(pages._grid[index][half_row & 1] == i - 7, "Layer survives relocation")
	var marked := 0
	for pair in pages._grid:
		marked += int(pair.x != 0) + int(pair.y != 0)
	check(count == marked, "No stale grid entries")


func _render_photo(center: Vector2) -> void:
	# Compare the actual sampled colour to the imported image, not just
	# the presence of a layer. A wrong cell, stale layer or bad UV must fail.
	var screen := SubViewport.new()
	screen.size = Vector2i(16, 16)
	screen.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(screen)
	var probe := ColorRect.new()
	probe.size = screen.size
	probe.material = bay.ground
	var shader := Shader.new()
	shader.code = """
shader_type canvas_item;
#include "res://scenery/terrain/pages.gdshaderinc"
uniform vec2 probe_center;
uniform sampler2D reference : source_color;
void fragment() {
	vec2 p = probe_center + UV * 0.001;
	vec3 photo = cached_photo(vec3(1.0, 0.0, 1.0), p);
	vec3 expected = texture(reference, vec2(0.5)).rgb;
	COLOR = vec4(photo.r, expected.r, distance(photo, expected), 1.0);
}
"""
	bay.ground.shader = shader
	bay.ground.set_shader_parameter("probe_center", center)
	bay.ground.set_shader_parameter("reference", load(pages._centers[center]))
	bay.ground.set_shader_parameter("page_camera", Vector3(center.x, 0, center.y))
	screen.add_child(probe)
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var image := screen.get_texture().get_image()
	var pixel := image.get_pixel(image.get_width() / 2, image.get_height() / 2)
	check(pixel.g > 0.1 and pixel.b < 0.03,
		"Shader samples the expected far page at %s, got %s (red, reference red, error)" % [center, pixel])
	screen.free()
