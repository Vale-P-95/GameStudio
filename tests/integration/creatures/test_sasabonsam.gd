extends GdUnitTestSuite
## The fight with the sasabonsam (design/mechanics/incontro-sasabonsam.md): he strikes from the
## bough by distance, comes down and climbs back, and falls when Wren breaks the bough.

const SCENE := "res://src/gameplay/creatures/sasabonsam/sasabonsam.tscn"
const LAND := -0.25
## Top of the box of Wren's blades (player.gd, _fit_hitbox), and the seconds she needs to come
## back from a roll and strike twice.
const BLADE_TOP := 1.6
const HANG_AT_LEAST := 1.4
const SEAT := Vector3(0.0, Sasabonsam.PERCH_HEIGHT, 0.0)

var _world: Node3D
var _wren: CharacterBody3D
var _him: Sasabonsam
var _bough: SasabonsamBough


func before_test() -> void:
	_world = auto_free(Node3D.new())
	add_child(_world)
	var floor_body := StaticBody3D.new()
	var slab := BoxShape3D.new()
	slab.size = Vector3(200.0, 1.0, 200.0)
	var shape := CollisionShape3D.new()
	shape.shape = slab
	floor_body.add_child(shape)
	floor_body.position.y = LAND - 0.5
	_world.add_child(floor_body)
	_wren = CharacterBody3D.new()
	_wren.collision_layer = 2
	var body := CollisionShape3D.new()
	body.shape = CapsuleShape3D.new()
	body.position.y = 1.0
	_wren.add_child(body)
	_wren.add_to_group(&"player")
	_world.add_child(_wren)
	_wren.global_position = Vector3(0.0, LAND, 60.0)
	_bough = SasabonsamBough.new()
	_bough.position = SEAT + Vector3(2.6, -SasabonsamBough.RADIUS, 0.0)
	_bough.rotation.y = PI
	_world.add_child(_bough)
	_him = (load(SCENE) as PackedScene).instantiate()
	_him.position = SEAT
	(_him.get_node("Visual") as Node3D).rotation.y = PI
	_him.bough = _bough
	_him.ground = func(_x: float, _z: float) -> float: return LAND
	_world.add_child(_him)
	await PhysicsTicks.run(self, 2)


func _stand(x: float, z: float) -> void:
	_wren.global_position = Vector3(x, LAND, z)


## Waits until `clip` is over, or fails after `seconds`.
func _until_over(clip: StringName, seconds: float) -> void:
	var over := [false]
	_him.move_finished.connect(func(done: StringName) -> void: over[0] = over[0] or done == clip)
	for i in ceili(seconds * 60.0):
		await PhysicsTicks.run(self, 1)
		if over[0]:
			return
	fail("%s did not end in %.1f s" % [clip, seconds])


func _hit(box: String, ranged: bool, amount := 10.0) -> void:
	var info := DamageInfo.new()
	info.attacker = _wren
	info.amount = amount
	info.ranged = ranged
	(_him.get_node(box) as Hurtbox).receive_hit(info)


func test_he_notices_wren_below_and_forgets_her_after_a_while() -> void:
	assert_bool(_him.is_lurking()).is_false()
	_stand(0.0, _him.notice_distance - 1.0)
	await PhysicsTicks.run(self, 5)
	assert_bool(_him.is_lurking()).is_true()
	_him.patience = 0.5
	_stand(0.0, _him.forget_distance + 5.0)
	await PhysicsTicks.run(self, 180)
	assert_bool(_him.is_lurking()).is_false()


func test_on_the_bough_the_distance_chooses_the_move() -> void:
	assert_str(_him.choose_on_bough(Vector3(0.0, LAND, 1.0))).is_equal(Sasabonsam.GRAB)
	assert_str(_him.choose_on_bough(Vector3(2.0, LAND, 6.0))).is_equal(Sasabonsam.DIVE)
	# Out of reach he waits, then climbs down to look for her.
	assert_str(_him.choose_on_bough(Vector3(0.0, LAND, 15.0), 1.0)).is_empty()
	var after := _him.choose_on_bough(Vector3(0.0, LAND, 15.0), _him.reach_patience)
	assert_str(after).is_equal(Sasabonsam.DESCEND)


func test_without_hooks_he_never_snatches_again() -> void:
	var hooks := _him.get_node("HookPart") as BreakablePart
	_hit("FootHurtboxL", false, hooks.max_hp)
	assert_bool(hooks.is_broken()).is_true()
	assert_str(_him.choose_on_bough(Vector3(0.0, LAND, 1.0))).is_equal(Sasabonsam.DIVE)


func test_after_a_missed_snatch_his_feet_hang_within_reach_of_a_blade() -> void:
	_stand(0.0, 1.0)
	for i in 300:
		await PhysicsTicks.run(self, 1)
		if _him.current_move() == Sasabonsam.GRAB:
			break
	_stand(0.0, 5.0)
	var foot := _him.get_node("FootHurtboxL/CollisionShape3D") as CollisionShape3D
	var below := (foot.shape as SphereShape3D).radius
	var within := 0
	var last := Engine.get_physics_frames()
	while _him.current_move() == Sasabonsam.GRAB:
		await PhysicsTicks.run(self, 1)
		var now := Engine.get_physics_frames()
		if foot.global_position.y - below < LAND + BLADE_TOP:
			within += now - last
		last = now
	var seconds := float(within) / Engine.physics_ticks_per_second
	assert_float(seconds).is_greater(HANG_AT_LEAST)


func test_a_dive_lands_on_wren_and_he_climbs_back_to_his_seat() -> void:
	_him.ground_time = 0.0
	_stand(3.0, 5.0)
	await _until_over(Sasabonsam.DIVE, 8.0)
	assert_int(_him.place).is_equal(Sasabonsam.Place.GROUND)
	assert_vector(_him.global_position).is_equal_approx(Vector3(3.0, LAND, 5.0), Vector3.ONE * 0.1)
	_stand(0.0, 14.0)
	await _until_over(Sasabonsam.CLIMB, 16.0)
	assert_int(_him.place).is_equal(Sasabonsam.Place.BOUGH)
	var seat := SEAT + Vector3.DOWN * _bough.sink()
	assert_vector(_him.global_position).is_equal_approx(seat, Vector3.ONE * 0.1)


func test_his_own_weight_never_breaks_the_bough() -> void:
	for i in 40:
		_bough.bear(16.0)
	assert_bool(_bough.is_broken()).is_false()
	assert_float(_bough.left).is_equal(_bough.own_weight_floor)
	# While he climbs, not even Wren can break it under his hands.
	_bough.holding = true
	_bough.strike(100.0)
	assert_bool(_bough.is_broken()).is_false()


func test_when_the_bough_breaks_he_falls_and_stays_down() -> void:
	_stand(0.0, 14.0)
	await PhysicsTicks.run(self, 10)
	_bough.strike(_bough.strength)
	var full := _him.data.max_resolve
	assert_float(_him.resolve.resolve).is_equal_approx(full * (1.0 - _him.bough_share), 0.1)
	assert_bool(_him.resolve.is_stunned()).is_true()
	await _until_over(Sasabonsam.FALL, 9.0)
	assert_int(_him.place).is_equal(Sasabonsam.Place.GROUND)
	assert_float(_him.global_position.y).is_equal_approx(LAND, 0.1)
	_him.ground_time = 0.0
	await PhysicsTicks.run(self, 60)
	assert_str(_him.current_move()).is_not_equal(Sasabonsam.CLIMB)


func test_a_stone_on_the_bough_wears_it_and_leaves_him_unhurt() -> void:
	var info := DamageInfo.new()
	info.attacker = _wren
	info.amount = 12.0
	info.ranged = true
	(_bough.get_node("BoughHurtbox") as Hurtbox).receive_hit(info)
	assert_float(_bough.left).is_equal(_bough.strength - _bough.stone_wear)
	assert_float(_him.resolve.resolve).is_equal(_him.data.max_resolve)


func test_beaten_on_the_bough_he_comes_down_before_the_formula() -> void:
	_stand(0.0, 14.0)
	await PhysicsTicks.run(self, 10)
	_him.resolve.apply_tale_action(_him.data.max_resolve)
	assert_bool(_him.can_be_catalogued()).is_false()
	await _until_over(Sasabonsam.DESCEND, 9.0)
	await PhysicsTicks.run(self, 5)
	assert_str(_him.current_move()).is_equal(Sasabonsam.YIELD)
	assert_bool(_him.can_be_catalogued()).is_true()


func test_his_body_is_heard_where_the_clip_puts_it() -> void:
	var sounds := _him.get_node("Sounds") as SasabonsamSounds
	for sound: StringName in [
		&"ambush",
		&"back_fall",
		&"call",
		&"caught",
		&"chain",
		&"claw",
		&"climb",
		&"descend",
		&"dive_fall",
		&"dive_land",
		&"falling",
		&"foot_hit",
		&"getup",
		&"grab_snap",
		&"hook_click",
		&"rage",
		&"slam",
		&"yield"
	]:
		assert_bool(sounds.players.has(sound)).override_failure_message(sound).is_true()
	_him.travel(Sasabonsam.DIVE)
	await PhysicsTicks.run(self, 30)
	assert_bool(sounds.players[&"dive_fall"].playing).is_false()
	await PhysicsTicks.run(self, 18)
	assert_bool(sounds.players[&"dive_fall"].playing).is_true()
	assert_bool(sounds.players[&"dive_land"].playing).is_false()


func test_each_blow_but_the_dive_has_a_warning_of_his_own() -> void:
	var voice := _him.get_node("Voice") as CreatureVoice
	for attack in _him.data.attacks:
		assert_bool(voice.attack_warnings.has(attack.id)).is_equal(attack.id != Sasabonsam.DIVE)
		if attack.id != Sasabonsam.DIVE:
			# The warning is over when the blow lands.
			assert_float(voice.attack_warnings[attack.id].get_length()).is_less(
				attack.windup + 0.05
			)


func test_a_blow_on_his_hooks_rings() -> void:
	var sounds := _him.get_node("Sounds") as SasabonsamSounds
	_hit("BodyHurtbox", true)
	assert_bool(sounds.players[&"foot_hit"].playing).is_false()
	_hit("FootHurtboxL", false)
	assert_bool(sounds.players[&"foot_hit"].playing).is_true()
