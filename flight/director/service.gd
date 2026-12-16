extends Node3D
## Ground activity belongs to the private hangar set, not the live simulation.

var stage
var tug := Node3D.new()
var arm := Node3D.new()
var beacon := Node3D.new()
var platform := Node3D.new()
var clock := 0.0
var rollers: Array[Node3D] = []


func round_part(base: Node3D, at: Vector3, size: Vector3, paint: String, ball := false) -> MeshInstance3D:
	var piece := stage.bar(at, size, stage.paint(paint), base) as MeshInstance3D
	if ball:
		var globe := SphereMesh.new()
		globe.radial_segments = 12
		globe.rings = 6
		piece.mesh = globe
	else:
		var drum := CylinderMesh.new()
		drum.radial_segments = 16
		drum.top_radius = .5
		drum.bottom_radius = .5
		drum.height = 1
		piece.mesh = drum
	return piece


func _ready() -> void:
	stage = get_parent()
	position.y = -2
	add_child(tug)
	var tire = stage.paint("111820")
	var ivory = stage.paint("c1c6b8")
	var yellow = stage.paint("f49e26")
	stage.bar(Vector3(0,.37,0), Vector3(1.63,.32,3.2), tire, tug)
	stage.bar(Vector3(0,.69,0), Vector3(1.68,.37,3.08), yellow, tug)
	stage.bar(Vector3(0,1.22,-.44), Vector3(1.5,.75,1.59), stage.paint("193142"), tug)
	stage.bar(Vector3(0,1.64,-.44), Vector3(1.65,.10,1.79), ivory, tug)
	for s in [-1,1]:
		for z in [-1.17,.29]:
			stage.bar(Vector3(.73*s,1.24,z), Vector3(.075,.8,.084), ivory, tug)
		stage.bar(Vector3(.76*s,1.22,-.38), Vector3(.055,.84,.06), tire, tug)
		stage.bar(Vector3(.56*s,.65,-1.55), Vector3(.32,.14,.05), stage.paint("dceffd",4), tug)
		stage.bar(Vector3(.64*s,.62,1.55), Vector3(.21,.11,.05), stage.paint("ff3524",2), tug)
		for z in [-1.01,1.01]:
			var axle := Node3D.new()
			tug.add_child(axle)
			axle.position = Vector3(s*.79,.317,z)
			rollers.append(axle)
			round_part(axle,Vector3.ZERO,Vector3(.63,.26,.63),"111820").rotation.z = PI/2
			round_part(axle,Vector3(s*.137,0,0),Vector3(.38,.048,.38),"88919a").rotation.z = PI/2
			stage.bar(Vector3(s*.166,0,0),Vector3(.01,.06,.32),tire,axle)
	tug.add_child(beacon)
	beacon.position = Vector3(0,1.79,-.44)
	stage.bar(Vector3.ZERO,Vector3(.23,.18,.16),stage.paint("ff741d",5),beacon)
	for i in 5:
		stage.bar(Vector3(0,.53+i*.06,-1.55),Vector3(.68,.032,.04),tire,tug)
	# A mobile lift with a sliding mast and a guarded work basket.
	add_child(platform)
	stage.bar(Vector3(-10,.24,6), Vector3(1.55,.40,2.1), yellow, self)
	for s in [-1,1]:
		for j in [-1,1]:
			round_part(self, Vector3(-10+s*.77,.21,6+j*.71),Vector3(.42,.16,.42),"111820").rotation.z = PI/2
			stage.bar(Vector3(s*.68,.55,j*.86),Vector3(.048,1.1,.048),yellow,platform)
		stage.bar(Vector3(-10+s*.32,1.66,6.94),Vector3(.13,2.97,.13),tire,self)
		for h in [.56,1.1]:
			stage.bar(Vector3(s*.68,h,0),Vector3(.05,.05,1.76),yellow,platform)
			stage.bar(Vector3(0,h,s*.86),Vector3(1.36,.05,.05),yellow,platform)
	stage.bar(Vector3.ZERO,Vector3(1.5,.16,1.85),tire,platform)
	crew(Vector3(-6.4,0,-3.9), 1.65, true)
	crew(Vector3(5,0,4.1), -1.9, false)
	advance(0)


func crew(at: Vector3, angle: float, signalling: bool) -> void:
	var worker := Node3D.new()
	add_child(worker)
	worker.position = at
	worker.rotation.y = angle
	var vest := "ed721f" if signalling else "bcc74c"
	var navy := "263445"
	var silver = stage.paint("d9e2d6")
	round_part(worker,Vector3(0,1.16,0),Vector3(.49,.72,.36),vest,true)
	round_part(worker,Vector3(0,1.04,0),Vector3(.455,.105,.335),"d9e2d6",true)
	round_part(worker,Vector3(0,1.566,0),Vector3(.224,.304,.235),"935b40",true)
	round_part(worker,Vector3(0,1.68,0),Vector3(.284,.185,.294),"e4dfc9",true)
	stage.bar(Vector3(0,1.66,.116),Vector3(.245,.035,.126),silver,worker)
	stage.bar(Vector3(0,1.598,.102),Vector3(.195,.058,.035),stage.paint("15202b"),worker)
	for s in [-1,1]:
		round_part(worker,Vector3(.127*s,1.58,0),Vector3(.075,.145,.12),navy,true)
		var step: float = .082*s
		round_part(worker,Vector3(.122*s,.50,step),Vector3(.19,.96,.216),navy,true).rotation.x = -step
		stage.bar(Vector3(.14*s,.078,step+.04), Vector3(.151,.15,.29),stage.paint("171e27"),worker)
		stage.bar(Vector3(.111*s,1.28,.134), Vector3(.048,.33,.045),silver,worker).rotation.z = -.17*s
		var sleeve := arm if signalling and s == 1 else Node3D.new()
		worker.add_child(sleeve)
		sleeve.position = Vector3(.225*s,1.36,0)
		sleeve.rotation.z = .15*s
		round_part(sleeve,Vector3(0,-.165,0),Vector3(.145,.435,.169),navy,true)
		round_part(sleeve,Vector3(0,-.439,.08),Vector3(.128,.387,.135),navy,true).rotation.x = -.52
		round_part(sleeve,Vector3(0,-.612,.17),Vector3(.117,.158,.102),"cfa573",true)


func advance(dt: float) -> void:
	clock += dt
	tug.position = Vector3(10.3,0,2.4+sin(clock*.145)*13)
	for wheel in rollers:
		wheel.rotation.x = tug.position.z/.317
	beacon.rotation.y = clock*7.0
	platform.position = Vector3(-10,1.62+sin(clock*.32)*1.01,6)
	arm.rotation.z = 2.45 + .43*sin(clock*3.2)
