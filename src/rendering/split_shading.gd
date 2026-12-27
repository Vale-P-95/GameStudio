## Draws edges and colours apart: the land goes into a picture of half the pixels a side with
## four edge points each, as many as the pixels of the screen, so a quarter of the colours is
## computed and every outline stays. The screen is woven from those points and from what the
## last frames saw; tonemap, glow and interface work on the full picture as always.
##
## Add it under the viewport of the land and it takes over; remove it and all is as before. The
## camera of the game stays the camera of the game: input, labels and scripts see no difference.
## Forward+ only.
class_name SplitShading
extends Node

## Where the four frames of a round look, in small pixels.
const LOOKS: Array[Vector2] = [
	Vector2(-0.25, -0.25), Vector2(0.25, 0.25), Vector2(0.25, -0.25), Vector2(-0.25, 0.25)
]
## What of the environment belongs to the finished picture and not to the land.
const FINISH := ["tonemap_", "glow_", "adjustment_"]

## Pixels a side of the small picture out of those of the screen: at a half a quarter of the colours
## is computed, at 0.67 a little less than half.
@export_range(0.5, 1.0, 0.01) var share := 0.5
# The numbers below were learned by `tools/velatura/weave.py` from walks in the Hollow Plains.
@export_range(0.0, 16.0, 0.05) var patience := 1.25
@export_range(0.5, 3.0, 0.05) var leeway := 1.0
@export_range(0.2, 0.6, 0.01) var reach := 0.45
@export_range(0.3, 4.0, 0.05) var centre := 0.95
@export_range(0.3, 1.5, 0.01) var crisp := 0.83
@export_range(0.0, 60.0, 1.0) var doubt := 15.0

## Where the land is really drawn.
var small: SubViewport

var _screen: Viewport
var _small_eye := SplitShadingEye.new()
var _screen_eye := SplitShadingEye.new(_small_eye)
var _small_compositor := Compositor.new()
var _screen_compositor := Compositor.new()
var _finish := Environment.new()
var _finish_names: Array[StringName] = []
var _nothing: RID
var _small_camera: RID
var _screen_camera: RID
var _look := 0


func _enter_tree() -> void:
	_screen = get_viewport()
	small = SubViewport.new()
	small.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	small.msaa_3d = Viewport.MSAA_4X
	add_child(small)
	_small_compositor.compositor_effects = [_small_eye]
	_screen_compositor.compositor_effects = [_screen_eye]
	_finish.background_mode = Environment.BG_COLOR
	_finish.background_color = Color.BLACK
	_finish.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED
	_finish.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	for property in _finish.get_property_list():
		var its_name: String = property["name"]
		if property["type"] != TYPE_NIL and FINISH.any(its_name.begins_with):
			_finish_names.append(StringName(its_name))
	_nothing = RenderingServer.scenario_create()
	_small_camera = RenderingServer.camera_create()
	_screen_camera = RenderingServer.camera_create()
	RenderingServer.camera_set_compositor(_small_camera, _small_compositor.get_rid())
	RenderingServer.camera_set_compositor(_screen_camera, _screen_compositor.get_rid())
	RenderingServer.camera_set_environment(_screen_camera, _finish.get_rid())
	RenderingServer.frame_pre_draw.connect(_prepare)


func _exit_tree() -> void:
	RenderingServer.frame_pre_draw.disconnect(_prepare)
	var screen := _screen.get_viewport_rid()
	RenderingServer.viewport_set_scenario(screen, _screen.find_world_3d().scenario)
	RenderingServer.viewport_set_msaa_3d(screen, int(_screen.msaa_3d))
	RenderingServer.viewport_set_scaling_3d_scale(screen, _screen.scaling_3d_scale)
	var camera := _screen.get_camera_3d()
	RenderingServer.viewport_attach_camera(
		screen, camera.get_camera_rid() if camera != null else RID()
	)
	small.queue_free()
	for rid: RID in [_small_camera, _screen_camera, _nothing]:
		RenderingServer.free_rid(rid)


## The small picture: half as wide and half as tall it has one edge point per pixel of the screen.
static func small_size(screen: Vector2i, of_side: float = 0.5) -> Vector2i:
	return Vector2i(ceili(screen.x * of_side), ceili(screen.y * of_side)).max(Vector2i.ONE)


## Height of the near plane of `camera` and its middle, whatever way its lens is described.
static func near_plane(camera: Camera3D, aspect: float) -> Vector3:
	if camera.projection == Camera3D.PROJECTION_FRUSTUM:
		var side := camera.size
		if camera.keep_aspect == Camera3D.KEEP_WIDTH:
			side /= aspect
		return Vector3(side, camera.frustum_offset.x, camera.frustum_offset.y)
	var half := tan(deg_to_rad(camera.fov) * 0.5) * camera.near
	if camera.keep_aspect == Camera3D.KEEP_WIDTH:
		half /= aspect
	return Vector3(half * 2.0, 0.0, 0.0)


## Just before the frame is drawn, when the camera has made its last move.
func _prepare() -> void:
	var camera := _screen.get_camera_3d()
	if camera == null or camera.projection == Camera3D.PROJECTION_ORTHOGONAL:
		return
	var full := Vector2i(_screen.get_visible_rect().size)
	if _screen is Window:
		full = (_screen as Window).size
	elif _screen is SubViewport:
		full = (_screen as SubViewport).size
	var half := small_size(full, share)
	if small.size != half:
		small.size = half
	_match_settings()
	var lens := near_plane(camera, float(full.x) / full.y)
	_look = (_look + 1) % LOOKS.size()
	var step := LOOKS[_look] * lens.x / half.y
	# The engine measures the frustum by its height only if told to keep it.
	RenderingServer.camera_set_use_vertical_aspect(_small_camera, false)
	RenderingServer.camera_set_frustum(
		_small_camera, lens.x, Vector2(lens.y, lens.z) + step, camera.near, camera.far
	)
	RenderingServer.camera_set_transform(_small_camera, camera.get_camera_transform())
	RenderingServer.camera_set_cull_mask(_small_camera, camera.cull_mask)
	var environment := camera.environment
	RenderingServer.camera_set_environment(
		_small_camera, environment.get_rid() if environment != null else RID()
	)
	RenderingServer.camera_set_perspective(_screen_camera, camera.fov, camera.near, camera.far)
	RenderingServer.viewport_attach_camera(small.get_viewport_rid(), _small_camera)
	var screen := _screen.get_viewport_rid()
	RenderingServer.viewport_attach_camera(screen, _screen_camera)
	RenderingServer.viewport_set_scenario(screen, _nothing)
	RenderingServer.viewport_set_msaa_3d(screen, RenderingServer.VIEWPORT_MSAA_DISABLED)
	RenderingServer.viewport_set_scaling_3d_scale(screen, 1.0)
	_screen_eye.patience = patience
	_screen_eye.leeway = leeway
	_screen_eye.reach = reach
	_screen_eye.centre = centre
	_screen_eye.crisp = crisp
	_screen_eye.doubt = doubt


func _match_settings() -> void:
	# Fewer pixels: shapes and textures must stay as detailed as on the full picture.
	small.mesh_lod_threshold = _screen.mesh_lod_threshold * share
	small.texture_mipmap_bias = log(share) / log(2.0)
	small.positional_shadow_atlas_size = _screen.positional_shadow_atlas_size
	small.use_occlusion_culling = _screen.use_occlusion_culling
	var world := _screen.find_world_3d()
	var land := world.environment if world.environment != null else world.fallback_environment
	var camera := _screen.get_camera_3d()
	if camera != null and camera.environment != null:
		land = camera.environment
	if land == null:
		return
	for its_name in _finish_names:
		var value: Variant = land.get(its_name)
		if _finish.get(its_name) != value:
			_finish.set(its_name, value)
