# PROTOTYPE - NOT FOR PRODUCTION
class_name LightPathMath
extends RefCounted
## light_path_v2.gdshaderinc, line by line, for one colour channel. Used by the test and by any bake
## or tool that needs the same numbers as the shader. Change both files together.


static func path_chord(field: Vector4, to_light: Vector3) -> Vector2:
	var s: float = Vector3(field.x, field.y, field.z).dot(to_light)
	var h: float = sqrt(s * s + field.w * field.w)
	return Vector2(h + s, h - s)


## Four bytes (0..255) for a chord field, as `path_chord_unpack` wants them.
static func path_chord_pack(field: Vector4, reach: float) -> PackedByteArray:
	var out := PackedByteArray()
	for i in 3:
		var v: float = clampf(field[i] / reach, -1.0, 1.0)
		out.append(roundi((signf(v) * sqrt(absf(v)) * 0.5 + 0.5) * 254.0))
	out.append(roundi(sqrt(clampf(field.w / reach, 0.0, 1.0)) * 255.0))
	return out


static func path_chord_unpack(packed: Vector4, reach: float) -> Vector4:
	var v := Vector3(packed.x, packed.y, packed.z) * (255.0 / 127.0) - Vector3.ONE
	return Vector4(v.x * absf(v.x), v.y * absf(v.y), v.z * absf(v.z), packed.w * packed.w) * reach


## Scattered part of `path_glow` for one channel.
static func path_glow(chord: Vector2, element_albedo: float) -> float:
	var k: float = sqrt(1.0 - 0.9 * clampf(element_albedo, 0.0, 1.0))
	var deep: float = exp(-k * chord.x) * 2.5 / (1.0 + 1.5 * k)
	return maxf(deep - exp(-chord.x), 0.0) * (0.344 - 0.258 * exp(-0.57 * chord.y))


static func layer(pile: float, fall: float) -> float:
	var e: float = exp(-fall)
	var p2: float = pile * pile
	return (1.0 - p2) * e / (1.0 - p2 * e * e)


static func sheet_transmittance(paint: float, sx: float) -> float:
	var r: float = clampf(paint, 0.005, 0.95)
	return layer(r, 0.5 * (1.0 / r - r) * sx)


static func sheet_reflectance(paint: float, sx: float) -> float:
	var r: float = clampf(paint, 0.005, 0.95)
	var e: float = exp(-(1.0 / r - r) * sx)
	return r * (1.0 - e) / (1.0 - r * r * e)


static func sheet_transmittance_seen(seen: float, sx: float) -> float:
	var r: float = clampf(seen, 0.005, 0.95)
	var x: float = 0.5 * (1.0 / r - r) * sx
	var thin: float = 2.2 / ((x * x + 2.2) * sx * sx)
	var a: float = maxf(0.5 * (1.0 / r + r - r * thin), 1.0005)
	var b: float = sqrt(a * a - 1.0)
	return minf(layer(a - b, b * sx), 1.0 - r)


static func body_transmittance(albedo: float, mfp: float, depth: float, half_width: float) -> float:
	var a: float = clampf(albedo, 0.0, 0.995)
	var inv: float = 1.0 / maxf(mfp, 1e-6)
	var k: float = minf((1.0 - a) * (1.25 - 0.5 * a), 1.0)
	var side: float = 1.24 / (inv * half_width)
	var thick: float = a * maxf(1.0 - 0.465 * side, 0.0)
	var dive: float = (1.0 - exp(-depth * inv)) * (0.25 + 0.18 * k) * minf(6.5 * a, 1.0)
	return layer(thick, sqrt(k * k + side * side) * depth * inv) * (1.0 + dive)


static func wrap_from_radius(albedo: float, mfp: float, radius: float) -> float:
	return (2.0 + 0.8 * albedo) * mfp / radius


static func wrapped_cosine(facing: float, wrap: float) -> float:
	var norm: float = 4.0 * wrap if wrap >= 1.0 else (1.0 + wrap) * (1.0 + wrap)
	return maxf(facing + wrap, 0.0) / norm
