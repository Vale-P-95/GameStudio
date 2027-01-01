## How every plant of a level stands on what is drawn under it: rays fall from its foot and from
## the lowest part of its shape onto every surface one sees (rock, meadow, paving), not onto the
## solids, which may be elsewhere. Plants, sea and far copies are not ground.
##
## Used by tools/godot/harbour_plants.gd, which writes the list, and by the test that keeps
## plants from hanging in the air (tests/integration/levels/test_narrows_plants_grounded.gd).
extends RefCounted

## Solids of this layer are only for these rays.
const LAYER := 1 << 30
## A ray begins this far above the foot (m), and falls this deep before it says "nothing".
const ABOVE := 0.6
const DEEP := 30.0
## What lies lower than this on a plant (m) is its foot.
const LOW := 0.15
## Spots of the foot of one plant that are looked at, at the most.
const SPOTS := 24
## Words in the name of a mesh that is not ground.
const NOT_GROUND: Array[String] = ["alghe", "pozza", "getto_", "velo_", "cerchi_", "spruzzi_", "patelle"]

var _space: PhysicsDirectSpaceState3D
var _body: StaticBody3D
var _names: PackedStringArray = []
## Low points of each mesh already read, as they are in the mesh.
var _feet: Dictionary[Mesh, PackedVector3Array] = {}


## Takes the surfaces drawn in `level`: with `spots` (see `spots_of`) only those that a ray from one
## of them can meet, which saves over a gigabyte of memory in the harbour; without, all of them.
## Two physics ticks must pass before the first ray.
func take(level: Node3D, spots: PackedVector3Array = []) -> void:
	_body = StaticBody3D.new()
	_body.name = "PlantedGround"
	_body.collision_layer = LAYER
	_body.collision_mask = 0
	level.add_child(_body)
	for drawn: MeshInstance3D in level.find_children("*", "MeshInstance3D", true, false):
		if not _is_ground(drawn, level):
			continue
		if not spots.is_empty() and not _is_met(drawn, spots):
			continue
		var faces := drawn.mesh.get_faces()
		if faces.is_empty():
			continue
		var shape := ConcavePolygonShape3D.new()
		shape.backface_collision = true
		shape.set_faces(drawn.global_transform * faces)
		var hold := CollisionShape3D.new()
		hold.shape = shape
		_body.add_child(hold)
		_names.append("%s/%s" % [drawn.get_parent().name, drawn.name])
	_space = level.get_world_3d().direct_space_state


## Height of what is drawn under `at`, and its name; empty if there is nothing.
func under(at: Vector3, above := ABOVE) -> Dictionary:
	var ray := PhysicsRayQueryParameters3D.create(
		at + Vector3.UP * above, at + Vector3.DOWN * DEEP, LAYER
	)
	var hit := _space.intersect_ray(ray)
	if hit.is_empty():
		return {}
	return {"y": hit["position"].y, "normal": hit["normal"], "name": _names[hit["shape"]]}


## One line for each plant that is really planted: group, kind, index, foot, gap under the foot (m),
## what is under it, and how far the ground falls away under each low spot of its shape (m).
func measure(plants: ShorePlants) -> Array[Dictionary]:
	var found: Array[Dictionary] = []
	for i in plants.planting.kinds.size():
		var place := plants.planting.places[i]
		if plants.is_cleared(place.origin):
			continue
		var ground := under(plants.global_transform * place.origin)
		var drops: PackedFloat32Array = []
		for low in foot_of(plants.mesh_of(plants.planting.kinds[i], 1)):
			var at := place * low
			var there := under(Vector3(at.x, place.origin.y, at.z))
			drops.append(place.origin.y - there["y"] if not there.is_empty() else DEEP)
		(
			found
			. append(
				{
					"group": String(plants.name),
					"kind": plants.planting.kinds[i],
					"index": i,
					"at": place.origin,
					"gap": place.origin.y - ground["y"] if not ground.is_empty() else DEEP,
					"on": ground.get("name", ""),
					"drops": drops,
				}
			)
		)
	return found


## Every point of `plants` from which `measure` casts a ray.
func spots_of(plants: ShorePlants) -> PackedVector3Array:
	var spots: PackedVector3Array = []
	for i in plants.planting.kinds.size():
		var place := plants.planting.places[i]
		if plants.is_cleared(place.origin):
			continue
		spots.append(plants.global_transform * place.origin)
		for low in foot_of(plants.mesh_of(plants.planting.kinds[i], 1)):
			var at := place * low
			spots.append(Vector3(at.x, place.origin.y, at.z))
	return spots


## The low points of a shape, spread around it: where it should touch the ground.
func foot_of(mesh: Mesh) -> PackedVector3Array:
	if _feet.has(mesh):
		return _feet[mesh]
	# The farthest low point in each direction, and the one half way.
	var reach: PackedFloat32Array = []
	@warning_ignore("integer_division")
	var ways := SPOTS / 2
	reach.resize(ways)
	for point in mesh.get_faces():
		if point.y < LOW:
			var flat := Vector2(point.x, point.z)
			var way := posmod(roundi(flat.angle() / TAU * ways), ways)
			reach[way] = maxf(reach[way], flat.length())
	var spots: PackedVector3Array = []
	for way in ways:
		for share: float in [0.5, 1.0]:
			var flat := Vector2.from_angle(TAU * way / ways) * reach[way] * share
			spots.append(Vector3(flat.x, 0.0, flat.y))
	_feet[mesh] = spots
	return spots


static func _is_met(drawn: MeshInstance3D, spots: PackedVector3Array) -> bool:
	var box := (drawn.global_transform * drawn.mesh.get_aabb()).grow(0.01)
	# A ray from a spot meets the box if the spot is inside the box stretched by the ray.
	box.position.y -= ABOVE
	box.size.y += ABOVE + DEEP
	for spot in spots:
		if box.has_point(spot):
			return true
	return false


static func _is_ground(drawn: MeshInstance3D, level: Node3D) -> bool:
	if drawn.mesh == null or not drawn.is_visible_in_tree() or drawn.visibility_range_begin > 0.0:
		return false
	if drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
		return false
	if NOT_GROUND.any(func(word: String) -> bool: return String(drawn.name).begins_with(word)):
		return false
	var above := drawn.get_parent()
	while above != null and above != level:
		if above is ShorePlants and not is_rock(above as ShorePlants):
			return false
		if above is HarbourSea or above is Player:
			return false
		above = above.get_parent()
	return true


## True if `plants` lays rocks, which are ground for the others.
static func is_rock(plants: ShorePlants) -> bool:
	return plants.library.resource_path.get_file() in ["rocce_rupe.glb", "massi_riva.glb"]
