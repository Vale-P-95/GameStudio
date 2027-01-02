## Does everything Wren can wear and carry really work? Goes through the catalogues of the game,
## puts each thing on the real player with the game's own functions on a bare floor, and writes
## down what does not load, does not show, hangs far from her body, has no name or no movement.
##
## Needs no land. To be run before one is opened, or after it is gone: the player of a land would
## answer to the same groups.
extends "res://tools/godot/playtester/gear_files.gd"

const PLAYER := "res://src/gameplay/player/player.tscn"
const LEVELS := "res://src/levels"
const DEFAULT_OUTFIT := RESOURCES + "equipment/outfits/outfit_default.tres"
const COLLECTIBLE_TEXTS: Array[String] = ["NAME", "TEXT", "HINT"]
const FLOOR := Vector3(400.0, 1.0, 400.0)
const HAND := "DEF-hand.R"
const OFF_HAND := "DEF-hand.L"
## Farthest a drawn thing may be from the bone that carries it (m), measured to its nearest side.
const HAND_GAP := 0.12
const BACK_GAP := 0.45
const HIP_GAP := 0.35
const WORN_GAP := 0.35
## Smallest and largest longest side of what she carries (m).
const WEAPON_SIZE := Vector2(0.12, 3.2)
const WORN_SIZE := Vector2(0.03, 1.4)
const SMALL_SIZE := Vector2(0.02, 0.8)
const FOUND_SIZE := Vector2(0.03, 6.0)
const BODY_SIZE := Vector2(1.3, 2.3)
## A blow whose clip plays moves at least one hand this far from where it was (m).
const SWING := 0.12
## Weight under which a point does not follow a bone.
const LEAST_WEIGHT := 0.01
## Ticks for the model and the pose to settle after a change, and to wait for a state to end.
const SETTLE_TICKS := 4
const LONGEST_TICKS := 420
const PRESS_TICKS := 6
## The hands also move while one pose melts into the next: the blow is watched from after it.
const BLEND_TICKS := 8

## Longest side and gap of all that was drawn, by what it is: to choose the limits above.
var measures := {}

var _tree: SceneTree
var _stage: Node3D
var _player: Player
var _rig: EquipmentRig
var _animator: PlayerAnimator


func _init(tree: SceneTree, book: FindingBook) -> void:
	super(book)
	_tree = tree


## Looks at everything and returns how much of each kind was looked at.
func run() -> Dictionary:
	OS.add_logger(_ear)
	read_files()
	await _set_stage()
	_check_states()
	await _check_clothes()
	await _check_weapons()
	await _check_parts()
	await _check_moves()
	await _check_shots()
	await _check_tools()
	await _check_finds()
	_stage.queue_free()
	await _tree.process_frame
	_hear()
	OS.remove_logger(_ear)
	return totals


# ---- The bare floor and the real player ----


func _set_stage() -> void:
	_now = "Wren"
	_stage = Node3D.new()
	_stage.name = "GearStage"
	var ground := StaticBody3D.new()
	ground.collision_layer = StillmereWorld.LAYER_WORLD
	var box := BoxShape3D.new()
	box.size = FLOOR
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.position.y = -FLOOR.y * 0.5
	ground.add_child(shape)
	_stage.add_child(ground)
	# The old body and its weapons: with the realistic Wren they are not loaded at all.
	ProjectSettings.set_setting(RealWren.SETTING, false)
	_player = (load(PLAYER) as PackedScene).instantiate()
	_player.read_device_input = false
	_stage.add_child(_player)
	_tree.root.add_child(_stage)
	await _ticks(SETTLE_TICKS * 4)
	_rig = _player.find_children("*", "EquipmentRig", true, false)[0]
	_animator = _player.find_children("*", "PlayerAnimator", true, false)[0]
	_hear()


## The clips behind every state of the body, and the idles and gaits of the weapons.
func _check_states() -> void:
	var clips := {}
	var has_clip := _animator.animation_player.has_animation
	for state: StringName in PlayerAnimator.CLIPS:
		clips[PlayerAnimator.clip_for(state, has_clip)] = state
	for clip: StringName in PlayerAnimator.MOVE_POINTS:
		clips[clip] = &"move"
	for clip: StringName in PlayerAnimator.DRAW_POINTS:
		clips[clip] = &"archer_aim"
	for family: StringName in PlayerAnimator.FAMILY_IDLES:
		clips[PlayerAnimator.FAMILY_IDLES[family]] = family
	for clip: StringName in clips:
		_count("animazioni")
		if not has_clip.call(clip) or _animator.animation_player.get_animation(clip).length <= 0.0:
			_say(
				"animazione mancante",
				FindingBook.Severity.SERIOUS,
				clip,
				"Manca l'animazione %s, usata da «%s»." % [clip, clips[clip]]
			)


# ---- Clothes ----


func _check_clothes() -> void:
	for path: String in _catalogues["equipment/outfits"]:
		var look: Outfit = _catalogues["equipment/outfits"][path]
		_now = path
		_rig.apply_outfit(look)
		await _ticks(SETTLE_TICKS)
		_check_body(path, look)
		for worn in look.accessories:
			_check_worn(worn, path)
		_hear()
	var bare: Outfit = load(DEFAULT_OUTFIT)
	for path: String in _catalogues["equipment/accessories"]:
		_now = path
		var look: Outfit = bare.duplicate()
		look.accessories = [_catalogues["equipment/accessories"][path]]
		_rig.apply_outfit(look)
		await _ticks(SETTLE_TICKS)
		_check_worn(look.accessories[0], path)
		_hear()
	_rig.apply_outfit(bare)
	for path: String in _catalogues["equipment/wear"]:
		_now = path
		_rig.apply_wear(_catalogues["equipment/wear"][path])
		await _ticks(1)
		_check_wear(path)
		_hear()
	_rig.apply_wear(null)
	await _ticks(SETTLE_TICKS)


func _check_body(path: String, look: Outfit) -> void:
	var body := _rig.outfit_body() if look.body_scene != null else _rig.body_mesh()
	if body == null or not body.is_visible_in_tree():
		_say(
			"non si vede",
			FindingBook.Severity.CRITICAL,
			path,
			"Con %s Wren non ha corpo." % _called(path)
		)
		return
	_check_paint([body], path)
	var tall := body.get_aabb().get_longest_axis_size()
	_measure("corpo", path, tall, 0.0)
	if tall < BODY_SIZE.x or tall > BODY_SIZE.y:
		_say_size(path, tall)
	if body.skin == null:
		_say(
			"non segue il corpo",
			FindingBook.Severity.SERIOUS,
			path,
			"%s non è legato allo scheletro." % _called(path)
		)
		return
	for i in body.skin.get_bind_count():
		var bone := body.skin.get_bind_name(i)
		if bone == &"" or _rig.skeleton.find_bone(bone) >= 0:
			continue
		var points := _points_on(body.mesh, i)
		if points > 0:
			_say(
				"non segue il corpo",
				FindingBook.Severity.SERIOUS,
				path,
				(
					"%s ha %d punti legati all'osso %s, che Wren non ha."
					% [_called(path), points, bone]
				)
			)


## How many points of `mesh` follow the bone number `bind`: a bone that moves none is no harm.
static func _points_on(mesh: Mesh, bind: int) -> int:
	var out := 0
	for surface in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(surface)
		var bones: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
		var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
		for i in bones.size():
			if bones[i] == bind and weights[i] > LEAST_WEIGHT:
				out += 1
	return out


func _check_worn(worn: Accessory, path: String) -> void:
	var place := _rig.slot(worn.bone)
	if place == null:
		_say(
			"non segue il corpo",
			FindingBook.Severity.SERIOUS,
			path,
			"%s va sull'osso %s, che Wren non ha." % [_called(path), worn.bone]
		)
		return
	var models := place.get_children().filter(
		func(node: Node) -> bool:
			return (
				node.is_in_group(EquipmentRig.ACCESSORY_GROUP) and not node.is_queued_for_deletion()
			)
	)
	var mine := models.filter(
		func(node: Node) -> bool: return String(node.name).begins_with(String(worn.id))
	)
	_check_carried(mine, path, worn.bone, WORN_SIZE, WORN_GAP)


func _check_wear(path: String) -> void:
	var wear: CoatWear = _catalogues["equipment/wear"][path]
	for picture: Texture2D in [wear.albedo, wear.mask, wear.unrolled]:
		if picture == null or picture.get_width() <= 1:
			_say(
				"immagine mancante",
				FindingBook.Severity.MEDIUM,
				path,
				"%s non ha tutte le sue immagini." % _called(path)
			)
	var body := _rig.outfit_body() if _rig.outfit_body() != null else _rig.body_mesh()
	for surface in body.mesh.get_surface_count():
		var paint := body.get_active_material(surface) as ShaderMaterial
		if paint != null and paint.get_shader_parameter(&"wear_tex") != null:
			return
	_say("non si vede", FindingBook.Severity.MEDIUM, path, "%s non lascia segni." % _called(path))


# ---- Weapons ----


func _check_weapons() -> void:
	var spare: Weapon = _player.stats.melee_weapons[0]
	for weapon: Weapon in _all_weapons():
		_now = weapon.resource_path
		_count("armi impugnate")
		if weapon.family != null and Arsenal.is_sling(weapon):
			await _check_sling(weapon, spare)
		else:
			await _check_held(weapon, _now)
			await _swing_once(weapon)
		_hear()


## Puts `weapon` on Wren as the Arsenal does: on her own copy of the stats.
func _arm(melee: Array[Weapon], ranged: Weapon) -> void:
	var stats: PlayerStats = _player.stats.duplicate()
	stats.melee_weapons = melee
	stats.ranged_weapon = ranged
	_player.stats = stats
	_player.stamina.configure(stats)
	_player.equip(0)


## On the back, then in the hand, then in both when the family asks for it.
func _check_held(weapon: Weapon, subject: String) -> void:
	_player.weapon_drawn = false
	_arm([weapon], _player.stats.ranged_weapon)
	await _ticks(SETTLE_TICKS)
	_check_carried(
		_drawn_in(_rig.slot(_rig.back_bone)), subject, _rig.back_bone, WEAPON_SIZE, BACK_GAP
	)
	_player.weapon_drawn = true
	await _ticks(SETTLE_TICKS)
	var left := weapon.family.shot != null and not weapon.family.held_right
	if not left:
		_check_carried(_drawn_in(_rig.hand_mount), subject, HAND, WEAPON_SIZE, HAND_GAP)
	if left or _rig.is_two_handed(weapon):
		var place := _rig.slot(_rig.off_hand_bone)
		_check_carried(_drawn_in(place), subject, OFF_HAND, WEAPON_SIZE, HAND_GAP)


func _drawn_in(place: Node, group := WeaponVisual.GROUP) -> Array:
	if place == null:
		return []
	return place.get_children().filter(
		func(node: Node) -> bool:
			return node.is_in_group(group) and not node.is_queued_for_deletion()
	)


## A sling hangs from the hip, and comes to the hand while she aims.
func _check_sling(sling: Weapon, spare: Weapon) -> void:
	_player.weapon_drawn = false
	_arm([spare], sling)
	await _ticks(SETTLE_TICKS)
	var path := sling.resource_path
	_check_carried(_drawn_in(_rig.slot(_rig.hip_bone)), path, _rig.hip_bone, WEAPON_SIZE, HIP_GAP)
	_player.input.sling_pressed = true
	_player.input.sling_held = true
	await _ticks(PRESS_TICKS)
	if _player.state != Player.State.AIM:
		_say(
			"non si usa",
			FindingBook.Severity.SERIOUS,
			path,
			"Con %s Wren non prende la mira." % _called(path)
		)
	else:
		_check_carried(
			_drawn_in(_rig.hand_mount, EquipmentRig.SLING_HAND_GROUP),
			path,
			HAND,
			WEAPON_SIZE,
			HAND_GAP
		)
	var shots: Array[SlingStone] = []
	var keep := func(stone: SlingStone) -> void: shots.append(stone)
	_player.stone_thrown.connect(keep)
	await _ticks(PRESS_TICKS * 4)
	_player.input.sling_held = false
	await _wait_free()
	_player.stone_thrown.disconnect(keep)
	if shots.is_empty():
		_say(
			"non si usa",
			FindingBook.Severity.SERIOUS,
			path,
			"Con %s non parte il sasso." % _called(path)
		)


## The light attack, asked with the button as a player does.
func _swing_once(weapon: Weapon) -> void:
	await _wait_free()
	_player.stamina.configure(_player.stats)
	_player.input.attack_light_pressed = true
	await _ticks(1)
	var wanted := Player.State.ATTACK
	if weapon.family.shot != null:
		wanted = Player.State.AIM
	if _player.state != wanted:
		_say(
			"non si usa",
			FindingBook.Severity.SERIOUS,
			weapon.resource_path,
			"Con %s il colpo leggero non parte." % _called(weapon.resource_path)
		)
		return
	if wanted == Player.State.ATTACK:
		await _watch_blow(weapon.family.light_moves[0], weapon)
	await _wait_free()


## Follows the hands while the blow that has just begun is played.
func _watch_blow(move: AttackData, weapon: Weapon) -> void:
	var subject := "%s, %s" % [weapon.family.id, move.id]
	var state := PlayerAnimator.attack_state(move.anim, weapon.family.id)
	var clip := _animator.attack_clip(move)
	if clip == null or clip.length <= 0.0 or _animator.current != state:
		_say(
			"animazione mancante",
			FindingBook.Severity.SERIOUS,
			subject,
			"La mossa %s (%s) non ha un'animazione." % [move.id, weapon.family.id]
		)
		return
	await _ticks(BLEND_TICKS)
	var from := [_hand_at(HAND), _hand_at(OFF_HAND)]
	var farthest := 0.0
	for i in LONGEST_TICKS:
		if _player.state != Player.State.ATTACK:
			break
		farthest = maxf(farthest, _hand_at(HAND).distance_to(from[0]))
		farthest = maxf(farthest, _hand_at(OFF_HAND).distance_to(from[1]))
		await _ticks(1)
	_measure("colpo", subject, farthest, 0.0)
	if farthest < SWING:
		_say(
			"colpo fermo",
			FindingBook.Severity.SERIOUS,
			subject,
			"La mossa %s (%s) parte ma le mani restano ferme." % [move.id, weapon.family.id]
		)


## Place of a hand in the skeleton, whatever way she faces.
func _hand_at(bone: String) -> Vector3:
	return _rig.skeleton.get_bone_global_pose(_rig.skeleton.find_bone(bone)).origin


## Every part and graft, on the first weapon that takes it; and the pieces that the cobbler
## really puts on the weapons of the start.
func _check_parts() -> void:
	for path: String in _catalogues["weapons/parts"]:
		var part: WeaponPart = _catalogues["weapons/parts"][path]
		_count("parti montate")
		# The parts of bows and slings have no model of their own: those weapons are one piece.
		if part.visual != null:
			await _check_fitted(part, _weapon_for(part), path)
	for path: String in _catalogues["weapons/grafts"]:
		var graft: Graft = _catalogues["weapons/grafts"][path]
		_count("parti montate")
		if graft.visual == null:
			_say(
				"non si vede",
				FindingBook.Severity.MEDIUM,
				path,
				"%s non ha un modello." % _called(path)
			)
			continue
		var weapon: Weapon = _weapon_for(null).duplicate()
		weapon.grafts = [graft]
		await _check_piece(weapon, "Graft1", path)
	var starting: PlayerStats = load(STARTING_STATS)
	for path in CobblerOrders.OFFERS:
		var part: WeaponPart = load(path)
		for weapon in starting.melee_weapons:
			if part.fits(weapon.family.id):
				_count("parti montate")
				var subject := "%s + %s" % [weapon.resource_path, path.get_file()]
				_now = subject
				await _check_held(_fitted(weapon, part), subject)
				_hear()


## A weapon of a family that takes `part`, preferring one built from its parts.
func _weapon_for(part: WeaponPart) -> Weapon:
	for weapon: Weapon in _all_weapons():
		if weapon.family == null or not WeaponVisual.is_complete(weapon):
			continue
		if part == null and weapon.family.id == &"pole":
			return weapon
		if part != null and part.fits(weapon.family.id):
			return weapon
	return null


static func _fitted(weapon: Weapon, part: WeaponPart) -> Weapon:
	var out: Weapon = weapon.duplicate()
	match part.slot:
		WeaponPart.Slot.HEAD:
			out.head = part
		WeaponPart.Slot.HAFT:
			out.haft = part
		WeaponPart.Slot.BINDING:
			out.binding = part
	return out


func _check_fitted(part: WeaponPart, weapon: Weapon, path: String) -> void:
	if weapon == null:
		return
	var built := _fitted(weapon, part)
	# The one-piece model hides the parts: this check is about them.
	built.hero_scene = null
	await _check_piece(built, String(WeaponPart.Slot.keys()[part.slot]).capitalize(), path)


## The piece called `piece` of the weapon in her hand.
func _check_piece(weapon: Weapon, piece: String, path: String) -> void:
	_now = path
	_player.weapon_drawn = true
	_arm([weapon], _player.stats.ranged_weapon)
	await _ticks(1)
	var held := _drawn_in(_rig.hand_mount) + _drawn_in(_rig.slot(_rig.off_hand_bone))
	var found: Array = []
	for model: Node in held:
		found.append_array(model.find_children(piece, "Node3D", false, false))
	_check_shown(found, path)
	if weapon.haft.visual != null and not held.is_empty():
		_check_carried(held.slice(0, 1), path, "", WEAPON_SIZE, INF)
	_hear()


## Every move of every family, started as the game does after its button.
func _check_moves() -> void:
	for path: String in _catalogues["weapons/families"]:
		var family: WeaponFamily = _catalogues["weapons/families"][path]
		var weapon := _first_of(family)
		if weapon == null:
			_say(
				"senza arma",
				FindingBook.Severity.MINOR,
				path,
				"Nessuna arma usa %s." % _called(path)
			)
			continue
		if family.light_moves.is_empty() or family.heavy_move == null:
			_say(
				"senza colpi",
				FindingBook.Severity.SERIOUS,
				path,
				"%s non ha i colpi." % _called(path)
			)
			continue
		_note_shared_clips(family)
		if family.shot != null or family.ranged:
			continue
		_player.weapon_drawn = true
		_arm([weapon], _player.stats.ranged_weapon)
		await _ticks(SETTLE_TICKS)
		for move in _moves_of(family):
			_now = move.resource_path
			_count("mosse eseguite")
			await _wait_free()
			_player.stamina.configure(_player.stats)
			_player.call(&"_start_attack", weapon.build_attack(move), -1)
			await _watch_blow(move, weapon)
			_hear()
		await _wait_free()


func _first_of(family: WeaponFamily) -> Weapon:
	for weapon: Weapon in _all_weapons():
		if weapon.family == family:
			return weapon
	return null


static func _moves_of(family: WeaponFamily) -> Array[AttackData]:
	var out := family.light_moves.duplicate()
	for move: AttackData in [
		family.heavy_move,
		family.heavy_followup_move,
		family.running_move,
		family.air_move,
		family.dodge_move,
		family.counter_move,
		family.page_strike_move,
	]:
		if move != null and not out.has(move):
			out.append(move)
	return out


## Moves that name an animation nobody made: all of them play the family's first blow.
func _note_shared_clips(family: WeaponFamily) -> void:
	var lost := {}
	for move in _moves_of(family):
		if move.anim != &"attack" and not PlayerAnimator.CLIPS.has(move.anim):
			lost[move.anim] = true
	if not lost.is_empty():
		_say(
			"animazione sostituita",
			FindingBook.Severity.MINOR,
			family.id,
			(
				"I colpi di «%s» chiedono animazioni che non ci sono (%s) e usano tutti la stessa%s."
				% [
					family.display_name,
					", ".join(lost.keys()),
					(
						""
						if _given.has(family.resource_path)
						else "; oggi nessuna di queste armi si ottiene"
					),
				]
			)
		)


# ---- Shots and tools ----


## Shoots each kind of ammunition from a weapon that takes it.
func _check_shots() -> void:
	var sling: Weapon = load(STARTING_STATS).ranged_weapon
	for path: String in _catalogues["ammo"]:
		var ammo: SlingAmmoData = _catalogues["ammo"][path]
		_now = path
		var bow := _bow_for(ammo)
		var melee: Array[Weapon] = [bow if bow != null else _weapon_for(null)]
		var stats: PlayerStats = _player.stats.duplicate()
		var kinds: Array[SlingAmmoData] = [ammo]
		stats.sling_ammo = kinds
		_player.stats = stats
		_player.pouch = SlingPouch.new(kinds)
		_arm(melee, sling)
		if bow != null:
			_player.shooter.quiver = SlingPouch.new(kinds)
		await _wait_free()
		var shots: Array[SlingStone] = []
		var keep := func(stone: SlingStone) -> void: shots.append(stone)
		_player.stone_thrown.connect(keep)
		_player.input.sling_pressed = true
		for i in LONGEST_TICKS:
			await _ticks(1)
			if not shots.is_empty() or _player.state != Player.State.AIM:
				break
		_player.stone_thrown.disconnect(keep)
		_count("tiri")
		if shots.is_empty() or shots[0].ammo != ammo:
			_say(
				"non si usa",
				FindingBook.Severity.SERIOUS,
				path,
				"%s non viene tirata." % _called(path)
			)
		else:
			_check_carried([shots[0]], path, "", SMALL_SIZE, INF)
		await _wait_free()
		_hear()


func _bow_for(ammo: SlingAmmoData) -> Weapon:
	for family: WeaponFamily in _catalogues["weapons/families"].values():
		if family.shot != null and family.ammo.has(ammo):
			return _first_of(family)
	return null


## Uses each quick tool from the belt, to the end of its gesture.
func _check_tools() -> void:
	for path: String in _catalogues["tools"]:
		var tool: QuickToolData = _catalogues["tools"][path]
		_now = path
		_player.belt.equip([tool] as Array[QuickToolData])
		_player.belt.refill()
		await _wait_free()
		var used: Array[QuickToolData] = []
		var keep := func(_slot: int, what: QuickToolData) -> void: used.append(what)
		_player.tool_used.connect(keep)
		_player.input.tool_pressed = 0
		await _ticks(SETTLE_TICKS)
		var held := _drawn_in(_rig.slot(_rig.off_hand_bone), EquipmentRig.QUICK_TOOL_GROUP)
		if _player.state == Player.State.TOOL:
			_check_carried(held, path, OFF_HAND, SMALL_SIZE, HAND_GAP)
		await _wait_free()
		_player.tool_used.disconnect(keep)
		_count("strumenti usati")
		if used.is_empty():
			_say(
				"non si usa",
				FindingBook.Severity.SERIOUS,
				path,
				"%s non si può usare." % _called(path)
			)
		_hear()


# ---- What lies in the lands ----


## The models of what is picked up, found or opened, built as the lands do.
func _check_finds() -> void:
	var items := ItemCatalog.new()
	var points := {}
	for path in _files_under(LEVELS, ["json"]):
		if path.ends_with("_gathering.json"):
			for row: Dictionary in _json(path).get("points", []):
				points[StringName(row["item"])] = path
	for id: StringName in points:
		var known: Resource = items.get_material(id)
		_check_item(known if known != null else items.get_consumable(id), points[id], id)
		await _check_lying(GatherPoint.create(id, 1, 0), "raccolta: " + id)
	for land: String in WeaponFindsData.table()["lands"]:
		var entry := WeaponFindsData.land(land)
		for row: Dictionary in entry["finds"]:
			await _check_lying(WeaponSpot.create(row, false, 0), row["id"])
		for row: Dictionary in entry["chests"]:
			await _check_lying(WeaponSpot.create(row, true, 0), row["id"])
	var collection := Collection.new()
	for land: String in Collection.LANDS:
		for row: Dictionary in collection.rows(land):
			await _check_lying(CollectibleSpot.create(row, 0), row["id"])
			for text in COLLECTIBLE_TEXTS:
				_check_collectible_text(row["id"], text)


func _check_collectible_text(id: String, what: String) -> void:
	var key := Collection.key(StringName(id), what)
	_count("nomi")
	for language in _languages_without(key):
		_say(
			"nome non tradotto",
			FindingBook.Severity.MEDIUM,
			"%s, %s" % [key, language],
			"Il ritrovamento %s non ha testo (%s) in «%s»." % [id, key, language]
		)


func _check_lying(spot: Node3D, subject: String) -> void:
	_now = subject
	_count("ritrovamenti")
	_stage.add_child(spot)
	await _tree.process_frame
	_check_carried([spot], subject, "", FOUND_SIZE, INF)
	spot.queue_free()
	_hear()


# ---- Is it drawn, and where ----


## `models` are drawn, painted, of a likely size and near `bone` ("" when nothing holds them).
func _check_carried(
	models: Array, subject: String, bone: String, size: Vector2, gap: float
) -> void:
	if not _check_shown(models, subject):
		return
	var anchor := (models[0] as Node3D).global_transform.orthonormalized()
	if bone != "":
		var carrier := _carrier_of(models[0])
		if carrier == null or carrier.bone_name != bone:
			_say(
				"fuori posto",
				FindingBook.Severity.SERIOUS,
				"%s, %s" % [subject, bone],
				"%s non è attaccato a %s." % [_called(subject), bone]
			)
			return
		anchor = carrier.global_transform
	var box := _box_of(models, anchor)
	var longest := box.get_longest_axis_size()
	var away := Vector3.ZERO.clamp(box.position, box.end).length()
	_measure(bone if bone != "" else "posato", subject, longest, away)
	if not box.is_finite() or longest < size.x or longest > size.y:
		_say_size(subject, longest)
	elif away > gap:
		_say(
			"fuori posto",
			FindingBook.Severity.SERIOUS,
			"%s, %s" % [subject, bone],
			"%s sta a %.2f m da %s, invece che addosso." % [_called(subject), away, bone]
		)


## The follower of a bone that holds `node`, or null. Its place counts also the arm that the
## game bends after the clip, which the pose of the bone does not tell.
static func _carrier_of(node: Node) -> BoneAttachment3D:
	var step := node.get_parent()
	while step != null and not step is BoneAttachment3D:
		step = step.get_parent()
	return step as BoneAttachment3D


func _check_shown(models: Array, subject: String) -> bool:
	var meshes := _meshes_of(models)
	if meshes.is_empty():
		_say(
			"non si vede",
			FindingBook.Severity.SERIOUS,
			subject,
			"%s è in uso ma non si vede nulla." % _called(subject)
		)
		return false
	_check_paint(meshes, subject)
	return true


static func _meshes_of(models: Array) -> Array:
	var out: Array = []
	for model: Node in models:
		var nodes := model.find_children("*", "MeshInstance3D", true, false)
		if model is MeshInstance3D:
			nodes.append(model)
		for node: MeshInstance3D in nodes:
			if node.mesh != null and node.mesh.get_surface_count() > 0:
				if node.is_visible_in_tree():
					out.append(node)
	return out


## Every surface has points, a material, and the pictures that the material asks for.
func _check_paint(meshes: Array, subject: String) -> void:
	for mesh: MeshInstance3D in meshes:
		for surface in mesh.mesh.get_surface_count():
			_count("superfici")
			var solid := mesh.mesh as ArrayMesh
			var where := "%s, %s %d" % [subject, mesh.name, surface]
			if solid != null and solid.surface_get_array_len(surface) == 0:
				_say(
					"superficie vuota",
					FindingBook.Severity.MEDIUM,
					where,
					"%s ha una parte senza punti (%s)." % [_called(subject), mesh.name]
				)
			if not _is_painted(mesh.get_active_material(surface)):
				_say(
					"materiale mancante",
					FindingBook.Severity.SERIOUS,
					where,
					"%s ha una parte senza colore o immagine (%s)." % [_called(subject), mesh.name]
				)


## A plain colour is a choice; the untouched white of a new material, or a shader without any of
## its pictures, is not.
static func _is_painted(material: Material) -> bool:
	var plain := material as BaseMaterial3D
	if plain != null:
		var untouched := plain.albedo_color.is_equal_approx(Color.WHITE)
		if plain.albedo_texture != null:
			return plain.albedo_texture.get_width() > 1
		return not untouched or plain.vertex_color_use_as_albedo or plain.emission_enabled
	var shaded := material as ShaderMaterial
	if shaded == null or shaded.shader == null:
		return false
	var asked := 0
	for uniform: Dictionary in shaded.shader.get_shader_uniform_list():
		if uniform["type"] != TYPE_OBJECT:
			continue
		asked += 1
		if shaded.get_shader_parameter(uniform["name"]) != null:
			return true
	return asked == 0


## Box around `models` seen from `anchor`.
static func _box_of(models: Array, anchor: Transform3D) -> AABB:
	var out := AABB()
	var first := true
	var inverse := anchor.affine_inverse()
	for mesh: MeshInstance3D in _meshes_of(models):
		var box := inverse * mesh.global_transform * mesh.get_aabb()
		out = box if first else out.merge(box)
		first = false
	return out


# ---- Small tools ----


func _say_size(subject: String, longest: float) -> void:
	_say(
		"misura assurda",
		FindingBook.Severity.SERIOUS,
		subject,
		"%s misura %.2f m." % [_called(subject), longest]
	)


func _ticks(count: int) -> void:
	for i in count:
		await _tree.physics_frame


## Until Wren is on her feet and free to act again.
func _wait_free() -> void:
	for i in LONGEST_TICKS:
		if _player.state == Player.State.MOVE and _player.is_on_floor():
			return
		await _ticks(1)
	_say(
		"stato bloccato",
		FindingBook.Severity.CRITICAL,
		_now,
		"Wren resta bloccata dopo %s." % _called(_now)
	)


func _measure(kind: String, subject: String, longest: float, away: float) -> void:
	measures.get_or_add(kind, []).append([snappedf(longest, 0.01), snappedf(away, 0.01), subject])
