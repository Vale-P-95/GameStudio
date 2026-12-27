## What a counter of a land trades: buying materials, selling them in lots at a quarter of their
## price and making kit items in batches (design/mechanics/luoghi-con-funzione.md).
## Pure rules over the Stores; ServicePanel shows them.
class_name ServiceOffers
extends RefCounted

enum Kind { BUY, SELL, MAKE }

const PRICES_PATH := "res://src/levels/services/prices.json"


## One line of a counter: `cost` and `price` are taken, `count` of `item` and `coins` are given.
class Offer:
	extends RefCounted
	var kind := Kind.BUY
	var item: StringName
	var count := 1
	var cost: Dictionary[StringName, int] = {}
	var price := 0
	var coins := 0


static var _prices: Dictionary = {}


static func data() -> Dictionary:
	if _prices.is_empty():
		_prices = JSON.parse_string(FileAccess.get_file_as_string(PRICES_PATH))
	return _prices


## Coins one unit of `item` costs, 0 if nobody sells it.
static func price_of(item: StringName) -> int:
	return int(data()["prices"].get(String(item), 0))


## The offers of a counter row of a land's services file. What Wren can sell is what she owns.
static func of_counter(row: Dictionary, stores: Stores) -> Array[Offer]:
	var offers: Array[Offer] = []
	for id: String in row.get("buy", []):
		var offer := Offer.new()
		offer.item = StringName(id)
		offer.price = price_of(offer.item)
		offers.append(offer)
	for recipe: Dictionary in row.get("make", []):
		var offer := Offer.new()
		offer.kind = Kind.MAKE
		offer.item = StringName(recipe["item"])
		offer.count = int(recipe["count"])
		for id: String in recipe["cost"]:
			offer.cost[StringName(id)] = int(recipe["cost"][id])
		offers.append(offer)
	if row.get("sell", false):
		var lot := int(data()["sell_pieces"])
		for id: StringName in stores.materials:
			if price_of(id) == 0 or stores.materials[id] <= 0:
				continue
			var offer := Offer.new()
			offer.kind = Kind.SELL
			offer.item = id
			offer.count = lot
			offer.cost[id] = lot
			offer.coins = price_of(id)
			offers.append(offer)
	return offers


static func can_take(offer: Offer, stores: Stores) -> bool:
	return stores.can_pay(offer.cost, offer.price)


## Makes the exchange, whole or not at all.
static func take(offer: Offer, stores: Stores, catalog: ItemCatalog) -> bool:
	if not stores.pay(offer.cost, offer.price):
		return false
	if offer.coins > 0:
		stores.add_coins(offer.coins)
		return true
	var consumable := catalog.get_consumable(offer.item)
	if consumable != null:
		stores.add_consumable(consumable, offer.count)
	else:
		stores.add_material(offer.item, offer.count)
	return true
