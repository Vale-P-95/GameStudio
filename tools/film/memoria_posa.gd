## Films a creature against Wren on the test range, with or without the pose memory: run it
## `prova=si` makes it go through its attacks one after the other, for those that wait. Run it
## twice, with `memoria=si` and `memoria=no`, and put the frames side by side. Used to tune a body.
## godot --path . --fixed-fps 60 --resolution 960x1080 res://tools/film/memoria_posa.tscn --
##   creatura=hodag memoria=si cartella=/tmp/si [secondi=15] [distanza=6.5] [giro=0.6] [altezza=0.8]
## Those that do not fight (leshy, wild_man, squonk, kelpie) go through the clips of
## `clip=Walk,Laugh`; the kelpie's are in a library: `clip=gesti/Run,gesti/Shake`.
extends Node

const RANGE := "res://src/levels/test_range/test_range.tscn"
const SCENE := "res://src/gameplay/creatures/%s/%s.tscn"
## Frames left out while shadows and springs settle.
const LEAD_IN := 30
const KEPT: Array[StringName] = [&"WorldEnvironment", &"Sun", &"Geometry", &"Player"]
const LOOK_EASE := 0.12
const PAUSE := 0.8
## Longest time on one clip, and the fade into it.
const CLIP_SECONDS := 3.5
const CLIP_BLEND := 0.3

var _camera := Camera3D.new()
var _foe: Node3D
var _clips: AnimationPlayer
var _wren: Player
var _frame := 0
var _look := Vector3.ZERO
var _idle := 0.0
var _next_attack := 0
var _set := {
	"creatura": "hodag",
	"memoria": "si",
	"cartella": "",
	"secondi": "15",
	"distanza": "6.5",
	"giro": "0.6",
	"altezza": "0.8",
	"prova": "no",
	"clip": "Idle",
}


func _ready() -> void:
	for argument in OS.get_cmdline_user_args():
		var pair := argument.split("=", true, 1)
		if pair.size() == 2:
			_set[pair[0]] = pair[1]
	PipelineWarmup.set_process(false)
	LivingBody.enabled = _set["memoria"] == "si"
	seed(7)
	var world := (load(RANGE) as PackedScene).instantiate()
	for node in world.get_children():
		if not node.name in KEPT:
			world.remove_child(node)
			node.free()
	var id: String = _set["creatura"]
	if id == "squonk":
		_foe = SquonkBody.new()
	elif id == "kelpie":
		_foe = Kelpie.new()
	else:
		_foe = (load(SCENE % [id, id]) as PackedScene).instantiate()
	_foe.position = Vector3(0.0, 0.1, 8.0)
	world.add_child(_foe)
	_wren = world.get_node("Player")
	_wren.position = Vector3(0.0, 0.1, -2.0)
	add_child(world)
	_close_first_launch.call_deferred()
	if not _foe is Creature:
		_pose_only()
	_camera.fov = 42.0
	add_child(_camera)
	_look = _foe.global_position
	seed(7)


## A machine that never played gets the comfort screen, which holds the game still.
func _close_first_launch() -> void:
	for node in get_tree().root.get_children():
		if node is PresetScreen:
			node.queue_free()
	get_tree().paused = false


func _process(delta: float) -> void:
	_frame += 1
	if _clips != null:
		_run_clips(delta)
	elif _set["prova"] == "si":
		_rehearse(delta)
	_wren.health.current = _wren.health.max_health
	_look = _look.lerp(_foe.global_position + Vector3.UP * float(_set["altezza"]), LOOK_EASE)
	var turn := float(_set["giro"])
	var away := Vector3(cos(turn), 0.28, sin(turn)) * float(_set["distanza"])
	_camera.look_at_from_position(_look + away, _look)
	_camera.make_current()
	if _frame <= LEAD_IN:
		return
	if _frame % 60 == 0:
		print(_frame, " ", _foe.global_position.snappedf(0.01))
	if _set["cartella"] != "":
		await RenderingServer.frame_post_draw
		var path := "%s/f%05d.jpg" % [_set["cartella"], _frame - LEAD_IN]
		get_viewport().get_texture().get_image().save_jpg(path, 0.93)
	if _frame >= LEAD_IN + int(float(_set["secondi"]) * 60.0):
		get_tree().quit()


func _rehearse(delta: float) -> void:
	_idle = 0.0 if _foe.is_attacking() else _idle + delta
	if _idle < PAUSE or _foe.data.attacks.is_empty():
		return
	_idle = 0.0
	_foe.start_attack(_foe.data.attacks[_next_attack % _foe.data.attacks.size()])
	_next_attack += 1


## A creature that does not fight stands still and only plays its clips.
func _pose_only() -> void:
	_foe.set_process(false)
	_foe.set_physics_process(false)
	_foe.show()
	_clips = _foe.find_children("*", "AnimationPlayer", true, false)[0]
	for link in _clips.animation_finished.get_connections():
		_clips.animation_finished.disconnect(link["callable"])
	_clips.stop()


func _run_clips(delta: float) -> void:
	_idle += delta
	if _clips.is_playing() and _idle < CLIP_SECONDS:
		return
	var names: PackedStringArray = _set["clip"].split(",")
	_idle = 0.0
	_clips.play(names[_next_attack % names.size()], CLIP_BLEND)
	_clips.seek(0.0)
	_next_attack += 1
