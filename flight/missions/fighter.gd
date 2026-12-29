extends RefCounted
## One baked mesh per enemy type, not a flyable rig with stores for every contact.
const Models := preload("res://flight/gunnery/range_models.gd")
const Aircraft := preload("res://flight/airframe/aircraft.gd")
const Trim := preload("res://flight/airframe/trim.gd")
const Progress := preload("res://flight/progress.gd")
const SIGHT := 600.0 # Metres. The person inside is smaller than a pixel from here on.
const PARTS := {
	"Flanker": ["FlankerBody", "FlankerClosed", "FlankerDeck"],
	"Fulcrum": ["FulcrumBody", "FulcrumClosed", "FulcrumRails", "FulcrumDeck"],
	"Felon": ["FelonBody", "FelonClosed", "FelonFrame", "FelonDeck"],
}
const GLASS := {"Flanker": ["FlankerCanopy"], "Fulcrum": ["FulcrumCanopy"], "Felon": ["FelonCanopy", "FelonWindscreen"]}


## The file with the model. Whoever makes several of the parts below holds it: else each one reads it again.
static func keep(prefix: String) -> Resource:
	var path: String = Aircraft.PATHS[prefix]
	return Progress.read(path) if ResourceLoader.exists(path) else null


static func mesh(prefix: String) -> Mesh:
	var parts := Models.new()
	if ResourceLoader.exists(Aircraft.PATHS[prefix]):
		var jet := (load(Aircraft.PATHS[prefix]) as PackedScene).instantiate()
		var model := ArrayMesh.new()
		for name in PARTS[prefix]:
			var part := jet.get_node_or_null(name) as MeshInstance3D
			if part:
				parts._append_textured(model, part, part.transform)
		for name in GLASS[prefix]:
			var glass := jet.get_node_or_null(name) as MeshInstance3D
			if not glass:
				continue
			var canopy := SurfaceTool.new()
			canopy.append_from(glass.mesh, 0, glass.transform)
			var clear := glass.get_active_material(0)
			if clear is BaseMaterial3D and clear.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED:
				clear = ShaderMaterial.new() # The exported canopy of the Su-35 is painted.
				clear.shader = preload("res://flight/airframe/bubble.gdshader")
			canopy.set_material(clear)
			canopy.commit(model)
		jet.free()
		return model
	# Optional local model absent: retain a twin-engine, twin-fin silhouette.
	parts.box(0, 0, 0, 2.4, 2, 22, parts.GREY, .08)
	parts.box(0, .9, -5, 1.2, 1, 3.8, parts.BLACK, .3)
	parts.box(0, 0, 1, 15, .35, 8, parts.GREY, .15)
	for side in [-1, 1]:
		parts.box(side * 1.3, -.5, 3, 1.4, 1.5, 13, parts.STEEL)
		parts.box(side * 1.8, 1.6, 8, .2, 3.6, 4, parts.GREY, 1, .4)
		parts.box(side * 3, 0, 9, 4, .2, 3.4, parts.GREY, .3)
	return parts.finish()


## The person who flies it, to hang below a target with mesh(prefix); null without the local model.
static func pilot(prefix: String) -> MeshInstance3D:
	if not ResourceLoader.exists(Aircraft.PATHS[prefix]):
		return null
	var jet := (load(Aircraft.PATHS[prefix]) as PackedScene).instantiate()
	var crew := preload("res://models/aircrew.glb").instantiate()
	var body := MeshInstance3D.new()
	var head := MeshInstance3D.new()
	body.name = "Pilot"
	head.name = "Helmet"
	body.position = jet.get_node("Pilot").position
	head.position = jet.get_node("Helmet").position - body.position
	body.add_child(head)
	Trim.settle(body, head, crew, Trim.SEATS[prefix])
	for part: MeshInstance3D in [body, head]:
		part.visibility_range_end = SIGHT
	jet.free()
	crew.free()
	return body
