## The flames of the candles of a room. They throw no light of their own: what they give the walls
## is worked out with the bounced light of the fire (CANDELE in tools/blender/narrows_porto).
class_name CandleFlames
extends MultiMeshInstance3D

const FLAME := preload("res://src/levels/narrows_porto/candle_flame.gdshader")
## A tallow flame at rest (m): width and height.
const SIZE := Vector2(0.0135, 0.044)

## The tip of each wick (its own space).
@export var wicks: PackedVector3Array = []
## The fire of the same room: it knows how far the eye is open.
@export var fire: RoomFire

var _material := ShaderMaterial.new()


func _ready() -> void:
	_material.shader = FLAME
	var drop := SphereMesh.new()
	drop.radial_segments = 12
	drop.rings = 12
	drop.radius = 0.5
	drop.height = 1.0
	drop.material = _material
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = drop
	multimesh.instance_count = wicks.size()
	for i in wicks.size():
		multimesh.set_instance_transform(i, on_the_wick(wicks[i], i))
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	visibility_range_end = 60.0


## Where the flame of candle `i` stands: its foot wraps the wick, none is as tall as another.
static func on_the_wick(wick: Vector3, i: int) -> Transform3D:
	var tall := SIZE.y * (0.9 + 0.2 * FlickerLight.value_noise(i * 3.7, 5))
	var scaled := Basis.from_scale(Vector3(SIZE.x, tall, SIZE.x))
	return Transform3D(scaled, wick + Vector3.UP * tall * 0.42)


func _process(_delta: float) -> void:
	if fire != null:
		_material.set_shader_parameter(&"brightness", RoomFire.FLAME_SEEN / fire.eye)
