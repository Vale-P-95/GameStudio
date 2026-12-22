## Films Wren from close, three quarters from the front, to judge animation.
##
## Usage (needs a display; in CI or a container wrap with xvfb-run):
##   godot --path . --rendering-driver opengl3 --write-movie out/shot.png \
##     --quit-after 300 -s res://tools/godot/capture_closeup.gd -- <scene> <steps> \
##     [weapons] [creature] [distance] [hour] [poi]
## <steps> is a comma list of frame:action (attack_light, attack_heavy, block,
## release, dodge, forward, back, stop, close (walk up to the enemy), sprint, sling, sling_release,
## equip_0, equip_1). <weapons> is "blades" or "-" (the scene's own).
## <creature> is a creature scene placed <distance> m in front of Wren, or "-".
## A creature of that scene already in the level is moved there instead.
## <hour> (0-24) holds the day clock there and brightens the land; <poi> moves
## Wren's spawn point, for lands that have one. The HUD is hidden.
## Encode at 30 fps for half speed.
extends SceneTree

const BLADES := [
	"res://src/resources/weapons/serpent_blade.tres",
	"res://src/resources/weapons/reed_sickle.tres",
]
## Filmic exposure of captured lands.
const CAPTURE_EXPOSURE := 2.2
## How near "close" brings Wren to the enemy's centre, in metres.
const REACH := 2.3
## Camera place from Wren, in metres, with Wren facing -Z.
const CAMERA_OFFSET := Vector3(4.3, 1.8, -0.9)

var _steps: Dictionary[int, String] = {}
var _args: PackedStringArray
var _player: Node3D
var _camera: Camera3D
var _frame := 0
var _scene: Node
var _enemy: Node3D
var _focus := Vector3.ZERO
var _closing := false


func _initialize() -> void:
	_args = OS.get_cmdline_user_args()
	for entry in _args[1].split(",", false):
		var pair := entry.split(":")
		_steps[int(pair[0])] = pair[1]
	_scene = (load(_args[0]) as PackedScene).instantiate()
	if _args.size() > 6:
		_scene.set("spawn_poi", _args[6])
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
	var aim := centre + Vector3(0, 1.0, -0.3)
	if is_instance_valid(_enemy):
		# Both fighters in the picture.
		aim = aim.lerp(_enemy.global_position + Vector3(0, 0.9, 0), 0.4)
	_focus = aim if _frame == 1 else _focus.lerp(aim, 0.08)
	_camera.look_at_from_position(_clear_view(centre), _focus)
	_camera.make_current()
	_hide_hud()
	# Again for a while: the land applies its own start light on its first frames.
	if _frame < 30 and _args.size() > 5:
		_hold_hour(float(_args[5]))
	if _frame == 20 and is_instance_valid(_enemy):
		# Blows turn toward the enemy, as in play.
		_player.get("lock_on").call("set_target", _enemy)
	if _closing:
		_walk_up()
	if _steps.has(_frame):
		_apply(_steps[_frame])
	return false


## Walks toward the enemy and stops where the blades reach.
func _walk_up() -> void:
	var input: Object = _player.get("input")
	var to := _enemy.global_position - _player.global_position
	to.y = 0.0
	if to.length() <= REACH:
		input.move = Vector2.ZERO
		_closing = false
		return
	var local := to.normalized().rotated(Vector3.UP, -float(_player.get("camera_yaw")))
	input.move = Vector2(local.x, local.z)


func _setup() -> void:
	_camera = Camera3D.new()
	_camera.fov = 50.0
	root.add_child(_camera)
	# A soft fill from the camera side: the motion must be readable even where
	# the level is in shade.
	var fill := DirectionalLight3D.new()
	fill.light_energy = 0.9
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
		var distance := float(_args[4]) if _args.size() > 4 else 2.2
		var creature := _find_creature(_args[3])
		if creature != null:
			_enemy = creature
			# It stays at home, or its leash would walk it away: Wren goes to it.
			var spot := creature.global_position + Vector3(0, 0, distance)
			if _scene.has_method("height_at"):
				spot.y = _scene.call("height_at", spot.x, spot.z) + 0.3
			_player.global_position = spot
			return
		creature = (load(_args[3]) as PackedScene).instantiate()
		_player.get_parent().add_child(creature)
		creature.global_position = _player.global_position + Vector3(0, 0, -distance)
		_enemy = creature


func _find_creature(path: String) -> Node3D:
	for node in root.find_children("*", "CharacterBody3D", true, false):
		if node.scene_file_path == path:
			return node
	return null


## The camera's place: on the usual side, or on the other if the land or a
## trunk is in the way.
func _clear_view(centre: Vector3) -> Vector3:
	var chest := centre + Vector3(0, 1.0, 0)
	var space := _camera.get_world_3d().direct_space_state
	for side in [1.0, -1.0]:
		var place: Vector3 = centre + CAMERA_OFFSET * Vector3(side, 1.0, 1.0)
		var query := PhysicsRayQueryParameters3D.create(chest, place, 1)
		if space.intersect_ray(query).is_empty():
			return place
	return centre + CAMERA_OFFSET + Vector3(0, 1.5, 0)


## Text boxes and bars would hide the movement being judged.
func _hide_hud() -> void:
	for node in root.find_children("*", "CanvasLayer", true, false):
		node.visible = false


func _hold_hour(hour: float) -> void:
	for node in root.find_children("*", "DayNightCycle", true, false):
		node.set("day_minutes", 0.0)
		# The software renderer used for captures shows lands far darker.
		node.set("exposure_high_sun", CAPTURE_EXPOSURE)
		node.set("exposure_low_sun", CAPTURE_EXPOSURE)
		node.set("holding", false)
		node.set("time_of_day", hour)
		node.call("apply")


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
		"close":
			_closing = is_instance_valid(_enemy)
		"sprint":
			input.sprint = true
		"sling":
			input.sling_pressed = true
			input.sling_held = true
		"sling_release":
			input.sling_held = false
		"equip_0", "equip_1":
			_player.call("equip", int(action.right(1)))
