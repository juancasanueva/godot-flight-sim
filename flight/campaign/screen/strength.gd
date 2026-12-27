extends GridContainer
## Four charts of how the war goes. Ground is there for everybody to see; the rest of the
## enemy's numbers are what our staff makes of them.
const Chart := preload("res://flight/campaign/screen/chart.gd")
const War := preload("res://flight/campaign/war.gd")

var war: War
var charts: Array[Chart] = []
var _count := -1


## Known: the war is over and the books are open.
func _init(known := false) -> void:
	columns = 2
	add_theme_constant_override("h_separation", 12)
	add_theme_constant_override("v_separation", 12)
	for row in [["Places held", "places", false, false], ["Vehicles", "vehicles", false, not known], ["Aircraft", "jets", false, not known],
			["Supply", "supply", true, not known]]:
		var chart := Chart.new(row[0], row[1], row[2], row[3])
		chart.size_flags_horizontal = SIZE_EXPAND_FILL
		chart.size_flags_vertical = SIZE_EXPAND_FILL
		charts.append(chart)
		add_child(chart)


func show_war(new: War) -> void:
	war = new
	_count = -1
	refresh()


func refresh() -> void:
	if war == null or war.history.size() == _count:
		return
	_count = war.history.size()
	for chart in charts:
		chart.take(war.history)
