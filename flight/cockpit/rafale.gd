extends "res://flight/cockpit/crafted_station.gd"
## Rafale M pilot station: the wide head-up display on its two arms, the large head-level display right
## below it, a touch display at each side, four small windows on the slanted plates, the side stick on
## the right console and the one lever for both engines on the left.
const LOOK_DOWN := .15 # The mirror at the top stays in view.
const READING := Vector2(50, -.50) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(0, -.27) # Middle of the displays.
const RafaleSystems := preload("res://flight/cockpit/rafale_systems.gd")
const RafaleFaces := preload("res://flight/cockpit/rafale_faces.gd")
const RafaleDisplays := preload("res://flight/cockpit/rafale_displays.gd")
const RafalePage := preload("res://flight/cockpit/rafale_page.gd")
const Situation := preload("res://flight/cockpit/rafale_pages/situation.gd")
const Stores := preload("res://flight/airframe/rafale_stores.gd")
const Sight := preload("res://flight/gunnery/sight.gd")
const GLASSES := ["LEFT", "RIGHT", "HLD", "TOUCH"] # Windows of the model behind `monitors`.
const TANKS := [2, 4, 7] # Stations that may carry a drop tank.
const BURN := 4.0 # Brighter lamps would lose their color.
const SLIDE := .030 # Metres that the parking brake goes back into its house.
## Pages of the side displays on the ground and in the air. The jet changes them by itself at take-off
## and after the landing, unless the pilot has chosen another one.
const PHASES := [[RafalePage.COMPASS, RafalePage.ENGINE], [RafalePage.COMPASS, RafalePage.STORES]]
## What each paint of the models is made of, as in craft.gd.
const MADE := {
	"paint": ["Cockpit enamel", "Navy enamel", "Olive drab", "Unit frame", "Inner wall", "Side panels", "Cadmium", "Guards", "Rescue",
		"Vermilion", "Orange band", "Yellow tags", "Worn enamel", "Primer", "Pane edge", "Scuffs", "Cast magnesium"],
	"casting": ["Bow enamel", "Anodized sill", "Phosphate", "Seat castings", "Floor", "Combiner posts", "Mirror backing"],
	"black": ["Powder coat", "Glare shield", "Parkerized", "Bakelite", "Console", "Black enamel", "Turned bezel"],
	"moulded": ["Instrument rubber", "Rubber", "Molded resin", "Shroud", "Legend caps", "Switch boots", "Knobs"],
	"fleece": ["Worn cushion"],
	"waffle": ["Satin nylon"],
	"cloth": ["Seat cover", "Cover seams", "Blue webbing", "Trim", "Braided sleeve"],
	"metal": ["Brushed steel", "Nickel", "Machined edges", "Brass", "Gunmetal"],
	"plain": ["Stencil", "Stencils", "Engraving", "White keys", "Channel card", "Flood lens", "Lamp glass", "Phosphor", "Arc green"],
}

var _phase := 0
var _size := {} # Of the glass of each monitor, metres.
var _film: StandardMaterial3D # The tinted glass of the head-up display.


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, RafaleFaces.new(), RafaleDisplays.new(Picture.new(RafaleSystems.new()), PHASES[0]), "rafale")
	monitors = ["LeftDisplay", "RightDisplay", "LevelDisplay", "TouchPanel"]
	engines = 2
	sharp = true
	placards = ["BATTERY", "AVIONICS MASTER", "APU START", "PARKING BRAKE", "RBE2 RADAR", "MAP RANGE", "FLOOD LIGHTS", "NIGHT VISION"]
	levers = {"BATT": 0, "POWER": 1, "START": 2, "BRAKE": 3, "RADAR": 4}
	rocker_reach = 9
	paints = MADE
	floodlight = Color(.80, 1.0, .88)
	edge_light = Color("8dffa4")
	tubes = ["Screen PILOT", "Screen STANDBY", "Screen ENGINE", "Screen RADIO"]
	for title: String in GLASSES:
		tubes.append("Screen " + title)
	sheet_of = {"Screen RADIO": "sides"}
	combiner = Color(.36, .22, .56, .17)
	_mount(preload("res://models/interior/rafale_front.glb"), "Panel")
	_mount(preload("res://models/interior/rafale_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/rafale_seat.glb"), "Seat")
	_mount(preload("res://models/interior/rafale_canopy.glb"), "Canopy")
	for title in ["LEFT", "RIGHT", "CROWN"]:
		panes[title] = moving["Pane " + title]
		moving.erase("Pane " + title)
	caution = lamps["WARN"][0]
	_dim()
	var front: MeshInstance3D = get_node("Panel")
	for i in front.mesh.get_surface_count():
		if front.mesh.surface_get_material(i).resource_name.get_slice(".", 0) == "Combiner":
			_film = front.get_surface_override_material(i)
	for i in GLASSES.size():
		_size[monitors[i]] = _glass(GLASSES[i])
	edge = _size[monitors[0]].x
	for side in 2:
		_window(monitors[side], "Screen " + GLASSES[side], _size[monitors[side]], displays, Rect2(512 * side, 0, 512, 512))
	var middle := _window(monitors[2], "Screen HLD", _size[monitors[2]], displays, RafaleDisplays.LEVEL)
	# The range key stands on its glass.
	var spot := Situation.box(Situation.EDGE_KEYS.find("RNG")).get_center() / Situation.PAGE - Vector2.ONE * .5
	rocker = middle.transform * Vector3(spot.x * _tube(2).x, -spot.y * _tube(2).y, 0)
	_instruments()


func _instruments() -> void:
	var atlas := _sheet(RafaleFaces.SHEET)
	_window(monitors[3], "Screen TOUCH", _size[monitors[3]], atlas, RafaleFaces.TOUCH)
	_window("PilotWindow", "Screen PILOT", _glass("PILOT"), atlas, RafaleFaces.PILOT)
	_window("StandbyDisplay", "Screen STANDBY", _glass("STANDBY"), atlas, RafaleFaces.STANDBY)
	_window("EngineWindow", "Screen ENGINE", _glass("ENGINE"), atlas, RafaleFaces.ENGINE)
	_window("RadioWindow", "Screen RADIO", _glass("RADIO"), atlas, RafaleFaces.RADIO)
	var hud := _face("CombinerHUD", RafaleFaces.PLATE, RafaleFaces.ARCH.size / RafaleFaces.SCALE, atlas, RafaleFaces.ARCH)
	hud.rotation.x = RafaleFaces.TIP
	hud.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	hud.material_override.render_priority = 2


# Captions stay dark until they burn.
func _dim() -> void:
	for title: String in lamps:
		for bulb: StandardMaterial3D in lamps[title]:
			bulb.metallic_specular = 0 # Or the sun lights them, even in the shade.
			bulb.emission = Color.from_hsv(bulb.albedo_color.h, minf(bulb.albedo_color.s * 1.5, 1), .5)
			bulb.albedo_color = bulb.albedo_color.darkened(.8)


# --- Displays --------------------------------------------------------------------------------------

func _tube(side: int) -> Vector2:
	return _size[monitors[side]]


func _edge(side: int) -> float:
	return _tube(side).x


func _tall(side: int) -> float:
	return _tube(side).y


func _reach() -> Rect2:
	return Rect2(0, 0, 1, 1) # All keys stand on the glass.


# Its displays lean away from the pilot, so the keys at their corners need the true perspective.
func _place(camera: Camera3D, side: int, point: Vector2) -> Vector2:
	var glass: Node3D = get_node(monitors[side])
	var from := glass.to_local(camera.project_ray_origin(point))
	var way := glass.to_local(camera.project_ray_origin(point) + camera.project_ray_normal(point)) - from
	var far := -from.z / way.z
	if far < 0: # Behind the pilot who looks back.
		return Vector2.INF
	var at := from + way * far
	return Vector2(.5 + at.x / _tube(side).x, .5 - at.y / _tube(side).y)


func _answer(side: int, place: Vector2) -> int:
	match side:
		RafaleDisplays.MIDDLE:
			return _asked((displays as RafaleDisplays).level.answer(place))
		RafaleDisplays.TOUCH:
			var index := RafaleFaces.key_at(place)
			return _asked(index if index >= 0 else Page.BLANK)
	return _asked((displays.screens[side] as RafalePage).answer(place))


func _fragile() -> Array:
	return monitors + ["PilotWindow", "StandbyDisplay", "EngineWindow"]


# From one phase of the flight to the next: only the pages that the pilot has left alone. The deck
# of the carrier lies 72 feet above the water, so the speed tells whether the jet flies.
func _change_pages() -> void:
	var panel := faces.panel
	var phase := _phase
	if panel.speed_kt < 90:
		if panel.clearance_ft < (100 if wheels > 0 else 15):
			phase = 0
	elif panel.clearance_ft > 60:
		phase = 1
	if phase == _phase or displays._borrowed >= 0: # A missile gives the display back first.
		return
	for side in 2:
		if displays.screens[side].page == PHASES[_phase][side]:
			displays.screens[side].page = PHASES[phase][side]
	_phase = phase


# The key of the touch panel that the pilot has pressed since the last frame.
func _press_keys(game: Node) -> void:
	var screens: RafaleDisplays = displays
	var index := screens.pressed
	screens.pressed = -1
	if index < 0 or not faces.panel.powered:
		return
	var look: RafaleFaces = faces
	var title: String = RafaleFaces.KEYS[int(look.second)][index]
	if title.begins_with(">"):
		look.second = not look.second
	elif look.second:
		screens.turn(1, Page.DIRECT + RafalePage.NAMES.find(title))
	else:
		match title:
			"A/A", "A/S":
				if _arm(game, title):
					screens.turn(1, Page.DIRECT + RafalePage.STORES)
			"APP", "FPL":
				_safe(game)
				screens.turn(0, Page.DIRECT + RafalePage.COMPASS)
				if title == "APP": # Gear and hook.
					screens.turn(1, Page.DIRECT + RafalePage.HYDRO)
				else:
					screens.level.layers.FPL = true
			"EMC": # A silent jet.
				game.panel.switches._press(4)


# The next weapon for the air or for the ground, as the key for the weapons would bring it.
func _arm(game: Node, wanted: String) -> bool:
	if game.state != game.FLYING:
		return false
	var gun: Node = game.cannon
	for i in gun.Weapon.size():
		var notice: String = gun.cycle_weapon()
		if gun.mode != gun.Weapon.SAFE and (gun.mode == gun.Weapon.MAVERICK) == (wanted == "A/S"):
			game.cinema.notice(notice)
			break
	return true


func _safe(game: Node) -> void:
	var gun: Node = game.cannon
	while game.state == game.FLYING and gun.mode != gun.Weapon.SAFE:
		var notice: String = gun.cycle_weapon()
		if gun.mode == gun.Weapon.SAFE:
			game.cinema.notice(notice)


# --- The jet -----------------------------------------------------------------------------------------

func fly(game: Node, dt: float, spool: float, illumination: float) -> void:
	var jet: RafaleSystems = picture.systems
	_lower(float(game.effects.gear_down), dt)
	_load(game.jet)
	jet.hang(TANKS.map(func(station: int) -> bool: return picture.stations[station] == Stores.TANK))
	jet.wheels = wheels
	jet.hook = faces.panel.deck_status == "APPROACH" or faces.panel.deck_status.begins_with("WIRE")
	jet.braking = game.plane.braking
	jet.parked = game.panel.switches.cold
	jet.carried = game.runway.rolling or game.effects.trim.on_deck
	jet.stick = _stick
	_press_keys(game)
	_change_pages()
	(faces as RafaleFaces).page = RafalePage.NAMES[displays.screens[1].page]
	super(game, dt, spool, illumination)
	_aim(game)
	# The film has its colour from the sky behind it, and no light of its own.
	var night: float = game.weather.night_amount
	_film.albedo_color = Color(combiner.darkened(night * .8), combiner.a * (1 - night * .3))


# What hangs from the ten stations, as chosen in the loadout.
func _load(jet: Node3D) -> void:
	var found := PackedInt32Array()
	for i in Stores.KIT.parts.size():
		var pylon: Node3D = jet.get_node_or_null(Stores.KIT.parts[i])
		if not pylon:
			found.append(Stores.DEFAULT[i])
			continue
		var code := Stores.EMPTY
		if pylon.visible:
			for store in pylon.get_children():
				if store.visible:
					code = store.get_meta("store_code", Stores.EMPTY)
		found.append(code)
	picture.stations = found


# The sight computes its lead: the dot lies where the bullets of half a second ago are now, seen
# from the seat.
func _aim(game: Node) -> void:
	var plane: RefCounted = game.plane
	var sight: Sight = game.cannon.sight
	var lead := Vector3.FORWARD
	if picture.weapon == "GUN" and not sight.samples.is_empty():
		var bullets: Vector3 = sight.place(game.cannon.rounds.elapsed, Sight.PIPPER_AGE)
		lead = (plane.attitude().transposed() * (bullets - plane.position)).normalized()
	(faces as RafaleFaces).lead = lead


# The parking brake is a handle on a rod that slides out of its house.
func operate(states: Array, illumination: float, pending: int, dt: float) -> void:
	super(states, illumination, pending, dt)
	var released := inverse_lerp(-.27, .27, _lean[levers.BRAKE])
	moving["Switch BRAKE"].transform = _rest["Switch BRAKE"] * Transform3D(Basis.IDENTITY, Vector3(0, -SLIDE * released, 0))


func _lit(title: String) -> bool:
	var jet: RafaleSystems = picture.systems
	var panel := faces.panel
	match title:
		"WARN": return jet.caution(picture.now)
		"TF": return jet.alone() and wheels == 0 and panel.clearance_ft < 1000 and panel.speed_kt > 300
		"AUTO GUID": return jet.alone()
		"CAUTION HOOK DOWN", "HOOK": return jet.hook
		"GEAR LEFT", "GEAR NOSE", "GEAR RIGHT": return wheels >= 1
		"APU": return jet.apu > 1
		"FCS TEST": return displays.screens[0].awake < Page.TEST
	return super(title)


func _lights(power: bool, illumination: float) -> void:
	super(power, illumination)
	for title: String in lamps:
		for bulb: StandardMaterial3D in lamps[title]:
			bulb.emission_energy_multiplier = minf(bulb.emission_energy_multiplier, BURN) if bulb.emission_energy_multiplier > 1 else .06
