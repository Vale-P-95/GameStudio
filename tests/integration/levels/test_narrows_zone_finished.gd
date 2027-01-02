# gdlint: disable=max-public-methods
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
	^"Discesa",
	^"Riempimenti",
	^"Secca",
	^"Banchina"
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
## The panes of a lantern that is always lit.
const LIT_PANE := "corno_acceso"
## How far from its flame the panes of a lantern can be (m).
const LANTERN := 0.3
## The longest arm a lantern stands on, with the unevenness of the rock (m).
const ARM := 0.6
const ROCK: Array[String] = ["Grotta", "Pilastri", "Nicchia", "rupe_nord_4"]
## What fills the walls, by where one could see through them: under the steps of the tower, over an
## arch of the fish market, under the sail loft, and the corner of the boat house (x, y, z).
const FILLS: Dictionary[String, Vector3] = {
	"RiempieTorre": Vector3(0.75, 6.1, 0.1),
	"RiempieArchi": Vector3(14.84, 6.62, -10.5),
	"RiempieVeleria": Vector3(6.9, 15.0, -33.0),
	"RiempieRimessa": Vector3(39.0, 4.9, -10.2),
	"RiempieCantina": Vector3(2.9, 0.4, -49.3)
}
const TURNS := 16
## Where the grey of the quay showed: the open east end of the shoulder by the slide, and the gap
## under the paving on both sides of the stairs to the water (x, y, z).
const QUAY: Dictionary[String, Array] = {
	"BanchinaLevante": [Vector3(40.0, 1.5, -2.0)],
	"BanchinaScala": [Vector3(26.5, 3.2, -2.0), Vector3(29.0, 3.2, -2.0)]
}
## The radius of the hole in the roof of the tower (m): FORO in torre.py.
const HOLE := 0.72
## From where Valerio saw the sea or the sky through the ground (eye, where the gap was).
const GAPS: Dictionary[String, Array] = {
	"meadow behind the inn": [Vector3(26.2, 26.0, -57.0), Vector3(28.0, 23.0, -62.0)],
	"end of the lane of the inn": [Vector3(26.7, 24.7, -64.8), Vector3(28.6, 24.0, -69.0)],
	"west wall of the gardens": [Vector3(32.5, 20.9, -28.0), Vector3(30.5, 18.97, -24.0)],
	"sea wall of the gardens": [Vector3(34.0, 20.9, -24.0), Vector3(34.0, 18.97, -19.2)],
	"edge of the gardens over the stairs": [Vector3(28.2, 19.0, -40.5), Vector3(30.7, 18.9, -38.5)],
	"beside the landing of the slide": [Vector3(40.5, 6.5, -6.0), Vector3(43.5, 3.3, -6.0)],
	"foot of the cliff in the sea": [Vector3(82.0, -2.4, -4.0), Vector3(82.0, -2.8, -12.0)],
	"cliff at the head of the quarry": [Vector3(61.0, 25.4, -67.2), Vector3(40.0, 25.5, -62.0)],
	"corner at the head of the quarry": [Vector3(62.5, 26.0, -64.0), Vector3(59.3, 25.0, -68.9)],
	"top of the slide, by the sled": [Vector3(53.33, 16.9, -25.47), Vector3(53.56, 14.0, -29.3)],
	"under the cliff behind the inn": [Vector3(-11.0, 24.1, -52.0), Vector3(2.2, 20.9, -68.4)],
	"under the garden wall over the stairs":
	[Vector3(28.6, 18.0, -28.0), Vector3(30.3, 18.9, -27.0)],
	"under the wall of the pinewood": [Vector3(67.6, 23.4, -50.0), Vector3(67.6, 23.5, -52.6)],
	"head of the wall over the quarry ramp":
	[Vector3(66.6, 23.6, -49.5), Vector3(66.6, 23.0, -52.5)],
	"ditch between the quarry road and the cliff":
	[Vector3(54.0, 24.7, -54.2), Vector3(54.0, 22.9, -56.4)],
	"ditch between the pinewood and the cliff":
	[Vector3(62.0, 24.7, -62.0), Vector3(59.6, 23.0, -62.0)],
	"under the grass over the landing of the stairs":
	[Vector3(28.3, 18.9, -38.8), Vector3(30.2, 18.7, -39.8)],
	"behind the front of the quarry, from the stairs":
	[Vector3(28.5, 11.13, -16.48), Vector3(41.0, 15.5, -18.8)],
	"under the court of the sail loft":
	[Vector3(17.52, 18.15, -48.74), Vector3(17.85, 23.05, -51.2)],
}

## On the plan (x, z): where the rock under the roads of the quarry came through the earth.
const ROADS: Array[Vector2] = [
	Vector2(78.5, -60.5), Vector2(79.1, -51.2), Vector2(70.0, -58.6), Vector2(48.9, -54.8)
]

## Where two grounds meet and were cut straight, on the plan (x, z), and the height of the ground:
## the soil that passes from one to the other lies there.
const SOFT_EDGES: Dictionary[String, Vector3] = {
	"grass and gravel, start of the quarry road": Vector3(48.5, 23.0, -54.0),
	"meadow and cliff, behind the inn": Vector3(6.0, 23.0, -64.5),
	"gravel and ledge, ramp of the quarry": Vector3(72.0, 20.9, -52.0),
}

## Ways over the reef of the wreck, on the plan (x, z): the landing, the field between the halves,
## and the foot of the bow.
const REEF_WAYS: Dictionary[String, Array] = {
	"landing": [Vector2(-25.0, 6.0), Vector2(-32.0, 4.0)],
	"field": [Vector2(-32.0, 4.0), Vector2(-46.0, -6.5)],
	"bow": [Vector2(-32.0, 4.0), Vector2(-30.0, 0.0)],
	"stern": [Vector2(-46.0, -6.5), Vector2(-51.0, -36.0)],
	"descent": [Vector2(-48.6, -42.7), Vector2(-49.0, -38.0)],
}
## The highest ledge she walks up without climbing (m): step_height of the player.
const STEP := 0.35

var _level: NarrowsZone


func before() -> void:
	_level = auto_free(LEVEL.instantiate())
	_level.with_player = false
	add_child(_level)


## The finished ledge: it stands for pieces the plan still has, wears its materials, and the walls
## of the harbour open where its stairs and its rope ladder arrive.
func test_what_walls_hide_is_not_drawn_on_the_whole_map() -> void:
	assert_int(_level.occluded.get("occlusori", 0)).is_greater(20)
	assert_bool(_level.get_viewport().use_occlusion_culling).is_true()


## A gate that opens would go on hiding what is behind it.
func test_no_gate_hides_what_is_behind_it() -> void:
	for spec: Dictionary in _level.data["cancelli"]:
		if not spec.has("modello"):
			continue
		for how: String in ["chiuso", "aperto"]:
			var title: String = FinishedCorner.SHADOW + "_" + str(spec["modello"][how])
			assert_object(_level.find_child(title, true, false)).is_not_null()
			(
				assert_object(_level.get_node("Occluders").get_node_or_null(title))
				. override_failure_message(title)
				. is_null()
			)


## Full shapes, or with narrow gaps: the fire of the tower went out for a frame, and the pines seen
## between the leaves of the quarry gate vanished.
func test_what_one_sees_through_does_not_hide() -> void:
	for title: String in ["Ombra_TorreFuoco", "Ombra_Portone", "Ombra_PonteTavolato"]:
		(
			assert_object(_level.find_child(title, true, false))
			. override_failure_message(title)
			. is_not_null()
		)
		assert_object(_level.get_node("Occluders").get_node_or_null(title)).is_null()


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


## The holes Valerio found in the walls stay filled, with stone that does not stand in Wren's way.
func test_the_walls_have_no_holes_to_look_through() -> void:
	var corner: FinishedCorner = _level.get_node("Riempimenti")
	for title in FILLS:
		var fill := corner.find_child(title, true, false) as MeshInstance3D
		assert_object(fill).override_failure_message(title).is_not_null()
		var around := (fill.global_transform * fill.get_aabb()).grow(0.15)
		(
			assert_bool(around.has_point(FILLS[title]))
			. override_failure_message("%s: %s" % [title, around])
			. is_true()
		)
	assert_array(corner.find_children("*", "CollisionShape3D", true, false)).is_empty()


## Where Valerio still saw the grey of the quay there is stone, and no grey piece of it is drawn.
func test_the_quay_shows_no_grey() -> void:
	var corner: FinishedCorner = _level.get_node("Banchina")
	for title in QUAY:
		var wall := corner.find_child(title, true, false) as MeshInstance3D
		assert_object(wall).override_failure_message(title).is_not_null()
		var around := (wall.global_transform * wall.get_aabb()).grow(0.1)
		for at: Vector3 in QUAY[title]:
			(
				assert_bool(around.has_point(at))
				. override_failure_message("%s: %s" % [title, around])
				. is_true()
			)
	var hidden := {}
	for finished: FinishedCorner in _level.find_children("*", "FinishedCorner", true, false):
		for title in finished.replaces:
			hidden[title] = true
	for piece: Dictionary in _level.data["pezzi"]:
		if (piece["nome"] as String).begins_with("Banchina") and piece.get("materiale") != null:
			assert_bool(hidden.has(piece["nome"])).override_failure_message(piece["nome"]).is_true()


## The raft works as a real one: it floats clear of the bed all along its way, with half of the
## barrels out of the water, and the rope goes from post to post through both its rings.
func test_the_raft_floats_and_runs_on_its_rope() -> void:
	var works: RaftWorks = _level.get_node("ZatteraBotti")
	var raft: ZoneCarrier = _level.carriers[1]
	var hull := raft.find_child("Zattera", true, false) as MeshInstance3D
	assert_object(hull).is_not_null()
	for i in hull.mesh.get_surface_count():
		assert_object(hull.get_surface_override_material(i)).is_not_null()
	var box := hull.get_aabb()
	var sea: HarbourSea = _level.get_node("Sea")
	for step in 24:
		var at := raft.near.lerp(raft.far, step / 23.0)
		var bottom := at.y + box.position.y
		assert_float(bottom).is_less(sea.level - 0.3)
		for corner in 4:
			var foot := at + Vector3(1.39 * (corner % 2 * 2 - 1), 0.0, 1.38 * (corner / 2 * 2 - 1))
			(
				assert_float(sea.bed_at(Vector2(foot.x, foot.z)))
				. override_failure_message("la zattera tocca il fondo in %s" % foot)
				. is_less(bottom)
			)
		var line := works.way(at)
		assert_vector(line[0]).is_equal(works.fast_near)
		assert_vector(line[-1]).is_equal(works.fast_far)
		for side: float in [-1.0, 1.0]:
			var ring := at + Vector3(side * works.RING_ALONG, works.RING.x, works.RING.y)
			var held := line.find(ring) >= 0
			assert_bool(held).override_failure_message("fune fuori dall'anello").is_true()
		for point in line:
			assert_float(point.y).is_greater(sea.level + 1.0)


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


func test_every_cellar_light_sits_in_a_lantern() -> void:
	var panes := PackedVector3Array()
	for path: NodePath in [^"Cantina", ^"Scaletta"]:
		var pieces := _level.get_node(path).find_children("*", "MeshInstance3D", true, false)
		for drawn: MeshInstance3D in pieces:
			for i in drawn.mesh.get_surface_count():
				if drawn.mesh.surface_get_material(i).resource_name == LIT_PANE:
					var spots: PackedVector3Array = drawn.mesh.surface_get_arrays(i)[0]
					panes.append_array(drawn.global_transform * spots)
	assert_array(panes).is_not_empty()
	for lamp: Array in _level.data["lumi"]:
		var at := NarrowsPorto.point_of(lamp)
		var near := Array(panes).any(
			func(spot: Vector3) -> bool: return spot.distance_to(at) < LANTERN
		)
		assert_bool(near).override_failure_message("no lantern at %s" % at).is_true()


func test_every_cellar_lantern_is_on_a_wall() -> void:
	var rocks: Array[TriangleMesh] = []
	for title in ROCK:
		var drawn: MeshInstance3D = _level.find_child(title, true, false)
		assert_object(drawn).is_not_null()
		rocks.append(drawn.mesh.generate_triangle_mesh())
	for lamp: Array in _level.data["lumi"]:
		var at := NarrowsPorto.point_of(lamp)
		var found := false
		for i in TURNS:
			var way := Vector3.FORWARD.rotated(Vector3.UP, TAU * i / TURNS)
			for rock in rocks:
				found = found or not rock.intersect_segment(at, at + way * ARM).is_empty()
		assert_bool(found).override_failure_message("%s hangs in the air" % at).is_true()


func test_the_smoke_of_the_tower_fits_the_hole_and_comes_out_above_it() -> void:
	var tower: LightTower = _level.get_node(^"Torre")
	var inside: SmokeColumn = tower.get_node(^"SmokeInside")
	var outside: SmokeColumn = tower.get_node(^"SmokeOutside")
	assert_float(inside.position.y).is_greater(tower.fire_at.y)
	assert_float(inside.position.y + inside.extent.y).is_greater(tower.vent_at.y)
	assert_float(outside.position.y).is_greater(tower.vent_at.y)
	# Where it meets the roof the film is no wider than the hole, and it has narrowed by then.
	assert_float(inside.extent.x * inside.throat * 0.5).is_less(HOLE)
	assert_float(inside.position.y + inside.extent.y * inside.narrows.y).is_less_equal(
		tower.vent_at.y + 0.05
	)
	# The smoke outside comes from all around the hood, not from inside it.
	assert_float(outside.in_front).is_equal_approx(tower.hood_radius, 0.01)


## Leaves of doors and shutters, and tall gorse: her body finds them where they are seen.
func test_open_leaves_and_tall_gorse_stop_her_body() -> void:
	await PhysicsTicks.run(self, 3)
	var space := _level.get_world_3d().direct_space_state
	var solid: Array[Node3D] = []
	solid.append_array(_level.get_node("CasaPescatori/Ante").find_children("*", "", false, false))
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


## The old cliff was cut to let her into the cellar: no slab of it is left hanging in the mouth.
func test_no_old_rock_hangs_in_the_mouth_of_the_cellar() -> void:
	var drawn := _faces_of(_level.get_node(^"CantinaRupe"))
	for across in 8:
		for height: float in [0.7, 1.2, 1.8, 2.6, 3.4]:
			var eye := Vector3(1.2 + across * 0.5, height, -48.4)
			var hit := drawn.intersect_segment(eye, eye + Vector3.FORWARD * 3.6)
			assert_bool(hit.is_empty()).override_failure_message("roccia da %s" % eye).is_true()


## The gable and the chimney built outside stay out of the hall: nothing of them under its boards.
func test_the_gable_and_the_chimney_of_the_inn_stay_out_of_its_hall() -> void:
	for title: String in ["Frontone", "Camino"]:
		var part := _level.find_child(title, true, false) as MeshInstance3D
		assert_object(part).override_failure_message(title).is_not_null()
		var drawn := part.mesh.generate_triangle_mesh()
		var back := part.global_transform.affine_inverse()
		for along in 12:
			for deep: float in [-56.0, -56.5, -57.0, -57.5, -58.0, -60.6, -61.0]:
				var eye := back * Vector3(18.5 + along * 0.53, 28.6, deep)
				var top := back * Vector3(18.5 + along * 0.53, _boards_at(deep), deep)
				var hit := drawn.intersect_segment(eye, top)
				(
					assert_bool(hit.is_empty())
					. override_failure_message("%s %s" % [title, eye])
					. is_true()
				)


## The height of the boards under the roof of the inn, at `deep` (tetto_a in locanda_interno.py).
func _boards_at(deep: float) -> float:
	return 32.5 - absf(deep + 59.5) * 0.816 - 0.055


## The benches under the pergola and the chimney breast are not in the plan: they stop her too, and
## the road from the door to the bridge stays free beside them.
func test_the_benches_the_chimney_and_the_panes_of_the_inn_stop_her() -> void:
	await PhysicsTicks.run(self, 3)
	var space := _level.get_world_3d().direct_space_state
	var solids: Dictionary[Vector3, Vector3] = {
		Vector3(4.2, 23.3, -51.9): Vector3(4.2, 23.3, -51.2),
		Vector3(7.4, 23.3, -51.9): Vector3(7.4, 23.3, -51.2),
		Vector3(26.4, 24.5, -60.5): Vector3(25.2, 24.5, -60.5),
		Vector3(15.7, 24.5, -53.0): Vector3(15.7, 24.5, -56.0),  # the panes of a window
		Vector3(16.8, 24.2, -54.2): Vector3(16.8, 24.2, -54.9),  # an open leaf of the door
	}
	for from in solids:
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(from, solids[from]))
		assert_bool(hit.is_empty()).override_failure_message("%s" % from).is_false()
	var road := PhysicsRayQueryParameters3D.create(
		Vector3(16.0, 23.3, -51.9), Vector3(2.0, 23.3, -51.9)
	)
	assert_bool(space.intersect_ray(road).is_empty()).is_true()


## The sheets of the ground meet: what closes each gap is there, and faces who looks.
func test_no_gap_in_the_ground_shows_the_sea() -> void:
	var drawn := _faces_of(_level.get_node(^"Raccordi"))
	for title in GAPS:
		var eye: Vector3 = GAPS[title][0]
		var way := eye.direction_to(GAPS[title][1])
		var hit := drawn.intersect_ray(eye, way)
		assert_bool(hit.is_empty()).override_failure_message("aperto: " + title).is_false()
		if not hit.is_empty():
			var facing: Vector3 = hit["normal"]
			assert_float(facing.dot(way)).override_failure_message("di spalle: " + title).is_less(
				0.0
			)


## No ground ends in a straight cut: soil lies over the seam, a hand above it at most.
func test_soil_lies_where_two_grounds_meet() -> void:
	var drawn := _faces_of(_level.get_node(^"Raccordi"))
	for title in SOFT_EDGES:
		var seam := SOFT_EDGES[title]
		var hit := drawn.intersect_ray(seam + Vector3.UP * 0.35, Vector3.DOWN)
		assert_bool(hit.is_empty()).override_failure_message("netto: " + title).is_false()
		if not hit.is_empty():
			var ground: Vector3 = hit["position"]
			assert_float(ground.y).override_failure_message(title).is_between(
				seam.y - 0.1, seam.y + 0.3
			)


## The soil over the seams writes its depth first: if it threw a shadow, every strip would be drawn
## again for the sun.
func test_the_soil_over_the_seams_throws_no_shadow() -> void:
	var strips := _level.get_node(^"Raccordi").find_children(
		"lembo_passaggio_*", "MeshInstance3D", true, false
	)
	assert_int(strips.size()).is_greater(0)
	for strip: MeshInstance3D in strips:
		assert_int(strip.cast_shadow).override_failure_message(strip.name).is_equal(
			GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		)


## The earth of the roads hides the rock it lies on.
func test_no_rock_comes_through_the_roads_of_the_quarry() -> void:
	var earth := _faces_of(_level.get_node(^"CavaTerra"), "prato_*")
	var rock := _faces_of(_level.get_node(^"CavaTerra"), "cava_*")
	for spot in ROADS:
		for x in range(-5, 6):
			for z in range(-5, 6):
				var from := Vector3(spot.x + x * 0.04, 24.5, spot.y + z * 0.04)
				var above := earth.intersect_ray(from, Vector3.DOWN)
				var below := rock.intersect_ray(from, Vector3.DOWN)
				assert_bool(above.is_empty() or below.is_empty()).is_false()
				(
					assert_float((above["position"] as Vector3).y)
					. override_failure_message("roccia in vista: %s" % from)
					. is_greater((below["position"] as Vector3).y + 0.003)
				)


## The reef of the wreck carries her on the rock one sees: no hole, no ledge taller than a step.
func test_the_reef_is_walked_on_the_rock_one_sees() -> void:
	await get_tree().physics_frame
	await get_tree().physics_frame
	var space := _level.get_world_3d().direct_space_state
	for title in REEF_WAYS:
		var from: Vector2 = REEF_WAYS[title][0]
		var to: Vector2 = REEF_WAYS[title][1]
		var before_it := NAN
		for i in range(floori(from.distance_to(to) / 0.1) + 1):
			var at := from.move_toward(to, i * 0.1)
			var place := "%s, %s" % [title, at]
			var hit := space.intersect_ray(
				PhysicsRayQueryParameters3D.create(
					Vector3(at.x, 1.6, at.y), Vector3(at.x, -2.0, at.y)
				)
			)
			assert_bool(hit.is_empty()).override_failure_message("vuoto: " + place).is_false()
			if hit.is_empty() or not _is_reef(hit):
				before_it = NAN
				continue
			var height: float = hit["position"].y
			if not is_nan(before_it):
				var rise := absf(height - before_it)
				assert_float(rise).override_failure_message("gradino: " + place).is_less(STEP)
			before_it = height


## True if what the ray met is the rock, its sand or the landing, and not the wreck lying on them.
func _is_reef(hit: Dictionary) -> bool:
	var body: CollisionObject3D = hit["collider"]
	var owner_of_shape := body.shape_find_owner(hit["shape"])
	var title := String(body.shape_owner_get_owner(owner_of_shape).name)
	return title.begins_with("secca") or title.begins_with("spiaggia_secca")


## The triangles of the meshes of `shore`, to ask them with rays.
func _faces_of(shore: Node3D, pattern := "*") -> TriangleMesh:
	var faces: PackedVector3Array = []
	for view: MeshInstance3D in shore.find_children(pattern, "MeshInstance3D", true, false):
		faces.append_array(view.global_transform * view.mesh.get_faces())
	var all := TriangleMesh.new()
	all.create_from_faces(faces)
	return all
