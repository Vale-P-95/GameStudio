## The containers placed in the lands (design/mechanics/scrigni-e-ricompense.md): each land has its
## count, every row says who left it there, and what it holds exists in the game.
extends GdUnitTestSuite

const LANDS: Array[String] = [
	"stillmere", "cedar_deep", "hollow_plains", "eight_vales", "narrows", "floe", "scrivenhold"
]
const COINS_A_LAND := 40


func test_each_land_has_its_bundles_baskets_and_coins() -> void:
	for land in LANDS:
		var kinds := {}
		var coins := 0
		for row: Dictionary in WeaponFindsData.containers(land):
			var kind := ContainerModel.kind_of(row["container"])
			kinds[kind] = int(kinds.get(kind, 0)) + 1
			coins += int(row.get("coins", 0))
		assert_int(kinds["bundle"]).override_failure_message(land).is_equal(4)
		assert_int(kinds["basket"]).override_failure_message(land).is_equal(6)
		assert_int(coins).override_failure_message(land).is_equal(COINS_A_LAND)


func test_every_container_has_a_reason_and_a_prize() -> void:
	var catalog := ItemCatalog.new()
	for land in LANDS:
		for row: Dictionary in WeaponFindsData.containers(land):
			var id: String = row["id"]
			assert_str(row.get("why", "")).override_failure_message(id).is_not_empty()
			var prize: bool = row.has("coins") or row.has("items") or row.has("weapon")
			assert_bool(prize).override_failure_message(id).is_true()
			for item: String in row.get("items", {}):
				assert_object(catalog.get_material(item)).override_failure_message(id).is_not_null()
			if row.has("weapon"):
				var weapon := WeaponFindsData.weapon(row["weapon"])
				assert_object(weapon).override_failure_message(id).is_not_null()
