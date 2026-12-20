extends RefCounted
## Satellite fields in the same east/south metre frame as Field.STRIPS at SFO.
## Each strip: threshold A, threshold B, width, A/B identifiers, signed distance
## to parallel taxiway along (B-A).normalized().orthogonal(). First = player.
## Apron size is length along the first strip x depth towards the buildings.

const FIELDS := [
	{"code": "KOAK", "title": "Oakland", "ramp": Vector2(22747,12121), "size": Vector2(880,380),
	"strips": [
		[Vector2(20769.1,11106.3), Vector2(23218.7,13170.4), 46, "12", "30", 155],
		[Vector2(22194.8,10145.1), Vector2(23944.1,10860.5), 46, "10R", "28L", 82],
		[Vector2(22522.1,9949.3), Vector2(24058.5,10578.0), 46, "10L", "28R", 85],
		[Vector2(22466.8,8857.1), Vector2(22742.5,9850.0), 23, "15", "33", 70],
	]},
	{"code": "KNGZ", "title": "NAS Alameda", "ramp": Vector2(14610,3860), "size": Vector2(640,640),
	"strips": [
		[Vector2(12983,3276), Vector2(15092,3219), 61, "07", "25", -135],
		[Vector2(13184,2865), Vector2(14271,4644), 61, "13", "31", 115],
	]},
	{"code": "KHAF", "title": "Half Moon Bay", "ramp": Vector2(-1902,33858), "size": Vector2(510,145),
	"strips": [
		[Vector2(-2528,33489), Vector2(-1492.9,34600.9), 46, "12", "30", 105],
	]},
	{"code": "KSQL", "title": "San Carlos", "ramp": Vector2(20220,34130), "size": Vector2(480,130),
	"strips": [
		[Vector2(19851,33923), Vector2(20383,34515.9), 23, "12", "30", 57],
	]},
]
