## Puts the weapons chosen in the Arsenal in Wren's hands, on her own copy of the
## stats: the shared .tres never changes.
class_name ArsenalFit
extends RefCounted

## Meta of the player: the weapons she started with, for the empty slots.
const OWN_META := &"own_weapons"


## Notes `player`'s present weapons as the ones of the empty slots.
static func note_own(player: Player) -> void:
	(
		player
		. set_meta(
			OWN_META,
			{
				"melee": player.stats.melee_weapons.duplicate(),
				"ranged": player.stats.ranged_weapon,
			}
		)
	)


## The weapons to carry, {"melee": Array[Weapon], "ranged": Weapon}: the chosen ones, and
## the starting ones in the empty slots.
static func loadout(player: Player, arsenal: Arsenal) -> Dictionary:
	var own: Dictionary = player.get_meta(OWN_META)
	var melee: Array[Weapon] = []
	melee.assign(own["melee"])
	for slot in Arsenal.MELEE_SLOTS:
		var weapon := _owned(arsenal, arsenal.melee[slot])
		if weapon == null:
			continue
		if slot < melee.size():
			melee[slot] = weapon
		else:
			melee.append(weapon)
	var ranged := _owned(arsenal, arsenal.ranged)
	return {"melee": melee, "ranged": ranged if ranged != null else own["ranged"]}


## Equips what `arsenal` says. Does nothing when the weapons are already those.
static func apply(player: Player, arsenal: Arsenal) -> void:
	if player == null or player.stats == null:
		return
	if not player.has_meta(OWN_META):
		note_own(player)
	var chosen := loadout(player, arsenal)
	var melee: Array[Weapon] = chosen["melee"]
	var ranged: Weapon = chosen["ranged"]
	if melee == player.stats.melee_weapons and ranged == player.stats.ranged_weapon:
		return
	var stats: PlayerStats = player.stats.duplicate()
	stats.melee_weapons = melee
	stats.ranged_weapon = ranged
	player.stats = stats
	player.equip(player.weapon_index)


## The weapon of `id` if it is really owned (a broken save falls back to the starting one).
static func _owned(arsenal: Arsenal, id: StringName) -> Weapon:
	return WeaponFindsData.weapon(id) if id != &"" and arsenal.has(id) else null
