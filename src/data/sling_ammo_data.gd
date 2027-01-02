## One kind of ammunition for the sling or the bow (armi-oggetti-valuta.md,
## sections 4 and 7).
##
## The damage of a ranged weapon is the damage of its head, and the head is the
## ammunition: `head` replaces the one of the weapon.
class_name SlingAmmoData
extends Resource

@export var id: StringName
## Translation key of the name, shown when the ammunition is chosen.
@export var name_key: String
## Weapon part that gives the damage and the hit type.
@export var head: WeaponPart
@export var icon: Texture2D

@export_group("Supply")
## Kit item spent by each shot. Empty: never runs out.
@export var consumable_id: StringName
## Shots per rest while the pouch is not bound to the Stores (test ranges).
@export var shots_per_rest: int = 0
## It stays where it strikes the world and can be taken back.
@export var recoverable := false
## Multiplier on the damage to the creature's posture.
@export var poise_scale: float = 1.0

## Special mechanic this shot adds to every blow (AttackData.effect).
@export var effect: StringName

@export_group("Mark")
## Seconds a hit creature stays marked; 0 leaves no mark.
@export var mark_time: float = 0.0
## A marked creature drops smears on the ground that Wren can follow.
@export var leaves_trail := false
## A marked creature shows a sign over its body and on the maps.
@export var shows_on_map := false

@export_group("Look")
@export var colour := Color(0.55, 0.53, 0.5)
## Radius of the ball in flight, metres.
@export var ball_radius: float = 0.08
## Model that flies nose first (-Z) instead of the ball, its origin at the back.
@export_file("*.glb", "*.tscn") var scene_path := ""
## Length of `scene` from its origin to its point, metres.
@export var scene_length: float = 0.74

## The models, read from disk only when something shows them (see LazyScene).
var scene: PackedScene:
	get:
		return LazyScene.fetch(scene_path)
	set(value):
		scene_path = LazyScene.path_of(value)


## True when shots are counted.
func is_limited() -> bool:
	return consumable_id != &""


## True when a hit leaves a mark.
func marks() -> bool:
	return mark_time > 0.0


## A copy of `attack` with the damage and hit type of `ammo` instead of the
## head mounted on `weapon`, stronger with the aim `charge` (0-1).
## Null ammo throws a plain stone.
static func load_shot(
	attack: AttackData, weapon: Weapon, profile: ShotProfile, ammo: SlingAmmoData, charge := 0.0
) -> AttackData:
	var shot := attack.duplicate() as AttackData
	shot.damage *= lerpf(1.0, profile.charged_damage, charge)
	if ammo != null and ammo.head != null:
		shot.damage *= ammo.head.damage / maxf(weapon.head.damage, 0.01)
		shot.poise_damage *= ammo.poise_scale
		shot.hit_type = ammo.head.hit_type
		if ammo.effect != &"":
			shot.effect = ammo.effect
	return shot
