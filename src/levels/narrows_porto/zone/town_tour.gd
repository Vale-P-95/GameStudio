## Wren goes round the little town of the Levante by herself: the tour of zone_tour.gd, with its
## options, in the scene of the town.
##
##   godot --path . res://src/levels/narrows_porto/zone/town_tour.tscn -- [film=DIR] part=bridge
##     [tide=oggi] [light=narrows_noon] [views=FILE] [bench=FILE] [grey=1] [folk=1]
## part, one or more with a comma between: bridge (salt pans, bridge, quay, square), market (under
## the ribs), ford, ford_low and ford_high (the same with the low and the high water), climb (market
## to the high gate), ridge (high gate to the mill), cart (the way of a cart into the square),
## crafts (forge, smokehouse, coopers), smoke (the alley behind the smokehouse), herbs (from the
## ribs up to the herbalist and the wash house).
## tide: one of HarbourTide.levels. folk: grey figures and a cart, to see the size of things, or a
## file of them.
extends "res://src/levels/narrows_porto/zone/zone_tour.gd"

const TOWN_LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_town.tscn")
const ScaleFolk := preload("res://src/levels/narrows_porto/zone/scale_folk.gd")
const FOLK := "res://src/levels/narrows_porto/data/cittadina_sagome.json"
const TOWN_PARTS: Dictionary[String, String] = {
	"bridge": "Arrivo dal ponte: saline, molo, piazza",
	"market": "Mercato: sotto le costole",
	"ford": "Guado e scala del torrente",
	"ford_low": "Guado e scala del torrente",
	"ford_high": "Guado e scala del torrente",
	"climb": "Salita: piazza, scala lunga, scala alta, porta",
	"ridge": "Cresta: porta alta, brughiera, mulino",
	"crafts": "Giro delle botteghe",
	"smoke": "Vicolo del fumo",
	"herbs": "Erborista e lavatoio",
	"cart": "Giro del carretto",
}

const TIDES: Dictionary[String, String] = {"ford_low": "bassa media", "ford_high": "alta media"}


func _make_level() -> NarrowsZone:
	var level: NarrowsTown = TOWN_LEVEL.instantiate()
	level.water = _options.get("tide", level.water)
	if _options.has("folk"):
		var folk := ScaleFolk.new()
		folk.plan = FOLK if _options["folk"] == "1" else _options["folk"]
		level.add_child(folk)
	return level


## The ground is under her before she is put down.
func _go_round(title: String) -> bool:
	var first: Array = _level.data["percorsi"][TOWN_PARTS[title]]["punti"][0]
	var level: NarrowsTown = _level
	level.set_tide(TIDES.get(title, level.water))
	level.town.bring(level.town.wanted_at(NarrowsPorto.point_of(first)))
	for i in 2:
		await get_tree().physics_frame
	return await super(title)


func _way_of(title: String) -> Array:
	var way: Array = []
	for corner: Array in _level.data["percorsi"][TOWN_PARTS[title]]["punti"]:
		way.append(Vector2(corner[0], corner[2]))
	return way
