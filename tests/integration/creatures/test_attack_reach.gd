extends GdUnitTestSuite
## A creature starts an attack from 90% of its reach: from there the blow must
## land on Wren standing still. Catches hit boxes shorter than the reach, or
## hidden inside a long body (piano del combattimento, prove degli scontri).

const PLAYER := "res://src/gameplay/player/player.tscn"
## Creature, attack file, and how close Wren can stand to it (its body).
const CASES := [
	["hodag", "hodag_charge", 0.0],
	["tarantasio", "t_tail_slap", 8.6],
	["tarantasio", "t_tail_sweep", 8.6],
	["tarantasio", "t_beach_charge", 8.6],
]

var _runner: GdUnitSceneRunner


func _floor() -> Node3D:
	var root: Node3D = auto_free(Node3D.new())
	var body := StaticBody3D.new()
	body.collision_layer = 1
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(200, 1, 200)
	shape.shape = box
	shape.position.y = -0.5
	body.add_child(shape)
	root.add_child(body)
	return root


@warning_ignore("unused_parameter")
# gdlint: disable=unused-argument
func test_the_blow_lands_from_where_it_starts(
	id: String, attack_name: String, closest: float, test_parameters := CASES
) -> void:
	var world := _floor()
	var player: Player = (load(PLAYER) as PackedScene).instantiate()
	world.add_child(player)
	player.position = Vector3(60, 0.05, 60)
	add_child(world)
	player.read_device_input = false
	(player.get_node("CombatFeedback") as CombatFeedback).enable_hitstop = false
	await PhysicsTicks.run(self, 3)
	var path := "res://src/gameplay/creatures/%s/%s.tscn" % [id, id]
	var creature: Creature = (load(path) as PackedScene).instantiate()
	world.add_child(creature)
	creature.bt_player.active = false
	creature.visual.rotation.y = PI
	await PhysicsTicks.run(self, 30)
	var attack: AttackData = load("res://src/resources/attacks/%s.tres" % attack_name)
	var distance := maxf(attack.reach * 0.9, closest)
	player.global_position = creature.global_position + Vector3(0, 0.05, distance)
	await PhysicsTicks.run(self, 20)
	var before := player.health.current
	assert_bool(creature.start_attack(attack)).is_true()
	await PhysicsTicks.run(self, ceili(attack.total_time() * 60.0) + 30)
	(
		assert_float(player.health.current)
		. override_failure_message("%s: no hit from %.1f m" % [attack_name, distance])
		. is_less(before)
	)
