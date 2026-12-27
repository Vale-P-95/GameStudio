extends GdUnitTestSuite

const PLAYER := "res://src/gameplay/player/player.tscn"
const KAPPA := "res://src/gameplay/creatures/kappa/kappa.tscn"


func test_the_floor_picks_the_step() -> void:
	assert_str(PlayerSounds.step_for("Terrain", false)).is_equal("wren_step_grass")
	assert_str(PlayerSounds.step_for("Plank3", false)).is_equal("wren_step_wood")
	assert_str(PlayerSounds.step_for("Pillar", false)).is_equal("wren_step_stone")
	assert_str(PlayerSounds.step_for("Terrain", true)).is_equal("wren_step_water")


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


func test_creatures_have_their_takes() -> void:
	for wanted: Array in [["hodag", "hurt"], ["kappa", "step"], ["humbaba", "hurt"]]:
		assert_bool(ResourceLoader.exists(CreatureFoley.DIR % [wanted[0], wanted[1], 1])).is_true()


func test_a_hit_on_a_creature_is_heard() -> void:
	var kappa: Creature = auto_free((load(KAPPA) as PackedScene).instantiate())
	add_child(kappa)
	var foley := kappa.get_node("Foley") as CreatureFoley
	var info := DamageInfo.new()
	info.target = kappa
	Events.hit_landed.emit(info)
	assert_bool(foley.players[&"hurt"].playing).is_true()


func test_each_attack_colour_and_range_has_its_cue() -> void:
	for parryable: bool in [true, false]:
		for far: bool in [true, false]:
			assert_bool(ResourceLoader.exists(CreatureFoley.tell_path(parryable, far))).is_true()
	var kappa: Creature = auto_free((load(KAPPA) as PackedScene).instantiate())
	add_child(kappa)
	var foley := kappa.get_node("Foley") as CreatureFoley
	var attack := AttackData.new()
	attack.parryable = false
	attack.travel_speed = 10.0
	kappa.attack_started.emit(attack)
	assert_bool(foley.tell.playing).is_true()
	assert_str(foley.tell.stream.resource_path).is_equal(CreatureFoley.tell_path(false, true))
	attack.jumpable = true
	attack.parryable = true
	kappa.attack_started.emit(attack)
	assert_str(foley.tell.stream.resource_path).is_equal(CreatureFoley.tell_path(false, true))
	assert_float(foley.tell.pitch_scale).is_less(1.0)


func test_the_pieces_of_the_villages_sound_as_what_they_are() -> void:
	for wooden: String in [
		"marsh_pier_4",
		"marsh_walkway_high",
		"marsh_stairs_wood",
		"PierModule2",
		"floe_jetty_300",
		"marsh_jetty_narrow",
		"forest_spiral_stair",
		"forest_rope_ladder",
		"coast_quay_300_steps",
		"coast_quay_300_deck",
		"coast_lee_altana"
	]:
		assert_str(PlayerSounds.step_for(wooden, false)).is_equal("wren_step_wood")
	for stony: String in [
		"marsh_stairs_stone", "stairs_worn", "paving", "marsh_retain_250", "coast_quay_300_a"
	]:
		assert_str(PlayerSounds.step_for(stony, false)).is_equal("wren_step_stone")


func test_a_floor_says_what_it_is_even_from_its_parent() -> void:
	var room: Node3D = auto_free(Node3D.new())
	var body := StaticBody3D.new()
	room.add_child(body)
	room.set_meta(&"floor", InteriorRoom.floor_of_room(&"inn_common"))
	assert_str(PlayerSounds.floor_of(body)).is_equal("wood")
	assert_str(InteriorRoom.floor_of_room(&"potter_cellar")).is_equal("stone")
