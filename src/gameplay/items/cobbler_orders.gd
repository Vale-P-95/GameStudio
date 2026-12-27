## What the leprechaun is making (I-114, I-115): one piece at a time, ready
## after the next creature is back on its page, never after real time. Saved
## under "cobbler". The pieces are bindings and hafts fitted to Wren's pole.
class_name CobblerOrders
extends RefCounted

signal changed

const SaveRead := preload("res://src/core/save/save_read.gd")
## What he can make in Stillmere.
const OFFERS: Array[String] = [
	"res://src/resources/weapons/parts/binding_leather_wrap.tres",
	"res://src/resources/weapons/parts/binding_glue_rope.tres",
	"res://src/resources/weapons/parts/haft_reed_bundle.tres",
]
const BASE_META := &"cobbler_base_stats"

var found := false
## Part being made, empty when the bench is free.
var order := ""
var ready := false
## Parts already handed over, oldest first.
var fitted: Array[String] = []


## Takes an order. False if he is busy, or the piece is not one of his.
func place(path: String) -> bool:
	if order != "" or not OFFERS.has(path) or fitted.has(path):
		return false
	order = path
	ready = false
	changed.emit()
	return true


## A hunt ended well: what was on the bench is finished.
func on_creature_catalogued(_id: StringName) -> void:
	if order != "" and not ready:
		ready = true
		changed.emit()


## Hands over the finished piece. Returns false if there is none.
func collect() -> bool:
	if order == "" or not ready:
		return false
	fitted.append(order)
	order = ""
	ready = false
	changed.emit()
	return true


## Gives `player` its own copy of the gear with every fitted piece on the
## weapons that accept it (the latest of each slot wins).
func apply_to(player: Player) -> void:
	if player == null:
		return
	if not player.has_meta(BASE_META):
		if fitted.is_empty():
			return
		player.set_meta(BASE_META, player.stats)
	var stats: PlayerStats = (player.get_meta(BASE_META) as PlayerStats).duplicate()
	var weapons := stats.melee_weapons.duplicate()
	for i in weapons.size():
		var weapon: Weapon = weapons[i].duplicate()
		for path in fitted:
			var part := load(path) as WeaponPart
			if not part.fits(weapon.family.id):
				continue
			if part.slot == WeaponPart.Slot.BINDING:
				weapon.binding = part
			elif part.slot == WeaponPart.Slot.HAFT:
				weapon.haft = part
		weapons[i] = weapon
	stats.melee_weapons = weapons
	player.stats = stats
	player.equip(player.weapon_index)
	# His pieces go on the weapons Wren started with; the chosen ones go back over them.
	ArsenalFit.note_own(player)
	ArsenalFit.apply(player, GameSession.arsenal)


func save_state() -> Dictionary:
	return {"found": found, "order": order, "ready": ready, "fitted": fitted.duplicate()}


func load_state(state: Dictionary) -> void:
	found = SaveRead.as_bool(state.get("found"))
	order = SaveRead.as_text(state.get("order"))
	if not OFFERS.has(order):
		order = ""
	ready = SaveRead.as_bool(state.get("ready"))
	fitted.clear()
	for path in SaveRead.as_texts(state.get("fitted")):
		if OFFERS.has(path):
			fitted.append(path)
	changed.emit()
