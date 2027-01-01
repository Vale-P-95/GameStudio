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
		for level in LEVELS:
			var drawn := MeshInstance3D.new()
			drawn.mesh = mesh_of(planting.kinds[i], level)
			drawn.transform = planting.places[i]
			if drawn.mesh.get_aabb().size.y * drawn.basis.get_scale().y < LOW:
				drawn.layers = LOW_LAYER
			var reach := TideCorner.level_range(level, until)
			drawn.visibility_range_begin = reach.x
			drawn.visibility_range_end = reach.y
			if level == LEVELS - 1:
				# Gone little by little, never at once.
				drawn.visibility_range_end_margin = 8.0
				drawn.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			add_child(drawn)
			if level == 0:
				_split_shadow(drawn, planting.kinds[i])
			elif (
				level == 1
				and light_above > 0
				and _triangles_of(planting.kinds[i], 1) > MIDDLE_ABOVE
			):
				_middle.append([drawn, _shade_with(drawn, mesh_of(planting.kinds[i], LEVELS - 1))])
			elif level == LEVELS - 1 and drawn.mesh.get_aabb().size.y < far_unshaded_under:
				_far.append(drawn)
	if thorns.get_child_count() > 0:
		add_child(thorns)
	else:
		thorns.free()
	_shade()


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
	var shade := _shade_with(drawn, mesh_of(kind, 1))
	drawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if light:
		_pairs.append([drawn, shade])


## Adds what throws the shadow of `drawn` with the shape of `mesh`, where and as far as it is seen.
func _shade_with(drawn: MeshInstance3D, mesh: Mesh) -> MeshInstance3D:
	var shade := drawn.duplicate() as MeshInstance3D
	shade.mesh = mesh
	shade.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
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
		_dress(found.mesh)
		_meshes[String(found.name)] = found.mesh
	built.free()


func _dress(mesh: Mesh) -> void:
	for i in mesh.get_surface_count():
		var worn := mesh.surface_get_material(i).resource_name
		# A mesh already dressed has a material without a name of its own.
		if not worn.is_empty():
			mesh.surface_set_material(i, load(TideCorner.MATERIALS % worn) as Material)
