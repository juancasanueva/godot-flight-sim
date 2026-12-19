extends Node3D
## The packaged Bay stays independent of network mode and the user's tile cache.
## One CPU job at a time; only the main thread builds and publishes GPU resources.

const Blocks := preload("res://scenery/region/blocks.gd")
const Roads := preload("res://scenery/region/roads.gd")
const Trees := preload("res://scenery/region/trees.gd")
const BOUNDS := Rect2i(0, 0, 40, 56)

var _blocks := Blocks.new()
var _roads := Roads.new()
var _trees := Trees.new()
var _wanted: Dictionary[Vector2i, float] = {}
var _resident: Dictionary[Vector2i, Node3D] = {}
var _queue: Array[Vector2i] = []
var _previous := Vector3.INF
var _quality := -1
var _job: Job
var _task := -1


class Job:
	var cell: Vector2i
	var buildings: Variant
	var pavement: Variant
	var canopy: Variant

	func build(blocks: Blocks, roads: Roads, trees: Trees, height_at: Callable) -> void:
		buildings = blocks.build(cell, height_at)
		pavement = roads.build(cell, height_at)
		canopy = trees.build(cell, height_at)


func _init() -> void:
	name = "Region"


func sync(elapsed: float, wetness: float, night: float, hour: float) -> void:
	_blocks.light(night, hour)
	_roads.sync(elapsed, night, wetness)


func _exit_tree() -> void:
	if _task != -1:
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1
		_job = null


func update(camera: Vector3, quality: int, height_at: Callable) -> void:
	if quality != _quality or camera.distance_squared_to(_previous) > 140 * 140:
		_plan(camera, quality)
	if _task != -1:
		if not WorkerThreadPool.is_task_completed(_task):
			return
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1
		# A replay cut, teleport or preset change can invalidate a pending build.
		if _wanted.has(_job.cell):
			_mount(_job)
		_job = null
	if not _queue.is_empty():
		_job = Job.new()
		_job.cell = _queue.pop_front()
		_task = WorkerThreadPool.add_task(_job.build.bind(_blocks, _roads, _trees, height_at))


func _plan(camera: Vector3, quality: int) -> void:
	_previous = camera
	_quality = quality
	_queue.clear()
	_wanted.clear()
	var map := (Vector2(camera.x, camera.z) + Trees.ORIGIN) / Trees.STEP
	var center := Vector2i(map.floor())
	var radius := 2 + quality
	var reach := (radius + 0.5) * Trees.STEP
	for z in range(center.y - radius, center.y + radius + 1):
		for x in range(center.x - radius, center.x + radius + 1):
			var cell := Vector2i(x, z)
			if not BOUNDS.has_point(cell):
				continue
			var horizontal := map.distance_to(Vector2(cell) + Vector2.ONE * .5) * Trees.STEP
			var distance := Vector2(horizontal, camera.y).length()
			if distance > reach:
				continue
			_wanted[cell] = distance
			if _resident.has(cell):
				_detail(_resident[cell], distance)
			elif not _job or _job.cell != cell:
				_queue.append(cell)
	_queue.sort_custom(func(a, b): return _wanted[a] < _wanted[b])
	for cell in _resident.keys():
		if not _wanted.has(cell):
			_resident[cell].free()
			_resident.erase(cell)


func _mount(job: Job) -> void:
	var tile := Node3D.new()
	tile.name = "Cell_%d_%d" % [job.cell.x, job.cell.y]
	if job.buildings != null:
		_blocks.mount(tile, job.buildings)
	if job.pavement != null:
		_roads.mount(tile, job.pavement)
	if job.canopy != null:
		var forest := Node3D.new()
		forest.name = "Trees"
		tile.add_child(forest)
		_trees.mount(forest, job.canopy)
	_detail(tile, _wanted[job.cell])
	_resident[job.cell] = tile
	add_child(tile)


func _detail(tile: Node3D, distance: float) -> void:
	var forest := tile.get_node_or_null("Trees")
	if forest:
		_trees.detail(forest, distance)
	var buildings := tile.get_node_or_null("Buildings")
	if buildings:
		buildings.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if distance < 1800 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
