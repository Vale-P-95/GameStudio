# PROTOTYPE - NOT FOR PRODUCTION
## The living air of a land with a sheet of open water. The water of the game is transparent and
## leaves no mark in the depth: seen from the shore the air would run on to the bottom of the lake,
## and at sea on to the sky, and thicken under the water. Here the sheet is written in a copy of
## the depth, so the air stops where the eye does. One read and one write for each pixel.
##
## `attach.gd` makes it as if it stood in `aria/`: the effect looks for its shaders beside itself.
extends "../aria/living_air_effect.gd"

const SHEET := """
layout(set = 0, binding = 1) uniform sampler2D from;
layout(r32f, set = 0, binding = 2) uniform restrict writeonly image2D to;
layout(push_constant, std430) uniform Push { vec4 sheet; } push;  // level, middle x, z, half side
void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(at, imageSize(to)))) {
		return;
	}
	float depth = texelFetch(from, at, 0).r;
	vec3 v = view_ray((vec2(at) + 0.5) / u.sizes.xy, u.lens.xy);
	vec3 way = mat3(u.cam) * v;
	vec3 eye = u.cam[3].xyz;
	float over = eye.y - push.sheet.x;
	if (over > 0.0 && way.y < -1e-6) {
		float t = over / -way.y;
		vec2 off = abs(eye.xz + way.xz * t - push.sheet.yz);
		if (max(off.x, off.y) < push.sheet.w) {
			// Never zero: that would be the sky.
			depth = max(depth, max(u.lens.z / t - u.lens.w, 1e-9));
		}
	}
	imageStore(to, at, vec4(depth));
}
"""

## Level of the water, middle of the sheet (x, z) and half its side, in metres. Before `attach`.
var sheet := Vector4.ZERO
var _sheet_shader: RID
var _sheet_pipe: RID
var _covered: RID
var _covered_size := Vector2i.ZERO


func _draw(depth: RID, color: RID, screen: Vector2i) -> void:
	super(_over_water(depth, screen) if sheet.w > 0.0 else depth, color, screen)


func _over_water(depth: RID, screen: Vector2i) -> RID:
	if not _sheet_shader.is_valid():
		_sheet_shader = _kit.shader(_kit.text("air_data.glslinc") + SHEET)
		if not _sheet_shader.is_valid():
			sheet = Vector4.ZERO
			return depth
		_sheet_pipe = _kit.rd.compute_pipeline_create(_sheet_shader)
	if _covered_size != screen:
		_kit.drop(_covered)
		var size := Vector3i(screen.x, screen.y, 1)
		_covered = _kit.texture(RenderingDevice.DATA_FORMAT_R32_SFLOAT, size)
		_covered_size = screen
	var parts: Array[RDUniform] = [
		Kit.single(RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, 0, _buffer),
		Kit.sampled(1, _sharp, depth),
		Kit.image(2, _covered),
	]
	var push := PackedFloat32Array([sheet.x, sheet.y, sheet.z, sheet.w]).to_byte_array()
	_kit.run(_sheet_shader, _sheet_pipe, parts, screen, push)
	return _covered


func _release() -> void:
	super()
	_sheet_shader = RID()
	_covered = RID()
	_covered_size = Vector2i.ZERO
