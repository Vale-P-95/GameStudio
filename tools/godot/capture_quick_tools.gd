## Contact sheet of Wren holding each quick tool during the use gesture.
##
## Usage (needs a display; in a container wrap with xvfb-run):
##   godot --path . res://tools/godot/capture_quick_tools.tscn -- <out.png>
## One column per tool in TOOLS, each frozen at MOMENT of the "use" clip.
extends Node

const BODY := "res://assets/art/3d/characters/wren/char_wren_v01.glb"
const TOOL := "res://src/resources/tools/%s.tres"
const TOOLS := ["bait", "smoke", "cucumber", "bandage"]
const CLIP := &"Interact"
const MOMENT := 0.45
const CELL := Vector2i(420, 520)

var _viewport: SubViewport
var _rig


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0] if args.size() > 0 else "user://quick_tools.png"
	var anim := _build_stage()
	var sheet := Image.create(CELL.x * TOOLS.size(), CELL.y, false, Image.FORMAT_RGBA8)
	anim.play(CLIP)
	anim.seek(anim.get_animation(CLIP).length * MOMENT, true)
	anim.pause()
	for c in TOOLS.size():
		_rig.show_quick_tool(load(TOOL % TOOLS[c]))
		for _frame in 4:
			await RenderingServer.frame_post_draw
		var img := _viewport.get_texture().get_image()
		img.convert(Image.FORMAT_RGBA8)
		sheet.blit_rect(img, Rect2i(Vector2i.ZERO, CELL), Vector2i(c * CELL.x, 0))
	sheet.save_png(out)
	print("wrote ", out)
	get_tree().quit()


func _build_stage() -> AnimationPlayer:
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
	camera.fov = 24.0
	camera.position = Vector3(0, 1.15, 2.6)
	_viewport.add_child(camera)
	camera.look_at(Vector3(0, 1.0, 0))
	var turntable := Node3D.new()
	turntable.rotation_degrees.y = -25.0
	_viewport.add_child(turntable)
	var body := (load(BODY) as PackedScene).instantiate() as Node3D
	turntable.add_child(body)
	_rig = load("res://src/gameplay/player/equipment/equipment_rig.gd").new()
	_rig.skeleton = body.find_children("*", "Skeleton3D", true, false)[0]
	add_child(_rig)
	return body.find_children("*", "AnimationPlayer", true, false)[0]
