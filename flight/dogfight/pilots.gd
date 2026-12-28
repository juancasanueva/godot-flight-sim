extends RefCounted
## Enemy pilots. Skill changes how they fly, shoot and defend; the aircraft follow
## the same speed and turn limits as the player's: those of the arcade flight model, or
## those of their own type in the realistic one.

enum { ROOKIE, VETERAN, ACE }


class Level:
	var title: String
	var airframe: String
	var turn: float # Share of the player's turn rate this pilot holds.
	var roll: float # Radians per second.
	var reaction: float # Seconds between decisions.
	var aim: float # Gun error in radians.
	var burst: float # Longest burst, seconds.
	var gun_range: float
	var lock: float # Seconds in the seeker before a launch.
	var pause: float # Seconds between launches at the player, whole flight.
	var missiles: int
	var decoys: int
	var spoof: float # Chance that a salvo pulls the player's missile away.
	var seeker: float # How well this side's missiles ignore decoys.
	var armor: int # Cannon hits to bring the jet down.

	func _init(values: Dictionary) -> void:
		for key in values:
			set(key, values[key])


static var LEVELS: Array[Level] = [
	Level.new({title = "Rookies", airframe = "Fulcrum", turn = .62, roll = 1.5, reaction = 1.3, aim = .015, burst = .5,
		gun_range = 650.0, lock = 4.5, pause = 15.0, missiles = 2, decoys = 2, spoof = .22, seeker = .8, armor = 6}),
	Level.new({title = "Veterans", airframe = "Flanker", turn = .8, roll = 2.0, reaction = .7, aim = .011, burst = .8,
		gun_range = 850.0, lock = 3.2, pause = 10.0, missiles = 3, decoys = 4, spoof = .42, seeker = 1.0, armor = 8}),
	Level.new({title = "Aces", airframe = "Felon", turn = .95, roll = 2.6, reaction = .3, aim = .006, burst = 1.1,
		gun_range = 1000.0, lock = 2.3, pause = 7.0, missiles = 4, decoys = 6, spoof = .6, seeker = 1.2, armor = 10}),
]
