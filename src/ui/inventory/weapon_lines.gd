## The words that describe a weapon in the stall and at the rack.
class_name WeaponLines
extends RefCounted

const HITS: Array[String] = ["UI.ARMS.SLASH", "UI.ARMS.PIERCE", "UI.ARMS.BLUNT"]


## Translated name, or the starting weapon's when `weapon` is null.
static func name_of(weapon: Weapon) -> String:
	if weapon == null:
		return TranslationServer.translate("UI.ARMS.NONE")
	return TranslationServer.translate(weapon.display_name)


## One line of numbers: damage and its kind, balance, reach, pace.
static func numbers(weapon: Weapon) -> String:
	if weapon == null:
		return " "
	var stats := weapon.compute_stats()
	return (
		String(TranslationServer.translate("UI.ARMS.NUMBERS"))
		. format(
			{
				"damage": "%.1f" % stats.damage,
				"hit": TranslationServer.translate(HITS[stats.hit_type]),
				"posture": roundi(stats.posture),
				"reach": roundi(stats.reach * 100.0),
				"speed": roundi(stats.speed * 100.0),
			}
		)
	)
