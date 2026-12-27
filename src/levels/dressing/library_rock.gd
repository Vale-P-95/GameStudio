## Lays a rock of the 3D library over a painted stone (shaders that include
## library_rock.gdshaderinc): grain, breaks with depth and their own shadow, while the colours
## chosen for the land stay.
class_name LibraryRock
extends RefCounted

## How much of the blots painted on the vertices of a stone shows under a rock of the library.
const PAINTED_LIGHT := 0.35
const DIR := "res://assets/art/environments/library3d/"


## Dresses `paint` as `spec` asks: `library` names the rock, the other keys that begin with
## "library_" are uniforms of the include (metres, depth, grow, hue). Without `library` the
## stone keeps its paint alone.
static func wear(paint: ShaderMaterial, spec: Dictionary) -> void:
	if not spec.has("library"):
		return
	var drawing := DIR + String(spec["library"])
	paint.set_shader_parameter("library_albedo", load(drawing + "_albedo_height.webp"))
	paint.set_shader_parameter("library_normal", load(drawing + "_normal_rough.webp"))
	paint.set_shader_parameter("library_share", 1.0)
	paint.set_shader_parameter("painted_light", PAINTED_LIGHT)
	for key: String in spec:
		if key.begins_with("library_"):
			paint.set_shader_parameter(key, float(spec[key]))
