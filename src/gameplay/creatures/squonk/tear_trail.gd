## The trail of tears that gives the squonk away: small wet spots left on the ground where
## it walked, which dry after a while. The oldest is used again when they run out.
class_name TearTrail
extends MultiMeshInstance3D

const DROP_SHADER: Shader = preload("tear_drop.gdshader")
const DROPS := 48
## Ground covered between two spots, metres, and how far to the sides they fall.
const EVERY := 0.17
const ASIDE := 0.07
const RADIUS := Vector2(0.014, 0.03)
const LIFT := 0.008

var _look := ShaderMaterial.new()
var _next := 0
var _now := 0.0
var _covered := 0.0
var _last := Vector3.INF
var _rng := RandomNumberGenerator.new()


func _init() -> void:
	top_level = true
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var disc := PlaneMesh.new()
	disc.size = Vector2(2.0, 2.0)
	_look.shader = DROP_SHADER
	disc.material = _look
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_custom_data = true
	multimesh.mesh = disc
	multimesh.instance_count = DROPS
	multimesh.visible_instance_count = 0
	_rng.seed = 7


func _process(delta: float) -> void:
	_now += delta
	_look.set_shader_parameter(&"now", _now)


## Spots now on the ground, dry ones included.
func count() -> int:
	return multimesh.visible_instance_count


## Follows the one who weeps: `height_at` (x, z -> y) lays each spot on the ground.
func follow(at: Vector3, height_at: Callable) -> void:
	if _last.is_finite():
		_covered += Vector2(at.x - _last.x, at.z - _last.z).length()
	_last = at
	if _covered >= EVERY:
		_covered = 0.0
		_spill(at, height_at)


## Forgets where it was: the next spot falls from a new place.
func lift() -> void:
	_last = Vector3.INF


func _spill(near: Vector3, height_at: Callable) -> void:
	var x := near.x + _rng.randf_range(-ASIDE, ASIDE)
	var z := near.z + _rng.randf_range(-ASIDE, ASIDE)
	var y: float = height_at.call(x, z)
	var up := ground_normal(Vector3(x, y, z), height_at)
	var along := up.cross(Vector3.FORWARD.rotated(Vector3.UP, _rng.randf() * TAU)).normalized()
	var size := _rng.randf_range(RADIUS.x, RADIUS.y)
	var lie := Basis(along, up, along.cross(up)).scaled_local(Vector3.ONE * size)
	multimesh.set_instance_transform(_next, Transform3D(lie, Vector3(x, y + LIFT, z)))
	multimesh.set_instance_custom_data(_next, Color(_now, 0.0, 0.0))
	multimesh.visible_instance_count = maxi(multimesh.visible_instance_count, _next + 1)
	_next = (_next + 1) % DROPS
	custom_aabb = AABB(near - Vector3.ONE * 12.0, Vector3.ONE * 24.0)


## The way up of the ground at a place, from its heights a step to each side.
static func ground_normal(at: Vector3, height_at: Callable) -> Vector3:
	var step := 0.12
	var east: float = height_at.call(at.x + step, at.z) - height_at.call(at.x - step, at.z)
	var south: float = height_at.call(at.x, at.z + step) - height_at.call(at.x, at.z - step)
	return Vector3(-east, step * 2.0, -south).normalized()
