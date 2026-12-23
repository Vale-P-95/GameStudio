## Northern lights over a land: tall curtains of light far away in the northern sky, faint at
## sunset and full at night. They follow the clock of the land and never light the ground.
class_name Aurora
extends Node3D

const SHADER := preload("res://assets/art/shaders/aurora.gdshader")
const NOISE := ChimneySmoke.FLOW_NOISE
## Curtains as [distance, first and last bearing (degrees, 0 north, clockwise), hem, height] (m).
const CURTAINS := [
	[1500.0, -62.0, 34.0, 190.0, 520.0],
	[1750.0, -30.0, 78.0, 330.0, 560.0],
	[1950.0, -105.0, -20.0, 260.0, 600.0],
]
const PIECES := 90
## How far a curtain waves nearer and farther (m).
const WAVE := 170.0
## Hours when it starts to show and when it is full.
const FIRST_LIGHT := 16.2
const FULL := 20.0
const LAST_LIGHT := 7.0
const DUSK_SHARE := 0.52
const UPDATE_EVERY := 0.25

var _look := ShaderMaterial.new()
var _wait := 0.0


func _ready() -> void:
	_look.shader = SHADER
	_look.set_shader_parameter("flow_noise", NOISE)
	for i in CURTAINS.size():
		var part := MeshInstance3D.new()
		part.name = "Curtain%d" % i
		part.mesh = _curtain(CURTAINS[i], i)
		part.material_override = _look
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(part)
	_follow()


func _process(delta: float) -> void:
	_wait -= delta
	if _wait <= 0.0:
		_wait = UPDATE_EVERY
		_follow()


## Share of the light (0-1) at an hour of the day.
static func strength_at(hour: float) -> float:
	var h := fposmod(hour, 24.0)
	var evening := smoothstep(FIRST_LIGHT, 17.4, h) * DUSK_SHARE
	evening += smoothstep(18.0, FULL, h) * (1.0 - DUSK_SHARE)
	return maxf(evening, 1.0 - smoothstep(5.0, LAST_LIGHT, h))


func _follow() -> void:
	var clock := get_parent().get_node_or_null("DayNightCycle") as DayNightCycle
	# Under the clouds of a snowfall the clock stands still and nothing shows.
	var shown := 0.0
	if clock != null and not (clock.holding and clock.day_minutes > 0.0):
		shown = strength_at(clock.time_of_day)
	_look.set_shader_parameter("strength", shown)
	visible = shown > 0.01


func _curtain(spec: Array, index: int) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var run := index * 3.7
	var before := Vector3.ZERO
	for i in PIECES + 1:
		var share := float(i) / PIECES
		var bearing := deg_to_rad(lerpf(float(spec[1]), float(spec[2]), share))
		var away := float(spec[0]) + WAVE * sin(share * 11.0 + index * 2.1)
		away += WAVE * 0.35 * sin(share * 29.0 + index)
		var foot := Vector3(sin(bearing) * away, float(spec[3]), -cos(bearing) * away)
		if i > 0:
			run += before.distance_to(foot) / 1000.0
		before = foot
		tool.set_color(Color(1.0, 1.0, 1.0, sin(PI * share)))
		tool.set_uv(Vector2(run, 0.0))
		tool.add_vertex(foot)
		tool.set_color(Color(1.0, 1.0, 1.0, sin(PI * share)))
		tool.set_uv(Vector2(run, 1.0))
		tool.add_vertex(foot + Vector3.UP * float(spec[4]))
	for i in PIECES:
		for corner: int in [0, 1, 2, 1, 3, 2]:
			tool.add_index(i * 2 + corner)
	return tool.commit()
