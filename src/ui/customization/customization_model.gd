## What the customization screen shows and builds, without any UI.
##
## Loads every WeaponPart, Graft and Outfit from their folders, lists the
## families the parts name, filters parts by family and slot, and assembles
## the chosen weapon. Families without a moveset resource yet get a bare
## WeaponFamily so their weapons can still be previewed.
class_name CustomizationModel
extends RefCounted

const PARTS_DIR := "res://src/resources/weapons/parts/"
const GRAFTS_DIR := "res://src/resources/weapons/grafts/"
const FAMILIES_DIR := "res://src/resources/weapons/families/"
const OUTFITS_DIR := "res://src/resources/equipment/outfits/"
const WEAR_DIR := "res://src/resources/equipment/wear/"
const NO_GRAFT := -1
## Bestiary catalogs that name the lines grafts ask for.
const CATALOGS := [
	"res://src/resources/bestiary/slice_catalog.tres",
	"res://src/resources/bestiary/cedar_deep_catalog.tres",
]

var parts: Array[WeaponPart] = []
var grafts: Array[Graft] = []
var outfits: Array[Outfit] = []
## Family id -> WeaponFamily (a real moveset when one exists).
var families: Dictionary[StringName, WeaponFamily] = {}

var family_id: StringName
var head: WeaponPart
var haft: WeaponPart
var binding: WeaponPart
## Up to Weapon.MAX_GRAFTS chosen grafts (null for an empty socket).
var chosen_grafts: Array[Graft] = [null, null, null]
var outfit: Outfit
## Land wear choices and the one shown; null is a clean coat.
var wears: Array[CoatWear] = []
var wear: CoatWear
## Lines Wren has written and outcomes reached, as "creature.line" or
## "creature.outcome". Gated grafts not in here show locked and cannot be chosen.
var known: Array[StringName] = []
var catalogs: Array[BestiaryCatalog] = []


## Loads everything from the default folders. Folders can be swapped in tests.
func load_all(
	parts_dir := PARTS_DIR,
	grafts_dir := GRAFTS_DIR,
	families_dir := FAMILIES_DIR,
	outfits_dir := OUTFITS_DIR
) -> void:
	parts.assign(_load_dir(parts_dir))
	grafts.assign(_load_dir(grafts_dir))
	outfits.assign(_load_dir(outfits_dir))
	wears.assign(_load_dir(WEAR_DIR))
	wear = null
	catalogs.clear()
	for path: String in CATALOGS:
		if ResourceLoader.exists(path):
			catalogs.append(load(path))
	for family: WeaponFamily in _load_dir(families_dir):
		families[family.id] = family
	for part in parts:
		for id in part.families:
			if not families.has(id):
				var bare := WeaponFamily.new()
				bare.id = id
				bare.display_name = String(id).capitalize()
				families[id] = bare
	outfit = outfits[0] if not outfits.is_empty() else null
	for candidate in outfits:
		if candidate.id == &"default":
			outfit = candidate
	var first: StringName = family_ids()[0] if not families.is_empty() else &""
	for id in family_ids():
		if is_playable(id):
			first = id
			break
	select_family(first)


## Family ids in a stable order (alphabetical).
func family_ids() -> Array[StringName]:
	var ids: Array[StringName] = []
	ids.assign(families.keys())
	ids.sort_custom(func(a: StringName, b: StringName) -> bool: return String(a) < String(b))
	return ids


## True when the family has a real moveset and can be used in play.
func is_playable(id: StringName) -> bool:
	return families.has(id) and not families[id].light_moves.is_empty()


## Parts of `slot` that fit the current family, sorted by display name.
func parts_for(slot: WeaponPart.Slot) -> Array[WeaponPart]:
	var found: Array[WeaponPart] = []
	for part in parts:
		if part.slot == slot and part.fits(family_id):
			found.append(part)
	found.sort_custom(
		func(a: WeaponPart, b: WeaponPart) -> bool: return a.display_name < b.display_name
	)
	return found


## Switches family and picks the first fitting head, haft and binding.
func select_family(id: StringName) -> void:
	family_id = id
	head = _first(WeaponPart.Slot.HEAD)
	haft = _first(WeaponPart.Slot.HAFT)
	binding = _first(WeaponPart.Slot.BINDING)


## Sets the part of its own slot. Ignored if it does not fit the family.
func select_part(part: WeaponPart) -> void:
	if part == null or not part.fits(family_id):
		return
	match part.slot:
		WeaponPart.Slot.HEAD:
			head = part
		WeaponPart.Slot.HAFT:
			haft = part
		WeaponPart.Slot.BINDING:
			binding = part


## Puts `graft` in socket `index` (0-2); null empties it. A locked graft is
## refused and the socket keeps what it had.
func select_graft(index: int, graft: Graft) -> void:
	if graft != null and is_locked(graft):
		return
	if index >= 0 and index < chosen_grafts.size():
		chosen_grafts[index] = graft


## True when the graft asks for a line or outcome Wren does not have yet.
func is_locked(graft: Graft) -> bool:
	if graft.needs_line != &"" and not known.has(graft.needs_line):
		return true
	return graft.needs_outcome != &"" and not known.has(graft.needs_outcome)


## What a locked graft is waiting for, for its greyed entry: the category of
## the missing line ("Appearance line on the Hodag page") or the outcome.
## Empty when the graft is free.
func lock_reason(graft: Graft) -> String:
	if not is_locked(graft):
		return ""
	if graft.needs_line != &"" and not known.has(graft.needs_line):
		var parts := String(graft.needs_line).split(".")
		var creature := StringName(parts[0])
		var page_name := String(creature).capitalize()
		var category := "a"
		for catalog in catalogs:
			var page := catalog.page(creature)
			if page == null:
				continue
			page_name = page.display_name
			var line := page.line(StringName(parts[1]) if parts.size() > 1 else &"")
			if line != null:
				category = String(PageLineData.Category.keys()[line.category])
				category = category.replace("_", "/").capitalize()
			break
		return "%s line on the %s page" % [category, page_name]
	var bits := String(graft.needs_outcome).split(".")
	var outcome := bits[1] if bits.size() > 1 else String(graft.needs_outcome)
	return "%s: %s" % [bits[0].capitalize(), outcome.replace("_", " ")]


## The weapon as chosen right now.
func build() -> Weapon:
	var weapon := Weapon.new()
	weapon.display_name = (
		"%s %s" % [head.display_name if head else "", families[family_id].display_name]
	)
	weapon.family = families.get(family_id)
	weapon.head = head
	weapon.haft = haft
	weapon.binding = binding
	for graft in chosen_grafts:
		if graft != null:
			weapon.grafts.append(graft)
	return weapon


## One line per stat, for the stats panel. Empty if the weapon is incomplete.
func stats_lines(weapon: Weapon) -> PackedStringArray:
	var lines := PackedStringArray()
	if not weapon.validate().is_empty():
		return lines
	var stats := weapon.compute_stats()
	var hit: String = CombatTypes.HitType.keys()[stats.hit_type]
	lines.append("Damage %.1f (%s)" % [stats.damage, hit.to_lower()])
	lines.append("Reach x%.2f   Speed x%.2f" % [stats.reach, stats.speed])
	lines.append("Stamina %.1f per swing" % stats.stamina_cost)
	lines.append("Posture %.1f   Guard %d%%" % [stats.posture, roundi(stats.guard * 100.0)])
	return lines


func _first(slot: WeaponPart.Slot) -> WeaponPart:
	var options := parts_for(slot)
	return options[0] if not options.is_empty() else null


static func _load_dir(dir: String) -> Array[Resource]:
	var found: Array[Resource] = []
	var files := Array(ResourceLoader.list_directory(dir))
	files.sort()
	for file: String in files:
		if file.ends_with(".tres"):
			found.append(load(dir + file))
	return found
