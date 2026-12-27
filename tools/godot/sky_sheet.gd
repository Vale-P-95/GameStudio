## Contact sheet of the skies: one row for each land, one column for each hour, painted with the
## sky shader and the day cycle of the land. It needs no level and no LFS asset, so a sky can
## be set beside its concept without opening the game.
##
## Usage: godot --path . --rendering-driver opengl3 res://tools/godot/sky_sheet.tscn
##   -- <out.png> [land,land...] [hour,hour...]
extends Node

const LANDS: Array[String] = [
	"stillmere", "cedar_deep", "eight_vales", "hollow_plains", "narrows", "floe", "scrivenhold"
]
const HOURS: Array[float] = [6.5, 9.0, 13.0, 17.5, 22.0]
const TILE := Vector2i(384, 216)
## Frames drawn before a picture is taken: the noise of the clouds is built on a thread.
const SETTLE := 4
const FIRST_SETTLE := 40

var _out := "user://sky_sheet.png"
var _lands: Array[String] = LANDS.duplicate()
var _hours: Array[float] = HOURS.duplicate()
var _sky: Sky
var _sun: DirectionalLight3D
var _sheet: Image
var _shot := 0
var _frames := 0


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		_out = args[0]
	if args.size() > 1:
		_lands.assign(args[1].split(","))
	if args.size() > 2:
		_hours.assign(Array(args[2].split_floats(",")))
	get_window().size = TILE
	_sky = StorybookAtmosphere.make_sky()
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = _sky
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)
	_sun = DirectionalLight3D.new()
	add_child(_sun)
	# The eye of the player, raised a little: the horizon low and the clouds above it.
	var camera := Camera3D.new()
	camera.fov = 62.0
	camera.rotation_degrees = Vector3(11.0, 0.0, 0.0)
	add_child(camera)
	_sheet = Image.create_empty(
		TILE.x * _hours.size(), TILE.y * _lands.size(), false, Image.FORMAT_RGB8
	)


func _process(_delta: float) -> void:
	for layer in get_tree().root.find_children("*", "CanvasLayer", true, false):
		(layer as CanvasLayer).visible = false
	if _frames == 0:
		_paint(_lands[_shot / _hours.size()], _hours[_shot % _hours.size()])
	_frames += 1
	if _frames < (FIRST_SETTLE if _shot == 0 else SETTLE):
		return
	var picture := get_viewport().get_texture().get_image()
	picture.convert(Image.FORMAT_RGB8)
	picture.resize(TILE.x, TILE.y)
	var at := Vector2i(_shot % _hours.size(), _shot / _hours.size()) * TILE
	_sheet.blit_rect(picture, Rect2i(Vector2i.ZERO, TILE), at)
	_frames = 0
	_shot += 1
	if _shot < _hours.size() * _lands.size():
		return
	_sheet.save_png(_out)
	print("Sky sheet: %s (rows %s, hours %s)" % [_out, _lands, _hours])
	set_process(false)
	get_tree().quit()


func _paint(land: String, hour: float) -> void:
	var path := "res://src/levels/%s/data/%s_light_presets.json" % [land, land]
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	var cycle: Dictionary = data["day_cycle"]
	var values := DayNightCycle.sample(DayNightCycle.build_keys(data["presets"], cycle), hour)
	StorybookAtmosphere.apply_sky(_sky, DayNightCycle.sky_preset(values))
	var material := _sky.sky_material as ShaderMaterial
	material.set_shader_parameter("night_amount", DayNightCycle.night_amount(hour))
	DayNightCycle.shape_sky(material, cycle)
	DayNightCycle.make_drift(cycle, 1).show_on(material)
	var light := DayNightCycle.light_at(hour, float(cycle.get("noon_elevation", 62.0)))
	var turn := deg_to_rad(float(cycle.get("sun_turn", 0.0)))
	var to_light := (light["to_light"] as Vector3).rotated(Vector3.UP, turn)
	_sun.basis = Basis.looking_at(-to_light, Vector3.UP)
