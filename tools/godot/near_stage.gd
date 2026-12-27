## Makes the pictures of the tools quick where there is no video card: of a whole land only
## what is near the people is drawn. Nothing is hidden for the game: only the layers change.
extends RefCounted

const SHADOWS := 14.0
## Of the plain ground (m).
const CELL := 0.5
const SKY := """
shader_type sky;
void sky() {
	vec3 low = vec3(0.70, 0.67, 0.56);
	COLOR = mix(low, vec3(0.16, 0.28, 0.50), smoothstep(0.0, 0.7, EYEDIR.y));
	COLOR = mix(COLOR, vec3(0.13, 0.14, 0.09), smoothstep(0.0, -0.2, EYEDIR.y));
}
"""


## Draws only what is within `radius` metres of one of the `centres`.
static func keep(world: Node, centres: Array[Vector3], radius: float) -> void:
	for node in world.find_children("*", "GeometryInstance3D", true, false):
		var thing := node as GeometryInstance3D
		var box := thing.global_transform * thing.get_aabb()
		var is_near := centres.any(
			func(at: Vector3) -> bool:
				return at.distance_to(at.clamp(box.position, box.end)) < radius
		)
		thing.layers = 1 if is_near else 0
		if is_near and thing is MultiMeshInstance3D and _is_bark(thing):
			thing.material_override = _bark()
	for node in world.find_children("*", "Light3D", true, false):
		if node is DirectionalLight3D:
			(node as DirectionalLight3D).directional_shadow_max_distance = SHADOWS
		else:
			(node as Light3D).shadow_enabled = false


static func _is_bark(thing: MultiMeshInstance3D) -> bool:
	var paint := thing.material_override
	if paint == null and thing.multimesh != null and thing.multimesh.mesh != null:
		paint = thing.multimesh.mesh.surface_get_material(0)
	return paint is ShaderMaterial and paint.shader.resource_path.ends_with("_bark.gdshader")


## The bark of the game costs eight seconds a frame without a video card.
static func _bark() -> StandardMaterial3D:
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(0.3, 0.22, 0.15)
	paint.roughness = 1.0
	return paint


## A still sky: the clouds of the game light the whole land again at every frame.
static func plain_sky(environment: Environment) -> void:
	var shader := Shader.new()
	shader.code = SKY
	var paint := ShaderMaterial.new()
	paint.shader = shader
	var sky := Sky.new()
	sky.sky_material = paint
	sky.radiance_size = Sky.RADIANCE_SIZE_64
	environment.sky = sky


## Puts a plain mesh with the colours of the ground in the place of the terrain, whose material
## takes over a second a frame without a video card.
static func plain_ground(world: StillmereWorld, centre: Vector3, radius: float) -> void:
	var data: Object = world.terrain.data
	var tones := _tones(world.terrain.assets)
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var count := ceili(radius * 2.0 / CELL)
	var corner := (centre - Vector3(radius, 0, radius)).snapped(Vector3.ONE * CELL)
	for j in count + 1:
		for i in count + 1:
			var at := corner + Vector3(i * CELL, 0, j * CELL)
			at.y = world.height_at(at.x, at.z)
			var mix: Vector3 = data.get_texture_id(at)
			var tone := Color(0.4, 0.45, 0.25)
			if not is_nan(mix.x) and mix.x < tones.size() and mix.y < tones.size():
				tone = tones[int(mix.x)].lerp(tones[int(mix.y)], mix.z)
			surface.set_color(tone)
			surface.set_uv(Vector2(at.x, at.z) * 0.4)
			surface.add_vertex(at)
	for j in count:
		for i in count:
			var a := j * (count + 1) + i
			for index: int in [a, a + 1, a + count + 1, a + 1, a + count + 2, a + count + 1]:
				surface.add_index(index)
	surface.generate_normals()
	var grain := NoiseTexture2D.new()
	grain.noise = FastNoiseLite.new()
	grain.seamless = true
	grain.color_ramp = Gradient.new()
	grain.color_ramp.set_color(0, Color(0.7, 0.7, 0.7))
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.vertex_color_is_srgb = true
	paint.albedo_texture = grain
	paint.roughness = 1.0
	var ground := MeshInstance3D.new()
	ground.name = "PlainGround"
	ground.mesh = surface.commit()
	ground.material_override = paint
	world.add_child(ground)
	world.terrain.visible = false


## The middle colour of each texture of the terrain.
static func _tones(assets: Object) -> Array[Color]:
	var tones: Array[Color] = []
	for i in int(assets.get_texture_count()):
		var picture: Texture2D = assets.get_texture_asset(i).albedo_texture
		var tone := Color(0.4, 0.45, 0.25)
		if picture != null:
			var image := picture.get_image()
			if image.is_compressed():
				image.decompress()
			image.clear_mipmaps()
			image.convert(Image.FORMAT_RGB8)
			image.resize(1, 1, Image.INTERPOLATE_LANCZOS)
			tone = image.get_pixel(0, 0)
		tones.append(tone * (assets.get_texture_asset(i).albedo_color as Color))
	return tones
