extends GdUnitTestSuite
## What the realistic Wren does not show must not be read from disk: it would sit in video
## memory unseen (docs/tecniche, models read only when shown).

const PLAYER := "res://src/gameplay/player/player.tscn"
## Folders and files with the textures of the old body, its weapons and the quick tools.
const UNSEEN: Array[String] = [
	"res://assets/art/3d/characters/wren/char_wren_v01",
	"res://assets/art/3d/characters/wren/outfits/",
	"res://assets/art/3d/weapons/",
	"res://assets/art/3d/props/quick_tools/",
]


func after_test() -> void:
	OldWren.restore()


func test_nothing_linked_to_the_player_pulls_in_unseen_models() -> void:
	var seen: Dictionary[String, String] = {PLAYER: ""}
	var waiting: Array[String] = [PLAYER]
	while not waiting.is_empty():
		var from: String = waiting.pop_back()
		for entry in ResourceLoader.get_dependencies(from):
			var path := entry.get_slice("::", 2) if entry.contains("::") else entry
			if path.begins_with("uid://"):
				path = ResourceUID.get_id_path(ResourceUID.text_to_id(path))
			if not seen.has(path):
				seen[path] = from
				waiting.append(path)
	assert_int(seen.size()).is_greater(40)
	for path in seen:
		for unseen in UNSEEN:
			(
				assert_bool(path.begins_with(unseen))
				. override_failure_message("%s is linked by %s" % [path, seen[path]])
				. is_false()
			)


func test_the_realistic_wren_has_no_old_body_and_no_old_weapons() -> void:
	OldWren.use()
	ProjectSettings.set_setting(RealWren.SETTING, true)
	var player: Player = auto_free((load(PLAYER) as PackedScene).instantiate())
	add_child(player)
	assert_object(player.real_wren).is_not_null()
	assert_int(player.find_children("*", "Skeleton3D", true, false).size()).is_equal(1)
	assert_object(player.get_node_or_null("PlayerAnimator")).is_null()
	player.weapon_drawn = true
	var models := get_tree().get_nodes_in_group(WeaponVisual.GROUP)
	assert_array(models.filter(player.is_ancestor_of)).is_empty()


func test_the_old_wren_still_gets_her_body_and_her_animator() -> void:
	OldWren.use()
	var player: Player = auto_free((load(PLAYER) as PackedScene).instantiate())
	add_child(player)
	assert_object(player.real_wren).is_null()
	assert_str(String(player.body.name)).is_equal("Body3D")
	var rig := player.get_node("EquipmentRig") as EquipmentRig
	assert_object(rig.skeleton).is_not_null()
	assert_object(rig.outfit_body()).is_not_null()
	assert_object((player.get_node("PlayerAnimator") as PlayerAnimator).tree).is_not_null()


func test_a_blow_is_heard_when_the_blade_passes() -> void:
	OldWren.use()
	ProjectSettings.set_setting(RealWren.SETTING, true)
	var player: Player = auto_free((load(PLAYER) as PackedScene).instantiate())
	add_child(player)
	var blow := AttackData.new()
	blow.windup = 0.2
	blow.active = 0.2
	blow.recovery = 0.4
	var sounds := player.get_node("PlayerSounds") as PlayerSounds
	assert_float(sounds.strike_time(blow)).is_equal_approx(0.31, 0.001)
