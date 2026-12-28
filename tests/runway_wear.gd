extends SceneTree
## Render the actual airport materials without traffic, shadows or temporal blending.

const Field := preload("res://scenery/airport/field.gd")
const NYC := preload("res://scenery/nyc/airports/sites.gd")
const Paris := preload("res://scenery/paris/airports/sites.gd")
const Rio := preload("res://scenery/rio/airports/sites.gd")
const Cape := preload("res://scenery/cape/airports/sites.gd")
var failed := false


func _initialize() -> void:
	if DisplayServer.get_name() == "headless":
		print("Runway wear pixel checks require a display")
		quit()
		return
	_test.call_deferred()


func _test() -> void:
	var view := SubViewport.new()
	view.size = Vector2i(320, 320)
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var sun := DirectionalLight3D.new()
	sun.rotation.x = -PI / 2
	view.add_child(sun)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 20
	camera.rotation.x = -PI / 2
	var strip := MeshInstance3D.new()
	view.add_child(strip)
	strip.add_child(camera)
	var count := 0
	# Of Cape Town only the added fields: the south end of Ysterplaat has always had less rubber than asked here.
	for sites in [[], NYC.fields(), Paris.fields(), Rio.fields(), Cape.fields().slice(Cape.SURVEYED)]:
		var field := Field.new()
		if not sites.is_empty():
			field.use_airports(sites)
		field.visible = false
		view.add_child(field)
		field.setup(null)
		field.set_process(false)
		for patch: MeshInstance3D in field.find_children("*", "MeshInstance3D", true, false):
			if not patch.mesh is PlaneMesh or patch.mesh.material not in field.pavement:
				continue
			if patch.mesh.material.get_shader_parameter("taxi"):
				continue
			count += 1
			strip.mesh = patch.mesh
			strip.transform = patch.global_transform
			var length_m: float = strip.mesh.size.y
			var touchdown := length_m * 0.5 - minf(325, length_m * 0.19)
			for end in [-1, 1]:
				camera.position = Vector3(0, 30, end * touchdown)
				await RenderingServer.frame_post_draw
				var frame := view.get_texture().get_image()
				_check_treads(frame, strip.mesh.size.x, count, end)
		field.free()
	if count != 43:
		push_error("Expected 43 runways, found %d" % count)
		failed = true
	view.free()
	print("Runway wear: ", count, " runways, ", "FAILED" if failed else "OK")
	quit(int(failed))


func _check_treads(frame: Image, width: float, runway: int, end: int) -> void:
	# Compare the centre of each tire-width sample to both shoulders.
	# Broad gradients and slab joints alone should not pass this check.
	var total := 0.0
	var dark := 0
	var samples := 0
	for side in [-1, 1]:
		for offset in range(20, int(minf(6.5, width * 0.11) * 16)):
			var x: int = 160 + side * offset
			for y in range(10, 310, 10):
				var left := frame.get_pixel(x - 5, y).get_luminance()
				var right := frame.get_pixel(x + 5, y).get_luminance()
				var centre := frame.get_pixel(x, y).get_luminance()
				total += absf(centre - (left + right) * 0.5)
				if centre < 0.30:
					dark += 1
				samples += 1
	if total / samples < 0.015:
		push_error("Missing tire streaks on runway %d end %d" % [runway, end])
		failed = true
	# In this fixed daylight setup, require substantial dark rubber between
	# the centreline and aiming blocks, not just a few isolated high-contrast lines.
	if float(dark) / samples < 0.18:
		push_error("Sparse tire coverage on runway %d end %d" % [runway, end])
		failed = true
