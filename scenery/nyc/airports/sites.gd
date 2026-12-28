extends RefCounted
## Physical runway ends from FAA NASR 2026-11-26. Surveyed JFK pavement; approximate ramps elsewhere.
## Same layout as scenery/airport/sites.gd. First strip: player; second: traffic.
## Append new fields: the numbers of the starts follow the order.

const Geo := preload("res://scenery/nyc/geo.gd")
const CHART := Rect2(-3584, -2560, 6656, 5120)
const PLAN := preload("res://scenery/nyc/airports/jfk.json")
## The survey was compiled around the first fields only. clearing.gd makes room for the others.
const SURVEYED := 3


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
		# Closed to flying. The two longest runways of the naval air station, measured on the USGS photograph.
		{"code": "KNOP", "title": "Floyd Bennett Field", "naval": true, "rows": [-25.0, 35.0],
		"ramp": Geo.project(-73.884254, 40.595806), "size": Vector2(480, 250),
		"strips": [
			[Geo.project(-73.891060, 40.584357), Geo.project(-73.889794, 40.603543), 91, "01", "19", -150],
			[Geo.project(-73.900437, 40.593808), Geo.project(-73.883936, 40.604464), 91, "06", "24", -90],
		]},
		{"code": "KTEB", "title": "Teterboro",
		"ramp": Geo.project(-74.065207, 40.853441), "size": Vector2(760, 230),
		"strips": [
			[Geo.project(-74.07029228, 40.84672887), Geo.project(-74.05409562, 40.85773912), 46, "06", "24", 122],
			[Geo.project(-74.06037050, 40.83868208), Geo.project(-74.05895642, 40.85785628), 46, "01", "19", 122],
		]},
	]
