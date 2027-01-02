## The player's picture options, kept in user settings and applied to the
## window, the viewport and the land being played.
class_name GraphicsSettings
extends RefCounted

enum Quality { LOW, MEDIUM, HIGH }
## How a picture drawn below the screen's size is brought up to it. At 100% nothing is rebuilt,
## except with FSR 2.2, which then only smooths the edges over time.
enum Upscaler { SIMPLE, SHARP, TEMPORAL }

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
## How far from its model a lighter level of it may stray, in dots of the screen: the engine's own.
const WHOLE_DETAIL := 1.0
## The farthest it may stray when FSR 2.2 draws fewer dots: beyond this nobody has looked at it.
const LEAST_DETAIL := 1.5
const UPSCALERS: Array[Viewport.Scaling3DMode] = [
	Viewport.SCALING_3D_MODE_BILINEAR,
	Viewport.SCALING_3D_MODE_FSR,
	Viewport.SCALING_3D_MODE_FSR2,
]
## Raised when the picture the game starts with changes: who never chose another gets the new one.
const START := 1
const KEYS: Array[StringName] = [
	&"fullscreen",
	&"window_size",
	&"quality",
	&"render_scale",
	&"antialiasing",
	&"vsync",
	&"max_fps",
	&"upscaler",
	&"auto",
	&"auto_step"
]

var fullscreen := false
## Index in SIZES.
var window_size := 0
var quality := Quality.HIGH
## Index in SCALES: the share of the screen the 3D picture is drawn at. It starts at 67% rebuilt by
## FSR 2.2 (Valerio, 29/12/2026).
var render_scale := 3
## Index in MSAA. Not used while FSR 2.2 rebuilds the picture: it smooths the edges by itself.
var antialiasing := 1
var vsync := true
## Index in FPS_LIMITS.
var max_fps := 0
var upscaler := Upscaler.TEMPORAL
## The game picks quality and 3D resolution for this computer (AutoGraphics). `quality` and
## `render_scale` keep the player's own choice for when it is switched off.
var auto := false
## The step reached last time, so a computer is not measured from scratch at every start.
var auto_step := -1
## Under FSR 2.2 the lighter levels of a model are chosen by the dots really drawn, not by those of
## the screen, which are more. Off: as the engine does by itself. Not among the player's options.
var detail_by_drawn_dots := true
## Built by `apply_picture` while `auto` is on.
var automatic: AutoGraphics

var _path: String


func _init(settings_path: String = "user://settings.cfg") -> void:
	_path = settings_path


func save() -> void:
	var config := ConfigFile.new()
	config.load(_path)
	for key in KEYS:
		config.set_value(SECTION, key, get(key))
	config.set_value(SECTION, "start", START)
	config.save(_path)


## Reads the saved values; missing or impossible ones keep their default.
func load_saved() -> void:
	var config := ConfigFile.new()
	if config.load(_path) != OK:
		return
	var first_scale := render_scale
	var first_upscaler := upscaler
	for key in KEYS:
		set(key, config.get_value(SECTION, key, get(key)))
	if int(config.get_value(SECTION, "start", 0)) < START:
		# What the game started with before: nobody chose it.
		if render_scale == 0 and upscaler == Upscaler.SHARP:
			render_scale = first_scale
			upscaler = first_upscaler
	window_size = clampi(window_size, 0, SIZES.size() - 1)
	quality = clampi(quality, Quality.LOW, Quality.HIGH) as Quality
	render_scale = clampi(render_scale, 0, SCALES.size() - 1)
	antialiasing = clampi(antialiasing, 0, MSAA.size() - 1)
	max_fps = clampi(max_fps, 0, FPS_LIMITS.size() - 1)
	upscaler = clampi(upscaler, Upscaler.SIMPLE, Upscaler.TEMPORAL) as Upscaler
	auto_step = maxi(auto_step, -1)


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
	if auto:
		_prepare_automatic(viewport)
	else:
		automatic = null
	_apply_quality(viewport, land)
	_apply_scale(viewport)


## After AutoGraphics moved from the step `before`: applies what changed and remembers it.
## The land's own switch is only thrown when the quality changes.
func follow(viewport: Viewport, land: Node, before: Dictionary) -> void:
	if before["quality"] != effective_quality():
		_apply_quality(viewport, land)
	_apply_scale(viewport)
	auto_step = automatic.step
	save()


## The quality on screen: the automatic one, or the player's.
func effective_quality() -> Quality:
	if auto and automatic != null:
		return automatic.ladder[automatic.step]["quality"]
	return quality


## The share of the screen the 3D picture is drawn at, automatic or chosen.
func effective_scale() -> float:
	if auto and automatic != null:
		return automatic.ladder[automatic.step]["scale"]
	return SCALES[render_scale]


## The smoothing of the edges on screen: none under FSR 2.2, which does it over time.
func effective_antialiasing() -> Viewport.MSAA:
	return Viewport.MSAA_DISABLED if upscaler == Upscaler.TEMPORAL else MSAA[antialiasing]


## How far a lighter level of a model may stray when the picture is drawn at `share` of the screen
## and rebuilt by FSR 2.2, in dots of the screen: one of those really drawn.
static func detail_for(share: float) -> float:
	return clampf(WHOLE_DETAIL / share, WHOLE_DETAIL, LEAST_DETAIL)


## Hands the two choices back to the player, starting from what is on screen.
func stop_automatic() -> void:
	if not auto:
		return
	quality = effective_quality()
	var shown := effective_scale()
	for i in SCALES.size():
		if absf(SCALES[i] - shown) < absf(SCALES[render_scale] - shown):
			render_scale = i
	auto = false
	automatic = null


## Side of the shadow map of the sun: a land may ask for a smaller one (`shadow_map_size`).
func shadow_map_size(land: Node = null) -> int:
	if effective_quality() != Quality.HIGH:
		return 2048
	var asked: Variant = land.get(&"shadow_map_size") if land != null else null
	return int(asked) if asked != null else 4096


func _apply_quality(viewport: Viewport, land: Node) -> void:
	if land != null and land.has_method("apply_quality"):
		land.call("apply_quality", effective_quality() != Quality.LOW)
	SteadySun.map_side = shadow_map_size(land)
	RenderingServer.directional_shadow_atlas_set_size(SteadySun.map_side, true)
	viewport.msaa_3d = effective_antialiasing()


func _apply_scale(viewport: Viewport) -> void:
	var share := effective_scale()
	var mode := UPSCALERS[upscaler]
	if share >= 1.0 and upscaler != Upscaler.TEMPORAL:
		mode = Viewport.SCALING_3D_MODE_BILINEAR
	# Scale first when leaving an upscaler, mode first when taking one: no odd pair in between.
	if mode == Viewport.SCALING_3D_MODE_BILINEAR:
		viewport.scaling_3d_mode = mode
		viewport.scaling_3d_scale = share
	else:
		viewport.scaling_3d_scale = share
		viewport.scaling_3d_mode = mode
	# The engine divides by the width of the screen, whatever is drawn of it.
	var lighter := detail_by_drawn_dots and mode == Viewport.SCALING_3D_MODE_FSR2
	viewport.mesh_lod_threshold = detail_for(share) if lighter else WHOLE_DETAIL


func _prepare_automatic(viewport: Viewport) -> void:
	var output := Vector2i(viewport.get_visible_rect().size)
	if viewport is Window:
		output = (viewport as Window).size
	var next := AutoGraphics.new(output, FPS_LIMITS[max_fps])
	var index := auto_step
	if automatic != null:
		index = automatic.step
	elif index < 0:
		index = next.first_guess(RenderingServer.get_video_adapter_type(), output)
	next.start_at(index)
	automatic = next
	auto_step = next.step
