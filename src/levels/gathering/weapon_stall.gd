## The weapon stall of a land: the binder's bench, rack and grindstone, the pieces for
## sale on show and somebody of the place behind it. The interact key opens WeaponShopPanel.
class_name WeaponStall
extends Area3D

const REACH := 2.6
## Pieces around the bench: name, place, turn (degrees), scale and the size one bumps into.
const PIECES: Array[Array] = [
	["binder_workbench", Vector3(0.0, 0.0, 0.0), 0.0, 1.0, Vector3(1.74, 0.9, 0.7)],
	["weapon_floor_stand", Vector3(1.55, 0.0, 0.25), -18.0, 1.15, Vector3(1.0, 0.6, 0.36)],
	["grindstone", Vector3(-1.62, 0.0, -0.10), 24.0, 1.1, Vector3(0.8, 0.9, 0.5)],
	["ammo_chest", Vector3(-1.45, 0.0, 0.86), 30.0, 1.0, Vector3(0.8, 0.4, 0.4)],
]
## Where the keeper stands, looking at whoever comes.
const KEEPER := Vector3(0.35, 0.0, -0.85)
## The three major pieces stand planted beside the bench.
const SHOW: Array[Vector3] = [
	Vector3(1.08, 0.0, -0.55), Vector3(1.55, 0.0, -0.60), Vector3(2.02, 0.0, -0.50)
]

var land: String
var entry: Dictionary
var keeper: Villager


static func create(land_id: String, row: Dictionary, player_layer: int) -> WeaponStall:
	var stall := WeaponStall.new()
	stall.land = land_id
	stall.entry = row
	stall.name = "WeaponStall"
	stall.rotation_degrees.y = float(row["yaw"])
	stall.collision_layer = 0
	stall.collision_mask = player_layer
	var shape := SphereShape3D.new()
	shape.radius = REACH
	var collider := CollisionShape3D.new()
	collider.shape = shape
	collider.position = Vector3(0.0, 0.8, 0.6)
	stall.add_child(collider)
	stall._build()
	return stall


func _build() -> void:
	for piece in PIECES:
		var holder := Node3D.new()
		holder.name = String(piece[0]).to_pascal_case()
		holder.position = piece[1]
		holder.rotation_degrees.y = piece[2]
		var model := WeaponSpot.prop(piece[0])
		model.scale = Vector3.ONE * float(piece[3])
		holder.add_child(model)
		holder.add_child(WeaponSpot.solid(piece[4]))
		add_child(holder)
	var at := 0
	for good: Dictionary in entry["goods"]:
		if not good.get("major", false) or at >= SHOW.size():
			continue
		var weapon := WeaponFindsData.weapon(StringName(good["weapon"]))
		var holder := Node3D.new()
		holder.name = "Show%d" % at
		holder.position = SHOW[at]
		add_child(holder)
		var model := WeaponSpot.near_only(WeaponVisual.build(weapon))
		holder.add_child(model)
		var down := weapon.family.id == &"blade"
		WeaponSpot.stand(model, -90.0 if down else 90.0, 6.0, Vector3(0.0, -0.08, 0.0))
		at += 1
	keeper = Villager.create(StringName(entry["keeper"]))
	keeper.position = KEEPER
	add_child(keeper)
	# Nobody walks through the seller.
	keeper.add_child(WeaponSpot.solid(Vector3(0.6, 1.8, 0.5)))


## Stands every piece on its own ground, for a village is never flat.
func settle(ground: Callable) -> void:
	for child in get_children():
		var piece := child as Node3D
		if piece == null or piece is CollisionShape3D:
			continue
		piece.global_position.y = ground.call(piece.global_position)
