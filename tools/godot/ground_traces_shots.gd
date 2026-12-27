## Pictures of what Wren's feet do to the ground, on a strip of real terrain: earth thrown up in a
## run, wet prints when she comes out of a pond. She is driven like a player, by the actions.
##
## Usage (needs a display, or xvfb-run):
##   godot --path . --fixed-fps 30 res://tools/godot/ground_traces_shots.tscn -- <out dir> <what>
##       [land] [layer] [frames]
## `what`: run, jog or wet. `land` and `layer` name a ground of assets/art/environments/ground.
extends Node3D

const SIZE := 256
const PLAYER := preload("res://src/gameplay/player/player.tscn")
## The bank of the pond: the ground goes under the water south of this line (m).
const SHORE := 6.0
const WARM_UP := 20

## Read by GroundUnderfoot, as in a land.
var terrain: Terrain3D

var _player: Player
var _camera := Camera3D.new()
var _what := ""


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0]
	_what = args[1]
	DirAccess.make_dir_recursive_absolute(out)
	_light()
	_lay_ground(
		args[2] if args.size() > 2 else "hollow_plains", args[3] if args.size() > 3 else "dirt"
	)
	_player = PLAYER.instantiate()
	add_child(_player)
	_player.global_position = Vector3(0.0, 0.3, SHORE + 2.2 if _what == "wet" else 0.0)
	add_child(_camera)
	_camera.fov = 45.0
	terrain.set_camera(_camera)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "CanvasLayer", true, false):
		node.queue_free()
	get_tree().paused = false
	_camera.make_current()
	for i in WARM_UP:
		await get_tree().process_frame
	Input.action_press("move_forward")
	if _what == "run":
		Input.action_press("sprint")
	for i in int(args[4]) if args.size() > 4 else 90:
		_camera.make_current()
		_follow()
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("%s/%03d.jpg" % [out, i], 0.92)
	print("done at ", _player.global_position, " speed ", _player.velocity.length())
	get_tree().quit()


func _physics_process(_delta: float) -> void:
	if _player != null:
		var under := terrain.data.get_height(_player.global_position) < 0.0
		_player.water_surface_y = 0.0 if under else NAN


func _follow() -> void:
	var at := _player.global_position
	var from := Vector3(2.3, 1.0, 2.2)
	if _what == "wet":
		from = Vector3(1.6, 1.9, 3.4)
	_camera.look_at_from_position(at + from, at + Vector3(0.0, 0.35, 0.7))


func _light() -> void:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-38.0, 60.0, 0.0)
	sun.light_color = Color(1.0, 0.94, 0.84)
	sun.light_energy = 1.3
	sun.shadow_enabled = true
	add_child(sun)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_SKY
	world.environment.sky = Sky.new()
	world.environment.sky.sky_material = ProceduralSkyMaterial.new()
	world.environment.tonemap_mode = Environment.TONE_MAPPER_AGX
	add_child(world)


func _lay_ground(land: String, layer: String) -> void:
	terrain = Terrain3D.new()
	terrain.region_size = Terrain3D.SIZE_256
	terrain.assets = Terrain3DAssets.new()
	var asset := Terrain3DTextureAsset.new()
	asset.name = layer
	GroundPlates.dress(asset, land, Color.WHITE)
	terrain.assets.set_texture_asset(0, asset)
	GroundPlates.apply(terrain.assets, land)
	terrain.material = Terrain3DMaterial.new()
	add_child(terrain)
	var heights := Image.create(SIZE, SIZE, false, Image.FORMAT_RF)
	var bumps := FastNoiseLite.new()
	bumps.frequency = 0.05
	for y in SIZE:
		for x in SIZE:
			var out_of_water := SHORE - (y - SIZE * 0.5)
			var height := 0.12 + bumps.get_noise_2d(x, y) * 0.1
			height = lerpf(-0.45, height, smoothstep(-2.5, 1.0, out_of_water))
			heights.set_pixel(x, y, Color(height, 0.0, 0.0))
	terrain.data.import_images(
		[heights, null, null], Vector3(-SIZE * 0.5, 0.0, -SIZE * 0.5), 0.0, 1.0
	)
	terrain.collision_mode = 1
	# Software Vulkan (lavapipe) crashes on the ground arrays: there a mesh of the same shape and
	# textures is seen in their place.
	if RenderingServer.get_video_adapter_name().contains("llvmpipe"):
		terrain.visible = false
		_show_as_mesh(asset, heights)
	var water := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(SIZE, SIZE * 0.5)
	water.mesh = plane
	water.position = Vector3(0.0, 0.0, SHORE + SIZE * 0.25)
	var look := StandardMaterial3D.new()
	look.albedo_color = Color(0.16, 0.36, 0.38, 0.7)
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.roughness = 0.08
	water.material_override = look
	add_child(water)


func _show_as_mesh(asset: Terrain3DTextureAsset, heights: Image) -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var half := SIZE / 2
	for z in range(half - 40, half + 24):
		for x in range(half - 24, half + 24):
			for corner: Vector2i in [
				Vector2i(0, 0),
				Vector2i(1, 0),
				Vector2i(0, 1),
				Vector2i(1, 0),
				Vector2i(1, 1),
				Vector2i(0, 1)
			]:
				var at := Vector2i(x, z) + corner
				var spot := Vector2(at.x - half, at.y - half)
				tool.set_uv(spot * asset.uv_scale)
				tool.add_vertex(Vector3(spot.x, heights.get_pixelv(at).r, spot.y))
	tool.index()
	tool.generate_normals()
	tool.generate_tangents()
	var look := StandardMaterial3D.new()
	look.albedo_texture = asset.albedo_texture
	look.normal_enabled = true
	look.normal_texture = asset.normal_texture
	look.roughness = 0.95
	var ground := MeshInstance3D.new()
	ground.mesh = tool.commit()
	ground.material_override = look
	add_child(ground)
