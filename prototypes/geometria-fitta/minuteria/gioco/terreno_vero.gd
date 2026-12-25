# PROTOTYPE - NOT FOR PRODUCTION
## Reads a square window of a real land (Terrain3D and everything that stands on it) and bakes the
## maps that Minuteria needs. The land is seen from above by three small cameras:
## - without light, for the colour of the ground as it is really painted;
## - every solid thing, counting the surfaces over each place: that tells what is inside a wall, a
##   trunk or a rock, and what lies under a floor or a step (dall_alto.gdshader);
## - the leaves alone, for where they fall.
## Then `mappe.glsl` turns them into height, bed, mask and colour. Nothing asks for collision shapes.
##     var land := TerrenoVero.new(world)
##     var maps := land.cuoci(corner) # {altezza, letto, maschera, colore}
## Main thread; it draws frames of its own and waits for the card: at loading, or behind a door.
class_name TerrenoVero
extends RefCounted

## Metres and texels of the window, and texels of the two views from above.
const LATO := 64.0
const TEXEL_MAPPE := 512
const TEXEL_COLORE := 2048
const TEXEL_SOLIDI := 1024
const LIBERO := 2.0
## Metres the painted light and dark of the ground stand for, for what settles.
const DIPINTO := 0.10
## Vertices read around the window.
const MARGIN := 2
## Only the terrain is drawn on layer 32, the one of its own picking camera; a second bit, or its
## shader would take our camera for that one.
const LAYER := (1 << 31) | (1 << 18)
## How high the camera of the colour stands: near enough that the shader draws its close look.
const HIGH := 22.0
## Shaders of what may cover the ground without keeping small things off it, and of what is not
## matter; the rest is solid. Parts of file names.
const FOGLIE: Array[String] = ["leaves"]
const ACQUA: Array[String] = ["water", "brook", "waterfall", "whirlpool", "puddle"]
const NIENTE: Array[String] = [
	"grass", "vegetation", "litter", "land_line", "ink", "outline", "smoke", "mist", "glow", "shaft", "flame",
	"haze", "cloud", "spark", "vfx", "dust", "rain", "sky", "mesa", "spire", "lamp_streak",
]

## Overlay ids of the terrain that are slabs, and those that are beaten earth.
var lastre: PackedInt32Array = [4]
var terra: PackedInt32Array = [1, 2, 3]
## Names of the shaders met, with what they were taken for: to look at.
var censimento: Dictionary[String, int] = {}

var _world: Node3D
var _terrain: Terrain3D
var _rd: RenderingDevice
var _file: RDShaderFile
var _folder: String
var _twins: Dictionary[String, ArrayMesh] = {}
var _paints: Array[ShaderMaterial] = []
var _points: ImageTexture


func _init(world: Node3D) -> void:
	_world = world
	_terrain = world.get("terrain")
	_rd = RenderingServer.get_rendering_device()
	_folder = (get_script() as Script).resource_path.get_base_dir()
	_file = load(_folder + "/mappe.glsl")


## The maps of the window whose texel 0 lies at `corner` (x, z): `altezza` and `letto` (RF),
## `maschera` (RGBA8: earth, grass, leaves overhead, free distance / 2 m), all of TEXEL_MAPPE a side,
## and `colore` (RGBA8 with mipmaps, TEXEL_COLORE).
func cuoci(corner: Vector2) -> Dictionary:
	var points := _read_points(corner)
	var lift := _read_lift(corner)
	var middle := corner + Vector2.ONE * LATO * 0.5
	var top := -INF
	for y in points.get_height():
		for x in points.get_width():
			top = maxf(top, points.get_pixel(x, y).r)
	_points = ImageTexture.create_from_image(points)

	var colour_view := _view(TEXEL_COLORE, false)
	colour_view.debug_draw = Viewport.DEBUG_DRAW_UNSHADED
	_eye(colour_view, middle, top + HIGH, LAYER)

	var solid_view := _view(TEXEL_SOLIDI, true)
	_eye(solid_view, middle, top + 200.0, 0xFFFFF)
	var leaf_view := _view(TEXEL_SOLIDI, true)
	_eye(leaf_view, middle, top + 200.0, 0xFFFFF)
	_make_paints(corner)
	var copied := _copy_things(Rect2(corner, Vector2.ONE * LATO), solid_view, leaf_view)

	# The first frame may still be building its pipelines.
	var screen := _world.get_viewport()
	var was_off := screen.disable_3d
	screen.disable_3d = true
	for i in 3:
		for view: SubViewport in [colour_view, solid_view, leaf_view]:
			view.render_target_update_mode = SubViewport.UPDATE_ONCE
		RenderingServer.force_draw(false)
	screen.disable_3d = was_off
	var out := {}
	RenderingServer.call_on_render_thread(
		_compute.bind(
			_rd_of(_points), _rd_of(solid_view.get_texture()), _rd_of(leaf_view.get_texture()),
			_rd_of(colour_view.get_texture()), lift, out
		)
	)
	RenderingServer.force_sync()
	for view: SubViewport in [colour_view, solid_view, leaf_view]:
		view.render_target_update_mode = SubViewport.UPDATE_DISABLED
		view.queue_free()
	_twins.clear()
	print("TerrenoVero: %d things over the window; %s" % [copied, censimento])
	(out.colore as Image).generate_mipmaps()
	return out


func _rd_of(texture: Texture2D) -> RID:
	return RenderingServer.texture_get_rd_texture(texture.get_rid())


# Height, earth, grass and slabs at the vertices of the terrain.
func _read_points(corner: Vector2) -> Image:
	var step := _terrain.vertex_spacing
	var side := int(LATO / step) + 2 * MARGIN + 1
	var first := (corner / step).floor() - Vector2.ONE * MARGIN
	var image := Image.create_empty(side, side, false, Image.FORMAT_RGBAF)
	var data := _terrain.data
	var ground: Object = _world.get("ground")
	for y in side:
		for x in side:
			var place := Vector3((first.x + x) * step, 0.0, (first.y + y) * step)
			var high := data.get_height(place)
			if not is_finite(high):
				image.set_pixel(x, y, Color(0, 0, 1, 0))
				continue
			var earth := 0.0
			var slabs := 0.0
			if not data.get_control_auto(place):
				var over := data.get_control_overlay_id(place)
				var blend := data.get_control_blend(place)
				earth = blend if over in terra else 0.0
				slabs = blend if over in lastre else 0.0
			image.set_pixel(x, y, Color(high, earth, ground.call(&"grows_grass", place.x, place.z), slabs))
	return image


# Metres of drawn relief (GroundRelief) over the smooth land: zero where nobody draws it. Its
# owner answers only near the hero, so far away the things rest on the smooth land, as she does.
func _read_lift(corner: Vector2) -> Image:
	if not DrawnGround.holds(_terrain):
		return Image.create_empty(1, 1, false, Image.FORMAT_RF)
	var out := PackedFloat32Array()
	out.resize(TEXEL_MAPPE * TEXEL_MAPPE)
	var step := LATO / TEXEL_MAPPE
	for y in TEXEL_MAPPE:
		for x in TEXEL_MAPPE:
			out[y * TEXEL_MAPPE + x] = DrawnGround.rest(corner + Vector2(x, y) * step, Vector2.RIGHT, step * 0.5)
	return Image.create_from_data(TEXEL_MAPPE, TEXEL_MAPPE, false, Image.FORMAT_RF, out.to_byte_array())


func _view(texels: int, alone: bool) -> SubViewport:
	var view := SubViewport.new()
	# A camera that has just been put down would still be gliding there from the origin.
	view.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	view.size = Vector2i.ONE * texels
	view.own_world_3d = alone
	view.use_hdr_2d = true
	view.msaa_3d = Viewport.MSAA_DISABLED
	view.positional_shadow_atlas_size = 0
	view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_world.add_child(view)
	return view


func _eye(view: SubViewport, middle: Vector2, high: float, layers: int) -> void:
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = LATO
	camera.near = 0.05
	camera.far = 600.0
	camera.cull_mask = layers
	var air := Environment.new()
	air.background_mode = Environment.BG_COLOR
	air.background_color = Color.BLACK
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color.WHITE
	air.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	camera.environment = air
	# Not the one of the land: its depth pyramid belongs to the eye of the player.
	camera.compositor = Compositor.new()
	view.add_child(camera)
	camera.global_transform = Transform3D(
		Basis.from_euler(Vector3(-PI * 0.5, 0, 0)), Vector3(middle.x, high, middle.y)
	)
	camera.force_update_transform()
	camera.make_current()


func _make_paints(corner: Vector2) -> void:
	_paints.clear()
	var step := _terrain.vertex_spacing
	var first := ((corner / step).floor() - Vector2.ONE * MARGIN) * step
	# 0 solids, 1 leaves, 2 water: it keeps things off however deep it is.
	for i in 3:
		var paint := ShaderMaterial.new()
		paint.shader = load(_folder + "/dall_alto.gdshader")
		paint.set_shader_parameter(&"ground_points", _points)
		paint.set_shader_parameter(&"points_window", Vector3(first.x, first.y, step))
		paint.set_shader_parameter(&"leaves", 1.0 if i == 1 else 0.0)
		paint.set_shader_parameter(&"near", 30.0 if i == 2 else 0.55)
		_paints.append(paint)


# Copies of what stands over the window, at its finest level, in the two views.
func _copy_things(window: Rect2, solids: SubViewport, leaves: SubViewport) -> int:
	var copied := 0
	for found in _world.find_children("*", "GeometryInstance3D", true, false):
		var node := found as GeometryInstance3D
		var many := node as MultiMeshInstance3D
		var one := node as MeshInstance3D
		if many == null and one == null or not node.is_visible_in_tree():
			continue
		if node.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			continue
		if node.visibility_range_begin > 0.0 or one != null and one.skin != null:
			continue
		var box := node.global_transform * node.get_aabb()
		if not window.intersects(Rect2(box.position.x, box.position.z, box.size.x, box.size.z), true):
			continue
		if _moves(node):
			continue
		var mesh := one.mesh if one != null else (many.multimesh.mesh if many.multimesh != null else null)
		if mesh == null:
			continue
		for wanted in 2:
			var twin := _twin(mesh, node, wanted)
			if twin == null:
				continue
			var copy := _copy_of(many, twin)
			copy.transform = node.global_transform
			copy.lod_bias = 128.0
			(solids if wanted == 0 else leaves).add_child(copy)
			copy.force_update_transform()
			copied += 1
	return copied


func _copy_of(many: MultiMeshInstance3D, twin: Mesh) -> GeometryInstance3D:
	if many == null:
		var alone := MeshInstance3D.new()
		alone.mesh = twin
		return alone
	var from := many.multimesh
	var to := MultiMesh.new()
	to.transform_format = from.transform_format
	to.use_colors = from.use_colors
	to.use_custom_data = from.use_custom_data
	to.mesh = twin
	to.instance_count = from.instance_count
	to.visible_instance_count = from.visible_instance_count
	to.buffer = from.buffer
	var group := MultiMeshInstance3D.new()
	group.multimesh = to
	return group


# Who walks, and the grass that follows the camera.
func _moves(node: Node) -> bool:
	var up := node
	while up != null and up != _world:
		if up is CharacterBody3D or up is Skeleton3D or up is GrassRing or up.name == &"Minuteria" or up is VillageLife:
			return true
		up = up.get_parent()
	return false


# The same mesh with the solid surfaces only (wanted 0) or the leaves only (1); null if it has none.
func _twin(mesh: Mesh, node: GeometryInstance3D, wanted: int) -> ArrayMesh:
	var kinds := PackedInt32Array()
	for s in mesh.get_surface_count():
		var paint := node.material_override
		if paint == null and node is MeshInstance3D:
			paint = (node as MeshInstance3D).get_active_material(s)
		if paint == null:
			paint = mesh.surface_get_material(s)
		kinds.append(_kind_of(paint))
	var key := "%d|%d|%s" % [mesh.get_rid().get_id(), wanted, kinds]
	if _twins.has(key):
		return _twins[key]
	var made := ArrayMesh.new()
	for s in kinds.size():
		if kinds[s] < 0 or (kinds[s] == 1) != (wanted == 1):
			continue
		if mesh is ArrayMesh and (mesh as ArrayMesh).surface_get_primitive_type(s) != Mesh.PRIMITIVE_TRIANGLES:
			continue
		var from := mesh.surface_get_arrays(s)
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = from[Mesh.ARRAY_VERTEX]
		arrays[Mesh.ARRAY_INDEX] = from[Mesh.ARRAY_INDEX]
		made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		made.surface_set_material(made.get_surface_count() - 1, _paints[kinds[s]])
	_twins[key] = made if made.get_surface_count() > 0 else null
	return _twins[key]


# 0 solid, 1 leaves, 2 water, -1 nothing to take into account.
func _kind_of(paint: Material) -> int:
	var file := "none"
	if paint is ShaderMaterial and (paint as ShaderMaterial).shader != null:
		file = (paint as ShaderMaterial).shader.resource_path.get_file().get_basename()
		if file.is_empty():
			file = "built"
	elif paint is BaseMaterial3D:
		file = "standard"
	var kind := 0
	if FOGLIE.any(func(part: String) -> bool: return file.contains(part)):
		kind = 1
	elif ACQUA.any(func(part: String) -> bool: return file.contains(part)):
		kind = 2
	elif NIENTE.any(func(part: String) -> bool: return file.contains(part)):
		kind = -1
	var note := "%s=%d" % [file, kind]
	censimento[note] = censimento.get(note, 0) + 1
	return kind


func _compute(points: RID, solids: RID, leaves: RID, paint: RID, lift: Image, out: Dictionary) -> void:
	var own: Array[RID] = []
	var shader := _rd.shader_create_from_spirv(_file.get_spirv())
	var pipe := _rd.compute_pipeline_create(shader)
	var sharp := _rd.sampler_create(RDSamplerState.new())
	var state := RDSamplerState.new()
	state.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	state.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	var soft := _rd.sampler_create(state)
	own.append_array([sharp, soft])
	var lifted := _picture(RenderingDevice.DATA_FORMAT_R32_SFLOAT, lift.get_width(), [lift.get_data()])
	own.append(lifted)
	var sides: Array[int] = [TEXEL_SOLIDI, TEXEL_SOLIDI, TEXEL_MAPPE, TEXEL_MAPPE, TEXEL_MAPPE, TEXEL_COLORE]
	var uniforms: Array[RDUniform] = [
		Minuteria._sampled(0, points, sharp), Minuteria._sampled(1, solids, sharp),
		Minuteria._sampled(2, leaves, soft), Minuteria._sampled(3, paint, soft), Minuteria._sampled(4, lifted, sharp)
	]
	var pictures: Array[RID] = []
	for i in sides.size():
		var format := RenderingDevice.DATA_FORMAT_R32_SFLOAT if i < 4 else RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM
		pictures.append(_picture(format, sides[i], []))
		uniforms.append(Minuteria._image(5 + i, pictures[i]))
	var set_of := _rd.uniform_set_create(uniforms, shader, 0)
	for step in 4:
		var side: int = [TEXEL_SOLIDI, TEXEL_SOLIDI, TEXEL_MAPPE, TEXEL_COLORE][step]
		var push := PackedByteArray()
		push.resize(32)
		push.encode_s32(0, step)
		Minuteria._floats(push, 4, [LATO, float(MARGIN), float(MARGIN), _terrain.vertex_spacing, LIBERO, DIPINTO, 0.0])
		var list := _rd.compute_list_begin()
		_rd.compute_list_bind_compute_pipeline(list, pipe)
		_rd.compute_list_bind_uniform_set(list, set_of, 0)
		_rd.compute_list_set_push_constant(list, push, push.size())
		_rd.compute_list_dispatch(list, ceili(side / 8.0), ceili(side / 8.0), 1)
		_rd.compute_list_end()
	out.altezza = _read(pictures[2], TEXEL_MAPPE, Image.FORMAT_RF)
	out.letto = _read(pictures[3], TEXEL_MAPPE, Image.FORMAT_RF)
	out.maschera = _read(pictures[4], TEXEL_MAPPE, Image.FORMAT_RGBA8)
	out.colore = _read(pictures[5], TEXEL_COLORE, Image.FORMAT_RGBA8)
	_rd.free_rid(set_of)
	for rid in pictures + own + [shader]:
		_rd.free_rid(rid)


func _read(picture: RID, side: int, format: Image.Format) -> Image:
	return Image.create_from_data(side, side, false, format, _rd.texture_get_data(picture, 0))


func _picture(format: RenderingDevice.DataFormat, side: int, data: Array) -> RID:
	var form := RDTextureFormat.new()
	form.format = format
	form.width = side
	form.height = side
	form.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT | RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT
	)
	return _rd.texture_create(form, RDTextureView.new(), data)
