## The body of the Stillmere kelpie: model and gestures, its step over the ground and the water,
## the water that never stops running from its mane, and its voice. What it does is decided
## elsewhere (KelpieMind, KelpieScenes). The node is the ground under its belly; it faces +Z.
class_name Kelpie
extends Node3D

const MODEL := "res://assets/art/creatures/kelpie/kelpie_rigged.glb"
const GESTURES := "res://assets/art/creatures/kelpie/kelpie_gesti.glb"
const COAT := "res://assets/art/shaders/leshy_coat.gdshader"
const DIR := "res://audio/sfx/"
## design/art/proporzioni.md: 1.6 m at the withers.
const SCALE := 1.2
const LIBRARY := &"gesti"
const LOOPS: Array[StringName] = [&"Graze", &"Idle", &"Walk", &"Run", &"InviteHold", &"Bowed"]
## Ground speed (m/s) at which the hooves of a gait stay put, at SCALE (clip_kelpie.py).
const GAIT_SPEED := {&"Walk": 0.75, &"Run": 6.7}
const BLEND := 0.3
const TURN := 3.2
## Where things are on it, from the ground under its belly (m).
const BACK := Vector3(0.0, 1.62, 0.0)
const HEAD_REACH := 1.55
const HOOVES: Array[Vector3] = [Vector3(0.18, 0.0, 0.34), Vector3(-0.2, 0.0, -1.05)]
## Where the mane and tail drip from: bone, spread (m), drops.
const DRIPS: Array[Array] = [["neck_01", 0.24, 34], ["neck_02", 0.2, 30], ["tail_03", 0.18, 24]]

## Callable(x, z) -> float: height of the ground.
var ground := Callable()
var water_level := 0.0
var clip := &""
## Metres walked since the last splash of a hoof.
var _stride := 0.0
var _goal := Vector2.INF
var _speed := 0.0
var _face := Vector2.INF
var _players: Dictionary[StringName, AudioStreamPlayer3D] = {}
var _drips: Array[GPUParticles3D] = []
var _splash: GPUParticles3D
var _model: Node3D
var _clips: AnimationPlayer
var _skeleton: Skeleton3D
var _breath_wait := 3.0


func _ready() -> void:
	_model = (load(MODEL) as PackedScene).instantiate() as Node3D
	_model.scale = Vector3.ONE * SCALE
	add_child(_model)
	_clips = _model.find_children("*", "AnimationPlayer", true, false)[0]
	_skeleton = _model.find_children("*", "Skeleton3D", true, false)[0]
	_add_gestures()
	CreatureInk.apply(_model)
	_paint_wet()
	for drip in DRIPS:
		_add_drip(drip[0], drip[1], drip[2])
	_splash = _drops(70, 0.7, 0.45, Vector3(0, 1, 0), 45.0, Vector2(1.6, 3.6))
	_splash.one_shot = true
	_splash.explosiveness = 0.9
	_splash.emitting = false
	add_child(_splash)
	_add_sound(&"breath", "sfx_kelpie_breath_01", -5.0)
	_add_sound(&"neigh", "sfx_kelpie_neigh_01", 2.0)
	_add_sound(&"hoof", "sfx_kappa_step_01", -3.0)
	_add_sound(&"plunge", "sfx_tarantasio_emerge_01", -4.0)
	play(&"Graze", 0.0)


func _physics_process(delta: float) -> void:
	var moved := 0.0
	if is_moving():
		var here := Vector2(position.x, position.z)
		var step := minf(_speed * delta, here.distance_to(_goal))
		var heading := (_goal - here).normalized()
		_turn_towards(heading, delta * 1.6)
		here += heading * step
		position.x = here.x
		position.z = here.y
		moved = step
		if here.distance_to(_goal) < 0.05:
			_goal = Vector2.INF
	elif _face != Vector2.INF:
		_turn_towards(_face - Vector2(position.x, position.z), delta)
	_settle(delta)
	_step_sounds(moved)
	_breath_wait -= delta
	if _breath_wait <= 0.0 and clip in [&"Graze", &"Idle", &"InviteHold", &"Bowed"]:
		sound(&"breath")
		_breath_wait = randf_range(4.0, 8.0)


## Plays a gesture; a gait is paced to the speed it walks at.
func play(gesture: StringName, blend := BLEND, rate := 1.0) -> void:
	if clip == gesture and gesture in LOOPS:
		_clips.speed_scale = rate
		return
	clip = gesture
	_clips.speed_scale = rate
	_clips.play("%s/%s" % [LIBRARY, gesture], blend)


func walk_to(point: Vector2, speed: float, gait := &"Walk") -> void:
	_goal = point
	_speed = speed
	play(gait, BLEND, speed / GAIT_SPEED[gait])


func halt() -> void:
	_goal = Vector2.INF


func is_moving() -> bool:
	return _goal != Vector2.INF


## Turns in place towards a point while it stands; Vector2.INF to stop.
func face(point: Vector2) -> void:
	_face = point


func place(at: Vector2, towards: Vector2) -> void:
	halt()
	_face = Vector2.INF
	var way := towards - at
	rotation = Vector3(0.0, atan2(way.x, way.y), 0.0)
	position = Vector3(at.x, _ground(at.x, at.y), at.y)


func forward() -> Vector2:
	return Vector2(sin(rotation.y), cos(rotation.y))


## Depth of the water where it stands (m), 0 on dry ground.
func depth() -> float:
	return maxf(water_level - position.y, 0.0)


func back_point() -> Vector3:
	return global_transform * BACK


func head_point() -> Vector3:
	return global_transform * Vector3(0.0, 0.0, HEAD_REACH)


## Flat distance from its middle line, from breast to croup (m).
func distance_to(at: Vector3) -> float:
	var local := global_transform.affine_inverse() * at
	return Vector2(local.x, local.z - clampf(local.z, -0.9, 0.7)).length()


## The mane stops dripping when it wants somebody on its back: the one warning it gives.
func drip(on: bool) -> void:
	for drops in _drips:
		drops.emitting = on


func splash() -> void:
	_splash.global_position = Vector3(
		global_position.x, maxf(water_level, position.y) + 0.05, global_position.z
	)
	_splash.restart()


func sound(id: StringName, pitch := 1.0) -> void:
	var out: AudioStreamPlayer3D = _players.get(id)
	if out != null:
		out.pitch_scale = pitch * randf_range(0.96, 1.04)
		out.play()


func _ground(x: float, z: float) -> float:
	return ground.call(x, z) if ground.is_valid() else 0.0


func _turn_towards(way: Vector2, delta: float) -> void:
	if way.length_squared() < 0.01:
		return
	rotation.y = rotate_toward(rotation.y, atan2(way.x, way.y), TURN * delta)


## Stands on the ground, leaning with the slope between fore and hind hooves.
func _settle(delta: float) -> void:
	var ahead := forward()
	var fore := _ground(position.x + ahead.x * 0.4, position.z + ahead.y * 0.4)
	var hind := _ground(position.x - ahead.x * 1.2, position.z - ahead.y * 1.2)
	var mid := lerpf(hind, fore, 0.75)
	var weight := 1.0 - exp(-10.0 * delta)
	position.y = lerpf(position.y, mid, weight)
	rotation.x = lerp_angle(rotation.x, clampf(atan2(hind - fore, 1.6), -0.3, 0.3), weight)


func _step_sounds(moved: float) -> void:
	if moved <= 0.0:
		return
	_stride += moved
	var every := 1.9 if clip == &"Run" else 0.55
	if _stride < every:
		return
	_stride = 0.0
	sound(&"hoof", 0.62 if clip == &"Run" else 0.8)
	var wet := depth()
	if wet <= 0.02 or wet > 1.6:
		return
	var field := WaterRippleField.find(get_tree())
	for hoof in HOOVES:
		var at := global_transform * hoof
		at.y = water_level
		if field != null:
			field.add(at, 1.4)
		else:
			WaterRipple.spawn(get_parent(), at)
	if clip == &"Run":
		splash()


func _add_gestures() -> void:
	var source := (load(GESTURES) as PackedScene).instantiate()
	var from: AnimationPlayer = source.find_children("*", "AnimationPlayer", true, false)[0]
	var library := AnimationLibrary.new()
	for gesture in from.get_animation_list():
		var animation := from.get_animation(gesture).duplicate() as Animation
		animation.loop_mode = (
			Animation.LOOP_LINEAR if StringName(gesture) in LOOPS else Animation.LOOP_NONE
		)
		library.add_animation(gesture, animation)
	source.free()
	_clips.add_animation_library(LIBRARY, library)


## The same textures under the three-tone light of the trees, so that at night and in shade it is
## not a black shape; the hide stays wet, and the line of ink stays as the next pass.
func _paint_wet() -> void:
	if not ResourceLoader.exists(COAT):
		return
	for node in _model.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		for surface in mesh.mesh.get_surface_count():
			var plain := mesh.get_active_material(surface) as BaseMaterial3D
			if plain == null:
				continue
			var coat := ShaderMaterial.new()
			coat.shader = load(COAT)
			coat.next_pass = plain.next_pass
			coat.set_shader_parameter(&"skin_tex", plain.albedo_texture)
			if plain.normal_texture != null:
				coat.set_shader_parameter(&"skin_normal", plain.normal_texture)
			if plain.ao_texture != null:
				coat.set_shader_parameter(&"skin_orm", plain.ao_texture)
			# Cool wet shine of a seal's hide, and the warmth taken out of the shade.
			coat.set_shader_parameter(&"glint", 0.35)
			coat.set_shader_parameter(&"shadow_tint", Color(0.66, 0.74, 0.82))
			mesh.set_surface_override_material(surface, coat)


func _add_drip(bone: String, spread: float, amount: int) -> void:
	var holder := BoneAttachment3D.new()
	_skeleton.add_child(holder)
	holder.bone_name = bone
	var drops := _drops(amount, 0.55, spread, Vector3(0, -1, 0), 8.0, Vector2(0.1, 0.4))
	holder.add_child(drops)
	_drips.append(drops)


static func _drops(
	amount: int, lifetime: float, spread: float, way: Vector3, cone: float, speed: Vector2
) -> GPUParticles3D:
	var fall := ParticleProcessMaterial.new()
	fall.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	fall.emission_sphere_radius = spread
	fall.direction = way
	fall.spread = cone
	fall.initial_velocity_min = speed.x
	fall.initial_velocity_max = speed.y
	fall.gravity = Vector3(0.0, -7.5, 0.0)
	fall.scale_min = 0.6
	fall.scale_max = 1.3
	var bead := SphereMesh.new()
	bead.radius = 0.008
	bead.height = 0.036
	bead.radial_segments = 6
	bead.rings = 3
	var water := StandardMaterial3D.new()
	water.albedo_color = Color(0.74, 0.84, 0.86, 0.75)
	water.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	water.roughness = 0.05
	water.emission_enabled = true
	water.emission = Color(0.25, 0.34, 0.38)
	bead.material = water
	var drops := GPUParticles3D.new()
	drops.amount = amount
	drops.lifetime = lifetime
	drops.local_coords = false
	drops.process_material = fall
	drops.draw_pass_1 = bead
	drops.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	drops.visibility_aabb = AABB(Vector3(-2, -3, -2), Vector3(4, 5, 4))
	drops.visibility_range_end = 40.0
	return drops


func _add_sound(id: StringName, file: String, level: float) -> void:
	var path := DIR + file + ".wav"
	if not ResourceLoader.exists(path):
		return
	var out := AudioStreamPlayer3D.new()
	out.stream = load(path)
	out.volume_db = level
	out.max_distance = 60.0
	out.unit_size = 7.0
	out.bus = &"SFX"
	out.position.y = 1.4
	add_child(out)
	_players[id] = out
