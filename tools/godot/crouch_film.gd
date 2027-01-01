## Wren keeping low, filmed: down, waiting, the low step with a turn, up again, and down and up
## while walking. She is driven by the same commands the player gives.
##
## Usage (trim what comes before the frame printed as INIZIO):
##   godot --path . --write-movie out.avi --fixed-fps 30 --resolution 1280x720 \
##     res://tools/godot/crouch_film.tscn -- [porto|prova] [gioco|lato] [spada]
extends Node3D

const HARBOUR := "res://src/levels/narrows_porto/narrows_porto.tscn"
const RANGE := "res://src/levels/test_range/test_range.tscn"
## Second, and what the player does from there: pace (0 still, 1 forward), look (degrees), press.
const ACTS := [
	[0.0, 0.0, 0.0, false],
	[0.8, 0.0, 0.0, true],
	[2.6, 1.0, 0.0, false],
	[5.2, 1.0, 28.0, false],
	[7.0, 1.0, 0.0, false],
	[8.4, 0.0, 0.0, false],
	[9.6, 0.0, 0.0, true],
	[10.8, 1.0, 0.0, false],
	[12.0, 1.0, 0.0, true],
	[14.0, 1.0, 0.0, true],
	[15.2, 0.0, 0.0, false],
]
const LASTS := 15.8
const SETTLE := 1.0

var _player: Player
var _side: Camera3D
var _time := -SETTLE
var _act := -1
var _yaw := 0.0


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var harbour := not args.has("prova")
	# On a machine without a graphics card the whole harbour has to fit in the common memory.
	if RenderingServer.get_video_adapter_name().contains("llvmpipe"):
		PipelineWarmup.process_mode = Node.PROCESS_MODE_DISABLED
		GameSession.graphics.auto = false
		GameSession.graphics.automatic = null
		GameSession.graphics.quality = GraphicsSettings.Quality.MEDIUM
	var level := (load(HARBOUR if harbour else RANGE) as PackedScene).instantiate()
	add_child(level)
	_player = level.find_child("Player", true, false) as Player
	if harbour:
		_player = (level as NarrowsPorto).player
		level.get_node("Overlay").visible = false
		(level as NarrowsPorto).go_to("Banchina")
		_player.global_position = Vector3(23.0, 3.6, -7.3)
		_yaw = PI * 0.5
	for screen in get_tree().root.find_children("*", "PresetScreen", true, false):
		screen.queue_free()
	get_tree().paused = false
	_player.read_device_input = false
	_player.visual.rotation.y = _yaw
	_player.camera_rig.yaw = _yaw
	_player.reset_physics_interpolation()
	_player.camera_rig.snap()
	if args.has("spada"):
		_player.weapon_drawn = true
	if args.has("lato"):
		_side = Camera3D.new()
		_side.fov = 38.0
		_side.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(_side)


func _physics_process(delta: float) -> void:
	if _time < 0.0 and _time + delta >= 0.0:
		print("INIZIO ", Engine.get_frames_drawn())
	_time += delta
	_player.input.walking = true
	while _act + 1 < ACTS.size() and _time >= float(ACTS[_act + 1][0]):
		_act += 1
		_player.input.crouch_pressed = ACTS[_act][3]
	var act: Array = ACTS[maxi(_act, 0)]
	_player.input.move = Vector2(0.0, -float(act[1]))
	var look := _yaw + deg_to_rad(float(act[2]))
	_player.camera_rig.yaw = lerp_angle(_player.camera_rig.yaw, look, 1.0 - exp(-3.0 * delta))
	if _time >= LASTS:
		print("FINE ", Engine.get_frames_drawn())
		get_tree().quit()


func _process(_delta: float) -> void:
	if _side == null:
		return
	_side.current = true
	var at := _player.get_global_transform_interpolated().origin
	# Her left side: on the quay it is the one toward the sea.
	var out := Vector3.LEFT.rotated(Vector3.UP, _yaw)
	_side.global_position = at + out * 4.0 + Vector3.UP * 1.25
	_side.look_at(at + Vector3.UP * 0.85)
