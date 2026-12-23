## The mapinguari's howl made visible: low rings of bent air and dust that run along the ground to
## the edge of the blow, one after the other for as long as he howls, and litter thrown up.
class_name HowlRing
extends Node3D

const SHADER := preload("res://src/gameplay/creatures/mapinguari/howl_ring.gdshader")
const WAVES := 4
const LITTER := 240
## Dead leaves and needles of the cedar floor.
const BROWNS: Array[Color] = [
	Color("3a2716"), Color("5a3c20"), Color("7a532a"), Color("8f6a35"), Color("565a2c")
]
## Seconds a wave takes to reach the edge.
const FLIGHT := 0.55
## Height of a wave when it leaves him and when it reaches the edge (m).
const HEIGHT := Vector2(0.7, 1.5)
## How much of a wave stays under the feet, for ground that is not flat (m).
const SUNK := 0.25

var _waves: Array[MeshInstance3D] = []
var _litter: LeafFall


func _ready() -> void:
	for i in WAVES:
		var wave := MeshInstance3D.new()
		var wall := CylinderMesh.new()
		wall.top_radius = 1.0
		wall.bottom_radius = 0.93
		wall.height = 1.0
		wall.radial_segments = 64
		wall.rings = 1
		wall.cap_top = false
		wall.cap_bottom = false
		wave.mesh = wall
		var air := ShaderMaterial.new()
		air.shader = SHADER
		wave.material_override = air
		wave.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		wave.visible = false
		add_child(wave)
		_waves.append(wave)
	_litter = LeafFall.new()
	_litter.amount = LITTER
	add_child(_litter)
	_litter.position = Vector3.UP * 0.15
	_litter.lifetime = 2.6
	_litter.explosiveness = 0.55
	_litter.process_material = _blown(_litter.process_material as ParticleProcessMaterial)


## The leaves of the forest floor, blown out and up instead of falling from a crown.
static func _blown(falling: ParticleProcessMaterial) -> ParticleProcessMaterial:
	var way := falling.duplicate() as ParticleProcessMaterial
	way.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	way.emission_ring_axis = Vector3.UP
	way.emission_ring_radius = 3.4
	way.emission_ring_inner_radius = 0.9
	way.emission_ring_height = 0.1
	way.direction = Vector3.UP
	way.spread = 35.0
	way.initial_velocity_min = 0.8
	way.initial_velocity_max = 2.8
	way.radial_velocity_min = 1.5
	way.radial_velocity_max = 4.0
	var shades := Gradient.new()
	shades.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	shades.offsets = [0.0, 0.25, 0.5, 0.75, 0.9]
	shades.colors = PackedColorArray(BROWNS)
	var ramp := GradientTexture1D.new()
	ramp.gradient = shades
	way.color_initial_ramp = ramp
	return way


## Sends the waves out to `reach` metres during `seconds`.
func burst(reach: float, seconds: float) -> void:
	_litter.restart()
	for i in WAVES:
		var wave := _waves[i]
		var tween := create_tween()
		tween.tween_interval(maxf(seconds - FLIGHT * 0.5, 0.0) * i / WAVES)
		tween.tween_callback(wave.set_visible.bind(true))
		tween.tween_method(_grow.bind(wave, reach), 0.0, 1.0, FLIGHT)
		tween.tween_callback(wave.set_visible.bind(false))


func _grow(share: float, wave: MeshInstance3D, reach: float) -> void:
	var radius := lerpf(0.8, reach, 1.0 - pow(1.0 - share, 1.6))
	var height := lerpf(HEIGHT.x, HEIGHT.y, share)
	wave.scale = Vector3(radius, height, radius)
	wave.position.y = height * 0.5 - SUNK
	var air := wave.material_override as ShaderMaterial
	air.set_shader_parameter(&"strength", 1.0 - share)
	air.set_shader_parameter(&"radius", radius)
