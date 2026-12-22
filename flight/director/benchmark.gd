extends Control
const Title := preload("res://flight/title.gd")
## A render path, not a second flight simulation. Each frame has a known
## position. Only the stopwatch uses wall time, even under --fixed-fps.
const ROUTES := [4,1,3,9]
const LABELS := ["Golden Gate", "Downtown", "Cloud deck", "SFO in rain"]
const HOURS := [7.0,12.0,16.0,17.65]
const COUNT := 180
const WARMUP := 45
const GOLD := Color("ffbf52")
const WHITE := Color("eef7ff")
const INK := Color("081622")
const Exposure := preload("res://flight/director/exposure.gd")
var saved: Exposure
var route: int
var previous_view: int
var cockpit: bool
var profile: bool
var hud: bool
var lapse: bool
var preset: int
var automated: bool
var previous_scale: float
var previous_day: int
var previous_samples: int
var labels := LABELS
var status: String
var simulations: Array[Node] = []
var chunk := 0
var frame := -WARMUP
var previous := 0
var samples := PackedFloat64Array()
var results: Array[Vector2] = []
var origin: Vector3
var forward: Vector3
var finished := false

func begin(game: Node, batch := false) -> void:
	if game.get("rio"):
		labels = ["Rio–Niterói Bridge", "Sugarloaf", "Cloud deck", "Galeão in rain"]
	elif game.get("cape"):
		labels = ["Foreshore", "Table Mountain", "Cloud deck", "CPT in rain"]
	elif game.get("paris"):
		labels = ["Pont Alexandre III", "Arc de Triomphe", "Cloud deck", "CDG in rain"]
	elif game.get("nyc"):
		labels = ["Brooklyn Bridge", "Midtown", "Cloud deck", "JFK in rain"]
	automated = batch
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	game.add_child(self)
	z_index = 50
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	saved = Exposure.new(game)
	route = game.route
	hud = game.show_hud
	previous_view = game.view
	cockpit = game.instruments
	profile = game.profile_view
	lapse = game.weather.cycling
	preset = game.sun_preset
	previous_day = game.weather.day_of_year
	previous_samples = game.presentation.cloud_samples
	game.presentation.set_cloud_samples(game.presentation.CLOUD_LIMITS[game.presentation.quality])
	previous_scale = get_viewport().scaling_3d_scale
	game.monitor.pause_for_benchmark(game.settings.ceiling)
	game.show_hud = false
	game.weather.cycling = false
	game.weather.set_day(264)
	simulations = [game.weather,game.harbor,game.coast,game.airport]
	for node in simulations:
		node.set_process(false)
	_stage(game)

func _dimensions(game: Node) -> void:
	# The window texture may still have the bootstrap size in _ready.
	var pixels := get_viewport().get_texture().get_size()
	status = "%s     /     %d × %d     /     %d%% scale" % [
		game.settings.QUALITY[game.presentation.quality], pixels.x,pixels.y,roundi(game.settings.ceiling*100)]

func close(game: Node) -> void:
	game.weather.set_day(previous_day)
	game.weather.cycling = lapse
	game.sun_preset = preset
	game.show_hud = hud
	game.start(route)
	game.view = previous_view
	game.instruments = cockpit
	game.profile_view = profile
	game.move_camera(0)
	saved.apply(game,true)
	for node in simulations:
		node.set_process(true)
	get_viewport().scaling_3d_scale = previous_scale
	game.presentation.set_cloud_samples(previous_samples)
	game.monitor.set_process(true)
	game.benchmark = null
	hide()
	queue_free()

func _stage(game: Node) -> void:
	frame = -WARMUP
	samples.clear()
	game.start(ROUTES[chunk],game.FLYING)
	game.harbor.seek(0,0)
	game.coast.elapsed = 0
	game.life.elapsed = 0
	game.airport.set_hour(HOURS[chunk])
	game.weather.seek_weather(23.0,HOURS[chunk],1 if ROUTES[chunk] == 9 else 0,true)
	if ROUTES[chunk] == 3:
		game.plane.position.y = 1860
	origin = game.plane.position
	forward = -game.plane.attitude().z
	game.place_jet()

func step(game: Node, now: int) -> void:
	if finished:
		return
	if frame == -WARMUP or frame == -1:
		_dimensions(game)
	for node in simulations:
		node._process(1.0/60)
	if frame >= 0:
		samples.append((now-previous)/1000.0)
	previous = now
	frame += 1
	if frame == COUNT:
		samples.sort()
		var result := Vector2((samples[COUNT/2-1]+samples[COUNT/2])*0.5,samples[ceili(.95*COUNT)-1])
		results.append(result)
		if DisplayServer.get_name() != "headless":
			print("%s | %s | n=%d | median %.2f ms | p95 %.2f ms" % [
				labels[chunk],status,COUNT,result.x,result.y])
		chunk += 1
		if chunk == ROUTES.size():
			finished = true
			game.state = game.PAUSED
			if automated:
				get_tree().quit()
		else:
			_stage(game)
	else:
		var t := maxf(frame,0)
		var p := origin + forward*t*12
		if ROUTES[chunk] == 9:
			p.y = maxf(game.runway.FLOOR,origin.y-t*.91)
		elif ROUTES[chunk] == 3:
			p.y -= t*4
		game.plane.position = p
		game.place_jet()
	queue_redraw()

func _text(at: Vector2, value: String, px: int, tint := WHITE) -> void:
	draw_string(ThemeDB.fallback_font,at,value,HORIZONTAL_ALIGNMENT_LEFT,-1,px,tint)

func _draw() -> void:
	if not finished:
		var strip := Rect2(48,size.y-112,465,74)
		draw_rect(strip, Color(INK,.9))
		_text(strip.position+Vector2(18,27),"BENCHMARK    /    %02d   %s" % [chunk+1,labels[chunk]],18,GOLD)
		_text(strip.position+Vector2(18,54),status,16)
		_text(strip.position+Vector2(350,54),"Esc   Stop",16)
		var part := (chunk + float(frame+WARMUP)/(COUNT+WARMUP))/ROUTES.size()
		draw_rect(Rect2(strip.end-Vector2(strip.size.x,3),Vector2(strip.size.x*part,3)),GOLD)
		return
	draw_rect(Rect2(Vector2.ZERO,size),Color(INK,.55))
	draw_set_transform((size-Vector2(650,440))*.5)
	draw_rect(Rect2(0,0,650,440),Color(INK,.94))
	draw_rect(Rect2(0,0,650,4),GOLD)
	_text(Vector2(36,52),Title.TEXT + "     /     GRAPHICS BENCHMARK",21,GOLD)
	_text(Vector2(36,90),status,19)
	_text(Vector2(36,147),"FRAME TIME    /    %d samples per pass" % COUNT,16)
	_text(Vector2(406,147),"MEDIAN",16)
	_text(Vector2(538,147),"P95",16)
	for i in results.size():
		var y := 191+i*49
		draw_line(Vector2(36,y-29),Vector2(612,y-29),Color(WHITE,.16))
		_text(Vector2(36,y),labels[i],20)
		_text(Vector2(406,y),"%.2f ms" % results[i].x,19)
		_text(Vector2(538,y),"%.2f ms" % results[i].y,19,GOLD)
	_text(Vector2(36,404),"Lower is better. Frame times include display sync.",16)
	_text(Vector2(502,404),"Esc   Return",17,GOLD)
