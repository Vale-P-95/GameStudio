## PROTOTYPE - NOT FOR PRODUCTION
## Light and air in our own cells, handed to the engine through the history of its volumetric fog:
## opaque surfaces, sky and glass then receive it without any change to their shaders.
## Use: fill `sun`, `inputs`, then `attach(world_environment)`.
##
## Depends on internals of Godot 4.7.2 (fog textures and sun shadow atlas found by RidTrap).
## One view only; rendering on the main thread.
class_name AirVolume
extends CompositorEffect

const RidTrap := preload("rid_trap.gd")
const Cascades := preload("sun_cascades.gd")
const Inputs := preload("air_inputs.gd")
const FRAME_BYTES := 6 * 64 + 12 * 16 + 8 * 16
const MAX_TRIES := 4

## The sun that casts the shadows (4 splits).
var sun: DirectionalLight3D
## What fills the air.
var inputs: Inputs

## Engine fog volume size: at 16:9 the cells are (size * 1.28) x (size / 1.28) x depth.
var size := 96
var depth := 80
## Length of the volume (m) and exponent of the slice spacing.
var length_m := 160.0
var spread := 2.2
## Shadow samples per cell and frame, and for cells without history.
var samples := 4
var samples_new := 16
## Time constant of the temporal mean (s): the same look at any frame rate.
var settle_seconds := 0.12
## Fixed frame time for tests; 0 = measured.
var fixed_delta := 0.0
## Sun light in the air over the light on surfaces (1 = physical). Above 1 is an art choice:
## it makes the shafts read against the shadowed air.
var sun_gain := 1.7
## Radiance of the sky seen by the air (linear): the colour of air in shadow.
var sky_radiance := Vector3(0.050, 0.095, 0.220)
## Phase: forward g, backward g, share of the backward lobe.
var lobes := Vector3(0.72, -0.2, 0.3)
## Multiple scattering: octave count and (attenuation, energy, eccentricity) factors.
var octaves := 3
var octave_abc := Vector3(0.45, 0.45, 0.55)
## Steps and reach (m) of the self shadow of thick air toward the sun.
var self_steps := 3
var self_reach := 42.0
## Side of our copy of the shadow atlas, and receiver bias (m).
var shadow_size := 2048
var shadow_bias := 0.06
## Roofed places: [AABB, share of sky light left inside]. At most 4.
var sky_blockers: Array = []

var _environment: Environment
var _tail := Tail.new()
var _rd: RenderingDevice
var _trap: RidTrap
var _engine := {}
var _tries := 0
var _rebuilding := false
var _dims := Vector3i.ZERO
var _atlas_size := 4096
var _shaders := {}
var _pipes := {}
var _own := {}
var _turn := 0
var _frame := 0
var _cams: Array[Dictionary] = []
var _shadow_of := {}
var _history_ready := false
var _clock := 0


class Tail:
	extends CompositorEffect
	var head: WeakRef

	func _render_callback(_type: int, data: RenderData) -> void:
		var owner: AirVolume = head.get_ref()
		if owner != null:
			owner._after_opaque(data)


func _init() -> void:
	effect_callback_type = EFFECT_CALLBACK_TYPE_PRE_OPAQUE
	_tail.effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_POST_OPAQUE
	_tail.head = weakref(self)


## Sets the engine fog up as a mere door for our volume and adds the two effects.
func attach(world: WorldEnvironment) -> void:
	_environment = world.environment
	RenderingServer.environment_set_volumetric_fog_filter_active(false)
	RenderingServer.environment_set_volumetric_fog_volume_size(size, depth)
	_environment.volumetric_fog_enabled = true
	_environment.volumetric_fog_density = 0.0
	_environment.volumetric_fog_length = length_m
	_environment.volumetric_fog_detail_spread = spread
	_environment.volumetric_fog_ambient_inject = 0.0
	_environment.volumetric_fog_sky_affect = 1.0
	_environment.volumetric_fog_temporal_reprojection_enabled = true
	_environment.volumetric_fog_temporal_reprojection_amount = 1.0
	if world.compositor == null:
		world.compositor = Compositor.new()
	var effects := world.compositor.compositor_effects
	effects.append(self)
	effects.append(_tail)
	world.compositor.compositor_effects = effects


## Cells, bytes of our textures, bytes of the engine's, texture fetches of the shadow per cell.
func counts() -> Dictionary:
	var cells := _dims.x * _dims.y * _dims.z
	var copy := shadow_size * shadow_size * (2 if _own.get("copy_16", false) else 4)
	return {
		"grid": _dims,
		"cells": cells,
		"own_bytes": cells * 10 + copy,
		"engine_bytes": cells * 36,
		"shadow_fetches": samples,
		"shadow_fetches_new": samples_new,
		"ready": _history_ready,
	}


## The visibility of every cell, for tests: {grid, values}. Render thread only.
func read_visibility() -> Dictionary:
	var bytes := _rd.texture_get_data(_own["vis%d" % _turn], 0)
	var values := PackedFloat32Array()
	values.resize(bytes.size() / 4)
	for i in values.size():
		values[i] = bytes.decode_half(i * 4)
	return {"grid": _dims, "values": values}


func _render_callback(_type: int, data: RenderData) -> void:
	if sun == null or inputs == null:
		return
	if _rd == null:
		_rd = RenderingServer.get_rendering_device()
		_prepare()
	var scene := data.get_render_scene_data()
	var lens := scene.get_cam_projection()
	var view := {"transform": scene.get_cam_transform(), "lens": _lens(lens)}
	var delta := _delta()
	if not _engine_alive():
		_history_ready = false
		if _trap == null and not _rebuilding and _tries < MAX_TRIES:
			_trap = RidTrap.new(_rd)
			_trap.open()
	elif _cams.size() > 0 and _shadow_of.has("maps"):
		_compute(view, delta)
	_cams.push_front(view)
	if _cams.size() > 2:
		_cams.pop_back()


func _after_opaque(_data: RenderData) -> void:
	if _rd == null:
		return
	if _trap != null:
		_take(_trap.close())
		_trap = null
	if _engine_alive() and _cams.size() > 0:
		_copy_shadow()


## (tan of half horizontal fov, tan of half vertical fov, near, far). The matrix handed to effects
## has reversed depth (1 near, 0 far), so get_z_near/far cannot be used on it.
func _lens(m: Projection) -> Vector4:
	var a := m.z.z
	var b := m.w.z
	return Vector4(1.0 / absf(m.x.x), 1.0 / absf(m.y.y), b / (1.0 + a), b / a)


func _delta() -> float:
	var now := Time.get_ticks_usec()
	var passed := clampf((now - _clock) * 1e-6, 0.001, 0.25)
	_clock = now
	return fixed_delta if fixed_delta > 0.0 else passed


func _engine_alive() -> bool:
	if _engine.is_empty():
		return false
	for key: String in ["atlas", "history", "density", "emissive"]:
		if not _rd.texture_is_valid(_engine[key]):
			_engine.clear()
			_tries = 0
			return false
	return true


## Picks fog history, density and emission maps and the sun atlas out of what the trap caught.
func _take(found: Array[RID]) -> void:
	var out := {}
	var integers: Array[RID] = []
	for rid in found:
		var form := _rd.texture_get_format(rid)
		var flat := form.texture_type == RenderingDevice.TEXTURE_TYPE_2D
		var deep := (
			form.format
			in [RenderingDevice.DATA_FORMAT_D16_UNORM, RenderingDevice.DATA_FORMAT_D32_SFLOAT]
		)
		if flat and deep and form.width == _atlas_size and form.height == _atlas_size:
			out["atlas"] = rid
		elif form.texture_type != RenderingDevice.TEXTURE_TYPE_3D:
			continue
		elif form.format == RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT:
			# The history is the only one that can be sampled and copied into.
			if form.usage_bits == 265:
				out["history"] = rid
				_resize(Vector3i(form.width, form.height, form.depth))
		elif form.format == RenderingDevice.DATA_FORMAT_R32_UINT:
			integers.append(rid)
	if integers.size() == 3:
		out["density"] = integers[0]
		out["emissive"] = integers[2]
	if out.size() == 4:
		_engine = out
		_tries = 0
		return
	_tries += 1
	if _tries >= MAX_TRIES:
		push_error("AirVolume: engine textures not found, the air stays off")
	else:
		_rebuild.call_deferred()


## Makes the engine throw away and recreate fog and atlas, so that the trap can see them.
func _rebuild() -> void:
	_rebuilding = true
	_environment.volumetric_fog_enabled = false
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var bits16: bool = ProjectSettings.get_setting(
		"rendering/lights_and_shadows/directional_shadow/16_bits"
	)
	RenderingServer.directional_shadow_atlas_set_size(_atlas_size / 2, bits16)
	RenderingServer.directional_shadow_atlas_set_size(_atlas_size, bits16)
	_environment.volumetric_fog_enabled = true
	_rebuilding = false


func _prepare() -> void:
	_atlas_size = ProjectSettings.get_setting(
		"rendering/lights_and_shadows/directional_shadow/size"
	)
	var bits := RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	_own["copy_16"] = _rd.texture_is_format_supported_for_usage(
		RenderingDevice.DATA_FORMAT_R16_UNORM, bits
	)
	var form := RDTextureFormat.new()
	form.format = (
		RenderingDevice.DATA_FORMAT_R16_UNORM
		if _own.copy_16
		else RenderingDevice.DATA_FORMAT_R32_SFLOAT
	)
	form.width = shadow_size
	form.height = shadow_size
	form.usage_bits = bits | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
	_own["copy"] = _rd.texture_create(form, RDTextureView.new())
	_own["point"] = _rd.sampler_create(RDSamplerState.new())
	var linear := RDSamplerState.new()
	linear.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	linear.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	_own["linear"] = _rd.sampler_create(linear)
	_own["frame"] = _rd.storage_buffer_create(FRAME_BYTES)
	_own["frame_edges"] = _rd.storage_buffer_create(FRAME_BYTES)
	if inputs.update.is_valid():
		inputs.update.call(_rd)
	_build_shaders()


func _resize(dims: Vector3i) -> void:
	if dims == _dims:
		return
	for key: String in ["raw", "vis0", "vis1"]:
		if _own.has(key):
			_rd.free_rid(_own[key])
	_dims = dims
	_history_ready = false
	var form := RDTextureFormat.new()
	form.texture_type = RenderingDevice.TEXTURE_TYPE_3D
	form.width = dims.x
	form.height = dims.y
	form.depth = dims.z
	form.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		| RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
	)
	form.format = RenderingDevice.DATA_FORMAT_R16_SFLOAT
	_own["raw"] = _rd.texture_create(form, RDTextureView.new())
	form.format = RenderingDevice.DATA_FORMAT_R16G16_SFLOAT
	_own["vis0"] = _rd.texture_create(form, RDTextureView.new())
	_own["vis1"] = _rd.texture_create(form, RDTextureView.new())


func _build_shaders() -> void:
	var here := (get_script() as Script).resource_path.get_base_dir() + "/"
	var read := func(file: String) -> String:
		return FileAccess.get_file_as_string(here + file + ".glslinc")
	var head := "#version 450\nlayout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;\n"
	var common: String = head + read.call("air_math") + read.call("air_frame")
	var shadow: String = common + read.call("air_shadow")
	var content := "float air_cell = 1.0;\n" + inputs.heavy + inputs.sun + inputs.local
	var light: String = content + read.call("air_light")
	var format := "r16" if _own.copy_16 else "r32f"
	var codes := {
		"visibility": shadow + read.call("pass_visibility"),
		"resolve": common + light + read.call("pass_resolve"),
		"edges": shadow + light + read.call("pass_edges"),
		"copy": "#version 450\n#define COPY_FORMAT %s\n" % format + read.call("pass_shadow_copy"),
	}
	for key: String in codes:
		var source := RDShaderSource.new()
		source.source_compute = codes[key]
		var spirv := _rd.shader_compile_spirv_from_source(source)
		if spirv.compile_error_compute != "":
			push_error("AirVolume %s: %s" % [key, spirv.compile_error_compute])
			continue
		_shaders[key] = _rd.shader_create_from_spirv(spirv)
		_pipes[key] = _rd.compute_pipeline_create(_shaders[key])


func _copy_shadow() -> void:
	var view: Dictionary = _cams[0]
	_shadow_of = Cascades.build(sun, view.transform, view.lens, _atlas_size)
	var sets := [
		_uniform(0, [_own.point, _engine.atlas], true),
		_uniform(1, [_own.copy]),
	]
	_dispatch("copy", sets, Vector3i(ceili(shadow_size / 8.0), ceili(shadow_size / 8.0), 1), false)


## Cells of the previous camera into the fog history (the engine reads it back into the current
## one), then the cells the current camera uncovers.
func _compute(current: Dictionary, delta: float) -> void:
	if inputs.update.is_valid():
		inputs.update.call(_rd)
	var written: Dictionary = _cams[0]
	var before: Dictionary = _cams[1] if _cams.size() > 1 else _cams[0]
	var alpha := 1.0 - exp(-delta / maxf(settle_seconds, 1e-3))
	_write_frame(_own.frame, written, before, alpha)
	_write_frame(_own.frame_edges, current, written, alpha)
	var groups := Vector3i(ceili(_dims.x / 8.0), ceili(_dims.y / 8.0), _dims.z)
	var old: RID = _own["vis%d" % _turn]
	var new: RID = _own["vis%d" % (1 - _turn)]
	var copy := _uniform(1, [_own.point, _own.copy], true)
	var frame := _buffer_uniform(_own.frame)
	_dispatch("visibility", [frame, copy, _uniform(2, [_own.raw])], groups, false)
	_dispatch(
		"resolve",
		[
			frame,
			_uniform(2, [_own.raw]),
			_uniform(3, [_own.linear, old], true),
			_uniform(4, [new]),
			_uniform(5, [_engine.history]),
		],
		groups,
		true
	)
	_dispatch(
		"edges",
		[
			_buffer_uniform(_own.frame_edges),
			copy,
			_uniform(5, [_engine.density]),
			_uniform(6, [_engine.emissive]),
		],
		groups,
		true
	)
	_turn = 1 - _turn
	_frame += 1
	_history_ready = true


func _write_frame(buffer: RID, cam: Dictionary, history: Dictionary, alpha: float) -> void:
	var f := PackedFloat32Array()
	var transform: Transform3D = cam.transform
	var back: Transform3D = history.transform
	_append_matrix(f, Projection(transform))
	_append_matrix(f, Projection(back.affine_inverse() * transform))
	for map: Projection in _shadow_of.maps:
		_append_matrix(f, map)
	var toward := sun.global_basis.z.normalized()
	var colour := sun.light_color.srgb_to_linear()
	var power := sun.light_energy * PI * sun_gain
	var reach := minf(sun.directional_shadow_max_distance, (cam.lens as Vector4).w)
	for v: Vector4 in [
		_shadow_of.splits,
		_shadow_of.ranges,
		_frustum(cam.lens),
		_frustum(history.lens),
		Vector4(toward.x, toward.y, toward.z, shadow_bias),
		Vector4(colour.r * power, colour.g * power, colour.b * power, reach),
		Vector4(sky_radiance.x, sky_radiance.y, sky_radiance.z, 0.0),
		Vector4(lobes.x, lobes.y, lobes.z, octaves),
		Vector4(octave_abc.x, octave_abc.y, octave_abc.z, self_steps),
		Vector4(length_m, spread, alpha, _frame),
		Vector4(samples, samples_new, 1.0 if _history_ready else 0.0, self_reach),
	]:
		f.append_array([v.x, v.y, v.z, v.w])
	var lows := PackedFloat32Array()
	var highs := PackedFloat32Array()
	for i in 4:
		if i < sky_blockers.size():
			var box: AABB = sky_blockers[i][0]
			var lo := box.position
			var hi := box.end
			lows.append_array([lo.x, lo.y, lo.z, sky_blockers[i][1]])
			highs.append_array([hi.x, hi.y, hi.z, 1.0])
		else:
			lows.append_array([0.0, 0.0, 0.0, 0.0])
			highs.append_array([0.0, 0.0, 0.0, 0.0])
	f.append_array(lows)
	f.append_array(highs)
	var bytes := f.to_byte_array()
	_rd.buffer_update(buffer, 0, bytes.size(), bytes)


## Half size of the engine's fog pyramid at depth 0 and at full length.
func _frustum(lens: Vector4) -> Vector4:
	var tans := Vector2(lens.x, lens.y)
	var near := tans * lens.z
	var far := tans * length_m
	return Vector4(near.x, near.y, far.x, far.y)


func _dispatch(key: String, sets: Array, groups: Vector3i, with_inputs: bool) -> void:
	if not _pipes.has(key):
		return
	var shader: RID = _shaders[key]
	var set0: Array[RDUniform] = []
	set0.assign(sets)
	var first := UniformSetCacheRD.get_cache(shader, 0, set0)
	var second := RID()
	if with_inputs and not inputs.uniforms.is_empty():
		second = UniformSetCacheRD.get_cache(shader, 1, inputs.uniforms)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipes[key])
	_rd.compute_list_bind_uniform_set(list, first, 0)
	if second.is_valid():
		_rd.compute_list_bind_uniform_set(list, second, 1)
	_rd.compute_list_dispatch(list, groups.x, groups.y, groups.z)
	_rd.compute_list_end()


func _uniform(binding: int, ids: Array, sampled := false) -> RDUniform:
	var u := RDUniform.new()
	u.uniform_type = (
		RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
		if sampled
		else RenderingDevice.UNIFORM_TYPE_IMAGE
	)
	u.binding = binding
	for id: RID in ids:
		u.add_id(id)
	return u


func _buffer_uniform(buffer: RID) -> RDUniform:
	var u := RDUniform.new()
	u.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
	u.binding = 0
	u.add_id(buffer)
	return u


func _append_matrix(f: PackedFloat32Array, m: Projection) -> void:
	for i in 4:
		f.append_array([m[i].x, m[i].y, m[i].z, m[i].w])


func _notification(what: int) -> void:
	if what != NOTIFICATION_PREDELETE or _rd == null:
		return
	for key: String in _pipes:
		_rd.free_rid(_shaders[key])
	for key: String in _own:
		if _own[key] is RID:
			_rd.free_rid(_own[key])
