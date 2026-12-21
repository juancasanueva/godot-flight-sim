extends RefCounted
## Physical runway ends from FAA NASR 2026-11-26. Surveyed JFK pavement; approximate ramps elsewhere.
## Same layout as scenery/airport/sites.gd. First strip: player; second: traffic.

const Geo := preload("res://scenery/nyc/geo.gd")
const CHART := Rect2(-3584, -2560, 6656, 5120)
const PLAN := preload("res://scenery/nyc/airports/jfk.json")


static func fields() -> Array:
	return [
		{"code": "KJFK", "title": "John F. Kennedy",
		"gates": PLAN.data.stands.size(), "plan": PLAN.data,
		"chart": CHART, "chart_origin": Geo.project(-73.7835, 40.641),
		"terminal_model": "res://models/nyc/jfk.glb",
		"pavement_texture": "res://scenery/nyc/airports/jfk.png",
		"pavement_type": preload("res://scenery/airport/mapped_pavement.gd"),
		"life_type": preload("res://scenery/airport/mapped_life.gd"),
		"ramp": Geo.project(-73.7835, 40.641), "size": Vector2(1020, 410),
		"strips": [
			[Geo.project(-73.77178075, 40.62799441), Geo.project(-73.81671472, 40.64836133), 61, "31L", "13R", -174],
			[Geo.project(-73.79023905, 40.65776444), Geo.project(-73.75927272, 40.64372458), 61, "13L", "31R", -170],
			[Geo.project(-73.78558413, 40.62202094), Geo.project(-73.76332211, 40.65050938), 61, "04L", "22R", 160],
			[Geo.project(-73.77034558, 40.62542827), Geo.project(-73.75486186, 40.64523697), 61, "04R", "22L", 165],
		]},
		{"code": "KLGA", "title": "LaGuardia", "gates": 10,
		"ramp": Geo.project(-73.8695, 40.774), "size": Vector2(820, 300),
		"strips": [
			[Geo.project(-73.85711158, 40.77207144), Geo.project(-73.87851916, 40.78229586), 46, "31", "13", 126],
			[Geo.project(-73.88411902, 40.76916258), Geo.project(-73.87067336, 40.78543666), 46, "04", "22", -130],
		]},
		{"code": "KEWR", "title": "Newark Liberty", "gates": 12,
		"ramp": Geo.project(-74.175, 40.69), "size": Vector2(930, 320),
		"strips": [
			[Geo.project(-74.17944877, 40.67538141), Geo.project(-74.16217175, 40.70255994), 46, "04L", "22R", 125],
			[Geo.project(-74.17424513, 40.67758408), Geo.project(-74.15853766, 40.70228891), 46, "04R", "22L", 130],
			[Geo.project(-74.18070741, 40.70280436), Geo.project(-74.15654350, 40.70119941), 46, "11", "29", -123],
		]},
	]
