## A practice sack that hangs from a beam and gives under a blow: the rope swings from the beam and
## the bag turns on its neck, two links of one chain, worked out from their weights and lengths.
## A blow counts for how hard it is, where it lands and from which side; walking into the bag moves
## it aside. It is no solid body, or she would find a ledge on it to climb.
class_name HangingSack
extends Node3D

const HURTBOX_LAYER := 1 << 4
const PLAYER_LAYER := 1 << 1
const GRAVITY := 9.81
const RUSTLE := "res://audio/sfx/sfx_prop_cloth_%02d.wav"

@export_group("Model")
## The corner whose model has the two meshes; each comes with its far twin and its shadow.
@export var corner: NodePath
@export var rope_mesh := &""
@export var bag_mesh := &""
@export_group("Shape")
## From the beam, where this node stands, to the neck of the bag (m).
@export var rope_length := 0.845
## From the neck to the bottom of the bag, and its thickness (m).
@export var bag_length := 1.105
@export var bag_radius := 0.27
## From the neck to the middle of its weight (m), and how far the weight spreads around it.
@export var weight_below := 0.55
@export var weight_spread := 0.345
@export_group("Blow")
## Speed (m/s) that each m/s of the knockback of a light blow gives to the point it lands on.
@export var give := 0.75
## The harder the blow the less each m/s counts: no blow gives more than this (m/s).
@export var hardest := 3.6
## How high above the feet of the one who strikes a blow lands (m).
@export var strike_height := 1.15
## Turn on itself (rad/s) for a blow that lands a hand's breadth beside the middle.
@export var spin_give := 1.6
@export_group("Rest")
## Share of the swing lost each second to the air and the beam, and of the bend at the neck.
@export var drag := 0.42
@export var neck_drag := 2.2
## The twist of the rope: how fast it winds back (rad/s) and how soon it dies out (1/s).
@export var twist_speed := 1.9
@export var twist_drag := 0.5
## Past this tilt (rad) the rope pulls the beam and the swing is spent.
@export var most_tilt := 0.62
## Another one near enough to be bumped.
@export var neighbour: HangingSack

## Tilt of the rope and of the bag, along x and z (rad), and how fast they change.
var rope_tilt := Vector2.ZERO
var bag_tilt := Vector2.ZERO
var rope_rate := Vector2.ZERO
var bag_rate := Vector2.ZERO
var twist := 0.0
var twist_rate := 0.0

var _ropes: Array[Node3D] = []
var _bags: Array[Node3D] = []
var _hurtbox := SackHurtbox.new()
var _walkers: Array[CharacterBody3D] = []


## What the blows reach. A sack has no health and is no creature: it only moves.
class SackHurtbox:
	extends Hurtbox

	func receive_hit(info: DamageInfo) -> bool:
		info.target = receiver
		info.position = contact_point(info.direction)
		hit_received.emit(info)
		Events.hit_landed.emit(info)
		Feedback.emit(Feedback.Tier.MEDIUM, info.position, Feedback.DUST, info.hitstop)
		return true


func _ready() -> void:
	_hurtbox.collision_layer = HURTBOX_LAYER
	_hurtbox.collision_mask = 0
	_hurtbox.receiver = self
	_hurtbox.add_child(_shape("sacco", bag_radius, bag_length, weight_below - bag_length * 0.5))
	_hurtbox.hit_received.connect(_on_hit)
	add_child(_hurtbox)
	var near := Area3D.new()
	near.collision_layer = 0
	near.collision_mask = PLAYER_LAYER
	near.monitorable = false
	near.add_child(_shape("vicino", 1.7, 2.6, -rope_length - bag_length * 0.5))
	near.body_entered.connect(_on_walker_near)
	near.body_exited.connect(_on_walker_gone)
	add_child(near)
	_pose()


## Takes the meshes of the model in hand; `model` is the corner that shows them.
func hang(model: Node) -> void:
	for prefix: String in ["", FinishedCorner.FAR, FinishedCorner.SHADOW + "_"]:
		_ropes.append(model.find_child(prefix + rope_mesh, true, false) as Node3D)
		_bags.append(model.find_child(prefix + bag_mesh, true, false) as Node3D)
	_pose()


## A push of `speed` (m/s, flat) on the bag, `below` metres under its neck.
func push(speed: Vector2, below: float) -> void:
	var way := _answer(below)
	rope_rate += speed * way.x
	bag_rate += speed * way.y
	set_physics_process(true)


## Whether nothing moves and nobody leans on it.
func is_at_rest() -> bool:
	return not is_physics_processing()


## The point of the bag `below` metres under its neck.
func point_of_bag(below: float) -> Vector3:
	return global_position + _down(rope_tilt) * rope_length + _down(bag_tilt) * below


func _physics_process(delta: float) -> void:
	_swing(delta)
	for walker in _walkers:
		_lean(walker, delta)
	if neighbour != null:
		_bump(neighbour, delta)
	_pose()
	var speed := rope_rate.length() + bag_rate.length() + absf(twist_rate)
	var off := rope_tilt.length() + bag_tilt.length() + absf(twist)
	if _walkers.is_empty() and speed < 0.004 and off < 0.004:
		set_physics_process(false)


## One step of the two links: each hangs from the one above and drags it along.
func _swing(delta: float) -> void:
	var a := rope_length * rope_length
	var b := rope_length * weight_below
	var c := weight_below * weight_below + weight_spread * weight_spread
	var det := a * c - b * b
	var pull_rope := -GRAVITY * rope_length * _sine(rope_tilt)
	var pull_bag := -GRAVITY * weight_below * _sine(bag_tilt)
	rope_rate += (pull_rope * c - pull_bag * b) / det * delta
	bag_rate += (pull_bag * a - pull_rope * b) / det * delta
	# The bend at the neck dies first, then the swing.
	var bend := (bag_rate - rope_rate) * (1.0 - exp(-neck_drag * delta))
	bag_rate -= bend * a / (a + c)
	rope_rate += bend * c / (a + c)
	var kept := exp(-drag * delta)
	rope_rate *= kept
	bag_rate *= kept
	rope_tilt += rope_rate * delta
	bag_tilt += bag_rate * delta
	for over in [rope_tilt.length() - most_tilt, bag_tilt.length() - most_tilt]:
		if over > 0.0:
			var spent := exp(-over * 60.0 * delta)
			rope_rate *= spent
			bag_rate *= spent
	twist_rate += -twist * twist_speed * twist_speed * delta
	twist_rate *= exp(-twist_drag * delta)
	twist += twist_rate * delta


## How the two links answer to a push that gives the point it lands on, `below` metres under the
## neck, one metre a second: the rate of the rope in x, of the bag in y.
func _answer(below: float) -> Vector2:
	var a := rope_length * rope_length
	var b := rope_length * weight_below
	var c := weight_below * weight_below + weight_spread * weight_spread
	var rope := rope_length * c - below * b
	var bag := below * a - rope_length * b
	return Vector2(rope, bag) / (rope_length * rope + below * bag)


## Walking into it moves it aside; it never pushes back.
func _lean(walker: CharacterBody3D, delta: float) -> void:
	var feet := walker.global_position
	var radius := 0.35
	var tall := 1.8
	for child in walker.get_children():
		var holder := child as CollisionShape3D
		if holder != null and holder.shape is CapsuleShape3D:
			radius = holder.shape.radius
			tall = holder.shape.height
			break
	var speed := Vector2(walker.velocity.x, walker.velocity.z)
	_keep_off(
		feet + Vector3.UP * radius, feet + Vector3.UP * (tall - radius), radius, speed, delta, 1.0
	)


func _bump(other: HangingSack, delta: float) -> void:
	var speed := other.rope_rate * other.rope_length + other.bag_rate * other.weight_below
	_keep_off(
		other.point_of_bag(other.bag_radius),
		other.point_of_bag(other.bag_length - other.bag_radius),
		other.bag_radius,
		speed,
		delta,
		0.5
	)


## Pushes the bag out of a round thing that stands between `from` and `to`; `share` is how much of
## the push is up to this bag.
func _keep_off(
	from: Vector3, to: Vector3, radius: float, speed: Vector2, delta: float, share: float
) -> void:
	var top := point_of_bag(bag_radius)
	var bottom := point_of_bag(bag_length - bag_radius)
	var touch := Geometry3D.get_closest_points_between_segments(top, bottom, from, to)
	var apart := touch[0] - touch[1]
	var deep := bag_radius + radius - apart.length()
	if deep <= 0.0:
		return
	var way := Vector2(apart.x, apart.z)
	way = way.normalized() if way.length() > 0.01 else Vector2(0.0, 1.0)
	var below := bag_radius + top.distance_to(touch[0])
	var now := (rope_rate * rope_length + bag_rate * below).dot(way)
	var wanted := speed.dot(way) + deep * 0.2 / delta
	if wanted > now:
		push(way * (wanted - now) * share, below)


func _on_hit(info: DamageInfo) -> void:
	var way := Vector2(info.direction.x, info.direction.z)
	if way.is_zero_approx():
		return
	var striker := info.attacker as Node3D
	var height := _hurtbox.global_position.y
	if striker != null:
		height = striker.global_position.y + strike_height
	var below := clampf(point_of_bag(0.0).y - height, 0.15, bag_length - 0.1)
	push(way * hardest * (1.0 - exp(-info.knockback * give / hardest)), below)
	if striker != null:
		var facing := -striker.global_basis.z
		var beside := clampf(Vector2(facing.x, facing.z).cross(way), -0.5, 0.5)
		twist_rate += (beside * 2.0 + 0.25) * spin_give
	Sfx.play_at(self, info.position, RUSTLE, 5.0)


func _on_walker_near(body: Node3D) -> void:
	var walker := body as CharacterBody3D
	if walker == null or _walkers.has(walker):
		return
	_walkers.append(walker)
	set_physics_process(true)


func _on_walker_gone(body: Node3D) -> void:
	_walkers.erase(body as CharacterBody3D)


func _pose() -> void:
	var rope := Transform3D(_leaning(rope_tilt), global_position)
	var bag := Transform3D(_leaning(bag_tilt) * Basis(Vector3.UP, twist), point_of_bag(0.0))
	_hurtbox.global_transform = bag.translated_local(Vector3.DOWN * weight_below)
	for mesh in _ropes:
		mesh.global_transform = rope
	for mesh in _bags:
		mesh.global_transform = bag


func _shape(title: String, radius: float, height: float, at: float) -> CollisionShape3D:
	var round_shape := CylinderShape3D.new()
	round_shape.radius = radius
	round_shape.height = height
	var holder := CollisionShape3D.new()
	holder.name = title
	holder.shape = round_shape
	holder.position.y = at
	return holder


static func _sine(tilt: Vector2) -> Vector2:
	var angle := tilt.length()
	return tilt if angle < 0.0001 else tilt / angle * sin(angle)


## Which way a link tilted like this points.
static func _down(tilt: Vector2) -> Vector3:
	var flat := _sine(tilt)
	return Vector3(flat.x, -cos(tilt.length()), flat.y)


static func _leaning(tilt: Vector2) -> Basis:
	var angle := tilt.length()
	if angle < 0.0001:
		return Basis.IDENTITY
	return Basis(Vector3.DOWN.cross(Vector3(tilt.x, 0.0, tilt.y) / angle), angle)
