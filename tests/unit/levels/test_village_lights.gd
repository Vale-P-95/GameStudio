## Fires, lamps, chimney smoke and puddles that a layout file puts in a village.
extends GdUnitTestSuite

const GROUND := 3.0
const DATA := {
	"fires": [[1.0, 2.0, 0.5, 0.8]],
	"lamps": [[4.0, 5.0, 2.0, "#FFB45A", 2.0, 8.0]],
	"smokes": [[6.0, 7.0, 5.0, 0.6]],
	"puddles": [[8.0, 9.0, 2.5, 1.0, 30.0], [10.0, 11.0, 2.0, 0.8, 0.0]],
}


func _flat(_x: float, _z: float) -> float:
	return GROUND


func _village(data: Dictionary) -> VillageLights:
	var host := auto_free(Node3D.new()) as Node3D
	add_child(host)
	return VillageLights.build(host, data, _flat)


func test_everything_stands_at_its_height_over_the_ground() -> void:
	var village := _village(DATA)
	var lamp := village.find_children("*", "OmniLight3D", false, false)[0] as OmniLight3D
	assert_vector(lamp.position).is_equal(Vector3(4.0, GROUND + 2.0, 5.0))
	var smoke := village.find_children("*", "ChimneySmoke", false, false)[0] as ChimneySmoke
	assert_vector(smoke.position).is_equal(Vector3(6.0, GROUND + 5.0, 7.0))
	assert_float(smoke.size).is_equal_approx(0.6, 0.001)


func test_puddles_share_one_draw_and_lie_on_the_ground() -> void:
	var puddles := _village(DATA).get_node("Puddles") as MultiMeshInstance3D
	assert_int(puddles.multimesh.instance_count).is_equal(2)
	var first := VillageLights.puddle_spot(DATA["puddles"][0], _flat)
	assert_float(first.origin.y).is_between(GROUND, GROUND + 0.1)
	assert_float(first.basis.x.length()).is_equal_approx(2.5, 0.001)
	assert_float(first.basis.z.length()).is_equal_approx(1.0, 0.001)


func test_a_village_without_lists_stays_empty() -> void:
	assert_int(_village({}).get_child_count()).is_equal(0)


func test_lamps_are_low_at_noon_and_full_at_night() -> void:
	assert_float(VillageLights.lamp_share(12.5)).is_equal_approx(VillageLights.DAY_SHARE, 0.01)
	assert_float(VillageLights.lamp_share(22.0)).is_equal_approx(1.0, 0.01)
	assert_float(VillageLights.lamp_share(18.0)).is_greater(VillageLights.lamp_share(15.0))
