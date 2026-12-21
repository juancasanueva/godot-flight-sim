extends RefCounted
## Model and survey anchors. Coordinates in degrees, clearances in metres.
const SITES := [
	[18.41115, -33.90345, 154], # DHL Stadium
	[18.42760, -33.92600, 127], # Castle of Good Hope
	[18.402969, -33.957390, 34], # Table Mountain upper station
	[18.403071, -33.948406, 30], # Lower station
	[18.468538, -33.970494, 135], # Newlands Stadium
	[18.460690, -33.957650, 24], # UCT, middle of Sarah Baartman Hall
	[18.448823, -33.910476, 1], # Container terminal, middle of its quay
	[18.419290, -33.902680, 22], # The Cape Wheel
	[18.422160, -33.906480, 7], # Clock Tower, V&A Waterfront
	[18.422950, -33.908430, 25], # Zeitz MOCAA, the former grain silo
]
const Campus := preload("res://models/cape/uct.glb")


# Mapped outlines of every modelled building at UCT, relative to its anchor,
# as [ground, top, outline]. The bake replaces the same buildings.
static func campus() -> Array:
	var scene := Campus.instantiate()
	var data: Dictionary = scene.get_child(0).get_meta("extras")
	scene.free()
	var result := []
	var plots: Array = data.plots
	var i := 0
	while i < plots.size():
		var end := i + 3 + int(plots[i + 2]) * 2
		result.append([plots[i], plots[i + 1], _path(plots, i + 3, end)])
		i = end
	return result


static func courts() -> Array[PackedVector2Array]:
	var scene := Campus.instantiate()
	var flat: Array = scene.get_child(0).get_meta("extras").courts
	scene.free()
	var result: Array[PackedVector2Array] = []
	var i := 0
	while i < flat.size():
		var end := i + 1 + int(flat[i]) * 2
		result.append(_path(flat, i + 1, end))
		i = end
	return result


static func _path(flat: Array, start: int, end: int) -> PackedVector2Array:
	var path := PackedVector2Array()
	for i in range(start, end, 2):
		path.append(Vector2(flat[i], flat[i + 1]))
	return path


# Foreshore carriageways and the two elevated ramps over the rail yard.
# Segments follow the direction of traffic on the left.
const BRIDGES := [
	[18.426320, -33.914090, 18.427050, -33.914313, 13],
	[18.427050, -33.914313, 18.427693, -33.914646, 13],
	[18.427693, -33.914646, 18.431652, -33.917095, 13],
	[18.431652, -33.917095, 18.434678, -33.918818, 13],
	[18.434678, -33.918818, 18.435434, -33.919325, 13],
	[18.435434, -33.919325, 18.435842, -33.919819, 13],
	[18.435842, -33.919819, 18.436072, -33.920345, 13],
	[18.436072, -33.920345, 18.436089, -33.920767, 13],
	[18.436089, -33.920767, 18.436003, -33.921137, 13],
	[18.436003, -33.921137, 18.435751, -33.921533, 13],
	[18.435751, -33.921533, 18.435407, -33.921862, 13],
	[18.435407, -33.921862, 18.433846, -33.923122, 13],
	[18.433846, -33.923122, 18.433460, -33.923501, 13],
	[18.433460, -33.923501, 18.433235, -33.923883, 13],
	[18.433235, -33.923883, 18.433138, -33.924409, 13],
	[18.433138, -33.924409, 18.433165, -33.924809, 13],
	[18.433047, -33.924814, 18.432983, -33.924217, 12],
	[18.432983, -33.924217, 18.433068, -33.923790, 12],
	[18.433068, -33.923790, 18.433331, -33.923309, 12],
	[18.433331, -33.923309, 18.433755, -33.922891, 12],
	[18.433755, -33.922891, 18.434790, -33.922045, 12],
	[18.434790, -33.922045, 18.435053, -33.921716, 12],
	[18.435053, -33.921716, 18.435214, -33.921333, 12],
	[18.435214, -33.921333, 18.435246, -33.921106, 12],
	[18.435246, -33.921106, 18.435193, -33.920661, 12],
	[18.435193, -33.920661, 18.435112, -33.920451, 12],
	[18.435112, -33.920451, 18.434833, -33.920060, 12],
	[18.434833, -33.920060, 18.434275, -33.919619, 12],
	[18.434275, -33.919619, 18.430864, -33.917393, 12],
	[18.430864, -33.917393, 18.427581, -33.915368, 12],
	[18.427581, -33.915368, 18.426985, -33.915074, 12],
	[18.426985, -33.915074, 18.426384, -33.914882, 12],
	[18.426384, -33.914882, 18.425725, -33.914811, 12],
]
