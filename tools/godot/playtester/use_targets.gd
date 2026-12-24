## Everything of an open land, outdoors, that answers the interact key or that Wren climbs or walks
## into: one line for each, with the sphere she has to touch. Read from the nodes of the game, so
## that a new gathering point or a new conversation is covered with no change here.
extends RefCounted

const MACHINE := "macchine"
const GATHER := "punti di raccolta"
const COLLECTIBLE := "collezionabili e scritti"
const WEAPON := "armi e casse"
const STALL := "banchi delle armi"
const REST := "punti di sosta"
const STATION := "persone e cose con cui parlare"
const LADDER := "scale a pioli"
const TRIGGER := "inneschi di scena"
const HOOK := "ganci per la corda"
const PROP := "oggetti sciolti"
const ALL: Array[String] = [
	MACHINE, GATHER, COLLECTIBLE, WEAPON, STALL, REST, STATION, LADDER, TRIGGER, HOOK, PROP
]


class Target:
	var kind := ""
	var node: Node
	var title := ""
	## The sphere that Wren has to touch (world space, m).
	var middle := Vector3.ZERO
	var reach := 1.0
	## What is seen there, or null: it must stand on something.
	var look: Node3D
	## False for a thing that the story offers only at certain moments.
	var open := true
	## The words of its prompt that have to be translated.
	var words: Array[String] = []


static func collect(world: StillmereWorld) -> Array[Target]:
	var out: Array[Target] = []
	var tree := world.get_tree()
	for node in tree.get_nodes_in_group(Machine.GROUP):
		out.append(of_machine(node as Machine))
	_add_finds(world.field, out)
	for node in tree.get_nodes_in_group(&"rest_point"):
		if not node.get_parent() is Machine:
			var rest := _of_area(REST, node as Area3D, "sosta %s" % node.get_meta("poi_id"))
			rest.words = ["UI.HUD.REST_PROMPT"]
			out.append(rest)
	for node in world.find_children("*", "Area3D", true, false):
		if node is Station and not node.get_parent() is Machine:
			out.append(_of_station(node as Station))
	for node in tree.get_nodes_in_group(PropHandler.GROUP):
		var prop := Target.new()
		prop.kind = PROP
		prop.node = node
		prop.title = world.field.props.display_name(node as RigidBody3D)
		prop.middle = (node as Node3D).global_position
		prop.reach = PropHandler.REACH
		prop.look = node as Node3D
		out.append(prop)
	return out


static func of_machine(machine: Machine) -> Target:
	var target := Target.new()
	target.kind = MACHINE
	target.node = machine
	target.title = "macchina %s" % machine.kind
	target.middle = machine.global_transform * Machine.to_godot(machine._config["control"])
	target.reach = float(machine._config["radius"])
	target.look = machine
	for word: String in ["prompt", "found", "nothing"]:
		if machine._config.get(word, "") != "":
			target.words.append(machine._config[word])
	return target


## The scenes that start by walking in, one line for each place, from the layout: the areas may
## have been taken away already.
static func triggers(world: StillmereWorld) -> Array[Target]:
	var out: Array[Target] = []
	for poi: Dictionary in world.layout.pois():
		var scenes: Array = poi["dialogue"]
		if scenes.is_empty():
			continue
		var target := Target.new()
		target.kind = TRIGGER
		target.title = "scena %s" % ", ".join(scenes)
		target.middle = Vector3(poi["x"], float(poi["y"]) + 1.0, poi["z"])
		target.reach = maxf(float(poi["r"]) * 0.8, StillmereWorld.TRIGGER_MIN_RADIUS)
		target.words.assign(scenes)
		out.append(target)
	return out


static func _add_finds(field: FieldInteraction, out: Array[Target]) -> void:
	if field == null:
		return
	if field.gathering != null:
		for point in field.gathering.points:
			var item := Gathering.item_name(point, field.catalog)
			var target := _of_area(GATHER, point, "%s (%s)" % [item, point.name])
			target.words = [item, "UI.HUD.GATHER_PROMPT"]
			out.append(target)
	if field.collectibles != null:
		for spot in field.collectibles.spots:
			var key := Collection.key(spot.id, "NAME")
			var target := _of_area(COLLECTIBLE, spot, String(spot.id))
			target.words = [key, Collection.key(spot.id, "TEXT"), spot.prompt_key()]
			out.append(target)
	if field.weapon_finds == null:
		return
	for spot in field.weapon_finds.spots:
		var target := _of_area(WEAPON, spot, String(spot.id))
		target.words = [WeaponFinds.prompt_key(spot)]
		var weapon := WeaponFindsData.weapon(spot.weapon_id)
		if weapon != null:
			target.words.append(weapon.display_name)
		out.append(target)
	if field.weapon_finds.stall != null:
		var stall := _of_area(STALL, field.weapon_finds.stall, "banco delle armi")
		stall.words = ["UI.HUD.OPEN_STALL"]
		# Its pieces stand each on its own ground: the keeper tells for all.
		stall.look = null
		out.append(stall)


static func _of_station(station: Station) -> Target:
	var host := station.get_parent()
	var title := String(host.name)
	if host is NpcTalk:
		title = "dialogo con %s" % ", ".join((host as NpcTalk).people.keys())
	elif host is WildMan:
		title = "uomo selvatico"
	var target := _of_area(STATION, station, title)
	target.look = host as Node3D if host is CommonTable or host is CobblerBench else null
	target.open = station.can_process() and station.is_visible_in_tree()
	return target


## The sphere of an area is where its collider is, not where its node is.
static func _of_area(kind: String, area: Area3D, title: String) -> Target:
	var target := Target.new()
	target.kind = kind
	target.node = area
	target.title = title
	target.look = area
	target.middle = area.global_position
	for child in area.get_children():
		var collider := child as CollisionShape3D
		if collider != null and collider.shape is SphereShape3D:
			target.middle = collider.global_position
			target.reach = (collider.shape as SphereShape3D).radius
	return target
