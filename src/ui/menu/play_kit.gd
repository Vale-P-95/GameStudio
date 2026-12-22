## Gives a level what it needs to be played from the menu: HUD, the book and
## the hints where the scene has none of its own, and the pause menu.
class_name PlayKit
extends RefCounted


## Adds the missing pieces to `level`, which must already be in the tree.
static func attach(level: Node) -> void:
	var player := level.get("player") as Player
	if player == null:
		player = level.get_node_or_null("Player") as Player
	if player != null:
		if _child_of(level, "Hud") == null:
			var hud := Hud.new()
			hud.name = "Hud"
			hud.player = player
			level.add_child(hud)
		if _child_of(level, "BestiaryPanel") == null:
			var book := BestiaryPanel.new()
			book.name = "BestiaryPanel"
			level.add_child(book)
		if _child_of(level, "HintDirector") == null:
			var hints := HintDirector.new()
			hints.name = "HintDirector"
			hints.player = player
			level.add_child(hints)
	var pause := PauseMenu.new()
	pause.name = "PauseMenu"
	level.add_child(pause)
	GameSession.graphics.apply_picture(level.get_viewport(), level)


static func _child_of(level: Node, node_name: String) -> Node:
	return level.get_node_or_null(node_name)
