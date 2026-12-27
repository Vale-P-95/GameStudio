# PROTOTYPE - NOT FOR PRODUCTION
## Reads a square window of a real land (Terrain3D and everything that stands on it) and fills the
## maps that Minuteria needs. The land is seen from above by small cameras:
## - without light, a quarter at a time, for the colour of the ground as it is really painted;
## - every solid thing, counting the surfaces over each place: that tells what is inside a wall, a
##   trunk or a rock, and what lies under a floor or a step (dall_alto.gdshader);
## - the leaves alone, for where they fall.
## Then `mappe.glsl` and `letti_piane.glsl` turn them into the maps of a FinestraMinuta. Nothing asks
## for collision shapes, and nothing comes back from the graphics card: a window is filled while the
## game runs, a small piece a frame.
##     land.comincia(corner, window)
##     if land.passo(): small.scambia(window)      # once a frame, or
##     land.tutto()                                # all now: at loading, or behind a door
## Main thread.
class_name TerrenoVero
extends RefCounted

## Metres and texels of the window, and texels of the two views from above.
const LATO := 80.0
const TEXEL_MAPPE := 640
const TEXEL_COLORE := 2048
const TEXEL_SOLIDI := 1280
const LIBERO := 2.0
## Processor time a frame may take, while a window is being filled in play (microseconds).
const TEMPO := 700
## Rounds of settling in a frame, and bands of the wide passes.
const GIRI := 12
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

## What each frame of the last window did: {name, us}. `us` is processor time.
var diario: Array[Dictionary] = []

var _world: Node3D
var _terrain: Terrain3D
var _small: Minuteria
var _rd: RenderingDevice
var _folder: String
var _twins: Dictionary[String, ArrayMesh] = {}
var _groups: Dictionary[int, MultiMesh] = {}
var _paints: Array[ShaderMaterial] = []
var _points: ImageTexture
var _points_image: Image
var _points_first := Vector2i.ZERO
var _shaders: Dictionary[String, RID] = {}
var _pipes: Dictionary[String, RID] = {}
var _sharp: RID
var _soft: RID

var _tasks: Array[Dictionary] = []
var _into: FinestraMinuta
var _corner := Vector2.ZERO
var _hurry := false
var _cursor := 0
var _things: PackedInt64Array = []
var _views: Array[SubViewport] = []
var _temp: Dictionary[String, RID] = {}
var _set: RID
var _first_set: RID
var _lift: Image


func _init(world: Node3D) -> void:
	_world = world
	_terrain = world.get("terrain")
	_rd = RenderingServer.get_rendering_device()
	_folder = (get_script() as Script).resource_path.get_base_dir()
	RenderingServer.call_on_render_thread(_build)


func _build() -> void:
	for part: String in ["mappe", "mip", "letti_piane"]:
		_shaders[part] = _rd.shader_create_from_spirv((load("%s/%s.glsl" % [_folder, part]) as RDShaderFile).get_spirv())
		_pipes[part] = _rd.compute_pipeline_create(_shaders[part])
	_sharp = _rd.sampler_create(RDSamplerState.new())
	var state := RDSamplerState.new()
	state.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	state.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	state.mip_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	_soft = _rd.sampler_create(state)


func _notification(what: int) -> void:
	if what != NOTIFICATION_PREDELETE or _rd == null:
		return
	for view in _views:
		if is_instance_valid(view):
			view.queue_free()
	var all: Array[RID] = [_first_set, _set, _sharp, _soft]
	all.append_array(_temp.values())
	all.append_array(_shaders.values())
	RenderingServer.call_on_render_thread(FinestraMinuta.butta.bind(_rd, all))


## Settles leaves and grit with the passes of this Minuteria.
func usa(small: Minuteria) -> void:
	_small = small


## True while a window is being filled.
func lavora() -> bool:
	return not _tasks.is_empty()


## Starts to fill `into` with the land whose corner (x, z) is `corner`.
func comincia(corner: Vector2, into: FinestraMinuta) -> void:
	_corner = corner
	_into = into
	into.angolo = corner
	diario.clear()
	_cursor = 0
	_task("punti", _read_points)
	if DrawnGround.holds(_terrain):
		_task("rilievo", _read_lift)
	_task("prepara", _prepare)
	_task("camere", _prepare_views)
	_task("cose", _copy_things)
	for i in 2:
		_task("ripresa cose", _draw_view.bind(i))
	for i in 4:
		_task("ripresa colore", _draw_colour.bind(i))
	_task("quarto", _render.bind(_store_quarter.bind(3)))
	_task("copie", _render.bind(_mips.bind("paint")))
	for step in 2:
		_bands("distanza", step + 1, TEXEL_SOLIDI, 4)
	for step in 4:
		_bands("strada", step + 3, TEXEL_MAPPE, 1)
	_bands("mappe", 7, TEXEL_MAPPE, 4)
	_bands("colore", 8, TEXEL_COLORE, 4)
	_task("copie", _render.bind(_mips.bind("colour")))
	for from in range(0, Minuteria.ROUNDS + 2, GIRI):
		_task("deposito", _render.bind(_settle.bind(from)))
	_task("letti", _render.bind(_beds))
	_task("pulizia", _tidy)


## One frame of work. True when the window is full, and may be put in front.
func passo() -> bool:
	if _tasks.is_empty():
		return false
	var from := Time.get_ticks_usec()
	var task: Dictionary = _tasks[0]
	if (task.work as Callable).call():
		_tasks.pop_front()
		_cursor = 0
	diario.append({name = task.name, us = Time.get_ticks_usec() - from})
	return _tasks.is_empty()


## Everything now, drawing frames of its own. For loading screens.
func tutto() -> void:
	_hurry = true
	var screen := _world.get_viewport()
	var was_off := screen.disable_3d
	screen.disable_3d = true
	while lavora():
		var again := 2 if (_tasks[0].name as String).begins_with("ripresa") else 0
		passo()
		# The first frame may still be building its pipelines.
		for i in again:
			for view in _views:
				if view.render_target_update_mode == SubViewport.UPDATE_ONCE:
					view.render_target_update_mode = SubViewport.UPDATE_ONCE
			RenderingServer.force_draw(false)
		RenderingServer.force_draw(false)
	screen.disable_3d = was_off
	_hurry = false


func _task(name_of: String, work: Callable) -> void:
	_tasks.append({name = name_of, work = work})


func _bands(name_of: String, step: int, side: int, many: int) -> void:
	for i in many:
		_task(name_of, _render.bind(_pass.bind(step, side, side * i / many, side * (i + 1) / many)))


func _render(work: Callable) -> bool:
	RenderingServer.call_on_render_thread(work)
	return true


# True while this frame still has time.
func _time_left(since: int) -> bool:
	return _hurry or Time.get_ticks_usec() - since < TEMPO


# Height, earth, grass and slabs at the vertices of the terrain. Those of the window before are kept.
func _read_points() -> bool:
	var since := Time.get_ticks_usec()
	var step := _terrain.vertex_spacing
	var side := int(LATO / step) + 2 * MARGIN + 1
	var first := Vector2i((_corner / step).floor()) - Vector2i.ONE * MARGIN
	if _cursor == 0:
		var fresh := Image.create_empty(side, side, false, Image.FORMAT_RGBAF)
		fresh.fill(Color(0, 0, 0, -1))
		if _points_image != null:
			fresh.blit_rect(_points_image, Rect2i(0, 0, side, side), _points_first - first)
		_points_image = fresh
		_points_first = first
	var data := _terrain.data
	var ground: Object = _world.get("ground")
	while _cursor < side * side:
		if _cursor % 16 == 0 and not _time_left(since):
			return false
		var x := _cursor % side
		var y := _cursor / side
		_cursor += 1
		if _points_image.get_pixel(x, y).a >= 0.0:
			continue
		var place := Vector3((first.x + x) * step, 0.0, (first.y + y) * step)
		var high := data.get_height(place)
		if not is_finite(high):
			_points_image.set_pixel(x, y, Color(0, 0, 1, 0))
			continue
		var earth := 0.0
		var slabs := 0.0
		if not data.get_control_auto(place):
			var over := data.get_control_overlay_id(place)
			var blend := data.get_control_blend(place)
			earth = blend if over in terra else 0.0
			slabs = blend if over in lastre else 0.0
		_points_image.set_pixel(x, y, Color(high, earth, ground.call(&"grows_grass", place.x, place.z), slabs))
	return true


# Metres of drawn relief (GroundRelief) over the smooth land. Its owner answers only near the hero,
# so far away the things rest on the smooth land, as she does.
func _read_lift() -> bool:
	var since := Time.get_ticks_usec()
	if _cursor == 0:
		_lift = Image.create_empty(TEXEL_MAPPE, TEXEL_MAPPE, false, Image.FORMAT_RF)
	var step := LATO / TEXEL_MAPPE
	while _cursor < TEXEL_MAPPE * TEXEL_MAPPE:
		if _cursor % 32 == 0 and not _time_left(since):
			return false
		var at := Vector2i(_cursor % TEXEL_MAPPE, _cursor / TEXEL_MAPPE)
		_lift.set_pixelv(at, Color(DrawnGround.rest(_corner + Vector2(at) * step, Vector2.RIGHT, step * 0.5), 0, 0))
		_cursor += 1
	return true


func _prepare() -> bool:
	_into.basso = INF
	_into.alto = -INF
	var numbers := _points_image.get_data().to_float32_array()
	for i in range(0, numbers.size(), 4):
		_into.basso = minf(_into.basso, numbers[i])
		_into.alto = maxf(_into.alto, numbers[i])
	if _points == null:
		_points = ImageTexture.create_from_image(_points_image)
	else:
		_points.update(_points_image)
	if _lift == null:
		_lift = Image.create_empty(1, 1, false, Image.FORMAT_RF)
	_make_paints()
	return true


# One camera a frame, then the textures: a driver may take its time to give the room.
func _prepare_views() -> bool:
	var middle := _corner + Vector2.ONE * LATO * 0.5
	var which := _views.size()
	if which == 3:
		RenderingServer.call_on_render_thread(_make_temp)
		return true
	_views.append(_view(TEXEL_SOLIDI if which < 2 else TEXEL_COLORE / 2, which < 2))
	if which < 2:
		_eye(_views[which], middle, _into.alto + 200.0, 0xFFFFF, LATO)
	else:
		_views[2].debug_draw = Viewport.DEBUG_DRAW_UNSHADED
		_eye(_views[2], middle, _into.alto + HIGH, LAYER, LATO * 0.5)
	return false


func _draw_view(which: int) -> bool:
	_views[which].render_target_update_mode = SubViewport.UPDATE_ONCE
	return true


# The camera of the colour goes over a quarter; what it saw of the one before is put away.
func _draw_colour(quarter: int) -> bool:
	if quarter > 0:
		RenderingServer.call_on_render_thread(_store_quarter.bind(quarter - 1))
	var camera := _views[2].get_camera_3d()
	var at := _corner + (Vector2(quarter % 2, quarter / 2) + Vector2.ONE * 0.5) * LATO * 0.5
	camera.global_position = Vector3(at.x, _into.alto + HIGH, at.y)
	camera.force_update_transform()
	_views[2].render_target_update_mode = SubViewport.UPDATE_ONCE
	return true


func _tidy() -> bool:
	# A view a frame.
	if not _views.is_empty():
		_views.pop_back().queue_free()
		return false
	RenderingServer.call_on_render_thread(_drop_temp)
	return true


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


func _eye(view: SubViewport, middle: Vector2, high: float, layers: int, side: float) -> void:
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = side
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


# 0 solids, 1 leaves, 2 water (it keeps things off however deep it is), 3 nothing at all; the same
# four for the view of the solids and then for the view of the leaves.
func _make_paints() -> void:
	var step := _terrain.vertex_spacing
	if _paints.is_empty():
		for i in 8:
			var paint := ShaderMaterial.new()
			paint.shader = load(_folder + "/dall_alto.gdshader")
			var wanted := i % 4 != 1 and i % 4 != 3 if i < 4 else i == 5
			paint.set_shader_parameter(&"leaves", 1.0 if i >= 4 else 0.0)
			paint.set_shader_parameter(&"near", 30.0 if i == 2 else 0.55)
			paint.set_shader_parameter(&"counts", 1.0 if wanted else 0.0)
			_paints.append(paint)
	for paint in _paints:
		paint.set_shader_parameter(&"ground_points", _points)
		paint.set_shader_parameter(&"points_window", Vector3(_points_first.x * step, _points_first.y * step, step))


## The materials of the views, before anything is read (`scalda` needs them).
func _make_paints_early() -> void:
	_points = ImageTexture.create_from_image(Image.create_empty(int(LATO / _terrain.vertex_spacing) + 2 * MARGIN + 1, int(LATO / _terrain.vertex_spacing) + 2 * MARGIN + 1, false, Image.FORMAT_RGBAF))
	_make_paints()


# What stands over the window goes in the two views, a few things a frame. The meshes are the same
# ones the land draws: reading them back would stop the card.
func _copy_things() -> bool:
	var since := Time.get_ticks_usec()
	if _cursor == 0:
		var box := AABB(Vector3(_corner.x, _into.basso - 50.0, _corner.y), Vector3(LATO, _into.alto - _into.basso + 150.0, LATO))
		_things = RenderingServer.instances_cull_aabb(box, _world.get_world_3d().scenario)
	while _cursor < _things.size():
		if not _time_left(since):
			return false
		_copy_thing(instance_from_id(_things[_cursor]) as GeometryInstance3D)
		_cursor += 1
	return true


func _copy_thing(node: GeometryInstance3D) -> void:
	var many := node as MultiMeshInstance3D
	var one := node as MeshInstance3D
	if many == null and one == null or not node.is_visible_in_tree():
		return
	if node.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
		return
	if node.visibility_range_begin > 0.0 or one != null and one.skin != null:
		return
	if _moves(node):
		return
	var mesh := one.mesh if one != null else (many.multimesh.mesh if many.multimesh != null else null)
	if mesh == null:
		return
	var kinds := _kinds_of(mesh, node)
	var same := true
	for kind in kinds:
		same = same and kind == kinds[0]
	for wanted in 2:
		var asked := kinds.has(1) if wanted == 1 else kinds.has(0) or kinds.has(2)
		if not asked:
			continue
		var copy: GeometryInstance3D
		if many == null:
			var alone := MeshInstance3D.new()
			alone.mesh = mesh
			for s in kinds.size():
				alone.set_surface_override_material(s, _paints[wanted * 4 + kinds[s]])
			copy = alone
		else:
			var group := MultiMeshInstance3D.new()
			group.multimesh = many.multimesh if same else _split(many, kinds, wanted)
			group.custom_aabb = many.custom_aabb
			if same:
				group.material_override = _paints[wanted * 4 + kinds[0]]
			copy = group
		copy.transform = node.global_transform
		copy.lod_bias = 128.0
		copy.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_views[wanted].add_child(copy)


# A MultiMesh cannot give its surfaces different materials: when trunk and leaves share one, a copy
# with the wanted surfaces is made, once and for all. The only thing here that reads a mesh back:
# `scalda` does it for the whole land at loading.
func _split(many: MultiMeshInstance3D, kinds: PackedInt32Array, wanted: int) -> MultiMesh:
	var from := many.multimesh
	var key := from.get_rid().get_id() * 2 + wanted
	if _groups.has(key):
		return _groups[key]
	var to := MultiMesh.new()
	to.transform_format = from.transform_format
	to.use_colors = from.use_colors
	to.use_custom_data = from.use_custom_data
	to.mesh = _twin(from.mesh, kinds, wanted)
	to.instance_count = from.instance_count
	to.visible_instance_count = from.visible_instance_count
	to.buffer = from.buffer
	_groups[key] = to
	return to


## Makes every copy that `_split` may need, so that no window has to wait for the card. Loading only.
func scalda() -> int:
	for found in _world.find_children("*", "MultiMeshInstance3D", true, false):
		var many := found as MultiMeshInstance3D
		if many.multimesh == null or many.multimesh.mesh == null or _moves(many) or many.visibility_range_begin > 0.0:
			continue
		var kinds := _kinds_of(many.multimesh.mesh, many)
		for wanted in 2:
			var asked := kinds.has(1) if wanted == 1 else kinds.has(0) or kinds.has(2)
			for kind in kinds:
				if asked and kind != kinds[0]:
					_split(many, kinds, wanted)
					break
	return _groups.size()


func _kinds_of(mesh: Mesh, node: GeometryInstance3D) -> PackedInt32Array:
	var kinds := PackedInt32Array()
	for s in mesh.get_surface_count():
		var paint := node.material_override
		if paint == null and node is MeshInstance3D:
			paint = (node as MeshInstance3D).get_active_material(s)
		if paint == null:
			paint = mesh.surface_get_material(s)
		kinds.append(_kind_of(paint))
	return kinds


# Who walks, and the grass that follows the camera.
func _moves(node: Node) -> bool:
	var up := node
	while up != null and up != _world:
		if up is CharacterBody3D or up is Skeleton3D or up is GrassRing or up.name == &"Minuteria" or up is VillageLife:
			return true
		up = up.get_parent()
	return false


# The same mesh with the solid surfaces only (wanted 0) or the leaves only (1).
func _twin(mesh: Mesh, kinds: PackedInt32Array, wanted: int) -> ArrayMesh:
	var key := "%d|%d|%s" % [mesh.get_rid().get_id(), wanted, kinds]
	if _twins.has(key):
		return _twins[key]
	var made := ArrayMesh.new()
	for s in kinds.size():
		if kinds[s] == 3 or (kinds[s] == 1) != (wanted == 1):
			continue
		if mesh is ArrayMesh and (mesh as ArrayMesh).surface_get_primitive_type(s) != Mesh.PRIMITIVE_TRIANGLES:
			continue
		var from := mesh.surface_get_arrays(s)
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = from[Mesh.ARRAY_VERTEX]
		arrays[Mesh.ARRAY_INDEX] = from[Mesh.ARRAY_INDEX]
		made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		made.surface_set_material(made.get_surface_count() - 1, _paints[wanted * 4 + kinds[s]])
	_twins[key] = made
	return made


# 0 solid, 1 leaves, 2 water, 3 nothing to take into account.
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
		kind = 3
	var note := "%s=%d" % [file, kind]
	censimento[note] = censimento.get(note, 0) + 1
	return kind


func _make_temp() -> void:
	_temp = {
		row_far = _picture(RenderingDevice.DATA_FORMAT_R32_SFLOAT, TEXEL_SOLIDI),
		far = _picture(RenderingDevice.DATA_FORMAT_R32_SFLOAT, TEXEL_SOLIDI),
		road_a = _picture(RenderingDevice.DATA_FORMAT_R16G16_SFLOAT, TEXEL_MAPPE),
		road_b = _picture(RenderingDevice.DATA_FORMAT_R16G16_SFLOAT, TEXEL_MAPPE),
		paint = FinestraMinuta.texture(_rd, RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM, TEXEL_COLORE, 7),
		lift = FinestraMinuta.texture(_rd, RenderingDevice.DATA_FORMAT_R32_SFLOAT, _lift.get_width(), 1, [_lift.get_data()]),
	}
	_temp["paint_top"] = _rd.texture_create_shared_from_slice(RDTextureView.new(), _temp.paint, 0, 0)
	_temp["colour_top"] = _rd.texture_create_shared_from_slice(RDTextureView.new(), _into.colore, 0, 0)
	# The first step writes the picture that the others read: two sets, or the engine would see one
	# texture both read and written.
	_first_set = _set_with(_temp.lift, _temp.paint_top)
	_set = _set_with(_temp.paint, _into.mucchi)


func _set_with(read_as_paint: RID, written_as_paint: RID) -> RID:
	return _rd.uniform_set_create(
		[
			Minuteria._sampled(0, _rd_of(_points), _sharp), Minuteria._sampled(1, _rd_of(_views[0].get_texture()), _sharp),
			Minuteria._sampled(2, _rd_of(_views[1].get_texture()), _soft),
			Minuteria._sampled(3, _rd_of(_views[2].get_texture()), _sharp),
			Minuteria._sampled(4, _temp.lift, _sharp), Minuteria._sampled(5, read_as_paint, _soft),
			Minuteria._image(6, _temp.row_far), Minuteria._image(7, _temp.far),
			Minuteria._image(8, _temp.road_a), Minuteria._image(9, _temp.road_b),
			Minuteria._image(10, _into.altezza), Minuteria._image(11, _into.letto),
			Minuteria._image(12, _into.maschera), Minuteria._image(13, _temp.colour_top),
			Minuteria._image(14, written_as_paint),
		],
		_shaders.mappe, 0
	)


func _drop_temp() -> void:
	var all: Array[RID] = [_first_set, _set]
	for key in ["paint_top", "colour_top"]:
		all.append(_temp[key])
		_temp.erase(key)
	all.append_array(_temp.values())
	FinestraMinuta.butta(_rd, all)
	_temp.clear()
	_set = RID()
	_first_set = RID()


func _store_quarter(quarter: int) -> void:
	var half := TEXEL_COLORE / 2
	_pass(0, half, 0, half, Vector2i(quarter % 2, quarter / 2) * half)


# A band of rows of a step of mappe.glsl.
func _pass(step: int, side: int, from: int, until: int, shift := Vector2i.ZERO) -> void:
	var push := PackedByteArray()
	push.resize(48)
	push.encode_s32(0, step)
	Minuteria._floats(push, 4, [LATO])
	var origin := _corner / _terrain.vertex_spacing - Vector2(_points_first)
	Minuteria._floats(push, 8, [origin.x, origin.y, _terrain.vertex_spacing, LIBERO, DIPINTO])
	push.encode_s32(28, from)
	push.encode_s32(32, shift.x)
	push.encode_s32(36, shift.y)
	push.encode_s32(40, until)
	_dispatch("mappe", _first_set if step == 0 else _set, push, Vector2i(side, until - from))


func _dispatch(part: String, set_of: RID, push: PackedByteArray, size: Vector2i) -> void:
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipes[part])
	_rd.compute_list_bind_uniform_set(list, set_of, 0)
	if not push.is_empty():
		_rd.compute_list_set_push_constant(list, push, push.size())
	_rd.compute_list_dispatch(list, ceili(size.x / 8.0), ceili(size.y / 8.0), 1)
	_rd.compute_list_end()


# Every coarser copy of a picture. Each reads the one before, as a texture of its own.
func _mips(which: String) -> void:
	var whole: RID = _temp.paint if which == "paint" else _into.colore
	var form := _rd.texture_get_format(whole)
	var used: Array[RID] = []
	var before: RID = _rd.texture_create_shared_from_slice(RDTextureView.new(), whole, 0, 0)
	used.append(before)
	for level in range(1, form.mipmaps):
		var now := _rd.texture_create_shared_from_slice(RDTextureView.new(), whole, 0, level)
		var set_of := _rd.uniform_set_create(
			[Minuteria._sampled(0, before, _sharp), Minuteria._image(1, now)], _shaders.mip, 0
		)
		_dispatch("mip", set_of, PackedByteArray(), Vector2i.ONE * (form.width >> level))
		used.append(now)
		before = now
	# The sets go with their textures.
	FinestraMinuta.butta(_rd, used)


func _settle(from: int) -> void:
	_small.deposita(_into, from, from + GIRI)


func _beds() -> void:
	var set_of := _rd.uniform_set_create(
		[
			Minuteria._sampled(0, _into.maschera, _sharp), Minuteria._sampled(1, _into.deposito, _sharp),
			Minuteria._sampled(2, _temp.road_a, _sharp), Minuteria._sampled(3, _into.colore, _sharp),
			Minuteria._image(4, _into.mucchi),
		],
		_shaders.letti_piane, 0
	)
	var push := PackedFloat32Array([_corner.x, _corner.y, LATO / TEXEL_MAPPE, LIBERO]).to_byte_array()
	_dispatch("letti_piane", set_of, push, Vector2i.ONE * TEXEL_MAPPE)
	_rd.free_rid(set_of)


func _rd_of(texture: Texture2D) -> RID:
	return RenderingServer.texture_get_rd_texture(texture.get_rid())


func _picture(format: RenderingDevice.DataFormat, side: int) -> RID:
	return FinestraMinuta.texture(_rd, format, side)
