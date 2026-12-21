## One way to write a page line: observe, deduce, fight or listen
## (design/mechanics/incontri-e-bestiario.md, section 8).
##
## `key` names what completes the route: a clue id for OBSERVE, a source id
## (dialogue, sign, book) for LISTEN, an event like `part_broken:spines` for
## FIGHT. DEDUCE uses the two notes instead.
class_name DiscoveryRoute
extends Resource

enum Kind { OBSERVE, DEDUCE, FIGHT, LISTEN }

@export var kind := Kind.OBSERVE
@export var key: StringName
## DEDUCE only: the two notebook notes to link, in any order.
@export var note_a: StringName
@export var note_b: StringName
## Where in the world, for level design and hints. Not shown as a task list.
@export var where: String


## True if completing `route_kind` with `route_key` satisfies this route.
func matches(route_kind: Kind, route_key: StringName) -> bool:
	return kind == route_kind and kind != Kind.DEDUCE and key == route_key


## True if linking the two notes satisfies this route.
func matches_link(a: StringName, b: StringName) -> bool:
	if kind != Kind.DEDUCE:
		return false
	return (a == note_a and b == note_b) or (a == note_b and b == note_a)
