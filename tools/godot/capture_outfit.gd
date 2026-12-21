## Shows Wren in one look, turned towards the camera, for Movie Maker captures.
##
## Usage (needs a display; in a container wrap with xvfb-run):
##   godot --path . --write-movie out/look.png --quit-after 40 \
##     -s res://tools/godot/capture_outfit.gd -- <outfit.tres> [weapon_index]
## The last frame is the evidence screenshot.
extends SceneTree

const SCENE := "res://src/levels/test_range/test_range.tscn"

var _outfit_path := ""
var _weapon := 0
## Untyped: typing Player here would compile it before the autoloads exist.
var _player: Node3D
var _frame := 0


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	_outfit_path = args[0] if args.size() > 0 else ""
	_weapon = int(args[1]) if args.size() > 1 else 0
	root.add_child.call_deferred((load(SCENE) as PackedScene).instantiate())


func _physics_process(_delta: float) -> bool:
	_frame += 1
	if _player == null:
		var found := root.find_children("*", "Player", true, false)
		if found.is_empty():
			return false
		_player = found[0]
		_player.read_device_input = false
		var rig: Node = _player.get_node("EquipmentRig")
		if _outfit_path != "":
			rig.apply_outfit(load(_outfit_path))
		_player.equip(_weapon)
	# Face the camera: the camera sits behind Wren, so turn the body around.
	(_player.get("visual") as Node3D).rotation.y = float(_player.get("camera_yaw")) + PI * 0.85
	return false
