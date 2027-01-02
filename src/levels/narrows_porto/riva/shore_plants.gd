## Plants of the shore, from the cracks of a wall to the pines above, in three levels of detail.
## Every surface of the library wears the material of its own name.
class_name ShorePlants
extends Node3D

const LeafTrim := preload("res://src/levels/narrows_porto/riva/leaf_trim.gd")
const LEVELS := 3
## Plants lower than this (m) throw no shadow from the open sky: in its soft light it is not seen.
const LOW := 0.7
## Render layer of the low plants, which OpenSky leaves out of its shadow.
const LOW_LAYER := 1 << 14
## Gorse is all thorns: nobody walks into one this tall (m). Only bodies stop there, neither the
## camera nor her hands.
const THORNY := "ginestrone"
const THORNY_FROM := 0.9
const THORNY_LAYER := 1 << 2
## The outer twigs give way to who passes by (m).
const TWIGS := 0.35
const LEAST_HEART := 0.2
## A middle level with fewer triangles than this is not worth a shadow of its own.
const MIDDLE_ABOVE := 250
const NEEDLES := &"needles"
## Leaves as they are drawn near, those of the farthest level without the wind, and the needles of
## the pines with their edges faded by the antialiasing.
const LEAVES := preload("res://assets/art/environments/narrows_riva/foglie_porto.gdshader")
const STILL_LEAVES := preload(
	"res://assets/art/environments/narrows_riva/foglie_porto_ferme.gdshader"
)
## From the second level on: the relief of a leaf is smaller than a dot of the screen there.
const FLAT_LEAVES := preload(
	"res://assets/art/environments/narrows_riva/foglie_porto_lisce.gdshader"
)
const STILL_FLAT_LEAVES := preload(
	"res://assets/art/environments/narrows_riva/foglie_porto_ferme_lisce.gdshader"
)
const SHARP_NEEDLES := preload("res://assets/art/environments/narrows_riva/aghi_netti.gdshader")
const STILL_NEEDLES := preload(
	"res://assets/art/environments/narrows_riva/aghi_netti_fermi.gdshader"
)
const FADED_NEEDLES := preload("res://assets/art/environments/narrows_riva/chiome_porto.gdshader")
## The leaves without the wind; the needles have their own ways.
const WITHOUT_WIND: Dictionary[Shader, Shader] = {
	LEAVES: STILL_LEAVES, FLAT_LEAVES: STILL_FLAT_LEAVES, FADED_NEEDLES: FADED_NEEDLES
}
## How much finer than the screen asks the pictures of the leaves are read. FSR 2 has the engine
## read every picture finer already: more than that only shimmers.
const SHARPNESS := &"leaf_sharpness"

## Low plants wear these, and pass from a level to the next by themselves: there are tens of
## thousands of them, too many for LevelBlend to follow one by one.
const SELF_BLENDING: Array[Shader] = [LEAVES, STILL_LEAVES, FLAT_LEAVES, STILL_FLAT_LEAVES]
## Metres over which one level gives way to the next. Both are drawn there, so it is no wider than
## the eye needs: a quarter of a second at her walk, near or far.
const BAND := 1.2
## The same for what only throws a shadow. The sun draws it several times, and a soft spot on the
## ground needs less; at once it is seen.
const SHADE_BAND := 0.6
## Share of its last distance over which a plant vanishes, and at most how many metres. Nothing is
## drawn twice there.
const VANISH := 0.15
const VANISH_AT_MOST := 8.0
## Meta with the distances (m) of a level that blends itself, without the band.
const ENDS := &"level_ends"

## The material of the farthest leaves for each of the near ones, the same for all
## the plantings.
static var _still: Dictionary[Material, Material] = {}
## The leaves of each level with their distances written in, the same for all the plantings.
static var _banded: Dictionary[Array, Material] = {}
## The same without the relief of the leaves, for the middle level.
static var _flat: Dictionary[Material, Material] = {}

## All the plants, one mesh for each shape and level: armeria_a_l0, armeria_a_l1 and so on.
@export var library: PackedScene
@export var planting: ShorePlanting
## Where each level gives way to the next (m); the last number is where the plant is gone.
@export var until: PackedFloat32Array = [6.0, 18.0, 70.0]
## A nearest level with more triangles than this throws the shadow of the next one: the shadow
## falls the same, and the sun draws every shape several times.
@export var heavy := 4000
## Triangles above which the shadow is made light only while `lightened`.
@export var light_above := 0
## Plants lower than this (m) throw no shadow at the farthest level while `lightened`: too small
## to be seen there.
@export var far_unshaded_under := 0.0
## Plots given to something else, each as corners (x, z) going round: nothing is planted inside.
@export var clearings: Array[PackedVector2Array] = []

## The lighter shadows of `light_above` and `far_unshaded_under`, or the whole ones to compare.
var lightened := true:
	set(value):
		lightened = value
		_shade()

## While `light_above` is set, the middle level throws the shadow of the farthest one: past the
## first metres a tuft is a soft spot of shade, and the sun drew each of its blades up to four
## times. Off only to compare.
var middle_lightened := true:
	set(value):
		middle_lightened = value
		_shade()

## The needles of the pines are cut sharp while FSR 2 rebuilds the picture. Faded edges belong to
## the antialiasing that FSR 2 takes the place of: with it they only cost, all of them drawn among
## the transparent things, and come out more ragged. Off only to compare.
var sharp_needles := true:
	set(value):
		sharp_needles = value
		_edge_needles()

## Materials of the needles worn here, and how each of them is cut sharp.
var _needles: Dictionary[ShaderMaterial, Shader] = {}
var _edged_for := -1
var _meshes: Dictionary[String, Mesh] = {}
var _triangles: Dictionary[String, int] = {}
## [drawn, its shadow] of the plants whose shadow is light only while `lightened`.
var _pairs: Array[Array] = []
## The same for the middle level, while `middle_lightened`.
var _middle: Array[Array] = []
var _far: Array[MeshInstance3D] = []


func _ready() -> void:
	_read_library()
	var thorns := StaticBody3D.new()
	thorns.name = "Thorns"
	thorns.collision_layer = THORNY_LAYER
	thorns.collision_mask = 0
	for i in planting.kinds.size():
		if is_cleared(planting.places[i].origin):
			continue
		if planting.kinds[i].begins_with(THORNY):
			_stop_at(thorns, mesh_of(planting.kinds[i], LEVELS - 1), planting.places[i])
		var box := _room_of(planting.kinds[i])
		for level in LEVELS:
			var drawn := MeshInstance3D.new()
			drawn.mesh = mesh_of(planting.kinds[i], level)
			drawn.transform = planting.places[i]
			drawn.custom_aabb = box
			if drawn.mesh.get_aabb().size.y * drawn.basis.get_scale().y < LOW:
				drawn.layers = LOW_LAYER
			var reach := TideCorner.level_range(level, until)
			drawn.visibility_range_begin = reach.x
			drawn.visibility_range_end = reach.y
			if blends_itself(drawn.mesh):
				_band(drawn, level)
			add_child(drawn)
			if level == 0:
				_split_shadow(drawn, planting.kinds[i])
			elif (
				level == 1
				and light_above > 0
				and _triangles_of(planting.kinds[i], 1) > MIDDLE_ABOVE
			):
				_middle.append(
					[drawn, _shade_with(drawn, mesh_of(planting.kinds[i], LEVELS - 1), 1)]
				)
			elif level == LEVELS - 1 and drawn.mesh.get_aabb().size.y < far_unshaded_under:
				_far.append(drawn)
	if thorns.get_child_count() > 0:
		add_child(thorns)
	else:
		thorns.free()
	_shade()
	set_process(not _needles.is_empty())


func _process(_delta: float) -> void:
	# The player may change how the picture is rebuilt at any time.
	if get_viewport().scaling_3d_mode != _edged_for:
		_edge_needles()


func _edge_needles() -> void:
	if not is_inside_tree():
		return
	_edged_for = get_viewport().scaling_3d_mode
	var rebuilt := _edged_for == Viewport.SCALING_3D_MODE_FSR2
	RenderingServer.global_shader_parameter_set(SHARPNESS, sharpness_for(_edged_for))
	for needles in _needles:
		needles.shader = _needles[needles] if sharp_needles and rebuilt else FADED_NEEDLES


## The value of SHARPNESS for a way of rebuilding the picture (Viewport.Scaling3DMode).
static func sharpness_for(mode: int) -> float:
	return 0.0 if mode == Viewport.SCALING_3D_MODE_FSR2 else 1.0


## The materials of leaves that stand still because they are far, needles aside.
static func still_leaves() -> Array[Material]:
	var far: Array = _still.values()
	# Those that pass from a level to the next by themselves wear a copy.
	for key in _banded:
		if key[0] in _still.values():
			far.append(_banded[key])
	return far.filter(func(worn: Material) -> bool: return not worn.has_meta(NEEDLES))


## True for a mesh all of leaves that know how to pass from a level to the next.
static func blends_itself(mesh: Mesh) -> bool:
	for i in mesh.get_surface_count():
		var worn := mesh.surface_get_material(i) as ShaderMaterial
		if worn == null or worn.shader not in SELF_BLENDING:
			return false
	return mesh.get_surface_count() > 0


## The paints made so far, by [the paint they come from, where they come in, where they go].
static func banded() -> Dictionary[Array, Material]:
	return _banded


## Where a level begins to give way to the next, or to nothing, and where it is gone (m).
static func band_at(distance: float, vanishes := false, band := BAND) -> Vector2:
	var wide := minf(distance * VANISH, VANISH_AT_MOST) if vanishes else band
	return Vector2(distance - wide, distance)


## Lets `drawn` pass into the levels beside it: the next one begins early, and the two share the
## dots of the screen. The nearer one is never drawn farther than before.
func _band(drawn: MeshInstance3D, level: int, band := BAND) -> void:
	var comes := band_at(until[level - 1], false, band) if level > 0 else Vector2.ZERO
	var goes := band_at(until[level], level == LEVELS - 1, band)
	for i in drawn.mesh.get_surface_count():
		var worn := drawn.mesh.surface_get_material(i) as ShaderMaterial
		var key := [worn, comes, goes]
		if not _banded.has(key):
			var made := worn.duplicate() as ShaderMaterial
			made.set_shader_parameter(&"arriva", comes)
			made.set_shader_parameter(&"parte", goes)
			_banded[key] = made
		drawn.set_surface_override_material(i, _banded[key])
	drawn.set_meta(ENDS, Vector2(comes.y, goes.y))
	# The engine measures from the middle of the box, the leaves from the foot of the plant.
	drawn.custom_aabb = around_foot(drawn.custom_aabb)
	if level > 0:
		drawn.visibility_range_begin = maxf(comes.x, 0.01)
	drawn.visibility_range_end = goes.y
	drawn.set_meta(DrawDistance.DONE, true)


## The smallest box that holds `box` and has its middle at the foot of the plant.
static func around_foot(box: AABB) -> AABB:
	var reach := box.position.abs().max(box.end.abs())
	return AABB(-reach, reach * 2.0)


## The room all the levels of a shape fill together: they measure their distance from its middle,
## and LevelBlend knows by it that they are the same plant.
func _room_of(kind: String) -> AABB:
	var box := mesh_of(kind, 0).get_aabb()
	for level in range(1, LEVELS):
		box = box.merge(mesh_of(kind, level).get_aabb())
	return box


## True if nothing is planted at `at` any more.
func is_cleared(at: Vector3) -> bool:
	var spot := Vector2(at.x, at.z)
	return clearings.any(
		func(plot: PackedVector2Array) -> bool: return Geometry2D.is_point_in_polygon(spot, plot)
	)


## Makes the heart of a bush solid, if it is tall. It is round on top, so nobody stands on it.
func _stop_at(body: StaticBody3D, mesh: Mesh, at: Transform3D) -> void:
	var bounds := mesh.get_aabb()
	var size := bounds.size * at.basis.get_scale()
	if size.y < THORNY_FROM:
		return
	var heart := CapsuleShape3D.new()
	heart.radius = clampf(minf(size.x, size.z) * 0.5 - TWIGS, LEAST_HEART, size.y * 0.5)
	heart.height = size.y
	var shape := CollisionShape3D.new()
	shape.shape = heart
	shape.position = at * bounds.get_center()
	body.add_child(shape)


## Gives the nearest level the shadow of the next one, if its shape is heavy.
func _split_shadow(drawn: MeshInstance3D, kind: String) -> void:
	var triangles := _triangles_of(kind)
	var light := light_above > 0 and triangles > light_above and triangles <= heavy
	if triangles <= heavy and not light:
		return
	var shade := _shade_with(drawn, mesh_of(kind, 1), 0)
	drawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if light:
		_pairs.append([drawn, shade])


## Adds what throws the shadow of `drawn` with the shape of `mesh`, where and as far as it is seen.
func _shade_with(drawn: MeshInstance3D, mesh: Mesh, level: int) -> MeshInstance3D:
	var shade := drawn.duplicate() as MeshInstance3D
	shade.mesh = mesh
	shade.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	if drawn.has_meta(ENDS):
		_band(shade, level, SHADE_BAND)
	add_child(shade)
	return shade


func _shade() -> void:
	for pair in _pairs:
		_lend(pair, lightened)
	for pair in _middle:
		_lend(pair, middle_lightened)
	for far in _far:
		far.cast_shadow = (
			GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if lightened
			else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		)


## Lets the second of `pair` throw the shadow of the first, or the first its own.
func _lend(pair: Array, lent: bool) -> void:
	(pair[0] as MeshInstance3D).cast_shadow = (
		GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if lent
		else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	)
	(pair[1] as MeshInstance3D).visible = lent


func _triangles_of(kind: String, level := 0) -> int:
	var named := "%s_l%d" % [kind, level]
	if not _triangles.has(named):
		var mesh := mesh_of(kind, level)
		@warning_ignore("integer_division")
		var now := mesh.get_faces().size() / 3
		_triangles[named] = mesh.get_meta(LeafTrim.DRAWN, now)
	return _triangles[named]


## The mesh of a shape at one level of detail.
func mesh_of(kind: String, level: int) -> Mesh:
	_read_library()
	return _meshes["%s_l%d" % [kind, level]]


func _read_library() -> void:
	if not _meshes.is_empty():
		return
	var built := library.instantiate()
	for found: MeshInstance3D in built.find_children("*", "MeshInstance3D", true, false):
		_dress(found.mesh, String(found.name).right(1).to_int())
		_meshes[String(found.name)] = found.mesh
	built.free()


func _dress(mesh: Mesh, level: int) -> void:
	var far := level == LEVELS - 1
	for i in mesh.get_surface_count():
		var worn := mesh.surface_get_material(i)
		# A mesh already dressed has a material without a name of its own.
		if not worn.resource_name.is_empty():
			worn = load(TideCorner.MATERIALS % worn.resource_name) as Material
			if level > 0:
				worn = flat_of(worn)
			if far:
				worn = still_of(worn)
			mesh.surface_set_material(i, worn)
		var leaves := worn as ShaderMaterial
		if leaves != null and leaves.get_meta(NEEDLES, leaves.shader == FADED_NEEDLES):
			leaves.set_meta(NEEDLES, true)
			_needles[leaves] = STILL_NEEDLES if far else SHARP_NEEDLES


## What `worn` becomes where the wind is too small to be seen, or itself if it is not of leaves.
static func still_of(worn: Material) -> Material:
	var leaves := worn as ShaderMaterial
	if leaves == null or not WITHOUT_WIND.has(leaves.shader):
		return worn
	if not _still.has(worn):
		var still := leaves.duplicate() as ShaderMaterial
		still.shader = WITHOUT_WIND[leaves.shader]
		_still[worn] = still
	return _still[worn]


## What `worn` becomes where the relief of a leaf is too small to be seen, or itself if it is not
## of leaves. The needles keep theirs.
static func flat_of(worn: Material) -> Material:
	var leaves := worn as ShaderMaterial
	if leaves == null or leaves.shader != LEAVES:
		return worn
	if not _flat.has(worn):
		var flat := leaves.duplicate() as ShaderMaterial
		flat.shader = FLAT_LEAVES
		_flat[worn] = flat
	return _flat[worn]
