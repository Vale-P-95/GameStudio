extends GdUnitTestSuite

const PLAYER := "res://src/gameplay/player/player.tscn"


func test_the_floor_picks_the_step() -> void:
	assert_str(PlayerSounds.step_for("Terrain", false)).is_equal("wren_step_grass")
	assert_str(PlayerSounds.step_for("Plank3", false)).is_equal("wren_step_wood")
	assert_str(PlayerSounds.step_for("Pillar", false)).is_equal("wren_step_stone")
	assert_str(PlayerSounds.step_for("Terrain", true)).is_equal("wren_step_mud")


func test_every_take_is_in_the_project() -> void:
	for sound: StringName in PlayerSounds.TAKES:
		for i in PlayerSounds.TAKES[sound]:
			assert_bool(ResourceLoader.exists(PlayerSounds.DIR % [sound, i + 1])).is_true()


func test_a_dodge_and_a_swing_are_heard() -> void:
	var player: Player = auto_free((load(PLAYER) as PackedScene).instantiate())
	player.read_device_input = false
	add_child(player)
	var sounds := player.get_node("PlayerSounds") as PlayerSounds
	sounds.set_physics_process(false)
	player.state = Player.State.DODGE
	sounds.call("_watch_actions")
	var body: AudioStreamPlayer = sounds.get("_body")
	assert_bool(body.playing).is_true()
	body.stop()
	player.state = Player.State.ATTACK
	sounds.call("_watch_actions")
	assert_bool(body.playing).is_true()


func test_a_blocked_hit_and_an_open_hit_sound_different() -> void:
	var player: Player = auto_free((load(PLAYER) as PackedScene).instantiate())
	player.read_device_input = false
	add_child(player)
	var sounds := player.get_node("PlayerSounds") as PlayerSounds
	var body: AudioStreamPlayer = sounds.get("_body")
	var streams: Dictionary = sounds.get("_streams")
	var info := DamageInfo.new()
	sounds.call("_on_damaged", info)
	assert_object(body.stream).is_same(streams[&"wren_hurt"])
	info.blocked = true
	sounds.call("_on_damaged", info)
	assert_object(body.stream).is_same(streams[&"wren_guard_block"])


func test_low_health_brings_breath_then_heart_and_healing_quiets_it() -> void:
	var player: Player = auto_free((load(PLAYER) as PackedScene).instantiate())
	player.read_device_input = false
	add_child(player)
	var low := player.get_node("LowHealthSounds") as LowHealthSounds
	low.set_physics_process(false)
	player.health.current = player.health.max_health * 0.4
	low._physics_process(1.5)
	assert_bool(low.breath.playing).is_true()
	assert_bool(low.heart.playing).is_false()
	player.health.current = player.health.max_health * 0.1
	low._physics_process(1.5)
	assert_bool(low.heart.playing).is_true()
	assert_bool(low.muffle.playing).is_true()
	player.health.current = player.health.max_health
	low._physics_process(3.0)
	assert_float(low.heart.volume_db).is_equal(LowHealthSounds.SILENT_DB)
