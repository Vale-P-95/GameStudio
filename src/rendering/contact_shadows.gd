## Small shadows of the sun where the shadow map is too coarse: foot of a blade, of a stone, of
## a boot. A compute shader marches the depth of the picture towards the sun before the colours
## are drawn and leaves one byte per pixel; the light() of the shaders that ask multiplies the
## sun by it (`contact_shade.gdshaderinc`). So only the sun is taken away: sky, lamps, glow, fog
## and what the shadow map already shades stay as they are.
##
## Usage: `ContactShadows.apply(environment, effect)` and `effect.sun = the_sun`. Off by default.
## Forward+ only, one view, perspective cameras.
class_name ContactShadows
extends CompositorEffect

const CODE := preload("res://src/rendering/contact_shadows.glsl")
const INCLUDE := "res://assets/art/shaders/contact_shade.gdshaderinc"
## The global texture of the shaders. It belongs in the project settings; missing, it is made.
const MAP_NAME := &"contact_shade_map"
## Bytes of the constants handed to the shader.
const PUSH_BYTES := 80
## Pixels of a line that one group works on, as in the shader.
const GROUP := 64
## A sun exactly to the side has its lines meet nowhere: it is turned by this much at most.
const LEAST_SUNWARD := 0.02
## Frames after which a smaller view may take the map from a larger one that has gone.
const PATIENCE := 3

static var _declared := false

## Longest march, in pixels: the cost.
@export_range(8, 64, 4) var steps := 48
## Longest shadow (m). Near the camera the march ends first.
@export_range(0.05, 2.0, 0.05) var reach := 0.5
## How deep things are taken to be, as only their front is seen (m). More gives blades a shadow
## as wide as a plank; thick things have their body in the shadow map already.
@export_range(0.02, 1.0, 0.01) var thickness := 0.06
## Nothing is computed farther than this from the camera (m); it fades over the last quarter.
@export_range(5.0, 200.0, 1.0) var distance_end := 45.0
@export_range(0.0, 1.0, 0.05) var strength := 1.0

## Only things that fill their pixels, for shaders of the ground and of what stands on it: blades
## finer than a pixel neither give nor take a shadow (see MicroShadows). Needs MSAA to tell.
@export var solid_only := false

## The light whose shadows these are.
var sun: DirectionalLight3D

var _toward_sun := Vector3.ZERO
var _picture := Texture2DRD.new()
var _rd: RenderingDevice
var _shaders: Array[RID] = []
var _pipelines: Array[RID] = []
var _nearest: RID
var _map: RID
var _size := Vector2i.ZERO
var _wanted := Vector2i.ZERO
var _served := 0
var _frame := 0
var _shown := false


func _init() -> void:
	# After the depth of this frame, before its colours and even its shadow maps.
	effect_callback_type = EFFECT_CALLBACK_TYPE_PRE_OPAQUE
	# With MSAA the points themselves are read: the engine is spared a pass over the picture.
	access_resolved_depth = false
	declare()
	RenderingServer.call_on_render_thread(_build)
	RenderingServer.frame_pre_draw.connect(_prepare)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		if _shown:
			# Of this object only the values are left by now, not its functions.
			RenderingServer.global_shader_parameter_set(MAP_NAME, RID())
		if _rd != null:
			# The pipelines go away with their shaders.
			for rid: RID in _shaders + [_nearest, _map]:
				if rid.is_valid():
					_rd.free_rid(rid)


## Puts the effect on the compositor of `environment`, or takes it off with null.
static func apply(environment: WorldEnvironment, effect: ContactShadows) -> void:
	var compositor := environment.compositor
	if compositor == null:
		compositor = Compositor.new()
		environment.compositor = compositor
	var others := compositor.compositor_effects.filter(
		func(one: CompositorEffect) -> bool: return not one is ContactShadows
	)
	if effect != null:
		others.append(effect)
	compositor.compositor_effects = others


## The map of the last frame, one byte per pixel, 255 = sun. Read it from the render thread.
func map() -> RID:
	return _map


## Its size in pixels: that of the picture before it is enlarged. Zero when nothing is drawn.
func map_size() -> Vector2i:
	return _size


## Makes the global texture if the project does not have it. Before any shader that reads it.
static func declare() -> void:
	if not _declared and not ProjectSettings.has_setting("shader_globals/" + MAP_NAME):
		RenderingServer.global_shader_parameter_add(
			MAP_NAME, RenderingServer.GLOBAL_VAR_TYPE_SAMPLER2D, RID()
		)
	_declared = true


## The code of a spatial shader with its light() asking for the small shadows, for trials: the
## same code when it has no light() of its own. A light() that lives in an include is not seen.
static func with_shade(code: String) -> String:
	var from := code.find("void light()")
	if from < 0 or code.contains(INCLUDE):
		return code
	var open := code.find("{", from)
	var body := code.substr(open + 1).replace("ATTENUATION", "sun_seen")
	var first := (
		"\n\tfloat sun_seen = ATTENUATION"
		+ " * contact_shade(FRAGCOORD.xy, VIEWPORT_SIZE, LIGHT_IS_DIRECTIONAL);"
	)
	return (
		code.substr(0, from)
		+ '#include "%s"\n\n' % INCLUDE
		+ code.substr(from, open + 1 - from)
		+ first
		+ body
	)


func _build() -> void:
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:
		return
	for version: StringName in [&"plain", &"many_points"]:
		var shader := _rd.shader_create_from_spirv(CODE.get_spirv(version))
		_shaders.append(shader)
		_pipelines.append(_rd.compute_pipeline_create(shader) if shader.is_valid() else RID())
	_nearest = _rd.sampler_create(RDSamplerState.new())


## Before the frame, on the main thread: where the sun is, and the map at the size of the view.
func _prepare() -> void:
	_frame += 1
	_toward_sun = Vector3.ZERO
	var lit := (
		enabled
		and is_instance_valid(sun)
		and sun.is_visible_in_tree()
		and sun.light_energy > 0.0
		and strength > 0.0
	)
	if lit:
		_toward_sun = sun.global_basis.z.normalized()
	# No view has asked for a while: the effect is off the compositor.
	if _shown and (not lit or _frame - _served > PATIENCE):
		_show(RID())
		_size = Vector2i.ZERO
	elif lit and _wanted != _size and _wanted != Vector2i.ZERO:
		RenderingServer.call_on_render_thread(_make_map.bind(_wanted))
	_wanted = Vector2i.ZERO


func _make_map(size: Vector2i) -> void:
	if _rd == null:
		return
	var old := _map
	var form := RDTextureFormat.new()
	form.format = RenderingDevice.DATA_FORMAT_R8_UNORM
	form.width = size.x
	form.height = size.y
	form.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		| RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT
	)
	_map = _rd.texture_create(form, RDTextureView.new())
	_rd.texture_clear(_map, Color.WHITE, 0, 1, 0, 1)
	_picture.texture_rd_rid = _map
	_size = size
	_show(_picture.get_rid())
	if old.is_valid():
		_rd.free_rid(old)


func _show(picture: RID) -> void:
	_shown = picture.is_valid()
	RenderingServer.global_shader_parameter_set(MAP_NAME, picture)


func _render_callback(_type: int, data: RenderData) -> void:
	var buffers := data.get_render_scene_buffers() as RenderSceneBuffersRD
	if _toward_sun == Vector3.ZERO or _rd == null or buffers == null or _pipelines.is_empty():
		return
	var size := buffers.get_internal_size()
	if size != _size:
		# Small views of the same land (portraits, maps) do without while the large one lives.
		if size.x * size.y > _size.x * _size.y or _frame - _served > PATIENCE:
			_wanted = size
			_served = _frame
		return
	_served = _frame
	var points := buffers.get_msaa_3d() != RenderingServer.VIEWPORT_MSAA_DISABLED
	var version := 1 if points else 0
	if not _pipelines[version].is_valid() or not _map.is_valid():
		return
	var scene := data.get_render_scene_data()
	var lens := scene.get_cam_projection()
	var sunward := scene.get_cam_transform().basis.inverse() * _toward_sun
	var uniforms := UniformSetCacheRD.get_cache(
		_shaders[version], 0, _uniforms(buffers.get_depth_layer(0, points))
	)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipelines[version])
	_rd.compute_list_bind_uniform_set(list, uniforms, 0)
	for block in blocks_of(lens, sunward, size):
		var push := push_constant(block, lens, size)
		_rd.compute_list_set_push_constant(list, push, push.size())
		_rd.compute_list_dispatch(list, block["lines"], 1, 1)
	_rd.compute_list_end()


## The stretches of the screen to march: each is up to 64 columns (or rows) deep and as many
## lines wide as it takes to touch every pixel of it. Together they cover the screen once.
static func blocks_of(lens: Projection, sunward: Vector3, size: Vector2i) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if lens.w.w != 0.0:  # an orthogonal lens: its lines do not meet
		return out
	var toward := sunward
	if absf(toward.z) < LEAST_SUNWARD:
		toward.z = LEAST_SUNWARD if toward.z > 0.0 else -LEAST_SUNWARD
	var clip := lens * Vector4(toward.x, toward.y, toward.z, 0.0)
	var place := (Vector2(clip.x, clip.y) / clip.w * 0.5 + Vector2(0.5, 0.5)) * Vector2(size)
	for upright: bool in [false, true]:
		var sun_at := Vector2(place.y, place.x) if upright else place
		var frame := Vector2i(size.y, size.x) if upright else size
		for side: int in [-1, 1]:
			# Columns whose middle is on this side of the sun.
			var split := clampi(ceili(sun_at.x - 0.5), 0, frame.x)
			var first := split if side > 0 else 0
			var last := frame.x if side > 0 else split
			# In front of the camera the sun draws the lines in, behind it pushes them out.
			var onward := -side if clip.w > 0.0 else side
			for low in range(first, last, GROUP):
				var high := mini(low + GROUP, last) - 1
				var lines := _lines(sun_at, frame.y, low, high)
				if lines.y < lines.x:
					continue
				var far_end := low if side < 0 else high
				(
					out
					. append(
						{
							"sun": sun_at,
							"upright": upright,
							"start": low if onward > 0 else low + GROUP - 1,
							"onward": onward,
							"first": int(lines.x),
							"lines": int(lines.y - lines.x) + 1,
							"anchor": far_end + 0.5 - sun_at.x,
							"sunward": clip.w,
						}
					)
				)
	return out


## First and last line that touch the columns `low` to `high`, all on one side of the sun.
static func _lines(sun_at: Vector2, height: int, low: int, high: int) -> Vector2i:
	var near := minf(absf(low + 0.5 - sun_at.x), absf(high + 0.5 - sun_at.x))
	var far := maxf(absf(low + 0.5 - sun_at.x), absf(high + 0.5 - sun_at.x))
	near = maxf(near, 0.5)
	var top := 0.5 - sun_at.y
	var bottom := height - 0.5 - sun_at.y
	# The lines of a quarter of the screen: never farther aside than along.
	var from := maxf(minf(top, top * far / near), -far)
	var to := minf(maxf(bottom, bottom * far / near), far)
	# `far` pixels from the sun the lines are a pixel apart.
	return Vector2i(floori(from), ceili(to))


## The constants of the shader, in its order.
func push_constant(block: Dictionary, lens: Projection, size: Vector2i) -> PackedByteArray:
	var upright: bool = block["upright"]
	var sun_at: Vector2 = block["sun"]
	var bytes := PackedByteArray()
	bytes.resize(PUSH_BYTES)
	bytes.encode_float(0, sun_at.x)
	bytes.encode_float(4, sun_at.y)
	bytes.encode_s32(8, size.y if upright else size.x)
	bytes.encode_s32(12, size.x if upright else size.y)
	bytes.encode_s32(16, 1 if upright else 0)
	bytes.encode_s32(20, block["start"])
	bytes.encode_s32(24, block["onward"])
	bytes.encode_s32(28, block["first"])
	bytes.encode_float(32, block["anchor"])
	bytes.encode_float(36, -lens.z.z)
	bytes.encode_float(40, lens.w.z)
	bytes.encode_float(44, block["sunward"])
	bytes.encode_s32(48, mini(steps, GROUP))
	bytes.encode_float(52, reach)
	bytes.encode_float(56, thickness)
	bytes.encode_float(60, distance_end)
	bytes.encode_float(64, strength)
	bytes.encode_float(68, 2.0 / (absf(lens.y.y) * size.y))
	bytes.encode_float(72, 1.0 if solid_only else 0.0)
	return bytes


func _uniforms(depth: RID) -> Array[RDUniform]:
	var read := RDUniform.new()
	read.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
	read.binding = 0
	read.add_id(_nearest)
	read.add_id(depth)
	var write := RDUniform.new()
	write.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
	write.binding = 1
	write.add_id(_map)
	return [read, write]
