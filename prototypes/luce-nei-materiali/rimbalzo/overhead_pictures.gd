# PROTOTYPE - NOT FOR PRODUCTION
## The other way to make the map, kept for the comparison: cameras above the land that draw
## stand-ins of the things. Each stand-in shows its height or its colour, on a layer of its own.
##
## The stand-ins take no light, and the lights skip their layers: otherwise the engine would draw
## the shadows of the whole land again for these cameras.
class_name OverheadPictures
extends Node

const GROUND_LAYER := 1 << 18
const THING_LAYER := 1 << 19
const TOP := 64.0

var views: Array[SubViewport] = []


## Order: height of the ground, colour of the ground, height of the things, colour of the things.
func build(data: Dictionary, span: float, side: int, middle: Vector2) -> void:
	var shader := Shader.new()
	shader.code = """shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
uniform vec3 paint;
uniform sampler2D map : filter_linear, hint_default_white;
varying vec3 at;
void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	bool high = (CAMERA_VISIBLE_LAYERS & (1u << 17u)) != 0u;
	ALBEDO = high ? vec3(at.y / 64.0) : paint * texture(map, UV).rgb;
}"""
	for i in 4:
		var view := SubViewport.new()
		view.size = Vector2i(side, side)
		view.use_hdr_2d = true
		view.msaa_3d = Viewport.MSAA_DISABLED
		view.render_target_update_mode = SubViewport.UPDATE_ONCE
		view.positional_shadow_atlas_size = 0
		var camera := Camera3D.new()
		camera.projection = Camera3D.PROJECTION_ORTHOGONAL
		camera.size = span
		camera.far = TOP * 2.0
		camera.position = Vector3(middle.x, TOP, middle.y)
		camera.rotation = Vector3(-PI / 2.0, 0.0, 0.0)
		# Layer 18 only tells the stand-ins to show their height.
		camera.cull_mask = (GROUND_LAYER if i < 2 else THING_LAYER) | (1 << 17 if i % 2 == 0 else 0)
		var plain := Environment.new()
		plain.background_mode = Environment.BG_COLOR
		plain.background_color = Color.BLACK
		camera.environment = plain
		view.add_child(camera)
		add_child(view)
		views.append(view)
	var land := QuadMesh.new()
	land.size = Vector2.ONE * SceneData.LAND_SIZE * SceneData.LAND_METRES
	land.orientation = PlaneMesh.FACE_Y
	var image := Image.create_empty(SceneData.LAND_SIZE, SceneData.LAND_SIZE, false, Image.FORMAT_RGBAH)
	for y in SceneData.LAND_SIZE:
		for x in SceneData.LAND_SIZE:
			var at := (Vector2(x, y) + Vector2.ONE * 0.5) * SceneData.LAND_METRES - land.size * 0.5
			image.set_pixel(x, y, SceneData.paint_at(data, at))
	_stand_in(shader, land, Vector3.ZERO, Color.WHITE, GROUND_LAYER, ImageTexture.create_from_image(image))
	for box: Dictionary in data["boxes"]:
		var mesh := BoxMesh.new()
		mesh.size = Vector3(box["half"][0] * 2.0, box["top"] - box["bottom"], box["half"][1] * 2.0)
		var at := Vector3(box["middle"][0], (box["top"] + box["bottom"]) * 0.5, box["middle"][1])
		_stand_in(shader, mesh, at, SceneData.colour(box["paint"]), THING_LAYER)


func pictures() -> Array[RID]:
	var out: Array[RID] = []
	for view in views:
		out.append(view.get_texture().get_rid())
	return out


func draws() -> int:
	var out := 0
	for view in views:
		out += RenderingServer.viewport_get_render_info(
			view.get_viewport_rid(),
			RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,
			RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME
		)
	return out


func _stand_in(
	shader: Shader, mesh: Mesh, at: Vector3, paint: Color, layer: int, map: Texture2D = null
) -> void:
	var node := MeshInstance3D.new()
	var material := ShaderMaterial.new()
	material.shader = shader
	material.set_shader_parameter("paint", Vector3(paint.r, paint.g, paint.b))
	if map != null:
		material.set_shader_parameter("map", map)
	node.mesh = mesh
	node.material_override = material
	node.position = at
	node.layers = layer
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
