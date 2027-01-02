## A post wound in straw to strike at, planted in the yard of the guards: it bends at the foot under
## a blow and springs back. It has no health and never falls: nobody gets hurt and nothing is spent.
class_name StrawPost
extends StaticBody3D

const TALL := 1.9
const THICK := 0.14
const STRAW_FROM := 0.45
const STRAW_TO := 1.65
const STRAW_THICK := 0.24
const ARM := 0.9
const ARM_AT := 1.35
## What stops her goes on, unseen, above what she can reach: a post is nothing to climb.
const STOPS_TO := 3.8
## Stiffness (1/s2) and drag (1/s) of the post as it springs back: two or three swings.
const STIFF := 150.0
const DRAG := 4.5
## Turn (rad/s) for each m/s of the knockback of a blow, and the most it takes.
const GIVE := 0.45
const HARDEST := 3.0
const RUSTLE := "res://audio/sfx/sfx_prop_cloth_%02d.wav"

## Tilt along x and z (rad) and how fast it changes.
var tilt := Vector2.ZERO
var rate := Vector2.ZERO

var _drawn := Node3D.new()


func build(wood: Material, straw: Material) -> void:
	collision_layer = NarrowsPorto.WORLD_LAYER
	collision_mask = 0
	set_meta(&"floor", "wood")
	add_child(_round(STRAW_THICK, STOPS_TO, STOPS_TO * 0.5))
	var hurtbox := HangingSack.SackHurtbox.new()
	hurtbox.collision_layer = HangingSack.HURTBOX_LAYER
	hurtbox.collision_mask = 0
	hurtbox.receiver = self
	hurtbox.add_child(_round(STRAW_THICK + 0.06, TALL, TALL * 0.5))
	hurtbox.hit_received.connect(_on_hit)
	add_child(hurtbox)
	add_child(_drawn)
	_draw(THICK, TALL, TALL * 0.5, wood)
	_draw(STRAW_THICK, STRAW_TO - STRAW_FROM, (STRAW_FROM + STRAW_TO) * 0.5, straw)
	_draw(THICK * 0.7, ARM, ARM_AT, wood).rotation.x = PI / 2.0
	set_physics_process(false)


func is_at_rest() -> bool:
	return not is_physics_processing()


func _physics_process(delta: float) -> void:
	rate += -tilt * STIFF * delta
	rate *= exp(-DRAG * delta)
	tilt += rate * delta
	if tilt.length() < 0.002 and rate.length() < 0.02:
		tilt = Vector2.ZERO
		rate = Vector2.ZERO
		set_physics_process(false)
	_drawn.rotation = Vector3(tilt.y, 0.0, -tilt.x)


func _on_hit(info: DamageInfo) -> void:
	var way := Vector2(info.direction.x, info.direction.z)
	if way.is_zero_approx():
		return
	rate += way.normalized() * minf(maxf(info.knockback, 1.0) * GIVE, HARDEST)
	set_physics_process(true)
	Sfx.play_at(self, info.position, RUSTLE, 5.0)


func _round(radius: float, height: float, at: float) -> CollisionShape3D:
	var shape := CylinderShape3D.new()
	shape.radius = radius
	shape.height = height
	var holder := CollisionShape3D.new()
	holder.shape = shape
	holder.position.y = at
	return holder


func _draw(radius: float, height: float, at: float, surface: Material) -> MeshInstance3D:
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = height
	mesh.radial_segments = 10
	mesh.rings = 1
	mesh.material = surface
	var part := MeshInstance3D.new()
	part.mesh = mesh
	part.position.y = at
	_drawn.add_child(part)
	return part
