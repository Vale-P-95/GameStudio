## Molten wax spilt on the floor of a foundry: it glows, and it burns who stands in it.
class_name HotWax
extends Area3D

## Seconds between two burns while Wren stays in it.
const AGAIN := 1.0
const THICKNESS := 0.03
const WAX := Color(0.62, 0.10, 0.05)
const GLOW := Color(1.0, 0.36, 0.08)
## A skin of darker, cooling wax floats on the glow.
const SKIN := Color(0.16, 0.02, 0.01)

static var _shared: StandardMaterial3D

var damage := 6.0
var size := 0.8
var _wait := 0.0


static func create(radius: float, hurt: float) -> HotWax:
	var pool := HotWax.new()
	pool.size = radius
	pool.damage = hurt
	pool.collision_layer = 0
	pool.collision_mask = Station.LAYER_PLAYER_BODY
	return pool


func _ready() -> void:
	var shape := CylinderShape3D.new()
	shape.radius = size
	shape.height = 0.5
	var collider := CollisionShape3D.new()
	collider.shape = shape
	collider.position.y = 0.2
	add_child(collider)
	var material := _surface()
	# Three overlapping rounds: a spill, not a disc.
	for part: Array in [[0.0, 0.0, 1.0], [0.62, 0.35, 0.6], [-0.45, 0.62, 0.5]]:
		var round_mesh := SphereMesh.new()
		round_mesh.radius = size * float(part[2])
		round_mesh.height = THICKNESS * 2.0
		round_mesh.radial_segments = 24
		round_mesh.rings = 6
		var shown := MeshInstance3D.new()
		shown.mesh = round_mesh
		shown.material_override = material
		shown.position = Vector3(float(part[0]), 0.0, float(part[1])) * size
		shown.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(shown)


static func _surface() -> StandardMaterial3D:
	if _shared != null:
		return _shared
	var noise := FastNoiseLite.new()
	noise.seed = 7
	noise.noise_type = FastNoiseLite.TYPE_CELLULAR
	noise.cellular_return_type = FastNoiseLite.RETURN_DISTANCE2_SUB
	noise.frequency = 0.022
	noise.domain_warp_enabled = true
	noise.domain_warp_amplitude = 24.0
	var ramp := Gradient.new()
	ramp.offsets = PackedFloat32Array([0.0, 0.16, 0.45, 1.0])
	ramp.colors = PackedColorArray([GLOW, GLOW.darkened(0.35), WAX.darkened(0.45), SKIN])
	var glow := NoiseTexture2D.new()
	glow.width = 256
	glow.height = 256
	glow.seamless = true
	glow.noise = noise
	glow.color_ramp = ramp
	var material := StandardMaterial3D.new()
	material.albedo_color = WAX
	material.roughness = 0.18
	material.emission_enabled = true
	material.emission = Color.BLACK
	material.emission_texture = glow
	material.emission_energy_multiplier = 0.9
	material.uv1_triplanar = true
	material.uv1_scale = Vector3.ONE * 0.8
	_shared = material
	return material


func _physics_process(delta: float) -> void:
	_wait = maxf(_wait - delta, 0.0)
	if _wait > 0.0:
		return
	for body in get_overlapping_bodies():
		if body.is_in_group(&"player"):
			burn(body)


## One burn. False if Wren could not be hurt just now.
func burn(body: Node3D) -> bool:
	var hurtbox := body.get_node_or_null("Hurtbox") as Hurtbox
	if hurtbox == null:
		return false
	_wait = AGAIN
	var info := DamageInfo.new()
	info.attacker = self
	info.amount = damage
	info.parryable = false
	info.direction = (body.global_position - global_position).slide(Vector3.UP).normalized()
	return hurtbox.receive_hit(info)
