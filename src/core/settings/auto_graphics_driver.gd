## Measures the card while a land is played and lets AutoGraphics move the picture up or down.
## Sits under GameSession; does nothing unless the player leaves the graphics on automatic.
class_name AutoGraphicsDriver
extends Node

## Seconds ignored after a land comes on screen: textures and shaders are still arriving.
const ARRIVAL := 5.0

var settings: GraphicsSettings

var _land_id := 0
var _measured: RID


func _init(graphics: GraphicsSettings) -> void:
	settings = graphics
	# It must see the pause to throw away what it gathered before it.
	process_mode = Node.PROCESS_MODE_ALWAYS


func _process(delta: float) -> void:
	var auto := settings.automatic
	if not settings.auto or auto == null:
		return
	var viewport := get_viewport()
	if viewport.get_viewport_rid() != _measured:
		_measured = viewport.get_viewport_rid()
		RenderingServer.viewport_set_measure_render_time(_measured, true)
	var land := get_tree().current_scene
	# Menus cost little: judging them would make the lands too rich.
	if land == null or not land.has_method("apply_quality") or get_tree().paused:
		auto.rest()
		return
	if land.get_instance_id() != _land_id:
		_land_id = land.get_instance_id()
		auto.start_at(auto.step)
		auto.rest(ARRIVAL)
		return
	if not get_window().has_focus():
		auto.rest()
		return
	# Another window size or frame limit: the steps are made again from where we are.
	var limit: int = GraphicsSettings.FPS_LIMITS[settings.max_fps]
	if auto.output != get_window().size or auto.fps_limit != limit:
		settings.apply_picture(viewport, land)
		return
	var before := auto.ladder[auto.step]
	if auto.add_sample(RenderingServer.viewport_get_measured_render_time_gpu(_measured), delta):
		settings.follow(viewport, land, before)
