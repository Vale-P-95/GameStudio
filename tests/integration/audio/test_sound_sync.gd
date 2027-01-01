## Sounds on time with what is seen: files that start at once, footfalls taken
## from the pose, swings timed on the clip's blow.
extends GdUnitTestSuite

const PLAYER := "res://src/gameplay/player/player.tscn"
## Sounds that answer a gesture: none may start with silence.
const GESTURES: Array[String] = [
	"wren_step",
	"wren_hurt",
	"wren_guard",
	"wren_parry",
	"wren_dodge",
	"wren_swing",
	"wren_jump_land",
	"wren_climb",
	"wren_hit",
	"sfx_door",
	"sfx_tell",
	"sfx_pick",
	"_step_",
	"_hurt_",
	"_tell_",
	"_roar_",
	"_bellow_",
]
## Longest silence at the head of a step: the foot is seen to land on one frame.
const MAX_STEP_LEAD := 0.02
## Longest silence accepted at the head of a gesture sound, in seconds.
const MAX_LEAD := 0.06


func test_gesture_sounds_start_at_once() -> void:
	var late: Array[String] = []
	for folder: String in ["res://audio/wren", "res://audio/sfx"]:
		for file in DirAccess.get_files_at(folder):
			if not file.ends_with(".wav") or not _is_gesture(file):
				continue
			var lead := _silence_of("%s/%s" % [folder, file])
			if lead > (MAX_STEP_LEAD if file.begins_with("wren_step") else MAX_LEAD):
				late.append("%s starts after %d ms" % [file, roundi(lead * 1000.0)])
	assert_array(late).is_empty()


func test_a_foot_sounds_once_when_it_comes_down() -> void:
	var contacts: FootContacts = auto_free(FootContacts.new())
	contacts.track(1)
	var down := 0
	# Three steps of half a second each: 10 cm up and back to the ground.
	for frame in 90:
		var height := 0.03 + 0.1 * maxf(sin(TAU * frame / 30.0), 0.0)
		if contacts.feed(PackedFloat32Array([height]), 1.0 / 60.0):
			down += 1
			# Within 0.1 s of the foot touching the ground.
			assert_float(float(frame % 30)).is_between(9.0, 21.0)
	assert_int(down).is_equal(3)


func test_a_foot_at_rest_is_silent() -> void:
	var contacts: FootContacts = auto_free(FootContacts.new())
	contacts.track(1)
	for frame in 90:
		var breath := 0.05 + 0.005 * sin(frame * 0.2)
		assert_bool(contacts.feed(PackedFloat32Array([breath]), 1.0 / 60.0)).is_false()


func test_wren_walks_on_her_own_feet_and_swings_on_the_blow() -> void:
	var player: Player = auto_free((load(PLAYER) as PackedScene).instantiate())
	player.read_device_input = false
	add_child(player)
	var sounds := player.get_node("PlayerSounds") as PlayerSounds
	var watcher := FootContacts.find_under(player, player)
	assert_object(watcher).is_not_null()
	watcher.free()
	var attacks: Array = (player.get(&"_light_attacks") as Array).duplicate()
	attacks.append(player.get(&"_heavy_attack"))
	for attack: AttackData in attacks:
		if attack == null:
			continue
		var strike := sounds.strike_time(attack)
		# The blow is seen inside the swing, never before it or in its last third.
		assert_float(strike).is_between(0.03, attack.total_time() * 0.67)


func _is_gesture(file: String) -> bool:
	for part in GESTURES:
		if file.contains(part):
			return true
	return false


## Seconds before the file reaches -30 dB under its own peak.
func _silence_of(path: String) -> float:
	var wav := FileAccess.get_file_as_bytes(path)
	var channels := wav.decode_u16(22)
	var rate := wav.decode_u32(24)
	var at := 12
	while wav.slice(at, at + 4).get_string_from_ascii() != "data":
		at += 8 + wav.decode_u32(at + 4)
	var start := at + 8
	var count := mini(wav.decode_u32(at + 4), wav.size() - start) / 2
	var peak := 0
	for i in count:
		peak = maxi(peak, absi(wav.decode_s16(start + i * 2)))
	var floor_level := peak * 0.0316
	for i in count:
		if absi(wav.decode_s16(start + i * 2)) > floor_level:
			return float(i / channels) / rate
	return INF
