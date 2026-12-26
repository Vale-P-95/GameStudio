## What the squonk looks like: the model with its clips, the thin sepia line, the tears that
## run on its cheeks and drip, and the way its whole body goes to water and leaves a pool.
## The Squonk node decides when; the clips come from tools/creature_pipeline/animazione.
class_name SquonkBody
extends Node3D

## The body has gone to water: only the pool is left.
signal dissolved

const MODEL := "res://assets/art/creatures/squonk/squonk_rigged.glb"
const OUTLINE_SHADER := "res://assets/art/shaders/ink_outline.gdshader"
const OUTLINE_LIVING: Shader = preload("res://assets/art/shaders/ink_outline_living.gdshader")
const SKIN_SHADER: Shader = preload("squonk_skin.gdshader")
const SKIN_LIVING: Shader = preload("squonk_skin_living.gdshader")
## The light of the game bleaches the baked skin: back to the brown grey of the concept.
const SKIN_TONE := Color(0.84, 0.81, 0.82)
const TEARS_SHADER: Shader = preload("squonk_tears.gdshader")
const PUDDLE_SHADER: Shader = preload("squonk_puddle.gdshader")
## Size in the game: half a metre (design/art/proporzioni.md). The model keeps its own metres.
const SIZE := 1.5
## Pose memory of its loose, ill-fitting skin: how much it gives, how much the muscles swell,
## how quickly it comes back (see CreatureData). Ears and tail hang by themselves.
const FLESH := Vector3(1.5, 0.08, 2.6)
const LOOPS: Array[StringName] = [&"Idle", &"Weep", &"Walk", &"Run", &"Tremble"]
const BLENDS: Dictionary[StringName, float] = {
	&"Idle": 0.35,
	&"Weep": 0.6,
	&"Walk": 0.3,
	&"Run": 0.16,
	&"Notice": 0.12,
	&"Tremble": 0.2,
	&"Melt": 0.18
}
## How much it cries in each clip, 0 to 1.
const FLOWS: Dictionary[StringName, float] = {
	&"Idle": 0.45,
	&"Weep": 0.85,
	&"Walk": 0.45,
	&"Run": 0.6,
	&"Notice": 0.6,
	&"Tremble": 0.8,
	&"Melt": 1.0
}
## Seconds of the clip "Weep" between which it shakes the tears off its face.
const SHAKE := Vector2(4.95, 5.55)
## Seconds of the clip "Melt" between which it turns to water, and how long the pool lasts.
const MELT_FROM := 0.55
const MELT_TIME := 2.1
const POOL_TIME := 24.0
const POOL_RADIUS := 0.5
const POOL_RINGS := 10
const POOL_SIDES := 28
const POOL_LIFT := 0.012
const POOL_AROUND: Array[Vector2] = [
	Vector2(0.06, 0.0), Vector2(-0.06, 0.0), Vector2(0.0, 0.06), Vector2(0.0, -0.06)
]
const INK_WIDTH := 0.0004
const INK_GAIN := 0.0005
const INK_MAX := 0.006
## The line goes as soon as the skin starts to run: it would stay behind as a shell.
const INK_UNTIL := 0.02
## Where the tears leave the jaw, from the bone of the head at rest (metres of the model).
const CHEEK := Vector3(0.037, 0.078, 0.172)

var melt := 0.0
var voice := SquonkVoice.new()
## The pose memory on its body; null when it is off.
var living: LivingBody
var _clips: AnimationPlayer
var _skins: Array[ShaderMaterial] = []
var _skin: ShaderMaterial
var _tears: ShaderMaterial
var _ink: ShaderMaterial
var _pool: MeshInstance3D
var _pool_look: ShaderMaterial
var _drips: Array[GPUParticles3D] = []
var _spray: GPUParticles3D
var _rain: GPUParticles3D
var _flow := 0.0
var _change: Tween


func _init() -> void:
	var model := (load(MODEL) as PackedScene).instantiate() as Node3D
	model.name = "Model"
	model.scale = Vector3.ONE * SIZE
	add_child(model)
	_clips = model.find_children("*", "AnimationPlayer", true, false)[0]
	for clip in LOOPS:
		_clips.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	# Before the skins: they are made here, already on the living shaders.
	living = LivingBody.attach(model, self)
	_dress(model)
	_add_drips(model.find_children("*", "Skeleton3D", true, false)[0])
	_rain = _make_rain()
	add_child(_rain)
	add_child(voice)
	play(&"Idle")


func _process(delta: float) -> void:
	var clip := current_clip()
	_flow = move_toward(_flow, FLOWS.get(clip, 0.5), delta * 0.8)
	_tears.set_shader_parameter(&"flow", _flow)
	var at := _clips.current_animation_position if clip != &"" else 0.0
	if visible and melt < 0.2:
		voice.follow(clip, at)
	_spray.emitting = clip == &"Weep" and at > SHAKE.x and at < SHAKE.y
	for drip in _drips:
		drip.emitting = melt < 0.2
		drip.amount_ratio = _flow


## The clip being played.
func current_clip() -> StringName:
	return _clips.current_animation


## The player of the clips, to follow or step them.
func clips() -> AnimationPlayer:
	return _clips


## Plays a clip from its start, or keeps it going when it is already the current one.
func play(clip: StringName, rate := 1.0) -> void:
	if current_clip() != clip:
		_clips.play(clip, BLENDS[clip])
	_clips.speed_scale = rate


## Goes to water where it stands. `height_at` (x, z -> y) lays the pool on the ground.
func dissolve(height_at: Callable) -> void:
	play(&"Melt")
	_lay_pool(height_at)
	_restart()
	_change.tween_interval(MELT_FROM)
	_change.tween_callback(func() -> void: _rain.restart())
	_change.tween_callback(voice.dissolve.bind(MELT_TIME))
	_change.tween_method(set_melt, 0.0, 1.0, MELT_TIME).set_trans(Tween.TRANS_SINE)
	_change.parallel().tween_property(_pool_look, "shader_parameter/spread", 1.0, MELT_TIME * 1.1)
	_change.parallel().tween_property(_pool_look, "shader_parameter/stir", 1.0, MELT_TIME * 0.5)
	_change.tween_callback(dissolved.emit)
	_change.tween_property(_pool_look, "shader_parameter/stir", 0.0, POOL_TIME * 0.3)
	_change.tween_property(_pool_look, "shader_parameter/dry", 1.0, POOL_TIME * 0.7)
	_change.tween_callback(_pool.hide)


## Comes back whole, gathering from the damp ground in `seconds`.
func gather(seconds: float) -> void:
	_restart()
	set_melt(1.0)
	_change.tween_method(set_melt, 1.0, 0.0, seconds).set_trans(Tween.TRANS_SINE)


## Thins out into the damp air in `seconds`: dusk is over and nobody frightened it.
func fade_away(seconds: float) -> void:
	_restart()
	_change.tween_method(set_melt, melt, 1.0, seconds).set_trans(Tween.TRANS_SINE)
	_change.tween_callback(hide)


## 0 whole, 1 all water.
func set_melt(value: float) -> void:
	melt = value
	for skin in _skins:
		skin.set_shader_parameter(&"melt", value)
	_tears.set_shader_parameter(&"melt", value)
	_skin.next_pass = _ink if value < INK_UNTIL else null
	get_node(^"Model").visible = value < 1.0


func _restart() -> void:
	if _change != null:
		_change.kill()
	_change = create_tween()


func _dress(model: Node3D) -> void:
	_ink = ShaderMaterial.new()
	_ink.shader = load(OUTLINE_SHADER)
	_ink.set_shader_parameter(&"width", INK_WIDTH)
	_ink.set_shader_parameter(&"distance_gain", INK_GAIN)
	_ink.set_shader_parameter(&"max_width", INK_MAX)
	_tears = ShaderMaterial.new()
	_tears.shader = TEARS_SHADER
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		# The melting body spreads wider than the box of the model.
		mesh.extra_cull_margin = 0.3
		if mesh.name == &"Tears":
			mesh.set_surface_override_material(0, _tears)
			mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			continue
		var skin := _skin_of(mesh.get_active_material(0) as BaseMaterial3D)
		if mesh.name == &"Squonk":
			_skin = skin
		mesh.set_surface_override_material(0, skin)
		_skins.append(skin)
	if living != null:
		living.dress(_skin, SKIN_LIVING)
		living.dress(_ink, OUTLINE_LIVING)
		living.tune(FLESH.x, FLESH.y, FLESH.z)
	set_melt(0.0)


## The textures of the model on the shader that can melt.
func _skin_of(from: BaseMaterial3D) -> ShaderMaterial:
	var skin := ShaderMaterial.new()
	skin.shader = SKIN_SHADER
	skin.set_shader_parameter(&"albedo_map", from.albedo_texture)
	skin.set_shader_parameter(&"roughness_scale", from.roughness)
	skin.set_shader_parameter(&"metallic_scale", from.metallic)
	if from.roughness_texture != null:
		skin.set_shader_parameter(&"tone", SKIN_TONE)
		skin.set_shader_parameter(&"orm_map", from.roughness_texture)
		skin.set_shader_parameter(&"normal_map", from.normal_texture)
	return skin


func _add_drips(skeleton: Skeleton3D) -> void:
	var head := skeleton.find_bone("head")
	var rest := skeleton.get_bone_global_rest(head)
	var hold := BoneAttachment3D.new()
	hold.name = "Cheeks"
	skeleton.add_child(hold)
	hold.bone_name = skeleton.get_bone_name(head)
	for side: float in [1.0, -1.0]:
		var drip := _make_drops(5, 0.42, 0.006)
		drip.name = "DripL" if side > 0.0 else "DripR"
		var fall := drip.process_material as ParticleProcessMaterial
		fall.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
		fall.emission_sphere_radius = 0.004
		drip.position = rest.affine_inverse() * Vector3(CHEEK.x * side, CHEEK.y, CHEEK.z)
		hold.add_child(drip)
		_drips.append(drip)
	_spray = _make_drops(90, 0.6, 0.005)
	_spray.name = "Spray"
	var fling := _spray.process_material as ParticleProcessMaterial
	fling.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	fling.emission_sphere_radius = 0.06
	fling.direction = Vector3.UP
	fling.spread = 85.0
	fling.initial_velocity_min = 0.9
	fling.initial_velocity_max = 2.1
	_spray.position = rest.affine_inverse() * Vector3(0.0, CHEEK.y + 0.03, CHEEK.z - 0.02)
	_spray.emitting = false
	hold.add_child(_spray)


## The fine rain that covers its voice: a veil of drops leaps up and falls around the pool.
func _make_rain() -> GPUParticles3D:
	var rain := _make_drops(420, 0.95, 0.005)
	rain.name = "Rain"
	rain.one_shot = true
	rain.emitting = false
	rain.explosiveness = 0.0
	rain.lifetime = 0.95
	var fall := rain.process_material as ParticleProcessMaterial
	fall.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	fall.emission_box_extents = Vector3(0.14, 0.12, 0.3)
	fall.direction = Vector3.UP
	fall.spread = 28.0
	fall.initial_velocity_min = 1.3
	fall.initial_velocity_max = 3.0
	rain.position.y = 0.14
	return rain


func _make_drops(amount: int, lifetime: float, radius: float) -> GPUParticles3D:
	var drop := SphereMesh.new()
	drop.radius = radius * 0.5
	drop.height = radius * 3.2
	drop.radial_segments = 8
	drop.rings = 5
	var look := StandardMaterial3D.new()
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.albedo_color = Color(0.62, 0.72, 0.78, 0.38)
	look.roughness = 0.12
	look.metallic_specular = 0.7
	drop.material = look
	var fall := ParticleProcessMaterial.new()
	fall.gravity = Vector3(0.0, -7.5, 0.0)
	fall.scale_min = 0.6
	fall.scale_max = 1.25
	fall.particle_flag_align_y = true
	var drops := GPUParticles3D.new()
	drops.amount = amount
	drops.lifetime = lifetime
	drops.local_coords = false
	drops.fixed_fps = 60
	drops.process_material = fall
	drops.draw_pass_1 = drop
	drops.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	drops.visibility_aabb = AABB(Vector3.ONE * -1.5, Vector3.ONE * 3.0)
	return drops


## A disc that follows the ground, left where it dissolved even if the body moves away.
func _lay_pool(height_at: Callable) -> void:
	if _pool != null:
		_pool.queue_free()
	_pool_look = ShaderMaterial.new()
	_pool_look.shader = PUDDLE_SHADER
	_pool_look.set_shader_parameter(&"seed", fposmod(global_position.x * 0.37, 1.0))
	for value: StringName in [&"spread", &"dry", &"stir"]:
		_pool_look.set_shader_parameter(value, 0.0)
	_pool = MeshInstance3D.new()
	_pool.name = "Pool"
	_pool.top_level = true
	_pool.mesh = pool_mesh(global_position, height_at)
	_pool.material_override = _pool_look
	_pool.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_pool)
	_pool.global_position = global_position


## The disc of the pool around `centre`, laid on the ground, with UV centred on it.
static func pool_mesh(centre: Vector3, height_at: Callable) -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Still water has one slope: with the folds of the ground its reflection would break.
	var reach := POOL_RADIUS * 0.7
	var over := func(x: float, z: float) -> float: return height_at.call(centre.x + x, centre.z + z)
	var slope := Vector3(
		over.call(-reach, 0.0) - over.call(reach, 0.0),
		2.0 * reach,
		over.call(0.0, -reach) - over.call(0.0, reach)
	)
	surface.set_normal(slope.normalized())
	for ring in POOL_RINGS + 1:
		for side in POOL_SIDES + 1:
			var turn := TAU * side / POOL_SIDES
			var at := Vector2(cos(turn), sin(turn)) * ring / POOL_RINGS
			var spot := at * POOL_RADIUS
			var ground: float = over.call(spot.x, spot.y)
			# A bump beside the point would come through the water.
			for step: Vector2 in POOL_AROUND:
				ground = maxf(ground, over.call(spot.x + step.x, spot.y + step.y))
			surface.set_uv(at * 0.5 + Vector2(0.5, 0.5))
			surface.add_vertex(Vector3(spot.x, ground - centre.y + POOL_LIFT, spot.y))
	for ring in POOL_RINGS:
		for side in POOL_SIDES:
			var a := ring * (POOL_SIDES + 1) + side
			var b := a + POOL_SIDES + 1
			for corner: int in [a, b, a + 1, a + 1, b, b + 1]:
				surface.add_index(corner)
	return surface.commit()
