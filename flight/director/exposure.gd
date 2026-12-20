extends RefCounted
## One physics sample. Store the clocks behind the scenery rather than
## copying hundreds of transforms. Nothing here owns a live scene node.

var gun_time: float
var day: int
var gust: Vector3
var thunder: float
var hour: float
var fog: bool
var condition: int
var drift: float
var lightning: Vector3
var age: float
var next_strike: float
var traffic: float
var vessels: float
var commute: float
var airport: float
var deck_pose: Vector4
var hook: Vector3
var launch: float
var wildlife: float
var airflow: float
var trim_clock: float
var pilot_clock: float
var posture: Vector2
var pedals: float
var extension: float
var compression: float
var tires := PackedVector2Array()
var wake_time: float
var wind_offset: Vector3
var wake: Array[Dictionary]
var travel: float
var escorts: Array[Transform3D] = []

func _init(game: Node) -> void:
	var sky = game.weather
	gun_time = game.cannon.rounds.elapsed
	day = sky.day_of_year
	gust = game.presentation.wind
	thunder = sky.bolt.delay
	hour = sky.hour
	condition = sky.condition
	drift = sky.drift
	age = sky.age
	next_strike = sky.until_strike
	lightning = sky.bolt.global_position
	fog = sky.env.volumetric_fog_enabled
	traffic = game.coast.elapsed
	vessels = game.harbor.elapsed
	commute = game.harbor.road_time
	airport = game.airport.schedule
	deck_pose = game.carrier.sample
	hook = game.carrier.hook
	launch = game.carrier.fired
	wildlife = game.life.elapsed
	travel = game.presentation.travel
	for jet in game.formation.wingmen.jets:
		escorts.append(jet.transform)
	var fx = game.effects
	airflow = fx.airflow_time
	trim_clock = fx.trim.clock
	pilot_clock = fx.trim.elapsed
	posture = Vector2(fx.trim.pilot.rotation.z,fx.trim.helmet.rotation.y)
	pedals = fx.trim.pedals
	extension = fx.trim.extension
	compression = fx.trim.squat
	for leg in fx.trim.gear.get_children():
		tires.append(Vector2(leg.velocity,leg.wheel.rotation.x))
	wake_time = fx.vapor.elapsed
	wind_offset = fx.vapor.advection
	# Emissions are immutable dictionaries. Only the list needs copying.
	wake = fx.vapor.history.duplicate()

func apply(game: Node, resume := false) -> void:
	var sky = game.weather
	# Calculate the recorded sun without replacing the calendar preference
	# that Settings reads (and may change) while the reel is open.
	var preference: int = sky.day_of_year
	if not resume:
		sky.day_of_year = day
	sky.seek_weather(drift,hour,condition,fog,age,lightning)
	sky.day_of_year = preference
	if resume:
		sky.bolt.delay = thunder
		game.presentation.wind = gust
	sky.until_strike = next_strike
	game.sync_lights()
	game.life.elapsed = wildlife
	game.life.update(0)
	# Life may reset the timetable when crossing an hour manually.
	if game.get("regional_city"):
		game.landmarks.seek(wildlife)
	else:
		game.carrier.seek(deck_pose, hook, launch)
	game.airport.schedule = airport
	game.airport._process(0)
	game.coast.elapsed = traffic
	game.coast._process(0)
	game.harbor.seek(vessels,commute)
	game.presentation.travel = travel
	if not escorts.is_empty() or not game.formation.wingmen.jets.is_empty():
		game.formation.restore(game, escorts if resume else game.cinema.escort_poses, resume)
	var fx = game.effects
	fx.airflow_time = airflow
	fx.trim.clock = trim_clock
	fx.trim.elapsed = pilot_clock
	fx.trim.pilot.rotation.z = posture.x
	fx.trim.helmet.rotation.y = posture.y
	fx.trim.pedals = pedals
	fx.trim.extension = extension
	if fx.trim.squat != compression:
		fx.trim.squat = compression
		for part in fx.trim.rest_height:
			part.position.y = fx.trim.rest_height[part] - compression
	for leg in fx.trim.gear.get_children():
		var wheel := tires[leg.get_index()]
		leg.velocity = wheel.x
		leg.wheel.rotation.x = wheel.y
	fx.vapor.elapsed = wake_time
	fx.vapor.advection = wind_offset
	fx.vapor.history.assign(wake)
	fx.vapor.redraw(game.camera,sky.night_amount > 0.5)
