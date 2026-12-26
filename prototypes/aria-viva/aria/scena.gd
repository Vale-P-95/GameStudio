# PROTOTYPE - NOT FOR PRODUCTION
## The test valley dressed for the whole air: HeavyAir after a night, painted clouds in the sky,
## the weather of each view. Shared by the pictures and by the checks.
extends RefCounted

const Valle := preload("res://comune/valle.gd")
const HeavyMaker := preload("res://flusso/heavy_air.gd")
const Air := preload("living_air_effect.gd")
const LocalAir := preload("res://vapore/local_air.gd")
const Settings := preload("living_air_settings.gd")
const FOG_FILE := "res://out/aria/nebbia_%d.bin"
const FOG_SECONDS := 200.0
const WIND := Vector2(0.5, 0.2)
## What each view changes of the settings; the rest keeps the defaults.
const WEATHER := {
	"valle": {},
	"muro": {},
	"creste": {},
	"bosco":
	{
		"base_y": 9.0,
		"low_sigma": 0.026,
		"low_ramp": Vector2(5.0, 22.0),
		"cloud_coverage": 0.2,
	},
	"casa":
	{
		"low_sigma": 0.13,
		"base_y": 1.0,
		"low_ramp": Vector2(0.2, 1.5),
		"sun_fade": 0.0,
		"noise_period": 0.7,
		"sun_gain": 1.6,
		"lit_ambient": Vector3(0.022, 0.018, 0.013),
		"shade_ambient": Vector3(0.005, 0.008, 0.017),
		"cloud_coverage": 0.0,
		# The cells of the flowing fog (2 m) are wider than the walls: it would leak in.
		"fog_on": false,
	},
}

var land: Dictionary
var heavy: HeavyMaker
var air: Air
var puffs: LocalAir

var _root: Window
var _maps: Array[RID] = []
var _sky: ShaderMaterial
var _sky_noise: Texture2DRD


## Builds valley and fog. `fog` false leaves HeavyAir out.
func _init(root: Window, view: String, fog := true) -> void:
	_root = root
	land = Valle.build(root, view)
	if fog:
		_make_fog()


## A new effect of this quality on the valley; the one before is taken off.
func hang(quality: int, truth := 0, capture := false) -> void:
	unhang()
	air = Air.new()
	air.quality = quality as Air.Quality
	air.truth_steps = truth
	air.capture = capture
	air.heavy = heavy
	air.local = puffs
	air.attach((land.world as WorldEnvironment).compositor, land.sun)


func unhang() -> void:
	if air == null:
		return
	air.detach((land.world as WorldEnvironment).compositor)
	air = null


## Camera, sun and weather of a view, plus what the caller wants different.
func look(view: String, extra := {}) -> void:
	Valle.look(land, view)
	if air == null:
		return
	var fresh := Settings.new()
	fresh.wind = WIND
	fresh.time = FOG_SECONDS
	fresh.cloud_on_ground = 0.75
	fresh.take(WEATHER[view])
	fresh.take(extra)
	air.settings = fresh
	air.cut()


## Steam over the stream, smoke, dust of a landing, `seconds` old. Before `hang`.
func breathe(seconds: float) -> void:
	puffs = LocalAir.new(4)
	puffs.add_source("pool_steam", _on_ground(-35.2, 16.6))
	puffs.add_source("low_smoke", _on_ground(-30.0, 22.0))
	var to_sun := (land.sun as DirectionalLight3D).basis.z
	var eye: Vector3 = (land.camera as Camera3D).position
	var step_s := 1.0 / 30.0
	for i in int(seconds / step_s):
		if i == int((seconds - 0.5) / step_s):
			puffs.burst("landing_dust", _on_ground(-37.5, 21.5))
		puffs.advance(step_s, eye, Vector3(1.1, 0.0, 0.5), to_sun)


## Sky with the same clouds the air knows. Needs one drawn frame of the air first.
func paint_sky() -> void:
	var nubi := FileAccess.get_file_as_string("res://nubi/nubi.glslinc")
	var shader := Shader.new()
	shader.code = FileAccess.get_file_as_string("res://nubi/cielo.gdshader.in").replace(
		"//#NUBI", nubi
	)
	_sky = ShaderMaterial.new()
	_sky.shader = shader
	_sky_noise = Texture2DRD.new()
	var s := air.settings
	var to_sun: Vector3 = (land.sun as DirectionalLight3D).basis.z
	var way := s.wind.normalized()
	_sky_noise.texture_rd_rid = air.get("_clouds").noise
	for pair: Array in [
		["nubi_noise", _sky_noise],
		["nubi_sun", to_sun],
		["nubi_layer", Vector4(s.cloud_height, s.cloud_tile, s.cloud_coverage, s.cloud_depth)],
		["nubi_wind", Vector4(way.x, way.y, s.time, s.cloud_penumbra)],
		["nubi_shift", Vector4(0, 0, s.cloud_place.x, s.cloud_place.y)],
		["top_color", Color("#5f86b4")],
		["horizon_color", Color("#dcc8b0")],
		["sun_color", Color("#FFC488")],
	]:
		_sky.set_shader_parameter(pair[0], pair[1])
	(land.environment as Environment).sky.sky_material = _sky


## Plain steps of the game: windows, layer, wake.
func step(delta: float, bodies := PackedVector4Array()) -> void:
	var eye: Vector3 = (land.camera as Camera3D).position
	heavy.follow(eye)
	heavy.step(delta, WIND, 1.0, bodies)
	air.settings.time += delta


## Frees all, in the order that leaves nobody holding a dead texture.
func close() -> void:
	if _sky_noise != null:
		_sky_noise.texture_rd_rid = RID()
		(land.environment as Environment).sky.sky_material = ProceduralSkyMaterial.new()
	unhang()
	puffs = null
	await RenderingServer.frame_post_draw
	if heavy != null:
		heavy.release()
		for map in _maps:
			RenderingServer.get_rendering_device().free_rid(map)
	await RenderingServer.frame_post_draw


func _on_ground(x: float, z: float) -> Vector3:
	return Vector3(x, Valle.height(x, z), z)


## The fog after FOG_SECONDS of a night; kept in a file, for it takes a while without a real card.
func _make_fog() -> void:
	var rd := RenderingServer.get_rendering_device()
	heavy = HeavyMaker.new()
	heavy.setup(rd)
	var fine := _map(rd, Rect2(-128, -128, 256, 256), 512)
	var wide := _map(rd, Rect2(-1024, -1024, 2048, 2048), 256)
	var fine_window := Vector4(-128, -128, 0.5, 512)
	heavy.set_ground(fine, fine_window, wide, Vector4(-1024, -1024, 8.0, 256), true)
	heavy.follow(Vector3.ZERO)
	heavy.conditions(WIND, 1.0)
	if FileAccess.file_exists(FOG_FILE % 0) and FileAccess.file_exists(FOG_FILE % 1):
		for level in 2:
			var bytes := FileAccess.get_file_as_bytes(FOG_FILE % level)
			heavy.set_layer(level as HeavyMaker.Level, bytes.to_float32_array())
		# The speeds come back in a few seconds.
		for i in 8:
			heavy.advance(HeavyMaker.Level.FAR, 1)
			heavy.advance(HeavyMaker.Level.NEAR, 4)
		return
	var passed := 0.0
	while passed < FOG_SECONDS:
		heavy.advance(HeavyMaker.Level.FAR, 5)
		heavy.advance(HeavyMaker.Level.NEAR, 20)
		heavy.get_speed(HeavyMaker.Level.NEAR)
		passed += 20.0 * HeavyMaker.STEP[HeavyMaker.Level.NEAR]
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://out/aria"))
	for level in 2:
		var file := FileAccess.open(FOG_FILE % level, FileAccess.WRITE)
		file.store_buffer(heavy.get_layer(level as HeavyMaker.Level).to_byte_array())


func _map(rd: RenderingDevice, rect: Rect2, count: int) -> RID:
	var lands := Valle.obstacles(rect, count)
	var floats := PackedFloat32Array()
	floats.resize(count * count * 4)
	for k in lands.size():
		var x := rect.position.x + (k % count + 0.5) * rect.size.x / count
		var z := rect.position.y + (k / count + 0.5) * rect.size.y / count
		floats[k * 4] = lands[k].x
		floats[k * 4 + 1] = lands[k].y
		# The wood on the right holds the air back.
		var wood := x > 14.0 and x < 105.0 and z > -90.0 and z < 45.0
		floats[k * 4 + 2] = 0.08 if wood and Vector2(x, z).length() > 38.0 else 0.0
	var form := RDTextureFormat.new()
	form.width = count
	form.height = count
	form.format = RenderingDevice.DATA_FORMAT_R32G32B32A32_SFLOAT
	form.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	var map := rd.texture_create(form, RDTextureView.new(), [floats.to_byte_array()])
	_maps.append(map)
	return map
