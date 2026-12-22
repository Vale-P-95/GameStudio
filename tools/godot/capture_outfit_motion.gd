## Contact sheet of every Wren outfit in motion, to spot clipping and stretching.
##
## Usage (needs a display; in a container wrap with xvfb-run):
##   godot --path . res://tools/godot/capture_outfit_motion.tscn -- <out.png> [yaw] \
##     [Clip:frac,...] [scale] [outfit,...]
## One row per outfit in OUTFITS; one column per shot in SHOTS (clip, fraction of its length).
## The optional third argument replaces SHOTS, e.g. "Blade_Spin:0.3,Blade_Spin:0.6".
## scale multiplies the cell size for close checks; the last argument limits the outfits.
extends Node

const BODY := "res://assets/art/3d/characters/wren/char_wren_v01.glb"
const OUTFIT_PATH := "res://src/resources/equipment/outfits/outfit_%s.tres"
const OUTFITS := ["default", "cold", "water", "fever", "cedar", "narrows", "scriven"]
const SHOTS := [
	["Idle", 0.5],
	["Sprint", 0.25],
	["Jog_Fwd", 0.6],
	["Blade_Attack", 0.45],
	["Blade_Attack", 0.85],
	["Ledge_Climb", 0.5],
	["Knock_Down", 0.6],
]
const CELL := Vector2i(300, 400)

var _cell := CELL
var _viewport: SubViewport
var _turntable: Node3D
var _anim: AnimationPlayer
var _rig


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0] if args.size() > 0 else "user://outfit_motion.png"
	var yaw := float(args[1]) if args.size() > 1 else 35.0
	var shots: Array = SHOTS
	if args.size() > 2:
		shots = []
		for item in args[2].split(","):
			var parts := item.split(":")
			shots.append([parts[0], float(parts[1])])
	if args.size() > 3:
		_cell = CELL * int(args[3])
	var outfits: Array = OUTFITS
	if args.size() > 4:
		outfits = Array(args[4].split(","))
	_build_stage(yaw)
	var sheet := Image.create(
		_cell.x * shots.size(), _cell.y * outfits.size(), false, Image.FORMAT_RGBA8
	)
	for r in outfits.size():
		_rig.apply_outfit(load(OUTFIT_PATH % outfits[r]))
		for c in shots.size():
			var clip := StringName(shots[c][0])
			if not _anim.has_animation(clip):
				push_warning("missing clip %s" % clip)
				continue
			_anim.play(clip)
			_anim.seek(float(shots[c][1]) * _anim.get_animation(clip).length, true)
			_anim.pause()
			for _frame in 4:
				await RenderingServer.frame_post_draw
			var img := _viewport.get_texture().get_image()
			img.convert(Image.FORMAT_RGBA8)
			sheet.blit_rect(img, Rect2i(Vector2i.ZERO, _cell), Vector2i(c * _cell.x, r * _cell.y))
	sheet.save_png(out)
	print("wrote ", out)
	get_tree().quit()


func _build_stage(yaw: float) -> void:
	_viewport = SubViewport.new()
	_viewport.size = _cell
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
	camera.fov = 34.0
	camera.position = Vector3(0, 1.0, 3.8)
	_viewport.add_child(camera)
	camera.look_at(Vector3(0, 0.9, 0))
	_turntable = Node3D.new()
	_turntable.rotation_degrees.y = yaw
	_viewport.add_child(_turntable)
	var body := (load(BODY) as PackedScene).instantiate() as Node3D
	_turntable.add_child(body)
	_anim = body.find_children("*", "AnimationPlayer", true, false)[0]
	var rig_script := load("res://src/gameplay/player/equipment/equipment_rig.gd")
	_rig = rig_script.new()
	_rig.skeleton = body.find_children("*", "Skeleton3D", true, false)[0]
	add_child(_rig)
