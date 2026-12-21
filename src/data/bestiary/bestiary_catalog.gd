## Every Bestiary page, looked up by creature, route or note.
class_name BestiaryCatalog
extends Resource

@export var pages: Array[BestiaryPage] = []


func page(creature_id: StringName) -> BestiaryPage:
	for item in pages:
		if item.creature_id == creature_id:
			return item
	return null


## Creature whose page owns `note_id`, or empty.
func creature_of_note(note_id: StringName) -> StringName:
	for item in pages:
		if item.has_note(note_id):
			return item.creature_id
	return &""


## Pairs [creature_id, PageLineData] that a completed route writes.
func lines_for_route(kind: DiscoveryRoute.Kind, key: StringName) -> Array:
	var out := []
	for item in pages:
		for page_line in item.lines:
			for route in page_line.routes:
				if route.matches(kind, key):
					out.append([item.creature_id, page_line])
					break
	return out


## The line of `creature_id` deduced by linking the two notes, or null.
func line_for_link(creature_id: StringName, a: StringName, b: StringName) -> PageLineData:
	var item := page(creature_id)
	if item == null:
		return null
	for page_line in item.lines:
		for route in page_line.routes:
			if route.matches_link(a, b):
				return page_line
	return null
