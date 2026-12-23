## The player's picture options, kept in user settings and applied to the
## window, the viewport and the land being played.
class_name GraphicsSettings
extends RefCounted

enum Quality { LOW, MEDIUM, HIGH }

const SECTION := "graphics"
## Window sizes offered; zero keeps the size the game starts with.
const SIZES: Array[Vector2i] = [
	Vector2i.ZERO,
	Vector2i(1280, 720),
	Vector2i(1600, 900),
	Vector2i(1920, 1080),
	Vector2i(2560, 1440),
]
const SCALES: Array[float] = [1.0, 0.85, 0.75, 0.67, 0.5]
const MSAA: Array[Viewport.MSAA] = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X]
const FPS_LIMITS: Array[int] = [0, 30, 60, 120]
const KEYS: Array[StringName] = [
	&"fullscreen",
	&"window_size",
	&"quality",
	&"render_scale",
	&"antialiasing",
	&"vsync",
	&"max_fps"
]

var fullscreen := false
## Index in SIZES.
var window_size := 0
var quality := Quality.HIGH
## Index in SCALES: the share of the screen the 3D picture is drawn at.
var render_scale := 0
## Index in MSAA.
var antialiasing := 1
var vsync := true
## Index in FPS_LIMITS.
var max_fps := 0

var _path: String


func _init(settings_path: String = "user://settings.cfg") -> void:
	_path = settings_path


func save() -> void:
	var config := ConfigFile.new()
	config.load(_path)
	for key in KEYS:
		config.set_value(SECTION, key, get(key))
	config.save(_path)


## Reads the saved values; missing or impossible ones keep their default.
func load_saved() -> void:
	var config := ConfigFile.new()
	if config.load(_path) != OK:
		return
	for key in KEYS:
		set(key, config.get_value(SECTION, key, get(key)))
	window_size = clampi(window_size, 0, SIZES.size() - 1)
	quality = clampi(quality, Quality.LOW, Quality.HIGH) as Quality
	render_scale = clampi(render_scale, 0, SCALES.size() - 1)
	antialiasing = clampi(antialiasing, 0, MSAA.size() - 1)
	max_fps = clampi(max_fps, 0, FPS_LIMITS.size() - 1)


## Window mode, size, v-sync and frame limit.
func apply_window(window: Window) -> void:
	Engine.max_fps = FPS_LIMITS[max_fps]
	if DisplayServer.get_name() == "headless" or Engine.get_write_movie_path() != "":
		return
	DisplayServer.window_set_vsync_mode(
		DisplayServer.VSYNC_ENABLED if vsync else DisplayServer.VSYNC_DISABLED
	)
	if fullscreen:
		window.mode = Window.MODE_FULLSCREEN
		return
	if window.mode == Window.MODE_FULLSCREEN:
		window.mode = Window.MODE_WINDOWED
	if SIZES[window_size] != Vector2i.ZERO:
		window.size = SIZES[window_size]
		window.move_to_center()


## Quality, 3D scale and anti-aliasing. `land` is the level on screen, if any:
## its own quality switch sets shadows and glow first.
func apply_picture(viewport: Viewport, land: Node = null) -> void:
	if land != null and land.has_method("apply_quality"):
		land.call("apply_quality", quality != Quality.LOW)
	RenderingServer.directional_shadow_atlas_set_size(shadow_map_size(land), true)
	viewport.msaa_3d = MSAA[antialiasing]
	viewport.scaling_3d_scale = SCALES[render_scale]


## Side of the shadow map of the sun: a land may ask for a smaller one (`shadow_map_size`).
func shadow_map_size(land: Node = null) -> int:
	if quality != Quality.HIGH:
		return 2048
	var asked: Variant = land.get(&"shadow_map_size") if land != null else null
	return int(asked) if asked != null else 4096
