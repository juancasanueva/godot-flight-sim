extends "res://flight/campaign/survey/regional.gd"
## Cape Town: its landmarks have no list of heights, so their models tell.


func _landmarks() -> Array[AABB]:
	var out: Array[AABB] = []
	for site: MeshInstance3D in game.landmarks._sites:
		out.append(site.global_transform * site.get_aabb())
	return out
