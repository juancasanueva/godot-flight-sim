extends RefCounted
## One baked mesh per enemy type, not a flyable rig with stores for every contact.
const Models := preload("res://flight/gunnery/range_models.gd")
const Aircraft := preload("res://flight/airframe/aircraft.gd")
const PARTS := {
	"Flanker": ["FlankerBody", "FlankerClosed"],
	"Fulcrum": ["FulcrumBody", "FulcrumClosed", "FulcrumRails", "Pilot", "Helmet"],
	"Felon": ["FelonBody", "FelonClosed", "FelonFrame", "FelonDeck", "Pilot", "Helmet"],
}
const GLASS := {"Flanker": ["FlankerCanopy"], "Fulcrum": ["FulcrumCanopy"], "Felon": ["FelonCanopy", "FelonWindscreen"]}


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
			canopy.set_material(glass.get_active_material(0))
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
