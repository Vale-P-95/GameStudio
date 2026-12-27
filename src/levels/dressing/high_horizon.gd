## What a high valley sees below itself: the sea of clouds, and the needles of rock that come out of
## it. The snowy chains behind stand in the sky (`range` in the light presets, baked by
## tools/art/sky/bake_range.py). Clouds and far air follow the light of the land.
class_name HighHorizon
extends Node3D

const CLOUDS := preload("res://assets/art/shaders/cloud_sea.gdshader")
const NOISE := ChimneySmoke.FLOW_NOISE
## Rings and spokes of the cloud sheet, and where it ends (m).
const CLOUD_RINGS := 90
const CLOUD_SPOKES := 160
const CLOUD_REACH := 2450.0
## Seconds between two looks at the light of the land.
const UPDATE_EVERY := 0.2
## Share of the light that is left on clouds and far air in the middle of the night.
const NIGHT_SHARE := 0.24
## Colour of that light: the moon on clouds and rock.
const MOONLIT := Color(0.42, 0.56, 1.0)

var _clouds := ShaderMaterial.new()
var _spires: FarSpires
var _wait := 0.0


## `cloud_level` is the height of the clouds.
func setup(cloud_level: float) -> void:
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
## `turf` is the ground of the valley, for their shelves.
func add_spires(rules: Dictionary, cloud_level: float, turf: Texture2D = null) -> void:
	_spires = FarSpires.new()
	_spires.name = "FarSpires"
	_spires.setup(rules, cloud_level, turf)
	add_child(_spires)


## Takes sun, sky and hour from the land and hands them to clouds and spires.
func follow(sun: DirectionalLight3D, environment: Environment, hour: float) -> void:
	var night := DayNightCycle.night_amount(hour)
	var day := lerpf(1.0, NIGHT_SHARE, night)
	var sky := environment.sky.sky_material as ShaderMaterial
	var horizon: Color = sky.get_shader_parameter("sky_horizon_color")
	var top: Color = sky.get_shader_parameter("sky_top_color")
	var to_sun := sun.global_transform.basis.z
	var lit := Color.WHITE.lerp(sun.light_color, 0.45).lerp(MOONLIT, night) * day
	_clouds.set_shader_parameter("light_color", lit)
	var shade := lit.lerp(top, 0.42) * lerpf(0.86, 1.0, 1.0 - day)
	_clouds.set_shader_parameter("shade_color", shade)
	_clouds.set_shader_parameter("far_color", horizon.lerp(lit, 0.35))
	_clouds.set_shader_parameter("sun_way", Vector2(to_sun.x, to_sun.z))
	if _spires != null:
		_spires.light(&"air_color", _paler(top.lerp(horizon, 0.72)))
		_spires.light(&"air_light", day)
		_spires.light(&"cloud_color", lit.lerp(shade, 0.35))
		_spires.light(&"sun_way", to_sun.normalized())
		_spires.light(&"sun_light", sun.light_color.lerp(MOONLIT, night))
		_spires.light(&"sky_light", _paler(top.lerp(horizon, 0.5)).lerp(MOONLIT, night))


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


## A colour of the sky as it lights rock: half of its blue is lost among clouds and haze.
static func _paler(tint: Color) -> Color:
	var grey := tint.get_luminance()
	return tint.lerp(Color(grey, grey, grey), 0.5)
