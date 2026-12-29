extends GdUnitTestSuite
## The rope of the crane of the harbour is one: it goes on from the axle to the sheave to the hook,
## and what is wound on the axle is what has come in.

const LEAST := 1.1
const MOST := 8.76
const START := 4.2
const AXLE := Vector3(-0.53, 2.5, 0.0)
const SHEAVE := Vector3(0.35, 5.46, 6.5)
const DRUM := 0.189
const GROOVE := 0.169
## The mast stands here along the boom, and the rope goes between its two posts (m).
const MAST := 1.92
const HALF_GAP := 0.115
## Old riggers keep the rope of a smooth barrel within this of the straight way (degrees).
const FLEET_MOST := 1.5

var _rope: CraneRope


func before_test() -> void:
	_rope = auto_free(CraneRope.new())
	add_child(_rope)
	_rope.set_up(
		AXLE, SHEAVE, Vector2(DRUM, GROOVE), Vector2(0.655, 0.0), Vector3(START, MOST, LEAST), 22.0
	)


## Middle of the last ring drawn on the axle, in the house.
func _end_of_turns() -> Vector3:
	var data := (_rope._turns.mesh as ArrayMesh).surface_get_arrays(0)
	var index: PackedInt32Array = data[Mesh.ARRAY_INDEX]
	var points: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
	var ring := index[index.size() - 1] / CraneRope.RING
	var middle := Vector3.ZERO
	for j in CraneRope.SIDES:
		middle += points[ring * CraneRope.RING + j] / CraneRope.SIDES
	return _rope.barrel.transform * middle


func test_the_straight_part_goes_on_from_the_last_turn() -> void:
	for payout: float in [LEAST, 2.7, START, 6.13, MOST]:
		_rope.show_at(payout)
		var leaves := _rope.leaves_at(payout)
		# The turns are drawn in pieces: the last one ends within one of them.
		var piece := TAU / CraneRope.PIECES * DRUM
		assert_float(_end_of_turns().distance_to(leaves)).is_less(piece + 0.002)
		var lead := _rope._lead
		var half := (lead.mesh as CylinderMesh).height * 0.5
		assert_vector(lead.transform * Vector3(0.0, half, 0.0)).is_equal_approx(
			leaves, Vector3.ONE * 0.001
		)


func test_every_metre_in_is_a_metre_more_on_the_axle() -> void:
	var more := (_rope.turns_at(LEAST) - _rope.turns_at(MOST)) * TAU * DRUM
	assert_float(more).is_equal_approx(MOST - LEAST, 0.001)
	assert_float(_rope.turns_at(MOST)).is_between(CraneRope.DEAD_TURNS, CraneRope.DEAD_TURNS + 1.0)


func test_the_rope_stays_between_the_posts_and_near_the_straight_way() -> void:
	for payout: float in [LEAST, START, MOST]:
		assert_float(rad_to_deg(_rope.fleet_angle(payout))).is_less(FLEET_MOST)
		var from := _rope.leaves_at(payout)
		var share := (MAST - from.z) / (SHEAVE.z - from.z)
		var aside := absf(lerpf(from.x, SHEAVE.x, share) - SHEAVE.x)
		assert_float(aside + CraneRope.RADIUS).is_less(HALF_GAP)
