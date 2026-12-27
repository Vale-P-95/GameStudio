## Keeps far things from jumping into view, for every land and whatever is added later.
##
## The engine hides an instance, or a whole MultiMesh cell, at once, measuring from the centre
## of its box. So a 64 m cell of grass or rocks used to appear as one block, up to 45 m closer
## than its distance. Here the node lives longer by the radius of its box, and each thing
## draws back on its own before its distance, in the shader (`vanish`, far_fade.gdshaderinc), or
## goes away with LevelBlend if its paint is a plain one. Levels of detail keep their distances.
class_name DrawDistance
extends Node

## Ranges under this end are left alone: they belong to interiors and hand-held things (m).
const SMALLEST_END := 30.0
## Every vanishing distance is pushed this much further than the data asks.
const FARTHER := 1.15
## A thing starts to dissolve at this share of its vanishing distance.
const FADE_FROM := 0.82
const DONE := &"draw_distance_done"
## Mark of the wide cells that draw many plants from afar (ObjectPlacer): they take over only from
## their own small cells. A plant that ends at the same distance disappears, and must do it softly.
const WIDE_CELL := &"wide_cell"
## A mesh wider than this (radius, m) is a river, a cliff or a paved strip: it cannot shrink into
## its origin, and it must live until its nearest edge is as far as the data asks.
const LARGE := 12.0
## A mesh modelled further than this from its origin would slide away if it shrank into it (m).
const OFF_FOOT := 2.0
## Two levels of one thing in a container measure from the same point, within this (m).
const SAME_PLACE := 0.25
## A node with more children than this is a container of the land, not one modelled piece.
const PIECE_PARTS := 16

## Group of the far blocks (LandDressing), and their mark: distance (m) where the trees they draw
## have changed level, on the reference screen, and radius (m) of the block.
const CHANGED := &"changed_far_block"

## Last value of `plant_reach` (gradual.gdshaderinc).
static var _reach := 0.0

## Dithered copies of the plain materials, by material and distance.
var _faded: Dictionary[String, BaseMaterial3D] = {}
## Where the nodes of a container start to show, by place and distance, while the whole land is
## softened. A land holds thousands of siblings: comparing each with all the others took minutes.
var _starts: Dictionary[Node, Dictionary] = {}
var _whole_land := false


func _ready() -> void:
	var trial := 1.0 if GradualLevels.trial("w") else 2.0 if GradualLevels.trial("d") else 0.0
	RenderingServer.global_shader_parameter_set(&"plant_trial", trial)
	print("GS_PLANTS trial: ", OS.get_environment("GS_PLANTS"))
	var land := get_parent()
	_whole_land = true
	for node in land.find_children("*", "GeometryInstance3D", true, false):
		soften(node as GeometryInstance3D)
	_whole_land = false
	_starts.clear()
	get_tree().node_added.connect(_on_node_added)


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or camera.projection != Camera3D.PROJECTION_PERSPECTIVE:
		return
	var reach := reach_of(
		camera.get_camera_projection().x.x,
		width_of(get_viewport()),
		get_viewport().mesh_lod_threshold
	)
	if not is_equal_approx(reach, _reach):
		_reach = reach
		RenderingServer.global_shader_parameter_set(&"plant_reach", reach)
		for block: GeometryInstance3D in get_tree().get_nodes_in_group(CHANGED):
			block.visibility_range_begin = begin_of(block)


## Where a far block takes over: its nearest tree must have ended its change, and that comes
## farther on a larger screen.
static func begin_of(block: GeometryInstance3D) -> float:
	var changed: Vector2 = block.get_meta(CHANGED)
	return changed.x * maxf(_reach, 1.0) + changed.y


## Width (pixels) of the picture a viewport draws, the one the engine picks the levels with. Its
## texture answers with the stretch of the window counted twice: 5688 on a 2560 wide screen.
static func width_of(viewport: Viewport) -> float:
	return viewport.get_visible_rect().size.x * viewport.get_stretch_transform().get_scale().x


## How much farther than on the reference screen the engine swaps the levels of a mesh, for a
## lens (first number of the projection) and a picture `width` pixels wide.
static func reach_of(lens: float, width: float, threshold: float) -> float:
	var pixel_at_one_metre := 2.0 / (lens * width)
	return LodMesh.PIXEL_AT_ONE_METRE / (pixel_at_one_metre * maxf(threshold, 0.01))


func _on_node_added(node: Node) -> void:
	# Deferred: whoever adds a node may still set its ranges.
	if node is GeometryInstance3D and get_parent().is_ancestor_of(node):
		soften.call_deferred(node)


## Softens the far end of one instance. Safe to call twice.
func soften(node: GeometryInstance3D) -> void:
	if not is_instance_valid(node) or node.has_meta(DONE):
		return
	var end := node.visibility_range_end
	# Cards with their own alpha fade (mist, shafts) and level switches are not touched.
	if (
		end < SMALLEST_END
		or node.visibility_range_fade_mode != GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
		or _is_level_switch(node, end)
	):
		return
	node.set_meta(DONE, true)
	var vanish := end * FARTHER
	var radius := 0.0
	if node is MultiMeshInstance3D:
		var box := node.custom_aabb if node.custom_aabb.has_volume() else node.get_aabb()
		radius = _radius(box)
	else:
		var box := node.get_aabb()
		var centre := box.get_center()
		var spread := maxf(node.scale.x, node.scale.z)
		var off := Vector2(centre.x, centre.z).length() * spread
		if _radius(box) * spread > LARGE or off > OFF_FOOT:
			radius = _radius(box) * spread
	var large := radius > 0.0 and not node is MultiMeshInstance3D
	node.visibility_range_end = vanish + radius
	if node.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
		node.visibility_range_end = minf(vanish + radius, maxf(end, LandDressing.SHADOW_RANGE))
	# A large piece goes when its far edge is out of sight: nothing to shrink or dither.
	if not large:
		node.set_instance_shader_parameter(&"vanish", Vector2(vanish * FADE_FROM, vanish))
		_take_away_softly(node, vanish)


func _radius(box: AABB) -> float:
	return Vector2(box.size.x, box.size.z).length() * 0.5


## True when another node takes over where this one ends: a swap of levels, not a
## disappearance. The next level may be a sibling, or sit in a sibling scene of the same piece.
func _is_level_switch(node: GeometryInstance3D, end: float) -> bool:
	var holder := node.get_parent()
	if _takes_over(_starts_of(holder), node, end):
		return true
	var land := get_parent()
	# A piece taken out of the land before its turn has no land to climb to.
	while holder != null and holder != land and holder.get_child_count() <= PIECE_PARTS:
		for part in holder.find_children("*", "GeometryInstance3D", true, false):
			if part != node and _starts_at(part, end):
				return true
		holder = holder.get_parent()
	return false


## A container holds many things: only what stands in the same place is the next level of this one.
## By the distance alone, chairs and sacks that ended where some wall changed level were never
## softened, and a whole cell of them jumped into view.
func _takes_over(starts: Dictionary, node: GeometryInstance3D, end: float) -> bool:
	var at := _centre(node) / SAME_PLACE
	for corner in 8:
		var aside := Vector3(corner & 1, corner >> 1 & 1, corner >> 2 & 1) - Vector3.ONE * 0.5
		if starts.has(_start_key(at + aside, end)):
			return true
	return false


static func _start_key(cell: Vector3, distance: float) -> Vector4i:
	var whole := Vector3i(cell.floor())
	return Vector4i(whole.x, whole.y, whole.z, roundi(distance * 10.0))


static func _centre(node: GeometryInstance3D) -> Vector3:
	var box := node.custom_aabb if node.custom_aabb.has_volume() else node.get_aabb()
	return node.transform * box.get_center()


func _starts_at(node: Node, end: float) -> bool:
	if node.has_meta(WIDE_CELL):
		return false
	return is_equal_approx((node as GeometryInstance3D).visibility_range_begin, end)


## Where and from what distance the children of a container start to show. A node cannot take over
## from itself: it would have to start where it ends.
func _starts_of(holder: Node) -> Dictionary:
	if _whole_land and _starts.has(holder):
		return _starts[holder]
	var starts := {}
	for child in holder.get_children():
		var other := child as GeometryInstance3D
		if other == null or other.has_meta(WIDE_CELL):
			continue
		if other.visibility_range_begin > 0.0:
			starts[_start_key(_centre(other) / SAME_PLACE, other.visibility_range_begin)] = true
	if _whole_land:
		_starts[holder] = starts
	return starts


## Plain materials cannot read `vanish`: LevelBlend takes away the things that wear them. A paint
## that dithers with distance casts no shadow, because the engine measures that distance from the
## light, so it is left to those that LevelBlend cannot copy.
func _take_away_softly(node: GeometryInstance3D, vanish: float) -> void:
	var plain := LevelBlend.paints_of(node).filter(_is_plain)
	if plain.is_empty():
		return
	if plain.all(TwinCode.can_write):
		LevelBlend.end_at(node, node.visibility_range_end)
	else:
		_dither(node, vanish)


static func _is_plain(paint: Material) -> bool:
	return (
		paint is BaseMaterial3D
		and (paint as BaseMaterial3D).distance_fade_mode == BaseMaterial3D.DISTANCE_FADE_DISABLED
	)


## Copies that dither with distance, for the paints without a twin.
func _dither(node: GeometryInstance3D, vanish: float) -> void:
	if node is MeshInstance3D:
		var single := node as MeshInstance3D
		if single.mesh == null:
			return
		if single.material_override == null:
			for i in single.mesh.get_surface_count():
				var faded := _faded_copy(single.get_active_material(i), vanish)
				if faded != null:
					single.set_surface_override_material(i, faded)
			return
	var whole := _faded_copy(node.material_override, vanish)
	if whole != null:
		node.material_override = whole
	elif node is MultiMeshInstance3D and node.material_override == null:
		_dither_multimesh(node as MultiMeshInstance3D, vanish)


## A MultiMesh has no override per surface: its mesh is copied once per distance.
func _dither_multimesh(node: MultiMeshInstance3D, vanish: float) -> void:
	var mesh := node.multimesh.mesh
	if mesh == null:
		return
	var copy: Mesh = null
	for i in mesh.get_surface_count():
		var faded := _faded_copy(mesh.surface_get_material(i), vanish)
		if faded == null:
			continue
		if copy == null:
			copy = mesh.duplicate() as Mesh
		copy.surface_set_material(i, faded)
	if copy != null:
		node.multimesh.mesh = copy


## Null when the material cannot or need not dither.
func _faded_copy(material: Material, vanish: float) -> BaseMaterial3D:
	var paint := material as BaseMaterial3D
	if paint == null or paint.distance_fade_mode != BaseMaterial3D.DISTANCE_FADE_DISABLED:
		return null
	var step := snappedf(vanish, 10.0)
	var key := "%d|%d" % [paint.get_instance_id(), int(step)]
	if not _faded.has(key):
		var copy := paint.duplicate() as BaseMaterial3D
		copy.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_DITHER
		# A minimum beyond the maximum turns the fade around: near is whole, far is gone.
		copy.distance_fade_min_distance = step
		copy.distance_fade_max_distance = step * FADE_FROM
		_faded[key] = copy
	return _faded[key]
