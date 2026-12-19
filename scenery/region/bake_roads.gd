extends SceneTree
## Export existing street/deck footprints first, then wrap the offline cell data.
const SPAN := 1280 * 30.19036
const ORIGIN := Vector2(0.293824, 0.508361092) * SPAN


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 2 or args[0] not in ["mask", "pack"]:
		printerr("Usage: bake_roads.gd -- mask <mask.csv> | pack <routes.bin>")
		quit(2)
		return
	if args[0] == "mask":
		_mask(FileAccess.open(args[1], FileAccess.WRITE))
		quit()
		return
	var file := FileAccess.open(args[1], FileAccess.READ)
	var cells := {}
	while file.get_position() < file.get_length():
		var key := Vector2i(file.get_32(), file.get_32())
		cells[key] = file.get_buffer(file.get_32()).to_vector2_array()
	var data := Resource.new()
	data.set_meta("cells", cells)
	quit(ResourceSaver.save(data, "res://scenery/region/roads.res", ResourceSaver.FLAG_COMPRESS))


func _mask(file: FileAccess) -> void:
	var blocks := preload("res://scenery/buildings/districts/blocks.gd").new()
	blocks._streets(false)
	for batch in blocks._batches["Street"].values():
		var poses: Array[Transform3D] = batch.poses
		for pose in poses:
			var a := pose.origin - pose.basis.z * 0.5
			var b := pose.origin + pose.basis.z * 0.5
			file.store_csv_line([a.x, a.z, b.x, b.z, 10.0])
	for airport in [true, false]:
		var deck := preload("res://scenery/terrain/freeways.gd").new()
		var offset := Vector2(36, 80) if airport else Vector2(32, 42)
		deck._origin = offset * SPAN / 80 - ORIGIN
		deck._scale = SPAN / 80 * 12 / 1024
		deck._surface.begin(Mesh.PRIMITIVE_TRIANGLES)
		if airport:
			deck._airport()
		else:
			deck._downtown()
		for lane in deck._lanes:
			file.store_csv_line([lane.x, lane.z, lane.x, lane.z, lane.w + 4.0])
