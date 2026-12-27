class_name GroundFoot
extends RefCounted
## Tells the surfaces of a land where the ground is, so that what stands on it takes earth, grime or
## snow at its foot (ground_foot.gdshaderinc). One height texture per land, no node and no mesh.
##   GroundFoot.lay(heights, metres, look)   # once the heightmap is final
##   GroundFoot.lift()                       # when the land goes away

## Values of `look`, the `foot` block of the dressing file: metres the heap climbs, how much of the
## surface it hides (0..1), how far a drift rounds the corner (0..1), the colour of the heap and the
## colour that multiplies the seam.
const DEFAULTS := {"climb": 0.35, "hide": 0.7, "round": 0.0, "color": "#5A4A34", "seam": "#8C8478"}

## Kept alive while the shaders read it.
static var _field: ImageTexture


## `heights` is the heightmap of the land (metres, one pixel per vertex), `metres` its side.
static func lay(heights: Image, metres: float, look: Dictionary) -> void:
	if heights == null or metres <= 0.0 or look.is_empty():
		lift()
		return
	_field = ImageTexture.create_from_image(field_of(heights))
	RenderingServer.global_shader_parameter_set(&"foot_field", _field.get_rid())
	RenderingServer.global_shader_parameter_set(
		&"foot_heaped", _linear(look.get("color", DEFAULTS["color"]))
	)
	RenderingServer.global_shader_parameter_set(
		&"foot_line", _linear(look.get("seam", DEFAULTS["seam"]))
	)
	RenderingServer.global_shader_parameter_set(&"foot_land", land_of(metres, look))


## No land: the surfaces are drawn as they were modelled.
static func lift() -> void:
	RenderingServer.global_shader_parameter_set(&"foot_land", Vector4.ZERO)
	RenderingServer.global_shader_parameter_set(&"foot_field", RID())
	_field = null


## The heights alone, in whole floats: half floats would step by 3 cm on the high terraces.
static func field_of(heights: Image) -> Image:
	var field := heights.duplicate() as Image
	field.clear_mipmaps()
	field.convert(Image.FORMAT_RF)
	return field


## The value of `foot_land` for a land of `metres` and a `look`.
static func land_of(metres: float, look: Dictionary) -> Vector4:
	return Vector4(
		metres,
		float(look.get("climb", DEFAULTS["climb"])),
		clampf(float(look.get("hide", DEFAULTS["hide"])), 0.0, 1.0),
		clampf(float(look.get("round", DEFAULTS["round"])), 0.0, 1.0)
	)


static func _linear(code: String) -> Vector3:
	var tone := Color(code).srgb_to_linear()
	return Vector3(tone.r, tone.g, tone.b)
