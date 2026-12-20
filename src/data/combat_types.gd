## Hit types, skin types and the damage formula from
## design/mechanics/meccaniche-di-gioco.md (section 3).
class_name CombatTypes
extends RefCounted

enum HitType { SLASH, PIERCE, BLUNT }
enum SkinType { SOFT, TOUGH, ARMORED }

## K in `damage * K / (K + defense)`. Provisional until the balance sheet.
const DEFENSE_K := 50.0

## Multiplier by [hit type][skin type]: 0.5 weak, 1 neutral, 2 strong.
## Slash cuts soft hide, pierce finds gaps in tough hide, blunt cracks armour.
const TYPE_TABLE := [
	[2.0, 1.0, 0.5],  # SLASH vs SOFT, TOUGH, ARMORED
	[1.0, 2.0, 1.0],  # PIERCE
	[0.5, 1.0, 2.0],  # BLUNT
]


## Hit-type multiplier against a skin.
static func type_multiplier(hit: HitType, skin: SkinType) -> float:
	return TYPE_TABLE[hit][skin]


## Defense reduction: never reaches zero, so nothing becomes immune.
static func defense_scale(defense: float) -> float:
	return DEFENSE_K / (DEFENSE_K + maxf(defense, 0.0))


## Final damage of a hit after hit type and defense.
static func compute_damage(amount: float, hit: HitType, skin: SkinType, defense: float) -> float:
	return amount * type_multiplier(hit, skin) * defense_scale(defense)
