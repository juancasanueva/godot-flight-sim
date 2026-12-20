extends RefCounted
## Completed activities append a new result. No existing records are rewritten.
const TOURS := [
	[Vector3(0,320,-10),Vector3(2820,340,-520),Vector3(4980,315,-800),
		Vector3(6720,355,810),Vector3(8010,370,2740),Vector3(9470,395,4830)],
	[Vector3(10350,370,20700),Vector3(9340,370,16600),Vector3(8540,390,11500),
		Vector3(8560,340,7500),Vector3(9110,345,3870),Vector3(9220,350,1850)],
]
const NAMES := ["Dusk","Strait","Peninsula","Arrival"]
const RADIUS := 185.0
const Field := preload("res://scenery/airport/field.gd")
const CENTER: Vector2 = Field.STRIPS[0][0]
const LINE: Vector2 = Field.STRIPS[0][1]
var tours := TOURS
var home := "SFO"
var path: String
var flights := 0
var total_m := 0.0
var best := {}
var fastest := 0.0
var route := -1
var gate := 0
var score := 0
var finished := false
var distance := 0.0
var seconds := 0.0
var peak := 0.0
var highest := 0.0
var previous := Vector3.ZERO
var last_roll := 0.0
var assisted := false
var result := ""

func _init(folder := "user://bay-logbook") -> void:
	path = folder
	if not DirAccess.dir_exists_absolute(path):
		return
	for file in DirAccess.get_files_at(path):
		if file.ends_with(".json"):
			var data = JSON.parse_string(FileAccess.get_file_as_string(path.path_join(file)))
			if data is Dictionary and data.get("event") in NAMES:
				if data.get("value") is float and data.get("meters") is float and data.get("peak") is float:
					_add(data)

func _add(entry: Dictionary) -> void:
	flights += 1
	total_m += entry.meters
	fastest = maxf(fastest,entry.peak)
	var old: float = best.get(entry.event,0)
	if old == 0 or (entry.value > old if entry.event in ["Dusk","Arrival"] else entry.value < old):
		best[entry.event] = entry.value

func begin(plane: RefCounted, index: int) -> void:
	route = index
	gate = 0
	score = 0
	distance = 0
	seconds = 0
	peak = 0
	highest = 0
	last_roll = 0
	finished = false
	assisted = false
	result = ""
	previous = plane.position

func points() -> Array:
	return tours[route-10] if route in [10,11] else []

func advance(plane: RefCounted, strip: RefCounted, dt: float) -> void:
	if finished:
		return
	var p: Vector3 = plane.position
	distance += p.distance_to(previous)
	seconds += dt
	peak = maxf(peak,plane.speed)
	highest = maxf(highest,p.y)
	assisted = assisted or strip.assist
	if route in [6,9] and strip.landed and strip.code == home:
		var offset: Vector2 = Vector2(p.x,p.z) - strip.threshold
		var axis: Vector2 = strip.axis
		var accuracy := absf(offset.cross(axis)) * 1.15
		var target := absf(offset.dot(axis)-240.0) * 0.036
		var impact := maxf(0,(previous.y-p.y)/dt-2.0) * 2.25
		score = clampi(roundi(100 - accuracy - target - impact - absf(last_roll)*48),1,85 if assisted else 100)
		_finish()
	elif not points().is_empty():
		var target: Vector3 = points()[gate]
		if p.distance_to(target) <= RADIUS:
			gate += 1
			if gate == points().size():
				_finish()
	previous = p
	last_roll = plane.roll

func _finish() -> void:
	finished = true
	var event: String = "Arrival" if route == 6 else NAMES[route-9]
	var value := float(score) if route in [6,9] else seconds
	result = ("TOUCHDOWN    %d / 100" % score) if route in [6,9] else ("TOUR COMPLETE    %.1f s" % seconds)
	var entry := {"event": event, "value":value, "meters":distance, "peak":peak}
	var old: float = best.get(event,0)
	_add(entry)
	if old != best[event]:
		result += "    •    PERSONAL BEST"
	DirAccess.make_dir_recursive_absolute(path)
	var file_name := path.path_join("%d-%d.json" % [Time.get_unix_time_from_system(), Time.get_ticks_usec()])
	var file := FileAccess.open(file_name,FileAccess.WRITE) if not FileAccess.file_exists(file_name) else null
	if file:
		file.store_string(JSON.stringify(entry))
		file.close()
	else:
		result += "    /    NOT SAVED"
