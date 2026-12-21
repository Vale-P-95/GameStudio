## Contact sheet of the land wear on Wren's coat.
##
## Usage (needs a display; in a container wrap with xvfb-run):
##   godot --path . res://tools/godot/capture_land_wear.tscn -- <out.png>
## Columns: clean, then each land in WEAR. Rows: the coats in COATS.
extends Node

const BODY := "res://assets/art/3d/characters/wren/char_wren_v01.glb"
const WEAR := "res://src/resources/equipment/wear/wear_%s.tres"
const OUTFITS := "res://src/resources/equipment/outfits/outfit_%s.tres"
const LANDS := [
	"stillmere", "cedar_deep", "hollow_plains", "eight_vales", "narrows", "floe", "scrivenhold"
]
const COATS := ["default", "water"]
const CELL := Vector2i(300, 460)

var _viewport: SubViewport
var _rig


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0] if args.size() > 0 else "user://land_wear.png"
	_build_stage()
	var cols := LANDS.size() + 1
	var sheet := Image.create(CELL.x * cols, CELL.y * COATS.size(), false, Image.FORMAT_RGBA8)
	for r in COATS.size():
		_rig.apply_outfit(load(OUTFITS % COATS[r]))
		for c in cols:
			_rig.apply_wear(null if c == 0 else load(WEAR % LANDS[c - 1]))
			for _frame in 4:
				await RenderingServer.frame_post_draw
			var img := _viewport.get_texture().get_image()
			img.convert(Image.FORMAT_RGBA8)
			sheet.blit_rect(img, Rect2i(Vector2i.ZERO, CELL), Vector2i(c * CELL.x, r * CELL.y))
	sheet.save_png(out)
	print("wrote ", out)
	get_tree().quit()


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
	var camera := Camera3D.new()
	camera.fov = 30.0
	camera.position = Vector3(0, 0.9, 3.6)
	_viewport.add_child(camera)
	camera.look_at(Vector3(0, 0.85, 0))
	var turntable := Node3D.new()
	turntable.rotation_degrees.y = 25.0
	_viewport.add_child(turntable)
	var body := (load(BODY) as PackedScene).instantiate() as Node3D
	turntable.add_child(body)
	var anim: AnimationPlayer = body.find_children("*", "AnimationPlayer", true, false)[0]
	anim.play(&"Idle")
	anim.seek(0.4, true)
	anim.pause()
	_rig = load("res://src/gameplay/player/equipment/equipment_rig.gd").new()
	_rig.skeleton = body.find_children("*", "Skeleton3D", true, false)[0]
	add_child(_rig)
