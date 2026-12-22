## The sling's ammunition and the kind chosen now. One key steps through the
## kinds that still have shots, with no menu (D-060).
##
## Pure state, like QuickToolBelt: bound to the Stores (D-057) the shots are
## the kit units of each kind's consumable and a rest restocks them; unbound
## (test range, unit tests) each kind has its own shots per rest.
class_name SlingPouch
extends RefCounted

## The chosen kind or a count changed.
signal changed
## Another kind was chosen, by the key or because the last shot was spent.
signal selected(ammo: SlingAmmoData)

var kinds: Array[SlingAmmoData] = []
var _index := 0
var _shots: Dictionary[StringName, int] = {}
var _stores: Stores
var _catalog: ItemCatalog


func _init(ammo_kinds: Array[SlingAmmoData] = []) -> void:
	kinds = ammo_kinds.duplicate()
	refill()


## From now on the counted shots come out of `stores`.
func bind_stores(stores: Stores, catalog: ItemCatalog) -> void:
	_stores = stores
	_catalog = catalog
	stores.changed.connect(_on_stores_changed)
	_on_stores_changed()


## The kind loaded now, or null when the pouch has none.
func current() -> SlingAmmoData:
	return kinds[_index] if _index < kinds.size() else null


## Shots left of `ammo`; -1 when it never runs out.
func count(ammo: SlingAmmoData) -> int:
	if ammo == null:
		return 0
	if not ammo.is_limited():
		return -1
	if _stores != null:
		return _stores.kit.get(ammo.consumable_id, 0)
	return _shots.get(ammo.id, 0)


## Most shots of `ammo` Wren can carry; 0 when it never runs out.
func max_count(ammo: SlingAmmoData) -> int:
	if ammo == null or not ammo.is_limited():
		return 0
	var item := _catalog.get_consumable(ammo.consumable_id) if _catalog != null else null
	return _stores.kit_limit(item) if item != null else ammo.shots_per_rest


## Chooses the next kind with shots left. Returns false if there is no other.
func cycle() -> bool:
	for step in range(1, kinds.size()):
		var next := (_index + step) % kinds.size()
		if count(kinds[next]) != 0:
			_select(next)
			return true
	return false


## Takes one shot and returns its kind, or null when nothing can be thrown.
## After the last shot of a kind the sling goes back to one that has some.
func take() -> SlingAmmoData:
	var ammo := current()
	if ammo == null or count(ammo) == 0:
		return null
	if not ammo.is_limited():
		return ammo
	if _stores != null:
		_stores.use_consumable(ammo.consumable_id)
	else:
		_shots[ammo.id] -= 1
		changed.emit()
	_leave_empty_kind()
	return ammo


## Takes back one spent shot. False when it never runs out or there is no room.
func give_back(ammo: SlingAmmoData) -> bool:
	if ammo == null or _stores != null or not ammo.is_limited():
		return false
	if count(ammo) >= max_count(ammo):
		return false
	_shots[ammo.id] = count(ammo) + 1
	changed.emit()
	return true


## A rest: the shots Wren carries on her own are full again. The Stores
## restock theirs through the quick-tool belt.
func refill() -> void:
	for ammo in kinds:
		_shots[ammo.id] = ammo.shots_per_rest
	changed.emit()


func _select(index: int) -> void:
	_index = index
	selected.emit(current())
	changed.emit()


func _leave_empty_kind() -> void:
	if count(current()) != 0:
		return
	for i in kinds.size():
		if count(kinds[i]) != 0:
			_select(i)
			return


func _on_stores_changed() -> void:
	_leave_empty_kind()
	changed.emit()
