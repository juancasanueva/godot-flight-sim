extends RefCounted
## Bake only. The 35 m elevation model rounds Rio's granite domes into cones.
## Restore the mapped summits, then sculpt the four landmark massifs at 6 m.

const Rio := preload("res://scenery/rio/geo.gd")
const SUMMITS := preload("res://scenery/rio/terrain/peaks.json")
const STEP := Rio.WIDTH / 256.0
# Inset corners on the terrain grid. Every inset has the same extent.
const INSETS := [Vector2i(984, 848), Vector2i(832, 856), Vector2i(620, 999), Vector2i(746, 978)]
const EXTENT := Vector2i(52, 44)
const FINE := 6
const REACH := 1.35
# Degrees, summit, half axes, heading, then the shape of the wall: a high
# first exponent flattens the top, a low second one steepens the sides.
const DOMES := [
	[-43.15640, -22.94950, 392.0, 268.0, 186.0, 8.0, 1.9, 0.80], # Pão de Açúcar
	[-43.21110, -22.95170, 706.0, 235.0, 172.0, 0.0, 1.9, 0.74], # Corcovado
	[-43.28400, -22.99865, 842.0, 165.0, 190.0, 12.0, 4.2, 0.50], # Pedra da Gávea
	[-43.23966, -22.99077, 539.0, 185.0, 150.0, 30.0, 2.0, 0.70], # Irmão Maior
	[-43.23830, -22.98905, 439.0, 120.0, 105.0, 0.0, 2.0, 0.66], # Irmão Menor
]
# Relief that must stay flat: the statue and the cable car stations.
const PADS := [[-43.21049, -22.95191, 17.0], [-43.156643, -22.949537, 19.0],
	[-43.163578, -22.951117, 19.0], [-43.165024, -22.951675, 19.0], [-43.166943, -22.955702, 19.0]]


static func _height(image: Image, x: int, y: int) -> float:
	var c := image.get_pixel(clampi(x, 0, image.get_width() - 1), clampi(y, 0, image.get_height() - 1))
	return (c.r8 * 256 + c.g8) / 16.0 - 16.0


static func _store(image: Image, x: int, y: int, h: float) -> void:
	var code := roundi((h + 16.0) * 16.0)
	var c := image.get_pixel(x, y)
	image.set_pixel(x, y, Color8(code >> 8, code & 255, c.b8, c.a8))


# Grid position with texel centres on whole numbers.
static func _texel(lon: float, lat: float) -> Vector2:
	return (Rio.project(lon, lat) - Rio.BOUNDS.position) / STEP - Vector2.ONE * 0.5


static func restore(image: Image) -> void:
	_bridge_void(image)
	for peak: Array in SUMMITS.data:
		_raise(image, _texel(peak[2], peak[3]), peak[1])
	var source := image.duplicate() as Image
	var base := func(p: Vector2) -> float:
		return _smooth(source, (p - Rio.BOUNDS.position) / STEP - Vector2.ONE * 0.5)
	for dome in DOMES:
		var center := _texel(dome[0], dome[1])
		var reach := ceili(maxf(dome[3], dome[4]) * REACH / STEP)
		for y in range(floori(center.y) - reach, ceili(center.y) + reach + 1):
			for x in range(floori(center.x) - reach, ceili(center.x) + reach + 1):
				if _height(source, x, y) > 0:
					var p := Rio.BOUNDS.position + (Vector2(x, y) + Vector2.ONE * 0.5) * STEP
					_store(image, x, y, maxf(2.5, _sculpt(p, base, 0.0)))


# The survey has a hole of about forty samples in the south-west face of
# Pedra da Gávea, filled with the height of the valley 330 m below.
static func _bridge_void(image: Image) -> void:
	for y in range(1026, 1038):
		var x := 632
		while x < 652:
			var west := _height(image, x - 1, y)
			if west - _height(image, x, y) > 180.0:
				var end := x
				while end < 660 and _height(image, end, y) < 320.0:
					end += 1
				var east := _height(image, end, y)
				for i in range(x, end):
					_store(image, i, y, lerpf(west, east, float(i - x + 1) / (end - x + 1)))
				x = end
			x += 1


# A rounded cone restores what averaging took from a summit. It never
# lowers the survey and leaves the seam with streamed terrain alone.
static func _raise(image: Image, center: Vector2, summit: float) -> void:
	if not Rect2(12, 12, image.get_width() - 24, image.get_height() - 24).has_point(center):
		return
	var missing := summit - _smooth(image, center)
	if missing < 6.0 or missing > 180.0:
		return
	var reach := ceili((missing / 1.4 + 40.0) / STEP)
	for y in range(roundi(center.y) - reach, roundi(center.y) + reach + 1):
		for x in range(roundi(center.x) - reach, roundi(center.x) + reach + 1):
			var d := center.distance_to(Vector2(x, y)) * STEP
			var h := summit - 1.4 * d * d / (d + 30.0)
			var ground := _height(image, x, y)
			if h > ground and ground > 0:
				_store(image, x, y, h)


# Catmull-Rom interpolation, without the facets of the terrain mesh.
static func _smooth(image: Image, p: Vector2) -> float:
	var cell := p.floor()
	var f := p - cell
	var rows := PackedFloat32Array()
	for j in range(-1, 3):
		var y := int(cell.y) + j
		rows.append(cubic_interpolate(_height(image, int(cell.x), y), _height(image, int(cell.x) + 1, y),
				_height(image, int(cell.x) - 1, y), _height(image, int(cell.x) + 2, y), f.x))
	return cubic_interpolate(rows[1], rows[2], rows[0], rows[3], f.y)


# Replace the slope inside each dome, and cut the apron that the survey
# smears around it down to the ground at the foot of the wall.
static func _sculpt(p: Vector2, base: Callable, ripple: float) -> float:
	var ground: float = base.call(p)
	var peak := -INF
	var apron := ground
	for dome in DOMES:
		var d: Vector2 = p - Rio.project(dome[0], dome[1])
		if d.length() > maxf(dome[3], dome[4]) * REACH + 40.0:
			continue
		var r := (d.rotated(deg_to_rad(dome[5])) / Vector2(dome[3], dome[4])).length()
		if r >= REACH:
			continue
		var foot: float = base.call(p + d * (REACH / maxf(r, 0.02) - 1.0))
		foot = minf(foot, dome[2] * 0.8)
		var wall := maxf(0.0, r + ripple * smoothstep(0.35, 0.9, r))
		if wall < 1.0:
			peak = maxf(peak, foot + (dome[2] - foot) * pow(1.0 - pow(wall, dome[6]), dome[7]))
		else:
			apron = minf(apron, lerpf(foot, ground, smoothstep(1.0, REACH, wall)))
	return maxf(peak, apron)


# Interpolate exactly like the terrain mesh, so an inset joins it unseen.
static func _facet(image: Image, p: Vector2) -> float:
	var cell := p.floor()
	var f := p - cell
	var node := func(x: int, y: int) -> float:
		var i := int(cell.x) + x
		var j := int(cell.y) + y
		return (_height(image, i - 1, j - 1) + _height(image, i, j - 1)
				+ _height(image, i - 1, j) + _height(image, i, j)) * 0.25
	var east: float = node.call(1, 0)
	var south: float = node.call(0, 1)
	if f.x + f.y <= 1.0:
		return node.call(0, 0) * (1.0 - f.x - f.y) + east * f.x + south * f.y
	return node.call(1, 1) * (f.x + f.y - 1.0) + south * (1.0 - f.x) + east * (1.0 - f.y)


# RG hold metres and how much of the surface is sculpted. Streets, houses
# and stations keep the ordinary terrain they are draped over.
static func insets(image: Image, cells: Dictionary) -> Array[Image]:
	var result: Array[Image] = []
	result.resize(INSETS.size())
	var job := WorkerThreadPool.add_group_task(func(i: int) -> void:
		result[i] = _inset(image, cells, INSETS[i]), INSETS.size())
	WorkerThreadPool.wait_for_group_task_completion(job)
	return result


static func _inset(image: Image, cells: Dictionary, corner: Vector2i) -> Image:
	var size := EXTENT * FINE + Vector2i.ONE
	var pitch := STEP / FINE
	var start := Rio.BOUNDS.position + Vector2(corner) * STEP
	var free := _wild(cells, start, size, pitch)
	var flutes := FastNoiseLite.new()
	flutes.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	flutes.frequency = 1.0 / 95.0
	flutes.fractal_octaves = 4
	var base := func(p: Vector2) -> float:
		return _smooth(image, (p - Rio.BOUNDS.position) / STEP - Vector2.ONE * 0.5)
	var carved := PackedFloat32Array()
	carved.resize(size.x * size.y)
	for y in size.y:
		for x in size.x:
			var p := start + Vector2(x, y) * pitch
			var i := y * size.x + x
			if free[i] > 0:
				carved[i] = _sculpt(p, base, 0.11 * flutes.get_noise_2dv(p))
	var art := Image.create_empty(size.x, size.y, false, Image.FORMAT_RGF)
	for y in size.y:
		for x in size.x:
			var i := y * size.x + x
			var h := _facet(image, Vector2(corner) + Vector2(x, y) / FINE)
			var weight := free[i]
			if weight > 0 and x > 0 and y > 0 and x < size.x - 1 and y < size.y - 1:
				var p := start + Vector2(x, y) * pitch
				var rise := Vector2(carved[i + 1] - carved[i - 1], carved[i + size.x] - carved[i - size.x]).length()
				var steep := smoothstep(0.7, 2.0, rise / (2.0 * pitch))
				# Exfoliating slabs: long shallow runnels rather than crags.
				var rough := flutes.get_noise_2dv(p * 2.6) * lerpf(2.0, 11.0, steep) \
						+ flutes.get_noise_2dv(p * 7.0) * lerpf(0.8, 3.0, steep)
				h = lerpf(h, maxf(0.5, carved[i] + rough), weight) if h > 0.5 else h
			art.set_pixel(x, y, Color(h, weight, 0))
	return art


static func _wild(cells: Dictionary, start: Vector2, size: Vector2i, pitch: float) -> PackedFloat32Array:
	var free := PackedFloat32Array()
	free.resize(size.x * size.y)
	for y in size.y:
		for x in size.x:
			var margin := mini(mini(x, size.x - 1 - x), mini(y, size.y - 1 - y)) * pitch
			free[y * size.x + x] = smoothstep(STEP, STEP * 4.0, margin)
	for pad in PADS:
		_clear(free, size, (Rio.project(pad[0], pad[1]) - start) / pitch, pad[2] / pitch, 30.0 / pitch)
	var side := Rio.WIDTH / 4.0
	var area := Rect2(start, Vector2(size) * pitch).grow(60.0)
	for key: Vector2i in cells:
		var origin := Rio.BOUNDS.position + Vector2(key) * side
		if not area.intersects(Rect2(origin, Vector2.ONE * side)):
			continue
		var roads: PackedVector2Array = cells[key][1]
		var i := 0
		while i < roads.size():
			var end := i + int(roads[i].x)
			for j in range(i + 2, end + 1):
				var n := ceili(roads[j - 1].distance_to(roads[j]) / 8.0)
				for k in n + 1:
					var p := origin + roads[j - 1].lerp(roads[j], float(k) / maxi(n, 1))
					if area.has_point(p):
						_clear(free, size, (p - start) / pitch, (absf(roads[i].y) + 4.0) / pitch, 26.0 / pitch)
			i = end + 1
		for shapes: PackedVector3Array in [cells[key][0], cells[key][4]]:
			i = 0
			while i < shapes.size():
				var end := i + int(shapes[i].x)
				for j in range(i + 1, end + 1):
					var p := origin + Vector2(shapes[j].x, shapes[j].y)
					if area.has_point(p):
						_clear(free, size, (p - start) / pitch, 9.0 / pitch, 26.0 / pitch)
				i = end + 1
	return free


static func _clear(free: PackedFloat32Array, size: Vector2i, p: Vector2, inner: float, fade: float) -> void:
	var reach := inner + fade
	for y in range(maxi(0, floori(p.y - reach)), mini(size.y, ceili(p.y + reach) + 1)):
		for x in range(maxi(0, floori(p.x - reach)), mini(size.x, ceili(p.x + reach) + 1)):
			var i := y * size.x + x
			free[i] = minf(free[i], smoothstep(inner, reach, p.distance_to(Vector2(x, y))))
