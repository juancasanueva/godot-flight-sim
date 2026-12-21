extends Node3D
## A moving window around a bundled region in fixed-scale Mercator.
## Keys are XYZ tile addresses, stored as Vector3i(column, row, zoom).

const Terrain := preload("res://scenery/world/terrain.gd")
const Airfields := preload("res://scenery/airport/airfield_ground.gd")
const Vectors := preload("res://scenery/world/vectors.gd")
const Source := preload("res://scenery/world/source.gd")
const Aerial := preload("res://scenery/world/aerial.gd")
const Trees := preload("res://scenery/region/trees.gd")
const Canopy := preload("res://scenery/world/canopy.gd")
const Streets := preload("res://scenery/world/streets.gd")
const BAY := Rect2i(653, 1580, 5, 7)
const DEM := 12
const DETAIL := 14
const SIDES := ["west", "east", "north", "south"]
const NEIGHBORS := [Vector3i(-1,0,0), Vector3i(1,0,0), Vector3i(0,-1,0), Vector3i(0,1,0)]

var source := Source.new()
var resident := {}
var trees: Trees
var _waiting_cover: Dictionary[Vector3i, Canopy] = {}
var _streets: Dictionary[Vector3i, Streets] = {}
var _groves: Dictionary[Vector3i, Node3D] = {}
var _last_view := Vector3.INF
var _elapsed := 0.0
var _night := 0.0
var _terrain := {}
var _wanted := {}
var _requests := {}
var _pending := {}
var _ready_bytes := {}
var _pages := {}
var _next_lighting := 0
var _material := ShaderMaterial.new()
var _local_tiles: Rect2i
var _origin: Vector2
var _width: float
var _regional: Callable
var _last_focus := []
var _distance_scale := 1.0
var _next_request := 0
var _job: Build
var _task := -1


# A cached or online DEM replaces, rather than covers, a southern fallback.
# Grade its samples before Terrain stitches the border and builds its mesh.
class Approach extends Terrain:
	var corner: Vector2

	func _sample_grid(rgb: PackedByteArray, channels: int) -> void:
		super._sample_grid(rgb, channels)
		var airfields := Airfields.new()
		for zone in airfields.zones:
			var bounds := zone.bounds.grow(300.0)
			if not bounds.intersects(Rect2(corner, Vector2.ONE * STEPS * _step)):
				continue
			var first := Vector2i(((bounds.position - corner) / _step).floor()).max(Vector2i.ZERO)
			var end := Vector2i(((bounds.end - corner) / _step).ceil()).min(Vector2i.ONE * WIDTH)
			for y in range(first.y, end.y):
				for x in range(first.x, end.x):
					var p := corner + Vector2(x, y) * _step
					var weight := Airfields.influence(zone, p, _step)
					var i := y * WIDTH + x
					_heights[i] = lerpf(_heights[i], Airfields.GRADE, weight)


# Only immutable tile data crosses the worker boundary. Build one at a time
# so the next DEM always sees its already-stitched neighbours.
class Build:
	var key: Vector3i
	var tile: Terrain
	var image: Image
	var preview: Image
	var canopy: Canopy
	var routes: Streets
	var stands: Variant
	var arrays := []
	var valid := false

	func photo(data: PackedByteArray, size := 0.0, parent: Terrain = null) -> void:
		image = Aerial.decode(data)
		valid = image != null
		if valid and key.z == DETAIL + Source.PHOTO.z:
			preview = image.duplicate() as Image
			preview.shrink_x2()
			if canopy:
				stands = canopy.build(preview, _sampler(size, parent), key - Source.PHOTO)

	func elevation(data: PackedByteArray, size: float, edges: Dictionary) -> void:
		if not tile:
			tile = Terrain.new()
		valid = tile.build(data, size, edges)
		if valid:
			arrays = tile.arrays

	func _sampler(size: float, parent: Terrain) -> Callable:
		var offset := Vector2(key.x % 4, key.y % 4) * size
		return func(x: float, z: float) -> float:
			return parent.height_at(x + offset.x, z + offset.y)

	func streets(data: PackedByteArray, size: float, parent: Terrain) -> void:
		var sample := _sampler(size, parent)
		var vectors := Vectors.new()
		vectors.grid_step = size * 4.0 / Terrain.STEPS
		vectors.stitched_edge = parent.detail_edge(Vector2i(key.x % 4, key.y % 4))
		valid = vectors.build(data, size, sample)
		arrays = vectors.arrays
		if valid:
			routes = vectors.streets
			canopy = vectors.canopy
			if canopy:
				stands = canopy.build(preview, sample, key)


func _init(origin: Vector2, width: float, regional: Callable, online: bool, local_tiles := BAY) -> void:
	_local_tiles = local_tiles
	_origin = origin
	_width = width
	_regional = regional
	_material.shader = preload("res://scenery/world/architecture.gdshader")
	source.online = online
	source.received.connect(_receive)
	add_child(source)


func _exit_tree() -> void:
	if _task != -1:
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1


func key_at(p: Vector3, zoom: int) -> Vector3i:
	var scale := 4 if zoom == DETAIL else 1
	var cell := Vector2i(((Vector2(p.x,p.z) - _origin) / (_width / scale)).floor())
	cell += _local_tiles.position * scale
	return Vector3i(cell.x, cell.y, zoom)


func _corner(key: Vector3i) -> Vector2:
	var scale := 4 if key.z == DETAIL else 1
	return _origin + Vector2(Vector2i(key.x,key.y) - _local_tiles.position * scale) * (_width / scale)


func _parent(key: Vector3i) -> Vector3i:
	return Vector3i(key.x >> 2, key.y >> 2, DEM)


func _local(key: Vector3i) -> bool:
	return _local_tiles.has_point(Vector2i(key.x, key.y))


func covered(p: Vector3) -> bool:
	var key := key_at(p, DEM)
	return _local(key) or _terrain.has(key) or (_local_tiles == BAY and Airfields.extension(Vector2(p.x, p.z)))


func has_terrain(p: Vector3) -> bool:
	return _terrain.has(key_at(p, DEM))


func _approach(key: Vector3i) -> bool:
	if _local_tiles != BAY or key.y != BAY.end.y * (4 if key.z == DETAIL else 1):
		return false
	var size := _width / (4 if key.z == DETAIL else 1)
	var tile := Rect2(_corner(key), Vector2.ONE * size)
	for patch: Rect2i in Airfields.EXTENSIONS:
		var start := Airfields.FIRST + Vector2(patch.position) * Airfields.PIXEL
		if tile.intersects(Rect2(start, Vector2(patch.size) * Airfields.PIXEL)):
			return true
	return false


func height_at(x: float, z: float) -> float:
	var key := key_at(Vector3(x,0,z), DEM)
	var tile: Terrain = _terrain.get(key)
	if not tile:
		return 0.0
	var offset := Vector2(x,z) - _corner(key)
	return tile.height_at(offset.x, offset.y)


func update(camera: Vector3, aircraft: Vector3, quality: int, distance_scale := 1.0) -> void:
	var focus := [key_at(aircraft, DETAIL), key_at(camera, DETAIL), quality]
	var resized := distance_scale != _distance_scale
	if focus != _last_focus or resized:
		_last_focus = focus
		_distance_scale = distance_scale
		_plan(focus[0], focus[1], quality)
		if resized:
			for key in _streets:
				_streets[key].set_distance_scale(_distance_scale)
		_next_request = 0
	if _task != -1 and WorkerThreadPool.is_task_completed(_task):
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1
		_publish()
		_job = null
	if camera.distance_squared_to(_last_view) > 100.0 * 100.0:
		_last_view = camera
		for key in _groves:
			var grove := _groves[key]
			# Measure to the nearest ground in the cell, so trees on both
			# sides of a boundary stay detailed during a low pass.
			var start := _corner(key)
			var end := start + Vector2.ONE * (_width / 4.0 - 0.1)
			var p := Vector2(camera.x, camera.z).clamp(start, end)
			var ground := Vector3(p.x, height_at(p.x, p.y), p.y)
			trees.detail(grove, camera.distance_to(ground))
	var now := Time.get_ticks_msec()
	if now >= _next_request:
		_request()
		_next_request = now + 100
	if not _job and not _ready_bytes.is_empty():
		for key in _requests:
			if _ready_bytes.has(key):
				_build(key, _ready_bytes[key])
				_ready_bytes.erase(key)
				break


func sync_streets(elapsed: float, wetness: float, night: float) -> void:
	_elapsed = elapsed
	_night = night
	_material.set_shader_parameter("wetness", wetness)
	_material.set_shader_parameter("night", night)
	for key in _streets:
		_streets[key].sync(elapsed, night)


func sync_lighting(ground: ShaderMaterial, facades: ShaderMaterial) -> void:
	# These uniforms track the slow cloud and daylight cycle, not camera motion.
	var now := Time.get_ticks_msec()
	if now < _next_lighting:
		return
	_next_lighting = now + 100
	_material.set_shader_parameter("hour", facades.get_shader_parameter("hour"))
	var field = ground.get_shader_parameter("field")
	var sun = ground.get_shader_parameter("sun")
	var time = ground.get_shader_parameter("cloud_time")
	var front = ground.get_shader_parameter("front_cycle")
	var haze = ground.get_shader_parameter("distance_haze")
	_material.set_shader_parameter("distance_haze", haze)
	for page: Aerial in _pages.values():
		page.material.set_shader_parameter("field", field)
		page.material.set_shader_parameter("sun", sun)
		page.material.set_shader_parameter("cloud_time", time)
		page.material.set_shader_parameter("front_cycle", front)
		page.material.set_shader_parameter("distance_haze", haze)


func _plan(jet: Vector3i, camera: Vector3i, quality: int) -> void:
	_wanted.clear()
	# Scale from the centre of the focus tile to the outer edge. Even the
	# widest detail window (15 tiles across) fits the existing DEM horizon.
	var detail_radius := floori((mini(quality + 1, 2) + 0.5) * _distance_scale)
	var horizon := quality + 2
	# Prioritize ground under the aircraft, then both viewpoints, then the
	# horizon. Never request detail whose DEM is not in the same window.
	for radius in range(maxi(detail_radius, horizon) + 1):
		if radius <= horizon:
			_ring(_parent(jet), radius)
			if camera != jet:
				_ring(_parent(camera), radius)
		if radius <= detail_radius:
			_ring(jet, radius)
			if camera != jet:
				_ring(camera, radius)
	# Pair each layer with its own imagery, in the same near-to-far order.
	_requests.clear()
	var detailed := {}
	for key: Vector3i in _wanted:
		_requests[key] = true
		_requests[key + Source.PHOTO] = true
		if key.z == DETAIL:
			detailed[_parent(key)] = true
	for key in resident.keys():
		if not _wanted.has(key):
			var mesh: Node3D = resident[key]
			if mesh:
				mesh.queue_free()
			resident.erase(key)
			_waiting_cover.erase(key)
			_streets.erase(key)
			_groves.erase(key)
			_terrain.erase(key)
			_pages.erase(key)
	for key in _pages:
		if not detailed.has(key):
			_pages[key].clear_detail()
	for key in _ready_bytes.keys():
		if not _requests.has(key):
			_ready_bytes.erase(key)


func _ring(center: Vector3i, radius: int) -> void:
	for x in range(-radius, radius+1):
		for y in range(-radius, radius+1):
			if maxi(absi(x), absi(y)) != radius:
				continue
			var key := center + Vector3i(x,y,0)
			if key.z == DETAIL and (not _wanted.has(_parent(key)) or _approach(key)):
				continue
			if key.z == DEM and _local(key):
				continue
			if mini(key.x,key.y) >= 0 and maxi(key.x,key.y) < (1 << key.z):
				_wanted[key] = true


func _ground_key(key: Vector3i) -> Vector3i:
	var tile := key - Source.PHOTO if key.z >= Source.PHOTO.z else key
	return tile if tile.z == DEM else _parent(tile)


func _cell(photo: Vector3i) -> Vector2i:
	return Vector2i(-1, -1) if photo.z == DEM + Source.PHOTO.z else Vector2i(photo.x % 4, photo.y % 4)


func _request() -> void:
	var accepted := 0
	var photos := 0
	for active: Vector3i in _pending:
		if active.z >= Source.PHOTO.z:
			photos += 1
	for key: Vector3i in _requests:
		if _pending.size() + _ready_bytes.size() >= Source.MAX_ACTIVE or accepted >= 4:
			break
		if resident.has(key) or _pending.has(key) or _ready_bytes.has(key) or (_job and key == _job.key):
			continue
		var photo := key.z >= Source.PHOTO.z
		var ground := _ground_key(key)
		if key.z != DEM and not _terrain.has(ground):
			continue
		# A slow imagery service must never occupy every connection.
		if photo and (photos >= Source.MAX_ACTIVE - 1 or _pages[ground].has_photo(_cell(key))):
			continue
		_pending[key] = true # A cache hit emits before request_tile returns.
		if source.request_tile(key):
			accepted += 1
			if photo and _pending.has(key):
				photos += 1
		else:
			_pending.erase(key)


func _can_apply(key: Vector3i) -> bool:
	# After a rapid exit/re-entry, an old download or worker can beat the
	# replacement ground mesh. The cached data remains available for retry.
	return _requests.has(key) and (key.z == DEM or _terrain.has(_ground_key(key)))


func _receive(key: Vector3i, data: PackedByteArray) -> void:
	_pending.erase(key)
	if _can_apply(key) and not data.is_empty():
		_ready_bytes[key] = data


func _build(key: Vector3i, data: PackedByteArray) -> void:
	_job = Build.new()
	_job.key = key
	if key.z >= Source.PHOTO.z:
		_job.canopy = _waiting_cover.get(key - Source.PHOTO)
		_task = WorkerThreadPool.add_task(_job.photo.bind(data, _width / 4, _terrain[_ground_key(key)]))
	elif key.z == DEM:
		if _approach(key):
			var approach := Approach.new()
			approach.corner = _corner(key)
			_job.tile = approach
		_task = WorkerThreadPool.add_task(_job.elevation.bind(data, _width, _edges(key)))
	else:
		_job.preview = _pages[_parent(key)].previews.get(_cell(key))
		_task = WorkerThreadPool.add_task(_job.streets.bind(data, _width / 4, _terrain[_parent(key)]))


func _edges(key: Vector3i) -> Dictionary:
	var edges := {}
	for i in 4:
		var neighbor: Terrain = _terrain.get(key + NEIGHBORS[i])
		if neighbor:
			edges[SIDES[i]] = neighbor.edge(SIDES[i ^ 1])
	# Local edges take precedence at corners, even over loaded tiles.
	for i in 4:
		if not _local(key + NEIGHBORS[i]):
			continue
		var samples := PackedFloat32Array()
		for j in Terrain.PIXELS + 1:
			var t := float(j) / Terrain.PIXELS
			var uv := Vector2(i,t) if i < 2 else Vector2(t,i-2)
			var p := _corner(key) + uv * _width
			samples.append(_regional.call(p.x,p.y))
		edges[SIDES[i]] = samples
	# A diagonal can arrive before either edge neighbour. Its shared
	# endpoint must already agree when the missing tiles bridge the gap.
	for x in 2:
		for z in 2:
			var diagonal := key + Vector3i(x*2-1,z*2-1,0)
			var corner := z * 2 + x
			if _local(diagonal):
				var p := _corner(key) + Vector2(x,z) * _width
				edges[corner] = _regional.call(p.x,p.y)
			elif _terrain.has(diagonal):
				var neighbor: Terrain = _terrain[diagonal]
				edges[corner] = neighbor.edge(SIDES[1-x])[(1-z) * Terrain.STEPS]
	return edges


func _publish() -> void:
	var key := _job.key
	if not _can_apply(key):
		return
	if not _job.valid:
		source.invalidate(key)
		return
	if _job.image:
		var page: Aerial = _pages[_ground_key(key)]
		var cell := _cell(key)
		page.apply(_job.image, cell)
		if _job.preview and page.has_photo(cell):
			page.previews[cell] = _job.preview
			var vector := key - Source.PHOTO
			# The original tile may have left the window during photo decode.
			if _job.canopy and _waiting_cover.get(vector) == _job.canopy:
				_waiting_cover.erase(vector)
				_plant(vector)
		return
	if _job.tile:
		_terrain[key] = _job.tile
		var page := Aerial.new(_width)
		# Match resident terrain before the mesh is visible, even between
		# the 100 ms lighting ticks. The shared facades hold the last tint.
		page.material.set_shader_parameter("distance_haze", _material.get_shader_parameter("distance_haze"))
		_pages[key] = page
	# A forest can have no roads or buildings. Its root still owns the
	# vegetation and may be enriched by a later aerial tile.
	var instance: Node3D
	if _job.arrays.is_empty():
		instance = Node3D.new()
	else:
		var surface := ArrayMesh.new()
		surface.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, _job.arrays)
		var mesh := MeshInstance3D.new()
		mesh.mesh = surface
		mesh.material_override = _pages[key].material if _job.tile else _material
		mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		instance = mesh
	var p := _corner(key)
	instance.position = Vector3(p.x,0,p.y)
	add_child(instance)
	resident[key] = instance
	if _job.routes:
		_job.routes.mount(instance, _distance_scale)
		_job.routes.sync(_elapsed, _night)
		_streets[key] = _job.routes
	if _job.canopy:
		if not _job.preview:
			_waiting_cover[key] = _job.canopy
		_plant(key)


func _plant(key: Vector3i) -> void:
	if _groves.has(key):
		_groves[key].free()
		_groves.erase(key)
	if not _job.stands:
		return
	if not trees:
		trees = Trees.new()
	var grove := Node3D.new()
	grove.name = "Trees"
	resident[key].add_child(grove)
	trees.mount(grove, _job.stands)
	_groves[key] = grove
	_last_view = Vector3.INF
