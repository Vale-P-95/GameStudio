extends GdUnitTestSuite
## What every finished piece of the three new places of The Narrows has to respect, whoever made it.

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_zone.tscn")
## The roof of the lookout, and the room inside its parapets (x, z).
const ROOF := 25.75
const ROOF_INSIDE := Rect2(-31.5, -54.8, 4.2, 3.8)
const FINISHED: Array[NodePath] = [
	^"Cengia",
	^"ScaleAlte",
	^"Protezioni",
	^"Orti",
	^"Corderia",
	^"Vedetta",
	^"Scaletta",
	^"Cantina",
	^"Discesa"
]
const HEDGES: Array[String] = [
	"CengiaPiante",
	"ProtezioniPiante",
	"Ortaggi",
	"OrtiErba",
	"CorderiaErba",
	"VedettaErba",
	"DiscesaPiante"
]
## The pieces of the plan the finished rocks at the end of the beach stand for.
const BEACH_END := "masso della spiaggia"

var _level: NarrowsZone


func before() -> void:
	_level = auto_free(LEVEL.instantiate())
	_level.with_player = false
	add_child(_level)


## The finished ledge: it stands for pieces the plan still has, wears its materials, and the walls
## of the harbour open where its stairs and its rope ladder arrive.
func test_the_finished_pieces_take_their_place() -> void:
	var names := {}
	for piece: Dictionary in _level.data["pezzi"]:
		names[piece["nome"]] = true
	for ladder: Dictionary in _level.data["scale_a_pioli"]:
		names[ladder.get("nome", "")] = true
	for path in FINISHED:
		var corner: FinishedCorner = _level.get_node(path)
		for title in corner.replaces:
			assert_bool(names.has(title)).override_failure_message(title).is_true()
		for title: String in corner.far_from:
			(
				assert_object(corner.find_child(title, true, false))
				. override_failure_message(title)
				. is_not_null()
			)
		for drawn: MeshInstance3D in corner.find_children("*", "MeshInstance3D", true, false):
			if not drawn.name.begins_with(FinishedCorner.SHADOW):
				assert_object(drawn.get_surface_override_material(0)).is_not_null()
	for hedge in HEDGES:
		assert_object(_level.get_node_or_null(hedge)).override_failure_message(hedge).is_not_null()
	var shore: FinishedCorner = _level.get_node("Riva")
	assert_array(shore.leaves).is_not_empty()
	for title in shore.leaves:
		assert_object(shore.find_child(title, true, false)).is_null()
		assert_object(shore.find_child(FinishedCorner.FAR + title, true, false)).is_null()


## A mesh with a twin for far away needs the distance where they change places: without it both are
## drawn on top of each other, and the smooth one shows between the stones as white joints.
func test_no_mesh_is_drawn_together_with_its_far_twin() -> void:
	for corner: FinishedCorner in _level.find_children("*", "FinishedCorner", true, false):
		for far: MeshInstance3D in corner.find_children(
			FinishedCorner.FAR + "*", "MeshInstance3D", true, false
		):
			(
				assert_float(far.visibility_range_begin)
				. override_failure_message("%s: %s senza distanza" % [corner.name, far.name])
				. is_greater(1.0)
			)


## Every piece of the plan that stops her in the ropewalk, lookout and cellar is seen in its place:
## a finished mesh reaches both ends of it, within the thickness of a stone.
func test_ropewalk_lookout_and_cellar_are_seen_where_they_stop_her() -> void:
	for path: NodePath in [^"Corderia", ^"Vedetta", ^"Cantina"]:
		var corner: FinishedCorner = _level.get_node(path)
		var seen: Array[AABB] = []
		for drawn: MeshInstance3D in corner.find_children("*", "MeshInstance3D", true, false):
			if corner.far_from.has(String(drawn.name)):
				seen.append((drawn.global_transform * drawn.get_aabb()).grow(0.12))
		for piece: Dictionary in _level.data["pezzi"]:
			if not corner.replaces.has(piece["nome"]) or not piece.has("scatola"):
				continue
			var box: Array = piece["scatola"]
			var low := Vector3(box[0], box[1], box[2])
			var solid := AABB(low, Vector3(box[3], box[4], box[5]) - low)
			(
				assert_bool(seen.any(func(shape: AABB) -> bool: return shape.encloses(solid)))
				. override_failure_message("%s %s" % [piece["nome"], solid])
				. is_true()
			)


## The end of the beach is made of finished rocks: solid where they are seen, as high as the plan
## within a step, and nothing of the grey ones is left to stop her in the air. The ray starts inside
## the unseen wall that ends the world there, so that it meets only the rocks.
func test_finished_rocks_close_the_beach() -> void:
	await PhysicsTicks.run(self, 3)
	assert_object(_level.get_node("Collisions").find_child(BEACH_END + "*", false, false)).is_null()
	var space := _level.get_world_3d().direct_space_state
	for piece: Dictionary in _level.data["pezzi"]:
		if piece["nome"] != BEACH_END:
			continue
		var corners: Array = piece["vertici"]
		var middle := Vector3.ZERO
		var top := -INF
		for i in range(0, corners.size(), 3):
			middle += Vector3(corners[i], 0.0, corners[i + 2]) * 3.0 / corners.size()
			top = maxf(top, corners[i + 1])
		var query := PhysicsRayQueryParameters3D.create(
			middle + Vector3.UP * 5.0, middle + Vector3.DOWN, NarrowsPorto.WORLD_LAYER
		)
		var hit := space.intersect_ray(query)
		assert_bool(hit.is_empty()).override_failure_message("vuoto in %s" % middle).is_false()
		if not hit.is_empty():
			(
				assert_float((hit["position"] as Vector3).y)
				. override_failure_message(
					"%s: cima a %.2f, non %.2f" % [middle, hit["position"].y, top]
				)
				. is_between(top - 1.2, top + 0.4)
			)


## The horn of the lookout is blown from the roof beside it, once at a time.
func test_the_horn_is_blown_from_the_roof() -> void:
	var horn: AlarmHorn = _level.get_node("Corno")
	var spot := horn.global_position + horn.stand
	assert_float(spot.y - ROOF).is_between(0.5, 1.4)
	assert_bool(ROOF_INSIDE.has_point(Vector2(spot.x, spot.z))).is_true()
	assert_bool(horn.blow()).is_true()
	assert_bool(horn.blow()).is_false()
	assert_str(tr(AlarmHorn.PROMPT)).is_not_equal(AlarmHorn.PROMPT)


## Leaves of doors and shutters, and tall gorse: her body finds them where they are seen.
func test_open_leaves_and_tall_gorse_stop_her_body() -> void:
	await PhysicsTicks.run(self, 3)
	var space := _level.get_world_3d().direct_space_state
	var solid: Array[Node3D] = []
	for room: String in ["LocandaInterno", "CasaPescatori"]:
		solid.append_array(_level.get_node(room + "/Ante").find_children("*", "", false, false))
	for thorns: Node in _level.find_children("Thorns", "", true, false):
		solid.append_array(thorns.find_children("*", "", false, false))
	assert_int(solid.size()).is_greater(100)
	for shape in solid:
		var query := PhysicsPointQueryParameters3D.new()
		query.position = shape.global_position
		query.collision_mask = NarrowsZone.BODY_LAYER
		(
			assert_array(space.intersect_point(query))
			. override_failure_message("%s non ferma" % shape.get_path())
			. is_not_empty()
		)
