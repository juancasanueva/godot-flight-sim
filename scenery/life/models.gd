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

func helicopter() -> ArrayMesh:
	# Oval fuselage cross sections and tapered tail boom, nose toward -Z.
	for ring in [[-3.7,0.25,-0.41],[-3.1,1.05,-0.25],[-1.85,1.4,0],
			[0.4,1.4,0],[1.93,0.95,0.15],[2.8,0.41,0.4],[8.9,0.18,1.45]]:
		var k := vertices.size()
		for j in 16:
			var t := TAU*j/16
			vertices.append(Vector3(cos(t)*ring[1], sin(t)*ring[1]+ring[2], ring[0]))
			var window: bool = ring[0] <= 0.4 and j <= 8 and j != 4
			colors.append(GLASS if window else (RED if j > 9 or ring[0]>2 else WHITE))
			if k:
				var a := k+j
				var b := k+(j+1)%16
				for i in [a-16,b-16,b,a-16,b,a]:
					indices.append(i)
	for side in [-1,1]:
		box(side*1.25,-1.89,-0.35,0.15,0.15,5.6,STEEL)
		for z in [-1.4,1.3]:
			box(side*1.15,-1.41,z,0.18,0.98,0.15,STEEL)
		box(side*1.35,0.36,-1.85,0.07,0.96,0.16,WHITE)
	box(0,1.24,0,1.75,0.86,3.8,RED,0.76,0.74)
	box(0,1.75,0,0.26,1.1,0.26,STEEL)
	box(0,2.1,8.52,0.18,2.8,1.14,RED,1,0.56)
	box(0,3.54,8.55,0.32,0.22,0.39,TAIL)
	box(0,1.25,7.36,3.25,0.13,0.78,WHITE)
	return finish()

func rotor() -> ArrayMesh:
	for side in [-1,1]:
		box(side*3.27,0,0,6.52,0.085,0.32,STEEL)
		box(0,0,side*3.27,0.32,0.085,6.52,STEEL)
		box(side*6.37,0,0,0.16,0.1,0.36,WHITE)
		box(0,0,side*6.37,0.36,0.1,0.16,WHITE)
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


func regional_jet() -> ArrayMesh:
	# Oval cabin, tapered radome and raised tail cone, nose toward -Z.
	for ring in [[-12.6, 0.15, -0.37], [-11, 0.91, -0.29], [-9.1, 1.37, 0],
			[5.7, 1.37, 0], [8, 1.12, 0.11], [11.8, 0.24, 0.67]]:
		var k := vertices.size()
		for j in 16:
			var t := TAU * j / 16
			vertices.append(Vector3(cos(t)*ring[1], 1.09*sin(t)*ring[1]+ring[2], ring[0]))
			var windshield: bool = ring[0] in [-11, -9.1] and j in [1, 2, 6, 7]
			colors.append(GLASS if windshield else (STEEL if j >= 10 else WHITE))
			if k:
				var a := k+j
				var b := k+(j+1)%16
				for i in [a-16,b,b-16,a-16,a,b]:
					indices.append(i)
	for side in [-1, 1]:
		for i in 16:
			box(side*1.35, 0.33, -7.5+i*0.81, 0.1, 0.42, 0.31, GLASS)
		box(side*1.34, -0.38, -1.6, 0.11, 0.17, 13.6, RED)
		# Swept wings and high stabilizers, with a narrower tip chord.
		for wing in [[11.7, -0.64, 0.5, 4.7], [4.1, 4.6, 10.1, 2.4]]:
			var k := vertices.size()
			box(side*wing[0]*0.5, wing[1], wing[2], wing[0], 0.29, wing[3], WHITE)
			for i in range(k, vertices.size()):
				if absf(vertices[i].x) > 0.1:
					vertices[i].z = wing[2] + (vertices[i].z - wing[2])*0.35 + wing[0]*0.33
					vertices[i].y += wing[0]*0.083
		box(side*11.7, 0.86, 4.55, 0.16, 1.32, 1.4, RED, 1, 0.61)
		var lamp := TAIL if side < 0 else Color(0.01, 1, 0.11, 0)
		box(side*11.73, 0.36, 3.47, 0.32, 0.35, 0.32, lamp)
		# Paired aft nacelles, pylons and dark inlets.
		box(side*1.74, 0.32, 6.4, 1.45, 0.32, 2.2, STEEL)
		box(side*2.39, 0.4, 6.5, 1.29, 1.44, 3.95, WHITE, 1.11, 0.79)
		box(side*2.39, 0.4, 4.55, 1.01, 1.09, 0.2, STEEL)
	box(0, 2.68, 9.69, 0.32, 4.3, 5.3, RED, 1, 0.42)
	box(0, 4.93, 10.4, 0.34, 0.36, 0.45, HEADLIGHT)
	return finish()
