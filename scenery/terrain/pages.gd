extends RefCounted
## Admit one compressed page per frame. The wide mosaics stay bound while
## travelling, at altitude, and wherever local detail is unavailable.

const SIZE := 1932.183 # four zoom-16 tiles
const EMPTY := Vector2(-1, -1)

var _materials: Array[ShaderMaterial]
var _centers: Dictionary[Vector2, String]
var _resident := [EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY]
var _wanted: Array[Vector2] = []
var _previous := Vector3.INF
var _quality := -1


func setup(bay: Node3D, south: ShaderMaterial) -> void:
	_materials = [bay.ground, south]
	var files := ResourceLoader.list_directory("res://scenery/terrain/cache/")
	files.sort()
	for path in files:
		if not path.ends_with(".jpg"):
			continue
		var offsets := path.get_basename().split("_")
		var tiles := Vector2(int(offsets[0]), int(offsets[1]))
		var center: Vector2 = (tiles + Vector2(2, 2)) * (SIZE / 4) - bay.ORIGIN
		_centers[center] = "res://scenery/terrain/cache/" + path


func _nearest(camera: Vector3, quality: int) -> void:
	_previous = camera
	_quality = quality
	_wanted.clear()
	var range_m: float = [2000, 3500, 4800][quality]
	var position := Vector2(camera.x, camera.z)
	var distances := {}
	for center in _centers:
		var distance := position.distance_squared_to(center) + camera.y * camera.y
		if distance < range_m * range_m:
			_wanted.append(center)
			distances[center] = distance
	_wanted.sort_custom(func(a, b): return distances[a] < distances[b])
	_wanted.resize(mini(2 << quality, _wanted.size()))
	for material in _materials:
		material.set_shader_parameter("page_reach", range_m)
		material.set_shader_parameter("extra_pages", quality == 2)
	for i in _resident.size():
		if _resident[i] != EMPTY and (i >= (2 << quality) or not _wanted.has(_resident[i])):
			_set_page(i, EMPTY, null)


func update(camera: Vector3, quality: int) -> void:
	for material in _materials:
		material.set_shader_parameter("page_camera", camera)
	if quality != _quality or camera.distance_squared_to(_previous) > 80 * 80:
		_nearest(camera, quality)
	for center in _wanted:
		if not _resident.has(center):
			var page := load(_centers[center]) as Texture2D
			if page:
				_set_page(_resident.find(EMPTY), center, page)
			else:
				_centers.erase(center)
				_previous = Vector3.INF
			break


func _set_page(index: int, center: Vector2, page: Texture2D) -> void:
	_resident[index] = center
	for material in _materials:
		material.set_shader_parameter("page_%d" % index, page)
		material.set_shader_parameter("center_%d" % index, center if page else Vector2.ONE * 100000)
