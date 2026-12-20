extends SceneTree

const Trees := preload("res://scenery/region/trees.gd")
const Exposure := preload("res://flight/director/exposure.gd")
var failed := false


func _initialize() -> void:
	call_deferred("test")


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func test() -> void:
	var game = load("res://flight.tscn").instantiate()
	root.add_child(game)
	var life = game.life
	var sites = life.get("wildfires")
	if not sites or sites.size() < 2:
		push_error("Missing forest fires and smoke columns")
		quit(1)
		return

	var sky = game.weather
	sky.set_hour(12)
	sky.set_weather(0)
	life.update(0)
	var canopy := Trees.MAP.get_image()
	for site in sites:
		var p: Vector3 = site.global_position
		var cell := Vector2i(((Vector2(p.x, p.z) + Trees.ORIGIN) * Trees.SAMPLES / Trees.STEP).floor())
		var grove := canopy.get_region(Rect2i(cell - Vector2i(12, 12), Vector2i(24, 24)))
		check(grove.get_data().count(0) < 330 and p.y > 70, "Site in dense hillside canopy")
		check(is_equal_approx(p.y, game.bay.height_at(p.x, p.z)), "Fire rooted on the slope")
		check(not site.glow.visible, "No extra lighting by day")
		life.set_quality(0)
		for batch in [site.flames, site.smoke]:
			for i in batch.multimesh.instance_count:
				var seed_position: Vector3 = batch.global_transform * batch.multimesh.get_instance_transform(i).origin
				check(absf(seed_position.y - game.bay.height_at(seed_position.x, seed_position.z)) < .1,
					"Every flame and smoke seed follows terrain")
			var budget: int = batch.multimesh.visible_instance_count
			check(batch.is_visible_in_tree() and budget > 0, "Both layers visible on Performance")
			life.set_quality(2)
			check(batch.multimesh.visible_instance_count > budget, "Ultra adds detail")
			life.set_quality(0)
		check(site.smoke.custom_aabb.size.y > 700, "Cull bounds include elevated smoke")

	life.set_quality(1)
	sky.set_hour(23)
	life.update(2)
	var frame := Exposure.new(game)
	var fire = sites[0]
	var jet: Vector3 = life.flights.get_child(0).position
	var energy: float = fire.glow.light_energy
	check(fire.glow.visible and energy > 0, "Flickering light after dark")
	game.cinema.photo = true
	life.update(1)
	check(fire.material.get_shader_parameter("elapsed") == frame.wildlife
		and fire.glow.light_energy == energy, "Frozen photo")
	game.cinema.photo = false
	sky.set_weather(2)
	sky._process(0.25)
	life.update(1)
	for site in sites:
		var wet: float = sky.precipitation_at(site.global_position)
		check(is_equal_approx(site.material.get_shader_parameter("rain"), wet),
			"Local rain controls each fire")
	check(fire.material.get_shader_parameter("elapsed") != frame.wildlife
		and life.flights.get_child(0).position != jet, "Fire and traffic advance")
	frame.apply(game)
	check(fire.material.get_shader_parameter("elapsed") == frame.wildlife
		and fire.material.get_shader_parameter("rain") == 0.0
		and fire.glow.light_energy == energy
		and life.flights.get_child(0).position == jet, "Seeking restores weather, smoke and traffic")
	print("Wildfires: ", "FAILED" if failed else "OK")
	quit(1 if failed else 0)
