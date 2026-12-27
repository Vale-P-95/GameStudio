## Takes the evidence screenshots of the Stillmere blockout (needs a display or xvfb).
##
## Usage: godot --path . --rendering-driver opengl3 \
##   res://tools/godot/stillmere_shots.tscn -- <out_dir> [view,view...] [old dressing.json]
## Writes top.png (whole level from above), village.png, hodag.png, ford.png and hollow.png, and the
## close views of ground and rocks. With an old dressing file it shows the land before its plate.
extends Node

const VIEWS := {
	"top": [Vector3(0, 1500, 0), Vector3(0, 0, 0), 40.0, "overcast"],
	"village": [Vector3(-160, 28, 150), Vector3(-215, 3, 85), 70.0, "dawn_fog"],
	"landing": [Vector3(-200, 16, 135), Vector3(-235, 6, 70), 62.0, "dawn_fog"],
	"hodag": [Vector3(-380, 30, -120), Vector3(-425, 1, -178), 70.0, "morning_hodag"],
	"ford": [Vector3(-20, 22, 392), Vector3(20, 0, 350), 70.0, "sunset_ford"],
	"hollow": [Vector3(-190, 60, 60), Vector3(60, 0, -20), 70.0, "tarantasio"],
}

## Close views from the eyes of a walker: eye and target as (x, z, metres over the ground), light.
const CLOSE := {
	"stream": [Vector3(-50, 431, 1.8), Vector3(-62, 425, 0.0), "morning_hodag"],
	"road": [Vector3(-146, 474, 1.9), Vector3(-143, 455, 0.8), "morning_hodag"],
	"borgo": [Vector3(-150, 122, 5.5), Vector3(-200, 70, 1.5), "morning_hodag"],
}
## Close views that look for their subject near a point (x, z): a rule of the dressing, or a ground
## layer.
const FIND := {
	"rim": ["layer", 3, Vector2(-303, 24), "morning_hodag"],
	"dried": ["layer", 3, Vector2(-40, 360), "morning_hodag"],
	"shore": ["layer", 4, Vector2(-30, 185), "morning_hodag"],
	"boulder": ["rule", "mossy_rocks_crags", Vector2(-250, 150), "morning_hodag"],
	"boulders": ["rule", "mossy_rocks", Vector2(-330, 200), "morning_hodag"],
	"slab": ["rule", "mossy_rocks_slabs", Vector2(-250, 150), "morning_hodag"],
	"hummock": ["rule", "pool_hummocks", Vector2(-300, 0), "morning_hodag"],
	"hummock_near": ["clear", "pool_hummocks", Vector2(-350, -80), "morning_hodag"],
	"boulder_near": ["clear", "mossy_rocks", Vector2(-250, 150), "morning_hodag"],
	"nest": ["rule", "stream_nests", Vector2(-60, 425), "morning_hodag"],
}


func _ready() -> void:
	var out_dir := "user://shots"
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		out_dir = args[0]
	DirAccess.make_dir_recursive_absolute(out_dir)
	var camera := Camera3D.new()
	camera.far = 4000.0
	add_child(camera)
	camera.current = true
	var world: StillmereWorld = (
		load("res://src/levels/stillmere/stillmere_world.tscn").instantiate()
	)
	world.with_player = false
	if args.size() > 2:
		world.ground_plate = ""
		world.dressing_path = args[2]
	world.show_poi_labels = true
	add_child(world)
	await get_tree().process_frame
	# The comfort preset screen opens on a first launch: it covers every shot and pauses the game,
	# and a paused terrain stays coarse, centred on the origin, far from the camera.
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	await get_tree().process_frame
	var cycle := world.get_node_or_null("DayNightCycle") as DayNightCycle
	if cycle != null:
		cycle.day_minutes = 0.0  # the hour of each view stays the one of its light
	var wanted := args[1].split(",") if args.size() > 1 else PackedStringArray(VIEWS.keys())
	for view_name in wanted:
		if not VIEWS.has(view_name):
			await _close_view(view_name, world, camera, out_dir)
			continue
		var view: Array = VIEWS[view_name]
		camera.fov = view[2]
		var env: Environment = (world.get_node("WorldEnvironment") as WorldEnvironment).environment
		world.apply_preset(view[3])
		env.fog_enabled = view_name != "top"
		camera.global_position = view[0]
		camera.look_at(view[1], Vector3.FORWARD if view_name == "top" else Vector3.UP)
		for i in 10:
			await get_tree().process_frame
		var image := get_viewport().get_texture().get_image()
		image.save_png("%s/%s.png" % [out_dir, view_name])
		print("saved ", view_name)
	get_tree().quit()


func _close_view(
	view_name: String, world: StillmereWorld, camera: Camera3D, out_dir: String
) -> void:
	var eye: Vector3
	var target: Vector3
	var light: String
	if CLOSE.has(view_name):
		var view: Array = CLOSE[view_name]
		eye = Vector3(view[0].x, view[0].z, view[0].y)
		target = Vector3(view[1].x, view[1].z, view[1].y)
		light = view[2]
	else:
		var view: Array = FIND[view_name]
		var near: Vector2 = view[2]
		var spot := near
		if view[0] == "layer":
			spot = _layer_spot(world, view[1], near)
		else:
			spot = _rule_spot(world, view[1], near, view[0] == "clear")
		light = view[3]
		# From the higher side, or the camera would stand in the pool.
		var best := -INF
		var away: float = {"layer": 4.2, "rule": 5.0, "clear": 4.6}[view[0]]
		if view_name == "hummock_near":
			away = 2.6
		for i in 12:
			var way := Vector2.from_angle(TAU * i / 12.0) * away
			var high := world.height_at(spot.x + way.x, spot.y + way.y)
			if high > best and high < 3.0 + world.height_at(spot.x, spot.y):
				best = high
				eye = Vector3(spot.x + way.x, 1.8, spot.y + way.y)
		target = Vector3(spot.x, 0.3, spot.y)
		print(view_name, " at ", spot)
	eye.y += maxf(world.height_at(eye.x, eye.z), 0.0)
	target.y += maxf(world.height_at(target.x, target.z), 0.0)
	camera.fov = 60.0
	world.apply_preset(light)
	camera.global_position = eye
	camera.look_at(target)
	# The terrain follows the camera in the physics step.
	for i in 4:
		await get_tree().physics_frame
	for i in 3:
		await get_tree().process_frame
	for ring in world.ground.grass:
		ring.finish()
	for i in 3:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out_dir, view_name])
	print("saved ", view_name)


## The vertex nearest to `near` with the wanted layer all around it.
func _layer_spot(world: StillmereWorld, layer: int, near: Vector2) -> Vector2:
	var best := near
	var least := INF
	for x in range(-90, 91):
		for z in range(-90, 91):
			var at := near + Vector2(x, z)
			var away := Vector2(x, z).length()
			if away >= least:
				continue
			var full := true
			for step: Vector2 in [
				Vector2.ZERO, Vector2.RIGHT, Vector2.LEFT, Vector2.UP, Vector2.DOWN
			]:
				var spot := Vector3(at.x + step.x, 0.0, at.y + step.y)
				full = (
					full
					and not world.terrain.data.get_control_auto(spot)
					and world.terrain.data.get_control_overlay_id(spot) == layer
					and world.terrain.data.get_control_blend(spot) > 0.7
				)
			if full:
				least = away
				best = at
	return best


## The place of the rule nearest to `near`; when `clear`, the one with most room around it within
## 150 m, so that no bush hides it.
func _rule_spot(world: StillmereWorld, rule: String, near: Vector2, clear := false) -> Vector2:
	var places := PackedVector2Array()
	var others := PackedVector2Array()
	for part in world.dressing.get_children():
		var multi: MultiMesh = part.multimesh if part is MultiMeshInstance3D else null
		if multi == null:
			continue
		var mine: bool = part.get_meta("rule_id", "") == rule
		for i in multi.instance_count:
			var at: Vector3 = part.position + multi.get_instance_transform(i).origin
			var flat := Vector2(at.x, at.z)
			if mine:
				places.append(flat)
			elif clear and flat.distance_to(near) < 160.0:
				others.append(flat)
	var best := near
	var least := INF
	for place in places:
		var away := place.distance_to(near)
		if clear:
			if away > 150.0:
				continue
			away = -6.0
			for other in others:
				away = maxf(away, -place.distance_to(other))
		if away < least:
			least = away
			best = place
	return best
