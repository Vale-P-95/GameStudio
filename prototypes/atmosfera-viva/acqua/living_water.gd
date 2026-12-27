# PROTOTYPE - NOT FOR PRODUCTION
extends Node3D
## LivingWater: a GPU height field wave simulation for one water level, in a square window that
## follows `focus`. Bodies, floaters and raindrops interact with it; materials sample the result.
## The water surface is at this node's global Y.

const SHADER_DIR := "res://acqua/shaders/"
const MAX_PROBES := 32
const MAX_STEPS_PER_FRAME := 4
const DRY := -1.0

## Texels per side of the simulation window.
@export var resolution: int = 512
## Metres covered by one texel.
@export var texel_size: float = 0.07
## Fixed simulation rate.
@export var steps_per_second: int = 60
## Wave speed in deep water (m/s). Kept under the stability limit of the grid.
@export var wave_speed: float = 1.9
@export var damping: float = 0.3
@export var wind := Vector2(0.12, 0.05)
@export var wind_chop: float = 0.4
@export var foam_lifetime: float = 2.0
@export var foam_birth: float = 0.28
## Raindrops per second over the window, 0 is dry weather.
@export var rain_rate: float = 0.0
## World rectangle (xz) covered by the baked bed map.
@export var bed_rect := Rect2(-16.0, -16.0, 32.0, 32.0)
@export var bed_resolution: int = 384
## Node the window follows; without it the window stays on this node.
@export var focus: Node3D

## GPU time of the last measured frame of the whole feature, in milliseconds.
var gpu_ms: float = 0.0
## Dispatches issued in the last frame.
var dispatch_count: int = 0

var _bodies: Array[Body] = []
var _floaters: Array[Node3D] = []
var _probe_results := PackedFloat32Array()
var _splashes: Array[Dictionary] = []
var _materials: Array[ShaderMaterial] = []
var _accumulator := 0.0
var _time := 0.0
var _origin := Vector2i.ZERO
var _rng := RandomNumberGenerator.new()
var _rain_debt := 0.0
var _probe_pending := false

var _rd: RenderingDevice
var _pipelines := {}
var _shaders := {}
var _wave: Array[RID] = []
var _flow: Array[RID] = []
var _surface: RID
var _detail: RID
var _bed: RID
var _sampler: RID
var _probe_in: RID
var _probe_out: RID
var _sim_sets: Array[RID] = []
var _stamp_sets: Array[RID] = []
var _derive_sets: Array[RID] = []
var _probe_set: RID
var _current := 0
var _ready_to_run := false
var _surface_texture := Texture2DRD.new()
var _detail_texture := Texture2DRD.new()
var _bed_texture := Texture2DRD.new()


class Body:
	var node: Node3D
	var radius: float
	var half_length: float
	var displacement: float
	var foam: float
	var last_a: Vector2
	var last_b: Vector2
	var active := false


func _ready() -> void:
	_rng.seed = 7
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:
		push_error("LivingWater needs a RenderingDevice (Forward+ or Mobile).")
		set_process(false)
		return
	_origin = _window_origin()


## Creates the GPU resources. `depths` holds bed_resolution squared values in metres, row by
## row along +z; pass the result of bake_bed_from_physics() or your own heightmap.
func setup(depths: PackedFloat32Array) -> void:
	assert(depths.size() == bed_resolution * bed_resolution)
	RenderingServer.call_on_render_thread(_create_resources.bind(depths.to_byte_array()))
	_apply_materials()


## Casts one ray down per bed texel: ground, rocks and posts with colliders become the bed
## map, and whatever breaks the surface becomes a wall the waves bounce off.
func bake_bed_from_physics(collision_mask: int = 1) -> PackedFloat32Array:
	var space := get_world_3d().direct_space_state
	var depths := PackedFloat32Array()
	depths.resize(bed_resolution * bed_resolution)
	var cell := bed_rect.size / float(bed_resolution)
	var level := global_position.y
	var query := PhysicsRayQueryParameters3D.new()
	query.collision_mask = collision_mask
	for z in bed_resolution:
		for x in bed_resolution:
			var at := bed_rect.position + Vector2(x + 0.5, z + 0.5) * cell
			query.from = Vector3(at.x, level + 30.0, at.y)
			query.to = Vector3(at.x, level - 30.0, at.y)
			var hit := space.intersect_ray(query)
			var depth := 10.0
			if not hit.is_empty():
				depth = level - (hit["position"] as Vector3).y
			depths[z * bed_resolution + x] = depth if depth > 0.0 else DRY
	return depths


## Feeds a material the simulation textures and keeps its window uniforms up to date.
func register_material(material: ShaderMaterial) -> void:
	_materials.append(material)
	_apply_materials()


## Tracks a body. `half_length` along its local Z turns the circle into a hull shaped capsule.
func add_body(
	node: Node3D, radius: float, displacement: float, half_length: float = 0.0, foam: float = 0.25
) -> void:
	var body := Body.new()
	body.node = node
	body.radius = radius
	body.half_length = half_length
	body.displacement = displacement
	body.foam = foam
	_bodies.append(body)


## A floating thing: it rides the simulated height and drifts with waves and wakes.
func add_floater(node: Node3D) -> void:
	if _floaters.size() < MAX_PROBES:
		_floaters.append(node)


## One push on the surface: a jump, a thrown stone, a paddle.
func splash(at: Vector3, radius: float, impulse: float, foam: float = 0.0) -> void:
	_splashes.append(
		{"at": Vector2(at.x, at.z), "radius": radius, "impulse": impulse, "foam": foam}
	)


## Blocking readback of the surface texture, for tests and debugging only.
func debug_read_surface() -> PackedByteArray:
	return _rd.texture_get_data(_surface, 0)


## World xz of the first texel of the window.
func window_position() -> Vector2:
	return Vector2(_origin) * texel_size


func _process(delta: float) -> void:
	if not _ready_to_run:
		return
	var step := 1.0 / float(steps_per_second)
	_accumulator = minf(_accumulator + delta, step * MAX_STEPS_PER_FRAME)
	var steps: Array[Dictionary] = []
	var count := int((_accumulator + step * 0.01) / step)
	var new_origin := _window_origin()
	var shift := Vector2i.ZERO
	if count > 0:
		shift = new_origin - _origin
		_origin = new_origin
	for i in count:
		_accumulator -= step
		_time += step
		steps.append(
			{
				"shift": shift if i == 0 else Vector2i.ZERO,
				"time": _time,
				"stamps": _collect_stamps(step, float(i + 1) / float(count), float(i) / count)
			}
		)
	_move_floaters(delta)
	if steps.is_empty():
		return
	var points := PackedFloat32Array()
	points.resize(MAX_PROBES * 4)
	for i in _floaters.size():
		var pos := _floaters[i].global_position
		var texel := Vector2(pos.x, pos.z) / texel_size - Vector2(_origin)
		points[i * 4] = texel.x
		points[i * 4 + 1] = texel.y
	RenderingServer.call_on_render_thread(_run.bind(steps, _origin, points.to_byte_array()))
	_update_window_uniforms()


func _exit_tree() -> void:
	if _ready_to_run:
		_ready_to_run = false
		_surface_texture.texture_rd_rid = RID()
		_detail_texture.texture_rd_rid = RID()
		_bed_texture.texture_rd_rid = RID()
		RenderingServer.call_on_render_thread(_free_resources)


func _window_origin() -> Vector2i:
	var centre := global_position if focus == null else focus.global_position
	var half := resolution * texel_size * 0.5
	return Vector2i(floori((centre.x - half) / texel_size), floori((centre.z - half) / texel_size))


func _axis_of(body: Body) -> Array[Vector2]:
	var centre := body.node.global_position
	var forward := body.node.global_basis.z
	var along := Vector2(forward.x, forward.z).normalized() * body.half_length
	var at := Vector2(centre.x, centre.z)
	return [at - along, at + along]


# Stamps of one step. Bodies are interpolated between frames so wakes have no gaps.
func _collect_stamps(step: float, to: float, from: float) -> Array[PackedByteArray]:
	var stamps: Array[PackedByteArray] = []
	for body in _bodies:
		var touching := (
			is_instance_valid(body.node)
			and body.node.is_visible_in_tree()
			and absf(body.node.global_position.y - global_position.y) < body.radius + 0.5
		)
		if not touching:
			body.active = false
			continue
		var axis := _axis_of(body)
		if not body.active:
			body.last_a = axis[0]
			body.last_b = axis[1]
			body.active = true
		var share := (to - from) / maxf(1.0 - from, 0.0001)
		var a := body.last_a.lerp(axis[0], share)
		var b := body.last_b.lerp(axis[1], share)
		var velocity := (a - body.last_a) / step
		var foam := body.foam * clampf(velocity.length() - 0.15, 0.0, 2.0) * step * 5.0
		if velocity.length() > 0.02:
			stamps.append(
				_stamp(
					[a, b, body.last_a, body.last_b],
					Vector4(body.radius, body.displacement, foam, 0.0),
					velocity
				)
			)
		body.last_a = a
		body.last_b = b
	for hit in _splashes:
		var at: Vector2 = hit["at"]
		var shape := Vector4(hit["radius"], 0.0, hit["foam"], hit["impulse"])
		stamps.append(_stamp([at, at, at, at], shape, Vector2.ZERO))
	_splashes.clear()
	_rain_debt += rain_rate * step
	var span := resolution * texel_size
	while _rain_debt >= 1.0:
		_rain_debt -= 1.0
		var at := window_position() + Vector2(_rng.randf(), _rng.randf()) * span
		if rain_rate > 0.0 and bed_rect.has_point(at):
			var shape := Vector4(
				_rng.randf_range(0.1, 0.17), 0.0, 0.0, _rng.randf_range(0.02, 0.04)
			)
			stamps.append(_stamp([at, at, at, at], shape, Vector2.ZERO))
	return stamps


func _stamp(points: Array[Vector2], shape: Vector4, velocity: Vector2) -> PackedByteArray:
	var start := window_position()
	var low := points[0]
	var high := points[0]
	for point in points:
		low = low.min(point)
		high = high.max(point)
	var first := Vector2i(((low - start - Vector2.ONE * shape.x) / texel_size).floor())
	var last := Vector2i(((high - start + Vector2.ONE * shape.x) / texel_size).ceil())
	var groups := ((last - first) + Vector2i(8, 8)) / 8
	var data := PackedInt32Array([first.x, first.y, groups.x, groups.y]).to_byte_array()
	var floats := PackedFloat32Array()
	for point in points:
		floats.append(point.x - start.x)
		floats.append(point.y - start.y)
	floats.append_array([shape.x, shape.y, shape.z, shape.w])
	floats.append_array([velocity.x, velocity.y, texel_size, 0.5])
	data.append_array(floats.to_byte_array())
	return data


func _move_floaters(delta: float) -> void:
	if _probe_results.is_empty():
		return
	for i in _floaters.size():
		var base := i * 8
		var height := _probe_results[base]
		var slope := Vector2(_probe_results[base + 1], _probe_results[base + 2])
		var drift := Vector2(_probe_results[base + 5], _probe_results[base + 6])
		var node := _floaters[i]
		var push := (drift * 0.5 - slope * 0.35 + wind * 0.15) * delta
		node.global_position += Vector3(push.x, 0.0, push.y)
		node.global_position.y = global_position.y + height + 0.012
		var up := Vector3(-slope.x, 1.0, -slope.y).normalized()
		var side := up.cross(node.global_basis.z).normalized()
		node.global_basis = Basis(side, up, side.cross(up)).orthonormalized()


func _apply_materials() -> void:
	for material in _materials:
		material.set_shader_parameter("lw_surface", _surface_texture)
		material.set_shader_parameter("lw_detail", _detail_texture)
		material.set_shader_parameter("lw_bed", _bed_texture)
		material.set_shader_parameter(
			"lw_bed_rect",
			Vector4(bed_rect.position.x, bed_rect.position.y, bed_rect.size.x, bed_rect.size.y)
		)
	_update_window_uniforms()


func _update_window_uniforms() -> void:
	var start := window_position()
	for material in _materials:
		material.set_shader_parameter(
			"lw_window", Vector3(start.x, start.y, resolution * texel_size)
		)


# Everything below runs on the render thread.


func _create_resources(bed_bytes: PackedByteArray) -> void:
	for kernel: String in ["sim", "stamp", "derive", "probe"]:
		var text := FileAccess.get_file_as_string(SHADER_DIR + "lw_%s.glsl" % kernel)
		var source := RDShaderSource.new()
		source.source_compute = text.substr(text.find("#version"))
		var spirv := _rd.shader_compile_spirv_from_source(source)
		if not spirv.compile_error_compute.is_empty():
			push_error("lw_%s: %s" % [kernel, spirv.compile_error_compute])
			return
		_shaders[kernel] = _rd.shader_create_from_spirv(spirv)
		_pipelines[kernel] = _rd.compute_pipeline_create(_shaders[kernel])

	var rgba := RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT
	var rg := RenderingDevice.DATA_FORMAT_R16G16_SFLOAT
	for i in 2:
		_wave.append(_texture(rgba, resolution))
		_flow.append(_texture(rg, resolution))
	_surface = _texture(rgba, resolution)
	_detail = _texture(rgba, resolution)
	_bed = _texture(RenderingDevice.DATA_FORMAT_R32_SFLOAT, bed_resolution, bed_bytes)

	var state := RDSamplerState.new()
	state.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	state.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	_sampler = _rd.sampler_create(state)
	var empty := PackedByteArray()
	empty.resize(MAX_PROBES * 16)
	_probe_in = _rd.storage_buffer_create(empty.size(), empty)
	empty.resize(MAX_PROBES * 32)
	_probe_out = _rd.storage_buffer_create(empty.size(), empty)

	var bed_uniform := RDUniform.new()
	bed_uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
	bed_uniform.binding = 4
	bed_uniform.add_id(_sampler)
	bed_uniform.add_id(_bed)
	for i in 2:
		var next := 1 - i
		var sim: Array[RDUniform] = [
			_image(0, _wave[i]),
			_image(1, _flow[i]),
			_image(2, _wave[next]),
			_image(3, _flow[next]),
			bed_uniform
		]
		_sim_sets.append(_rd.uniform_set_create(sim, _shaders["sim"], 0))
		var stamp: Array[RDUniform] = [_image(0, _wave[i]), _image(1, _flow[i])]
		_stamp_sets.append(_rd.uniform_set_create(stamp, _shaders["stamp"], 0))
		var derive: Array[RDUniform] = [
			_image(0, _wave[i]), _image(1, _flow[i]), _image(2, _surface), _image(3, _detail)
		]
		_derive_sets.append(_rd.uniform_set_create(derive, _shaders["derive"], 0))
	var probe: Array[RDUniform] = [
		_image(0, _surface), _image(1, _detail), _buffer(2, _probe_in), _buffer(3, _probe_out)
	]
	_probe_set = _rd.uniform_set_create(probe, _shaders["probe"], 0)

	_surface_texture.texture_rd_rid = _surface
	_detail_texture.texture_rd_rid = _detail
	_bed_texture.texture_rd_rid = _bed
	_ready_to_run = true


func _texture(format: RenderingDevice.DataFormat, side: int, data := PackedByteArray()) -> RID:
	var spec := RDTextureFormat.new()
	spec.format = format
	spec.width = side
	spec.height = side
	spec.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		| RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT
	)
	var layers: Array[PackedByteArray] = []
	if not data.is_empty():
		layers.append(data)
	var rid := _rd.texture_create(spec, RDTextureView.new(), layers)
	if data.is_empty():
		_rd.texture_clear(rid, Color(0, 0, 0, 0), 0, 1, 0, 1)
	return rid


func _image(binding: int, rid: RID) -> RDUniform:
	var uniform := RDUniform.new()
	uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
	uniform.binding = binding
	uniform.add_id(rid)
	return uniform


func _buffer(binding: int, rid: RID) -> RDUniform:
	var uniform := RDUniform.new()
	uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
	uniform.binding = binding
	uniform.add_id(rid)
	return uniform


func _dispatch(
	list: int, kernel: String, uniforms: RID, push: PackedByteArray, groups: Vector2i
) -> void:
	_rd.compute_list_bind_compute_pipeline(list, _pipelines[kernel])
	_rd.compute_list_bind_uniform_set(list, uniforms, 0)
	if not push.is_empty():
		_rd.compute_list_set_push_constant(list, push, push.size())
	_rd.compute_list_dispatch(list, groups.x, groups.y, 1)
	# The last kernel has no push constant: a barrier after it would replay the previous one.
	if not push.is_empty():
		_rd.compute_list_add_barrier(list)
	dispatch_count += 1


func _run(steps: Array[Dictionary], origin: Vector2i, points: PackedByteArray) -> void:
	_read_timestamps()
	dispatch_count = 0
	_rd.buffer_update(_probe_in, 0, points.size(), points)
	_rd.capture_timestamp("lw_begin")
	var list := _rd.compute_list_begin()
	var full := Vector2i.ONE * ((resolution + 7) / 8)
	var start := Vector2(origin) * texel_size
	for step: Dictionary in steps:
		var shift: Vector2i = step["shift"]
		var push := PackedInt32Array([shift.x, shift.y, 0, 0]).to_byte_array()
		var values := PackedFloat32Array(
			[
				1.0 / float(steps_per_second),
				texel_size,
				wave_speed,
				damping,
				start.x,
				start.y,
				wind.x,
				wind.y,
				bed_rect.position.x,
				bed_rect.position.y,
				bed_rect.size.x,
				bed_rect.size.y,
				step["time"],
				wind_chop,
				foam_lifetime,
				foam_birth
			]
		)
		push.append_array(values.to_byte_array())
		_dispatch(list, "sim", _sim_sets[_current], push, full)
		_current = 1 - _current
		for stamp: PackedByteArray in step["stamps"]:
			var head := stamp.slice(0, 16).to_int32_array()
			_dispatch(list, "stamp", _stamp_sets[_current], stamp, Vector2i(head[2], head[3]))
	var info := PackedFloat32Array([texel_size, 0.0, 0.0, 0.0]).to_byte_array()
	_dispatch(list, "derive", _derive_sets[_current], info, full)
	_dispatch(list, "probe", _probe_set, PackedByteArray(), Vector2i.ONE)
	_rd.compute_list_end()
	_rd.capture_timestamp("lw_end")
	if not _probe_pending:
		_probe_pending = true
		_rd.buffer_get_data_async(_probe_out, _on_probes)


func _on_probes(data: PackedByteArray) -> void:
	_probe_pending = false
	_probe_results = data.to_float32_array()


func _read_timestamps() -> void:
	var begin := 0
	for i in _rd.get_captured_timestamps_count():
		var stamp_name := _rd.get_captured_timestamp_name(i)
		if stamp_name == "lw_begin":
			begin = _rd.get_captured_timestamp_gpu_time(i)
		elif stamp_name == "lw_end" and begin > 0:
			gpu_ms = (_rd.get_captured_timestamp_gpu_time(i) - begin) / 1000000.0


func _free_resources() -> void:
	# Uniform sets die with the textures they point to.
	for rid: RID in _wave + _flow:
		_rd.free_rid(rid)
	for rid: RID in [_surface, _detail, _bed, _sampler, _probe_in, _probe_out]:
		_rd.free_rid(rid)
	for kernel: String in _shaders:
		_rd.free_rid(_shaders[kernel])
