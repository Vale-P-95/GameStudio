# PROTOTYPE - NOT FOR PRODUCTION
## The broad colour patches of a land (`patches` block of its dressing file), handed to every
## material that includes ground_patches.gdshaderinc: ground and grass must read the same values.
class_name GroundPatches
extends RefCounted

const NOISE_SIDE := 256

static var _noise: ImageTexture


## Shader values of a `patches` block. An empty block turns the patches off.
static func values(spec: Dictionary) -> Dictionary:
	if spec.is_empty():
		return {"patch_strength": 0.0, "patch_noise_tex": noise_texture()}
	return {
		"patch_noise_tex": noise_texture(),
		"patch_gold": _colour(spec["gold"]),
		"patch_olive": _colour(spec["olive"]),
		"patch_sienna": _colour(spec["sienna"]),
		"patch_metres": float(spec.get("metres", 70.0)),
		"patch_strength": float(spec.get("strength", 1.0)),
		"patch_saturation": float(spec.get("saturation", 1.0)),
		"zone_strength": float(spec.get("zone_strength", 1.0)),
		"bare_color": Color(spec.get("bare_color", "#9A6A48")),
		"bare_strength": float(spec.get("bare", 0.0)),
	}


## Random values the shaders blend into washes: one texel per step of the noise.
static func noise_texture() -> ImageTexture:
	if _noise == null:
		var rng := RandomNumberGenerator.new()
		rng.seed = 41
		var bytes := PackedByteArray()
		bytes.resize(NOISE_SIDE * NOISE_SIDE)
		for i in bytes.size():
			bytes[i] = rng.randi_range(0, 255)
		var image := Image.create_from_data(NOISE_SIDE, NOISE_SIDE, false, Image.FORMAT_R8, bytes)
		_noise = ImageTexture.create_from_image(image)
	return _noise


static func apply(material: ShaderMaterial, spec: Dictionary) -> void:
	var found := values(spec)
	for key: String in found:
		material.set_shader_parameter(key, found[key])


## Multipliers may pass 1, so they are written as three numbers and not as a hex colour.
static func _colour(numbers: Array) -> Color:
	return Color(float(numbers[0]), float(numbers[1]), float(numbers[2]))
