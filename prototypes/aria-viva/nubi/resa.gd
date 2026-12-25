## PROTOTYPE - NOT FOR PRODUCTION
## Pictures of the far haze and the cloud shadows:
## `./scatto.sh nubi/resa.gd -- [view...]` (default creste valle). Writes out/nubi/.
## Variants: nuda, sereno (haze), nubi (haze and clouds), coperto (haze, all under cloud).
extends SceneTree

const Valle := preload("res://comune/valle.gd")
const Common := preload("res://nubi/comune.gd")
const NubiMap := preload("res://nubi/nubi_map.gd")
const VARIANTS := {
	"nuda": {"coverage": 0.0, "haze": false},
	"sereno": {"coverage": 0.0, "haze": true},
	"nubi": {"coverage": Common.COVERAGE, "haze": true},
	"coperto": {"coverage": 1.3, "haze": true},
}

var _map: NubiMap
var _surfaces: Array[ShaderMaterial] = []
var _veil: ShaderMaterial
var _sky: ShaderMaterial
var _noise_texture: Texture2DRD
var _map_texture: Texture2DRD


func _initialize() -> void:
	var views := OS.get_cmdline_user_args()
	if views.is_empty():
		views = PackedStringArray(["creste", "valle"])
	var land := Valle.build(root)
	_map = NubiMap.new(RenderingServer.get_rendering_device())
	_dress()
	var quad := _add_veil()
	var env: Environment = land.environment
	var sun_light: DirectionalLight3D = land.sun
	var camera: Camera3D = land.camera
	for view: String in views:
		for hour_name: String in Common.HOURS:
			var hour: Dictionary = Common.HOURS[hour_name]
			Valle.look(land, view)
			var sun := Common.to_sun(hour.elevation, (Valle.VIEWS[view][3] as Vector2).y)
			sun_light.basis = Basis.looking_at(-sun, Vector3.UP)
			sun_light.light_color = hour.sun
			sun_light.light_energy = hour.energy
			env.ambient_light_color = hour.ambient
			_sky.set_shader_parameter("top_color", hour.top)
			_sky.set_shader_parameter("horizon_color", hour.horizon)
			_sky.set_shader_parameter("sun_color", hour.sun)
			var light := Common.air_light(hour)
			for key: String in light:
				_veil.set_shader_parameter(key, light[key])
			env.background_mode = Environment.BG_SKY
			env.sky.sky_material = _sky
			for variant: String in VARIANTS:
				var spec: Dictionary = VARIANTS[variant]
				_apply(Common.cloud_params(sun, camera.position, spec.coverage))
				quad.visible = spec.haze
				_veil.set_shader_parameter("bands", false)
				env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
				var path := "res://out/nubi/%s_%s_%s.png" % [view, hour_name, variant]
				await Valle.shoot(root, path, 4)
				print(path)
		quad.visible = true
		_veil.set_shader_parameter("bands", true)
		env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
		env.tonemap_white = 1.0
		await Valle.shoot(root, "res://out/nubi/%s_bande.png" % view, 4)
		env.tonemap_white = 4.0
	await _let_go()
	quit()


## Unhooks the textures before the GPU resources under them are freed.
func _let_go() -> void:
	for skin: ShaderMaterial in _surfaces + [_veil, _sky]:
		skin.set_shader_parameter("nubi_noise", null)
		skin.set_shader_parameter("nubi_map", null)
	_noise_texture.texture_rd_rid = RID()
	_map_texture.texture_rd_rid = RID()
	await process_frame
	await RenderingServer.frame_post_draw
	_map.release()


## Swaps every material of the land with the test surface and the sky with the test sky.
func _dress() -> void:
	var shader := Shader.new()
	shader.code = NubiMap.source("suolo.gdshader.in").replace(
		"//#NUBI", NubiMap.source("nubi.glslinc")
	)
	for node: Node in root.find_children("*", "GeometryInstance3D", true, false):
		var geometry := node as GeometryInstance3D
		var old := geometry.material_override as StandardMaterial3D
		var skin := ShaderMaterial.new()
		skin.shader = shader
		var colour := old.albedo_color.srgb_to_linear()
		skin.set_shader_parameter("albedo", Vector3(colour.r, colour.g, colour.b))
		geometry.material_override = skin
		_surfaces.append(skin)
	var sky_shader := Shader.new()
	sky_shader.code = NubiMap.source("cielo.gdshader.in").replace(
		"//#NUBI", NubiMap.source("nubi.glslinc")
	)
	_sky = ShaderMaterial.new()
	_sky.shader = sky_shader


func _add_veil() -> MeshInstance3D:
	var shader := Shader.new()
	shader.code = (
		NubiMap
		. source("velo.gdshader.in")
		. replace("//#NUBI", NubiMap.source("nubi.glslinc"))
		. replace("//#LONTANO", NubiMap.source("lontano.glslinc"))
	)
	_veil = ShaderMaterial.new()
	_veil.shader = shader
	for key: String in Common.HAZE:
		var value: Variant = Common.HAZE[key]
		_veil.set_shader_parameter(key, value)
	var quad := MeshInstance3D.new()
	var mesh := QuadMesh.new()
	mesh.size = Vector2(2.0, 2.0)
	quad.mesh = mesh
	quad.material_override = _veil
	quad.extra_cull_margin = 16384.0
	quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(quad)
	return quad


## Bakes the map for these parameters and hands them to every material.
func _apply(params: Array[Vector4]) -> void:
	_map.bake(params)
	if _noise_texture == null:
		_noise_texture = Texture2DRD.new()
		_noise_texture.texture_rd_rid = _map.noise
		_map_texture = Texture2DRD.new()
		_map_texture.texture_rd_rid = _map.map
	var sun := Vector3(params[0].x, params[0].y, params[0].z)
	for skin: ShaderMaterial in _surfaces + [_veil, _sky]:
		skin.set_shader_parameter("nubi_noise", _noise_texture)
		skin.set_shader_parameter("nubi_map", _map_texture)
		skin.set_shader_parameter("nubi_sun", sun)
		skin.set_shader_parameter("nubi_layer", params[1])
		skin.set_shader_parameter("nubi_wind", params[2])
		skin.set_shader_parameter("nubi_window", params[3])
		skin.set_shader_parameter("nubi_shift", params[4])
