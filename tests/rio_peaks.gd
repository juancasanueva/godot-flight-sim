extends SceneTree
## Surveyed summits, sheer walls and one surface shared by mesh and contact.
const City := preload("res://scenery/rio/terrain/city.gd")
const Geo := preload("res://scenery/rio/geo.gd")
const Peaks := preload("res://scenery/rio/terrain/peaks.gd")
const Reserves := preload("res://scenery/rio/landmarks/reserves.gd")
var failed := false


func _initialize() -> void:
	_run.call_deferred()


func check(ok: bool, message: String) -> void:
	if not ok:
		failed = true
		push_error(message)


func _run() -> void:
	var city := City.new()
	root.add_child(city)
	for peak in [["Pão de Açúcar", -43.1564, -22.9495, 392], ["Corcovado", -43.2107, -22.95185, 710],
			["Pedra da Gávea", -43.2840, -22.99865, 842], ["Irmão Maior", -43.23966, -22.99077, 539],
			["Pico da Tijuca", -43.28671, -22.944, 1021], ["Morro de São João", -43.18465, -22.96153, 242]]:
		check(absf(_highest(city, Geo.project(peak[1], peak[2]), 60.0) - peak[3]) < 12.0, "%s summit" % peak[0])
	# The hole in the survey stood 330 m below its surroundings.
	var gap := Peaks._texel(-43.28566, -23.00090) * Peaks.STEP + Geo.BOUNDS.position
	check(city.height_at(gap.x, gap.y) > 480.0, "No canyon through Pedra da Gávea")
	for wall in [["Sugarloaf", -43.1564, -22.9495, Vector2(0, 1), 100, 176, 190], ["Corcovado", -43.2111, -22.9517, Vector2(0, 1), 90, 170, 150]]:
		var top := Geo.project(wall[1], wall[2])
		var a: Vector2 = top + wall[3] * wall[4]
		var b: Vector2 = top + wall[3] * wall[5]
		check(city.height_at(a.x, a.y) - city.height_at(b.x, b.y) > wall[6], "%s south wall" % wall[0])
	_check_seams(city)
	for site in Reserves.SITES:
		var p := Geo.project(site[0], site[1])
		for i in 8:
			var q := p + Vector2.from_angle(i * TAU / 8) * 11.0
			check(absf(city.height_at(p.x, p.y) - city.height_at(q.x, q.y)) < 13.0, "Level station pad %s" % [site])
	_check_forest(city)
	city.free()
	quit(int(failed))


func _highest(city: City, p: Vector2, reach: float) -> float:
	var top := 0.0
	for y in range(-reach, reach + 1, 6):
		for x in range(-reach, reach + 1, 6):
			top = maxf(top, city.height_at(p.x + x, p.y + y))
	return top


# The insets must meet the ordinary terrain mesh without a step.
func _check_seams(city: City) -> void:
	for corner in Peaks.INSETS:
		var worst := 0.0
		for i in Peaks.EXTENT.x * 2:
			for y in [0.0, float(Peaks.EXTENT.y)]:
				var node := Vector2(corner) + Vector2(i * 0.5, y)
				var p := Geo.BOUNDS.position + node * Peaks.STEP
				var inner := p + Vector2(0, 0.02 if y == 0.0 else -0.02)
				worst = maxf(worst, absf(city._heights.sample(inner.x, inner.y) - maxf(0, Peaks._facet(city._heights.image, node))))
		check(worst < 0.2, "Inset seam %s: %.2f m" % [corner, worst])


func _check_forest(city: City) -> void:
	var key := Vector2i(13, 13)
	var block := city._new_block(key)
	block.build_tile(city._survey[key], city._heights)
	var counts := PackedInt32Array()
	var sheer := 0
	for batch: PackedFloat32Array in block.stands:
		counts.append(batch.size() >> 4)
		for i in range(0, batch.size(), 16):
			var p := block.origin + Vector2(batch[i + 3], batch[i + 11])
			check(is_equal_approx(maxf(0, batch[i + 7]), city.height_at(p.x, p.y)), "Rooted tree") if i % 1600 == 0 else null
			var rise := Vector2(city.height_at(p.x + 7, p.y) - city.height_at(p.x - 7, p.y),
					city.height_at(p.x, p.y + 7) - city.height_at(p.x, p.y - 7)).length()
			sheer += int(rise > 14.0 * 2.4)
	check(counts[0] > 5000 and counts[1] > 500 and counts[2] > 100, "Crowns, emergents and palms: %s" % [counts])
	check(sheer == 0, "%d trees on sheer granite" % sheer)
	var grove := Node3D.new()
	root.add_child(grove)
	city._trees.mount(grove, block.stands)
	var mounted := 0
	for batch in grove.get_children():
		mounted += batch.multimesh.instance_count
	check(mounted == counts[0] + counts[1] + counts[2], "Every tree belongs to one plot")
	grove.free()
