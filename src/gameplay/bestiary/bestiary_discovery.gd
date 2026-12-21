## Routes from the world into the Bestiary, and what written lines reveal.
##
## Pure functions over a `Bestiary` (the player's progress) and a
## `BestiaryCatalog` (static pages). Clue spots, combat events and dialogue
## mutations call `route_completed`; UI, lock-on and encounters read
## `reveals_for` (design/mechanics/incontri-e-bestiario.md, section 8).
class_name BestiaryDiscovery
extends RefCounted


## A route was completed in the world (a clue observed, a part broken, a
## tale heard). Observing also adds the clue's note. Seen lines are
## written, heard lines remembered, or written too once Act II allows it
## (`write_heard_lines`). Lines marked `by_choice` are left to dialogue.
## Returns the line ids written or heard.
static func route_completed(
	book: Bestiary,
	catalog: BestiaryCatalog,
	kind: DiscoveryRoute.Kind,
	key: StringName,
	write_heard_lines := false
) -> Array[StringName]:
	var out: Array[StringName] = []
	if kind == DiscoveryRoute.Kind.OBSERVE and catalog.creature_of_note(key) != &"":
		book.add_note(key)
	for pair: Array in catalog.lines_for_route(kind, key):
		var creature: StringName = pair[0]
		var page_line: PageLineData = pair[1]
		var changed := false
		if page_line.by_choice:
			continue
		if page_line.kind == PageLineData.Kind.HEARD and not write_heard_lines:
			changed = book.hear_line(creature, page_line.id)
		else:
			changed = book.add_line(creature, page_line.id)
		if changed:
			out.append(page_line.id)
	return out


## Act II teaches writing what was heard: every remembered heard line is
## written now. Returns the line ids written, page by page.
static func write_heard(book: Bestiary, catalog: BestiaryCatalog) -> Array[StringName]:
	var out: Array[StringName] = []
	for page in catalog.pages:
		for line_id in book.heard_of(page.creature_id):
			if book.add_line(page.creature_id, line_id):
				out.append(line_id)
	return out


## What the written and heard lines of a page help with (D-046: lines never
## change the creature). UI, lock-on and encounters read only this.
static func reveals_for(
	book: Bestiary, catalog: BestiaryCatalog, id: StringName
) -> Array[StringName]:
	var out: Array[StringName] = []
	var page := catalog.page(id)
	if page == null:
		return out
	var known := book.lines_of(id)
	known.append_array(book.heard_of(id))
	for page_line in page.lines:
		if known.has(page_line.id):
			for reveal in page_line.reveals:
				if not out.has(reveal):
					out.append(reveal)
	return out
