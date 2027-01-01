extends Node3D
## The dashboard follows the airframe, never the free-look rotation.

const Progress := preload("res://flight/progress.gd")

var panel := preload("res://flight/cockpit/panel.gd").new()
var atlas := SubViewport.new()
var canopy := MeshInstance3D.new()
var glass := ShaderMaterial.new()
var clock := 0.0
var lean := Vector3.ZERO
var eye := Vector3.ZERO # Of the pilot, in the aircraft frame.
var steady := preload("res://flight/cockpit/steady.gd").new()
var reading := false # The pilot leans in to read the panel.
var closeness := 0.0 # How far that lean has gone, from 0 to 1.
var centering := false # J turns the head back to the front; otherwise it stays where it is.
var gazing := false # The start-up turns the head toward `gaze`, in the aircraft frame.
var gaze := Vector3.FORWARD
var squint := 0.0 # How far the lens has narrowed on it, from 0 to 1.
var zoom := 0.0 # Steps of the mouse wheel away from the usual lens.
var magnification := 1.0 # What they come to, once the lens gets there.
var usual := 60.0 # The lens of this view without them.
const STEP := 1.15
const ZOOMS := Vector2(-2, 10) # The widest and the closest view.
var finishes: Array[ShaderMaterial] = []
var lights := Node3D.new()
var boost := Node3D.new()
const Station := preload("res://flight/cockpit/station.gd")
const Viper := preload("res://flight/cockpit/viper.gd")
## Aircraft with a modelled cockpit of their own; one without would get the plain binnacle.
const Warthog := preload("res://flight/cockpit/warthog.gd")
const Hornet := preload("res://flight/cockpit/hornet.gd")
const Strike := preload("res://flight/cockpit/strike.gd")
const Eagle := preload("res://flight/cockpit/eagle.gd")
const Tomcat := preload("res://flight/cockpit/tomcat.gd")
const Flanker := preload("res://flight/cockpit/flanker.gd")
const Fulcrum := preload("res://flight/cockpit/fulcrum.gd")
const Kurnass := preload("res://flight/cockpit/kurnass.gd")
const Raptor := preload("res://flight/cockpit/raptor.gd")
const Typhoon := preload("res://flight/cockpit/typhoon.gd")
const Gripen := preload("res://flight/cockpit/gripen.gd")
const Lightning := preload("res://flight/cockpit/lightning.gd")
const Felon := preload("res://flight/cockpit/felon.gd")
const Mirage := preload("res://flight/cockpit/mirage.gd")
const Flagon := preload("res://flight/cockpit/flagon.gd")
const Widow := preload("res://flight/cockpit/widow.gd")
const Rafale := preload("res://flight/cockpit/rafale.gd")
const Fishbed := preload("res://flight/cockpit/fishbed.gd")
const STATIONS := {"Falcon": Viper, "Barak": Viper, "Warthog": Warthog, "Hornet": Hornet, "Strike": Strike, "Eagle": Eagle,
	"Tomcat": Tomcat, "Flanker": Flanker, "Fulcrum": Fulcrum, "Kurnass": Kurnass, "Raptor": Raptor, "Typhoon": Typhoon, "Gripen": Gripen,
	"Lightning": Lightning, "Felon": Felon, "Mirage": Mirage, "Flagon": Flagon, "Widow": Widow, "Rafale": Rafale,
	"Fishbed": Fishbed}
var dashboard: Node3D
var standard := Node3D.new()
var optics := preload("res://flight/cockpit/optics.gd").new()
var switches := preload("res://flight/cockpit/switches.gd").new()

func _ready() -> void:
	atlas.size = Vector2i(1024, 268)
	atlas.disable_3d = true
	atlas.transparent_bg = true
	atlas.gui_disable_input = true
	add_child(atlas)
	atlas.add_child(panel)
	var interior := preload("res://models/interior/binnacle.glb").instantiate()
	add_child(standard)
	standard.add_child(interior)
	var binnacle: MeshInstance3D = interior.get_node("Binnacle")
	binnacle.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var displays := ShaderMaterial.new()
	displays.shader = preload("res://flight/cockpit/dials.gdshader")
	displays.set_shader_parameter("instruments", atlas.get_texture())
	finishes.append(displays)
	for i in binnacle.mesh.get_surface_count():
		var source := binnacle.mesh.surface_get_material(i) as StandardMaterial3D
		if source.resource_name == "Instruments":
			binnacle.set_surface_override_material(i, displays)
		elif source.resource_name not in ["Caution", "Signal", "Ice blue"]:
			var finish := ShaderMaterial.new()
			finish.shader = preload("res://flight/cockpit/console.gdshader")
			finish.set_shader_parameter("tint", source.albedo_color)
			finish.set_shader_parameter("metallic", source.metallic)
			finish.set_shader_parameter("roughness", source.roughness)
			finish.set_shader_parameter("woven", source.resource_name == "Carbon")
			finishes.append(finish)
			binnacle.set_surface_override_material(i, finish)

	# Two status toggles straddle the central dial; neither takes input.
	lights.name = "Lights"
	boost.name = "Boost"
	_toggle(lights, -0.093, Color("8adff7"))
	_toggle(boost, 0.093, Color("ffa638"))

	glass.shader = preload("res://flight/cockpit/canopy.gdshader")
	glass.set_shader_parameter("instruments", atlas.get_texture())
	glass.render_priority = 12
	canopy.mesh = SphereMesh.new()
	canopy.scale = Vector3(1.46, 1.49, 2.45)
	canopy.material_override = glass
	canopy.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(canopy)
	add_child(switches)
	add_child(optics)
	add_child(steady)
	select_aircraft("Falcon")
	visibility_changed.connect(_visibility_changed)

func _visibility_changed() -> void:
	if not is_visible_in_tree():
		suspend()
		switches.active = false
		reading = false
		gazing = false
		closeness = 0
		squint = 0
		zoom = 0
		magnification = 1

func suspend() -> void:
	optics.suspend()
	switches.suspend()
	if dashboard is Station:
		dashboard.suspend()

## Keys of the cockpit; true when this event was one of them.
func press(event: InputEventKey) -> bool:
	if not visible:
		return false
	if event.keycode == KEY_J:
		centering = true
		gazing = false
		reading = not reading and zoom == 0 and dashboard is Station
		zoom = 0
		return true
	if not dashboard is Station:
		return false
	var step := -1 if event.shift_pressed else 1
	match event.keycode:
		KEY_MINUS: dashboard.displays.turn(0, step)
		KEY_EQUAL: dashboard.displays.turn(1, step)
		_: return false
	return true

func touch(camera: Camera3D, point: Vector2) -> bool:
	if not dashboard is Station:
		return false
	var hit: Vector2i = dashboard.touch(camera, point)
	if hit.x >= 0 and hit.y == Station.RANGE_KEY:
		switches.scale_map()
	elif hit.x >= 0:
		dashboard.displays.turn(hit.x, hit.y)
	return hit.x >= 0

## Steps of the mouse wheel: closer, or back when negative.
func magnify(steps: float) -> void:
	zoom = clampf(zoom + steps, ZOOMS.x, ZOOMS.y)
	if absf(zoom) < .01: # What is left of steps that came in parts.
		zoom = 0

## How much slower a closer view must turn and shake to look the same on the screen.
func poise() -> float:
	return 1 / maxf(1, magnification)

## Turn the head to a point of the cockpit, given in the aircraft frame.
func look_at_point(point: Vector3) -> void:
	gaze = point
	gazing = true
	centering = false
	reading = false
	zoom = 0

func read_panel() -> void:
	reading = true
	face_front(true)

func face_front(keep_reading := false) -> void:
	reading = reading and keep_reading
	gazing = false
	centering = true
	zoom = 0

func release_gaze() -> void:
	gazing = false
	centering = false

## Angles away from the front that bring a point to the middle of the view.
func bearing(point: Vector3) -> Vector2:
	var pitch := atan2(point.y, Vector2(point.x, point.z).length())
	return Vector2(atan2(-point.x, -point.z), -pitch - dashboard.LOOK_DOWN)

## Where the pilot looks next, given the angles away from the front.
func settle(orbit: Vector2, share: float) -> Vector2:
	if gazing:
		return orbit.lerp(bearing(gaze), share)
	if not centering:
		return orbit
	orbit = orbit.lerp(Vector2.ZERO, share)
	if orbit.length() < .001:
		centering = false
		return Vector2.ZERO
	return orbit

## Ease toward the panel, or back. Returns the lens, before the magnification of the wheel, and the pitch
## of the view; `lens` is for cockpits without a model.
func approach(dt: float, lens: float, tilt: float) -> Vector2:
	closeness = move_toward(closeness, float(reading and dashboard is Station), dt / .28)
	squint = move_toward(squint, float(gazing), dt / .6)
	var wanted := pow(STEP, zoom)
	magnification = lerpf(magnification, wanted, 1 - exp(-dt * 12))
	if absf(magnification - wanted) < .001:
		magnification = wanted
	var share := smoothstep(0, 1, closeness)
	var near := Vector2(lens, tilt)
	if dashboard is Station:
		near = dashboard.READING
		lens = dashboard.wide
	return Vector2(lerpf(lerpf(lens, 36, smoothstep(0, 1, squint)), near.x, share), lerpf(tilt, near.y, share))

## Shake the pilot, not the aircraft: `offset` is in the frame of the camera.
func jolt(camera: Camera3D, offset: Vector3) -> void:
	offset *= poise()
	camera.translate_object_local(offset)
	eye += global_basis.inverse() * (camera.global_basis * offset)

## Whether the pilot is in a cockpit that no motion blur may smear.
func is_sharp() -> bool:
	return is_visible_in_tree() and dashboard is Station and dashboard.sharp

func view_depression(aircraft: String) -> float:
	return STATIONS[aircraft].LOOK_DOWN if visible and aircraft in STATIONS else 0.0

func fly(game: Node, dt: float) -> void:
	var night: bool = game.weather.night_amount > .5
	switches.advance(dt)
	panel.deck_status = game.deck.status()
	panel.sync_systems(game, switches.powered, switches.radar, switches.km)
	update_flight(game.plane, game.clearance, night, game.camera, dt, game.weather.direction)
	var brightness := switches.illumination if switches.battery else 0.0
	if dashboard is Station:
		dashboard.fly(game, dt, switches.spool, brightness)
		dashboard.operate(switches.states(), switches.illumination, switches.pending(), dt)
	lights.rotation.x = -.68 if night and brightness > 0 else .68
	var lamps := 0.0 if dashboard is Station else brightness
	optics.sync(game.camera, dt, night, lamps, switches.goggles)

func select_aircraft(aircraft: String) -> void:
	if dashboard:
		if dashboard.name == aircraft:
			return
		dashboard.free()
	Progress.during("Cockpit", _enter.bind(aircraft))


func _enter(aircraft: String) -> void:
	zoom = 0
	magnification = 1
	standard.visible = aircraft not in STATIONS
	lights.visible = standard.visible
	boost.visible = standard.visible
	glass.set_shader_parameter("falcon", not standard.visible)
	switches.visible = standard.visible
	if standard.visible:
		dashboard = Node3D.new()
		dashboard.name = aircraft
	else:
		dashboard = STATIONS[aircraft].new(aircraft, panel)
		glass.set_shader_parameter("monitor", dashboard.MONITORS)
	Progress.mark(.9)
	add_child(dashboard)
	var real: Array[Node3D] = []
	if dashboard is Station:
		real = dashboard.controls()
	switches.fit(real)
	if standard.visible:
		optics.fit(self)
	else:
		optics.fit(self, not dashboard.panes.is_empty(), dashboard.panes)
	steady.fit()
	if dashboard is Station:
		dashboard.spare_materials().map(steady.ask)

func _toggle(lever: Node3D, x: float, tint: Color) -> void:
	var mount := Node3D.new()
	mount.position = Vector3(x, -0.30, -0.636)
	standard.add_child(mount)
	lever.position = mount.position
	add_child(lever)
	_cylinder(mount, 0.009, 0.015, 0.0, Color("bc8e52"), 0.76)
	_cylinder(mount, 0.007, 0.003, 0.008, Color("131820"), 0.05)
	_cylinder(lever, 0.0025, 0.025, 0.012, Color("e7ebea"), 0.7)
	_cylinder(lever, 0.005, 0.013, 0.025, tint, 0.1)

func _cylinder(parent: Node3D, radius: float, height: float, z: float, color: Color, metal: float) -> void:
	var shape := CylinderMesh.new()
	shape.top_radius = radius
	shape.bottom_radius = radius
	shape.height = height
	shape.radial_segments = 12
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.metallic = metal
	mat.roughness = 0.28
	mat.emission_enabled = true
	mat.emission = color
	mat.emission_energy_multiplier = 0.21
	var part := MeshInstance3D.new()
	part.mesh = shape
	part.material_override = mat
	part.rotation.x = PI * 0.5
	part.position.z = z
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(part)

func update_flight(plane: RefCounted, clearance: float, night: bool, camera: Camera3D,
		dt: float, sun_dir: Vector3) -> void:
	panel.update_flight(plane, clearance, night)
	global_transform = Transform3D(plane.attitude(), plane.position)
	lights.rotation.x = -0.68 if night else 0.68
	boost.rotation.x = -0.68 if plane.throttle >= 0.8 else 0.68
	var local_sun := Vector3.ZERO if night else global_basis.inverse() * sun_dir
	if dashboard is Station:
		dashboard.refresh(local_sun)
	for finish in finishes:
		finish.set_shader_parameter("sun_local", local_sun)
	clock += dt
	var target := Vector3(-0.02 * plane.roll, -0.01 * absf(plane.pitch), 0.0)
	if plane.rate_flight or plane.aero:
		# The pilot moves slightly against the load, not the bank angle.
		# Keep the HUD and cockpit fixed to the airframe.
		var load_vector: Vector3 = plane.seat_acceleration
		target = -(load_vector * Vector3(.001, .00022, .00032)).limit_length(.018)
	lean = lean.lerp(target, 1.0 - exp(-dt * 4.5))
	var bob := Vector3(sin(clock * 2.3), sin(clock * 3.2), cos(clock * 1.5))
	# Far from the origin positions move in steps of 2 mm, so this sway would shake the
	# view; it also has to hold still for the hand that works the switches.
	var far := global_position.abs()
	var calm := 0.0 if switches.active else 1 - smoothstep(4000, 9000, maxf(far.x, far.z))
	eye = (lean + bob * 0.0025 * calm) * poise()
	camera.global_position = global_transform * eye
	glass.set_shader_parameter("eye", eye)
	glass.set_shader_parameter("sun", Vector3.ZERO if night else sun_dir)
	glass.set_shader_parameter("dust", 0.15 if night else 1.0)
