## What a high valley sees around itself: a ring of snowy mountains and, below, the sea of clouds
## they rise from. The mountains are a mesh in level coordinates painted from above
## (design/levels/eight-vales/gen_mountains.py); clouds and far air follow the light of the land.
class_name HighHorizon
extends Node3D

const MOUNTAINS := preload("res://assets/art/shaders/vale_mountains.gdshader")
const CLOUDS := preload("res://assets/art/shaders/cloud_sea.gdshader")
const NOISE := ChimneySmoke.FLOW_NOISE
const SECTORS := 8
## The mountains are kilometres away: their relief is in the picture more than in the mesh.
const MOUNTAIN_DETAIL := 0.4
## Rings and spokes of the cloud sheet, and where it ends (m).
const CLOUD_RINGS := 90
const CLOUD_SPOKES := 160
const CLOUD_REACH := 2450.0
## Seconds between two looks at the light of the land.
const UPDATE_EVERY := 0.2
## Share of the light that is left on clouds and far air in the middle of the night.
const NIGHT_SHARE := 0.10

var _stone := ShaderMaterial.new()
var _clouds := ShaderMaterial.new()
var _spires: FarSpires
var _wait := 0.0


## `folder` holds mountains_<n>.glb and their pictures; `cloud_level` is the height of the clouds.
func setup(folder: String, cloud_level: float) -> void:
	_stone.shader = MOUNTAINS
	_stone.set_shader_parameter("paint", load(folder + "vale_mountains_albedo.webp"))
	_stone.set_shader_parameter("bumps", load(folder + "vale_mountains_normal.webp"))
	_stone.set_shader_parameter("grain", NOISE)
	for sector in SECTORS:
		var part := MeshInstance3D.new()
		part.name = "Mountains%d" % sector
		part.mesh = LandDressing.mesh_from_scene("%smountains_%d.glb" % [folder, sector])
		part.material_override = _stone
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		part.lod_bias = MOUNTAIN_DETAIL
		add_child(part)
	_clouds.shader = CLOUDS
	_clouds.set_shader_parameter("flow_noise", NOISE)
	_clouds.set_shader_parameter("reach", CLOUD_REACH)
	var sheet := MeshInstance3D.new()
	sheet.name = "CloudSea"
	sheet.mesh = _cloud_sheet()
	sheet.material_override = _clouds
	sheet.position.y = cloud_level
	sheet.extra_cull_margin = 60.0
	sheet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(sheet)


## Sets the needles of rock and their bridges in the clouds (`rules`: see FarSpires.setup).
func add_spires(rules: Dictionary, cloud_level: float) -> void:
	_spires = FarSpires.new()
	_spires.name = "FarSpires"
	_spires.setup(rules, cloud_level)
	add_child(_spires)


## Takes sun, sky and hour from the land and hands them to clouds and mountains.
func follow(sun: DirectionalLight3D, environment: Environment, hour: float) -> void:
	var day := lerpf(1.0, NIGHT_SHARE, DayNightCycle.night_amount(hour))
	var sky := environment.sky.sky_material as ShaderMaterial
	var horizon: Color = sky.get_shader_parameter("sky_horizon_color")
	var top: Color = sky.get_shader_parameter("sky_top_color")
	var to_sun := sun.global_transform.basis.z
	var lit := Color.WHITE.lerp(sun.light_color, 0.45) * day
	_clouds.set_shader_parameter("light_color", lit)
	_clouds.set_shader_parameter("shade_color", lit.lerp(top, 0.42) * lerpf(0.86, 1.0, 1.0 - day))
	_clouds.set_shader_parameter("far_color", horizon.lerp(lit, 0.35))
	_clouds.set_shader_parameter("sun_way", Vector2(to_sun.x, to_sun.z))
	_stone.set_shader_parameter("air_color", top.lerp(horizon, 0.62))
	_stone.set_shader_parameter("air_light", day)
	if _spires != null:
		_spires.material.set_shader_parameter("air_color", top.lerp(horizon, 0.62))
		_spires.material.set_shader_parameter("air_light", day)
		_spires.material.set_shader_parameter("sun_way", to_sun.normalized())
		_spires.material.set_shader_parameter("sun_light", sun.light_color)
		_spires.material.set_shader_parameter("sky_light", top.lerp(horizon, 0.5))


func _process(delta: float) -> void:
	_wait -= delta
	if _wait > 0.0:
		return
	_wait = UPDATE_EVERY
	var land := get_parent() as StillmereWorld
	if land == null:
		set_process(false)
		return
	var clock := land.get_node_or_null("DayNightCycle") as DayNightCycle
	follow(land.sun, land.environment, clock.time_of_day if clock != null else 12.0)


## A disc whose rings widen outwards: close billows are modelled, far ones only painted.
func _cloud_sheet() -> ArrayMesh:
	var points := PackedVector3Array()
	var indices := PackedInt32Array()
	for ring in CLOUD_RINGS + 1:
		var share := float(ring) / CLOUD_RINGS
		var reach := CLOUD_REACH * (0.30 * share + 0.70 * share * share)
		for spoke in CLOUD_SPOKES:
			var way := Vector2.from_angle(TAU * spoke / CLOUD_SPOKES) * reach
			points.append(Vector3(way.x, 0.0, way.y))
	for ring in CLOUD_RINGS:
		for spoke in CLOUD_SPOKES:
			var a := ring * CLOUD_SPOKES + spoke
			var b := ring * CLOUD_SPOKES + (spoke + 1) % CLOUD_SPOKES
			for index: int in [a, b, a + CLOUD_SPOKES, b, b + CLOUD_SPOKES, a + CLOUD_SPOKES]:
				indices.append(index)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_INDEX] = indices
	var sheet := ArrayMesh.new()
	sheet.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return sheet
