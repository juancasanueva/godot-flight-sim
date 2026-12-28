extends RefCounted
## What a city brings to the war: the board, who stands where on the first morning, the
## pictures of its map and the words of its story. One script per city fills it in.
## Metres in the frame of the city, +x east, +y south (world z).

enum { BLUE, RED }
enum Kind { TOWN, AIRFIELD, RADAR, DEPOT, PORT, HEADQUARTERS, POWER }
enum Task { CAP, SWEEP, ESCORT, SEAD, STRIKE, OCA, CAS, INTERDICT, SHIPS, RECON, INTERCEPT, AWACS, TANKER }

# -- The board ------------------------------------------------------------------------

var city: String
var bounds: Rect2
var view: Rect2 ## All places with a margin, for a map that shows everything.
## Id, title, kind, where, whose, worth, neighbours, and the code of an airfield.
var places := []
## Where the reinforcements of each side come in: ids by side.
var entries := [[], []]
## The airfield of the player's squadron. The war is lost with it.
var home: String
var carrier := Vector2.INF ## INF without a ship.
var away: Array[Vector2] = [] ## By side, where the jets come from that have no field here,
var away_title: String ## and what our side calls it.
var watch: String ## The radar site that follows the ships off the coast.
var fleet_home: String ## The port the ships belong to.
var ridge := 780.0 ## No ground is higher, or so little of it that it hides nobody.
var mountains := false ## Whether they hide jets on the map too. survey/survey.gd measures them then.

# -- The first morning ----------------------------------------------------------------

var date := "2026-06-21" ## The longest day: the first pilots take off after sunrise.

## Patrols and radar planes that are always up, by side: task, place, seconds they stay.
## The first two are patrols.
var stations := [[], []]
## Where each side sweeps for fighters.
var sweeps: Array[Vector2] = []
## Warships: title and the round they sail.
var fleets := []
## Ground units by side that arrive as the war goes on: title, kind.
var reserves := [[], []]


## Squadrons by side: title, aircraft, base, jets. The player's own comes on top. A base is
## a place, "carrier" or "away".
func squadrons(_skill: int) -> Array:
	return [[], []]


## Ground units by side: title, kind, place.
func battalions(_skill: int) -> Array:
	return [[], []]


## Batteries by side: title, kind, place.
func batteries(_skill: int) -> Array:
	return [[], []]


# -- The ground -----------------------------------------------------------------------

var archive: String ## The save.
var grounds: String ## What survey/survey.gd has found.
## Crossings that are not among the streets of the scenery, for survey/regional.gd: both ends.
var crossings := []


## The runways of an airfield: both ends first. The first one is the player's.
func strips(_code: String) -> Array:
	return []


## The runway for everybody else.
func spare(code: String) -> int:
	return mini(1, strips(code).size() - 1)


# -- The map --------------------------------------------------------------------------

var relief: String ## Folder with near, near_coast, wide and wide_coast, by relief/bake.py,
var near: Vector4 ## and what they show: corner and size.
var wide: Vector4
var streets: String ## Picture of the streets
var streets_rect: Vector4


# -- Words ----------------------------------------------------------------------------

var name: String ## As in "You are leaving the Bay".
var title: String
var story: String ## On the first page.
var summary: String ## On the board of missions,
var order: String ## and what to do there.
var opening: String ## First line of the diary.
var lost: String ## Last line of the diary.
var won: String
var defeat: String ## On the last page, with the time it took.
var victory: String
var short := {} ## Titles that are too long for a list.
