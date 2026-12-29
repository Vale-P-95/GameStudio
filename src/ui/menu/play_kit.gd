## Gives a level what it needs to be played from the menu: HUD, the book and
## the hints where the scene has none of its own, and the pause menu.
class_name PlayKit
extends RefCounted


## Builds the land at `path` as the current scene, ready to play. Wren starts at `spot` when
## given, else where the land puts her. A Vector2 is a point (x, z) on the ground that becomes
## her own start and restart point, looking `view` degrees (the menu's way into a village); with a
## `view` a Vector3 is one too. `light` is the light preset the land opens with, "" for its own.
static func open_land(
	tree: SceneTree, path: String, spot: Variant = null, view := NAN, light := ""
) -> Node:
	var level: Node = (load(path) as PackedScene).instantiate()
	if light != "":
		level.set(&"start_preset" if level is StillmereWorld else &"preset", light)
	tree.root.add_child(level)
	tree.current_scene = level
	attach(level)
	var player := level.get("player") as Player
	if player != null and spot is Vector3:
		player.global_position = spot + Vector3.UP * 0.3
		if not is_nan(view):
			_start_here(player, deg_to_rad(view))
	elif player != null and spot is Vector2:
		var height: float = level.call(&"height_at", spot.x, spot.y)
		player.global_position = Vector3(spot.x, height + 0.3, spot.y)
		_start_here(player, 0.0 if is_nan(view) else deg_to_rad(view))
	return level


## Where Wren stands becomes her start and restart point, looking along `yaw`.
static func _start_here(player: Player, yaw: float) -> void:
	player.spawn_point = player.global_transform
	player.visual.rotation.y = yaw
	player.reset_physics_interpolation()
	if player.traversal != null:
		player.traversal.forget_fall()
	if player.camera_rig != null:
		player.camera_rig.yaw = yaw
		player.camera_rig.snap()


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
	LandPassages.attach(level, player)
	if level.find_children("*", "PauseMenu", false, false).is_empty():
		var pause := PauseMenu.new()
		pause.name = "PauseMenu"
		level.add_child(pause)
	GameSession.graphics.apply_picture(level.get_viewport(), level)


static func _save_at_rest(_poi: String, _light: String, level: Node, player: Player) -> void:
	GameSession.journey.note(level.scene_file_path, player.global_position)
	GameSession.save_game()


static func _child_of(level: Node, node_name: String) -> Node:
	return level.get_node_or_null(node_name)
