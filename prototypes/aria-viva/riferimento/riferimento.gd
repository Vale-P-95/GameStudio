## PROTOTYPE - NOT FOR PRODUCTION
## The truth the other airs are measured against: for every point of the screen, `steps` equal steps
## along the ray up to the surface (or `reach` metres), the shadow of the sun read at each one.
## Far too slow for the game: it is spread over many frames, so camera and sun must stand still.
## Not thread-safe: change the values, then call `restart()`, from the main thread.
##
## [codeblock]
## var truth := Reference.new()
## truth.attach(land)                       # what Valle.build() returned
## truth.air = FileAccess.get_file_as_string("res://my_air.glslinc")
## truth.restart()
## while not truth.finished:
##     await RenderingServer.frame_post_draw
## truth.save("res://out/riferimento/bosco")
## [/codeblock]
extends RefCounted

const Shadows := preload("res://riferimento/ombre.gd")
const HERE := "res://riferimento/"
## Steps walked by one dispatch: keeps each frame short, also with software drawing.
const WORK := 12000000

## GLSL text with `heavy_sigma`, `sun_through` and `local_air`. It may declare its own textures and
## buffers on `set = 1` and may use the macro `SUNWARD`. A fourth function,
## `float sky_through(vec3 p)`, is used when the text also says `#define HAS_SKY_THROUGH`.
var air := FileAccess.get_file_as_string(HERE + "aria_prova.glslinc")
## Returns the Array[RDUniform] of `set = 1`, called on the drawing thread. Leave empty if unused.
var air_uniforms := Callable()
var steps := 512
## Longest walk, for the sky too (m).
var reach := 400.0
var lobes := Vector3(0.75, -0.2, 0.35)
## Irradiance of the sun and radiance of the sky, linear light. Filled by `attach`.
var sun_light := Vector3.ZERO
var sky_light := Vector3.ZERO
var shadows := true
## How far behind an obstacle the air already counts as dark (m).
var bias := 0.03
var finished := false
## Why it stopped, or "" when all is well.
var problem := ""

var _land: Dictionary
var _finder := Shadows.new()
var _atlas: RID
var _frame := 0
var _row := 0
var _size := Vector2i.ZERO
var _shader: RID
var _pipe: RID
var _shader_text := ""
var _lay: RID
var _lay_pipe: RID
var _nearest: RID
var _given: RID
var _pictures: Dictionary[String, RID] = {}
var _raw: Dictionary[String, PackedByteArray] = {}


## One moment of the drawn frame, handed back to the owner.
class Moment:
	extends CompositorEffect
	var act: Callable

	func _init(when: EffectCallbackType, what: Callable) -> void:
		effect_callback_type = when
		act = what

	func _render_callback(_type: int, data: RenderData) -> void:
		act.call(data)


## Hangs the reference on a land made by `Valle.build()`, before its first drawn frame.
## Takes the light from the scene: in Godot a sun of energy 1 is an irradiance of PI.
func attach(land: Dictionary) -> void:
	_land = land
	var sun: DirectionalLight3D = land.sun
	var env: Environment = land.environment
	sun_light = _rgb(sun.light_color) * sun.light_energy * PI
	sky_light = _rgb(env.ambient_light_color) * env.ambient_light_energy
	(land.world as WorldEnvironment).compositor.compositor_effects = [
		Moment.new(CompositorEffect.EFFECT_CALLBACK_TYPE_PRE_OPAQUE, _before),
		Moment.new(CompositorEffect.EFFECT_CALLBACK_TYPE_POST_OPAQUE, _after),
		Moment.new(CompositorEffect.EFFECT_CALLBACK_TYPE_POST_TRANSPARENT, _walk),
	]


## Starts again: to be called after any change of camera, sun, air or numbers.
func restart() -> void:
	finished = false
	problem = ""
	_row = 0
	_frame = mini(_frame, 1)


## Takes the reference off the land and gives back everything it holds on the graphics card.
func detach() -> void:
	(_land.world as WorldEnvironment).compositor.compositor_effects = []
	RenderingServer.call_on_render_thread(_free)


## Air of the last finished picture, row by row from the top: 4 floats a point, light rgb then T.
func air_data() -> PackedFloat32Array:
	return _raw["aria"].to_float32_array()


## Metres from the eye to the surface along the ray, one float a point; 1e9 is the sky.
func distance_data() -> PackedFloat32Array:
	return _raw["distanza"].to_float32_array()


func size() -> Vector2i:
	return _size


## Writes `<path>_aria.bin`, `<path>_scena.bin` (RGBA, 32-bit float), `<path>_distanza.bin` (one
## float), `<path>_luce.exr` and `<path>.json` with what was used.
func save(path: String) -> void:
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	for key in _raw:
		var file := FileAccess.open("%s_%s.bin" % [path, key], FileAccess.WRITE)
		file.store_buffer(_raw[key])
	var picture := Image.create_from_data(_size.x, _size.y, false, Image.FORMAT_RGBAF, _raw["aria"])
	picture.save_exr(path + "_luce.exr")
	var camera: Camera3D = _land.camera
	var toward := (_land.sun as DirectionalLight3D).global_basis.z
	var told := {
		"larghezza": _size.x,
		"altezza": _size.y,
		"passi": steps,
		"portata_m": reach,
		"lobi": [lobes.x, lobes.y, lobes.z],
		"sole_irradianza": [sun_light.x, sun_light.y, sun_light.z],
		"cielo_radianza": [sky_light.x, sky_light.y, sky_light.z],
		"verso_il_sole": [toward.x, toward.y, toward.z],
		"occhio": [camera.global_position.x, camera.global_position.y, camera.global_position.z],
		"campo_visivo": camera.fov,
		"ombre": shadows,
		"aria_md5": air.md5_text(),
	}
	FileAccess.open(path + ".json", FileAccess.WRITE).store_string(JSON.stringify(told, "\t"))


func _before(_data: RenderData) -> void:
	if _frame == 0:
		_finder.open(RenderingServer.get_rendering_device())


func _after(_data: RenderData) -> void:
	if _frame == 0:
		_atlas = _finder.close()
	_frame += 1


func _walk(data: RenderData) -> void:
	# The first frames only settle shadows and buffers.
	if _frame < 4 or problem != "":
		return
	var rd := RenderingServer.get_rendering_device()
	if not rd.texture_is_valid(_atlas):
		_stop("shadow atlas not found: attach the reference before the first drawn frame")
		return
	var buffers := data.get_render_scene_buffers() as RenderSceneBuffersRD
	_prepare(rd, buffers.get_internal_size())
	if problem != "":
		return
	if _row < _size.y:
		_some_rows(rd, buffers.get_depth_layer(0))
	if _row >= _size.y:
		_lay_down(rd, buffers.get_color_layer(0))
		if not finished:
			for key in _pictures:
				_raw[key] = rd.texture_get_data(_pictures[key], 0)
			finished = true


func _prepare(rd: RenderingDevice, now: Vector2i) -> void:
	if not _given.is_valid():
		_given = rd.storage_buffer_create(108 * 4)
		_nearest = rd.sampler_create(RDSamplerState.new())
		_lay = _compile(rd, FileAccess.get_file_as_string(HERE + "posa.glslinc"))
		_lay_pipe = rd.compute_pipeline_create(_lay)
	if now != _size:
		_size = now
		_row = 0
		var rgba := RenderingDevice.DATA_FORMAT_R32G32B32A32_SFLOAT
		var shapes := {
			"aria": rgba, "scena": rgba, "distanza": RenderingDevice.DATA_FORMAT_R32_SFLOAT
		}
		for key: String in shapes:
			if _pictures.has(key):
				rd.free_rid(_pictures[key])
			_pictures[key] = _picture(rd, now, shapes[key])
	var text := FileAccess.get_file_as_string(HERE + "marcia.glslinc")
	text = text.replace("//LOBES\n", FileAccess.get_file_as_string(HERE + "fase.glslinc"))
	text = text.replace("//AIR\n", air + "\n")
	if text != _shader_text:
		if _shader.is_valid():
			rd.free_rid(_shader)
		_shader_text = text
		_shader = _compile(rd, text)
		if _shader.is_valid():
			_pipe = rd.compute_pipeline_create(_shader)


func _some_rows(rd: RenderingDevice, depth: RID) -> void:
	_tell(rd)
	var rows := clampi(WORK / (steps * _size.x) / 8 * 8, 8, _size.y - _row)
	var push := PackedInt32Array([0, _row, _size.x, _row + rows]).to_byte_array()
	var sampled := RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
	var image := RenderingDevice.UNIFORM_TYPE_IMAGE
	var given: Array[RDUniform] = [
		_uniform(sampled, 0, [_nearest, depth]),
		_uniform(sampled, 1, [_nearest, _atlas]),
		_uniform(image, 2, [_pictures["aria"]]),
		_uniform(image, 3, [_pictures["distanza"]]),
		_uniform(RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, 4, [_given]),
	]
	var list := rd.compute_list_begin()
	rd.compute_list_bind_compute_pipeline(list, _pipe)
	rd.compute_list_bind_uniform_set(list, UniformSetCacheRD.get_cache(_shader, 0, given), 0)
	if air_uniforms.is_valid():
		var own: Array[RDUniform] = air_uniforms.call()
		rd.compute_list_bind_uniform_set(list, UniformSetCacheRD.get_cache(_shader, 1, own), 1)
	rd.compute_list_set_push_constant(list, push, push.size())
	rd.compute_list_dispatch(list, ceili(_size.x / 8.0), ceili(rows / 8.0), 1)
	rd.compute_list_end()
	_row += rows


func _lay_down(rd: RenderingDevice, picture: RID) -> void:
	var image := RenderingDevice.UNIFORM_TYPE_IMAGE
	var given: Array[RDUniform] = [
		_uniform(image, 0, [picture]),
		_uniform(image, 1, [_pictures["aria"]]),
		_uniform(image, 2, [_pictures["scena"]]),
	]
	var list := rd.compute_list_begin()
	rd.compute_list_bind_compute_pipeline(list, _lay_pipe)
	rd.compute_list_bind_uniform_set(list, UniformSetCacheRD.get_cache(_lay, 0, given), 0)
	rd.compute_list_dispatch(list, ceili(_size.x / 8.0), ceili(_size.y / 8.0), 1)
	rd.compute_list_end()


func _tell(rd: RenderingDevice) -> void:
	var camera: Camera3D = _land.camera
	var sun: DirectionalLight3D = _land.sun
	var aspect := float(_size.x) / _size.y
	var side := rd.texture_get_format(_atlas).width
	var cast := Shadows.cascades(sun, camera, aspect, side)
	var f := PackedFloat32Array()
	_add(f, Projection(camera.global_transform))
	for one: Projection in cast.maps:
		_add(f, one)
	var toward := sun.global_basis.z.normalized()
	var tall := tan(deg_to_rad(camera.fov) * 0.5)
	for v: Vector4 in [
		cast.splits,
		cast.ranges,
		Vector4(toward.x, toward.y, toward.z, 1.0 if shadows else 0.0),
		Vector4(sun_light.x, sun_light.y, sun_light.z, bias),
		Vector4(sky_light.x, sky_light.y, sky_light.z, reach),
		Vector4(lobes.x, lobes.y, lobes.z, camera.near),
		Vector4(tall * aspect, tall, camera.far, steps),
	]:
		f.append_array([v.x, v.y, v.z, v.w])
	var bytes := f.to_byte_array()
	rd.buffer_update(_given, 0, bytes.size(), bytes)


func _compile(rd: RenderingDevice, text: String) -> RID:
	var source := RDShaderSource.new()
	# The version line has to come first: drop the comment above it.
	source.source_compute = text.substr(text.find("#version"))
	var spirv := rd.shader_compile_spirv_from_source(source)
	if spirv.compile_error_compute != "":
		_stop(spirv.compile_error_compute)
		return RID()
	return rd.shader_create_from_spirv(spirv)


func _stop(why: String) -> void:
	problem = why
	finished = true
	push_error(why)


func _free() -> void:
	var rd := RenderingServer.get_rendering_device()
	for rid: RID in [_shader, _lay, _nearest, _given] + _pictures.values():
		if rid.is_valid():
			rd.free_rid(rid)
	_pictures.clear()
	_shader = RID()
	_lay = RID()
	_nearest = RID()
	_given = RID()


static func _picture(rd: RenderingDevice, wide: Vector2i, form: int) -> RID:
	var shape := RDTextureFormat.new()
	shape.width = wide.x
	shape.height = wide.y
	shape.format = form
	shape.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
	)
	return rd.texture_create(shape, RDTextureView.new())


static func _uniform(type: int, binding: int, ids: Array) -> RDUniform:
	var one := RDUniform.new()
	one.uniform_type = type
	one.binding = binding
	for id: RID in ids:
		one.add_id(id)
	return one


static func _add(f: PackedFloat32Array, m: Projection) -> void:
	for i in 4:
		f.append_array([m[i].x, m[i].y, m[i].z, m[i].w])


static func _rgb(colour: Color) -> Vector3:
	var c := colour.srgb_to_linear()
	return Vector3(c.r, c.g, c.b)
