## Loads a scene, plays scripted player input and lets Movie Maker record it.
##
## Usage (needs a display; in CI or a container wrap with xvfb-run):
##   godot --path . --rendering-driver opengl3 --write-movie out/shot.png \
##     --quit-after 120 -s res://tools/godot/capture_scene.gd -- <scene> <steps>
## <steps> is a comma list of frame:action, e.g. "20:lock_on,40:move_forward".
## Actions: lock_on, dodge, attack_light, attack_heavy, block, move_forward,
## move_stop, move_back (turns around, to brake a sprint), near_creature (puts Wren 6 m in front of the first Creature,
## facing it), close_creature (same, 2.2 m), far_creature (same, 12 m, for giants), yield_creature (Resolve to 0),
## interact (holds the formula button), bestiary (opens the book),
## sprint, move_left, move_right, jump, course_vault, course_slide, course_ledge,
## course_climb (start spots on the traversal course), near_kappa (Wren 4.5 m
## in front of the node named Kappa, facing it), bow (the bow gesture),
## hint_<id> (shows that onboarding hint), help (opens the book on its help
## page), map (opens the book on its map page), language_<code> (switches
## the game language), presets (opens the comfort preset screen), wren_falls
## (Wren's Ink to zero), wren_hurt (Wren loses a quarter of her max Ink),
## wading (pretends Wren stands in 0.4 m of water, for the wake rings),
## next_phase (the first creature drops to its next phase threshold, with
## a breather cut to 0.1 s so the shot reaches the new moves; breather is the
## same drop with the breather kept).
## The last frame of the sequence is the evidence screenshot.
extends SceneTree

## Start spots on the traversal course, local to it.
const COURSE_SPOTS := {
	"course_vault": Vector3(0.0, 0.1, 14.0),
	"course_slide": Vector3(0.0, 0.1, 1.5),
	"course_ledge": Vector3(0.0, 0.1, -9.0),
	"course_climb": Vector3(0.0, 0.1, -18.0),
}

var _player: Node
var _steps: Dictionary[int, String] = {}
var _frame := 0


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var scene_path := args[0] if args.size() > 0 else "res://src/levels/test_range/test_range.tscn"
	if args.size() > 1:
		for entry in args[1].split(",", false):
			var pair := entry.split(":")
			_steps[int(pair[0])] = pair[1]
	var scene: PackedScene = load(scene_path)
	root.add_child.call_deferred(scene.instantiate())


func _physics_process(_delta: float) -> bool:
	_frame += 1
	if _player == null:
		var found := root.find_children("*", "Player", true, false)
		if found.is_empty():
			return false
		_player = found[0]
		_player.read_device_input = false
	if _steps.has(_frame):
		_apply(_steps[_frame])
	return false


func _apply(action: String) -> void:
	var input: Object = _player.get("input")
	match action:
		"lock_on":
			input.lock_on_pressed = true
		"dodge":
			input.dodge_pressed = true
		"attack_light":
			input.attack_light_pressed = true
		"attack_heavy":
			input.attack_heavy_pressed = true
		"heavy_hold":
			input.attack_heavy_pressed = true
			input.attack_heavy_held = true
		"stun_creature":
			var stunned := _first_creature()
			if stunned != null:
				var res: Object = stunned.get("resolve")
				res.call("damage_posture", float(res.get("max_poise")) * 2.0)
		"sling_tap":
			input.sling_pressed = true
		"sling_aim":
			input.sling_pressed = true
			input.sling_held = true
		"tool_1", "tool_2", "tool_3", "tool_4":
			input.tool_pressed = int(action.right(1)) - 1
		"heavy_release":
			input.attack_heavy_held = false
		"block":
			input.block_held = true
		"move_forward":
			input.move = Vector2(0, -1)
		"near_creature":
			_place_near_creature(6.0)
		"close_creature":
			_place_near_creature(2.2)
		"far_creature":
			_place_near_creature(12.0)
		"near_kappa":
			_place_near_creature(4.5, root.find_child("Kappa", true, false) as Node3D)
		"bow":
			input.bow_pressed = true
		"yield_creature":
			var creature := _first_creature()
			if creature != null:
				var resolve: Object = creature.get("resolve")
				resolve.call("apply_tale_action", resolve.get("max_resolve"))
		"next_phase", "breather":
			var boss := _first_creature()
			if boss != null:
				if action == "next_phase" and "breather_time" in boss:
					boss.set("breather_time", 0.1)
				var res: Object = boss.get("resolve")
				var data: Object = boss.get("data")
				var thresholds: Array = data.get("phase_thresholds")
				var ratio: float = res.call("ratio")
				for threshold: float in thresholds:
					if ratio > threshold:
						var target_ratio := threshold - 0.005
						res.call("apply_tale_action", (ratio - target_ratio) * res.get("max_resolve"))
						break
		"interact":
			input.interact_held = true
		"sprint":
			input.sprint = true
		"move_left":
			input.move = Vector2(-1, 0)
		"move_right":
			input.move = Vector2(1, 0)
		"jump":
			input.jump_pressed = true
		"bestiary":
			var panels := root.find_children("*", "BestiaryPanel", true, false)
			if not panels.is_empty():
				panels[0].call("toggle")
		"move_back":
			input.move = Vector2(0, 1)
		"move_stop":
			input.move = Vector2.ZERO
			input.block_held = false
		"course_vault", "course_slide", "course_ledge", "course_climb":
			_place_on_course(COURSE_SPOTS[action])
		"help":
			var books := root.find_children("*", "BestiaryPanel", true, false)
			if not books.is_empty():
				books[0].call("toggle")
				books[0].call("show_help")
		"map":
			var maps := root.find_children("*", "BestiaryPanel", true, false)
			if not maps.is_empty():
				maps[0].call("toggle")
				maps[0].call("show_map")
		"presets":
			root.get_node("GameSession").call("open_presets")
		"wren_falls":
			var health: Object = _player.get("health")
			health.call("spend", health.get("current"))
		"wading":
			_player.set("water_surface_y", _player.global_position.y + 0.4)
		"wren_hurt":
			var hurt: Object = _player.get("health")
			hurt.call("spend", float(hurt.get("max_health")) * 0.25)
		_:
			var session := root.get_node("GameSession")
			if action.begins_with("hint_"):
				session.get("hints").call("request", StringName(action.trim_prefix("hint_")))
			elif action.begins_with("language_"):
				session.get("language").call("set_language", action.trim_prefix("language_"))


func _first_creature() -> Node3D:
	var creatures := root.find_children("*", "Creature", true, false)
	return creatures[0] if not creatures.is_empty() else null


## Puts Wren on the traversal course, facing along it (-Z).
func _place_on_course(spot: Vector3) -> void:
	var course := root.find_child("TraversalCourse", true, false) as Node3D
	if course == null:
		return
	_player.global_position = course.global_position + spot
	_player.get("visual").set("rotation", Vector3.ZERO)
	_player.get("camera_rig").set("yaw", 0.0)


func _place_near_creature(distance: float, creature: Node3D = null) -> void:
	# Untyped on purpose: typed game classes would compile before the
	# autoloads exist when this runs as a --script.
	if creature == null:
		creature = _first_creature()
	if creature == null:
		return
	var forward: Vector3 = creature.call("facing")
	var spot := creature.global_position + forward * distance
	_player.global_position = spot + Vector3.UP * 0.1
	var to := creature.global_position - spot
	_player.get("camera_rig").set("yaw", atan2(-to.x, -to.z))
	_player.get("visual").set("rotation", Vector3(0.0, atan2(-to.x, -to.z), 0.0))
