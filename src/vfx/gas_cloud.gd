## A thick cloud of gas or smoke with a readable edge: billows that fill a low dome and a denser
## ring on the ground where the cloud ends. It swells when it appears and thins out before
## `seconds` have passed. Only the look: who is inside is the business of its owner.
class_name GasCloud
extends Node3D

const PUFF_SHADER := preload("res://assets/art/shaders/gas_puff.gdshader")
## Seconds the cloud takes to swell and to thin out.
const SWELL_TIME := 0.7
const THIN_TIME := 1.8
## Seconds one puff lives.
const PUFF_LIFE := 6.0
## How many times the puffs would cover the floor of the cloud, and its edge, laid side by side.
const COVER := 2.0
const EDGE_COVER := 2.0

var _material: ShaderMaterial
var _seconds := 0.0
var _age := 0.0


## A cloud of `radius` and `height` metres that lasts `seconds`, `light` on top and `shade` below.
static func create(
	radius: float, height: float, seconds: float, light: Color, shade: Color, opacity := 0.5
) -> GasCloud:
	var cloud := GasCloud.new()
	cloud.name = "GasCloud"
	cloud._seconds = seconds
	cloud._material = ShaderMaterial.new()
	cloud._material.shader = PUFF_SHADER
	cloud._material.set_shader_parameter("light_color", light)
	cloud._material.set_shader_parameter("shade_color", shade)
	cloud._material.set_shader_parameter("opacity", opacity)
	cloud._material.set_shader_parameter("presence", 0.0)
	var puff := clampf(radius * 0.55, 1.2, 4.0)
	var inside := maxi(10, roundi(PI * radius * radius * COVER / (puff * puff)))
	cloud._add_puffs("Body", inside, 0.0, radius * 0.72, height * 0.5, puff)
	var rim := puff * 0.74
	var edge := maxi(12, roundi(TAU * radius * EDGE_COVER / rim))
	cloud._add_puffs("Edge", edge, radius * 0.78, radius * 0.92, height * 0.18, rim)
	return cloud


func _process(delta: float) -> void:
	_age += delta
	var presence := presence_at(_age, _seconds)
	_material.set_shader_parameter("presence", presence)
	scale = Vector3.ONE * lerpf(0.55, 1.0, smoothstep(0.0, SWELL_TIME, _age))


## How much of a cloud that lasts `seconds` is there at `age`, from 0 to 1.
static func presence_at(age: float, seconds: float) -> float:
	return smoothstep(0.0, SWELL_TIME, age) * smoothstep(0.0, THIN_TIME, seconds - age)


func _add_puffs(
	layer: String, amount: int, inner: float, outer: float, height: float, size: float
) -> void:
	var motion := ParticleProcessMaterial.new()
	motion.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	motion.emission_ring_axis = Vector3.UP
	motion.emission_ring_radius = outer
	motion.emission_ring_inner_radius = inner
	motion.emission_ring_height = height
	motion.direction = Vector3.UP
	motion.spread = 60.0
	motion.initial_velocity_min = 0.05
	motion.initial_velocity_max = 0.22
	motion.gravity = Vector3.ZERO
	motion.scale_min = 0.8
	motion.scale_max = 1.25
	var card := QuadMesh.new()
	card.size = Vector2.ONE * size
	card.material = _material
	var puffs := GPUParticles3D.new()
	puffs.name = layer
	puffs.amount = amount
	puffs.lifetime = PUFF_LIFE
	puffs.preprocess = PUFF_LIFE
	puffs.randomness = 0.4
	puffs.local_coords = true
	puffs.process_material = motion
	puffs.draw_pass_1 = card
	puffs.draw_order = GPUParticles3D.DRAW_ORDER_VIEW_DEPTH
	puffs.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	puffs.position.y = height * 0.5 + size * 0.08
	var reach := outer + size
	puffs.visibility_aabb = AABB(
		Vector3(-reach, -height - size, -reach), Vector3(reach, height + size, reach) * 2.0
	)
	add_child(puffs)
