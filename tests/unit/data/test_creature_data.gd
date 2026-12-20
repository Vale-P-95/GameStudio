extends GdUnitTestSuite

const HODAG := "res://src/resources/creatures/hodag.tres"


func test_registry_finds_hodag() -> void:
	var registry := DataRegistry.new()
	var hodag := registry.get_creature(&"hodag")
	assert_object(hodag).is_not_null()
	assert_array(registry.creature_ids()).contains([&"hodag"])


func test_registry_unknown_id_is_null() -> void:
	assert_object(DataRegistry.new().get_creature(&"no_such_creature")).is_null()


func test_hodag_page_has_three_study_lines() -> void:
	var hodag: CreatureData = load(HODAG)
	assert_str(hodag.page_as_found).is_equal("Savage.")
	assert_int(hodag.page_lines.size()).is_equal(3)
	assert_object(hodag.get_line(&"smell")).is_not_null()
	assert_object(hodag.get_line(&"missing")).is_null()


func test_hodag_grants_bellow() -> void:
	var hodag: CreatureData = load(HODAG)
	assert_str(String(hodag.passage.id)).is_equal("bellow")


func test_hodag_attacks_have_positive_timing() -> void:
	var hodag: CreatureData = load(HODAG)
	assert_int(hodag.attacks.size()).is_greater(0)
	for attack in hodag.attacks:
		assert_float(attack.total_time()).is_greater(0.0)
		assert_float(attack.damage).is_greater(0.0)


func test_player_stats_reference_attacks() -> void:
	var stats: PlayerStats = load("res://src/resources/player/player_stats.tres")
	assert_object(stats.light_attack).is_not_null()
	assert_object(stats.heavy_attack).is_not_null()
	assert_float(stats.heavy_attack.damage).is_greater(stats.light_attack.damage)
