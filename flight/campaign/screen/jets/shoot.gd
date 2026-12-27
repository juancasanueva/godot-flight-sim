extends SceneTree
## Takes the pictures of the aircraft beside this script from the game's own models:
##     godot --path . -s flight/campaign/screen/jets/shoot.gd -- FOLDER [aircraft ...]
## Needs a display. Everything stands in the same light and is cut out of the background.
const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Trim := preload("res://flight/airframe/trim.gd")
const Lamp := preload("res://flight/airframe/light.gdshader")
const SIZE := Vector2i(1280, 640)
const SHOWN := Vector2i(440, 220)
const FROM := Vector3(-.92, .42, -1.0)

var stage := SubViewport.new()
var camera := Camera3D.new()


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	stage.size = SIZE
	stage.own_world_3d = true
	stage.transparent_bg = true
	stage.msaa_3d = Viewport.MSAA_8X
	stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(stage)
	_light()
	camera.fov = 16
	stage.add_child(camera)
	for type in (args.slice(1) if args.size() > 1 else Array(Aircraft.available())):
		await _shoot(type, "%s/%s.webp" % [args[0], type.to_lower()])
	quit()


func _light() -> void:
	var air := Environment.new()
	var look := ProceduralSkyMaterial.new()
	look.sky_top_color = Color("9fb6c8")
	look.sky_horizon_color = Color("dfe8ee")
	look.ground_bottom_color = Color("1b2730")
	look.ground_horizon_color = Color("7d8f9b")
	var sky := Sky.new()
	sky.sky_material = look
	air.sky = sky
	air.background_mode = Environment.BG_COLOR
	air.background_color = Color.BLACK
	air.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	air.ambient_light_energy = .5
	air.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	air.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	air.ssao_enabled = true
	var world := WorldEnvironment.new()
	world.environment = air
	stage.add_child(world)
	for row in [[Vector3(-1.4, -1.5, .9), "fff3e2", 1.25, true], [Vector3(1.2, -.35, -.9), "8fc4ec", .8, false]]:
		var lamp := DirectionalLight3D.new()
		lamp.light_color = Color(row[1])
		lamp.light_energy = row[2]
		lamp.shadow_enabled = row[3]
		lamp.directional_shadow_max_distance = 200
		stage.add_child(lamp)
		lamp.look_at_from_position(Vector3.ZERO, Vector3(-row[0].x, row[0].y, row[0].z))


func _shoot(type: String, path: String) -> void:
	var jet := Aircraft.create(type)
	stage.add_child(jet)
	var exterior := Node3D.new()
	exterior.name = "Exterior"
	jet.add_child(exterior)
	var trim := Trim.new()
	trim.name = "Trim"
	exterior.add_child(trim)
	trim.pose(0, 0, 220, .7)
	trim.update(0, false, 0, false)
	for part in trim.find_children("*", "MeshInstance3D", true, false):
		var paint := part.material_override as ShaderMaterial
		if paint and paint.shader == Lamp: # No lamps by day.
			part.hide()
	var box := AABB()
	for part in jet.find_children("*", "MeshInstance3D", true, false):
		if part.is_visible_in_tree() and part.get_aabb().size.length() < 60:
			var here: AABB = part.global_transform * part.get_aabb()
			box = here if box.size == Vector3.ZERO else box.merge(here)
	var far := 40.0
	for pass_ in 3: # Closer until it fills the frame.
		camera.look_at_from_position(box.get_center() + FROM.normalized() * far, box.get_center())
		var reach := Vector2.ZERO
		for i in 8:
			var p := (camera.unproject_position(box.get_endpoint(i)) / Vector2(SIZE) - Vector2(.5, .5)).abs() * 2
			reach = reach.max(p)
		far *= maxf(reach.x, reach.y) / .98
	for i in 12:
		await process_frame
	await RenderingServer.frame_post_draw
	var film := stage.get_texture().get_image()
	film.convert(Image.FORMAT_RGBA8)
	var used := film.get_used_rect()
	var scale := minf(float(SHOWN.x) / used.size.x, float(SHOWN.y) / used.size.y)
	film = film.get_region(used)
	film.resize(roundi(used.size.x * scale), roundi(used.size.y * scale), Image.INTERPOLATE_LANCZOS)
	var out := Image.create(SHOWN.x, SHOWN.y, false, Image.FORMAT_RGBA8)
	out.blit_rect(film, Rect2i(Vector2i.ZERO, film.get_size()), (SHOWN - film.get_size()) / 2)
	print(type, " ", out.save_webp(path, true, .9), " ", used.size, " far ", far)
	jet.free()
