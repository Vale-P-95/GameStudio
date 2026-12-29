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


## Every piece of the plan that stops her in the ropewalk and in the lookout is seen in its place:
## a finished mesh reaches both ends of it, within the thickness of a stone.
func test_ropewalk_and_lookout_are_seen_where_they_stop_her() -> void:
	for path: NodePath in [^"Corderia", ^"Vedetta"]:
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


## The horn of the lookout is blown from the roof beside it, once at a time.
func test_the_horn_is_blown_from_the_roof() -> void:
	var horn: AlarmHorn = _level.get_node("Corno")
	var spot := horn.global_position + horn.stand
	assert_float(spot.y - ROOF).is_between(0.5, 1.4)
	assert_bool(ROOF_INSIDE.has_point(Vector2(spot.x, spot.z))).is_true()
	assert_bool(horn.blow()).is_true()
	assert_bool(horn.blow()).is_false()
	assert_str(tr(AlarmHorn.PROMPT)).is_not_equal(AlarmHorn.PROMPT)
