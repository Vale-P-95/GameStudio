## Takes close-up evidence shots of scattered dressing pieces at the eye height of the player.
##
## Usage: godot --path . --rendering-driver opengl3 \
##   res://tools/godot/dressing_closeups.tscn -- <out_dir> <cedar_deep|stillmere>
## Writes one `<rule id>.png` per rule that has a mesh, looking at its first instance.
extends Node

const WORLDS := {
	"cedar_deep": "res://src/levels/cedar_deep/cedar_deep_world.tscn",
	"stillmere": "res://src/levels/stillmere/stillmere_world.tscn",
}
const RULES := {
	"cedar_deep": ["cedars", "rocks", "dead_snags", "fallen_logs"],
	"stillmere": ["woods_trees", "driftwood", "rocks"],
}
const EYE_HEIGHT := 1.7
## Instances farther than this from the centre are on the border ridge and are skipped.
const PLAY_AREA := 420.0
const DISTANCE := 7.0
## How far above its base each rule's piece is looked at, in metres (default 2).
const LOOK_HEIGHT := {"driftwood": 0.3, "fallen_logs": 0.7, "rocks": 0.7, "dead_snags": 4.0}
const NEAR_RULES := ["driftwood", "fallen_logs", "rocks"]


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out_dir: String = args[0] if args.size() > 0 else "user://shots"
	var land: String = args[1] if args.size() > 1 else "cedar_deep"
	DirAccess.make_dir_recursive_absolute(out_dir)
	var camera := Camera3D.new()
	camera.far = 2000.0
	camera.fov = 70.0
	add_child(camera)
	camera.current = true
	var world: Node3D = load(WORLDS[land]).instantiate()
	world.set("with_player", false)
	add_child(world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	for rule_id: String in RULES[land]:
		var found := get_tree().root.find_children(rule_id, "MultiMeshInstance3D", true, false)
		if found.is_empty():
			print("no rule ", rule_id)
			continue
		var multi := (found[0] as MultiMeshInstance3D).multimesh
		var at := _flattest_instance(multi, world)
		var dist := DISTANCE * (0.5 if rule_id in NEAR_RULES else 1.0)
		var eye := at + Vector3(dist, 0.0, dist)
		eye.y = world.call("height_at", eye.x, eye.z) + EYE_HEIGHT
		camera.global_position = eye
		camera.look_at(at + Vector3.UP * float(LOOK_HEIGHT.get(rule_id, 2.0)), Vector3.UP)
		for i in 30:
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out_dir, rule_id])
		print("saved ", rule_id)
	get_tree().quit()


## Origin of the instance (out of the first 300) that stands on the flattest ground, so a
## close-up is not blocked by the slope in front of the camera.
func _flattest_instance(multi: MultiMesh, world: Node3D) -> Vector3:
	var best := multi.get_instance_transform(0).origin
	var best_slope := INF
	for i in mini(multi.instance_count, 600):
		var origin := multi.get_instance_transform(i).origin
		if absf(origin.x) > PLAY_AREA or absf(origin.z) > PLAY_AREA:
			continue
		var h: float = world.call("height_at", origin.x, origin.z)
		var slope := (
			absf(float(world.call("height_at", origin.x + DISTANCE, origin.z)) - h)
			+ absf(float(world.call("height_at", origin.x, origin.z + DISTANCE)) - h)
			+ absf(float(world.call("height_at", origin.x + 3.0, origin.z + 3.0)) - h)
		)
		if slope < best_slope:
			best_slope = slope
			best = origin
	print("instance at ", best, " slope ", best_slope)
	return best
