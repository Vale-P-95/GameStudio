## Wren keeping low, filmed: down, waiting, the low step with a turn, up again, and down and up
## while walking. She is driven by the same commands the player gives.
##
## Usage (trim what comes before the frame printed as INIZIO):
##   godot --path . --write-movie out.avi --fixed-fps 30 --resolution 1280x720 \
##     res://tools/godot/crouch_film.tscn -- [porto|prova] [gioco|lato|tre|piedi] [destra] [spada]
## `tre` is three quarters from the front, on the side her chest is turned to.
## `destra` films `lato` and `piedi` from her right, as the reference takes are.
## `piedi` is the side view close to the feet, over a grid of 25 cm that shows any slip.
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
## Side views: distance, height of the camera and of what it looks at (m).
const WHOLE := Vector3(4.0, 1.25, 0.85)
const FEET := Vector3(2.3, 0.42, 0.36)
const GRID := """shader_type spatial;
varying vec3 at;
void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 cell = abs(fract(at.xz * 4.0) - 0.5) * 2.0;
	float line = smoothstep(0.95, 0.97, max(cell.x, cell.y));
	ALBEDO = mix(vec3(0.30, 0.28, 0.25), vec3(0.08), line);
	ROUGHNESS = 0.9;
}"""

var _player: Player
var _side: Camera3D
var _framing := WHOLE
var _three_quarters := false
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
	if args.has("piedi"):
		_framing = FEET
		_lay_grid()
	_three_quarters = args.has("tre")
	if args.has("lato") or args.has("piedi") or _three_quarters:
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
	if OS.get_cmdline_user_args().has("destra"):
		out = -out
	if _three_quarters:
		out = Vector3(1.0, 0.0, -1.3).normalized().rotated(Vector3.UP, _yaw)
	_side.global_position = at + out * _framing.x + Vector3.UP * _framing.y
	_side.look_at(at + Vector3.UP * _framing.z)


func _lay_grid() -> void:
	for layer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		(layer as CanvasLayer).visible = false
	var floor_grid := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(60.0, 60.0)
	floor_grid.mesh = plane
	var paint := ShaderMaterial.new()
	paint.shader = Shader.new()
	paint.shader.code = GRID
	floor_grid.material_override = paint
	add_child(floor_grid)
	floor_grid.global_position = _player.global_position * Vector3(1.0, 0.0, 1.0)
	floor_grid.global_position.y = 0.002
