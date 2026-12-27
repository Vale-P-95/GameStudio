## The page of the journey (D-062): a map sheet where an ink line draws the way while the land
## changes under it. Within a land Wren is moved; to another land its scene is loaded.
class_name JourneyPage
extends CanvasLayer

## Seconds the ink takes to draw the way.
const DRAW_TIME := 2.0
const FADE_TIME := 0.35
## Frames kept covered after the move, for the grass and the camera to settle.
const SETTLE_FRAMES := 30

var _refuge: Dictionary = {}
var _sheet: JourneySheet


## Starts the journey to `refuge` ({land, id, spot}) from the current scene of `tree`. A passage
## between two lands (LandPassages) adds `view`, the way Wren looks on arrival in degrees, and
## `means`, what takes her there.
static func travel(tree: SceneTree, refuge: Dictionary) -> JourneyPage:
	var page := JourneyPage.new()
	page._refuge = refuge
	tree.root.add_child(page)
	return page


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 20
	_sheet = JourneySheet.new()
	_sheet.caption = tr(TravelScreen.land_key(_refuge["land"]))
	_sheet.place = tr("UI.TRAVEL.REFUGE." + _refuge["id"])
	_sheet.by_boat = _refuge.get("means", "") == "boat"
	_sheet.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_sheet.modulate.a = 0.0
	add_child(_sheet)
	_run()


func _run() -> void:
	var tree := get_tree()
	tree.paused = true
	var draw := create_tween()
	draw.tween_property(_sheet, "modulate:a", 1.0, FADE_TIME)
	draw.tween_property(_sheet, "drawn", 1.0, DRAW_TIME).set_trans(Tween.TRANS_SINE)
	await draw.finished
	await _arrive(tree)
	tree.paused = false
	for i in SETTLE_FRAMES:
		await tree.process_frame
	await PaintWarmup.over(tree.current_scene)
	var fade := create_tween()
	fade.tween_property(_sheet, "modulate:a", 0.0, FADE_TIME)
	await fade.finished
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	queue_free()


func _arrive(tree: SceneTree) -> void:
	var here := tree.current_scene
	var land: String = _refuge["land"]
	var spot: Vector3 = _refuge["spot"]
	if here.scene_file_path == land:
		var player := here.get("player") as Player
		player.velocity = Vector3.ZERO
		player.global_position = spot + Vector3.UP * 0.3
		player.reset_physics_interpolation()
		player.camera_rig.snap()
	else:
		await LandSwap.go(tree, land, spot, _refuge.get("view", NAN))
	GameSession.journey.note(land, spot)
	GameSession.save_game()
