extends GdUnitTestSuite
## The mapinguari of Cedar Deep: his clips follow the numbers of his attacks, the leap lands where
## it was aimed, and the navel is bare only while he howls (design/mechanics/incontri-comuni.md 6).

const SCENE := "res://src/gameplay/creatures/mapinguari/mapinguari.tscn"
const CLIPS: Array[StringName] = [
	&"Idle", &"Walk", &"Run", &"TiredIdle", &"TiredWalk", &"Attack", &"Hit", &"Stagger", &"Yield"
]
const STEP := 1.0 / 60.0


## A Wren of straw: something with a place, an area to strike and a memory of the blows.
class Straw:
	extends CharacterBody3D
	var blows: Array[DamageInfo] = []

	func _init() -> void:
		add_to_group(&"player")
		var box := Hurtbox.new()
		box.name = "Hurtbox"
		box.receiver = self
		add_child(box)

	func filter_hit(info: DamageInfo) -> bool:
		blows.append(info)
		return false


func _spawn() -> Mapinguari:
	var creature: Mapinguari = auto_free((load(SCENE) as PackedScene).instantiate())
	add_child(creature)
	creature.bt_player.set_active(false)
	creature.set_physics_process(false)
	return creature


func _straw(creature: Mapinguari, at: Vector3) -> Straw:
	var straw: Straw = auto_free(Straw.new())
	add_child(straw)
	straw.global_position = at
	creature.bt_player.blackboard.set_var(&"target", straw)
	return straw


func _attack(creature: Mapinguari, id: StringName) -> AttackData:
	var attack := creature.data.get_attack(id)
	assert_bool(creature.start_attack(attack)).is_true()
	return attack


## Runs the attack alone for `seconds`, moving the body by its own velocity.
func _run(creature: Mapinguari, seconds: float) -> void:
	for i in roundi(seconds / STEP):
		if creature.is_attacking():
			creature._step_attack(STEP)
		creature.global_position += Vector3(creature.velocity.x, 0.0, creature.velocity.z) * STEP


func test_every_attack_has_a_clip_as_long_as_its_data() -> void:
	var creature := _spawn()
	await get_tree().process_frame
	var player: AnimationPlayer = creature.find_children("*", "AnimationPlayer", true, false)[0]
	for clip in CLIPS:
		assert_bool(player.has_animation(clip)).override_failure_message(clip).is_true()
	for attack in creature.data.attacks:
		var length := player.get_animation(attack.id).length
		assert_float(length).is_equal_approx(attack.total_time(), 0.02)
	assert_float(player.get_animation(&"Stagger").length).is_equal_approx(creature.navel_stun, 0.02)


func test_the_leap_lands_short_of_the_spot_he_aimed_at() -> void:
	var creature := _spawn()
	var straw := _straw(creature, Vector3(0.0, 0.0, -7.0))
	var attack := _attack(creature, Mapinguari.LEAP)
	_run(creature, attack.windup * attack.aim_cutoff + 0.1)
	# Wren walks away after he has chosen: he does not follow her.
	straw.global_position = Vector3(6.0, 0.0, -7.0)
	var landings: Array[Vector3] = []
	creature.landed.connect(func(point: Vector3) -> void: landings.append(point))
	_run(creature, attack.total_time())
	assert_int(landings.size()).is_equal(1)
	assert_float(landings[0].distance_to(Vector3(0.0, 0.0, -7.0))).is_less(0.6)


func test_the_leap_never_goes_past_its_reach() -> void:
	var landing := Mapinguari.landing_for(Vector3.ZERO, Vector3(0.0, 2.0, -40.0), 1.7, 9.0)
	assert_vector(landing).is_equal_approx(Vector3(0.0, 0.0, -7.3), Vector3.ONE * 0.001)


func test_the_howl_reaches_six_metres_and_no_further() -> void:
	var creature := _spawn()
	var near := _straw(creature, Vector3(0.0, 0.0, -5.5))
	var far := _straw(creature, Vector3(6.5, 0.0, 0.0))
	var attack := _attack(creature, Mapinguari.HOWL)
	_run(creature, attack.windup - 0.1)
	assert_int(near.blows.size()).is_equal(0)
	_run(creature, attack.active)
	assert_int(near.blows.size()).is_equal(1)
	assert_int(far.blows.size()).is_equal(0)


func test_the_navel_is_bare_only_while_he_howls() -> void:
	var creature := _spawn()
	assert_bool(creature.navel_open()).is_false()
	var attack := _attack(creature, Mapinguari.HOWL)
	assert_bool(creature.navel_open()).is_false()
	_run(creature, attack.windup + 0.3)
	assert_bool(creature.navel_open()).is_true()
	_run(creature, attack.active + 0.5)
	assert_bool(creature.navel_open()).is_false()


func test_a_heavy_blow_to_the_navel_folds_him_and_takes_a_quarter() -> void:
	var creature := _spawn()
	var navel: MapinguariNavel = creature.get_node("Navel")
	var attack := _attack(creature, Mapinguari.HOWL)
	_run(creature, attack.windup + 0.3)
	var light := DamageInfo.new()
	light.amount = 1.0
	navel.apply_damage(light)
	assert_bool(creature.resolve.is_stunned()).is_false()
	var before := creature.resolve.resolve
	var heavy := DamageInfo.new()
	heavy.heavy = true
	navel.apply_damage(heavy)
	assert_float(before - creature.resolve.resolve).is_greater_equal(45.0)
	assert_bool(creature.resolve.is_stunned()).is_true()
	assert_bool(creature.is_attacking()).is_false()


func test_a_broken_mouth_bites_no_more() -> void:
	var creature := _spawn()
	var blow := DamageInfo.new()
	blow.amount = 200.0
	creature.mouth.damage_part(blow)
	assert_bool(creature.mouth.is_broken()).is_true()
	var next := AttackSelector.choose(creature.data.attacks, 2.0, 1, creature.cooldowns)
	assert_bool(next == null or next.id != Mapinguari.BITE).is_true()


func test_the_bough_is_torn_up_swung_and_left_behind() -> void:
	var creature := _spawn()
	_straw(creature, Vector3(0.0, 0.0, -4.0))
	var attack := _attack(creature, Mapinguari.SWING)
	_run(creature, attack.windup)
	assert_object(creature._club).is_not_null()
	_run(creature, attack.active + Mapinguari.LET_GO_AFTER + 0.1)
	assert_object(creature._club).is_null()
	var bodies := get_children().filter(func(node: Node) -> bool: return node is RigidBody3D)
	assert_int(bodies.size()).is_equal(1)
	(bodies[0] as Node).free()
