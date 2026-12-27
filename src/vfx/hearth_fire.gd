class_name HearthFire
extends Node3D
## The one fire of the game: flames with a body, sparks, thin smoke and hot air, driven by one
## strength value that breathes like real wood burning. Reusable for hearths, ovens, forges,
## braziers and campfires. Where the place has no wood or coals of its own, [member bed] lays them;
## a fire that is not [member lit] shows what it left, ash and half burnt logs.
##
## Read [member level] to make lights and shadows follow the flames. The value depends only on
## [member noise_seed] and on time, so tests and replays always get the same fire.

## What lies under the flames.
enum Bed { NONE, WOOD, COALS }

const FLAME_SHADER := preload("res://assets/art/shaders/hearth_flame.gdshader")
const SMOKE_SHADER := preload("res://assets/art/shaders/hearth_smoke.gdshader")
const HAZE_SHADER := preload("res://assets/art/shaders/hearth_haze.gdshader")
const SPARK_SHADER := preload("res://assets/art/shaders/vfx_spark.gdshader")
const FLOW_NOISE := preload(
	"res://assets/art/3d/environments/hollow_plains/interiors/interior_wear_noise.png"
)
const FIRE_NOISE := preload("res://assets/art/textures/vfx/fire_noise.png")
const BED_SHADER := preload("res://assets/art/shaders/fire_bed.gdshader")
const BED_DIR := "res://assets/art/3d/props/fire_beds/"
const BED_MODELS: Array[String] = ["fire_bed_cold", "fire_bed_wood", "fire_bed_coals"]
## How much wider and taller than the flames their box is; the same numbers are in the shader.
const FLAME_ROOM := Vector3(1.5, 1.45, 1.5)
## The flames are taller than the nominal height: the tips come and go above it.
const FLAME_RISE := 1.25
## A fire nobody sees looks for the camera this often (s).
const LOOK_AGAIN := 0.25
## Its light is gone at this distance (m), when it follows [member seen_from].
const LIGHT_SEEN_FROM := 45.0
## Its light hangs this much over the flames (m): closer it would bleach the bed.
const LIGHT_ABOVE := 0.15

static var _shared_flame: ArrayMesh
static var _shared_beds: Dictionary[int, Mesh] = {}
static var _bed_material: ShaderMaterial

## Width and height of the flames (m).
@export var size := Vector2(0.8, 0.6)
## Depth of the bed of coals (m).
@export var depth := 0.3
## False for a hearth left cold: only the bed, with ash and half burnt logs.
@export var lit := true
@export var bed := Bed.NONE
## Width and depth of the bed (m); 0 takes them from the flames.
@export var bed_size := Vector2.ZERO
@export var with_sparks := true
@export var with_smoke := true
## Costs a copy of the screen: turn it off on the low quality preset.
@export var with_haze := true
## Adds its own light. Leave it off when the place already has one that follows [member level].
@export var with_light := false
@export var light_color := Color("ffb070")
@export var light_energy := 2.0
@export var light_range := 6.0
## How far in front of the fire its light hangs (m): out of the mouth of an oven.
@export var light_ahead := 0.0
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
var _flame: MeshInstance3D
var _bed: MeshInstance3D
## Size of the box of the flames (m).
var _box := Vector3.ONE
var _look_again := 0.0
## Share of their size the flames show, by the distance of the camera.
var _shown := 1.0
var _light: OmniLight3D


func _ready() -> void:
	if seed_from_place:
		noise_seed = 1 + absi(roundi(global_position.x * 7.0 + global_position.z * 13.0)) % 997
	_time = float(noise_seed) * 13.7
	if bed != Bed.NONE or not lit:
		_build_bed()
	if lit:
		_build_flame()
		_build_air()
	if with_light and lit:
		_build_light()
	if seen_from > 0.0:
		for part in find_children("*", "GeometryInstance3D", true, false):
			(part as GeometryInstance3D).visibility_range_end = seen_from
	set_process(lit)
	if lit:
		_process(0.0)


func _process(delta: float) -> void:
	_time += delta
	_look_again -= delta
	if _shown > 0.0 or _look_again <= 0.0:
		_look_again = LOOK_AGAIN
		_fade_far()
	if _shown <= 0.0 and _light == null:
		return
	level = level_at(_time, noise_seed)
	if _shown > 0.0:
		_flame.set_instance_shader_parameter(&"level", level)
		if _bed != null:
			_bed.set_instance_shader_parameter(&"level", level)
	if _light != null:
		_light.light_energy = light_energy * level
		_light.position = (
			Vector3(0.0, size.y + LIGHT_ABOVE, light_ahead) + sway_at(_time, noise_seed)
		)


## Gives its own light the colour, strength and reach a layout asks for, also after it is lit.
func shine(color: Color, energy: float, reach: float) -> void:
	light_color = color
	light_energy = energy
	light_range = reach
	if _light != null:
		_light.light_color = color
		_light.omni_range = reach


## The flames sink into the logs before the distance where they are no longer drawn.
func _fade_far() -> void:
	if seen_from <= 0.0 or _flame == null:
		return
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	# DrawDistance may have moved it farther.
	var gone := _flame.visibility_range_end
	var shown := shown_from(camera.global_position.distance_to(global_position), gone)
	if shown == _shown:
		return
	_shown = shown
	_flame.scale = _box * maxf(shown, 0.001)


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


func _build_flame() -> void:
	var extent := Vector3(size.x, size.y * FLAME_RISE, maxf(depth, size.x * 0.6))
	_box = extent * FLAME_ROOM
	_flame = MeshInstance3D.new()
	_flame.name = "Flame"
	_flame.mesh = _flame_mesh()
	_flame.scale = _box
	_flame.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_flame.set_instance_shader_parameter(&"seed", fposmod(float(noise_seed) * 0.713, 61.0))
	_flame.set_instance_shader_parameter(&"extent", extent)
	add_child(_flame)


## A box of one metre standing on its foot, with the flame material: every fire shares it.
static func _flame_mesh() -> Mesh:
	if _shared_flame != null:
		return _shared_flame
	var material := ShaderMaterial.new()
	material.shader = FLAME_SHADER
	material.set_shader_parameter(&"fire_noise", FIRE_NOISE)
	material.render_priority = 2
	var tool := SurfaceTool.new()
	tool.append_from(BoxMesh.new(), 0, Transform3D(Basis.IDENTITY, Vector3(0.0, 0.5, 0.0)))
	_shared_flame = tool.commit()
	_shared_flame.surface_set_material(0, material)
	return _shared_flame


func _build_bed() -> void:
	var wide := bed_size
	if wide == Vector2.ZERO:
		wide = Vector2(size.x * 1.15, maxf(depth, size.x * 0.6) * 1.15)
	_bed = MeshInstance3D.new()
	_bed.name = "Bed"
	_bed.mesh = bed_mesh(bed if lit else Bed.NONE)
	_bed.scale = Vector3(wide.x, (wide.x + wide.y) * 0.5, wide.y)
	_bed.set_instance_shader_parameter(&"level", 1.0 if lit else 0.0)
	add_child(_bed)


## The model of a bed with its material; Bed.NONE is the hearth gone cold.
static func bed_mesh(kind: Bed) -> Mesh:
	if _shared_beds.has(kind):
		return _shared_beds[kind]
	var mesh := LandDressing.mesh_from_scene("%s%s.glb" % [BED_DIR, BED_MODELS[kind]])
	if mesh == null:
		push_warning("HearthFire: no model %s" % BED_MODELS[kind])
		return null
	mesh = mesh.duplicate() as Mesh
	if _bed_material == null:
		_bed_material = ShaderMaterial.new()
		_bed_material.shader = BED_SHADER
		_bed_material.set_shader_parameter(&"fire_noise", FIRE_NOISE)
		for map: String in ["albedo", "normal"]:
			var image := load("%sfire_bed_%s.png" % [BED_DIR, map]) as Texture2D
			_bed_material.set_shader_parameter("%s_atlas" % map, image)
	for surface in mesh.get_surface_count():
		mesh.surface_set_material(surface, _bed_material)
	_shared_beds[kind] = mesh
	return mesh


func _build_air() -> void:
	if with_haze:
		_build_haze()
	if with_smoke:
		_build_smoke()
	if with_sparks:
		_build_sparks()


func _build_light() -> void:
	_light = OmniLight3D.new()
	_light.light_color = light_color
	_light.omni_range = light_range
	_light.omni_attenuation = 1.35
	_light.shadow_enabled = light_shadows
	_light.light_specular = 0.15
	if seen_from > 0.0:
		_light.distance_fade_enabled = true
		_light.distance_fade_begin = minf(seen_from, LIGHT_SEEN_FROM) * 0.7
		_light.distance_fade_length = minf(seen_from, LIGHT_SEEN_FROM) * 0.3
	add_child(_light)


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
