## The living air over a picture kept still, for tuning without a graphics card. A land costs ten
## seconds a frame in software and the air less than one: `keep` copies what the air reads from the
## engine (colours, depth, shadow map) and from then on nothing else has to be drawn.
##
## A tool of `scatti.gd`, never for the game. It leans on private parts of LivingAirEffect.
extends "../aria/living_air_effect.gd"

const COPY := """
layout(set = 0, binding = 0) uniform sampler2D from;
layout(%s, set = 0, binding = 1) uniform restrict writeonly image2D to;
void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (all(lessThan(at, imageSize(to)))) {
		imageStore(to, at, texelFetch(from, at, 0));
	}
}
"""
const WIDE := RenderingDevice.DATA_FORMAT_R32G32B32A32_SFLOAT
const LONE := RenderingDevice.DATA_FORMAT_R32_SFLOAT

## True from the frame in which the pieces are copied until `thaw`.
var frozen := false
var _wanted := false
var _kept: Array[RID] = []
var _copiers: Array[RID] = []


## Asks for the copies; ready once `frozen` is true.
func keep() -> void:
	_wanted = true


## Back to the living scene.
func thaw() -> void:
	if frozen and _atlas != null:
		# The shadow map in use was our copy: the true one has to be found again.
		_atlas.atlas = RID()
	frozen = false
	_wanted = false


func _has_atlas() -> bool:
	return frozen or super()


func _draw(depth: RID, color: RID, screen: Vector2i) -> void:
	if _copiers.is_empty():
		for format: String in ["rgba32f", "r32f", "rgba16f"]:
			var shader := _kit.shader(COPY % format)
			_copiers.append(shader)
			_copiers.append(_kit.rd.compute_pipeline_create(shader))
	if _wanted and super._has_atlas():
		_wanted = false
		for rid in _kept:
			_kit.drop(rid)
		var side := _kit.rd.texture_get_format(_atlas.atlas).width
		_kept = [_copy(color, screen, WIDE, 0), _copy(depth, screen, LONE, 1)]
		_kept.append(_copy(_atlas.atlas, Vector2i.ONE * side, LONE, 1))
		_atlas.atlas = _kept[2]
		frozen = true
		_tell()
	if not frozen:
		super(depth, color, screen)
		return
	_atlas.atlas = _kept[2]
	_pour(_kept[0], color, screen, 2)
	super(_kept[1], color, screen)


## What was copied, in short: a depth that is all zero means that the engine gave none.
func _tell() -> void:
	var depths := _kit.rd.texture_get_data(_kept[1], 0).to_float32_array()
	var seen := 0
	var most := 0.0
	for depth in depths:
		seen += int(depth > 0.0)
		most = maxf(most, depth)
	print("fermo: %.0f%% coperto, vicino %.4f" % [100.0 * seen / depths.size(), most])


func _copy(from: RID, size: Vector2i, format: RenderingDevice.DataFormat, way: int) -> RID:
	var extra := RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
	var made := _kit.texture(format, Vector3i(size.x, size.y, 1), PackedByteArray(), extra)
	_pour(from, made, size, way)
	return made


func _pour(from: RID, to: RID, size: Vector2i, way: int) -> void:
	var parts: Array[RDUniform] = [Kit.sampled(0, _sharp, from), Kit.image(1, to)]
	_kit.run(_copiers[way * 2], _copiers[way * 2 + 1], parts, size)


func _release() -> void:
	super()
	_kept.clear()
	_copiers.clear()
	thaw()
