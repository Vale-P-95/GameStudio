## One weapon part: Head, Haft or Binding.
##
## Each slot reads only its own fields:
## Head - damage and hit type. Haft - reach, speed, weight.
## Binding - posture damage and guard.
class_name WeaponPart
extends Resource

enum Slot { HEAD, HAFT, BINDING }

@export var id: StringName
@export var display_name: String
@export_multiline var description: String
@export var slot := Slot.HEAD
## Families this part fits. Empty means every family.
@export var families: Array[StringName] = []
## Quality grade 1-4 (design section 6).
@export_range(1, 4) var grade: int = 1

## Model of the part (a GLB). A Haft's origin is the grip and it carries the
## HeadSocket and BindingSocket markers; Heads and Bindings grow along -Z
## from their origin. Null shows nothing for this part (see WeaponVisual).
@export_file("*.glb", "*.tscn") var visual_path := ""

@export_group("Head")
@export var damage: float = 10.0
@export var hit_type := CombatTypes.HitType.BLUNT

@export_group("Haft")
## Reach multiplier on the moveset's reach.
@export var reach: float = 1.0
## Speed multiplier: 1.2 is 20% faster swings.
@export var speed: float = 1.0
## Weight multiplier on stamina per swing.
@export var weight: float = 1.0

@export_group("Binding")
@export var posture: float = 10.0
## Fraction of damage a block stops, 0..1.
@export_range(0.0, 1.0) var guard: float = 0.7

## The models, read from disk only when something shows them (see LazyScene).
var visual: PackedScene:
	get:
		return LazyScene.fetch(visual_path)
	set(value):
		visual_path = LazyScene.path_of(value)


## True if the part can go on a weapon of `family_id`.
func fits(family_id: StringName) -> bool:
	return families.is_empty() or families.has(family_id)
