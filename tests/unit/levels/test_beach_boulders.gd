## The boulders at the end of the beach: many shapes, none beside its twin, none hollow underneath.
extends GdUnitTestSuite

const LIBRARY := "res://assets/art/environments/narrows_riva/massi_riva.glb"
const BOULDERS := "res://src/levels/narrows_porto/zone/massi_spiaggia.tres"
const CHIPS := "res://src/levels/narrows_porto/zone/schegge_spiaggia.tres"
## Two alike closer than this (m) are seen together by who walks on the beach.
const BESIDE := 3.0
## Smaller than this (m, across) a rock only fills a gap.
const LARGE := 2.4
## Turned less than this from each other (the cosine of the angle) two alike show the same face up.
const SAME_FACE := 0.9


func _meshes() -> Dictionary[String, Mesh]:
	var built := (load(LIBRARY) as PackedScene).instantiate()
	var meshes: Dictionary[String, Mesh] = {}
	for found: MeshInstance3D in built.find_children("*", "MeshInstance3D", true, false):
		meshes[String(found.name)] = found.mesh
	built.free()
	return meshes


func test_every_boulder_is_whole_underneath() -> void:
	var meshes := _meshes()
	assert_int(meshes.size()).is_equal(6 * ShorePlants.LEVELS)
	for title in meshes:
		var faces := meshes[title].get_faces()
		var sides: Dictionary[String, int] = {}
		for i in range(0, faces.size(), 3):
			for k in 3:
				var a := str(faces[i + k].snappedf(0.0001))
				var b := str(faces[i + (k + 1) % 3].snappedf(0.0001))
				var side := a + b if a < b else b + a
				sides[side] = sides.get(side, 0) + 1
		var open := sides.values().count(1)
		assert_int(open).override_failure_message("%s: %d open" % [title, open]).is_less(4)


func test_no_shape_rules_the_beach() -> void:
	var meshes := _meshes()
	for path in [BOULDERS, CHIPS]:
		var planting := load(path) as ShorePlanting
		assert_int(planting.places.size()).is_equal(planting.kinds.size())
		for kind in planting.kinds:
			assert_bool(meshes.has(kind + "_l0")).is_true()
			assert_object(load(TideCorner.MATERIALS % kind)).is_instanceof(Material)
			var share := float(planting.kinds.count(kind)) / planting.kinds.size()
			assert_float(share).override_failure_message(kind).is_less(0.3)


func test_two_large_twins_never_stand_side_by_side() -> void:
	var meshes := _meshes()
	var planting := load(BOULDERS) as ShorePlanting
	var large: Array[int] = []
	for i in planting.kinds.size():
		var box := planting.places[i] * meshes[planting.kinds[i] + "_l0"].get_aabb()
		if box.get_longest_axis_size() > LARGE:
			large.append(i)
	assert_int(large.size()).is_greater(10)
	for i in large:
		for j in large:
			if i >= j or planting.kinds[i] != planting.kinds[j]:
				continue
			var one := planting.places[i]
			var other := planting.places[j]
			var up := one.basis.orthonormalized().inverse() * Vector3.UP
			var other_up := other.basis.orthonormalized().inverse() * Vector3.UP
			if one.origin.distance_to(other.origin) < BESIDE:
				(
					assert_float(up.dot(other_up))
					. override_failure_message("%s at %s" % [planting.kinds[i], one.origin])
					. is_less(SAME_FACE)
				)
