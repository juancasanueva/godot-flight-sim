extends SceneTree

func _init() -> void:
	var sites = load("res://scenery/airport/sites.gd")
	if sites == null:
		quit(1)
		return
	var lengths := [3206,1894,1663,1029,2110,2085,1524,799]
	var index := 0
	for site in sites.FIELDS:
		for strip in site.strips:
			if absf(strip[0].distance_to(strip[1]) - lengths[index]) > 12:
				push_error("Incorrect projected length: " + site.code + " " + strip[3])
				quit(1)
				return
			index += 1
	print("Bay airfields: ", index, " additional runways")
	quit(int(index != lengths.size()))
