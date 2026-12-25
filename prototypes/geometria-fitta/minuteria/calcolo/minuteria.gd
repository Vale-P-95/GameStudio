# PROTOTYPE - NOT FOR PRODUCTION
## Fills the ground around the camera with stones, leaves, twigs and tufts of real geometry.
##
## Nothing is stored: the graphics card works out again, every frame, what lies in each cell of a
## grid fixed to the world, and writes only what can be seen in a few indirect MultiMeshes.
## Give it the maps in the inspector (`altezza`, `maschera`, `angolo`, `passo`, `sole`, `ambiente`) and
## it starts by itself, or from code:
##     var small := Minuteria.new()
##     add_child(small)
##     small.prepara(height_image, mask_image, Vector2(-32, -32), 0.125, world_environment, sun)
## `TerrenoMinuteria` bakes the two images from a Terrain3D; `aggiorna` moves the window of land.
##     ground_material.set_shader_parameter("open_sky", small.cielo_aperto)
## In another project (see gioco/): `generi`, `pittura` (shaders of stones and plants), `semina`
## (the rules of where things lie), `profondita` (a depth pyramid that exists already), `letto` and
## `suoli` may be set before `prepara`.
## Not thread-safe: call from the main thread. Needs Forward+ or Mobile.
class_name Minuteria
extends Node3D

const LISTS := 5
const FAMILIES := 4
const KINDS := 10
## Room over and under the ground for the box of the lists (m).
const ROOM_HIGH := 1.0
const FRAME_BYTES := 64 + 96 + 16 * 7 + 64 + KINDS * 48
const MOST_SQUARES := 8192
const COMMAND := 5
const FLOATS := 16
const ROUNDS := 240

@export_group("Terreno")
## Height of the ground, one texel a vertex (RF), the mask (RGBA8: path, grass, tree cover, free
## distance / 2 m), the place x, z of texel 0 and the metres of a texel.
@export var altezza: Texture2D
@export var maschera: Texture2D
@export var angolo := Vector2(-32, -32)
@export var passo := 0.125
@export var sole: DirectionalLight3D
## Its compositor gets the pass that keeps the depth of the last frame. Without it nothing is hidden.
@export var ambiente: WorldEnvironment
@export_group("Resa")
## Pixels a thing is wide when it appears.
@export var pixel_nascita := 1.5
## Small things may appear once they would be this wide at full size.
@export var pixel_primo := 2.2
## Share of the distance over which a thing grows to its size.
@export_range(0.1, 0.9) var crescita := 0.45
## The first things of a kind are missing from this share of its distance on.
@export_range(0.1, 1.0) var diradamento := 0.4
## Pixels from which a thing casts a sun shadow (full at twice as many).
@export var pixel_ombra := 13.0
## 1 = normal; 2 asks for finer meshes at half the size.
@export var finezza := 1.0
## Everything at full size within the limits, nothing hidden: to compare against.
@export var verita := false
@export var usa_profondita := true
## Off: things outside the view are written too. Only to count what the frustum saves.
@export var usa_inquadratura := true
@export var ombra_contatto := true
## Colours shared with the ground.
@export var tavolozza := TavolozzaSuolo.new()
## What lies on the ground. Null: the kinds of the prototype.
var generi: GeneriMinuti
## Shaders of stones and of plants, and the pass that sows, when they are not those of the prototype.
var pittura: Array[Shader] = []
var semina := ""
## A compositor effect that keeps the farthest depth of the last frame, already in the scene
## (`map`, `size`, `levels`, `view`, `eye`: src/rendering/far_depth.gd). Null: one of our own.
var profondita: CompositorEffect
## RIDs of the ground materials that read `contact_window`, where it is not a global of the project.
var suoli: Array[RID] = []
## Colour of the ground, 1024 or more texels a side over the same window (RGBA8), for the shaders.
var colore: Texture2D

## Multiplies the room in the lists (the comparison needs more).
@export var spazio := 1.0
## Side of the map of contact darkening and its texel (m).
@export var lato_contatto := 1024
@export var texel_contatto := 0.012

## Share of open sky around the camera (R8) and where it is: x, z of its corner, 1 / side in metres.
var cielo_aperto := Texture2DRD.new()
var finestra_contatto := Vector3.ZERO
## Leaves, grit, hollow and damp of the ground (RGBA8).
var deposito := Texture2DRD.new()

var forme: Array[FormeMinute] = []

var _rd: RenderingDevice
## FarDepth or ProfonditaPrima: the same members, no class in common.
var _depth: Variant
var _here := (get_script() as Script).resource_path.get_base_dir()
var _bed: ImageTexture
var _sun: DirectionalLight3D
var _height: ImageTexture
var _mask: ImageTexture
var _land := Vector4.ZERO
var _nodes: Array[MultiMeshInstance3D] = []
var _shadow_nodes: Array[MultiMeshInstance3D] = []
var _rooms: PackedInt32Array = []
var _own: Array[RID] = []
var _commands: Array[RID] = []
var _pipes: Dictionary[String, RID] = {}
var _shaders: Dictionary[String, RID] = {}
var _frame: RID
var _squares: RID
var _works: RID
var _works_room: RID
var _counts: RID
var _counts_room: RID
var _sums: RID
var _open: RID
var _litter: RID
var _nearest: RID
var _smooth: RID
var _out_sets: Array[RID] = []
var _list_set: RID
var _seed_set: RID
var _shade_set: RID
var _close_works: RID
var _close_counts: RID
var _ready_to_go := false


func _ready() -> void:
	if altezza != null and maschera != null and not _ready_to_go:
		prepara(altezza.get_image(), maschera.get_image(), angolo, passo, ambiente, sole)


## Moves the window of land: maps of the same side for another corner. The things keep their places,
## because these depend on the world and not on the window; the litter settles again (242 dispatches
## in one frame), so call it before the camera comes within the limits of the border.
func aggiorna(height: Image, mask: Image, corner: Vector2, bed: Image = null) -> void:
	assert(height.get_width() == int(_land.w), "aggiorna: the side of the maps cannot change")
	_height.update(height)
	_mask.update(mask)
	if bed != null:
		_bed.update(bed)
	_land.x = corner.x
	_land.y = corner.y
	var box := _box_of(height)
	for node: MultiMeshInstance3D in _nodes + _shadow_nodes:
		if node != null:
			node.custom_aabb = box
			_window(node.material_override as ShaderMaterial)
	RenderingServer.call_on_render_thread(_settle)


## Builds shapes and lists for a square piece of land. `height`: FORMAT_RF, one texel per vertex of
## the drawn ground. `mask`: RGBA8 of the same side, path, grass, tree cover, free distance from
## walls and trunks (1 = two metres or more). `corner` is the place of texel 0. `bed` (RF): the
## height over which leaves and grit settle, when the ground has painted ruts that `height` ignores.
func prepara(
	height: Image, mask: Image, corner: Vector2, texel: float, world: WorldEnvironment, sun: DirectionalLight3D,
	bed: Image = null
) -> void:
	if generi == null:
		generi = GeneriMinuti.new()
	_sun = sun
	_height = ImageTexture.create_from_image(height)
	_mask = ImageTexture.create_from_image(mask)
	_bed = ImageTexture.create_from_image(bed) if bed != null else _height
	_land = Vector4(corner.x, corner.y, texel, height.get_width())
	var box := _box_of(height)
	for family in FAMILIES:
		var made := FormeMinute.crea(generi.forme[family])
		forme.append(made)
		for level in 4:
			var room := int(generi.posti[family][level] * spazio)
			_rooms.append(room)
			_nodes.append(_list_node(made, family, level, room, box) if room > 0 else null)
		var shadow_room := int(generi.posti[family][4] * spazio)
		_rooms.append(shadow_room)
		var node := _list_node(made, family, generi.ombra[family], shadow_room, box)
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		_shadow_nodes.append(node)
	if usa_profondita and profondita != null:
		_depth = profondita
	elif usa_profondita and world != null:
		if world.compositor == null:
			world.compositor = Compositor.new()
		_depth = load(_here + "/profondita.gd").new()
		world.compositor.compositor_effects += [_depth]
	RenderingServer.call_on_render_thread(_build)
	RenderingServer.force_sync()
	cielo_aperto.texture_rd_rid = _open
	deposito.texture_rd_rid = _litter
	RenderingServer.frame_pre_draw.connect(_before_frame)


## Shows or hides everything.
func accendi(on: bool) -> void:
	visible = on


## The material of a mesh of a family, to draw the same shapes elsewhere.
func materiale(family: int, level: int) -> Material:
	return _nodes[family * 4 + level].material_override


## Instances written in the last frame for each mesh: [family][0-3 = meshes, 4 = shadow].
## Stops the card: for tools only.
func conta() -> Array[PackedInt32Array]:
	var out: Array[PackedInt32Array] = []
	RenderingServer.call_on_render_thread(_ask.bind(out))
	RenderingServer.force_sync()
	return out


## The 16 floats of every instance of a list, as drawn. Stops the card: for tools only.
func leggi(family: int, level: int, count: int) -> PackedFloat32Array:
	var node := _shadow_nodes[family] if level == 4 else _nodes[family * 4 + level]
	if node == null or count == 0:
		return PackedFloat32Array()
	var out: Array[PackedByteArray] = []
	RenderingServer.call_on_render_thread(
		func() -> void:
			var rid := RenderingServer.multimesh_get_buffer_rd_rid(node.multimesh.get_rid())
			out.append(_rd.buffer_get_data(rid, 0, count * FLOATS * 4))
	)
	RenderingServer.force_sync()
	return out[0].to_float32_array()


## Bytes on the graphics card, by use.
func bytes() -> Dictionary:
	var lists := 0
	for room in _rooms:
		lists += room * FLOATS * 4
	var shapes := 0
	for one in forme:
		shapes += one.bytes()
	var land := int(_land.w * _land.w)
	return {
		liste = lists,
		forme = shapes,
		contatto = lato_contatto * lato_contatto * 5,
		mappe_terreno = land * (4 + 4 + 4),
		riquadri = KINDS * MOST_SQUARES * 8,
	}


# A tight box: the sun fits the depth of its shadow maps to the boxes of what casts.
func _box_of(height: Image) -> AABB:
	var low := INF
	var high := -INF
	for one in height.get_data().to_float32_array():
		low = minf(low, one)
		high = maxf(high, one)
	var side := _land.w * _land.z
	return AABB(Vector3(_land.x, low - ROOM_HIGH, _land.y), Vector3(side, high - low + 2.0 * ROOM_HIGH, side))


func _list_node(made: FormeMinute, family: int, level: int, room: int, box: AABB) -> MultiMeshInstance3D:
	var many := MultiMesh.new()
	RenderingServer.multimesh_allocate_data(many.get_rid(), room, RenderingServer.MULTIMESH_TRANSFORM_3D, false, true, true)
	many.mesh = made.meshes[level]
	var paint := ShaderMaterial.new()
	var own := "sassi" if family == 0 else "piante"
	paint.shader = pittura[mini(family, 1)] if pittura else load("%s/../forme/%s.gdshader" % [_here, own])
	paint.set_shader_parameter(&"shapes", made.shapes)
	tavolozza.applica(paint)
	paint.set_shader_parameter(&"newest", made.newest[level])
	var coarser := mini(level + 1, made.swells.size() - 1)
	paint.set_shader_parameter(&"swell", Vector2(made.swells[level], made.swells[coarser]))
	if family > 0:
		paint.set_shader_parameter(&"family", family)
	if colore != null:
		paint.set_shader_parameter(&"ground_colour", colore)
	_window(paint)
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.material_override = paint
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = box
	add_child(node)
	return node


func _window(paint: ShaderMaterial) -> void:
	paint.set_shader_parameter(&"ground_window", Vector3(_land.x, _land.y, 1.0 / (_land.z * _land.w)))


func _build() -> void:
	_rd = RenderingServer.get_rendering_device()
	for path: String in ["deposito", "riquadri", "semina", "ombra_contatto", "chiudi"]:
		var file: RDShaderFile = load(semina if path == "semina" and semina else "%s/%s.glsl" % [_here, path])
		_shaders[path] = _keep(_rd.shader_create_from_spirv(file.get_spirv()))
		_pipes[path] = _rd.compute_pipeline_create(_shaders[path])
	_nearest = _keep(_rd.sampler_create(RDSamplerState.new()))
	var state := RDSamplerState.new()
	state.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	state.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	_smooth = _keep(_rd.sampler_create(state))
	_frame = _keep(_rd.uniform_buffer_create(FRAME_BYTES))
	_squares = _keep(_rd.storage_buffer_create(KINDS * MOST_SQUARES * 8))
	_works = _keep(
		_rd.storage_buffer_create(KINDS * 16, PackedByteArray(), RenderingDevice.STORAGE_BUFFER_USAGE_DISPATCH_INDIRECT)
	)
	var limits := PackedInt32Array()
	for kind in KINDS:
		limits.append_array([MOST_SQUARES, 1, 1, 0])
	_works_room = _keep(_rd.storage_buffer_create(limits.size() * 4, limits.to_byte_array()))
	_counts = _keep(_rd.storage_buffer_create(FAMILIES * LISTS * 4))
	_counts_room = _keep(_rd.storage_buffer_create(FAMILIES * LISTS * 4, _rooms.to_byte_array()))
	_sums = _keep(_picture(RenderingDevice.DATA_FORMAT_R32_UINT, lato_contatto))
	_open = _keep(_picture(RenderingDevice.DATA_FORMAT_R8_UNORM, lato_contatto))
	_rd.texture_clear(_sums, Color(0, 0, 0, 0), 0, 1, 0, 1)
	_litter = _keep(_picture(RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM, int(_land.w)))
	_settle()
	var blank := _keep(_rd.storage_buffer_create(64))
	for family in FAMILIES:
		var set_of: Array[RDUniform] = []
		for list in LISTS:
			var node := _shadow_nodes[family] if list == 4 else _nodes[family * 4 + list]
			var store := blank
			var command := RID()
			if node != null:
				store = RenderingServer.multimesh_get_buffer_rd_rid(node.multimesh.get_rid())
				command = RenderingServer.multimesh_get_command_buffer_rd_rid(node.multimesh.get_rid())
			_commands.append(command)
			set_of.append(_buffer(list, store))
		_out_sets.append(_rd.uniform_set_create(set_of, _shaders.semina, 2))
	_list_set = _rd.uniform_set_create([_buffer(0, _squares), _buffer(1, _works)], _shaders.riquadri, 1)
	_seed_set = _rd.uniform_set_create([_buffer(0, _squares), _buffer(1, _counts), _image(2, _sums)], _shaders.semina, 1)
	_shade_set = _rd.uniform_set_create([_image(0, _sums), _image(1, _open)], _shaders.ombra_contatto, 0)
	_close_works = _rd.uniform_set_create([_buffer(0, _works), _buffer(1, _works_room)], _shaders.chiudi, 0)
	_close_counts = _rd.uniform_set_create([_buffer(0, _counts), _buffer(1, _counts_room)], _shaders.chiudi, 0)
	_ready_to_go = true


# Lets leaves and grit settle: once for a piece of land.
func _settle() -> void:
	var side := int(_land.w)
	var pair: Array[RID] = [
		_picture(RenderingDevice.DATA_FORMAT_R32G32B32A32_SFLOAT, side),
		_picture(RenderingDevice.DATA_FORMAT_R32G32B32A32_SFLOAT, side)
	]
	var height := RenderingServer.texture_get_rd_texture(_bed.get_rid())
	var mask := RenderingServer.texture_get_rd_texture(_mask.get_rid())
	var sets: Array[RID] = []
	for turn in 2:
		sets.append(
			_rd.uniform_set_create(
				[_sampled(0, height, _nearest), _sampled(1, mask, _nearest), _image(2, pair[1 - turn]), _image(3, pair[turn]), _image(4, _litter)],
				_shaders.deposito, 0
			)
		)
	for i in ROUNDS + 2:
		var step := 0 if i == 0 else (2 if i == ROUNDS + 1 else 1)
		var push := PackedByteArray()
		push.resize(64)
		push.encode_s32(0, step)
		push.encode_s32(4, side)
		push.encode_float(8, _land.z)
		push.encode_float(12, 0.22)
		_floats(push, 16, [9.0, 0.35, 0.9, 0, 4.0, 0.5, 0.55, 0, 0.012, 0.005, 0, 0])
		_run("deposito", {0: sets[i % 2]}, push, Vector3i(ceili(side / 8.0), ceili(side / 8.0), 1))
	if OS.has_environment("MINUTERIA_MASSA"):
		for i in 2:
			var data := _rd.texture_get_data(pair[(ROUNDS + i) % 2], 0).to_float32_array()
			prints("massa", i, _sum(data, 0), _sum(data, 1))
	for rid in sets + pair:
		_rd.free_rid(rid)


func _sum(data: PackedFloat32Array, first: int) -> float:
	var sum := 0.0
	for i in range(first, data.size(), 4):
		sum += data[i]
	return sum


func _exit_tree() -> void:
	if RenderingServer.frame_pre_draw.is_connected(_before_frame):
		RenderingServer.frame_pre_draw.disconnect(_before_frame)
	cielo_aperto.texture_rd_rid = RID()
	deposito.texture_rd_rid = RID()
	for node: Node in get_children():
		node.free()
	RenderingServer.call_on_render_thread(_release)
	RenderingServer.force_sync()


func _release() -> void:
	for rid in _out_sets + [_list_set, _seed_set, _shade_set, _close_works, _close_counts]:
		if rid.is_valid() and _rd.uniform_set_is_valid(rid):
			_rd.free_rid(rid)
	# The engine does not free the commands of a MultiMesh (4.7.2).
	for rid in _commands:
		if rid.is_valid():
			_rd.free_rid(rid)
	_own.reverse()
	for rid in _own:
		_rd.free_rid(rid)


func _before_frame() -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or not _ready_to_go or not is_visible_in_tree():
		return
	var place := camera.get_global_transform_interpolated()
	var size := Vector2(get_viewport().size) * get_viewport().scaling_3d_scale
	var reach := size.y * camera.get_camera_projection().y.y * 0.5
	# The map of contact lies ahead of the eye, on whole texels.
	var wide := lato_contatto * texel_contatto
	var ahead := -place.basis.z
	var middle := Vector2(place.origin.x, place.origin.z) + Vector2(ahead.x, ahead.z) * wide * 0.36
	var corner := ((middle - Vector2.ONE * wide * 0.5) / texel_contatto).floor()
	finestra_contatto = Vector3(corner.x * texel_contatto, corner.y * texel_contatto, 1.0 / wide)
	for ground in suoli:
		RenderingServer.material_set_param(ground, &"contact_window", finestra_contatto)
	if suoli.is_empty():
		RenderingServer.global_shader_parameter_set(&"contact_window", finestra_contatto)
	RenderingServer.call_on_render_thread(
		_sow.bind(camera.get_frustum(), place.origin, reach, corner, _sun.global_basis.z if _sun != null else Vector3.UP)
	)


func _sow(planes: Array[Plane], eye: Vector3, reach: float, corner: Vector2, sun: Vector3) -> void:
	var hides: bool = usa_profondita and _depth != null and _depth.map.is_valid()
	var bytes_of := PackedByteArray()
	bytes_of.resize(FRAME_BYTES)
	if hides:
		for column in 4:
			for row in 4:
				bytes_of.encode_float((column * 4 + row) * 4, _depth.view[column][row])
	for i in 6:
		_floats(bytes_of, 64 + i * 16, [planes[i].normal.x, planes[i].normal.y, planes[i].normal.z, planes[i].d if usa_inquadratura else 1e6])
	var moved: float = eye.distance_to(_depth.eye) if hides else 0.0
	_floats(bytes_of, 160, [
		eye.x, eye.y, eye.z, reach,
		_depth.size.x if hides else 0, _depth.size.y if hides else 0, _depth.levels if hides else 0, 1.0 if hides else 0.0,
		moved, 1.0 if verita else 0.0, 1.0 if ombra_contatto else 0.0, pixel_ombra,
		sun.x, sun.y, sun.z, finezza,
		corner.x, corner.y, texel_contatto, lato_contatto,
		_land.x, _land.y, _land.z, _land.w,
		pixel_nascita, pixel_primo, crescita, diradamento,
	])
	for family in FAMILIES:
		var step := generi.passi[family]
		_floats(bytes_of, 272 + family * 16, [step.x, step.y, step.z, step.w])
	for i in KINDS:
		var kind := generi.tutti[i]
		_floats(bytes_of, 336 + i * 48, [
			kind.cell, kind.low, kind.high, kind.power,
			kind.family, kind.first, kind.shapes, _limit(kind, reach),
			kind.sunk, kind.tilt, kind.flat, kind.dense,
		])
	_rd.buffer_update(_frame, 0, FRAME_BYTES, bytes_of)
	var empty := PackedInt32Array()
	for i in KINDS:
		empty.append_array([0, 1, 1, 0])
	_rd.buffer_update(_works, 0, empty.size() * 4, empty.to_byte_array())
	_rd.buffer_clear(_counts, 0, FAMILIES * LISTS * 4)

	var find := _frame_set("riquadri", hides)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipes.riquadri)
	_rd.compute_list_bind_uniform_set(list, find, 0)
	_rd.compute_list_bind_uniform_set(list, _list_set, 1)
	for i in KINDS:
		var kind := generi.tutti[i]
		var wide: float = kind.cell * 8.0
		var limit := _limit(kind, reach)
		var first := Vector2i(((Vector2(eye.x, eye.z) - Vector2.ONE * limit) / wide).floor())
		var side := ceili(limit * 2.0 / wide) + 1
		var push := PackedInt32Array([first.x, first.y, side, i, i * MOST_SQUARES, MOST_SQUARES, 0, 0]).to_byte_array()
		_rd.compute_list_set_push_constant(list, push, push.size())
		_rd.compute_list_dispatch(list, ceili(side / 8.0), ceili(side / 8.0), 1)
	_rd.compute_list_end()
	_run("chiudi", {0: _close_works}, PackedInt32Array([KINDS * 4, 0, 0, 0]).to_byte_array(), Vector3i(ceili(KINDS * 4 / 32.0), 1, 1))

	var seed_set := _frame_set("semina", hides)
	list = _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipes.semina)
	_rd.compute_list_bind_uniform_set(list, seed_set, 0)
	_rd.compute_list_bind_uniform_set(list, _seed_set, 1)
	for i in KINDS:
		var family: int = generi.tutti[i].family
		_rd.compute_list_bind_uniform_set(list, _out_sets[family], 2)
		var push := PackedInt32Array([i, i * MOST_SQUARES, 0, 0])
		push.append_array(_rooms.slice(family * LISTS, family * LISTS + LISTS))
		push.append_array([0, 0, 0])
		_rd.compute_list_set_push_constant(list, push.to_byte_array(), push.size() * 4)
		_rd.compute_list_dispatch_indirect(list, _works, i * 16)
	_rd.compute_list_end()
	_run("chiudi", {0: _close_counts}, PackedInt32Array([FAMILIES * LISTS, 0, 0, 0]).to_byte_array(), Vector3i.ONE)
	for i in _commands.size():
		if _commands[i].is_valid():
			_rd.buffer_copy(_counts, _commands[i], i * 4, 4, 4)
	var groups := Vector3i(lato_contatto / 8, lato_contatto / 8, 1)
	for clean in 2:
		_run("ombra_contatto", {0: _shade_set}, PackedInt32Array([lato_contatto, clean, 0, 0]).to_byte_array(), groups)


# Farthest birth of a kind: its own limit, or where its largest thing is too small to see.
func _limit(kind: Dictionary, reach: float) -> float:
	return kind.limit if verita else minf(kind.limit, reach * kind.high / pixel_primo)


func _frame_set(shader: String, hides: bool) -> RID:
	var white := RenderingServer.texture_get_rd_texture(RenderingServer.get_white_texture())
	var one := RDUniform.new()
	one.uniform_type = RenderingDevice.UNIFORM_TYPE_UNIFORM_BUFFER
	one.binding = 0
	one.add_id(_frame)
	var all: Array[RDUniform] = [
		one,
		_sampled(1, RenderingServer.texture_get_rd_texture(_height.get_rid()), _nearest),
		_sampled(2, RenderingServer.texture_get_rd_texture(_mask.get_rid()), _smooth),
		_sampled(3, _litter, _smooth),
		_sampled(4, _depth.map if hides else white, _nearest),
	]
	if shader == "semina" and semina:
		all.append(_sampled(5, RenderingServer.texture_get_rd_texture(colore.get_rid()), _nearest))
	return UniformSetCacheRD.get_cache(_shaders[shader], 0, all)


func _run(pipe: String, sets: Dictionary, push: PackedByteArray, groups: Vector3i) -> void:
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipes[pipe])
	for i: int in sets:
		_rd.compute_list_bind_uniform_set(list, sets[i], i)
	_rd.compute_list_set_push_constant(list, push, push.size())
	_rd.compute_list_dispatch(list, groups.x, groups.y, groups.z)
	_rd.compute_list_end()


func _ask(out: Array[PackedInt32Array]) -> void:
	var numbers := _rd.buffer_get_data(_counts).to_int32_array()
	for family in FAMILIES:
		out.append(numbers.slice(family * LISTS, family * LISTS + LISTS))


func _keep(rid: RID) -> RID:
	_own.append(rid)
	return rid


func _picture(format: RenderingDevice.DataFormat, side: int) -> RID:
	var form := RDTextureFormat.new()
	form.format = format
	form.width = side
	form.height = side
	form.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT
	)
	return _rd.texture_create(form, RDTextureView.new())


static func _floats(to: PackedByteArray, at: int, numbers: Array) -> void:
	for i in numbers.size():
		to.encode_float(at + i * 4, numbers[i])


static func _buffer(binding: int, store: RID) -> RDUniform:
	var uniform := RDUniform.new()
	uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
	uniform.binding = binding
	uniform.add_id(store)
	return uniform


static func _image(binding: int, texture: RID) -> RDUniform:
	var uniform := RDUniform.new()
	uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
	uniform.binding = binding
	uniform.add_id(texture)
	return uniform


static func _sampled(binding: int, texture: RID, how: RID) -> RDUniform:
	var uniform := RDUniform.new()
	uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
	uniform.binding = binding
	uniform.add_id(how)
	uniform.add_id(texture)
	return uniform
