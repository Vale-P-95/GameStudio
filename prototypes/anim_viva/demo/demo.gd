## Side by side: on the left the model as Godot plays it, on the right the same
## clip with pose memory. Creatures are read from the game's assets at run time.
## Arguments after "--": --creature=kelpie --shots=DIR (renders a scripted run to
## numbered JPEGs and quits, to be run with --fixed-fps 60)
## --mode=all|flesh|smear|muscle|map
extends Node3D

const FPS := 60.0
const CAMERA_FROM := Vector3(1.6, 0.55, 2.9)
const ASSET := "../../assets/art/creatures/%s/%s_rigged.glb"

var _actors: Array = []  # [pivot, AnimationPlayer]
var _living: LivingBody
var _camera: Camera3D
var _time := 0.0
var _script: Array = []  # [start, clip]
var _clip := ""
var _size := 2.0
var _shots := ""
var _frame := 0
var _mode := "all"
var _blows: Array[String] = []
var _creature := "kelpie"


func _ready() -> void:
	for argument in OS.get_cmdline_user_args():
		var pair := argument.trim_prefix("--").split("=", true, 1)
		match pair[0]:
			"creature": _creature = pair[1]
			"shots": _shots = pair[1]
			"mode": _mode = pair[1]
	var path := ProjectSettings.globalize_path("res://").path_join(ASSET % [_creature, _creature]).simplify_path()
	for i in 2:
		var document := GLTFDocument.new()
		var state := GLTFState.new()
		if document.append_from_file(path, state) != OK:
			push_error("cannot read %s (git lfs pull?)" % path)
			get_tree().quit(1)
			return
		var model := document.generate_scene(state)
		var pivot := Node3D.new()
		add_child(pivot)
		pivot.add_child(model)
		var player: AnimationPlayer = model.find_children("*", "AnimationPlayer", true, false)[0]
		player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		var skeleton: Skeleton3D = model.find_children("*", "Skeleton3D", true, false)[0]
		skeleton.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_IDLE
		_actors.append([pivot, player])
		if i == 1:
			_living = LivingBody.attach(model)
		for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
			_size = maxf(_size, mesh.get_aabb().size.length() * 0.6)
	if _mode not in ["all", "map"]:
		_living.set_parameter(&"flesh_amount", 1.0 if _mode == "flesh" else 0.0)
		_living.set_parameter(&"muscle_amount", 0.22 if _mode == "muscle" else 0.0)
	if _mode == "map":
		_living.set_parameter(&"show_map", true)
	_build_stage()
	var attack := "Attack"
	var second := "Hit"
	var player: AnimationPlayer = _actors[0][1]
	# A tail sweep, if the creature has one, shows the stroke best.
	for name_ in player.get_animation_list():
		if name_.ends_with("sweep"):
			attack = name_
		if name_.ends_with("gore"):
			second = name_
	_script = [[0.0, "Idle"], [1.0, "Run"], [3.2, "Idle"], [4.2, attack], [6.0, second], [7.8, "Idle"]]
	_blows = [attack, second]
	if not player.has_animation("Run"):
		_script = [[0.0, "Idle"], [1.0, "Walk"], [3.2, "Idle"], [4.2, "Laugh"], [7.8, "Idle"]]
	if not _shots.is_empty():
		DirAccess.make_dir_recursive_absolute(_shots)


func _build_stage() -> void:
	var environment := WorldEnvironment.new()
	environment.environment = Environment.new()
	environment.environment.background_mode = Environment.BG_COLOR
	environment.environment.background_color = Color(0.62, 0.6, 0.55)
	environment.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.environment.ambient_light_color = Color(0.75, 0.75, 0.8)
	environment.environment.ambient_light_energy = 0.7
	add_child(environment)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-45, 35, 0)
	sun.light_energy = 1.3
	sun.shadow_enabled = true
	add_child(sun)
	var floor_mesh := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(60, 60)
	var ground := StandardMaterial3D.new()
	ground.albedo_color = Color(0.42, 0.38, 0.3)
	plane.material = ground
	floor_mesh.mesh = plane
	add_child(floor_mesh)
	_camera = Camera3D.new()
	_camera.fov = 20.0
	add_child(_camera)
	var layer := CanvasLayer.new()
	add_child(layer)
	for i in 2:
		var label := Label.new()
		label.text = ["Godot oggi", "Con memoria della posa"][i]
		label.add_theme_font_size_override("font_size", 28)
		label.position = Vector2(200 if i == 0 else 780, 660)
		layer.add_child(label)


func _process(delta: float) -> void:
	if _actors.is_empty():
		return
	if not _shots.is_empty():
		delta = 1.0 / FPS
	_time += delta
	var total := 8.4
	if _shots.is_empty() and _time > total:
		_time = 0.0
		_clip = ""
		_living.memory.reset()
	var wanted := "Idle"
	for step in _script:
		if _time >= step[0]:
			wanted = step[1]
	# The run is real: the body starts, turns sharply and brakes.
	var path := _path(_time)
	var ahead := _path(_time + 0.05) - path
	var heading := Vector3(ahead.x, 0, ahead.z)
	for i in 2:
		var pivot: Node3D = _actors[i][0]
		var player: AnimationPlayer = _actors[i][1]
		# Across the camera's view, so both stand at the same distance from it.
		var side := Vector3(CAMERA_FROM.z, 0, -CAMERA_FROM.x).normalized() * (i * 2 - 1) * _size * 0.78
		pivot.position = path + side
		if heading.length() > 0.002:
			pivot.rotation.y = lerp_angle(pivot.rotation.y, atan2(heading.x, heading.z), 1.0 - exp(-12.0 * delta))
		if wanted != _clip and player.has_animation(wanted):
			player.get_animation(wanted).loop_mode = Animation.LOOP_LINEAR if wanted in ["Idle", "Run", "Walk"] else Animation.LOOP_NONE
			player.play(wanted, 0.12)
		player.advance(delta)
	_clip = wanted
	# Strokes only on the blows, as the game would do in its striking windows.
	_living.smear(1.5 if wanted in _blows and _mode in ["all", "smear"] else 0.0)
	var focus := path + Vector3(0, _size * 0.3, 0)
	_camera.position = focus + CAMERA_FROM * _size * 1.65
	_camera.look_at(focus)
	if not _shots.is_empty():
		_capture()
		_report()
		if _time >= total:
			print("cpu pose memory (last frame): %d us" % _living.memory.last_cost_usec)
			get_tree().quit()


## Twice a second: how far the flesh and the past pose are from the bones.
func _report() -> void:
	if _frame % 12 != 0:
		return
	var skeleton := _living.skeleton
	var lag := 0.0
	var travel := 0.0
	var bend := 0.0
	for i in skeleton.get_bone_count():
		var at := skeleton.global_transform * skeleton.get_bone_global_pose(i).origin
		lag = maxf(lag, at.distance_to(_living.memory.lagged[i].origin))
		travel = maxf(travel, at.distance_to(_living.memory.past[i].origin))
		bend = maxf(bend, _living.memory.flex[i])
	print("t=%.1f %s lag=%.3f travel=%.3f bend=%.2f" % [_time, _clip, lag, travel, bend])


func _path(t: float) -> Vector3:
	var run := clampf(t - 1.0, 0.0, 2.2)
	var speed := _size * 1.3
	# Forward, then a hard turn, then a dead stop.
	if run < 1.2:
		return Vector3(0, 0, run * speed)
	return Vector3((run - 1.2) * speed, 0, 1.2 * speed)


func _capture() -> void:
	var frame := _frame
	_frame += 1
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("%s/f%04d.jpg" % [_shots, frame], 0.9)
