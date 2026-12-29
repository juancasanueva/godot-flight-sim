extends RefCounted
## A key that would throw a flight away has to be pressed twice, one press soon after the other.
const PATIENCE := 3000 # Milliseconds for the second press.

var key := 0 # The one that was asked about,
var at := 0 # and when.


## True for the second press. The first one opens the question.
func again(code: int) -> bool:
	if code == key and open():
		clear()
		return true
	key = code
	at = Time.get_ticks_msec()
	return false


## Whether the question still stands.
func open() -> bool:
	return key != 0 and Time.get_ticks_msec() - at < PATIENCE


func clear() -> void:
	key = 0
