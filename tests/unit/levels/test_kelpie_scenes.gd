extends GdUnitTestSuite
## The Whisper Reeds (KelpieScenes): its hours, the pool in the heightmap and its page.

const HEIGHT_PATH := "res://src/levels/stillmere/data/stillmere_height.r16"
const SIZE := 1536
const CATALOG := preload("res://src/resources/bestiary/slice_catalog.tres")


func _height(at: Vector2) -> float:
	var file := FileAccess.open(HEIGHT_PATH, FileAccess.READ)
	@warning_ignore("integer_division")
	var half := SIZE / 2
	file.seek(((roundi(at.y) + half) * SIZE + roundi(at.x) + half) * 2)
	return -6.0 + file.get_16() / 65535.0 * 66.0


func test_it_comes_only_at_night() -> void:
	assert_bool(KelpieScenes.is_night(23.0)).is_true()
	assert_bool(KelpieScenes.is_night(2.0)).is_true()
	assert_bool(KelpieScenes.is_night(12.0)).is_false()


func test_it_grazes_on_dry_mud_beside_a_pool_that_closes_over_it() -> void:
	assert_float(_height(KelpieScenes.HOME)).is_greater(0.0)
	assert_float(_height(KelpieScenes.DEEP)).is_less(-KelpieScenes.SUNK_DEPTH)


func test_the_tongue_of_mud_stays_out_of_the_water() -> void:
	for at in KelpieScenes.TONGUE:
		assert_float(_height(at)).is_greater(0.0)


func test_its_page_is_in_the_book() -> void:
	var page: BestiaryPage = CATALOG.page(&"kelpie")
	assert_object(page).is_not_null()
	for line_id: StringName in [&"mane", &"gentle", &"sticks", &"bridle"]:
		assert_object(page.line(line_id)).is_not_null()
