## The leshy of Cedar Deep (design/mechanics/incontro-leshy.md): he never fights. He watches
## whoever is lost, points the wrong way, and takes bread and salt. When he has had enough he
## stops being a man: he raises his arms, bark climbs over him from the feet up, and an old broken
## trunk is left where he stood. He comes back the same way. Struck, he is wood before the blow
## is over.
##
## The node is the ground under his feet; he looks along its +Z. He casts no shadow, and neither
## does the trunk. Where he is and what he does there is decided by LeshyScenes.
class_name Leshy
extends Node3D

## Wren struck him.
signal struck
## The bark has closed over him: there is only a trunk (`is_tree`), until `leave`.
signal vanished
## He got to the end of `walk`.
signal arrived

const LOOPS: Array[StringName] = [&"Idle", &"Watch", &"Walk"]
## Ground speed of the clip "Walk" (m/s) and how fast he turns while walking (rad/s).
const WALK_SPEED := 1.02
const TURN_SPEED := 1.7
const BLEND := 0.35
## Seconds to get up to walking speed.
const START_TIME := 0.5
## Closer than this to a point of the walk, the next one is taken (m).
const REACHED := 0.25
## How far to his right the clip "StepAside" leaves him (m).
const STEP_ASIDE := 0.86
## Seconds he takes to come out of the trunk.
const WAKE_TIME := 2.4
## Seconds of the two clips between which the bark climbs over him, from the feet to the top.
const BARK_CLIMBS := {&"Vanish": Vector2(0.8, 3.0), &"Part": Vector2(0.1, 0.95)}
## Share of the bark that is there when the moss starts to follow it.
const MOSS_FROM := 0.55
const TRUNK := "res://assets/art/creatures/leshy/leshy_tronco.glb"
const BARK_SHADER := preload("res://assets/art/shaders/leshy_bark.gdshader")
const BARK_PAINT := "res://assets/art/3d/environments/trees/textures/tree_cedar_bark%s.png"
## Paint of his body, lit like the trees, and the shine of the eyes.
const COAT_SHADER := preload("res://assets/art/shaders/leshy_coat.gdshader")
const EYES := "Occhi"
const EYES_GLINT := 1.6
## Leaves he shakes off as he changes, and half the size of the space they fall from (m).
const LEAVES := 90
const LEAVES_FROM := Vector3(0.75, 0.55, 0.75)
const LEAVES_HEIGHT := 2.1
const CREAK := "res://audio/sfx/sfx_sasabonsam_bough_creak_%02d.wav"
const SOUND := "res://audio/sfx/sfx_leshy_%s_%02d.wav"
## Sounds of the clips: clip, second, sound. Missing files are simply not heard.
const CUES: Array[Array] = [
	[&"Laugh", 0.55, &"laugh"],
	[&"Part", 0.05, &"struck"],
	[&"Regard", 4.1, &"sniff"],
	[&"StepAside", 0.6, &"step"],
	[&"StepAside", 1.9, &"step"],
	[&"Vanish", 0.15, &"presence"],
	[&"Vanish", 0.75, &"creak"],
	[&"Part", 0.12, &"creak"],
]

## Callable(x, z) -> float: height of the ground.
var ground := Callable()
## Whom he watches; found in the group "player" when left empty.
var wren: Node3D
## True while he is a man, or is turning into one or into a trunk.
var here := false
## True while there is a trunk in his place.
var is_tree := false

var _way: Array[Vector2] = []
var _pace := 0.0
var _wanted: Array[StringName] = []
var _last_at := 0.0
var _waking := false
var _trunk: MeshInstance3D
var _bark := ShaderMaterial.new()
var _leaves := LeafFall.new()
var _sounds: Dictionary[StringName, AudioStreamPlayer3D] = {}
var _gaze := SasabonsamGaze.new()

@onready var _model: Node3D = $Model
@onready var _clips: AnimationPlayer = $Model.find_children("*", "AnimationPlayer", true, false)[0]
@onready var _skeleton: Skeleton3D = $Model.find_children("*", "Skeleton3D", true, false)[0]


func _ready() -> void:
	for clip in LOOPS:
		_clips.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	_clips.animation_finished.connect(_on_clip_finished)
	_gaze.name = "Gaze"
	_skeleton.add_child(_gaze)
	CreatureInk.apply(_model)
	_paint_like_the_wood()
	# "He casts no shadow": it is the one thing that gives him away.
	for node in _model.find_children("*", "GeometryInstance3D", true, false):
		(node as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_add_trunk()
	_add_leaves()
	for cue in CUES:
		_add_sound(cue[2])
	leave()


func _process(delta: float) -> void:
	if not here:
		return
	if not is_instance_valid(wren):
		wren = get_tree().get_first_node_in_group(&"player") as Node3D
	_gaze.target = wren if current_clip() in [&"Watch", &"Idle", &"Walk", &"Bow"] else null
	_grow_bark()
	if is_walking():
		_walk(delta)
	_run_cues()


func current_clip() -> StringName:
	return _clips.current_animation


func is_walking() -> bool:
	return not _way.is_empty()


## True from the moment he starts to turn into a trunk.
func is_leaving() -> bool:
	return current_clip() in [&"Vanish", &"Part"] and not _waking


## Puts the old trunk at `at` (x, z), turned as he will be when he comes out of it.
func stand(at: Vector2, toward: Vector2) -> void:
	position = Vector3(at.x, _height(at), at.y)
	rotation.y = atan2(toward.x - at.x, toward.y - at.y)
	_way.clear()
	_wanted.clear()
	_waking = false
	_clips.play(&"Vanish")
	_clips.seek(_clips.get_animation(&"Vanish").length, true)
	_become_tree()
	_body_on(true)
	show()


## The trunk turns out to be him, and he goes on with `clip`.
func wake(clip: StringName = &"Watch") -> void:
	if not is_tree:
		return
	_wanted.assign([clip])
	is_tree = false
	here = true
	_waking = true
	_last_at = INF
	_clips.play(&"Vanish", 0.0, -_clips.get_animation(&"Vanish").length / WAKE_TIME, true)
	_sounds[&"presence"].play()
	_sounds[&"creak"].play()
	_leaves.shake_down()


## Comes out of a trunk at `at` (x, z), looking at `toward`, and goes on with `clip`. For when no
## trunk could be put there before Wren looked: otherwise `stand`, then `wake`.
func appear(at: Vector2, toward: Vector2, clip: StringName = &"Watch") -> void:
	stand(at, toward)
	wake(clip)


## Turns into a trunk. Does nothing when he is already doing it.
func vanish() -> void:
	if not here or is_leaving():
		return
	_way.clear()
	_wanted.clear()
	_waking = false
	_play(&"Vanish", 0.35)
	_leaves.shake_down()


## Neither man nor trunk: only for when nobody can see the place.
func leave() -> void:
	here = false
	is_tree = false
	_waking = false
	_way.clear()
	_wanted.clear()
	_clips.stop()
	_body_on(false)
	hide()


## Plays a gesture, after the one he is making. Loops give way at once.
func gesture(clip: StringName) -> void:
	if not here or is_leaving():
		return
	if _waking or is_walking() or not current_clip() in LOOPS:
		_wanted.append(clip)
	elif current_clip() != clip:
		_play(clip)


## Walks through `way` (x, z) and goes back to watching.
func walk(way: Array[Vector2]) -> void:
	if way.is_empty() or not here or is_leaving() or _waking:
		return
	_way = way.duplicate()
	_pace = 0.0
	_play(&"Walk", 0.4)


## Hurtbox hook: a blow finds only wood.
func filter_hit(info: DamageInfo) -> bool:
	var by_wren := info.attacker != null and info.attacker.is_in_group(&"player")
	if by_wren and is_tree:
		_sounds[&"struck"].play()
		struck.emit()
	elif by_wren and here and not is_leaving():
		_way.clear()
		_wanted.clear()
		_waking = false
		_play(&"Part", 0.06)
		_leaves.shake_down()
		struck.emit()
	return false


func _play(clip: StringName, blend := BLEND) -> void:
	_last_at = -0.001
	_clips.play(clip, blend)


func _on_clip_finished(clip: StringName) -> void:
	if clip == &"Vanish" and not _waking or clip == &"Part":
		_become_tree()
		vanished.emit()
		return
	_waking = false
	var blend := BLEND
	if clip == &"StepAside":
		# The clip leaves his body to the right of the node: the node catches up.
		position += basis * Vector3(-STEP_ASIDE, 0.0, 0.0)
		position.y = _height(Vector2(position.x, position.z))
		blend = 0.0
	var next: StringName = &"Idle"
	while not _wanted.is_empty():
		next = _wanted.pop_front()
		# A loop never ends: it would keep him from what comes after it.
		if not next in LOOPS:
			break
	_play(next, blend)
	if blend == 0.0:
		_clips.advance(0.0)


## The last frame of the clip stays: his hair hangs out of the bark like moss.
func _become_tree() -> void:
	here = false
	is_tree = true
	_way.clear()
	_wanted.clear()
	_clips.pause()
	_set_bark(1.0)


## The bark is where the clip says: it climbs after each part of him has stopped moving.
func _grow_bark() -> void:
	var climbs: Vector2 = BARK_CLIMBS.get(current_clip(), Vector2.ZERO)
	if climbs == Vector2.ZERO:
		_set_bark(0.0)
	else:
		_set_bark(smoothstep(climbs.x, climbs.y, _clips.current_animation_position))


func _set_bark(grown: float) -> void:
	_trunk.visible = grown > 0.0
	_bark.set_shader_parameter(&"grown", grown)
	_bark.set_shader_parameter(&"moss_grown", smoothstep(MOSS_FROM, 1.0, grown))


## He always goes the way he looks, and turns as he goes: no foot ever slides sideways.
func _walk(delta: float) -> void:
	var at := Vector2(position.x, position.z)
	var left := _way[0] - at
	var looks := Vector2(sin(rotation.y), cos(rotation.y))
	if left.length() < REACHED or (left.length() < 1.2 and left.dot(looks) < 0.0):
		_way.pop_front()
		if _way.is_empty():
			_clips.speed_scale = 1.0
			_play(_wanted.pop_front() if not _wanted.is_empty() else &"Watch", 0.5)
			arrived.emit()
			return
		left = _way[0] - at
	_pace = move_toward(_pace, 1.0, delta / START_TIME)
	_clips.speed_scale = maxf(_pace, 0.3)
	var turn := angle_difference(rotation.y, atan2(left.x, left.y))
	rotation.y += clampf(turn, -TURN_SPEED * delta, TURN_SPEED * delta) * _pace
	at += Vector2(sin(rotation.y), cos(rotation.y)) * WALK_SPEED * _pace * delta
	position = Vector3(at.x, _height(at), at.y)


func _run_cues() -> void:
	if not is_walking():
		_clips.speed_scale = 1.0
	var clip := current_clip()
	var now := _clips.current_animation_position if clip != &"" else 0.0
	for cue in CUES:
		if cue[0] == clip and cue[1] > _last_at and cue[1] <= now:
			_sounds[cue[2]].play()
	_last_at = now


func _height(at: Vector2) -> float:
	return float(ground.call(at.x, at.y)) if ground.is_valid() else position.y


## Nobody bumps into him, or strikes him, where he is not.
func _body_on(on: bool) -> void:
	($Body/CollisionShape3D as CollisionShape3D).set_deferred(&"disabled", not on)
	($Hurtbox/CollisionShape3D as CollisionShape3D).set_deferred(&"disabled", not on)


## The same textures under the light of the trees; the line of ink stays as the next pass.
func _paint_like_the_wood() -> void:
	for node in _model.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		for surface in mesh.mesh.get_surface_count():
			var plain := mesh.get_active_material(surface) as BaseMaterial3D
			if plain == null:
				continue
			var coat := ShaderMaterial.new()
			coat.shader = COAT_SHADER
			coat.next_pass = plain.next_pass
			coat.set_shader_parameter(&"skin_tex", plain.albedo_texture)
			if plain.normal_texture != null:
				coat.set_shader_parameter(&"skin_normal", plain.normal_texture)
			if plain.ao_texture != null:
				coat.set_shader_parameter(&"skin_orm", plain.ao_texture)
			if plain.resource_name.contains(EYES):
				coat.set_shader_parameter(&"glint", EYES_GLINT)
			mesh.set_surface_override_material(surface, coat)


func _add_trunk() -> void:
	var model := (load(TRUNK) as PackedScene).instantiate()
	_trunk = model.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D
	_trunk.owner = null
	_trunk.get_parent().remove_child(_trunk)
	model.free()
	_trunk.name = "Trunk"
	add_child(_trunk)
	_trunk.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_bark.shader = BARK_SHADER
	_bark.set_shader_parameter(&"bark_tex", load(BARK_PAINT % ""))
	_bark.set_shader_parameter(&"bark_normal", load(BARK_PAINT % "_normal"))
	_trunk.material_override = _bark


## The leaves of the Wild Man, fewer and closer: these come off him, not off a whole crown.
func _add_leaves() -> void:
	_leaves.name = "Leaves"
	add_child(_leaves)
	_leaves.amount = LEAVES
	_leaves.explosiveness = 0.35
	_leaves.position.y = LEAVES_HEIGHT
	var way := _leaves.process_material as ParticleProcessMaterial
	way.emission_box_extents = LEAVES_FROM
	way.initial_velocity_min = 0.2
	way.initial_velocity_max = 0.8


func _add_sound(sound: StringName) -> void:
	if _sounds.has(sound):
		return
	var player := AudioStreamPlayer3D.new()
	player.bus = &"SFX"
	player.unit_size = 10.0
	player.max_distance = 70.0
	player.position.y = 0.1 if sound == &"step" else 1.6
	var takes := AudioStreamRandomizer.new()
	takes.random_pitch = 1.05
	var n := 1
	var path := CREAK if sound == &"creak" else SOUND.replace("%s", sound)
	while ResourceLoader.exists(path % n):
		takes.add_stream(-1, load(path % n))
		n += 1
	player.stream = takes if n > 1 else null
	add_child(player)
	_sounds[sound] = player
