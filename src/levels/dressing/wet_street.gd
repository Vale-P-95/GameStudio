## A street in the rain: the long reflections of the lamps on the wet cobbles and the drops that
## fall from eaves and balconies, from the lists of a layout file: `streaks` [x, y, z, height of the
## lamp, lowest z, highest z] and `drips` [x, y of the eave, z, height of the fall].
## The reflections follow the lamps through the day; the drops fall only while it rains.
class_name WetStreet
extends Node3D

const STREAK_SHADER := preload("res://assets/art/shaders/lamp_streak.gdshader")
const DRIP_SHADER := preload("res://assets/art/shaders/rain_drip.gdshader")
## Strength of a reflection at night; under a high sun it is gone.
const STREAK_STRENGTH := 1.5
## Shortest pause between two drops of an eave, and how much longer it can be (s).
const DRIP_PAUSE := 1.7
const DRIP_SPREAD := 1.6
const UPDATE_EVERY := 0.25
## Length of the march of the screen reflections.
const SSR_STEPS := 40

var _streaks: ShaderMaterial
var _drips: MultiMeshInstance3D
var _wait := 0.0


## Builds the node for the lists of `data`.
static func build(host: Node3D, data: Dictionary) -> WetStreet:
	var street := WetStreet.new()
	street.name = "WetStreet"
	street._add_streaks(data.get("streaks", []))
	street._add_drips(data.get("drips", []))
	host.add_child(street)
	return street


## Share (0-1) of the reflections at an hour of the day.
static func streak_share(hour: float) -> float:
	return 1.0 - DayNightCycle.shaft_strength(hour)


## Sets the hour and the rain at once.
func apply(hour: float, raining: bool) -> void:
	if _streaks != null:
		_streaks.set_shader_parameter("strength", STREAK_STRENGTH * streak_share(hour))
	if _drips != null:
		_drips.visible = raining
	_mirror(streak_share(hour) > 0.5)


func _process(delta: float) -> void:
	_wait -= delta
	if _wait > 0.0:
		return
	_wait = UPDATE_EVERY
	var clock := get_parent().get_node_or_null("DayNightCycle") as DayNightCycle
	var rain := get_parent().get_node_or_null("RainWeather") as Node3D
	if clock != null:
		apply(clock.time_of_day, rain != null and rain.visible)


## The wet stone mirrors the lit windows, the lamps and the banners while the lamps burn; by day
## the pass costs its time and shows nothing.
func _mirror(on: bool) -> void:
	if not is_inside_tree():
		return
	var environment := get_viewport().find_world_3d().environment
	if environment == null or environment.ssr_enabled == on:
		return
	environment.ssr_enabled = on
	environment.ssr_max_steps = SSR_STEPS
	environment.ssr_fade_in = 0.1
	environment.ssr_fade_out = 2.0


func _add_streaks(specs: Array) -> void:
	if specs.is_empty():
		return
	_streaks = ShaderMaterial.new()
	_streaks.shader = STREAK_SHADER
	_streaks.set_shader_parameter("ripples", ChimneySmoke.FLOW_NOISE)
	var strip := PlaneMesh.new()
	strip.size = Vector2.ONE
	strip.subdivide_depth = 6
	strip.material = _streaks
	var node := _scatter("Streaks", strip, specs.size())
	for i in specs.size():
		var spec: Array = specs[i]
		var foot := Vector3(spec[0], spec[1], spec[2])
		node.multimesh.set_instance_transform(i, Transform3D(Basis.IDENTITY, foot))
		node.multimesh.set_instance_custom_data(i, Color(spec[3], 1.0, spec[4], spec[5]))
	# The strips leave their lamps to reach towards the camera.
	node.extra_cull_margin = 60.0


func _add_drips(specs: Array) -> void:
	if specs.is_empty():
		return
	var paint := ShaderMaterial.new()
	paint.shader = DRIP_SHADER
	var drop := QuadMesh.new()
	drop.material = paint
	_drips = _scatter("Drips", drop, specs.size())
	for i in specs.size():
		var spec: Array = specs[i]
		var eave := Vector3(spec[0], spec[1], spec[2])
		var luck := fposmod(sin(i * 12.9898) * 43758.5453, 1.0)
		var pause := DRIP_PAUSE + DRIP_SPREAD * luck
		_drips.multimesh.set_instance_transform(i, Transform3D(Basis.IDENTITY, eave))
		_drips.multimesh.set_instance_custom_data(i, Color(spec[3], luck, pause, 0.0))
	_drips.extra_cull_margin = 16.0
	_drips.visible = false


func _scatter(node_name: String, mesh: Mesh, count: int) -> MultiMeshInstance3D:
	var multi := MultiMesh.new()
	multi.transform_format = MultiMesh.TRANSFORM_3D
	multi.use_custom_data = true
	multi.mesh = mesh
	multi.instance_count = count
	var node := MultiMeshInstance3D.new()
	node.name = node_name
	node.multimesh = multi
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	return node
