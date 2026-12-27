# PROTOTYPE - NOT FOR PRODUCTION
## One simulated weather map over the world (compute shader) that drives the sky, the cloud
## shadows, the rain, the wet ground, the rainbow and the lightning. Add it to a scene with a
## Camera3D, use `living_sky.gdshader` as the sky and call the director methods for story
## scenes. Preload this script: the prototype does not rely on the global class cache.
class_name WeatherField
extends Node3D

## A lightning strike hit this point of the ground.
signal lightning_struck(point: Vector3)

const SIM_PATH := "res://meteo/weather_sim.glsl"
const BAKE_PATH := "res://meteo/weather_cloud_bake.glsl"
## Side of the baked cloud texture (texels).
const CLOUD_RESOLUTION := 1024
const COMPOSITE := preload("res://meteo/weather_composite.gdshader")
const RAIN := preload("res://meteo/rain_streaks.gdshader")
const RESOLUTION := 256
const MAX_STAMPS := 4
## Longest slice of weather time in one dispatch (s).
const MAX_STEP := 2.0
const DROPS := 3000

@export var map_size := 4096.0
@export var cloud_base := 420.0
@export var cloud_depth := 310.0
## Wind over the whole map (m/s).
@export var wind := Vector2(14.0, 0.0)
## 0 desert air, 1 soaked air: how much cloud there is.
@export_range(0.0, 1.0) var humidity := 0.5
## How strong the rising air is: low gives a smooth sky, high gives towers and showers.
@export_range(0.0, 2.0) var instability := 1.0
## Updates of the map per real second.
@export var update_rate := 4.0
## Weather seconds per real second (time-lapse).
@export var time_scale := 1.0
## Set false to advance only through `advance()` (captures, tests).
@export var auto_run := true

var sim_time := 0.0
var toward_sun := Vector3(0.0, 1.0, 0.0)
var dispatch_count := 0
## CPU time spent recording the last batch of dispatches (ms).
var last_record_ms := 0.0
## Cloud cover over the camera, 0 to 1.
var local_cover := 0.0
## The full screen weather pass.
var composite: MeshInstance3D

var _rd: RenderingDevice
var _shader := RID()
var _pipeline := RID()
var _sampler := RID()
var _sky_maps: Array[RID] = []
var _ground_maps: Array[RID] = []
var _sets: Array[RID] = []
var _now := RID()
var _cloud_map := RID()
var _bake_shader := RID()
var _bake_pipeline := RID()
var _bake_sets: Array[RID] = []
var _noise_texture: ImageTexture
var _puffs: ImageTexture3D
var _rain_anywhere := false
var _ground_shown := RID()
var _textures: Array[Texture2DRD] = []
var _current := 0
var _stamps: Array[Dictionary] = []
var _since_step := 0.0
var _travel := Vector2.ZERO
var _sky_image: Image
var _ground_image: Image
var _drops: GPUParticles3D
var _flash := 0.0
var _flash_point := Vector2.ZERO
var _until_strike := 3.0
var _bolt := MeshInstance3D.new()
var _random := RandomNumberGenerator.new()


func _ready() -> void:
	_random.seed = 7
	_publish_noise()
	_publish_puffs()
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:
		push_error("WeatherField needs the Forward+ or Mobile renderer.")
		set_process(false)
		return
	_create_gpu_resources()
	for global_name: StringName in [&"weather_cloud", &"weather_ground"]:
		var texture := Texture2DRD.new()
		_textures.append(texture)
		RenderingServer.global_shader_parameter_set(global_name, texture)
	_textures[0].texture_rd_rid = _cloud_map
	_textures[1].texture_rd_rid = _ground_shown
	composite = _make_composite()
	add_child(composite)
	_drops = _make_drops()
	add_child(_drops)
	_bolt.mesh = ImmediateMesh.new()
	_bolt.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_bolt)
	restart()


func _process(delta: float) -> void:
	if auto_run:
		_since_step += delta
		var interval := 1.0 / maxf(update_rate, 0.1)
		if _since_step >= interval:
			advance(_since_step * time_scale)
			_since_step = 0.0
	_publish(_since_step * time_scale if auto_run else 0.0)
	_follow_camera()
	_storm(delta)


func _exit_tree() -> void:
	for texture in _textures:
		texture.texture_rd_rid = RID()
	if _rd == null:
		return
	# Freeing a texture also frees the uniform sets that use it.
	for rid: RID in _sky_maps + _ground_maps + [_now, _cloud_map, _ground_shown, _sampler]:
		_rd.free_rid(rid)
	_rd.free_rid(_shader)
	_rd.free_rid(_bake_shader)


## Starts over from the climate, with dry ground.
func restart() -> void:
	sim_time = 0.0
	_travel = Vector2.ZERO
	_stamps.clear()
	_current = 0
	_dispatch(0.0, true)
	_show()


## Runs the weather forward by `seconds`, in as many dispatches as needed.
func advance(seconds: float) -> void:
	var steps := maxi(ceili(seconds / MAX_STEP), 1)
	var dt := seconds / steps
	var start := Time.get_ticks_usec()
	for i in steps:
		sim_time += dt
		_travel += wind * dt
		_move_stamps(dt)
		_dispatch(dt, false)
	last_record_ms = (Time.get_ticks_usec() - start) / 1000.0
	_show()


## Director: a storm over a ground point for `seconds` of weather time, drifting with the wind.
func force_storm(centre: Vector2, radius: float, seconds: float, strength := 1.0) -> void:
	_add_stamp(centre, radius, seconds, absf(strength), true)


## Director: clear air around a ground point, holding still over it.
func force_clear(centre: Vector2, radius: float, seconds: float, strength := 1.0) -> void:
	_add_stamp(centre, radius, seconds, -absf(strength), false)


## Director: a clean sky over the whole map.
func clear_sky(seconds: float) -> void:
	force_clear(Vector2.ZERO, map_size * 4.0, seconds)


## Director: back to the free weather.
func release() -> void:
	_stamps.clear()


## Sets the direction toward the sun (from the DirectionalLight3D of the scene).
func set_sun(direction: Vector3) -> void:
	toward_sun = direction.normalized()


func rain_at(point: Vector3) -> float:
	return _read(_sky_image, point).b


func cloud_at(point: Vector3) -> float:
	return _read(_sky_image, point).g


func storm_at(point: Vector3) -> float:
	return _read(_sky_image, point).a


func wetness_at(point: Vector3) -> float:
	return _read(_ground_image, point).r


func puddle_at(point: Vector3) -> float:
	return _read(_ground_image, point).g


## Strikes a given point now (story scenes).
func strike(point: Vector2) -> void:
	_flash_point = point
	_flash = 1.0
	_draw_bolt(point)
	lightning_struck.emit(Vector3(point.x, 0.0, point.y))


func _add_stamp(
	centre: Vector2, radius: float, seconds: float, strength: float, drifts: bool
) -> void:
	if _stamps.size() >= MAX_STAMPS:
		_stamps.pop_front()
	_stamps.append(
		{"at": centre, "radius": radius, "left": seconds, "strength": strength, "drifts": drifts}
	)


func _move_stamps(dt: float) -> void:
	for stamp in _stamps:
		stamp["left"] -= dt
		if stamp["drifts"]:
			stamp["at"] += wind * dt
	_stamps = _stamps.filter(func(s: Dictionary) -> bool: return s["left"] > 0.0)


func _create_gpu_resources() -> void:
	_shader = _compile(SIM_PATH)
	_pipeline = _rd.compute_pipeline_create(_shader)
	var state := RDSamplerState.new()
	state.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	state.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	state.repeat_u = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	state.repeat_v = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	_sampler = _rd.sampler_create(state)
	for i in 2:
		_sky_maps.append(_make_map())
		_ground_maps.append(_make_map())
	_now = _make_map()
	_ground_shown = _make_map()
	for i in 2:
		var uniforms: Array[RDUniform] = []
		var bound: Array[RID] = [
			_sky_maps[i], _ground_maps[i], _sky_maps[1 - i], _ground_maps[1 - i]
		]
		for binding in 4:
			var uniform := RDUniform.new()
			uniform.binding = binding
			if binding < 2:
				uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
				uniform.add_id(_sampler)
			else:
				uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
			uniform.add_id(bound[binding])
			uniforms.append(uniform)
		_sets.append(_rd.uniform_set_create(uniforms, _shader, 0))
	_create_bake()


func _compile(path: String) -> RID:
	var source := RDShaderSource.new()
	source.source_compute = FileAccess.get_file_as_string(path).replace("#[compute]", "")
	var spirv := _rd.shader_compile_spirv_from_source(source)
	if not spirv.compile_error_compute.is_empty():
		push_error(spirv.compile_error_compute)
	return _rd.shader_create_from_spirv(spirv)


func _create_bake() -> void:
	_bake_shader = _compile(BAKE_PATH)
	_bake_pipeline = _rd.compute_pipeline_create(_bake_shader)
	var format := RDTextureFormat.new()
	format.width = CLOUD_RESOLUTION
	format.height = CLOUD_RESOLUTION
	format.format = RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM
	format.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
	)
	_cloud_map = _rd.texture_create(format, RDTextureView.new())
	var noise := RenderingServer.texture_get_rd_texture(_noise_texture.get_rid())
	for i in 2:
		var uniforms: Array[RDUniform] = []
		var bound: Array[RID] = [_sky_maps[i], noise, _cloud_map]
		for binding in 3:
			var uniform := RDUniform.new()
			uniform.binding = binding
			if binding < 2:
				uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
				uniform.add_id(_sampler)
			else:
				uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
			uniform.add_id(bound[binding])
			uniforms.append(uniform)
		_bake_sets.append(_rd.uniform_set_create(uniforms, _bake_shader, 0))


func _bake() -> void:
	var values := PackedFloat32Array([_travel.x, _travel.y, map_size, 0.0])
	var bytes := values.to_byte_array()
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _bake_pipeline)
	_rd.compute_list_bind_uniform_set(list, _bake_sets[_current], 0)
	_rd.compute_list_set_push_constant(list, bytes, bytes.size())
	_rd.compute_list_dispatch(list, CLOUD_RESOLUTION / 8, CLOUD_RESOLUTION / 8, 1)
	_rd.compute_list_end()
	dispatch_count += 1


func _make_map() -> RID:
	var format := RDTextureFormat.new()
	format.width = RESOLUTION
	format.height = RESOLUTION
	format.format = RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT
	format.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		| RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT
	)
	var map := _rd.texture_create(format, RDTextureView.new())
	_rd.texture_clear(map, Color(0, 0, 0, 0), 0, 1, 0, 1)
	return map


func _dispatch(dt: float, reset: bool) -> void:
	var values := PackedFloat32Array(
		[dt, sim_time, humidity, instability, wind.x, wind.y, map_size, 1.0 if reset else 0.0]
	)
	for i in MAX_STAMPS:
		if i < _stamps.size():
			var at: Vector2 = _stamps[i]["at"]
			# A stamp fades over its last seconds.
			var fade := clampf(float(_stamps[i]["left"]) / 15.0, 0.0, 1.0)
			values.append_array(
				[at.x, at.y, _stamps[i]["radius"], float(_stamps[i]["strength"]) * fade]
			)
		else:
			values.append_array([0.0, 0.0, 0.0, 0.0])
	var bytes := values.to_byte_array()
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipeline)
	_rd.compute_list_bind_uniform_set(list, _sets[_current], 0)
	_rd.compute_list_set_push_constant(list, bytes, bytes.size())
	_rd.compute_list_dispatch(list, RESOLUTION / 8, RESOLUTION / 8, 1)
	_rd.compute_list_end()
	_current = 1 - _current
	dispatch_count += 1


## Hands the newest state to the shaders and asks for a CPU copy.
func _show() -> void:
	var size := Vector3(RESOLUTION, RESOLUTION, 1)
	var newest := _sky_maps[_current]
	_copy(newest, _now, size)
	_bake()
	_copy(_ground_maps[_current], _ground_shown, size)
	_rd.texture_get_data_async(_now, 0, _on_sky_read)
	_rd.texture_get_data_async(_ground_shown, 0, _on_ground_read)


func _copy(from: RID, to: RID, size: Vector3) -> void:
	_rd.texture_copy(from, to, Vector3.ZERO, Vector3.ZERO, size, 0, 0, 0, 0)


func _on_sky_read(data: PackedByteArray) -> void:
	_sky_image = Image.create_from_data(RESOLUTION, RESOLUTION, false, Image.FORMAT_RGBAH, data)
	# With no rain anywhere the screen pass skips its march.
	_rain_anywhere = false
	for y in range(0, RESOLUTION, 4):
		for x in range(0, RESOLUTION, 4):
			_rain_anywhere = _rain_anywhere or _sky_image.get_pixel(x, y).b > 0.03
	if composite != null:
		var material := composite.material_override as ShaderMaterial
		material.set_shader_parameter("rain_anywhere", _rain_anywhere)


func _on_ground_read(data: PackedByteArray) -> void:
	_ground_image = Image.create_from_data(RESOLUTION, RESOLUTION, false, Image.FORMAT_RGBAH, data)


func _read(image: Image, point: Vector3) -> Color:
	if image == null:
		return Color(0, 0, 0, 0)
	var x := int(fposmod(point.x / map_size, 1.0) * RESOLUTION) % RESOLUTION
	var y := int(fposmod(point.z / map_size, 1.0) * RESOLUTION) % RESOLUTION
	return image.get_pixel(x, y)


func _publish(since_bake: float) -> void:
	RenderingServer.global_shader_parameter_set(
		&"weather_map", Vector4(map_size, since_bake, cloud_base, cloud_depth)
	)
	RenderingServer.global_shader_parameter_set(
		&"weather_wind",
		Vector4(wind.x, wind.y, fposmod(_travel.x, map_size), fposmod(_travel.y, map_size))
	)
	RenderingServer.global_shader_parameter_set(
		&"weather_sun", Vector4(toward_sun.x, toward_sun.y, toward_sun.z, local_cover)
	)
	RenderingServer.global_shader_parameter_set(
		&"weather_flash", Vector4(_flash_point.x, _flash_point.y, _flash, 0.0)
	)


func _follow_camera() -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	var at := camera.global_position
	_drops.global_position = at + Vector3.UP * 9.0
	# Cover around the eye greys the sky; a few samples keep it smooth.
	var cover := 0.0
	for offset: Vector3 in [
		Vector3.ZERO,
		Vector3(250, 0, 0),
		Vector3(-250, 0, 0),
		Vector3(0, 0, 250),
		Vector3(0, 0, -250)
	]:
		cover += smoothstep(0.2, 0.8, cloud_at(at + offset)) / 5.0
	local_cover = lerpf(local_cover, cover, 0.3)
	# No drops to simulate when no rain is near.
	var near_rain := 0.0
	for x in range(-1, 2):
		for z in range(-1, 2):
			near_rain = maxf(near_rain, rain_at(at + Vector3(x * 20.0, 0.0, z * 20.0)))
	_drops.visible = near_rain > 0.02
	_drops.emitting = near_rain > 0.02


func _storm(delta: float) -> void:
	_flash = maxf(_flash - delta * 3.0, 0.0)
	if _flash <= 0.0:
		(_bolt.mesh as ImmediateMesh).clear_surfaces()
	if not auto_run:
		return
	_until_strike -= delta
	if _until_strike > 0.0:
		return
	_until_strike = _random.randf_range(2.0, 7.0)
	var cell := find_storm()
	if cell.is_finite():
		strike(cell)


## A random ground point inside a storm cell near the camera, or INF when there is none.
func find_storm() -> Vector2:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return Vector2.INF
	var at := camera.global_position
	for attempt in 80:
		var point := Vector2(at.x, at.z)
		point += Vector2(_random.randf_range(-1800, 1800), _random.randf_range(-1800, 1800))
		if storm_at(Vector3(point.x, 0.0, point.y)) > 0.6:
			return point
	return Vector2.INF


func _draw_bolt(point: Vector2) -> void:
	var mesh := _bolt.mesh as ImmediateMesh
	mesh.clear_surfaces()
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.albedo_color = Color(2.6, 2.7, 3.2)
	material.disable_fog = true
	var top := Vector3(point.x, cloud_base + 30.0, point.y)
	var view := (top - camera.global_position).normalized()
	var side := view.cross(Vector3.UP).normalized()
	var path: Array[Vector3] = [top]
	for i in range(1, 13):
		var jag := side * _random.randf_range(-26.0, 26.0)
		path.append(top.lerp(Vector3(point.x, 0.0, point.y), i / 12.0) + jag)
	mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES, material)
	for i in path.size() - 1:
		var a := side * lerpf(3.2, 0.8, i / 12.0)
		var b := side * lerpf(3.2, 0.8, (i + 1) / 12.0)
		for corner: Vector3 in [
			path[i] - a, path[i] + a, path[i + 1] + b, path[i] - a, path[i + 1] + b, path[i + 1] - b
		]:
			mesh.surface_add_vertex(corner)
	mesh.surface_end()


func _publish_noise() -> void:
	var size := 512
	var soft := _noise_bytes(size, FastNoiseLite.TYPE_SIMPLEX_SMOOTH, 0.012, 11)
	var billow := _noise_bytes(size, FastNoiseLite.TYPE_CELLULAR, 0.024, 5)
	var fine := _noise_bytes(size, FastNoiseLite.TYPE_SIMPLEX_SMOOTH, 0.05, 23)
	var data := PackedByteArray()
	data.resize(size * size * 3)
	for i in size * size:
		data[i * 3] = soft[i]
		# Cellular distance is dark at the cell centres: inverted it makes round billows.
		data[i * 3 + 1] = 255 - billow[i]
		data[i * 3 + 2] = fine[i]
	var image := Image.create_from_data(size, size, false, Image.FORMAT_RGB8, data)
	image.generate_mipmaps()
	_noise_texture = ImageTexture.create_from_image(image)
	RenderingServer.global_shader_parameter_set(&"weather_noise", _noise_texture)


## Seamless 3D billows: what makes the flanks of the clouds round.
func _publish_puffs() -> void:
	const SIDE := 64
	var noise := FastNoiseLite.new()
	noise.noise_type = FastNoiseLite.TYPE_CELLULAR
	noise.frequency = 0.062
	noise.seed = 31
	noise.fractal_type = FastNoiseLite.FRACTAL_NONE
	noise.cellular_distance_function = FastNoiseLite.DISTANCE_EUCLIDEAN
	noise.cellular_return_type = FastNoiseLite.RETURN_DISTANCE
	var slices := noise.get_seamless_image_3d(SIDE, SIDE, SIDE, true)
	for slice in slices:
		slice.convert(Image.FORMAT_L8)
	var puffs := ImageTexture3D.new()
	puffs.create(Image.FORMAT_L8, SIDE, SIDE, SIDE, false, slices)
	RenderingServer.global_shader_parameter_set(&"weather_puffs", puffs)
	_puffs = puffs


static func _noise_bytes(
	size: int, type: FastNoiseLite.NoiseType, frequency: float, noise_seed: int
) -> PackedByteArray:
	var noise := FastNoiseLite.new()
	noise.noise_type = type
	noise.frequency = frequency
	noise.seed = noise_seed
	noise.cellular_distance_function = FastNoiseLite.DISTANCE_EUCLIDEAN
	noise.cellular_return_type = FastNoiseLite.RETURN_DISTANCE
	var image := noise.get_seamless_image(size, size)
	image.convert(Image.FORMAT_L8)
	return image.get_data()


static func _make_composite() -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	var quad := QuadMesh.new()
	quad.size = Vector2(2.0, 2.0)
	instance.mesh = quad
	instance.extra_cull_margin = 16384.0
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var material := ShaderMaterial.new()
	material.shader = COMPOSITE
	# Before the other transparent surfaces, which draw over it.
	material.render_priority = -100
	instance.material_override = material
	return instance


static func _make_drops() -> GPUParticles3D:
	var particles := GPUParticles3D.new()
	particles.amount = DROPS
	particles.lifetime = 1.0
	particles.preprocess = 1.0
	particles.local_coords = false
	particles.visibility_aabb = AABB(Vector3(-60, -30, -60), Vector3(120, 60, 120))
	var motion := ParticleProcessMaterial.new()
	motion.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	motion.emission_box_extents = Vector3(18.0, 1.0, 18.0)
	motion.direction = Vector3(0.25, -1.0, 0.0)
	motion.spread = 2.0
	motion.initial_velocity_min = 14.5
	motion.initial_velocity_max = 17.0
	motion.gravity = Vector3.ZERO
	motion.particle_flag_align_y = true
	particles.process_material = motion
	var streak := QuadMesh.new()
	streak.size = Vector2(0.012, 0.55)
	var material := ShaderMaterial.new()
	material.shader = RAIN
	streak.material = material
	particles.draw_pass_1 = streak
	particles.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return particles
