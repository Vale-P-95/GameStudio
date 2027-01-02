## Sand thrown by feet: dry grains that fly and fall, damp sand in a few crumbs. One node for a
## whole beach, with its particles always ready: a step makes nothing new.
class_name SandSpray
extends Node3D

const SHADER := preload("res://assets/art/shaders/sand_grains.gdshader")
const FLIGHT := preload("res://assets/art/shaders/sand_flight.gdshader")
## Particles kept ready, and the seconds each lasts.
const GRAINS := 800
const LIFE := 0.5
const SIZE := 0.006
## Grains of a foot that pushes off with all its strength.
const MOST := 120
## Tone of the sand in the air, dry and damp.
const DRY := Color(0.42, 0.36, 0.28)
const DAMP := Color(0.19, 0.165, 0.135)

var _grains: GPUParticles3D
var _chance := RandomNumberGenerator.new()


func _ready() -> void:
	_chance.seed = 11
	var look := ShaderMaterial.new()
	look.shader = SHADER
	var card := QuadMesh.new()
	card.size = Vector2.ONE * SIZE
	card.material = look
	var motion := ShaderMaterial.new()
	motion.shader = FLIGHT
	_grains = GPUParticles3D.new()
	_grains.amount = GRAINS
	_grains.lifetime = LIFE
	_grains.emitting = false
	_grains.local_coords = false
	_grains.process_material = motion
	_grains.draw_pass_1 = card
	_grains.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD
	_grains.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_grains.custom_aabb = AABB(Vector3.ONE * -200.0, Vector3.ONE * 400.0)
	add_child(_grains)
	# One grain out of sight, so that the first step finds the grains already built.
	_throw(Vector3.DOWN * 60.0, Vector3.ZERO, 0.0, -100.0)


## How many grains a foot throws: `strength` 0..1, `damp` 0 dry to 1 wet. Pure.
static func count_of(strength: float, damp: float) -> int:
	return roundi(MOST * clampf(strength, 0.0, 1.0) * lerpf(1.0, 0.12, clampf(damp, 0.0, 1.0)))


## A foot leaves the ground at `at`, moving along `going` (m/s), toes along `way` (x, z). Part of
## the sand is thrown back by the push, part rides up on the boot and falls off it.
func kick(at: Vector3, going: Vector3, way: Vector2, strength: float, damp: float) -> void:
	var back := -Vector3(way.x, 0.0, way.y)
	for i in count_of(strength, damp):
		var aside := Vector3(_spread(), 0.0, _spread())
		var speed: Vector3
		if i % 5 < 2:
			speed = back * _chance.randf_range(0.3, 1.9) * (0.4 + strength)
			speed.y = _chance.randf_range(0.5, 1.7) * (0.5 + 0.7 * strength)
		else:
			speed = going * _chance.randf_range(0.1, 0.45)
			speed.y = absf(speed.y) + _chance.randf_range(0.2, 1.1)
		_throw(at + aside * 0.055 + Vector3.UP * 0.012, speed + aside * 0.45, damp, at.y)


## A foot or a body comes down hard at `at`: a low ring of sand goes out all round.
func thud(at: Vector3, strength: float, damp: float) -> void:
	for i in count_of(strength * 0.8, damp):
		var turn := _chance.randf() * TAU
		var out := Vector3(cos(turn), 0.0, sin(turn))
		var speed := out * _chance.randf_range(0.4, 1.5) * (0.5 + strength)
		speed.y = _chance.randf_range(0.3, 1.2) * (0.5 + strength)
		_throw(at + out * 0.08 + Vector3.UP * 0.01, speed, damp, at.y)


func _spread() -> float:
	return _chance.randf_range(-1.0, 1.0)


func _throw(from: Vector3, way: Vector3, damp: float, ground: float) -> void:
	# Most are fine, a few are crumbs; damp sand sticks in larger ones.
	var size := _chance.randf_range(0.45, 0.9) + 1.3 * pow(_chance.randf(), 7.0) + damp * 0.8
	var tone := DRY.lerp(DAMP, damp) * _chance.randf_range(0.75, 1.25)
	tone.a = 1.0
	_grains.emit_particle(
		Transform3D(Basis.from_scale(Vector3.ONE * size), from),
		way,
		tone,
		Color(ground, 0.0, 0.0, 0.0),
		(
			GPUParticles3D.EMIT_FLAG_POSITION
			| GPUParticles3D.EMIT_FLAG_ROTATION_SCALE
			| GPUParticles3D.EMIT_FLAG_VELOCITY
			| GPUParticles3D.EMIT_FLAG_COLOR
			| GPUParticles3D.EMIT_FLAG_CUSTOM
		)
	)
