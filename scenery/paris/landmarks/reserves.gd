extends RefCounted
## Footprint clearances and full deck widths, in metres. Shared by survey
## and runtime; see models/paris/README.md for the model source and rebuild.
const SITES := [
	[2.29450, 48.85826, 94], # Eiffel
	[2.29503, 48.87379, 32], # Triomphe
	[2.34990, 48.85297, 63], # Notre-Dame
	[2.33586, 48.86061, 31], # Louvre pyramid
	[2.34306, 48.88670, 47], # Sacré-Cœur
	[2.32198, 48.84211, 33], # Montparnasse
	[2.321130, 48.865477, 8], # Luxor obelisk
]
# The west façade extends past the cathedral's circular reserve. A second
# cutout keeps the forecourt clear without erasing buildings to the north.
const NOTRE_DAME_FRONT := [2.349094, 48.853186, 22]
# The surveyed square shaft and round cap are just north of the basilica reserve.
const SACRE_COEUR_BELFRY := [2.342974, 48.88716, 8]
const BRIDGES := [
	[2.291240, 48.860355, 2.292910, 48.859277, 35], # Iéna
	[2.286696, 48.856588, 2.288472, 48.854803, 25], # Bir-Hakeim
	[2.297376, 48.862000, 2.296486, 48.863121, 5], # Debilly
	[2.301810, 48.862825, 2.301684, 48.864096, 42], # Alma
	[2.310428, 48.862907, 2.310364, 48.864246, 18], # Invalides
	[2.313464, 48.862976, 2.313625, 48.864311, 40], # Alexandre III
	[2.319129, 48.862751, 2.320057, 48.864002, 34], # Concorde
	[2.329579, 48.859673, 2.330260, 48.860584, 17], # Royal
	[2.340544, 48.856224, 2.341091, 48.856853, 20], # Neuf south
	[2.341418, 48.857204, 2.342379, 48.858379, 20], # Neuf north
]
