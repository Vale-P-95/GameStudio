## PROTOTYPE - NOT FOR PRODUCTION
## The light and the loaders every relief prototype shares, so that pictures compare like for like:
## same sun, sky, tone mapping and textures. Load with preload("res://comune/banco.gd").
extends RefCounted

## Sun height and turn (degrees) of the comparisons: low and grazing, as in the late afternoon.
const SUN_LOW := Vector2(-20.0, 55.0)
const SUN_HIGH := Vector2(-50.0, 55.0)
const MATERIALS := "res://materiali/"


## Adds the plains morning light of the game (hollow_plains_light_presets.json) to `parent`.
static func light(parent: Node, at: Vector2 = SUN_LOW) -> DirectionalLight3D:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(at.x, at.y, 0.0)
	sun.light_color = Color("#FFD38E")
	sun.light_energy = 1.6
	sun.shadow_enabled = true
	sun.shadow_bias = 0.02
	sun.shadow_normal_bias = 0.6
	sun.directional_shadow_max_distance = 40.0
	parent.add_child(sun)
	var sky := ProceduralSkyMaterial.new()
	sky.sky_top_color = Color("#3F86CC")
	sky.sky_horizon_color = Color("#E6D2B4")
	sky.ground_horizon_color = Color("#E6D2B4")
	var environment := Environment.new()
	environment.background_mode = Environment.BG_SKY
	environment.sky = Sky.new()
	environment.sky.sky_material = sky
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color("#8E90C0")
	environment.ambient_light_energy = 0.5
	environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var world := WorldEnvironment.new()
	world.environment = environment
	parent.add_child(world)
	return sun


## A texture of the library read at run time, with mipmaps. `kind` is "col", "h" or "nr".
static func texture(name: String, kind: String) -> ImageTexture:
	var image := Image.load_from_file(ProjectSettings.globalize_path(MATERIALS + "%s_%s.png" % [name, kind]))
	if kind == "h":
		image.convert(Image.FORMAT_R8)
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)


## {"tile_m": metres per tile, "depth_m": metres between height 0 and 1, ...}
static func measures(name: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(MATERIALS + name + ".json"))


## Waits for the frame to settle, then saves the picture on screen.
static func shoot(node: Node, path: String) -> void:
	for i in 3:
		await node.get_tree().process_frame
	await RenderingServer.frame_post_draw
	node.get_viewport().get_texture().get_image().save_png(path)
