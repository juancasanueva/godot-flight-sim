extends SceneTree
## The glazed clerestory sits under, not in, the curved terminal roof.

func _initialize() -> void:
	var kit := preload("res://models/rio/galeao.glb").instantiate()
	var failed := false
	for hall in ["Terminal1", "Terminal2"]:
		var mesh: Mesh = kit.get_node(hall).mesh
		var glass := -INF
		var metal := -INF
		var lantern := -INF
		var emissive := false
		for i in mesh.get_surface_count():
			var material := mesh.surface_get_material(i) as StandardMaterial3D
			var vertices: PackedVector3Array = mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
			for v in vertices:
				match material.resource_name:
					"Blue glass", "Sea glass": glass = maxf(glass, v.y)
					"Satin metal": metal = maxf(metal, v.y)
					"Skylight": lantern = maxf(lantern, v.y)
					"Departures": emissive = material.emission_enabled
		print(hall, " glass ", glass, ", metal ", metal, ", skylight ", lantern, ", lit windows ", emissive)
		failed = failed or not (glass > 0 and metal > glass + .1 and lantern > metal + .1 and emissive)
	kit.free()
	quit(int(failed))
