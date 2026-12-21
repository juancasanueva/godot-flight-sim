extends Node3D
## One paint mesh and one lamp batch per airport. All coordinates are Bay metres.

const WHITE := Color(0.90, 0.90, 0.82)
const YELLOW := Color(1.0, 0.66, 0.06)
const RED := Color(0.73, 0.035, 0.018)
const SFO_ENDS := [["28R","10L"], ["28L","10R"], ["01L","19R"], ["01R","19L"]]
# Stroke vertices on a 4 x 6 grid, indexed from the bottom left.
const GLYPHS := {
	"0": [1,3,9,29,33,31,25,5,1], "1": [21,32,2], "2": [25,31,33,29,24,5,0,4],
	"3": [30,34,17,18,14,9,3,0], "4": [3,33,10,14], "5": [34,30,15,18,14,9,3,1,5],
	"6": [33,31,25,5,1,3,9,14,18,15], "7": [30,34,1], "8": [16,20,25,31,33,29,24,16,5,1,3,9,18,16],
	"9": [19,16,20,25,31,33,29,9,3,1], "L": [30,0,4], "R": [0,30,33,29,24,18,15,17,4],
}

var mapped_taxiways := false
var ends: Array[String] = []
var lights: MultiMeshInstance3D
var _points := PackedVector3Array()
var _colors := PackedColorArray()
var _lamps: Array[Transform3D] = []
var _tints := PackedColorArray()

func setup(field: Node3D, site: Dictionary) -> void:
	name = site.code
	field.add_child(self)
	if name == "KSFO":
		for i in field.STRIPS.size():
			var pair: Array = field.STRIPS[i]
			_mark(pair[0],pair[1],61,SFO_ENDS[i],-99 if i < 2 else 96,0.03)
		lights = field.lights
	else:
		_apron(field,site)
		for i in site.strips.size():
			var s: Array = site.strips[i]
			_strip(field,s,i)
			_mark(s[0],s[1],s[2],[s[3],s[4]],s[5],0.04)
		lights = MultiMeshInstance3D.new()
		field.install_lights(lights,_lamps,_tints)
		add_child(lights)
		_lamps.clear()
		_tints.clear()
	_finish_paint()

func _strip(field: Node3D, s: Array, index: int) -> void:
	var a: Vector2 = s[0]
	var b: Vector2 = s[1]
	var d := a.direction_to(b)
	var side := d.orthogonal()
	var offset := side * float(s[5])
	var height: float = field.PAVEMENT + index * 0.003
	field.surface(self,a,b,false,s[2],height).name = s[3]
	if not mapped_taxiways:
		field.surface(self,a+offset,b+offset,true,22,4.09+index*0.003).name = "Taxi" + s[3]
		for fraction in [0.04,0.27,0.5,0.73,0.96]:
			var p := a.lerp(b,fraction)
			field.surface(self,p,p+offset,true,22,4.075+index*0.003)
	for j in range(10,int(a.distance_to(b)),39):
		var p := a+d*j
		var edge: Vector2 = side*(s[2]*0.5-0.5)
		_bulb(p+edge,Color(1,0.84,0.56))
		_bulb(p-edge,Color(1,0.84,0.56))
		if not mapped_taxiways:
			_bulb(p+offset,Color(0.09,0.53,1.0))
	var count := floori(s[2]/6.0)
	for j in range(-count,count+1):
		_bulb(a+side*j*3,Color(0.15,1,0.46))
		_bulb(b+side*j*3,Color(1,0.11,0.04))

func _apron(field: Node3D, site: Dictionary) -> void:
	var primary: Array = site.strips[0]
	var a: Vector2 = primary[0]
	var d := a.direction_to(primary[1])
	var side := d.orthogonal()*signf(primary[5])
	var center: Vector2 = site.ramp
	var size: Vector2 = site.size
	var end := d*size.x*0.5
	var apron := field.surface(self,center-end,center+end,true,size.y,4.07) as MeshInstance3D
	apron.name = "Apron"
	apron.mesh.material.set_shader_parameter("apron",true)
	var lane := center-side*size.y*0.29
	var taxi := a+side*absf(primary[5])
	for signum in [-1,1]:
		var p: Vector2 = lane+end*0.64*signum
		field.surface(self,taxi+d*(p-taxi).dot(d),p,true,22,4.081)
	_line(_world(lane-end*0.95),_world(lane+end*0.95),0.38,YELLOW)
	for j in range(-1,2,2):
		for step in range(10,int(size.x),40):
			_bulb(center-end+d*step+side*size.y*0.49*j,Color(0.09,0.53,1.0))

func _bulb(point: Vector2, color: Color) -> void:
	_lamps.append(Transform3D(Basis.IDENTITY,_world(point,4.55)))
	_tints.append(color)

func _world(p: Vector2, h := 4.12) -> Vector3:
	return Vector3(p.x,h,p.y)

func _mark(a: Vector2,b: Vector2,width: float,ids: Array,offset: float,exit_fraction: float) -> void:
	var side := a.direction_to(b).orthogonal()*signf(offset)
	for i in 2:
		var start := a if i == 0 else b
		var end := b if i == 0 else a
		var d := start.direction_to(end)
		var right := _world(-d.orthogonal(),0)
		var up := _world(d,0)
		var id: String = ids[i]
		ends.append(id)
		_text(id.left(2),_world(start+d*69,4.26),right*minf(8,width*0.29),up*16,1.55)
		if id.length() > 2:
			_text(id.right(1),_world(start+d*53,4.26),right*6,up*9,1.35)
		# Red runway entry sign facing a pilot turning off the parallel taxiway.
		var fraction := exit_fraction if i == 0 else 0.04
		var p := start.lerp(end,fraction)+side*(width*0.5+14)+d*15
		var face := _world(side,0)
		var across := _world(side.orthogonal(),0)
		var base := _world(p,4.1)
		var center := base + Vector3.UP*1.25
		_line(base,center,0.26,Color(0.18,0.19,0.21),across)
		_line(center-across*2,center+across*2,1.65,RED,Vector3.UP)
		_text(id,center+face*0.035,across*0.85,Vector3.UP*1.12,0.14)

func _text(value: String,center: Vector3,right: Vector3,up: Vector3,thickness: float, glyphs := GLYPHS) -> void:
	var normal := right.cross(up).normalized()
	for i in value.length():
		var origin := center+right*(i-(value.length()-1)*0.5)*1.42
		var previous: Vector3
		var first := true
		for point in glyphs[value[i]]:
			var p: Vector3 = origin+right*((point%5)*0.25-0.5)+up*(floorf(point/5.0)/6.0-0.5)
			if not first:
				var tangent := previous.direction_to(p)
				var cap := tangent*thickness*0.36
				_line(previous-cap,p+cap,thickness,WHITE,tangent.cross(normal))
			previous = p
			first = false

func _line(a: Vector3,b: Vector3,width: float,color: Color,across := Vector3.ZERO) -> void:
	if across == Vector3.ZERO:
		across = a.direction_to(b).cross(Vector3.UP)
	var h := across*width*0.5
	for point in [a-h,b-h,b+h,a-h,b+h,a+h]:
		_points.append(point)
		_colors.append(color)

func _finish_paint() -> void:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = _points
	arrays[Mesh.ARRAY_COLOR] = _colors
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mesh.surface_set_material(0,mat)
	var paint := MeshInstance3D.new()
	paint.name = "Paint"
	paint.mesh = mesh
	paint.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(paint)
	_points.clear()
	_colors.clear()
