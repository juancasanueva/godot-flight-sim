extends SceneTree

const Blocks := preload("res://scenery/buildings/districts/blocks.gd")


func _initialize() -> void:
	var initial := Blocks.new()
	var split := Blocks.new()
	initial._streets(false)
	split._streets()
	var junctions: Dictionary = preload("res://scenery/region/junctions.res").get_meta("cuts")
	var openings := 0
	var streets := {}
	for batch in split._batches.Street.values():
		for pose: Transform3D in batch.poses:
			for p in [pose.origin - pose.basis.z / 2, pose.origin + pose.basis.z / 2]:
				var point := Vector2(p.x, p.z)
				var key := Vector2i(point.round())
				if not streets.has(key):
					streets[key] = []
				streets[key].append(point)
	for batch in initial._batches.Street.values():
		for pose: Transform3D in batch.poses:
			var center := Vector2(pose.origin.x, pose.origin.z)
			if not Rect2(5000, 2200, 2500, 2500).has_point(center):
				continue
			var axis := Vector2(pose.basis.z.x, pose.basis.z.z)
			for offset: float in junctions.get(center, []):
				var crossing := center - axis / 2 + axis.normalized() * offset
				var key := Vector2i(crossing.round())
				var matched := 0
				for x in range(-1, 2):
					for y in range(-1, 2):
						for p in streets.get(key + Vector2i(x, y), []):
							if crossing.distance_to(p) < .02:
								matched += 1
				assert(matched >= 2)
				openings += 1
	print(openings, " downtown curb cuts matched to both edges")
	assert(openings > 40)
	quit()
