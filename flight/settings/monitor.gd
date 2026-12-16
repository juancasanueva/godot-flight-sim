extends Control
## Feedback uses GPU milliseconds rather than FPS, so a CPU stall or
## vertical sync alone cannot push resolution to the floor.
var gpu_ms := 0.0
var elapsed := 0.0
var recovery := 0
var overload := 0
var enabled := false

func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	hide()

func configure() -> void:
	var menu = get_parent().settings
	var viewport := get_viewport()
	viewport.scaling_3d_scale = menu.ceiling
	enabled = (menu.metrics or menu.target > 0) and DisplayServer.get_name() != "headless"
	RenderingServer.viewport_set_measure_render_time(viewport.get_viewport_rid(),enabled)
	recovery = 0
	overload = 0
	elapsed = 0
	gpu_ms = 0
	visible = menu.metrics

func adapt(ms: float) -> void:
	var menu = get_parent().settings
	if not menu.target or ms <= 0:
		return
	var vp := get_viewport()
	var view = get_parent().presentation
	var budget: float = 1000.0/menu.target
	# Spend cloud samples before reducing resolution. Never change both in
	# one window: the next measurement must include the last adjustment.
	if ms > budget * 1.05:
		recovery = 0
		overload += 1
		if overload >= 2:
			var previous: int = view.cloud_samples
			view.set_cloud_samples(previous-6)
			if previous == view.cloud_samples:
				vp.scaling_3d_scale = maxf(0.6,vp.scaling_3d_scale-0.05)
			overload = 0
	elif ms < budget * 0.79:
		overload = 0
		recovery += 1
		if recovery >= 3:
			if vp.scaling_3d_scale < menu.ceiling - 0.001:
				vp.scaling_3d_scale = minf(menu.ceiling,vp.scaling_3d_scale+0.05)
			else:
				view.set_cloud_samples(view.cloud_samples+6)
			recovery = 0
	else:
		recovery = 0
		overload = 0

func _process(dt: float) -> void:
	var game := get_parent()
	var clean: bool = game.cinema.shutter > 0 or game.chart.visible or game.controls.visible or game.settings.visible
	visible = game.settings.metrics and not clean
	if not enabled or clean:
		return
	var rid := get_viewport().get_viewport_rid()
	var sample := RenderingServer.viewport_get_measured_render_time_gpu(rid)
	if sample > 0:
		if gpu_ms == 0:
			queue_redraw()
		gpu_ms = lerpf(gpu_ms,sample,0.12) if gpu_ms > 0 else sample
	elapsed += dt
	if elapsed >= 0.5:
		if sample > 0 and not game.cinema.photo and not game.cinema.replay:
			adapt(gpu_ms)
		elapsed = 0
		queue_redraw()

func _draw() -> void:
	var fps := Engine.get_frames_per_second()
	var gpu := "%.1f ms" % gpu_ms if gpu_ms > 0 else "—"
	var percent := roundi(get_viewport().scaling_3d_scale*100)
	draw_rect(Rect2(24,92,336,38),Color(0.04,0.09,0.14,0.9))
	draw_rect(Rect2(24,92,3,38),Color("ffbf52"))
	draw_string(ThemeDB.fallback_font,Vector2(39,117),"%d FPS     /     GPU  %s     /     %d%%" % [fps,gpu,percent],HORIZONTAL_ALIGNMENT_LEFT,-1,17,Color("d9f3f5"))
