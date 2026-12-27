## All the air of a land in one effect: base mist and haze with shafts of sun, the fog that flows
## (HeavyAir), clouds that darken air and ground, blue distances.
## Small resolution finds how much of the light arrives; full resolution multiplies it by closed
## formulas, so edges stay sharp. The formulas are worked out once a frame, in a small table.
##
##     var air := LivingAirEffect.new()
##     air.quality = LivingAirEffect.Quality.LIGHT   # before attach
##     air.heavy = heavy_air                         # HeavyAir already set up, or null
##     air.attach(world_environment.compositor, sun)
##     air.settings.take({...}); air.settings.time += delta   # whenever it changes
##     air.detach(world_environment.compositor)      # off, and everything freed
class_name LivingAirEffect
extends CompositorEffect

## How fine the small maps are, see LEVELS. FULL: a history finer than its rays. LIGHT: fewer rays
## and steps.
enum Quality { FULL, MEDIUM, LIGHT }

const Atlas := preload("shadow_atlas.gd")
const Kit := preload("gpu_kit.gd")
const Clouds := preload("cloud_map.gd")
const Settings := preload("living_air_settings.gd")
## Size of the data block of air_data.glslinc, in floats.
const FLOATS := 16 * 6 + 4 * 30
const HALVES := RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT
const BYTE := RenderingDevice.DATA_FORMAT_R8_UNORM
## [lines of rays on the screen, lines of the history, steps in the base air, most steps in the fog,
## shortest one (m)]. Lines and not pixels: the air is as fine to the eye on every screen, and on a
## larger one it does not cost more. 360 lines are a ray for 4x4 pixels in QHD, for 3x3 in full HD.
const LEVELS: Array[Array] = [
	[480, 720, 16, 8, 1.5], [360, 360, 16, 8, 2.0], [300, 300, 12, 6, 3.0]
]
## Between two frames, more than this is a cut: the history is dropped.
const JUMP_M := 6.0
const JUMP_COS := 0.8
const NEW_WEIGHT := 0.1
## Sides of the table of the closed forms (air_table.glslinc) and of the map of the gaps of a wood.
const TABLE := 256
const GAPS := 1024
const TRIES := 4

var settings: Settings = Settings.new()
var quality := Quality.FULL
## HeavyAir (heavy_air.gd), or null for no fog that flows. May change while it runs.
var heavy: RefCounted
## Weight of the new frame in the history; 1 turns the history off.
var new_weight := NEW_WEIGHT

var _sun: DirectionalLight3D
var _head: CompositorEffect
var _kit: Kit
var _atlas: Atlas
var _clouds: Clouds
var _shaders: Dictionary[String, RID] = {}
var _pipes: Dictionary[String, RID] = {}
var _buffer: RID
var _sharp: RID
var _wrap: RID
var _soft: RID
var _noise: RID
var _blue: RID
var _blocks: RID
var _empty: RID
var _empty_solid: RID
var _table: RID
var _gaps: RID
## Which maps of the fog `_blocks` was made from.
var _blocks_of := -1
var _raw: Array[RID] = []
var _past: Array[RID] = []
var _size := Vector2i.ZERO
var _frame := 0
var _prev := Transform3D()
var _prev_tan := Vector2.ONE
var _usable := false
var _tries := 0
## Pixels on a side for a ray and for a texel of the history; 0 = not compiled yet.
var _scale := 0
var _history := 0
var _broken := false


func _init() -> void:
	effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_POST_TRANSPARENT
	access_resolved_color = true
	access_resolved_depth = true


## Turns the air on: adds this effect and a small head that must run before the opaques.
func attach(compositor: Compositor, sun: DirectionalLight3D) -> void:
	_sun = sun
	_head = Head.new()
	(_head as Head).body = weakref(self)
	compositor.compositor_effects = compositor.compositor_effects + [_head, self]


## Turns it off, leaves the other effects alone and frees everything on the card.
func detach(compositor: Compositor) -> void:
	var mine: Array[CompositorEffect] = [_head, self]
	compositor.compositor_effects = compositor.compositor_effects.filter(
		func(one: CompositorEffect) -> bool: return one not in mine
	)
	RenderingServer.call_on_render_thread(_release)


## Pauses or resumes without freeing (rooms with an environment of their own).
func show(on: bool) -> void:
	enabled = on
	_head.enabled = on
	_usable = false


## Forgets the history. Big jumps of the camera are found alone; call it for a cut nearby.
func cut() -> void:
	_usable = false


## Bytes on the card for a screen, without HeavyAir.
func bytes_for(screen: Vector2i) -> int:
	var rays := _small(screen, _pixels_for(screen, LEVELS[quality][0]))
	var past := _small(screen, _pixels_for(screen, LEVELS[quality][1]))
	var targets := (rays.x * rays.y * 3 + past.x * past.y * 4) * 8
	var maps := TABLE * TABLE * 8 + GAPS * GAPS
	return targets + maps + Clouds.bytes() + 32 ** 3 + 64 ** 2 + 40 * 64 * 8 + FLOATS * 4


## The map of the clouds for other shaders: {map: RID, window, shift, height, penumbra}. The way
## to read it is `cloud_through` in air_seen.glslinc.
func cloud_state() -> Dictionary:
	if _clouds == null:
		return {}
	return {
		"map": _clouds.map,
		"window": _clouds.window,
		"shift": _clouds.shift,
		"height": settings.cloud_height,
		"penumbra": settings.cloud_penumbra,
	}


## Render thread, before the opaques: starts the search of the shadow atlas when it is unknown.
func prepare() -> void:
	if _kit == null:
		_setup()
	if _broken:
		return
	if _has_atlas():
		return
	_atlas.atlas = RID()
	if not _sun_casts():
		_tries = 0
	elif _tries < TRIES:
		# Searching makes the engine build its atlas again: only a few times.
		_tries += 1
		_atlas.open()


func _render_callback(_type: int, data: RenderData) -> void:
	if _kit == null or _broken or not is_instance_valid(_sun):
		return
	_atlas.close()
	if _has_atlas():
		_tries = 0
	var buffers := data.get_render_scene_buffers() as RenderSceneBuffersRD
	var scene := data.get_render_scene_data()
	var screen := buffers.get_internal_size()
	if screen.x == 0 or screen.y == 0:
		return
	if screen != _size:
		_make_targets(screen)
	if _broken:
		return
	var eye := scene.get_cam_transform()
	var lens := scene.get_cam_projection()
	var tan_half := Vector2(1.0 / lens.x.x, 1.0 / absf(lens.y.y))
	var turned := eye.basis.z.normalized().dot(_prev.basis.z.normalized())
	if eye.origin.distance_to(_prev.origin) > JUMP_M or turned < JUMP_COS:
		_usable = false
	var to_sun := _sun.global_basis.z.normalized()
	if settings.clouds_on:
		_clouds.follow(settings, to_sun, eye.origin)
	# View distance = lens.w.z / (depth + lens.z.z): the matrix is already for reversed Z.
	_write_data(eye, tan_half, Vector2(lens.w.z, lens.z.z), screen)
	_draw(buffers.get_depth_layer(0), buffers.get_color_layer(0), screen)
	_prev = eye
	_prev_tan = tan_half
	_usable = true
	_frame += 1


func _draw(depth: RID, color: RID, screen: Vector2i) -> void:
	if Kit.mark_time:
		_kit.rd.capture_timestamp("aria begins")
	var given := Kit.single(RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, 0, _buffer)
	var shadows := _atlas.atlas if _has_atlas() else _empty
	var fog := _fog_maps()
	if _fog_is_on() and _blocks_of != int(heavy.get("version")):
		_blocks_of = heavy.get("version")
		_make_blocks(given, fog)
	_run("table", [given, Kit.image(1, _table)], Vector2i(TABLE, TABLE))
	var air: Array[RDUniform] = [
		given,
		Kit.sampled(1, _sharp, depth),
		Kit.sampled(2, _sharp, shadows),
		Kit.sampled(3, _wrap, _noise),
		Kit.sampled(4, _sharp, _blue),
		Kit.sampled(7, _soft, _clouds.map),
		Kit.sampled(14, _sharp, _blocks),
		Kit.sampled(15, _wrap, _gaps),
		Kit.sampled(16, _soft, _table),
	]
	for i in fog.size():
		air.append(Kit.sampled(8 + i, _wrap, fog[i]))
	var small := _small(screen, _scale)
	var now := (_frame & 1) * 2
	var before := 2 - now
	air.append(Kit.image(5, _raw[0]))
	air.append(Kit.image(6, _raw[1]))
	air.append(Kit.image(17, _raw[2]))
	_run(_scaled("march" if _fog_is_on() else "march_clear"), air, small)
	var resolve: Array[RDUniform] = [
		given,
		Kit.sampled(1, _soft, _raw[0]),
		Kit.sampled(2, _soft, _raw[1]),
		Kit.sampled(3, _soft, _past[before]),
		Kit.sampled(4, _soft, _past[before + 1]),
		Kit.image(5, _past[now]),
		Kit.image(6, _past[now + 1]),
		Kit.sampled(7, _sharp, _raw[2] if _scale == _history else depth),
		Kit.sampled(8, _soft, _clouds.map),
	]
	_run(_scaled("resolve"), resolve, _small(screen, _history))
	var compose: Array[RDUniform] = [
		given,
		Kit.sampled(1, _sharp, depth),
		Kit.sampled(2, _sharp, shadows),
		Kit.sampled(3, _soft, _past[now]),
		Kit.sampled(4, _soft, _past[now + 1]),
		Kit.image(5, color),
		Kit.sampled(16, _soft, _table),
	]
	_run(_scaled("compose"), compose, _small(screen, 2))


func _make_blocks(given: RDUniform, fog: Array[RID]) -> void:
	var maps: Array[RDUniform] = [given]
	for i in 4:
		maps.append(Kit.sampled(1 + i, _sharp, fog[i]))
	maps.append(Kit.image(5, _blocks))
	_run("blocks", maps, Vector2i(32, 64))
	_run("roof", maps, Vector2i(8, 8))


## Name of a pass for the blocks in use.
func _scaled(name: String) -> String:
	return "%s %d %d" % [name, _scale, _history]


func _run(
	name: String, uniforms: Array[RDUniform], size: Vector2i, second: Array[RDUniform] = []
) -> void:
	_kit.run(_shaders[name], _pipes[name], uniforms, size, PackedByteArray(), second)
	if Kit.mark_time:
		_kit.rd.capture_timestamp("aria " + name)


## near, far, near ground, far ground, wake, noise of HeavyAir, or empty ones.
func _fog_maps() -> Array[RID]:
	if not _fog_is_on():
		return [_empty, _empty, _empty, _empty, _empty, _empty_solid]
	return [
		heavy.get("near_map"),
		heavy.get("far_map"),
		heavy.get("near_ground"),
		heavy.get("far_ground"),
		heavy.call("wake_map"),
		heavy.get("noise_map"),
	]


func _fog_is_on() -> bool:
	return heavy != null and settings.fog_on and (heavy.get("near_map") as RID).is_valid()


func _sun_casts() -> bool:
	return is_instance_valid(_sun) and _sun.is_visible_in_tree() and _sun.shadow_enabled


func _has_atlas() -> bool:
	return _atlas.atlas.is_valid() and _kit.rd.texture_is_valid(_atlas.atlas) and _sun_casts()


## Side in pixels of a block, to have about `lines` of them from top to bottom.
static func _pixels_for(screen: Vector2i, lines: int) -> int:
	return clampi(roundi(screen.y / float(lines)), 2, 6)


func _small(screen: Vector2i, by: int) -> Vector2i:
	return (screen + Vector2i(by - 1, by - 1)) / by


func _setup() -> void:
	var here := (get_script() as Script).resource_path.get_base_dir()
	_kit = Kit.new(RenderingServer.get_rendering_device(), here)
	_atlas = Atlas.new(_kit.rd)
	_clouds = Clouds.new(_kit)
	var data := _kit.text("air_data.glslinc")
	var table := _kit.text("air_table.glslinc")
	var closed := _kit.text("air_math.glslinc") + _kit.text("air_ramp.glslinc")
	var blocks := data + _kit.text("pass_blocks.glslinc")
	_add_pass("blocks", blocks, "")
	_add_pass("roof", blocks, "#define ROOF\n")
	_add_pass(
		"table", data + closed + table + _kit.text("pass_table.glslinc"), "#define MAKES_TABLE\n"
	)
	_add_pass("gaps", _kit.text("pass_gaps.glslinc"), "")
	var zero := PackedByteArray()
	zero.resize(FLOATS * 4)
	_buffer = _kit.keep(_kit.rd.storage_buffer_create(FLOATS * 4, zero))
	_sharp = _kit.sampler(false, false)
	_wrap = _kit.sampler(true, true)
	_soft = _kit.sampler(true, false)
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	var cells := PackedByteArray()
	cells.resize(32 ** 3)
	for i in cells.size():
		cells[i] = rng.randi() & 255
	_noise = _kit.texture(BYTE, Vector3i(32, 32, 32), cells)
	var path := here.path_join("blue_noise.png").simplify_path()
	var blue := Image.new()
	blue.load_png_from_buffer(FileAccess.get_file_as_bytes(path))
	blue.convert(Image.FORMAT_R8)
	_blue = _kit.texture(BYTE, Vector3i(64, 64, 1), blue.get_data())
	_blocks = _kit.texture(RenderingDevice.DATA_FORMAT_R32G32_SFLOAT, Vector3i(40, 64, 1))
	_table = _kit.texture(HALVES, Vector3i(TABLE, TABLE, 1))
	_gaps = _kit.texture(BYTE, Vector3i(GAPS, GAPS, 1))
	if not _broken:
		_run("gaps", [Kit.image(1, _gaps)], Vector2i(GAPS, GAPS))
	_empty = _kit.texture(HALVES, Vector3i.ONE)
	_empty_solid = _kit.texture(BYTE, Vector3i(2, 2, 2), PackedByteArray([0, 0, 0, 0, 0, 0, 0, 0]))


## The passes that know how many pixels a block has: more of them when another size of the screen
## asks for it; the old ones stay ready for when it comes back.
func _compile_scaled() -> void:
	var end := _scaled("")
	if _shaders.has("march" + end):
		return
	var data := _kit.text("air_data.glslinc")
	var light := _kit.text("air_math.glslinc") + _kit.text("air_light.glslinc")
	var table := _kit.text("air_table.glslinc")
	var medium := (
		data
		+ _kit.text("air_bind.glslinc")
		+ light
		+ table
		+ _kit.text("air_seen.glslinc")
		+ _kit.text("heavy_bind.glslinc")
		+ _kit.text("heavy_air.glslinc")
		+ _kit.text("air_medium.glslinc")
	)
	var scale_text := "#define SCALE %d\n#define HISTORY %d\n"
	scale_text = scale_text % [_scale, _history]
	var march := medium + _kit.text("pass_march.glslinc")
	_add_pass("march" + end, march, scale_text)
	_add_pass("march_clear" + end, march, scale_text + "#define NO_FOG\n")
	var resolve := _kit.text("pass_resolve.glslinc")
	# The bindings come first: `cloud_through` and `scene_lit` read them.
	resolve = resolve.replace("//INCLUDE", _kit.text("air_seen.glslinc"))
	_add_pass("resolve" + end, data + resolve, scale_text + "#define NO_SHADOW\n")
	var compose := _kit.text("pass_compose.glslinc")
	compose = compose.replace("//INCLUDE", light + table + _kit.text("air_seen.glslinc"))
	_add_pass("compose" + end, data + compose, scale_text + "#define NO_CLOUDS\n")


func _add_pass(name: String, body: String, defines: String) -> void:
	var shader := _kit.shader(body, defines)
	if not shader.is_valid():
		push_error("LivingAirEffect: pass %s does not compile, the air is off" % name)
		_broken = true
		return
	_shaders[name] = shader
	_pipes[name] = _kit.rd.compute_pipeline_create(shader)


func _make_targets(screen: Vector2i) -> void:
	for rid: RID in _raw + _past:
		_kit.drop(rid)
	_raw.clear()
	_past.clear()
	_size = screen
	_usable = false
	var scale := _pixels_for(screen, LEVELS[quality][0])
	var history := _pixels_for(screen, LEVELS[quality][1])
	if scale != _scale or history != _history:
		_scale = scale
		_history = history
		_compile_scaled()
	for i in 7:
		var small := _small(screen, _scale if i < 3 else _history)
		var form := RenderingDevice.DATA_FORMAT_R32G32_SFLOAT if i == 2 else HALVES
		var made := _kit.texture(form, Vector3i(small.x, small.y, 1))
		(_raw if i < 3 else _past).append(made)


func _write_data(eye: Transform3D, tan_half: Vector2, planes: Vector2, screen: Vector2i) -> void:
	var s := settings
	var f := PackedFloat32Array()
	_matrix(f, Projection(eye))
	_matrix(f, Projection(_prev.affine_inverse()))
	var near := planes.x / (1.0 + planes.y)
	var shadow := Atlas.cascades(_sun, eye, tan_half, near, planes.x / planes.y)
	for map: Projection in shadow.maps:
		_matrix(f, map)
	var to_sun := _sun.global_basis.z.normalized()
	var small := _small(screen, _scale)
	var level: Array = LEVELS[quality]
	var shone := s.sun_irradiance
	if shone == Vector3.ZERO and _sun.is_visible_in_tree():
		var c := _sun.light_color.srgb_to_linear() * _sun.light_energy
		# In Godot a sun of energy 1 is an irradiance of PI.
		shone = Vector3(c.r, c.g, c.b) * PI
	shone *= s.sun_gain
	var fog := _fog_is_on()
	var windows: Dictionary = heavy.call("windows") if fog else {}
	var history := 1.0 if _usable and new_weight < 1.0 else 0.0
	var clouded := 1.0 if s.clouds_on else 0.0
	var blown := s.wind * s.time
	var fog_grow := s.fog_near.y - s.fog_near.x
	var closes := s.canopy_closes.y > 0.0
	var rows: Array[Vector4] = [
		shadow.splits if _has_atlas() else Vector4.ZERO,
		Vector4(tan_half.x, tan_half.y, planes.x, planes.y),
		Vector4(_prev_tan.x, _prev_tan.y, _frame, history),
		Vector4(to_sun.x, to_sun.y, to_sun.z, maxf(to_sun.y, 0.0)),
		Vector4(s.low_sigma, 1.0 / s.low_height, s.low_ramp.x, s.low_ramp.y),
		Vector4(s.high_sigma, 1.0 / s.high_height, s.high_ramp.x, s.high_ramp.y),
		_row(s.low_extinction, s.base_y),
		_row(s.high_extinction, s.sky_distance),
		_row(s.low_albedo, s.noise_strength),
		_row(s.high_albedo, s.noise_period),
		Vector4(blown.x, 0.0, blown.y, s.sun_fade),
		_row(shone, level[2]),
		_row(s.lit_ambient, level[3]),
		_row(s.shade_ambient, level[4]),
		_row(s.lobes, new_weight),
		_row(shone * s.fog_sun_gain, s.fog_reach),
		_row(s.fog_sky, s.fog_sky_floor),
		Vector4(s.fog_gain, s.fog_deep_share, s.fog_deep_reach, s.fog_sky_dims),
		_row(s.fog_lobes, 1.0 if fog else 0.0),
		_row(s.dust_tint, s.cloud_on_ground),
		Vector4(s.cloud_height, clouded, s.cloud_penumbra, s.cloud_window / Clouds.SIZE),
		_clouds.window,
		Vector4(_clouds.shift.x, _clouds.shift.y, s.fog_near.x, 1.0 / maxf(fog_grow, 0.01)),
		windows.get("near", Vector4(0, 0, 1, 0)),
		windows.get("far", Vector4(0, 0, 1, 0)),
		windows.get("wake", Vector4(0, 0, 1, 0)),
		Vector4(s.wind.x, s.wind.y, s.time, 0.0),
		Vector4(screen.x, screen.y, small.x, small.y),
		Vector4(
			s.base_y + s.canopy_height if s.canopy_height > 0.0 else -1e6,
			2.5 / maxf(s.canopy_height, 1.0),
			s.canopy_open,
			1.0 / maxf(s.canopy_gap, 0.5)
		),
		Vector4(
			s.canopy_closes.x if closes else 1e6,
			maxf(s.canopy_closes.y, s.canopy_closes.x + 1.0) if closes else 2e6,
			1.0 / s.light_most if s.light_most > 0.0 else 0.0,
			s.canopy_above if s.canopy_height > 0.0 else 1.0
		),
	]
	for row in rows:
		f.append_array([row.x, row.y, row.z, row.w])
	var bytes := f.to_byte_array()
	_kit.rd.buffer_update(_buffer, 0, bytes.size(), bytes)


func _release() -> void:
	if _kit == null:
		return
	_kit.release()
	_kit = null
	_clouds = null
	_atlas = null
	_shaders.clear()
	_pipes.clear()
	_raw.clear()
	_past.clear()
	_size = Vector2i.ZERO
	_usable = false
	_tries = 0
	_blocks_of = -1
	_scale = 0
	_history = 0
	_broken = false


func _notification(what: int) -> void:
	# Dropped without `detach`: the card gets its memory back anyway.
	if what == NOTIFICATION_PREDELETE and _kit != null:
		_kit.release()


static func _row(v: Vector3, w: float) -> Vector4:
	return Vector4(v.x, v.y, v.z, w)


static func _matrix(f: PackedFloat32Array, m: Projection) -> void:
	for i in 4:
		f.append_array([m[i].x, m[i].y, m[i].z, m[i].w])


## The part that must run before the opaques.
class Head:
	extends CompositorEffect
	## Weak, to avoid a reference loop.
	var body: WeakRef

	func _init() -> void:
		effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_PRE_OPAQUE

	func _render_callback(_type: int, _data: RenderData) -> void:
		var effect: Object = body.get_ref()
		if effect != null:
			effect.call("prepare")
