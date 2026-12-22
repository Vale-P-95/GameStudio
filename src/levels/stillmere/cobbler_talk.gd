## What the cobbler's lines can ask and do: the order on the bench and the
## pieces still on offer.
class_name CobblerTalk
extends RefCounted

var _player: Player


func _init(player: Player) -> void:
	_player = player


## True when the ordered piece is waiting to be collected.
func has_ready() -> bool:
	return GameSession.cobbler.order != "" and GameSession.cobbler.ready


## True while an order is still being made.
func is_working() -> bool:
	return GameSession.cobbler.order != "" and not GameSession.cobbler.ready


## Translated name of the finished piece.
func ready_name() -> String:
	var part := load(GameSession.cobbler.order) as WeaponPart
	return TranslationServer.translate(part.display_name)


## Hands the finished piece over and fits it on the pole.
func take() -> void:
	GameSession.cobbler.collect()
	GameSession.cobbler.apply_to(_player)


## True if offer `index` has not been fitted yet.
func offers(index: int) -> bool:
	return not GameSession.cobbler.fitted.has(CobblerOrders.OFFERS[index])


## Orders offer `index`.
func place(index: int) -> void:
	GameSession.cobbler.place(CobblerOrders.OFFERS[index])
