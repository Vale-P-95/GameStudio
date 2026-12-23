## What a blow leaves in the air: a slash of light at the point of contact,
## debris of whatever was struck (fur, scales, shell, bark) and, for the
## heaviest, a ring along the ground. Pooled; purely visual (skill `game-feel`).
class_name ImpactFx
extends Node3D

const STAR := preload("res://src/vfx/impact_star.gdshader")
const RING := preload("res://src/vfx/impact_ring.gdshader")
const POOL_SIZE := 6
const STAR_LIFE := 0.24
const RING_LIFE := 0.55
## Per surface: debris colour from and to, chunk size (m), count, speed,
## gravity and whether the chunks are long (hairs, splinters) or flat.
const DEBRIS := {
	CreatureData.Surface.FLESH:
	[Color("#8a5a44"), Color("#3a241b"), Vector3(0.05, 0.05, 0.05), 10, 3.5, 12.0],
	CreatureData.Surface.FUR:
	[Color("#c9a878"), Color("#5a3f28"), Vector3(0.012, 0.16, 0.012), 26, 2.6, 3.0],
	CreatureData.Surface.SCALES:
	[Color("#b9cf8f"), Color("#3f5a3a"), Vector3(0.11, 0.14, 0.02), 20, 4.5, 11.0],
	CreatureData.Surface.SHELL:
	[Color("#eadfbe"), Color("#7d6f4a"), Vector3(0.11, 0.09, 0.022), 20, 5.0, 14.0],
	CreatureData.Surface.BARK:
	[Color("#a9774a"), Color("#4a2f1c"), Vector3(0.035, 0.2, 0.025), 18, 4.0, 10.0],
}

var _stars: Array[MeshInstance3D] = []
var _rings: Array[MeshInstance3D] = []
var _ages: Dictionary[MeshInstance3D, float] = {}
var _lives: Dictionary[MeshInstance3D, float] = {}
var _debris: Dictionary[int, Array] = {}
var _next: Dictionary[String, int] = {}


func _ready() -> void:
	top_level = true
	for i in POOL_SIZE:
		_stars.append(_quad(STAR, QuadMesh.FACE_Z))
		_rings.append(_quad(RING, QuadMesh.FACE_Y))


## Scales and fades the live marks. Hit-stop slows them too, so the slash
## hangs on the screen while the blow is held.
func _process(delta: float) -> void:
	for mark: MeshInstance3D in _ages.keys():
		_ages[mark] += delta
		var age := _ages[mark] / _lives[mark]
		if age >= 1.0:
			mark.visible = false
			_ages.erase(mark)
			continue
		(mark.material_override as ShaderMaterial).set_shader_parameter(&"age", age)


## The slash at `at`, `size` metres across, tilted by `angle` radians.
func star(at: Vector3, size: float, angle: float, tint: Color, rays := 1.0) -> void:
	var mark := _take(_stars, "star")
	if mark == null:
		return
	var material := mark.material_override as ShaderMaterial
	material.set_shader_parameter(&"tint", tint)
	material.set_shader_parameter(&"angle", angle)
	material.set_shader_parameter(&"rays", rays)
	_show(mark, at, size, STAR_LIFE)


## A dust ring on the ground at `at`, `size` metres across.
func ring(at: Vector3, size: float) -> void:
	var mark := _take(_rings, "ring")
	if mark != null:
		_show(mark, at + Vector3.UP * 0.06, size, RING_LIFE)


## Chunks of `surface` thrown from `at`, mostly along `direction`.
func debris(at: Vector3, direction: Vector3, surface: CreatureData.Surface, amount := 1.0) -> void:
	if not _debris.has(surface):
		_debris[surface] = _make_debris(surface)
	var pool: Array = _debris[surface]
	var key := "debris%d" % surface
	var index: int = _next.get(key, 0)
	_next[key] = (index + 1) % pool.size()
	var emitter: GPUParticles3D = pool[index]
	emitter.global_position = at
	var process := emitter.process_material as ParticleProcessMaterial
	process.direction = (direction + Vector3.UP * 0.7).normalized()
	emitter.amount_ratio = clampf(amount, 0.1, 1.0)
	emitter.restart()


## Marks on screen right now, for tests.
func live_marks() -> int:
	return _ages.size()


func _show(mark: MeshInstance3D, at: Vector3, size: float, life: float) -> void:
	mark.global_position = at
	mark.scale = Vector3.ONE * size
	mark.visible = true
	_ages[mark] = 0.0
	_lives[mark] = life
	(mark.material_override as ShaderMaterial).set_shader_parameter(&"age", 0.0)


func _take(pool: Array[MeshInstance3D], key: String) -> MeshInstance3D:
	if pool.is_empty():
		return null
	var index: int = _next.get(key, 0)
	_next[key] = (index + 1) % pool.size()
	return pool[index]


func _quad(shader: Shader, facing: QuadMesh.Orientation) -> MeshInstance3D:
	var mesh := QuadMesh.new()
	mesh.orientation = facing
	var material := ShaderMaterial.new()
	material.shader = shader
	material.render_priority = 2
	var out := MeshInstance3D.new()
	out.mesh = mesh
	out.material_override = material
	out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	out.visible = false
	add_child(out)
	return out


func _make_debris(surface: CreatureData.Surface) -> Array:
	var spec: Array = DEBRIS[surface]
	var chunk := PrismMesh.new()
	chunk.size = spec[2]
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.roughness = 0.55 if surface == CreatureData.Surface.SHELL else 0.9
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	chunk.material = paint
	var gradient := Gradient.new()
	gradient.set_color(0, spec[0])
	gradient.set_color(1, spec[1])
	var ramp := GradientTexture1D.new()
	ramp.gradient = gradient
	var shrink := Curve.new()
	shrink.add_point(Vector2(0.0, 1.0))
	shrink.add_point(Vector2(0.7, 0.9))
	shrink.add_point(Vector2(1.0, 0.0))
	var shrink_texture := CurveTexture.new()
	shrink_texture.curve = shrink
	var pool: Array = []
	for i in 3:
		var process := ParticleProcessMaterial.new()
		process.spread = 55.0
		process.initial_velocity_min = spec[4] * 0.5
		process.initial_velocity_max = spec[4]
		process.gravity = Vector3(0.0, -spec[5], 0.0)
		process.damping_min = 1.0
		process.damping_max = 3.0
		process.angle_min = -180.0
		process.angle_max = 180.0
		process.angular_velocity_min = -540.0
		process.angular_velocity_max = 540.0
		process.particle_flag_align_y = true
		process.scale_min = 0.6
		process.scale_max = 1.5
		process.scale_curve = shrink_texture
		process.color_initial_ramp = ramp
		var emitter := GPUParticles3D.new()
		emitter.amount = spec[3]
		emitter.one_shot = true
		emitter.emitting = false
		emitter.explosiveness = 0.95
		emitter.lifetime = 0.75
		emitter.local_coords = false
		emitter.process_material = process
		emitter.draw_pass_1 = chunk
		add_child(emitter)
		pool.append(emitter)
	return pool
