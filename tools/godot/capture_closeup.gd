## Films Wren from close, three quarters from the front, to judge animation.
##
## Usage (needs a display; in CI or a container wrap with xvfb-run):
##   godot --path . --rendering-driver opengl3 --write-movie out/shot.png \
##     --quit-after 300 -s res://tools/godot/capture_closeup.gd -- <scene> <steps> \
##     [weapons] [creature] [distance]
## <steps> is a comma list of frame:action (attack_light, attack_heavy, block,
## release, dodge, forward, back, stop, sprint, sling, sling_release,
## equip_0, equip_1). <weapons> is "blades" or "-" (the scene's own).
## <creature> is a creature scene spawned <distance> m in front of Wren, or "-".
## Encode at 30 fps for half speed.
extends SceneTree

const BLADES := [
	"res://src/resources/weapons/serpent_blade.tres",
	"res://src/resources/weapons/reed_sickle.tres",
]
## Camera place from Wren, in metres, with Wren facing -Z.
const CAMERA_OFFSET := Vector3(2.9, 1.5, -1.4)

var _steps: Dictionary[int, String] = {}
var _args: PackedStringArray
var _player: Node3D
var _camera: Camera3D
var _frame := 0
var _scene: Node


func _initialize() -> void:
	_args = OS.get_cmdline_user_args()
	for entry in _args[1].split(",", false):
		var pair := entry.split(":")
		_steps[int(pair[0])] = pair[1]
	_scene = (load(_args[0]) as PackedScene).instantiate()
	root.add_child.call_deferred(_scene)


func _physics_process(_delta: float) -> bool:
	_frame += 1
	if _player == null:
		var found := root.find_children("*", "Player", true, false)
		if found.is_empty():
			return false
		_player = found[0]
		_player.set("read_device_input", false)
		_setup()
	var centre := _player.global_position
	_camera.look_at_from_position(centre + CAMERA_OFFSET, centre + Vector3(0, 1.0, -0.3))
	_camera.make_current()
	if _steps.has(_frame):
		_apply(_steps[_frame])
	return false


func _setup() -> void:
	_camera = Camera3D.new()
	_camera.fov = 50.0
	root.add_child(_camera)
	# A soft fill from the camera side: the motion must be readable even where
	# the level is in shade.
	var fill := DirectionalLight3D.new()
	fill.light_energy = 0.5
	fill.rotation = Vector3(deg_to_rad(-25.0), deg_to_rad(115.0), 0.0)
	root.add_child(fill)
	if _args.size() > 2 and _args[2] == "blades":
		var stats: Resource = _player.get("stats").duplicate()
		var weapons: Array[Weapon] = []
		for path in BLADES:
			weapons.append(load(path))
		stats.set("melee_weapons", weapons)
		_player.set("stats", stats)
		_player.call("equip", 0)
	if _args.size() > 3 and _args[3] != "-":
		var creature: Node3D = (load(_args[3]) as PackedScene).instantiate()
		_player.get_parent().add_child(creature)
		var distance := float(_args[4]) if _args.size() > 4 else 2.2
		creature.global_position = _player.global_position + Vector3(0, 0, -distance)


func _apply(action: String) -> void:
	var input: Object = _player.get("input")
	match action:
		"attack_light":
			input.attack_light_pressed = true
		"attack_heavy":
			input.attack_heavy_pressed = true
		"block":
			input.block_held = true
		"release":
			input.block_held = false
		"dodge":
			input.dodge_pressed = true
		"forward":
			input.move = Vector2(0, -1)
		"back":
			input.move = Vector2(0, 1)
		"stop":
			input.move = Vector2.ZERO
		"sprint":
			input.sprint = true
		"sling":
			input.sling_pressed = true
			input.sling_held = true
		"sling_release":
			input.sling_held = false
		"equip_0", "equip_1":
			_player.call("equip", int(action.right(1)))
