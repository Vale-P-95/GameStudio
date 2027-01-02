## Close-ups of how each weapon sits in Wren's hands, for every outfit (glove thickness differs).
##
## Usage: tools/godot/model_lab/godot_forward.sh --path . res://tools/godot/capture_grip.tscn -- \
##   <out.png> [weapon or family,...] [outfit,...] [hand R|L] [zoom out, e.g. 2.5]
## One row per outfit, three columns per family: thumb side, palm, back of the hand, at the family's
## resting or aiming pose (POSES). The camera follows the hand bone, so any pose is framed the same.
extends Node

const BODY := "res://assets/art/3d/characters/wren/char_wren_v01.glb"
const OUTFIT_PATH := "res://src/resources/equipment/outfits/outfit_%s.tres"
const WEAPON_PATH := "res://src/resources/weapons/%s.tres"
const OUTFITS := ["default", "cold", "water", "fever", "cedar", "narrows", "scriven"]
const CELL := Vector2i(420, 420)
## Family: clip, second in the clip. A weapon resource uses the pose of its family.
const POSES := {
	"pole": ["Pole_Idle", 0.3],
	"blade": ["Blade_Idle", 0.3],
	"twin": ["Twin_Idle", 0.3],
	"maul": ["Maul_Idle", 0.3],
	"flail": ["Flail_Idle", 0.3],
	"hook": ["Hook_Idle", 0.3],
	"sling": ["Sling_Aim", 0.3],
	"crossbow": ["Crossbow_Aim", 0.3],
}
## Camera directions in the hand bone's space for the right hand (+Y fingers, -X palm, +Z thumb).
const VIEWS := [Vector3(-0.35, 0.25, 1.0), Vector3(-1.0, 0.2, 0.1), Vector3(1.0, 0.2, 0.1)]
const DISTANCE := 0.6
## The near plane cuts away the body and the coat between the camera and the hand.
const CLEARANCE := 0.13

var _camera_distance := DISTANCE
var _viewport: SubViewport
var _camera: Camera3D
var _skeleton: Skeleton3D
var _anim: AnimationPlayer
var _rig: EquipmentRig
var _model := CustomizationModel.new()
var _none: Array[Weapon] = []


func _ready() -> void:
	# The old body and its weapons: with the realistic Wren they are not loaded at all.
	ProjectSettings.set_setting(RealWren.SETTING, false)
	var args := OS.get_cmdline_user_args()
	var out := args[0] if args.size() > 0 else "user://grip.png"
	var families: Array = Array(args[1].split(",")) if args.size() > 1 else POSES.keys()
	var outfits: Array = Array(args[2].split(",")) if args.size() > 2 else OUTFITS
	var side := args[3] if args.size() > 3 else "R"
	if args.size() > 4:
		_camera_distance = DISTANCE * float(args[4])
	_model.load_all()
	_build_stage()
	var sheet := Image.create(
		CELL.x * families.size() * VIEWS.size(), CELL.y * outfits.size(), false, Image.FORMAT_RGBA8
	)
	for r in outfits.size():
		_rig.apply_outfit(load(OUTFIT_PATH % outfits[r]))
		for f in families.size():
			var weapon: Weapon = null
			if ResourceLoader.exists(WEAPON_PATH % families[f]):
				weapon = load(WEAPON_PATH % families[f])
			else:
				_model.select_family(StringName(families[f]))
				weapon = _model.build()
			_rig.show_weapons(weapon, _none, null)
			var pose: Array = POSES[String(weapon.family.id)]
			_anim.play(StringName(pose[0]))
			_anim.seek(pose[1], true)
			_anim.pause()
			for v in VIEWS.size():
				_look_at_hand(side, VIEWS[v])
				for _frame in 4:
					await RenderingServer.frame_post_draw
				var img := _viewport.get_texture().get_image()
				img.convert(Image.FORMAT_RGBA8)
				var column := f * VIEWS.size() + v
				sheet.blit_rect(
					img, Rect2i(Vector2i.ZERO, CELL), Vector2i(column * CELL.x, r * CELL.y)
				)
	sheet.save_png(out)
	print("wrote ", out)
	get_tree().quit()


func _look_at_hand(side: String, view: Vector3) -> void:
	var bone := _skeleton.find_bone("DEF-hand." + side)
	var hand := _skeleton.global_transform * _skeleton.get_bone_global_pose(bone)
	if side == "L":
		view.x = -view.x
	var target := hand * Vector3(0.0, 0.07, 0.0)
	var from := target + hand.basis.orthonormalized() * view.normalized() * _camera_distance
	var up := hand.basis.y if absf(view.normalized().y) < 0.9 else hand.basis.z
	_camera.look_at_from_position(from, target, up)


func _build_stage() -> void:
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
	key.rotation_degrees = Vector3(-35, 35, 0)
	key.light_energy = 1.3
	_viewport.add_child(key)
	_camera = Camera3D.new()
	_camera.fov = 26.0
	_camera.near = maxf(_camera_distance - CLEARANCE * _camera_distance / DISTANCE, 0.02)
	_viewport.add_child(_camera)
	var light := OmniLight3D.new()
	light.omni_range = 1.5
	light.light_energy = 0.12
	_camera.add_child(light)
	var body := (load(BODY) as PackedScene).instantiate() as Node3D
	_viewport.add_child(body)
	_anim = body.find_children("*", "AnimationPlayer", true, false)[0]
	_skeleton = body.find_children("*", "Skeleton3D", true, false)[0]
	_rig = EquipmentRig.new()
	_rig.skeleton = _skeleton
	var hand := Node3D.new()
	_rig.slot(&"DEF-hand.R").add_child(hand)
	hand.transform = _rig.off_hand_offset
	hand.transform.origin.x = -hand.transform.origin.x
	_rig.hand_mount = hand
	add_child(_rig)
