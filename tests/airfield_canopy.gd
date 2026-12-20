extends SceneTree

const Trees := preload("res://scenery/region/trees.gd")
const Sites := preload("res://scenery/airport/sites.gd")
const Bay := preload("res://scenery/bay.gd")


func _initialize() -> void:
	var trees := Trees.new()
	var sampler := Bay.ReliefSampler.new()
	var cells := {}
	for site in Sites.FIELDS:
		for strip in site.strips:
			for i in 81:
				var p: Vector2 = strip[0].lerp(strip[1], i / 80.0)
				var key := Vector2i(((p + Trees.ORIGIN) / Trees.STEP).floor())
				if key.y < 56:
					cells[key] = true
	var count := 0
	for key in cells:
		var forest = trees.build(key, sampler.height_at)
		if forest == null:
			continue
		for data in forest:
			for i in range(0, data.size(), 16):
				count += 1
				var p := Vector2(data[i+3], data[i+11])
				for site in Sites.FIELDS:
					for strip in site.strips:
						var closest := Geometry2D.get_closest_point_to_segment(p, strip[0], strip[1])
						assert(closest.distance_to(p) > strip[2] * 0.5 + 6.0)
	assert(count > 0)
	print("Trees clear: ", count, " across ", cells.size(), " cells")
	quit()
