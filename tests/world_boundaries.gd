extends SceneTree

const Bay := preload("res://scenery/bay.gd")
const Stream := preload("res://scenery/world/stream.gd")
const Cache := preload("res://scenery/world/cache.gd")
const Preferences := preload("res://flight/settings/preferences.gd")
const WIDTH := 256 * Bay.PIXEL
const ORIGIN := Vector2.ONE * (Bay.PIXEL * .5) - Bay.ORIGIN
const NORTH := Vector3i(660, 1581, 12)
const SOUTH := Vector3i(661, 1582, 12)
const EAST := Vector3i(661, 1581, 12)
const DETAIL := Vector3i(2641, 6325, 14)
var failed := false

func _initialize() -> void:
	_run.call_deferred()

func check(ok: bool, label: String) -> void:
	if not ok:
		failed = true
		push_error(label)

func png(metres: int) -> PackedByteArray:
	var image := Image.create_empty(256,256,false,Image.FORMAT_RGB8)
	image.fill(Color8(128,metres,0))
	return image.save_png_to_buffer()

func point(x: float, z: float) -> Vector3:
	return Vector3(ORIGIN.x + WIDTH*x, 900, ORIGIN.y + WIDTH*z)

func _run() -> void:
	var prefs := Preferences.new()
	var bay := Bay.new()
	check(not bay.stream and prefs.values[prefs.WORLD] == 0, "Default regional mode")
	prefs.free()
	var samples := []
	for i in 35:
		var p := point(i%5 + .37, floori(i/5.0) + .61)
		samples.append(bay.height_at(p.x, p.z))
	bay.set_world_mode(1)
	var s := bay.stream
	var location := "user://world-boundaries-%d" % Time.get_ticks_usec()
	s.source._cache = Cache.new(location)
	check(not s.source.online, "Cache only")
	for i in 35:
		var p := point(i%5 + .37, floori(i/5.0) + .61)
		check(s.covered(p) and samples[i] == bay.height_at(p.x,p.z), "Preserve regional terrain including SFO")
		s.update(p,p,2)
		for tile in s._wanted:
			var key: Vector3i = tile if tile.z == 12 else s._parent(tile)
			check(not Rect2i(653,1580,5,7).has_point(Vector2i(key.x,key.y)), "No overlay on bundled tiles")
	bay.set_world_mode(0)
	s = Stream.new(ORIGIN, WIDTH, bay._regional_height, false)
	root.add_child(s)
	var disk := Cache.new(location)
	disk.store(NORTH, png(115))
	disk.store(SOUTH, png(128))
	disk.store(EAST, png(117))
	# Closed clockwise square, 8 m fallback building height, extent 100.
	var layer := PackedByteArray([10,8]) + "building".to_ascii_buffer()
	layer += PackedByteArray([18,15,24,3,34,11,9,20,20,26,40,0,0,40,39,0,15,40,100,120,2])
	var payload := PackedByteArray([26, layer.size()]) + layer
	# Service road from (40,40) to (60,40), well outside the square.
	var roads := PackedByteArray([10,14]) + "transportation".to_ascii_buffer()
	roads += PackedByteArray([18,14,18,2,0,0,24,2,34,6,9,80,80,10,40,0,26,5]) + "class".to_ascii_buffer()
	roads += PackedByteArray([34,9,10,7]) + "service".to_ascii_buffer() + PackedByteArray([40,100,120,2])
	disk.store(DETAIL,payload + PackedByteArray([26,roads.size()]) + roads)
	s.source._cache = Cache.new(location)
	var focus := point(7.36,1.36)
	var remote := point(160,150)
	check(s.key_at(focus,14) == DETAIL, "Vector projection")
	s.update(focus,focus,1)
	check(s._task != -1, "Cache hit started a worker")
	s.update(remote,remote,1)
	s.source.received.emit(EAST, png(112))
	for i in 60:
		await process_frame
		s.update(remote,remote,1)
		if s._task == -1:
			break
	check(s.resident.is_empty() and s._ready_bytes.is_empty(), "Reject stale response and worker output")
	# Delay east tile until both diagonal neighbours have arrived.
	s.source._retry_at[EAST] = Time.get_ticks_msec()+30000
	s.update(focus,remote,2)
	check(s._wanted.size() == 200, "Bounded dual viewpoint window")
	# A flight can return to the window before a previous request completes.
	# Its bytes are on disk, but cannot be applied before the DEM is rebuilt.
	var old_photo := Vector3i(EAST.x, EAST.y, 112)
	s.source.received.emit(old_photo, png(115))
	check(not s._ready_bytes.has(old_photo), "Do not schedule imagery without its parent")
	s.update(focus,focus,1)
	for i in 500:
		await process_frame
		s.update(focus,focus,1)
		if s.resident.has(SOUTH) and s.resident.has(DETAIL):
			break
	check(s.resident.has(DETAIL) and s.resident.has(SOUTH), "Reload disk and build vectors")
	if s.resident.has(DETAIL):
		var block: MeshInstance3D = s.resident[DETAIL]
		check(absf(block.mesh.get_aabb().end.y - 123) < .01, "Placed roof on the parent DEM")
		check(block.mesh.get_aabb().end.x > WIDTH * .14, "Service road reaches beyond building")
	s.source._retry_at.erase(EAST)
	for i in 200:
		await process_frame
		s.update(focus,focus,1)
		if s.resident.has(EAST):
			break
	check(s.resident.has(EAST), "Late neighbour is loaded")
	if s.resident.has(EAST):
		check(s._terrain[NORTH].edge("east") == s._terrain[EAST].edge("west"), "Diagonal arrivals preserve whole east-west edge")
		check(s._terrain[SOUTH].edge("north") == s._terrain[EAST].edge("south"), "Diagonal arrivals preserve whole north-south edge")
	s.free()
	bay.free()
	await process_frame
	print("World boundaries: ", "FAILED" if failed else "OK")
	quit(int(failed))
