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
const FAMILIES := 5
const KINDS := 13
## Room over and under the ground for the box of the lists (m).
const ROOM_HIGH := 1.0
const STEPS_AT := 64 + 96 + 16 * 9
const KINDS_AT := STEPS_AT + FAMILIES * 16
const FRAME_BYTES := KINDS_AT + KINDS * 48
const MOST_SQUARES := 8192
const COMMAND := 5
const FLOATS := 16
const ROUNDS := 240
## Side of a tile of the map of the nearest depth (pixels), as in comune.glslinc.
const TILE := 32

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
## Smaller things cast their sun shadow only on the map around the camera (cast_sun in semina_corpo.glslinc).
@export var ombra_minima := 0.0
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
## Makes `lato_colore` texels of colour of the ground in every window, for the shaders. 0: none.
var lato_colore := 0
var livelli_colore := 5
## The stones, leaves and so on read these too (textures by name), as the rules of a land ask.
var extra: Dictionary[StringName, Texture] = {}

## Multiplies the room in the lists (the comparison needs more).
@export var spazio := 1.0
## Side of the map of contact darkening and its texel (m).
@export var lato_contatto := 1024
@export var texel_contatto := 0.012

## Share of open sky and of sun around the camera, who took the sun and from how far (RGBA8) and where it is: x, z of its corner, 1 / side in metres.
var cielo_aperto := Texture2DRD.new()
var finestra_contatto := Vector3.ZERO
## Leaves, grit, hollow and damp of the ground (RGBA8).
var deposito := Texture2DRD.new()

var forme: Array[FormeMinute] = []

var _rd: RenderingDevice
## FarDepth or ProfonditaPrima: the same members, no class in common.
var _depth: Variant
var _here := (get_script() as Script).resource_path.get_base_dir()
var _sun: DirectionalLight3D
## The window in use. The other one, if any, is being filled by whoever calls `scambia`.
var finestra: FinestraMinuta
var _piles: Array[RID] = []
var _tiles: RID
var _tiles_size := Vector2i.ZERO
var _air: WorldEnvironment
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
var _suns: RID
var _open: RID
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


## Moves the window of land: maps of the same side for another corner, all in this frame. The things
## keep their places, because these depend on the world and not on the window. For a game that walks:
## fill another FinestraMinuta over many frames (`deposita`) and give it to `scambia`.
func aggiorna(height: Image, mask: Image, corner: Vector2, bed: Image = null) -> void:
	assert(height.get_width() == finestra.lato, "aggiorna: the side of the maps cannot change")
	var old := finestra
	var next := _window_of(height, mask, corner, finestra.passo, bed)
	RenderingServer.call_on_render_thread(deposita.bind(next, 0, ROUNDS + 2))
	RenderingServer.force_sync()
	scambia(next)
	old.libera(_rd)


## Puts another window in front, in a single frame. Main thread; the old one is the caller's.
func scambia(next: FinestraMinuta) -> void:
	finestra = next
	deposito = next.vista_deposito
	var box := _box()
	for node: MultiMeshInstance3D in _nodes + _shadow_nodes:
		if node != null:
			node.custom_aabb = box
			_window(node.material_override as ShaderMaterial)


## An empty window like the one in use.
func finestra_vuota(side: int, texel: float) -> FinestraMinuta:
	var made := FinestraMinuta.new()
	made.passo = texel
	RenderingServer.call_on_render_thread(made.crea.bind(_rd, side, lato_colore, livelli_colore))
	RenderingServer.force_sync()
	made.mostra()
	return made


func _window_of(height: Image, mask: Image, corner: Vector2, texel: float, bed: Image) -> FinestraMinuta:
	var made := finestra_vuota(height.get_width(), texel)
	made.angolo = corner
	made.basso = INF
	made.alto = -INF
	for one in height.get_data().to_float32_array():
		made.basso = minf(made.basso, one)
		made.alto = maxf(made.alto, one)
	var fill := func() -> void:
		_rd.texture_update(made.altezza, 0, height.get_data())
		_rd.texture_update(made.letto, 0, (bed if bed != null else height).get_data())
		_rd.texture_update(made.maschera, 0, mask.get_data())
	RenderingServer.call_on_render_thread(fill)
	return made


## Builds shapes and lists for a square piece of land. `height`: FORMAT_RF, one texel per vertex of
## the drawn ground. `mask`: RGBA8 of the same side, path, grass, tree cover, free distance from
## walls and trunks (1 = two metres or more). `corner` is the place of texel 0. `bed` (RF): the
## height over which leaves and grit settle, when the ground has painted ruts that `height` ignores.
func prepara(
	height: Image, mask: Image, corner: Vector2, texel: float, world: WorldEnvironment, sun: DirectionalLight3D,
	bed: Image = null
) -> void:
	_rd = RenderingServer.get_rendering_device()
	var first := _window_of(height, mask, corner, texel, bed)
	prepara_con(first, world, sun)
	RenderingServer.call_on_render_thread(deposita.bind(first, 0, ROUNDS + 2))
	RenderingServer.force_sync()


## The same with a window that is already full, or that will be before the next frame.
func prepara_con(first: FinestraMinuta, world: WorldEnvironment, sun: DirectionalLight3D) -> void:
	_rd = RenderingServer.get_rendering_device()
	if generi == null:
		generi = GeneriMinuti.new()
	_sun = sun
	_air = world
	finestra = first
	deposito = first.vista_deposito
	var box := _box()
	for family in generi.forme.size():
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
		_depth = load(_here + "/profondita.gd").new()
		_attach(true)
	RenderingServer.call_on_render_thread(_build)
	RenderingServer.force_sync()
	cielo_aperto.texture_rd_rid = _open
	if is_inside_tree() and not RenderingServer.frame_pre_draw.is_connected(_before_frame):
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
	return {
		liste = lists,
		forme = shapes,
		contatto = lato_contatto * lato_contatto * 12,
		finestra = finestra.bytes(),
		riquadri = KINDS * MOST_SQUARES * 8 + _tiles_size.x * _tiles_size.y * 4,
	}


# A tight box: the sun fits the depth of its shadow maps to the boxes of what casts.
func _box() -> AABB:
	var side := finestra.lato * finestra.passo
	return AABB(
		Vector3(finestra.angolo.x, finestra.basso - ROOM_HIGH, finestra.angolo.y),
		Vector3(side, finestra.alto - finestra.basso + 2.0 * ROOM_HIGH, side)
	)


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
	paint.set_shader_parameter(&"open_sky", cielo_aperto)
	paint.set_shader_parameter(&"open_sky_sharp", cielo_aperto)
	for name_of in extra:
		paint.set_shader_parameter(name_of, extra[name_of])
	_window(paint)
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.material_override = paint
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.custom_aabb = box
	add_child(node)
	return node


func _window(paint: ShaderMaterial) -> void:
	var side := finestra.lato * finestra.passo
	paint.set_shader_parameter(&"ground_window", Vector3(finestra.angolo.x, finestra.angolo.y, 1.0 / side))
	paint.set_shader_parameter(&"land_height", finestra.vista_altezza)
	paint.set_shader_parameter(&"heaps_map", finestra.vista_mucchi)
	if finestra.colore.is_valid():
		paint.set_shader_parameter(&"ground_colour", finestra.vista_colore)


func _build() -> void:
	for path: String in ["deposito", "riquadri", "semina", "ombra_contatto", "chiudi", "vicino"]:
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
	var all_rooms := _rooms.duplicate()
	all_rooms.resize(FAMILIES * LISTS)
	_counts_room = _keep(_rd.storage_buffer_create(FAMILIES * LISTS * 4, all_rooms.to_byte_array()))
	_sums = _keep(_picture(RenderingDevice.DATA_FORMAT_R32_UINT, lato_contatto))
	_suns = _keep(_picture(RenderingDevice.DATA_FORMAT_R32_UINT, lato_contatto))
	_open = _keep(_picture(RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM, lato_contatto))
	_rd.texture_clear(_sums, Color(0, 0, 0, 0), 0, 1, 0, 1)
	_rd.texture_clear(_suns, Color(0, 0, 0, 0), 0, 1, 0, 1)
	_rd.texture_clear(_open, Color(1, 1, 0, 0), 0, 1, 0, 1)
	var blank := _keep(_rd.storage_buffer_create(64))
	for family in _shadow_nodes.size():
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
	_seed_set = _rd.uniform_set_create([_buffer(0, _squares), _buffer(1, _counts), _image(2, _sums), _image(3, _suns)], _shaders.semina, 1)
	_shade_set = _rd.uniform_set_create([_image(0, _sums), _image(1, _open), _image(2, _suns)], _shaders.ombra_contatto, 0)
	_close_works = _rd.uniform_set_create([_buffer(0, _works), _buffer(1, _works_room)], _shaders.chiudi, 0)
	_close_counts = _rd.uniform_set_create([_buffer(0, _counts), _buffer(1, _counts_room)], _shaders.chiudi, 0)
	_ready_to_go = true


## Lets leaves and grit settle in a window: steps `from` to `to` (excluded) of ROUNDS + 2. All of
## them may go in one frame, or a few a frame. Render thread.
func deposita(into: FinestraMinuta, from: int, to: int) -> void:
	var side := into.lato
	if from == 0:
		FinestraMinuta.butta(_rd, _piles)
		_piles = [
			_picture(RenderingDevice.DATA_FORMAT_R32G32B32A32_SFLOAT, side),
			_picture(RenderingDevice.DATA_FORMAT_R32G32B32A32_SFLOAT, side)
		]
	var sets: Array[RID] = []
	for turn in 2:
		sets.append(
			_rd.uniform_set_create(
				[
					_sampled(0, into.letto, _nearest), _sampled(1, into.maschera, _nearest),
					_image(2, _piles[1 - turn]), _image(3, _piles[turn]), _image(4, into.deposito)
				],
				_shaders.deposito, 0
			)
		)
	var first := (into.angolo / into.passo).round()
	for i in range(from, mini(to, ROUNDS + 2)):
		var step := 0 if i == 0 else (2 if i == ROUNDS + 1 else 1)
		var push := PackedByteArray()
		push.resize(64)
		push.encode_s32(0, step)
		push.encode_s32(4, side)
		push.encode_float(8, into.passo)
		push.encode_float(12, 0.22)
		_floats(push, 16, [9.0, 0.35, 0.9, 0, 4.0, 0.5, 0.55, 0, 0.012, 0.005, first.x, first.y])
		_run("deposito", {0: sets[i % 2]}, push, Vector3i(ceili(side / 8.0), ceili(side / 8.0), 1))
	if to >= ROUNDS + 2:
		if OS.has_environment("MINUTERIA_MASSA"):
			for i in 2:
				var data := _rd.texture_get_data(_piles[(ROUNDS + i) % 2], 0).to_float32_array()
				prints("massa", i, _sum(data, 0), _sum(data, 1))
		FinestraMinuta.butta(_rd, _piles)
		_piles.clear()
	else:
		FinestraMinuta.butta(_rd, sets)


func _sum(data: PackedFloat32Array, first: int) -> float:
	var sum := 0.0
	for i in range(first, data.size(), 4):
		sum += data[i]
	return sum


# Out of the tree it stops and lets go of the camera of the land; everything it made stays, so that
# putting it back is enough to go on. What it made goes when the node is freed.
func _exit_tree() -> void:
	if RenderingServer.frame_pre_draw.is_connected(_before_frame):
		RenderingServer.frame_pre_draw.disconnect(_before_frame)
	_attach(false)


func _enter_tree() -> void:
	if _ready_to_go:
		_attach(true)
		RenderingServer.frame_pre_draw.connect(_before_frame)


# Puts our pass on the compositor of the land, or takes it away.
func _attach(on: bool) -> void:
	if _depth == null or _air == null or not is_instance_valid(_air):
		return
	if on and _air.compositor == null:
		_air.compositor = Compositor.new()
	if _air.compositor == null:
		return
	var others := _air.compositor.compositor_effects.filter(func(one: CompositorEffect) -> bool: return one != _depth)
	if on:
		others.append(_depth)
	_air.compositor.compositor_effects = others


func _notification(what: int) -> void:
	if what != NOTIFICATION_PREDELETE or _rd == null or not _ready_to_go:
		return
	cielo_aperto.texture_rd_rid = RID()
	# Sets first; the engine does not free the commands of a MultiMesh (4.7.2).
	var all: Array[RID] = []
	for rid: RID in _out_sets + [_list_set, _seed_set, _shade_set, _close_works, _close_counts]:
		if _rd.uniform_set_is_valid(rid):
			all.append(rid)
	all.append_array(_commands)
	all.append_array(_piles)
	all.append(_tiles)
	_own.reverse()
	all.append_array(_own)
	if finestra != null:
		finestra.libera(_rd)
	RenderingServer.call_on_render_thread(FinestraMinuta.butta.bind(_rd, all))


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
	# Metres a shadow runs for a metre of height, on the ground.
	var to_sun := _sun.global_basis.z if _sun != null else Vector3.UP
	var fall := (-Vector2(to_sun.x, to_sun.z) / maxf(to_sun.y, 0.05)).limit_length(3.0)
	for ground in suoli:
		RenderingServer.material_set_param(ground, &"contact_window", finestra_contatto)
	for node in _nodes:
		if node != null:
			var paint := node.material_override.get_rid()
			RenderingServer.material_set_param(paint, &"contact_window", finestra_contatto)
			RenderingServer.material_set_param(paint, &"sun_fall", fall)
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
	# depth = b / w - a for whatever the camera saw at the distance w: b is the depth row at the eye.
	var line := Vector2.ZERO
	var last := Vector3.ZERO
	if hides:
		last = _depth.eye
		var view: Projection = _depth.view
		var at_eye := view * Vector4(last.x, last.y, last.z, 1.0)
		var beyond := last + Vector3(view.x.w, view.y.w, view.z.w)
		var there := view * Vector4(beyond.x, beyond.y, beyond.z, 1.0)
		line = Vector2((at_eye.z - there.z) / there.w, at_eye.z)
	var moved: float = eye.distance_to(_depth.eye) if hides else 0.0
	_floats(bytes_of, 160, [
		eye.x, eye.y, eye.z, reach,
		_depth.size.x if hides else 0, _depth.size.y if hides else 0, _depth.levels if hides else 0, 1.0 if hides else 0.0,
		moved, 1.0 if verita else 0.0, 1.0 if ombra_contatto else 0.0, pixel_ombra,
		sun.x, sun.y, sun.z, finezza,
		corner.x, corner.y, texel_contatto, lato_contatto,
		finestra.angolo.x, finestra.angolo.y, finestra.passo, finestra.lato,
		pixel_nascita, pixel_primo, crescita, diradamento,
		last.x, last.y, last.z, line.y, line.x, ombra_minima, 0, 0,
	])
	for family in generi.passi.size():
		var step := generi.passi[family]
		_floats(bytes_of, STEPS_AT + family * 16, [step.x, step.y, step.z, step.w])
	var kinds := generi.tutti.size()
	for i in kinds:
		var kind := generi.tutti[i]
		_floats(bytes_of, KINDS_AT + i * 48, [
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

	if hides:
		_find_nearest(moved)
	var find := _frame_set("riquadri", hides)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipes.riquadri)
	_rd.compute_list_bind_uniform_set(list, find, 0)
	_rd.compute_list_bind_uniform_set(list, _list_set, 1)
	for i in kinds:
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
	for i in kinds:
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


# The nearest depth of every tile: only while the eye moves.
func _find_nearest(moved: float) -> void:
	var full: Vector2i = _depth.size
	var size := Vector2i(ceili(full.x / float(TILE)), ceili(full.y / float(TILE)))
	if size != _tiles_size:
		FinestraMinuta.butta(_rd, [_tiles] as Array[RID])
		var form := RDTextureFormat.new()
		form.format = RenderingDevice.DATA_FORMAT_R32_SFLOAT
		form.width = size.x
		form.height = size.y
		form.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		_tiles = _rd.texture_create(form, RDTextureView.new())
		_tiles_size = size
	if moved == 0.0:
		return
	var half := Vector2i((full.x + 1) / 2, (full.y + 1) / 2)
	var set_of := UniformSetCacheRD.get_cache(_shaders.vicino, 0, [_sampled(0, _depth.map, _nearest), _image(1, _tiles)])
	_run("vicino", {0: set_of}, PackedInt32Array([half.x, half.y, 1, 0]).to_byte_array(), Vector3i(ceili(size.x / 8.0), ceili(size.y / 8.0), 1))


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
		_sampled(1, finestra.altezza, _nearest),
		_sampled(2, finestra.maschera, _smooth),
		_sampled(3, finestra.deposito, _smooth),
		_sampled(4, _depth.map if hides else white, _nearest),
		_sampled(7, _tiles if hides else white, _nearest),
	]
	if shader == "semina" and semina:
		all.append(_sampled(5, finestra.colore, _nearest))
		all.append(_sampled(6, finestra.mucchi, _smooth))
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
	for family in _shadow_nodes.size():
		out.append(numbers.slice(family * LISTS, family * LISTS + LISTS))


func _keep(rid: RID) -> RID:
	_own.append(rid)
	return rid


func _picture(format: RenderingDevice.DataFormat, side: int) -> RID:
	return FinestraMinuta.texture(_rd, format, side)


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
