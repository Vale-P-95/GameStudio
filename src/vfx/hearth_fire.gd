class_name HearthFire
extends Node3D
## A fire to look at: three layers of painted flames, sparks, thin smoke and hot air, driven by one
## strength value that breathes like real wood burning. Reusable for hearths, ovens, forges and
## campfires: the logs and the coals belong to the place, not to this node.
##
## Read [member level] to make lights and shadows follow the flames. The value depends only on
## [member noise_seed] and on time, so tests and replays always get the same fire.

const FLAME_SHADER := preload("res://assets/art/shaders/hearth_flame.gdshader")
const SMOKE_SHADER := preload("res://assets/art/shaders/hearth_smoke.gdshader")
const HAZE_SHADER := preload("res://assets/art/shaders/hearth_haze.gdshader")
const SPARK_SHADER := preload("res://assets/art/shaders/vfx_spark.gdshader")
const FLOW_NOISE := preload(
	"res://assets/art/3d/environments/hollow_plains/interiors/interior_wear_noise.png"
)

## Width and height of the flames (m).
@export var size := Vector2(0.8, 0.6)
## Depth of the bed of coals (m).
@export var depth := 0.3
@export var with_sparks := true
@export var with_smoke := true
## Costs a copy of the screen: turn it off on the low quality preset.
@export var with_haze := true
## Adds its own light. Leave it off when the place already has one that follows [member level].
@export var with_light := false
@export var light_color := Color("ffb070")
@export var light_energy := 2.0
@export var light_range := 6.0
## Shadows of its own light; out in the open they cost more than they show.
@export var light_shadows := true
## Beyond this the flames, sparks and smoke are not drawn (m); 0 draws them at any distance.
@export var seen_from := 0.0
@export var noise_seed := 1
## Takes the seed from the place instead, so that neighbouring fires do not burn in step.
@export var seed_from_place := false

## Strength of the fire right now, around 1.0.
var level := 1.0

var _time := 0.0
var _cards: Array[MeshInstance3D] = []
## Share of their size the flames show, by the distance of the camera.
var _shown := 1.0
var _light: OmniLight3D


func _ready() -> void:
	if seed_from_place:
		noise_seed = 1 + absi(roundi(global_position.x * 7.0 + global_position.z * 13.0)) % 997
	_time = float(noise_seed) * 13.7
	_build_flames()
	if with_haze:
		_build_haze()
	if with_smoke:
		_build_smoke()
	if with_sparks:
		_build_sparks()
	if with_light:
		_light = OmniLight3D.new()
		_light.light_color = light_color
		_light.omni_range = light_range
		_light.omni_attenuation = 1.35
		_light.shadow_enabled = light_shadows
		add_child(_light)
	if seen_from > 0.0:
		for part in find_children("*", "GeometryInstance3D", false, false):
			(part as GeometryInstance3D).visibility_range_end = seen_from
	_process(0.0)


func _process(delta: float) -> void:
	_time += delta
	level = level_at(_time, noise_seed)
	_fade_far()
	if _shown > 0.0:
		for card in _cards:
			card.set_instance_shader_parameter(&"level", level)
	if _light != null:
		_light.light_energy = light_energy * level
		_light.position = Vector3(0.0, size.y * 0.7, 0.0) + sway_at(_time, noise_seed)


## The flames sink into the logs before the distance where they are no longer drawn.
func _fade_far() -> void:
	if seen_from <= 0.0 or _cards.is_empty():
		return
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	# DrawDistance may have moved it farther.
	var gone := _cards[0].visibility_range_end
	var shown := shown_from(camera.global_position.distance_to(global_position), gone)
	if shown == _shown:
		return
	_shown = shown
	for card in _cards:
		card.scale = Vector3.ONE * maxf(shown, 0.001)


## Share of its size a flame shows `far` metres away, when at `gone` metres nothing is drawn.
static func shown_from(far: float, gone: float) -> float:
	return 1.0 - smoothstep(gone * DrawDistance.FADE_FROM, gone * 0.98, far)


## Strength of the fire at `time` seconds: a slow breath, tongues that rise and fall and the
## occasional dip when a log settles. Stays between 0.72 and 1.22.
static func level_at(time: float, salt: int) -> float:
	var breath := FlickerLight.value_noise(time * 0.55, salt)
	var tongue := FlickerLight.value_noise(time * 2.7, salt + 11)
	var crackle := FlickerLight.value_noise(time * 8.5, salt + 23)
	var dip := smoothstep(0.80, 0.98, FlickerLight.value_noise(time * 0.8, salt + 37))
	var value := 0.80 + breath * 0.18 + tongue * 0.16 + crackle * 0.08 - dip * 0.12
	return clampf(value, 0.72, 1.22)


## How far the bright heart of the fire has moved: enough to make the shadows dance.
static func sway_at(time: float, salt: int) -> Vector3:
	return Vector3(
		(FlickerLight.value_noise(time * 1.9, salt + 51) - 0.5) * 0.09,
		(FlickerLight.value_noise(time * 2.6, salt + 67) - 0.5) * 0.07,
		(FlickerLight.value_noise(time * 1.6, salt + 83) - 0.5) * 0.05
	)


func _build_flames() -> void:
	# Back to front: width, height, offset in depth, tongues, speed, energy.
	var layers: Array[Array] = [
		[1.12, 1.12, -0.32, 2.3, 0.80, 1.15],
		[0.95, 0.88, 0.02, 2.2, 1.00, 1.9],
		[0.74, 0.60, 0.34, 1.8, 1.25, 2.2],
	]
	for i in layers.size():
		var layer := layers[i]
		var material := ShaderMaterial.new()
		material.shader = FLAME_SHADER
		material.set_shader_parameter(&"tongues", float(layer[3]) * maxf(size.x / 0.8, 0.45))
		material.set_shader_parameter(&"speed", layer[4])
		material.set_shader_parameter(&"energy", layer[5])
		material.render_priority = 2 + i
		var quad := QuadMesh.new()
		quad.size = Vector2(size.x * float(layer[0]), size.y * float(layer[1]) * 1.35)
		quad.center_offset = Vector3(0.0, quad.size.y * 0.5, 0.0)
		quad.material = material
		var card := MeshInstance3D.new()
		card.name = "Flame%d" % i
		card.mesh = quad
		card.position.z = depth * float(layer[2])
		card.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		card.custom_aabb = AABB(
			Vector3(-size.x, -0.1, -size.x), Vector3(size.x * 2.0, size.y * 1.6, size.x * 2.0)
		)
		card.set_instance_shader_parameter(&"seed", float(noise_seed) * 0.713 + i * 1.37)
		add_child(card)
		_cards.append(card)


func _build_haze() -> void:
	var material := ShaderMaterial.new()
	material.shader = HAZE_SHADER
	material.set_shader_parameter(&"flow_noise", FLOW_NOISE)
	material.render_priority = 1
	var quad := QuadMesh.new()
	quad.size = Vector2(size.x * 1.2, size.y * 1.8)
	quad.center_offset = Vector3(0.0, size.y * 1.1, 0.0)
	quad.material = material
	var card := MeshInstance3D.new()
	card.name = "Haze"
	card.mesh = quad
	card.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(card)


func _build_smoke() -> void:
	var material := ShaderMaterial.new()
	material.shader = SMOKE_SHADER
	material.set_shader_parameter(&"flow_noise", FLOW_NOISE)
	material.render_priority = 5
	var process := _process_material(Vector3(size.x * 0.25, 0.02, depth * 0.2))
	process.initial_velocity_min = size.y * 0.35
	process.initial_velocity_max = size.y * 0.55
	process.spread = 6.0
	process.turbulence_enabled = true
	process.turbulence_noise_strength = 0.35
	process.turbulence_noise_scale = 2.2
	process.scale_min = 0.7
	process.scale_max = 1.2
	process.scale_curve = _ramp(0.45, 1.0)
	_particles("Smoke", 14, 3.6, size.y * 0.75, process, material, Vector2.ONE * size.x * 0.75)


func _build_sparks() -> void:
	var material := ShaderMaterial.new()
	material.shader = SPARK_SHADER
	material.render_priority = 6
	var process := _process_material(Vector3(size.x * 0.32, 0.02, depth * 0.4))
	process.initial_velocity_min = size.y * 0.8
	process.initial_velocity_max = size.y * 1.9
	process.spread = 16.0
	process.turbulence_enabled = true
	process.turbulence_noise_strength = 1.1
	process.turbulence_noise_scale = 1.6
	process.scale_min = 0.35
	process.scale_max = 1.0
	process.scale_curve = _ramp(1.0, 0.2)
	var sparks := _particles(
		"Sparks", 16, 1.7, size.y * 0.12, process, material, Vector2(0.022, 0.085)
	)
	sparks.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD_Y_TO_VELOCITY


func _process_material(extents: Vector3) -> ParticleProcessMaterial:
	var process := ParticleProcessMaterial.new()
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	process.emission_box_extents = extents
	process.direction = Vector3.UP
	process.gravity = Vector3(0.0, 0.12, 0.0)
	return process


func _particles(
	label: String,
	amount: int,
	lifetime: float,
	height: float,
	process: ParticleProcessMaterial,
	material: ShaderMaterial,
	card: Vector2
) -> GPUParticles3D:
	var quad := QuadMesh.new()
	quad.size = card
	quad.material = material
	var node := GPUParticles3D.new()
	node.name = label
	node.amount = amount
	node.lifetime = lifetime
	node.preprocess = lifetime
	node.randomness = 0.6
	node.position.y = height
	node.process_material = process
	node.draw_pass_1 = quad
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.visibility_aabb = AABB(Vector3(-1, -0.5, -1) * 1.5, Vector3(3, 3.5, 3))
	add_child(node)
	return node


func _ramp(from: float, to: float) -> CurveTexture:
	var curve := Curve.new()
	curve.add_point(Vector2(0.0, from))
	curve.add_point(Vector2(1.0, to))
	var texture := CurveTexture.new()
	texture.curve = curve
	return texture
