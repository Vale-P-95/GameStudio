## What the player has done or said that later scenes ask about: the `Slice`
## object of the dialogue scripts (design/narrative/dialogue/). Saved under
## "story" by GameSession.
class_name StoryState
extends RefCounted
const SaveRead := preload("res://src/core/save/save_read.gd")

## Every value a script writes, with the one a new game starts from.
const DEFAULTS := {
	&"clue_blank_page": false,
	&"pim_guides": false,
	&"told_wild_man": false,
	&"clue_wild_man_page": false,
	&"kappa_bowed": false,
	&"heard_gran": false,
	&"clue_not_in_register": false,
	&"wild_man_choice": "",
	&"binding_seen": false,
	&"landing_seen": false,
	&"tracking_taught": false,
	&"wild_man_advised": false,
	&"wild_man_angry": false,
	&"leshy_offered": false,
	&"leshy_path_open": false,
	&"leshy_clues": 0,
}

var clue_blank_page := false
var pim_guides := false
var told_wild_man := false
var clue_wild_man_page := false
var kappa_bowed := false
var heard_gran := false
var clue_not_in_register := false
var wild_man_choice := ""
var binding_seen := false
var landing_seen := false
var tracking_taught := false
var wild_man_advised := false
var wild_man_angry := false
## Bread and salt on the stump of Cedar Deep; false too for whoever turned their coat.
var leshy_offered := false
var leshy_path_open := false
## How many clues have come out in his ring.
var leshy_clues := 0


## The script lines `$> Slice.catalogue(...)` and `grant_passage(...)` only tell
## the story: in play the formula has already written the page and given the passage.
func catalogue(_creature_id: String) -> void:
	pass


func grant_passage(_creature_id: String) -> void:
	pass


## Somebody told Wren something about a creature: a heard line of its page.
func add_note(creature_id: String, line_id: String) -> void:
	GameSession.bestiary.hear_line(StringName(creature_id), StringName(line_id))


## The page may be written now: who writes it, or leaves it, is the player, in the level.
func offer_catalogue(_creature_id: String) -> void:
	pass


## What somebody teaches Wren; today only the Wild Man does, and only to read tracks.
func teach(lesson: String) -> void:
	if lesson == "tracking":
		tracking_taught = true
	else:
		push_error("StoryState: nobody teaches %s" % lesson)


func save_state() -> Dictionary:
	var state := {}
	for key: StringName in DEFAULTS:
		state[String(key)] = get(key)
	return state


## Values missing from an older save go back to those of a new game.
func load_state(state: Dictionary) -> void:
	for key: StringName in DEFAULTS:
		set(key, _read(state.get(String(key)), DEFAULTS[key]))


static func _read(value: Variant, fallback: Variant) -> Variant:
	match typeof(fallback):
		TYPE_BOOL:
			return SaveRead.as_bool(value, fallback)
		TYPE_INT:
			return SaveRead.as_int(value, fallback)
		_:
			return SaveRead.as_text(value, fallback)
