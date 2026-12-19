extends "res://scenery/harbor/models.gd"
## Miniatures share the fleet's indexed geometry and light channels.

func cutter(accent: Color) -> ArrayMesh:
	box(0, 0.1, 0, 4.8, 2.7, 17, STEEL, 0.56, 1.08)
	box(0, 0.2, -10.6, 2.65, 2.5, 4.3, STEEL, 0.05, 1.09)
	box(0, 1.53, 0, 5.2, 0.2, 18, WHITE, 0.56)
	box(0, 1.53, -10.82, 2.92, 0.2, 3.64, WHITE, 0.05)
	box(0, 2, 0, 3.6, 0.89, 8, WHITE, 0.8, 0.86)
	box(0, 2.56, 0, 3.1, 0.41, 6.7, GLASS, 0.81)
	box(0, 2.82, 0, 3.2, 0.16, 7, WHITE, 0.81)
	box(0, 14, -2, 0.23, 24, 0.23, STEEL)
	box(0, 26, -2, 0.32, 0.32, 0.32, TAIL)
	# Curved panels with a gently twisting leech; both faces catch the sun.
	for side in [-1, 1]:
		var start := vertices.size()
		for row in 13:
			var v := row / 12.0
			for j in 7:
				var u := j / 6.0
				var width := lerpf(9.7, 0.2, v)
				var belly := (1.8 * sin(PI*u) + u * (1.5+v)) * (1-v)
				vertices.append(Vector3(belly, 3.3+v*(22 if side>0 else 18),
						-2.0 + side*(0.2 + u*width)))
				colors.append(accent if row in [1,2,8,9,10,11,12] and side>0 else WHITE)
				if row and j:
					var k := start + row*7 + j
					for i in [k-8,k-7,k,k-8,k,k-1,k,k-7,k-8,k-1,k,k-8]:
						indices.append(i)
	return finish()

func gull() -> ArrayMesh:
	box(0,0,0,0.26,0.22,0.88,WHITE,0.37,0.55)
	box(0,0.08,-0.43,0.18,0.16,0.21,WHITE)
	box(0,0.06,-0.6,0.09,0.07,0.21,Color.ORANGE,0.12)
	for side in [-1,1]:
		var base := vertices.size()
		for v in [Vector3(0,0,-0.23),Vector3(0,0,0.29),Vector3(0.54,0.19,-0.27),
				Vector3(0.54,0.19,0.13),Vector3(1.15,0,0.31)]:
			vertices.append(Vector3(v.x*side,v.y,v.z))
			colors.append(STEEL if v.x > 0.8 else WHITE)
		for i in [0,1,2, 1,3,2, 2,3,4]:
			indices.append(base+i)
	return finish()
