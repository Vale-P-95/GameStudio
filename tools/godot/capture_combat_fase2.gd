## Demo of phase 2 of the combat plan in a real land (Cedar Deep): the exhausted
## loops of a cracked posture, the gold underline and the low sweep's line.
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
	var player: Node3D = _world.get("player")
	player.process_mode = Node.PROCESS_MODE_DISABLED
	var forward := -get_viewport().get_camera_3d().global_basis.z
	forward.y = 0.0
	forward = forward.normalized()
	var right := forward.cross(Vector3.UP)
	var stage := player.global_position + right * 9.0 + forward * 6.0
	player.visible = false
	_camera = Camera3D.new()
	_camera.fov = 45.0
	add_child(_camera)
	_camera.make_current()
	_add_caption()
	await _run(stage, forward, right)
	get_tree().quit()


func _physics_process(delta: float) -> void:
	if _walker != null:
		_walker.move_toward_point(_walker.global_position + _walker.facing() * 4.0, 1.6, delta)


func _run(stage: Vector3, forward: Vector3, right: Vector3) -> void:
	var hodag := await _spawn(HODAG, stage, right)
	_frame(hodag, -forward * 6.0 + Vector3.UP * 1.6, Vector3.UP * 0.7)
	_caption.text = "Hodag riposato"
	await _wait(3.0)
	await _still("fase2_hodag_riposato")

	_caption.text = "Postura sotto metà: la testa e le spalle calano, respira forte"
	hodag.resolve.poise_regen = 0.0
	hodag.resolve.damage_posture(hodag.resolve.max_poise * 0.6)
	await _wait(3.5)
	await _still("fase2_hodag_stanco")
	await _wait(1.5)

	_caption.text = "Il passo è più lento e strascicato"
	_frame(hodag, -forward * 7.5 + Vector3.UP * 1.8, Vector3.UP * 0.6)
	_walker = hodag
	for i in 40:
		_frame(hodag, -forward * 7.5 + Vector3.UP * 1.8, Vector3.UP * 0.6)
		await _wait(0.1)
		if i == 25:
			await _still("fase2_hodag_passo_stanco")
	_walker = null
	hodag.stop()

	_caption.text = "Colpita tre volte, una parte si sottolinea in oro"
	hodag.resolve.reset()
	_frame(hodag, (-forward - right * 0.6).normalized() * 5.0 + Vector3.UP * 2.2, Vector3.UP * 0.9)
	await _wait(1.0)
	var part: BreakablePart = LockOn.parts_of(hodag)[0].damageable
	for i in 3:
		var hit := DamageInfo.new()
		hit.amount = 1.0
		part.damage_part(hit)
		await _wait(0.5)
	await _wait(1.0)
	await _still("fase2_sottolineatura")
	await _wait(1.5)
	hodag.queue_free()

	_caption.text = "Spazzata bassa: la linea rossa a terra dice di saltare"
	var drake := await _spawn(TARANTASIO, stage + forward * 2.0, -forward)
	_frame(drake, -forward * 13.0 + Vector3.UP * 7.0, Vector3.UP * 0.5)
	await _wait(1.0)
	var sweep := drake.data.get_attack(&"tail_sweep")
	if sweep == null:
		sweep = load("res://src/resources/attacks/t_tail_sweep.tres")
	drake.start_attack(sweep)
	await _wait(0.5)
	await _still("fase2_spazzata_bassa")
	await _wait(2.0)


func _spawn(scene: String, at: Vector3, facing: Vector3) -> Creature:
	var creature: Creature = load(scene).instantiate()
	_world.add_child(creature)
	creature.global_position = at + Vector3.UP * 0.5
	creature.bt_player.active = false
	creature.stop()
	creature.visual.rotation.y = MovementMath.yaw_of(facing)
	await _wait(0.6)
	return creature


func _frame(creature: Node3D, offset: Vector3, look: Vector3) -> void:
	_camera.global_position = creature.global_position + offset
	_camera.look_at(creature.global_position + look)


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
