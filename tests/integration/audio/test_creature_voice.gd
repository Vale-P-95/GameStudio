extends GdUnitTestSuite
## The hodag is heard before it hits (I-43), and its bellow quiets the music.

const HODAG := "res://src/gameplay/creatures/hodag/hodag.tscn"
const CHARGE := "res://src/resources/attacks/hodag_charge.tres"
const GORE := "res://src/resources/attacks/hodag_gore.tres"
const LAND := "res://src/levels/audio/stillmere_audio.tscn"

var _hodag: Creature
var _voice: CreatureVoice


func before_test() -> void:
	_hodag = auto_free((load(HODAG) as PackedScene).instantiate())
	add_child(_hodag)
	_hodag.bt_player.set_active(false)
	_voice = _hodag.get_node("Voice")


func test_the_voice_plays_on_the_effects_bus() -> void:
	assert_str(String(_voice.bus)).is_equal("SFX")


func test_the_charge_is_announced_at_full_level() -> void:
	_hodag.start_attack(load(CHARGE))
	assert_bool(_voice.playing).is_true()
	assert_object(_voice.stream).is_equal(_voice.warning)
	assert_float(_voice.pitch_scale).is_equal(1.0)


func test_a_parryable_attack_has_a_lighter_warning() -> void:
	_hodag.start_attack(load(GORE))
	assert_object(_voice.stream).is_equal(_voice.warning)
	assert_float(_voice.pitch_scale).is_equal_approx(_voice.parryable_pitch, 0.001)


func test_the_warning_stops_when_the_attack_is_broken() -> void:
	_hodag.start_attack(load(CHARGE))
	_hodag.cancel_attack()
	await await_millis(600)
	assert_bool(_voice.playing).is_false()


func test_it_breathes_when_it_is_not_attacking() -> void:
	_voice.breath_pause_min = 0.05
	_voice.breath_pause_max = 0.1
	_voice._breath_wait = 0.05
	await await_millis(300)
	assert_bool(_voice.playing).is_true()
	assert_object(_voice.stream).is_equal(_voice.breath)


func test_an_attack_does_not_cut_the_bellow() -> void:
	_hodag.on_roared()
	_hodag.start_attack(load(GORE))
	assert_object(_voice.stream).is_equal(_voice.bellow)


func test_the_bellow_quiets_the_music_but_not_the_marsh() -> void:
	var land: LandAudio = (load(LAND) as PackedScene).instantiate()
	land.first_wait = 0.0
	land.hush_fade = 0.1
	add_child(auto_free(land))
	await await_millis(200)
	assert_bool(land.is_music_playing()).is_true()
	_hodag.on_roared()
	await await_millis(400)
	assert_bool(land.is_music_playing()).is_false()
	assert_bool(land.is_ambience_playing()).is_true()
