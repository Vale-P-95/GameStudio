extends GdUnitTestSuite
## Kappa and Tarantasio are heard before they hit (I-43), and the fever breath
## has a warning of its own, so the player knows to leave the cloud.

const KAPPA := "res://src/gameplay/creatures/kappa/kappa.tscn"
const TARANTASIO := "res://src/gameplay/creatures/tarantasio/tarantasio.tscn"
const GRAB := "res://src/resources/attacks/kappa_grab.tres"
const FEVER := "res://src/resources/attacks/t_fever_breath.tres"
const SLAM := "res://src/resources/attacks/t_shore_slam.tres"


func _spawn(path: String) -> Creature:
	var creature: Creature = auto_free((load(path) as PackedScene).instantiate())
	add_child(creature)
	creature.bt_player.set_active(false)
	return creature


func test_each_voice_has_every_call_on_the_effects_bus() -> void:
	for path: String in [KAPPA, TARANTASIO]:
		var voice: CreatureVoice = _spawn(path).get_node("Voice")
		assert_str(String(voice.bus)).is_equal("SFX")
		assert_object(voice.breath).is_not_null()
		assert_object(voice.warning).is_not_null()
		assert_object(voice.bellow).is_not_null()


func test_the_kappa_grab_is_announced() -> void:
	var kappa := _spawn(KAPPA)
	var voice: CreatureVoice = kappa.get_node("Voice")
	kappa.start_attack(load(GRAB))
	assert_bool(voice.playing).is_true()
	assert_object(voice.stream).is_equal(voice.warning)


func test_the_fever_breath_has_its_own_warning() -> void:
	var dragon := _spawn(TARANTASIO)
	var voice: CreatureVoice = dragon.get_node("Voice")
	dragon.start_attack(load(FEVER))
	assert_object(voice.stream).is_equal(voice.attack_warnings[&"t_fever_breath"])
	assert_object(voice.stream).is_not_equal(voice.warning)


func test_the_other_attacks_of_the_dragon_use_the_common_warning() -> void:
	var dragon := _spawn(TARANTASIO)
	var voice: CreatureVoice = dragon.get_node("Voice")
	dragon.start_attack(load(SLAM))
	assert_object(voice.stream).is_equal(voice.warning)


func test_the_fever_warning_stops_when_the_attack_is_broken() -> void:
	var dragon := _spawn(TARANTASIO)
	var voice: CreatureVoice = dragon.get_node("Voice")
	dragon.start_attack(load(FEVER))
	dragon.cancel_attack()
	await await_millis(600)
	assert_bool(voice.playing).is_false()


func test_the_dragon_roars_when_it_surfaces() -> void:
	var dragon: Tarantasio = _spawn(TARANTASIO)
	var voice: CreatureVoice = dragon.get_node("Voice")
	dragon.dive_time = 0.1
	dragon.phase_changed.emit(2)
	assert_bool(dragon.diving).is_true()
	await await_millis(500)
	assert_object(voice.stream).is_equal(voice.bellow)
	assert_bool(voice.playing).is_true()
