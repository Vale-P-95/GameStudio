## Demo of phase 2 of the combat plan in a real land (Cedar Deep), seen close
## with Wren: dodge, blows, the gold underline, the exhausted loops and the low
## sweep's ink line with a jump.
##
## Video:  godot --path . --write-movie <out>.avi --fixed-fps 30 <this scene>.tscn
## Stills: godot --path . res://tools/godot/capture_combat_fase2.tscn -- <out_dir>
extends Node

const WORLD := "res://src/levels/cedar_deep/cedar_deep_world.tscn"
const HODAG := "res://src/gameplay/creatures/hodag/hodag.tscn"
const TARANTASIO := "res://src/gameplay/creatures/tarantasio/tarantasio.tscn"

var _world: Node3D
var _camera: Camera3D
var _caption: Label
var _stills := ""
var _walker: Creature
var _player: Player
var _forward := Vector3.FORWARD
var _right := Vector3.RIGHT
## The camera follows the middle of the fight from this offset.
var _offset := Vector3(0, 1.6, 5)
var _watched: Node3D
var _lift := 0.9


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if not args.is_empty():
		_stills = args[0]
		DirAccess.make_dir_recursive_absolute(_stills)
	TranslationServer.set_locale("it")
	_world = load(WORLD).instantiate()
	_world.set("with_player", true)
	_world.set("show_poi_labels", false)
	add_child(_world)
	await _wait(1.0)
	get_tree().paused = false
	for node in get_tree().root.find_children("*", "CanvasLayer", true, false):
		(node as CanvasLayer).visible = false
	# Full daylight: the close shots need the faces and the blows readable.
	var clock := _world.get_node("DayNightCycle")
	clock.set("day_minutes", 0.0)
	clock.set("time_of_day", 12.0)
	clock.call("apply")
	_player = _world.get("player")
	_player.read_device_input = false
	_forward = -get_viewport().get_camera_3d().global_basis.z
	_forward.y = 0.0
	_forward = _forward.normalized()
	_right = _forward.cross(Vector3.UP)
	var stage := _player.global_position + _right * 9.0 + _forward * 6.0
	_camera = Camera3D.new()
	_camera.fov = 42.0
	add_child(_camera)
	_camera.make_current()
	# The game's own hit-stop and shake, shaking the demo camera.
	(_player.get_node("CombatFeedback") as CombatFeedback).camera = _camera
	_add_caption()
	await _duel(stage)
	await _sweep(stage + _forward * 3.0)
	get_tree().quit()


func _physics_process(delta: float) -> void:
	if _walker != null:
		_walker.move_toward_point(_walker.global_position + _walker.facing() * 4.0, 1.6, delta)


func _process(delta: float) -> void:
	if _watched == null:
		return
	var middle := _watched.global_position.lerp(_player.global_position, 0.5)
	var weight := 1.0 - exp(-4.0 * delta)
	_camera.global_position = _camera.global_position.lerp(middle + _offset, weight)
	_camera.look_at(middle + Vector3.UP * _lift)


func _duel(stage: Vector3) -> void:
	var hodag := await _spawn(HODAG, stage, _right)
	await _place(hodag, _right * 3.6)
	_offset = -_forward * 6.2 + Vector3.UP * 1.3
	_watch(hodag)
	_caption.text = "L'hodag carica il colpo: Wren schiva di lato"
	await _wait(1.5)
	hodag.start_attack(load("res://src/resources/attacks/hodag_gore.tres"))
	await _wait(0.45)
	await _still("fase2_telegrafo")
	await _wait(0.12)
	_player.input.move = Vector2(1, 0)
	await _press(&"dodge_pressed")
	await _wait(0.2)
	await _still("fase2_schivata")
	_player.input.move = Vector2.ZERO
	await _wait(1.3)

	_caption.text = "Tre colpi sulla stessa parte: si sottolinea in oro"
	hodag.stop()
	await _place(hodag, _right * 2.6)
	_player.lock_on.cycle(1)
	await _wait(0.5)
	for i in 3:
		await _press(&"attack_light_pressed")
		await _wait(0.22)
		if i == 1:
			await _still("fase2_impatto")
		await _wait(0.3)
	await _wait(0.6)
	await _still("fase2_sottolineatura")
	_caption.text = "Il colpo pesante la sfrutta: la postura cede"
	await _press(&"attack_heavy_pressed")
	await _wait(0.45)
	await _still("fase2_colpo_pesante")
	await _wait(1.2)

	_caption.text = "Stanco: ansima, le zampe cedono, la testa dondola"
	hodag.resolve.poise_regen = 0.0
	if not hodag.resolve.is_cracked():
		hodag.resolve.damage_posture(hodag.resolve.poise - hodag.resolve.max_poise * 0.4)
	_player.lock_on.set_target(null)
	await _place(hodag, _right * 4.0)
	await _wait(4.0)
	await _still("fase2_hodag_stanco")
	_walker = hodag
	await _wait(3.0)
	await _still("fase2_hodag_passo_stanco")
	_walker = null
	hodag.stop()
	await _wait(0.5)
	_watched = null
	hodag.queue_free()


func _sweep(stage: Vector3) -> void:
	_caption.text = "Spazzata bassa: il tratto d'inchiostro si chiude quando colpisce. Si salta"
	var drake := await _spawn(TARANTASIO, stage, -_forward)
	await _place(drake, _right * 3.0 - _forward * 4.0)
	_offset = -_forward * 11.0 + Vector3.UP * 5.0
	_lift = 1.4
	_watch(drake)
	await _wait(1.5)
	var sweep: AttackData = load("res://src/resources/attacks/t_tail_sweep.tres")
	drake.start_attack(sweep)
	await _wait(sweep.windup * 0.55)
	await _still("fase2_tratto_a_meta")
	await _wait(sweep.windup * 0.45 - 0.12)
	await _press(&"jump_pressed")
	await _wait(0.2)
	await _still("fase2_salto")
	await _wait(2.0)


## Puts Wren at `offset` from the creature, facing it and locked on.
func _place(creature: Creature, offset: Vector3) -> void:
	_player.global_position = creature.global_position + offset + Vector3.UP * 0.2
	_player.velocity = Vector3.ZERO
	_player.camera_rig.yaw = MovementMath.yaw_of(-offset)
	_player.lock_on.set_target(creature)
	await _wait(0.4)


func _watch(creature: Creature) -> void:
	_watched = creature
	var middle := creature.global_position.lerp(_player.global_position, 0.5)
	_camera.global_position = middle + _offset
	_camera.look_at(middle + Vector3.UP * _lift)


## One press of an input, held for two physics frames.
func _press(input: StringName) -> void:
	_player.input.set(input, true)
	await get_tree().physics_frame
	await get_tree().physics_frame
	_player.input.set(input, false)


func _spawn(scene: String, at: Vector3, facing: Vector3) -> Creature:
	var creature: Creature = load(scene).instantiate()
	_world.add_child(creature)
	creature.global_position = at + Vector3.UP * 0.5
	creature.bt_player.active = false
	creature.stop()
	creature.visual.rotation.y = MovementMath.yaw_of(facing)
	await _wait(0.6)
	return creature


## Seconds of game time.
func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _still(file: String) -> void:
	if _stills.is_empty():
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [_stills, file])


func _add_caption() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 30
	add_child(layer)
	_caption = Label.new()
	_caption.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_caption.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_caption.offset_top = -90
	_caption.offset_bottom = -50
	_caption.add_theme_font_size_override("font_size", 28)
	_caption.add_theme_color_override("font_color", Color.WHITE)
	_caption.add_theme_color_override("font_outline_color", Color.BLACK)
	_caption.add_theme_constant_override("outline_size", 8)
	layer.add_child(_caption)
