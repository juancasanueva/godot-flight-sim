extends "res://scenery/nyc/city/survey.gd"
## The tracks of a map tile, sorted by who runs on them.

const Bay := preload("res://scenery/sf/geo.gd")

enum Kind { STREET, METRO, BART, RAIL }

const CLASSES := {"tram": Kind.STREET, "light_rail": Kind.METRO, "subway": Kind.BART, "rail": Kind.RAIL}
const LANES := ["primary", "secondary", "tertiary", "minor", "service"]

var tracks: Array = [[], [], [], []]
## Points every few metres along the stretches carried by a bridge.
var raised := PackedVector2Array()
## Centre lines of the streets, which keep the palms off the lanes.
var streets: Array[PackedVector2Array] = []


func _init() -> void:
	super(Bay, [], [], [])


func _photo(_path: String) -> Image:
	return Image.create_empty(128, 128, false, Image.FORMAT_RGB8)


func _decoder() -> MVT:
	var decoder := MVT.new()
	decoder.extra_tags = ["subclass", "service"]
	return decoder


func _collect(kind: int, path: PackedVector2Array, props: Dictionary) -> void:
	if props.layer == "transportation" and kind != MVT.POLYGON and props.get("class") in LANES:
		var street := path.duplicate()
		for i in street.size():
			street[i] += tile.origin
		streets.append(street)
	if props.layer != "transportation" or kind == MVT.POLYGON or props.get("class") not in ["rail", "transit"]:
		return
	var line: Variant = CLASSES.get(props.get("subclass"))
	if line == null or props.get("service", "") != "" or props.get("brunnel") == "tunnel":
		return
	tracks[line].append(path)
	if props.get("brunnel") == "bridge":
		for i in range(1, path.size()):
			var steps := ceili(path[i - 1].distance_to(path[i]) / 4.0)
			for k in steps + 1:
				raised.append(path[i - 1].lerp(path[i], float(k) / steps) + tile.origin)
