extends "res://flight/cockpit/station.gd"
## F-16C pilot stations.
const LOOK_DOWN := .05  # Keep the forward sightline just above screen center.
const READING := Vector2(33, -.475) # Lens and pitch of the view that leans in.
const MONITORS := Vector2(.235, -.396) # Middle of the right display.
const MIRRORS := Vector3.ZERO # The one-piece canopy has none.
const DIAL := PI * 1.4833 # Sweep of the engine dials; they start at the lower left.
const START := -PI * .75


func _init(aircraft: String, panel: Control) -> void:
	super(aircraft, panel, Faces.new(), Displays.new(Picture.new()))
	levers = {"BATT": 0, "AVIO": 1, "START": 2, "BRAKE": 3, "RADAR": 4}
	meaning = {"OBST": "LOW", "TF FAIL": "SINK", "OVERHEAT": "ENG FIRE", "EQUIP": "FAULT"}
	urgent = ["ENG FIRE", "OBST", "TF FAIL"]
	rocker = Vector3(-.076, -.301, -.677)
	_mount(preload("res://models/interior/viper_front.glb"), "Panel")
	_mount(preload("res://models/interior/viper_sides.glb"), "Consoles")
	_mount(preload("res://models/interior/viper_seat.glb"), "Seat")

	_face("Radar", Vector3(-.235, -.396, -.738), Vector2(.145, .145), displays, Rect2(0, 0, 512, 512))
	_face("Map", Vector3(.235, -.396, -.738), Vector2(.145, .145), displays, Rect2(512, 0, 512, 512))
	var atlas := _sheet(Vector2i(1024, 1024))
	_face("Data", Vector3(.211, -.186, -.743), Vector2(.126, .044), atlas, Faces.DATA)
	_face("Airspeed", Vector3(-.06, -.46, -.738), Vector2.ONE * .102, atlas, Faces.AIRSPEED, true)
	_face("Altitude", Vector3(.06, -.46, -.738), Vector2.ONE * .102, atlas, Faces.ALTITUDE, true)
	_face("Compass", Vector3(0, -.701, -.738), Vector2.ONE * .086, atlas, Faces.COMPASS, true)
	_face("Threats", Vector3(-.196, -.235, -.754), Vector2.ONE * .1, atlas, Faces.THREATS, true)
	_face("FuelFlow", Vector3(.276, -.2695, -.7562), Vector2(.0395, .0169), atlas, Faces.FLOW)
	_face("Alpha", Vector3(-.093, -.58, -.7442), Vector2(.039, .078), atlas, Faces.ALPHA)
	_face("Climb", Vector3(.093, -.58, -.7442), Vector2(.039, .078), atlas, Faces.CLIMB)
	_window("Dispenser", "Screen CMDS", Vector2(.118, .0126), atlas, Faces.DISPENSER)
	_ball("Attitude", Vector3(0, -.58, -.7375), .089, false)
	_ball("Standby", Vector3(.198, -.254, -.7525), .065, true)
	_print_digits()
	# Keep the symbology in front of the raked glass and behind its rim.
	var hud := _face("CombinerHUD", Vector3(0, 0, -.78), Vector2(.229, .244), atlas, Faces.HUD)
	hud.rotation.x = -atan(110.0 / 248.0)
	hud.material_override.shader = preload("res://flight/cockpit/viper_hud.gdshader")
	hud.material_override.render_priority = 2


func _fragile() -> Array:
	return monitors + ["Data"]


func _needle(title: String, share: float) -> void:
	_turn(title, START + DIAL * clampf(share, 0, 1.02))


func _dials(power: bool) -> void:
	var jet := picture.systems
	_needle("OIL", jet.oil / 80)
	_needle("NOZ", jet.nozzle / 100)
	_needle("RPM", jet.rpm / 110)
	_needle("FTIT", jet.ftit / 1200)
	const TRAY := 4.52 / DIAL # The side console dials sweep 259 degrees.
	_needle("FUEL", jet.fuel / 8000 * TRAY if power else 0.0)
	var pressure := 3.1 / 8 * smoothstep(5, 50, jet.rpm) * TRAY
	_needle("A", pressure * lerpf(.2, 1, smoothstep(.1, .5, jet.condition)))
	_needle("B", pressure)
	_clock()
	_horizons(power)
