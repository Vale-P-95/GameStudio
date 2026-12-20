## Loads a scene, plays scripted player input and lets Movie Maker record it.
##
## Usage (needs a display; in CI or a container wrap with xvfb-run):
##   godot --path . --rendering-driver opengl3 --write-movie out/shot.png \
##     --quit-after 120 -s res://tools/godot/capture_scene.gd -- <scene> <steps>
## <steps> is a comma list of frame:action, e.g. "20:lock_on,40:move_forward".
## Actions: lock_on, dodge, attack_light, attack_heavy, block, move_forward,
## move_stop. The last frame of the sequence is the evidence screenshot.
extends SceneTree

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
	var input: PlayerInput = _player.input
	match action:
		"lock_on":
			input.lock_on_pressed = true
		"dodge":
			input.dodge_pressed = true
		"attack_light":
			input.attack_light_pressed = true
		"attack_heavy":
			input.attack_heavy_pressed = true
		"block":
			input.block_held = true
		"move_forward":
			input.move = Vector2(0, -1)
		"move_stop":
			input.move = Vector2.ZERO
			input.block_held = false
