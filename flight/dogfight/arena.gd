extends RefCounted
## What a bandit can see on one physics tick: the player, the ground and the friends.

var now := 0.0
var position: Vector3
var velocity := Vector3.FORWARD * 160
var attitude := Basis.IDENTITY
var alive := true
var bounds := Rect2(-20000, -20000, 40000, 40000)
var ground: Callable # (x, z) -> metres above the sea
var blocked: Callable # (point) -> inside a building or a bridge
var flight: Array = [] # Every bandit of the sortie.


func height_at(p: Vector3) -> float:
	return maxf(0, ground.call(p.x, p.z)) if ground.is_valid() else 0.0


func solid(p: Vector3) -> bool:
	return blocked.is_valid() and blocked.call(p)
