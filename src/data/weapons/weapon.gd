## A weapon: a family plus Head, Haft, Binding and up to three grafts.
##
## Static data. Built and taken apart by WeaponBench; the same .tres can be
## shared because nothing here changes during play.
class_name Weapon
extends Resource

const MAX_GRAFTS := 3

@export var display_name: String
@export var family: WeaponFamily
@export var head: WeaponPart
@export var haft: WeaponPart
@export var binding: WeaponPart
@export var grafts: Array[Graft] = []
## Whole-weapon model made from the Higgsfield concept (grip at the origin, head
## on +Y; WeaponVisual turns it to point along -Z). When set it is shown instead
## of the parts; stats still come from the parts.
@export_file("*.glb", "*.tscn") var hero_scene_path := ""
## Model shown while the weapon is in use in the hand, already placed for the
## grip, when it differs from the one carried (a sling hangs loose from the
## fist but is coiled on the hip). Null shows the carried model.
@export_file("*.glb", "*.tscn") var hand_scene_path := ""
## Model of the second of two twin tools, when the halves differ (the dividers parted at the
## hinge). Null shows `hero_scene` in both hands.
@export_file("*.glb", "*.tscn") var off_hand_scene_path := ""
## Stock parts of the hero model. The hero model shows only while the weapon
## still has exactly these parts and no grafts; once a part changes at the
## bench it is built from its parts again. Leave all three empty to always
## show the hero model.
@export var hero_head: WeaponPart
@export var hero_haft: WeaponPart
@export var hero_binding: WeaponPart
## Turns the hero model around its own length, so that the cutting edge leads
## the swing.
@export_range(-180.0, 180.0, 1.0) var hero_roll_degrees: float = 0.0
## Where the swing trail starts and ends along the weapon, in metres from the
## grip. Zero uses the family's span.
@export var trail_span := Vector2.ZERO
@export_group("Carried on the back")
## Moves the stowed weapon from the rig's seat (head on -Z, +Y away from the back).
@export var stow_offset := Transform3D.IDENTITY
## Extra turn about its own length on the back, so that a hook or a blade lies flat on the coat.
@export_range(-180.0, 180.0, 1.0) var stow_roll_degrees := 0.0
## Strap that holds the stowed weapon (axis +Y, wearer on -Z). Null: none.
@export_file("*.glb", "*.tscn") var stow_holder_path := ""
## Where the strap goes along the weapon, in metres from the grip, and how many times wider
## than its model the haft is there.
@export var stow_holder_fit := Vector2(0.0, 1.0)

## The models, read from disk only when something shows them (see LazyScene).
var hero_scene: PackedScene:
	get:
		return LazyScene.fetch(hero_scene_path)
	set(value):
		hero_scene_path = LazyScene.path_of(value)
var hand_scene: PackedScene:
	get:
		return LazyScene.fetch(hand_scene_path)
	set(value):
		hand_scene_path = LazyScene.path_of(value)
var off_hand_scene: PackedScene:
	get:
		return LazyScene.fetch(off_hand_scene_path)
	set(value):
		off_hand_scene_path = LazyScene.path_of(value)
var stow_holder: PackedScene:
	get:
		return LazyScene.fetch(stow_holder_path)
	set(value):
		stow_holder_path = LazyScene.path_of(value)


## Start and end of the swing trail along the weapon, in metres from the grip.
func get_trail_span() -> Vector2:
	if trail_span != Vector2.ZERO or family == null:
		return trail_span
	return family.trail_span


## True when the whole-weapon model stands in for the parts.
func shows_hero() -> bool:
	if hero_scene_path.is_empty():
		return false
	if hero_head == null and hero_haft == null and hero_binding == null:
		return true
	for graft in grafts:
		if graft != null:
			return false
	return head == hero_head and haft == hero_haft and binding == hero_binding


## Lists what is wrong with the assembly. Empty means valid.
func validate() -> Array[String]:
	var errors: Array[String] = []
	if family == null:
		errors.append("missing family")
		return errors
	var parts := {WeaponPart.Slot.HEAD: head, WeaponPart.Slot.HAFT: haft}
	parts[WeaponPart.Slot.BINDING] = binding
	for slot: int in parts:
		var part: WeaponPart = parts[slot]
		var slot_name: String = WeaponPart.Slot.keys()[slot]
		if part == null:
			errors.append("missing %s" % slot_name)
		elif part.slot != slot:
			errors.append("%s is not a %s" % [part.id, slot_name])
		elif not part.fits(family.id):
			errors.append("%s does not fit %s" % [part.id, family.id])
	if grafts.size() > MAX_GRAFTS:
		errors.append("too many grafts")
	return errors


## Combines parts and grafts. Graft percentages are summed per stat first.
func compute_stats() -> WeaponStats:
	var pct := {"damage": 0.0, "posture": 0.0, "speed": 0.0, "stamina": 0.0, "guard": 0.0}
	for graft in grafts:
		pct.damage += graft.damage_pct
		pct.posture += graft.posture_pct
		pct.speed += graft.speed_pct
		pct.stamina += graft.stamina_pct
		pct.guard += graft.guard_pct
	var stats := WeaponStats.new()
	stats.damage = head.damage * (1.0 + pct.damage / 100.0)
	stats.hit_type = head.hit_type
	stats.reach = haft.reach
	stats.speed = haft.speed * (1.0 + pct.speed / 100.0)
	stats.stamina_cost = family.base_stamina_cost * haft.weight * (1.0 + pct.stamina / 100.0)
	stats.posture = binding.posture * (1.0 + pct.posture / 100.0)
	stats.guard = clampf(binding.guard * (1.0 + pct.guard / 100.0), 0.0, 1.0)
	return stats


## Turns a moveset entry (multipliers) into an absolute attack.
func build_attack(move: AttackData, stats: WeaponStats = null) -> AttackData:
	if stats == null:
		stats = compute_stats()
	var attack: AttackData = move.duplicate()
	attack.damage = stats.damage * move.damage
	attack.poise_damage = stats.posture * move.poise_damage
	attack.reach = move.reach * stats.reach
	attack.hit_type = stats.hit_type
	attack.stamina_cost = stats.stamina_cost * move.stamina_cost
	var speed := maxf(stats.speed * move.tempo, 0.1)
	attack.windup = move.windup / speed
	attack.active = move.active / speed
	attack.recovery = move.recovery / speed
	return attack


## Every part and graft in this weapon, for returning to an inventory.
func components() -> Array[Resource]:
	var out: Array[Resource] = [head, haft, binding]
	out.append_array(grafts)
	return out
