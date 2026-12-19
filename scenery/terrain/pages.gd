extends RefCounted
## Admit one compressed page per frame. The wide mosaics stay bound while
## travelling, at altitude, and wherever local detail is unavailable.

const SIZE := 1932.183 # four zoom-16 tiles
const EMPTY := Vector2(-1, -1)
const DIRECT := 8
const COLUMNS := 20
const ROWS := 28

var _materials: Array[ShaderMaterial]
var _centers: Dictionary[Vector2, String]
var _resident := [EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY]
var _pending: Array[Vector2] = []
var _previous := Vector3.INF
var _quality := -1
var _distance_scale := 1.0
var _origin: Vector2
var _far_pages: TextureLayered
var _grid := PackedVector2Array()


func setup(bay: Node3D, south: ShaderMaterial) -> void:
	_materials = [bay.ground, south]
	_origin = bay.ORIGIN
	var files := ResourceLoader.list_directory("res://scenery/terrain/cache/")
	files.sort()
	for path in files:
		if not path.ends_with(".jpg"):
			continue
		var offsets := path.get_basename().split("_")
		var tiles := Vector2(int(offsets[0]), int(offsets[1]))
		var center: Vector2 = (tiles + Vector2(2, 2)) * (SIZE / 4) - bay.ORIGIN
		_centers[center] = "res://scenery/terrain/cache/" + path


func _nearest(camera: Vector3, quality: int, distance_scale: float) -> void:
	_previous = camera
	_quality = quality
	_distance_scale = distance_scale
	var wanted: Array[Vector2] = []
	var range_m: float = [2000, 3500, 4800][quality] * distance_scale
	var capacity := ceili((2 << quality) * distance_scale * distance_scale)
	var position := Vector2(camera.x, camera.z)
	var distances := {}
	for center in _centers:
		var distance := position.distance_squared_to(center) + camera.y * camera.y
		if distance < range_m * range_m:
			wanted.append(center)
			distances[center] = distance
	wanted.sort_custom(func(a, b): return distances[a] < distances[b])
	wanted.resize(mini(capacity, wanted.size()))
	for material in _materials:
		material.set_shader_parameter("page_reach", range_m)
		material.set_shader_parameter("extra_pages", capacity > 4)
	if _resident.size() != maxi(DIRECT, capacity) or wanted.is_empty():
		_release_far()
		_resident.resize(maxi(DIRECT, capacity))
		for i in range(DIRECT, _resident.size()):
			_resident[i] = EMPTY
	for i in DIRECT:
		if _resident[i] != EMPTY and (i >= capacity or not wanted.has(_resident[i])):
			_set_page(i, EMPTY, null)
	var changed := false
	for i in range(DIRECT, _resident.size()):
		if _resident[i] != EMPTY and not wanted.has(_resident[i]):
			_map_layer(_resident[i], 0)
			_resident[i] = EMPTY
			changed = true
	if changed:
		_publish_grid()
	_pending.clear()
	for center in wanted:
		if not _resident.has(center):
			_pending.append(center)


func update(camera: Vector3, quality: int, distance_scale: float = 1.0) -> void:
	for material in _materials:
		material.set_shader_parameter("page_camera", camera)
	if quality != _quality or distance_scale != _distance_scale or camera.distance_squared_to(_previous) > 80 * 80:
		_nearest(camera, quality, distance_scale)
	if _pending.is_empty():
		return
	var center: Vector2 = _pending.pop_front()
	var page := load(_centers[center]) as Texture2D
	if not page:
		_centers.erase(center)
		_previous = Vector3.INF
		return
	var index := _resident.find(EMPTY)
	if index < DIRECT:
		_set_page(index, center, page)
	else:
		_set_far(index, center, page)


func _set_page(index: int, center: Vector2, page: Texture2D) -> void:
	_resident[index] = center
	for material in _materials:
		material.set_shader_parameter("page_%d" % index, page)
		material.set_shader_parameter("center_%d" % index, center if page else Vector2.ONE * 100000)


func _set_far(index: int, center: Vector2, page: Texture2D) -> void:
	var first := not _far_pages
	# Balanced at 1.5x only needs a ninth slot, but Texture2DArrayRD
	# requires at least two layers even if only one is sampled.
	var layers := maxi(2, _resident.size() - DIRECT)
	if RenderingServer.get_rendering_device():
		if first:
			_far_pages = PageArray.new()
		# Bind the resources themselves so a camera cut cannot free either
		# texture while this command is queued on the rendering thread.
		RenderingServer.call_on_render_thread(PageArray.copy.bind(_far_pages, page, index - DIRECT, layers))
	elif not _upload_image(page, index - DIRECT, layers):
		return
	if first:
		_grid.resize(COLUMNS * ROWS)
		for material in _materials:
			material.set_shader_parameter("far_pages", _far_pages)
			material.set_shader_parameter("page_origin", _origin)
			material.set_shader_parameter("has_far_pages", true)
	_resident[index] = center
	_map_layer(center, index - DIRECT + 1)
	_publish_grid()


func _upload_image(page: Texture2D, layer: int, capacity: int) -> bool:
	# Headless and compatibility renderers have no RenderingDevice.
	var image := page.get_image()
	if not image:
		return false
	if not _far_pages:
		var layers: Array[Image] = []
		layers.resize(capacity)
		layers.fill(image)
		var pages := Texture2DArray.new()
		if pages.create_from_images(layers) != OK:
			return false
		_far_pages = pages
	else:
		_far_pages.update_layer(image, layer)
	return true


func _map_layer(center: Vector2, entry: int) -> void:
	# The peninsula has pages offset by half a row. Store both possible
	# starts per grid cell, using zero for a missing page.
	var start := (center + _origin) / SIZE - Vector2.ONE * 0.5
	var row := roundi(start.y * 2)
	_grid[(row >> 1) * COLUMNS + roundi(start.x)][row & 1] = entry


func _publish_grid() -> void:
	for material in _materials:
		material.set_shader_parameter("far_grid", _grid)


func _release_far() -> void:
	if not _far_pages:
		return
	_far_pages = null
	_grid.clear()
	for material in _materials:
		material.set_shader_parameter("has_far_pages", false)
		material.set_shader_parameter("far_pages", null)
		material.set_shader_parameter("far_grid", null)


# Copy the imported compressed mip chain directly on the GPU. Reading it
# back with get_image() would stall the renderer for every cache miss.
class PageArray extends Texture2DArrayRD:
	static func copy(target: PageArray, page: Texture2D, layer: int, capacity: int) -> void:
		var rd := RenderingServer.get_rendering_device()
		var source := RenderingServer.texture_get_rd_texture(page.get_rid())
		var format := rd.texture_get_format(source)
		if not target.texture_rd_rid.is_valid():
			format.texture_type = RenderingDevice.TEXTURE_TYPE_2D_ARRAY
			format.array_layers = capacity
			format.usage_bits |= RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT
			target.texture_rd_rid = rd.texture_create(format, RDTextureView.new())
		for mip in format.mipmaps:
			var size := Vector3(format.width >> mip, format.height >> mip, 1)
			rd.texture_copy(source, target.texture_rd_rid, Vector3.ZERO, Vector3.ZERO, size,
				mip, mip, 0, layer)


	func _notification(what: int) -> void:
		if what == NOTIFICATION_PREDELETE and texture_rd_rid.is_valid():
			# Texture2DArrayRD wraps but doesn't own the underlying RD allocation.
			var rid := texture_rd_rid
			texture_rd_rid = RID()
			var rd := RenderingServer.get_rendering_device()
			RenderingServer.call_on_render_thread(rd.free_rid.bind(rid))
