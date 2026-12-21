## Static content of one Bestiary page: what can be written on it and how.
##
## The player's progress lives in `Bestiary`; this never changes in play.
class_name BestiaryPage
extends Resource

@export var creature_id: StringName
@export var display_name: String
## Warden pages confirm deductions only in blocks of three (I-32).
@export var warden := false
@export_multiline var as_found: String
@export var lines: Array[PageLineData] = []
## Notes that observations on this page can produce.
@export var notes: Array[NoteData] = []
@export var tale_versions: Array[TaleVersion] = []
## Real myth and source, in the curator's hand.
@export_multiline var curator_note: String


func line(line_id: StringName) -> PageLineData:
	for item in lines:
		if item.id == line_id:
			return item
	return null


func has_note(note_id: StringName) -> bool:
	for item in notes:
		if item.id == note_id:
			return true
	return false
