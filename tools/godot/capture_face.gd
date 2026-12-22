## Close-up of Wren's face in game, for the face checks before a merge
## (REGOLE §3: primi piani di volto e occhi in Godot).
##
## Usage (needs a display; in a container wrap with xvfb-run):
##   godot --path . --write-movie out/face.png --quit-after 40 \
##     -s res://tools/godot/capture_face.gd -- <outfit.tres> [yaw_degrees]
## The last frame is the evidence screenshot. yaw 0 = front, 35 = three quarters.
extends SceneTree

const SCENE := "res://src/levels/test_range/test_range.tscn"
## Face centre above the DEF-head bone, in metres.
const FACE_OFFSET := 0.07
const DISTANCE := 0.8
## The idle clip turns the head about 40 degrees away from the body axis.
const IDLE_HEAD_TURN := deg_to_rad(40.0)
## The idle clip looks down: the camera sits a little lower than the face.
const CAMERA_DROP := 0.16

var _outfit_path := ""
var _yaw := 0.0
## Untyped: typing Player here would compile it before the autoloads exist.
var _player: Node3D
var _camera: Camera3D
var _skeleton: Skeleton3D


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	_outfit_path = args[0] if args.size() > 0 else ""
	_yaw = deg_to_rad(float(args[1])) if args.size() > 1 else 0.0
	root.add_child.call_deferred((load(SCENE) as PackedScene).instantiate())


func _physics_process(_delta: float) -> bool:
	if _player == null:
		var found := root.find_children("*", "Player", true, false)
		if found.is_empty():
			return false
		_player = found[0]
		_player.read_device_input = false
		if _outfit_path != "":
			_player.get_node("EquipmentRig").apply_outfit(load(_outfit_path))
		_skeleton = _player.find_children("*", "Skeleton3D", true, false)[0]
		_camera = Camera3D.new()
		_camera.fov = 30.0
		root.add_child(_camera)
	var visual := _player.get("visual") as Node3D
	var bone := _skeleton.find_bone("DEF-head")
	var head := (_skeleton.global_transform * _skeleton.get_bone_global_pose(bone)).origin
	head += Vector3.UP * FACE_OFFSET
	# The model faces -Z of the visual node; the idle clip turns the head.
	var forward := -visual.global_transform.basis.z
	forward.y = 0.0
	forward = forward.normalized().rotated(Vector3.UP, IDLE_HEAD_TURN + _yaw)
	_camera.global_position = head + forward * DISTANCE - Vector3.UP * CAMERA_DROP
	_camera.look_at(head, Vector3.UP)
	_camera.make_current()
	return false
