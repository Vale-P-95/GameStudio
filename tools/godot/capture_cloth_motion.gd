## Shows an outfit in motion with its cloth springs running.
##
## Each clip starts from the idle and is stepped at 60 fps, so the coat tails
## arrive at the shot the way they do in the game: a paused pose would show them
## at rest. Rows are outfits, columns are the shots.
##
##   godot_forward.sh --fixed-fps 60 --path . res://tools/godot/capture_cloth_motion.tscn --
##       out.png "combat/Blade_Cut3:0.185,Sprint:0.25" default,cold [yaw]
extends Node

const BODY := "res://assets/art/3d/characters/wren/char_wren_v01.glb"
const OUTFIT_PATH := "res://src/resources/equipment/outfits/outfit_%s.tres"
const CELL := Vector2i(400, 460)
const STEP := 1.0 / 60.0
## Frames of idle before each clip: the springs settle.
const SETTLE_FRAMES := 30

var _viewport: SubViewport
var _camera: Camera3D
var _anim: AnimationPlayer
var _skeleton: Skeleton3D
var _rig: EquipmentRig


func _ready() -> void:
	# The old body and its weapons: with the realistic Wren they are not loaded at all.
	ProjectSettings.set_setting(RealWren.SETTING, false)
	var args := OS.get_cmdline_user_args()
	if args.size() < 3:
		printerr("usage: -- out.png clip:time,... outfit,... [yaw]")
		get_tree().quit(1)
		return
	var shots := args[1].split(",")
	var looks := args[2].split(",")
	var yaw := float(args[3]) if args.size() > 3 else 200.0
	_build_stage(yaw)
	var sheet := Image.create(
		CELL.x * shots.size(), CELL.y * looks.size(), false, Image.FORMAT_RGBA8
	)
	for row in looks.size():
		_rig.apply_outfit(load(OUTFIT_PATH % looks[row]))
		for column in shots.size():
			var shot := shots[column].split(":")
			await _play_to(StringName(shot[0]), float(shot[1]))
			_frame(yaw)
			var img := await _shoot()
			sheet.blit_rect(
				img, Rect2i(Vector2i.ZERO, CELL), Vector2i(column * CELL.x, row * CELL.y)
			)
	sheet.save_png(args[0])
	print("wrote ", args[0])
	get_tree().quit()


func _play_to(clip: StringName, time: float) -> void:
	_anim.play(&"Idle")
	for _i in SETTLE_FRAMES:
		_anim.advance(STEP)
		await get_tree().process_frame
	_anim.play(clip)
	var run := 0.0
	while run < time - 0.001:
		var step := minf(STEP, time - run)
		_anim.advance(step)
		await get_tree().process_frame
		run += step


func _shoot() -> Image:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var img := _viewport.get_texture().get_image()
	img.convert(Image.FORMAT_RGBA8)
	return img


## Keeps the hips in the middle of the picture.
func _frame(yaw: float) -> void:
	var hips := _skeleton.get_bone_global_pose(_skeleton.find_bone("DEF-hips"))
	var target := (_skeleton.global_transform * hips).origin + Vector3(0, 0.02, 0)
	var way := Vector3(sin(deg_to_rad(yaw)), 0.12, cos(deg_to_rad(yaw)))
	_camera.look_at_from_position(target + way * 3.4, target)


func _build_stage(yaw: float) -> void:
	_viewport = SubViewport.new()
	_viewport.size = CELL
	_viewport.own_world_3d = true
	_viewport.msaa_3d = Viewport.MSAA_4X
	_viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_viewport)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = UiPalette.PAPER
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(1.0, 0.95, 0.88)
	env.environment.ambient_light_energy = 0.6
	_viewport.add_child(env)
	var key := DirectionalLight3D.new()
	key.rotation_degrees = Vector3(-35, yaw + 30.0, 0)
	_viewport.add_child(key)
	_camera = Camera3D.new()
	_camera.fov = 28.0
	_viewport.add_child(_camera)
	var body := (load(BODY) as PackedScene).instantiate() as Node3D
	_viewport.add_child(body)
	_anim = body.find_children("*", "AnimationPlayer", true, false)[0]
	_anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	PlayerAnimator.add_combat_clips(_anim)
	_skeleton = body.find_children("*", "Skeleton3D", true, false)[0]
	_rig = EquipmentRig.new()
	_rig.skeleton = _skeleton
	add_child(_rig)
