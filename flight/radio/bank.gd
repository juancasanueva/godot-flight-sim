extends Resource
## The lines of one speaker, made by pack.gd: id -> versions, each with its subtitle.
@export var title := "" # The name in the subtitles.
@export var texts: Dictionary[String, PackedStringArray] = {}
@export var clips: Dictionary[String, Array] = {}
