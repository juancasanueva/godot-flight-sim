extends RefCounted
## Orthographic skyline of the actual city looking in from the bay. Each
## texel covers six metres along the waterfront, centered on downtown.

static func profile(bay: Node3D) -> ImageTexture:
	var image := Image.create_empty(1024, 1, false, Image.FORMAT_RGBA8)
	var sectors := []
	for sector in bay.get_children():
		sectors.append(sector.get_meta("prisms", []))
	if bay.city:
		sectors.append(bay.city.prisms(Rect2(4170, 500, 5300, 5300), 22.0).map(func(entry: Array) -> Array: return entry[1]))
	for prisms: Array in sectors:
		for prism in prisms:
			var roof: float = prism[2]
			var ring: PackedVector2Array = prism[0]
			var center := ring[0] - Vector2(6820,3150)
			if roof < 22 or center.length_squared() > 2650*2650:
				continue
			var axis := Vector2(0.6,0.8)
			var start := 1024
			var end := -1
			for corner in ring:
				var x := roundi((corner-Vector2(6820,3150)).dot(axis)/6) + 512
				start = mini(start, x)
				end = maxi(end, x)
			var color := Color(roof/420, fposmod(roof*0.738,1), 0)
			for i in range(maxi(start,0),mini(end+1,1024)):
				if image.get_pixel(i,0).r < color.r:
					image.set_pixel(i,0,color)
	return ImageTexture.create_from_image(image)
