## Water thrown up where something breaks the surface: drops that fly and fall, and for a hard blow
## torn sheets of water too. One node for a whole land: it keeps its particles and throws them where
## `burst` says, so a step makes nothing new.
class_name WaterSplash
extends Node3D

const SHADER := preload("res://assets/art/shaders/water_drops.gdshader")
## Particles kept ready.
const DROPS := 360
const SHEETS := 40
## Seconds they last: a drop thrown up at 3 m/s is back in the water after 0.6.
const DROP_LIFE := 0.75
const SHEET_LIFE := 0.34
## Drops and sheets of a blow of strength 1.
const DROPS_EACH := 34
const SHEETS_EACH := 5
## Under this strength there are only drops.
const SHEET_FROM := 0.45

var _drops: GPUParticles3D
var _sheets: GPUParticles3D
var _chance := RandomNumberGenerator.new()


## Builds the two sets of particles; `lace` is the texture of the foam of this water.
func build(lace: Texture2D) -> void:
	_chance.seed = 7
	_drops = _make(DROPS, DROP_LIFE, Vector2(0.014, 0.034), null)
	_sheets = _make(SHEETS, SHEET_LIFE, Vector2(0.24, 0.32), lace)


## Throws water up at `at`, on the surface. `strength`: 0.2 a slow step, 1 a running one. `going` is
## how what struck the water moves (m/s): most of the water goes that way.
func burst(at: Vector3, strength: float, going: Vector3) -> void:
	if _drops == null or strength <= 0.0:
		return
	var flat := Vector3(going.x, 0.0, going.z)
	for i in ceili(DROPS_EACH * strength):
		var way := _thrown(strength, flat)
		var from := at + Vector3(way.x, 0.0, way.z).limit_length(0.09)
		_throw(_drops, from, way, _chance.randf_range(0.45, 1.25))
	if strength < SHEET_FROM:
		return
	for i in ceili(SHEETS_EACH * strength):
		var way := _thrown(strength, flat) * Vector3(0.7, 0.55, 0.7)
		_throw(_sheets, at + Vector3.UP * 0.05, way, _chance.randf_range(0.5, 1.0) * strength)


## Speed of one drop: a crown that leans the way of the foot.
func _thrown(strength: float, flat: Vector3) -> Vector3:
	var turn := _chance.randf() * TAU
	var wide := _chance.randf_range(0.25, 1.1) * (0.5 + strength * 0.7)
	var up := _chance.randf_range(0.6, 1.0) * (0.9 + strength * 1.7)
	# A few drops go much higher than the rest.
	up *= 1.0 + 0.55 * pow(_chance.randf(), 6.0)
	return Vector3(cos(turn) * wide, up, sin(turn) * wide) + flat * 0.32


func _throw(into: GPUParticles3D, from: Vector3, way: Vector3, size: float) -> void:
	var flags := (
		GPUParticles3D.EMIT_FLAG_POSITION
		| GPUParticles3D.EMIT_FLAG_ROTATION_SCALE
		| GPUParticles3D.EMIT_FLAG_VELOCITY
	)
	var place := Transform3D(Basis.from_scale(Vector3.ONE * size), from)
	into.emit_particle(place, way, Color.WHITE, Color.WHITE, flags)


func _make(amount: int, life: float, size: Vector2, lace: Texture2D) -> GPUParticles3D:
	var look := ShaderMaterial.new()
	look.shader = SHADER
	look.set_shader_parameter(&"sheet", 0.0 if lace == null else 1.0)
	look.set_shader_parameter(&"lace", lace)
	# Over the water, which writes its own depth: what falls under it is hidden.
	look.render_priority = 1
	var card := QuadMesh.new()
	card.size = size
	card.material = look
	var motion := ParticleProcessMaterial.new()
	motion.gravity = Vector3.DOWN * 9.8
	motion.damping_min = 0.4
	motion.damping_max = 1.2
	var out := GPUParticles3D.new()
	out.amount = amount
	out.lifetime = life
	out.emitting = false
	out.local_coords = false
	out.process_material = motion
	out.draw_pass_1 = card
	out.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD_Y_TO_VELOCITY
	out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	out.custom_aabb = AABB(Vector3.ONE * -200.0, Vector3.ONE * 400.0)
	add_child(out)
	return out
