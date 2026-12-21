## Contact sheet of Wren's weapon-family clips, with the family's default weapon.
##
## Usage (needs a display; in a container wrap with xvfb-run):
##   godot --path . res://tools/godot/capture_weapon_clips.tscn -- <out.png> [yaw]
## One row per family (haft named in ROWS): idle, then the attack at
## 25%, 45%, 60% and 85% of its length.
extends Node

const BODY := "res://assets/art/3d/characters/wren/char_wren_v01.glb"
const CELL := Vector2i(360, 450)
const ROWS := [
	["pole", "Pole_Idle", "Pole_Thrust", "haft_ash_pole"],
	["pole", "Pole_Idle", "Pole_Slam", "haft_ash_pole"],
	["blade", "Blade_Idle", "Blade_Attack", "haft_bone_grip"],
	["twin", "Twin_Idle", "Twin_Attack", "haft_bone_grip"],
	["maul", "Maul_Idle", "Maul_Attack", "haft_short_oak"],
	["flail", "Flail_Idle", "Flail_Attack", "haft_iron_chain"],
	["hook", "Hook_Idle", "Hook_Attack", "haft_hemp_rope"],
	["sling", "Sling_Aim", "Sling_Throw", "haft_leather_strap"],
	["crossbow", "Crossbow_Aim", "Crossbow_Shoot", "haft_hunting_stock"],
]
const MOMENTS := [0.25, 0.45, 0.6, 0.85]

var _viewport: SubViewport
var _turntable: Node3D
var _anim: AnimationPlayer
var _rig
var _model := CustomizationModel.new()
var _none: Array[Weapon] = []


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0] if args.size() > 0 else "user://weapon_clips.png"
	var yaw := float(args[1]) if args.size() > 1 else 35.0
	_model.load_all()
	_build_stage(yaw)
	var cols := 1 + MOMENTS.size()
	var sheet := Image.create(CELL.x * cols, CELL.y * ROWS.size(), false, Image.FORMAT_RGBA8)
	for r in ROWS.size():
		var row: Array = ROWS[r]
		_model.select_family(StringName(row[0]))
		for part in _model.parts:
			if part.id == StringName(row[3]):
				_model.select_part(part)
		_rig.show_weapons(_model.build(), _none, null)
		var shots := [[row[1], 0.3]]
		var length := _anim.get_animation(row[2]).length
		for m: float in MOMENTS:
			shots.append([row[2], m * length])
		for c in shots.size():
			_anim.play(StringName(shots[c][0]))
			_anim.seek(shots[c][1], true)
			_anim.pause()
			for _frame in 4:
				await RenderingServer.frame_post_draw
			var img := _viewport.get_texture().get_image()
			img.convert(Image.FORMAT_RGBA8)
			sheet.blit_rect(img, Rect2i(Vector2i.ZERO, CELL), Vector2i(c * CELL.x, r * CELL.y))
	sheet.save_png(out)
	print("wrote ", out)
	get_tree().quit()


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
	key.rotation_degrees = Vector3(-35, 35, 0)
	key.light_energy = 1.3
	_viewport.add_child(key)
	var camera := Camera3D.new()
	camera.fov = 30.0
	camera.position = Vector3(0, 1.0, 3.6)
	_viewport.add_child(camera)
	camera.look_at(Vector3(0, 0.95, 0))
	_turntable = Node3D.new()
	_turntable.rotation_degrees.y = yaw
	_viewport.add_child(_turntable)
	var body := (load(BODY) as PackedScene).instantiate() as Node3D
	_turntable.add_child(body)
	_anim = body.find_children("*", "AnimationPlayer", true, false)[0]
	var rig_script := load("res://src/gameplay/player/equipment/equipment_rig.gd")
	_rig = rig_script.new()
	_rig.skeleton = body.find_children("*", "Skeleton3D", true, false)[0]
	var hand := Node3D.new()
	_rig.slot(&"DEF-hand.R").add_child(hand)
	hand.transform = _rig.off_hand_offset
	hand.transform.origin.x = -hand.transform.origin.x
	_rig.hand_mount = hand
	add_child(_rig)
