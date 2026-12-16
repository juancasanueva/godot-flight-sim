extends SceneTree

func _initialize() -> void:
	call_deferred("inspect")

func inspect() -> void:
	var weather = preload("res://sky/weather.gd").new()
	root.add_child(weather)
	var camera := Camera3D.new()
	camera.far = 60000
	camera.fov = 54
	root.add_child(camera)
	camera.position = Vector3(-1100, 60, -200)
	camera.look_at(Vector3.ZERO)
	for i in 12:
		await process_frame
	if DisplayServer.get_name() != "headless":
		var path := OS.get_environment("BAY_CAPTURE")
		if not path.is_empty():
			root.get_texture().get_image().save_png(path)
	quit()
