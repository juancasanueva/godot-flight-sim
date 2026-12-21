extends SceneTree
## GPU probe: compare road-only and road-plus-terrain pixels in a low oblique pass.
## Run with a real renderer, e.g. godot --resolution 640x360 -s tests/oblique_roads.gd.
const Stream := preload("res://scenery/world/stream.gd")
const Trees := preload("res://scenery/region/trees.gd")
var camera := Camera3D.new()
var failed := false
var stage := Node3D.new()


func _initialize() -> void:
	if DisplayServer.get_name() == "headless":
		print("Oblique road pixel comparison requires a display")
		camera.free()
		stage.free()
		quit()
		return
	run.call_deferred()


func run() -> void:
	root.use_taa = false
	root.add_child(camera)
	root.add_child(stage)
	camera.far = 60000.0
	camera.near = 0.25
	camera.fov = 46
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color.MAGENTA
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color.WHITE
	camera.environment = env
	await city("nyc", -73.9365, 40.8500)
	await city("paris", 2.3430, 48.8865)
	await city("rio", -43.1920, -22.9640)
	await outskirts()
	await bay_passes()
	quit(int(failed))


func frame(mask: int) -> Image:
	camera.cull_mask = mask
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	return root.get_texture().get_image()


func aim(target: Vector3) -> void:
	camera.position = target + Vector3(110, 340, 235)
	camera.look_at(target)


func compare(label: String) -> void:
	var road := await frame(1)
	var both := await frame(3)
	var ground := await frame(2)
	var pixels := 0
	var buried := 0
	for y in range(25, road.get_height() - 25):
		for x in range(25, road.get_width() - 25):
			var c := road.get_pixel(x, y)
			var g := ground.get_pixel(x, y)
			if c.g < 0.05 and c.r > 0.7 and c.b > 0.7:
				continue
			if g.g < 0.05 and g.r > 0.7 and g.b > 0.7:
				continue
			pixels += 1
			var b := both.get_pixel(x, y)
			if b == g and (absf(c.r - b.r) + absf(c.g - b.g) + absf(c.b - b.b)) > 0.025:
				buried += 1
	print("%s: obscured %d / %d" % [label, buried, pixels])
	if pixels < 200 or buried > 5:
		push_error("Missing or buried road pixels: " + label)
		failed = true


func terrain(scene: Node3D) -> void:
	scene.set_process(false)
	for node in scene.find_children("*", "GeometryInstance3D", true, false):
		node.layers = 2 if node is MeshInstance3D and node.mesh is PlaneMesh else 4


func add_mesh(arrays: Array, mat: Material, layer: int, pos := Vector3.ZERO) -> void:
	var node := MeshInstance3D.new()
	node.mesh = ArrayMesh.new()
	node.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	node.material_override = mat
	node.position = pos
	node.layers = layer
	stage.add_child(node)


func cleanup() -> void:
	for node in stage.get_children():
		node.free()


func city(id: String, lon: float, lat: float) -> void:
	var region = load("res://scenery/%s/terrain/city.gd" % id).new()
	stage.add_child(region)
	terrain(region)
	var geo = region._geo
	var p: Vector2 = geo.project(lon,lat)
	var cell := Vector2i(((p - geo.BOUNDS.position) / region._side).floor())
	var block := preload("res://scenery/nyc/terrain/block.gd").new(cell, geo)
	block.build_tile([PackedVector3Array(), region._survey[cell][1]], region._heights)
	add_mesh(block.arrays, region.facades, 1, Vector3(block.origin.x, 0, block.origin.y))
	aim(Vector3(p.x,region.height_at(p.x,p.y),p.y))
	await compare(id)
	cleanup()


func field(code: int, body: PackedByteArray) -> PackedByteArray:
	return PackedByteArray([code, body.size()]) + body


func outskirts() -> void:
	var elevation := Stream.Build.new()
	var image := Image.create_empty(256,256,false,Image.FORMAT_RGB8)
	for y in 256:
		for x in 256:
			image.set_pixel(x, y,Color8(128, int(60+14*sin(x*0.23)*cos(y*0.31)), 0))
	elevation.elevation(image.save_png_to_buffer(),7420.0,{})
	add_mesh(elevation.arrays, preload("res://scenery/world/aerial.gd").new(7420.0).material, 2)
	# Buffered primary road traversing a rolling z14 subtile.
	var geom := PackedByteArray([9, 3, 54, 10, 208, 1, 92])
	var line := PackedByteArray([18,2,0,0,24,2]) + field(34,geom)
	var body := field(10,"transportation".to_ascii_buffer()) + field(18,line)
	body += field(26,"class".to_ascii_buffer()) + field(34,field(10,"primary".to_ascii_buffer()))
	var streets := Stream.Build.new()
	streets.key = Vector3i(4801, 6149, 14)
	streets.streets(field(26,body+PackedByteArray([40,100,120,2])),1855.0,elevation.tile)
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://scenery/world/architecture.gdshader")
	add_mesh(streets.arrays, mat, 1, Vector3(1855,0,1855))
	aim(Vector3(2782,60,2782))
	await compare("outskirts")
	cleanup()


func bay_passes() -> void:
	var bay := preload("res://scenery/bay.gd").new()
	stage.add_child(bay)
	terrain(bay)
	var points := {
		"district": Vector2(5550,2470),
		"regional": Vector2(22775,779),
		"CityFreeway": Vector2(7524,3889),
		"AirportFreeway": Vector2(5554,20656)
	}
	for label in points:
		var p: Vector2 = points[label]
		aim(Vector3(p.x,bay.height_at(p.x,p.y),p.y))
		bay._tiles.update(camera.position)
		var roads := []
		if label == "district":
			for node in bay.get_children():
				if node.get_meta("district","") in ["Street","StreetFar"]:
					roads.append(node)
		elif label == "regional":
			var index := Vector2i(((p+Trees.ORIGIN)/Trees.STEP).floor())
			var regional = bay._region._roads
			var data = regional.build(index, bay.height_at)
			if data:
				regional.mount(bay,data)
				roads.append(bay.get_node("Roads"))
				if bay.has_node("Traffic"):
					bay.get_node("Traffic").visible = false
		else:
			roads.append(bay.get_node(label))
		for node in roads:
			node.layers = 1
		await compare(label)
		for node in roads:
			node.layers = 4
	cleanup()
