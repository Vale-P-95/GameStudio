## Gives a level what it needs to be played from the menu: HUD, the book and
## the hints where the scene has none of its own, and the pause menu.
class_name PlayKit
extends RefCounted


## Builds the land at `path` as the current scene, ready to play. Wren starts at `spot` when
## given (a Vector2 is a point x, z on the ground), else where the land puts her. With `view_degrees`, `spot` also becomes her restart
## point and she looks that way (the menu's way into the middle of a village).
static func open_land(
	tree: SceneTree, path: String, spot: Variant = null, view_degrees := NAN
) -> Node:
	var level: Node = (load(path) as PackedScene).instantiate()
	tree.root.add_child(level)
	tree.current_scene = level
	attach(level)
	if spot != null and level.get("player") is Node3D:
		if spot is Vector2:
			spot = Vector3(spot.x, level.call(&"height_at", spot.x, spot.y), spot.y)
		var at: Vector3 = spot + Vector3.UP * 0.3
		if is_nan(view_degrees):
			(level.get("player") as Node3D).global_position = at
		else:
			(level.get("player") as Player).start_at(at, deg_to_rad(view_degrees))
	return level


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
		# A land may bring its own book deeper in its tree: never two.
		if level.find_children("*", "BestiaryPanel", true, false).is_empty():
			var book := BestiaryPanel.new()
			book.name = "BestiaryPanel"
			level.add_child(book)
		if _child_of(level, "HintDirector") == null:
			var hints := HintDirector.new()
			hints.name = "HintDirector"
			hints.player = player
			level.add_child(hints)
	if player != null and level.has_signal(&"rested"):
		# Reading at rest is the save (story bible).
		level.connect(&"rested", _save_at_rest.bind(level, player))
	var pause := PauseMenu.new()
	pause.name = "PauseMenu"
	level.add_child(pause)
	GameSession.graphics.apply_picture(level.get_viewport(), level)


static func _save_at_rest(_poi: String, _light: String, level: Node, player: Player) -> void:
	GameSession.journey.note(level.scene_file_path, player.global_position)
	GameSession.save_game()


static func _child_of(level: Node, node_name: String) -> Node:
	return level.get_node_or_null(node_name)
