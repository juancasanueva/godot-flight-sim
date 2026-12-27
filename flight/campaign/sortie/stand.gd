extends "res://flight/gunnery/range.gd".Target
## Something of either side on the ground or at sea: a vehicle, an installation, a ship,
## an aim point on a runway or a parked jet. Whole until its moment, a wreck from then on.
const Field := preload("res://flight/gunnery/range.gd")
const Models := preload("res://flight/campaign/sortie/models.gd")
const EMITTERS := ["LongRadar", "WatchRadar", "SiteRadar", "PatriotRadar", "MediumLauncher", "PointDefence", "Flak"]
const HARD := {"Tank": 6, "Abrams": 6, "Howitzer": 4, "Paladin": 4, "Carrier": 3, "Bradley": 3, "Transport": 3, "Flak": 3,
	"MediumLauncher": 3, "Warship": 60} # Cannon hits; trucks and radars take two.
const WALLS := 40
const SINK := 45.0 # Seconds.
## Metres from which a seeker picks it out of the ground.
const SIGHT := {Field.SHIP: 16000.0, Field.RADAR: 11000.0, Field.STRUCTURE: 9000.0, Field.TANK: 6500.0}

var model := ""
var side := 0
var unit := 0 # Id of the unit it belongs to, or 0,
var slot := 0 # and which of its spots it has.
var place := -1 # Index of the place whose work it is, or -1.
var work := {}
var squadron := 0 # Id of the squadron of a parked jet, or 0.
var ours := true # Nobody else has destroyed it: the player gets the credit.
var told := false # The war already knows that it is gone.
var rest := Transform3D.IDENTITY
var near := true
var _times := PackedFloat64Array() # Where it has been on the move.
var _places: Array[Transform3D] = []
var _part: MeshInstance3D
var _whole: Models.Thing
var _wreck: Models.Thing
var _down := false


# These two belong to the targets of the range. Fires of the war are lit where they are seen.
func _init() -> void:
	fire.free()
	glow.free()


func fit(name: String, frame: Transform3D, owner_side: int) -> void:
	model = name
	side = owner_side
	friend = side == 0
	rest = frame
	station = frame.origin
	transform = frame
	if name == "Runway":
		# Nothing to see before it is hit: seekers aim at the concrete.
		_whole = Models.Thing.new()
		_whole.mesh = BoxMesh.new()
		_whole.mesh.size = Vector3(40, 1, 60)
		_wreck = Models.find("Crater")
		layers = 0
	else:
		_whole = Models.find(name)
		_wreck = Models.find(name + "Wreck") if name != "Warship" else _whole
	mesh = _whole.mesh
	hull = _whole.hull
	if name == "Warship":
		kind = Field.SHIP
	elif name in EMITTERS:
		kind = Field.RADAR
	elif Models.SIZES.get(name, Vector3.ONE).x > 9 or name == "Runway":
		kind = Field.STRUCTURE
	else:
		kind = Field.TANK
	armor = WALLS if kind == Field.STRUCTURE else HARD.get(name, 2)
	sight = SIGHT[kind]
	if _whole.part:
		_part = MeshInstance3D.new()
		_part.mesh = _whole.part
		_part.transform = _whole.pivot
		add_child(_part)


## A jet on its parking place.
func park(look: RefCounted, frame: Transform3D, owner_side: int) -> void:
	model = "Jet"
	side = owner_side
	friend = side == 0
	rest = frame
	station = frame.origin
	transform = frame
	_whole = Models.Thing.new()
	_whole.mesh = look.hull
	_whole.hull = look.solid
	_wreck = Models.find("Rubble")
	mesh = look.hull
	hull = look.solid
	layers = 0
	kind = Field.TANK
	armor = 2
	sight = SIGHT[kind]


## Already gone when the player comes by.
func ruin() -> void:
	destroyed = -1.0
	told = true
	seek(0)


func aim(yaw: float) -> void:
	if _part and not _whole.dish:
		_part.rotation.y = lerp_angle(_part.rotation.y, yaw - rest.basis.get_euler().y, .06)


## On its way there from now on, in so many seconds.
func drive(to: Transform3D, now: float, seconds: float) -> void:
	if _times.is_empty() or _times[-1] < now:
		_times.append(now)
		_places.append(_places[-1] if _places else rest)
	_times.append(now + seconds)
	_places.append(to)
	while _times.size() > 8:
		_times.remove_at(0)
		_places.remove_at(0)
	rest = to


func pose(t: float) -> Transform3D:
	var at := minf(t, destroyed)
	var now := rest
	if not _times.is_empty():
		var i := clampi(_times.bsearch(at), 0, _times.size() - 1)
		now = _places[i]
		if i > 0 and at < _times[i]:
			now = _places[i - 1].interpolate_with(now, clampf(inverse_lerp(_times[i - 1], _times[i], at), 0, 1))
	if kind == Field.SHIP and t > destroyed:
		var age := smoothstep(0, SINK, t - destroyed)
		now = now * Transform3D(Basis(Vector3.BACK, -.5 * age) * Basis(Vector3.RIGHT, .12 * age), Vector3.DOWN * 16 * age)
	return now


func seek(t: float) -> void:
	var down := t >= destroyed
	if down != _down:
		_down = down
		mesh = _wreck.mesh if down else _whole.mesh
		if model in ["Runway", "Jet"]:
			layers = 1 if down else 0
			for part: Node3D in get_children():
				part.visible = not down
		if _part:
			_part.visible = not down
	if not near:
		return
	if not _times.is_empty() or kind == Field.SHIP:
		transform = pose(t)
	if _part and _whole.dish and not down:
		_part.rotation.y = fposmod(t * .9 + slot, TAU)
