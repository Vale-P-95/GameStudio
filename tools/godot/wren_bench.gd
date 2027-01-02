## Wren comparison bench: the real player, driven by scripted input, seen from
## the side, the front, the back and close on the right arm.
##
## Every version of Wren (clips, model, weights, animator code) is filmed with
## the same moves, cameras and light, so two videos can be compared frame by
## frame. See tools/godot/wren_bench.md for how to run it.
extends Node3D

const PLAYER := preload("res://src/gameplay/player/player.tscn")
const OUTFIT_PATH := "res://src/resources/equipment/outfits/outfit_%s.tres"
const PANEL := Vector2i(360, 540)
const FPS := 60
## Idle frames between two moves, not reported: the pose and the cloth settle.
const SETTLE := 60
## Each move is a list of [seconds, input fields]. "jump" and "dodge" press once
## at the start of their step; "move" is 1 forward, -1 back.
const MOVES := {
	"idle": [[2.0, {}]],
	"walk": [[3.0, {"move": 1, "walking": true}], [0.8, {}]],
	"run": [[2.5, {"move": 1}], [0.8, {}]],
	"sprint": [[2.5, {"move": 1, "sprint": true}], [0.8, {}]],
	"brake": [[1.6, {"move": 1, "sprint": true}], [1.6, {}]],
	"turn_back": [[1.4, {"move": 1, "sprint": true}], [1.6, {"move": -1, "sprint": true}]],
	"jump_still": [[0.4, {}], [1.6, {"jump": true}]],
	"jump_run": [[0.9, {"move": 1}], [1.2, {"move": 1, "jump": true}], [0.6, {"move": 1}]],
	"roll": [[0.8, {"move": 1}], [1.2, {"move": 1, "dodge": true}], [0.8, {}]],
}
## Extreme poses, in degrees from rest: [bone, axis, angle], applied in order.
## Skeleton axes: X to Wren's left, Y up, Z ahead.
const X := Vector3.RIGHT
const Y := Vector3.UP
const Z := Vector3.BACK
const POSES := {
	"arm_up": [["DEF-upper_arm.R", Z, -115], ["DEF-upper_arm.L", Z, 115]],
	"elbow_front":
	[
		["DEF-upper_arm.R", X, -60],
		["DEF-forearm.R", X, -110],
		["DEF-upper_arm.L", X, -60],
		["DEF-forearm.L", X, -110]
	],
	"elbow_back":
	[
		["DEF-upper_arm.R", X, 55],
		["DEF-forearm.R", X, -120],
		["DEF-upper_arm.L", X, 55],
		["DEF-forearm.L", X, -120]
	],
	"wrist":
	[
		["DEF-forearm.R", X, -90],
		["DEF-hand.R", Z, 70],
		["DEF-forearm.L", X, -90],
		["DEF-hand.L", Y, 70]
	],
	"knee_high": [["DEF-thigh.R", X, -100], ["DEF-shin.R", X, 130]],
	"long_step":
	[["DEF-thigh.R", X, -60], ["DEF-shin.R", X, 40], ["DEF-thigh.L", X, 40], ["DEF-shin.L", X, 60]],
	"crouch":
	[
		["DEF-thigh.R", X, -100],
		["DEF-shin.R", X, 135],
		["DEF-thigh.L", X, -100],
		["DEF-shin.L", X, 135],
		["DEF-spine.001", X, 25]
	],
	"torso_twist":
	[
		["DEF-spine.001", Y, 15],
		["DEF-spine.002", Y, 15],
		["DEF-spine.003", Y, 15],
		["DEF-head", Y, -30]
	],
}
const POSE_SECONDS := 0.6
## Cameras as offsets from Wren, who travels toward -Z: [name, offset, aim height, fov].
const VIEWS := [
	["side", Vector3(4.2, 0.0, 0.0), 0.95, 30.0],
	["front", Vector3(0.0, 0.0, -4.2), 0.95, 30.0],
	["back", Vector3(0.0, 0.0, 4.2), 0.95, 30.0],
]
const ARM_BONES := ["DEF-upper_arm.R", "DEF-forearm.R", "DEF-hand.R"]

var _player: Player
var _skeleton: Skeleton3D
var _cameras: Array[Camera3D] = []
var _close: Camera3D
var _label: Label


func _ready() -> void:
	# The old body and its weapons: with the realistic Wren they are not loaded at all.
	ProjectSettings.set_setting(RealWren.SETTING, false)
	process_physics_priority = -100
	var names: Array = MOVES.keys() + ["poses"]
	var outfit := "default"
	var candidates := PackedStringArray()
	var swaps := PackedStringArray()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--moves="):
			names = Array(arg.trim_prefix("--moves=").split(","))
		elif arg.begins_with("--clips="):
			candidates = arg.trim_prefix("--clips=").split(",")
		elif arg.begins_with("--map="):
			swaps = arg.trim_prefix("--map=").split(",")
		elif arg.begins_with("--outfit="):
			outfit = arg.trim_prefix("--outfit=")
	# The warm-up compiles every effect of the game: minutes on a software renderer.
	get_node("/root/PipelineWarmup").set_process(false)
	_build_arena()
	_player = PLAYER.instantiate() as Player
	_player.read_device_input = false
	add_child(_player)
	_skeleton = _player.get_node("Visual/Body3D/Rig/Skeleton3D")
	_build_screen()
	var equipment := _player.get_node("EquipmentRig") as EquipmentRig
	await get_tree().physics_frame
	equipment.apply_outfit(load(OUTFIT_PATH % outfit))
	if not swaps.is_empty():
		_swap_clips(candidates, swaps)
	await _hold({}, SETTLE)
	for move_name: String in names:
		_reset()
		await _hold({}, SETTLE)
		_label.text = move_name
		print(
			(
				"BENCH %s start_frame=%d ms=%d"
				% [move_name, Engine.get_process_frames(), Time.get_ticks_msec()]
			)
		)
		if move_name == "poses":
			await _show_poses()
		else:
			for step: Array in MOVES[move_name]:
				await _hold(step[1], int(step[0] * FPS))
		print("BENCH %s end_frame=%d" % [move_name, Engine.get_process_frames()])
		_label.text = ""
	get_tree().quit()


func _hold(fields: Dictionary, frames: int) -> void:
	for i in frames:
		var input := _player.input
		input.move = Vector2(0.0, -float(fields.get("move", 0)))
		input.walking = fields.get("walking", false)
		input.sprint = fields.get("sprint", false)
		input.jump_pressed = i == 0 and fields.get("jump", false)
		input.dodge_pressed = i == 0 and fields.get("dodge", false)
		await get_tree().physics_frame


## Each pose held long enough for the cloth to settle, with the clips stopped.
func _show_poses() -> void:
	var animator := _player.get_node("PlayerAnimator")
	var clips := animator.get("animation_player") as AnimationPlayer
	animator.process_mode = Node.PROCESS_MODE_DISABLED
	clips.active = false
	var trees := _player.find_children("*", "AnimationTree", true, false)
	for tree: AnimationTree in trees:
		tree.active = false
	# Weapons and tools would hide the arms.
	var held := _skeleton.find_children("*", "BoneAttachment3D", true, false)
	for mount: Node3D in held:
		mount.visible = false
	for pose: String in POSES:
		_label.text = pose
		print("BENCH pose_%s start_frame=%d" % [pose, Engine.get_process_frames()])
		var frames := int(POSE_SECONDS * FPS)
		for i in frames:
			var k := smoothstep(0.0, 0.5 * frames, i)
			_skeleton.reset_bone_poses()
			for turn: Array in POSES[pose]:
				var bone := _skeleton.find_bone(turn[0])
				var at := _skeleton.get_bone_global_pose(bone)
				at.basis = Basis(turn[1], deg_to_rad(turn[2] * k)) * at.basis
				_skeleton.set_bone_global_pose(bone, at)
			await get_tree().physics_frame
	clips.active = true
	for tree: AnimationTree in trees:
		tree.active = true
	for mount: Node3D in held:
		mount.visible = true
	animator.process_mode = Node.PROCESS_MODE_INHERIT


func _reset() -> void:
	_player.global_position = Vector3(0.0, 0.01, 0.0)
	_player.velocity = Vector3.ZERO
	_player.stamina.configure(_player.stats)


func _process(_delta: float) -> void:
	if _player == null or _cameras.is_empty():
		return
	var at := _player.global_position
	# Most of the height of a jump: it still reads as rising and the head stays in frame.
	at.y *= 0.75
	for i in VIEWS.size():
		var aim: Vector3 = at + Vector3(0.0, VIEWS[i][2], 0.0)
		_cameras[i].look_at_from_position(aim + VIEWS[i][1], aim)
	# Close on the right arm, from the front and to the side of it.
	var middle := Vector3.ZERO
	for bone: String in ARM_BONES:
		var pose := _skeleton.get_bone_global_pose(_skeleton.find_bone(bone))
		middle += (_skeleton.global_transform * pose).origin / ARM_BONES.size()
	var facing := _player.facing()
	var side := facing.cross(Vector3.UP).normalized()
	_close.look_at_from_position(middle + side * 1.5 + facing * 0.6, middle)


## Puts clips of other .glb files in the place of the game's, without importing
## them. Each swap is "GameClip:NewClip[:stretch[:from:to]]": stretch is the
## natural speed of the new gait over the old one, from and to cut the clip.
func _swap_clips(paths: PackedStringArray, swaps: PackedStringArray) -> void:
	var animator := _player.get_node("PlayerAnimator")
	var target := animator.get("animation_player") as AnimationPlayer
	var bones := target.get_node(target.root_node).get_path_to(_skeleton)
	var sources: Array[AnimationPlayer] = []
	var scenes: Array[Node] = []
	for path in paths:
		var document := GLTFDocument.new()
		var state := GLTFState.new()
		var error := document.append_from_file(path, state)
		assert(error == OK, "cannot read " + path)
		var scene := document.generate_scene(state)
		scenes.append(scene)
		sources.append(scene.find_children("*", "AnimationPlayer", true, false)[0])
	for swap in swaps:
		var part := swap.split(":")
		var old := _find_clip(target, part[0])
		var clip: Animation = null
		for source in sources:
			var name_there := _find_clip(source, part[1])
			if name_there != &"":
				clip = source.get_animation(name_there)
				break
		if old == &"" or clip == null:
			push_error("BENCH no clip for swap " + swap)
			continue
		var stretch := float(part[2]) if part.size() > 2 else 1.0
		var from := float(part[3]) if part.size() > 4 else 0.0
		var to := float(part[4]) if part.size() > 4 else clip.length
		var into := target.get_animation(old)
		var loop := into.loop_mode
		into.clear()
		into.length = (to - from) * stretch
		into.loop_mode = loop
		_copy_tracks(clip, into, bones, Vector3(from, to, stretch))
		print("BENCH swap %s <- %s" % [old, part[1]])
	for scene in scenes:
		scene.free()


## `cut` is (from, to, stretch).
func _copy_tracks(clip: Animation, into: Animation, bones: NodePath, cut: Vector3) -> void:
	for track in clip.get_track_count():
		var bone := clip.track_get_path(track).get_concatenated_subnames()
		if _skeleton.find_bone(bone) < 0:
			continue
		var type := clip.track_get_type(track)
		var index := into.add_track(type)
		into.track_set_path(index, NodePath("%s:%s" % [bones, bone]))
		var steps := int(ceil((cut.y - cut.x) * 30.0))
		for i in steps + 1:
			var at := minf(cut.x + i / 30.0, cut.y)
			var time := (at - cut.x) * cut.z
			match type:
				Animation.TYPE_POSITION_3D:
					into.position_track_insert_key(
						index, time, clip.position_track_interpolate(track, at)
					)
				Animation.TYPE_ROTATION_3D:
					into.rotation_track_insert_key(
						index, time, clip.rotation_track_interpolate(track, at)
					)
				Animation.TYPE_SCALE_3D:
					into.scale_track_insert_key(
						index, time, clip.scale_track_interpolate(track, at)
					)


## A clip by name in any library; the importer drops the _Loop suffix, a raw .glb keeps it.
func _find_clip(player: AnimationPlayer, wanted: String) -> StringName:
	for clip: String in player.get_animation_list():
		var short := clip.get_slice("/", clip.get_slice_count("/") - 1)
		if clip == wanted or short == wanted or short == wanted + "_Loop":
			return StringName(clip)
	return &""


func _build_screen() -> void:
	get_viewport().disable_3d = true
	var layer := CanvasLayer.new()
	layer.layer = 100
	add_child(layer)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 0)
	layer.add_child(row)
	for i in VIEWS.size() + 1:
		var holder := SubViewportContainer.new()
		var viewport := SubViewport.new()
		viewport.size = PANEL
		viewport.world_3d = get_viewport().find_world_3d()
		viewport.msaa_3d = Viewport.MSAA_2X
		viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		var camera := Camera3D.new()
		camera.fov = VIEWS[i][3] if i < VIEWS.size() else 34.0
		camera.current = true
		viewport.add_child(camera)
		holder.add_child(viewport)
		row.add_child(holder)
		if i < VIEWS.size():
			_cameras.append(camera)
		else:
			_close = camera
	_label = Label.new()
	_label.position = Vector2(12, 8)
	_label.add_theme_font_size_override("font_size", 30)
	_label.add_theme_color_override("font_color", Color(0.15, 0.1, 0.07))
	layer.add_child(_label)


## Flat ground with one-metre checks, so sliding feet show.
func _build_arena() -> void:
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.78, 0.74, 0.66)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(1.0, 0.95, 0.88)
	env.environment.ambient_light_energy = 0.55
	add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-40, 40, 0)
	sun.light_energy = 1.2
	sun.shadow_enabled = true
	add_child(sun)
	var floor_body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(200.0, 1.0, 200.0)
	shape.shape = box
	shape.position.y = -0.5
	floor_body.add_child(shape)
	add_child(floor_body)
	var mesh := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(200.0, 200.0)
	mesh.mesh = plane
	var checks := Image.create(2, 2, false, Image.FORMAT_RGB8)
	checks.fill(Color(0.45, 0.47, 0.40))
	checks.set_pixel(0, 0, Color(0.56, 0.58, 0.50))
	checks.set_pixel(1, 1, Color(0.56, 0.58, 0.50))
	var material := StandardMaterial3D.new()
	material.albedo_texture = ImageTexture.create_from_image(checks)
	material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST_WITH_MIPMAPS
	material.uv1_scale = Vector3(100.0, 100.0, 1.0)
	mesh.material_override = material
	add_child(mesh)
