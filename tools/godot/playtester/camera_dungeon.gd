## Plays La Sentina with the eye on the camera: the whole route from the landing to the great hall,
## looking around, then a turn of the view, a foe and an aim in every place of the plan.
extends "res://tools/godot/playtester/dungeon_survey.gd"

const VisualIndex := preload("res://tools/godot/playtester/visual_index.gd")
const CameraMeter := preload("res://tools/godot/playtester/camera_meter.gd")
const CameraGaze := preload("res://tools/godot/playtester/camera_gaze.gd")
const CameraStation := preload("res://tools/godot/playtester/camera_station.gd")

var meter: CameraMeter

var _report: FindingBook
var _gaze := CameraGaze.new()


## What the survey finds about walls and levers is the business of the other round.
func _init(tree: SceneTree, book: FindingBook) -> void:
	super(tree, FindingBook.new())
	_report = book


func run() -> Dictionary:
	plant = _watch
	print("camera route of the dungeon: ", await _whole_route())
	for flag: StringName in [&"kappa_libero", &"ruota_ferma", &"gola_vista"]:
		_world.set_flag(flag)
	await _set_lake("low")
	var station := CameraStation.new(_wren, meter)
	for place: String in PLACES:
		for part in CameraStation.PARTS:
			await _stand(place)
			await station.play(part, place)
	meter.finish()
	var totals := meter.totals
	_close_world()
	return totals


func _watch(dungeon: SentinaGraybox) -> void:
	var index := VisualIndex.new()
	index.build(dungeon, [dungeon.player])
	meter = CameraMeter.new(dungeon.player, _report, index)
	meter.water = func(_at: Vector3) -> float: return dungeon.water_level
	dungeon.add_child(meter)
	meter.begin("sentieri", "percorso intero")


## Walks as the survey does, but looks around like a player.
func _steer(way: Vector2) -> void:
	var look := _gaze.next(MovementMath.yaw_of(Vector3(way.x, 0.0, way.y)))
	_wren.camera_rig.yaw = look["yaw"]
	_wren.camera_rig.pitch = look["pitch"]
	_wren.camera_yaw = look["yaw"]
	super(way)
