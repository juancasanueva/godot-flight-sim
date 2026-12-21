extends "res://scenery/nyc/terrain/city.gd"
## Same survey, collision and worker pipeline, with the Paris frame and pack.

const Paris := preload("res://scenery/paris/geo.gd")
const Cover := preload("res://scenery/world/canopy.gd").Cover
const Clearance := preload("res://scenery/paris/airports/clearance.gd")


func _init() -> void:
	super(Paris, "res://scenery/paris/terrain/", "central.jpg", Rect2i(44, 52, 32, 24))


func _ready() -> void:
	super()
	facades.set_shader_parameter("paris", true)
	# Don't change the cached district resources when returning to Paris.
	_survey = _survey.duplicate()
	_survey.merge(load(_pack + "south.res").get_meta("cells"))
	var crowns: Dictionary = load(_pack + "groves.res").get_meta("crowns")
	for cell in crowns:
		var records: Array = _survey[cell].duplicate()
		var mask: PackedByteArray = records[2].duplicate()
		for i in crowns[cell]:
			if mask[i] != Cover.BLOCKED:
				mask[i] = Cover.WOOD
		records[2] = mask
		_survey[cell] = records
	Clearance.apply(self)


func set_world_mode(mode: int) -> void:
	super(mode)
	if stream:
		stream.source.french_ortho = true
		stream._material.set_shader_parameter("paris", true)


func contact(p: Vector3) -> bool:
	if p.y < 104:
		var local := Vector2(p.x, p.z) - Paris.project(2.56762, 49.0041)
		if Rect2(-3500, -1700, 6200, 2200).has_point(local):
			for box in preload("res://models/paris/cdg_bounds.json").data:
				if p.y > 4 + box[4]:
					continue
				var offset := (local - Vector2(box[0], box[1])).rotated(-box[5]).abs()
				if offset.x < box[2] * 0.5 and offset.y < box[3] * 0.5:
					return true
	return super(p)
