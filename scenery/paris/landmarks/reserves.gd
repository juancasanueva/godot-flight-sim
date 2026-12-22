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
	# The survey drops the mapped footprints of these in outlines.json.
	[2.346102, 48.846199, 20], # Panthéon
	[2.235874, 48.892565, 40], # Grande Arche
	[2.324465, 48.870028, 20], # Madeleine
	[2.331717, 48.872017, 40], # Palais Garnier
	[2.352440, 48.860530, 25], # Centre Pompidou
	[2.312378, 48.866158, 60], # Grand Palais
	[2.314923, 48.866026, 30], # Petit Palais
	[2.326537, 48.859929, 35], # Musée d'Orsay
	[2.388656, 48.894568, 18], # Géode
	[2.312546, 48.855028, 30], # Dôme des Invalides
	[2.369139, 48.853166, 12], # July Column
	[2.329438, 48.867473, 8], # Vendôme Column
	[2.263314, 48.876673, 45], # Fondation Louis Vuitton
	[2.345023, 48.855388, 12], # Sainte-Chapelle
	[2.348917, 48.857998, 9], # Tour Saint-Jacques
	[2.360090, 48.924460, 150], # Stade de France
	[2.253030, 48.841440, 100], # Parc des Princes
	[2.394178, 48.891847, 50], # Philharmonie
	[2.332270, 48.884050, 12], # Moulin Rouge
]
const OUTLINES := preload("res://scenery/paris/landmarks/outlines.json")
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
	# Added with the visual overhaul. A sixth value is the number of traffic
	# lanes where the deck's width does not tell.
	[2.332502, 48.858835, 2.333211, 48.859876, 33], # Carrousel
	[2.337905, 48.859076, 2.337258, 48.857840, 10, 0], # Arts
	[2.347005, 48.857034, 2.346516, 48.856238, 30], # Change
	[2.348817, 48.856522, 2.348345, 48.855713, 20], # Notre-Dame
	[2.350802, 48.855833, 2.350279, 48.855127, 20], # Arcole
	[2.344811, 48.854294, 2.344399, 48.853860, 30], # Saint-Michel
	[2.347007, 48.853440, 2.346843, 48.853174, 20], # Petit-Pont
	[2.348565, 48.852766, 2.348341, 48.852463, 18, 0], # Double
	[2.351780, 48.851808, 2.351471, 48.851373, 17], # Archevêché
	[2.353198, 48.852849, 2.352277, 48.852664, 14, 0], # Saint-Louis
	[2.354702, 48.854136, 2.354082, 48.853506, 16], # Louis-Philippe
	[2.357593, 48.853073, 2.357091, 48.852501, 23], # Marie
	[2.358933, 48.850070, 2.357349, 48.849583, 20], # Sully south
	[2.360961, 48.850715, 2.360063, 48.850452, 20], # Sully north
	[2.355872, 48.851106, 2.355152, 48.850284, 23], # Tournelle
	[2.366728, 48.845320, 2.365242, 48.844500, 31], # Austerlitz
	[2.369932, 48.843018, 2.368404, 48.842204, 33], # Charles de Gaulle
	[2.375647, 48.838459, 2.374113, 48.837642, 40], # Bercy
	[2.381808, 48.833321, 2.380222, 48.832476, 22], # Tolbiac
	[2.387863, 48.828393, 2.386189, 48.827562, 38], # National
	[2.378827, 48.835679, 2.377237, 48.834801, 12, 0], # Simone de Beauvoir
	[2.325068, 48.862321, 2.324401, 48.861420, 13, 0], # Léopold Sédar Senghor
	[2.279118, 48.850874, 2.281025, 48.849704, 30], # Grenelle
	[2.276372, 48.846319, 2.274671, 48.847046, 20], # Mirabeau
	[2.269284, 48.838917, 2.267528, 48.839726, 26], # Garigliano
	[2.281642, 48.852687, 2.284691, 48.852296, 12, 0], # Rouelle, railway
	[2.389927, 48.826849, 2.388125, 48.826218, 40], # Amont
	[2.262920, 48.834974, 2.265120, 48.834873, 40], # Aval
	[2.368603, 48.843983, 2.367137, 48.843114, 10, 0], # Viaduc d'Austerlitz, Métro
]
