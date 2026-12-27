## PROTOTYPE - NOT FOR PRODUCTION
## Test bench of the ground. Arguments (key=value) after `--`:
##   way=plain|t3d|ring   cam=game|low|side   out=<name>   sun=low|high
##   step=0.015625 half=80 grids=6   march=6   horizon=1   gain=1   wire=1   view=2 (clay) or 6 (reads / 20)
##   stones=river_cobbles|granite_setts   dx=8 (metres to the side of the path)   at=118 (z)
##   still=1 (with walk: the camera stays, only the ring moves: what changes is a flaw)
##   crack=14 (from that many metres above, flat colours: green or magenta pixels are holes)
##   walk=60 (frames of 5 cm, saves frame differences)   cast=1   levels=1 (S1 mesh)
extends Node3D

const Banco := preload("res://comune/banco.gd")
const Land := preload("land.gd")
const Ring := preload("ring.gd")
const PLAIN := preload("plain.gdshader")
const OUT := "res://uscita/suolo/"

var args := {
	"way": "ring", "cam": "game", "out": "prova", "sun": "low", "step": "0.015625", "half": "64",
	"grids": "6", "march": "6", "horizon": "1", "gain": "1", "wire": "0", "view": "0",
	"walk": "0", "cast": "0", "at": "118", "fade": "1", "stride": "0.05",
	"still": "0", "crack": "0", "stones": "river_cobbles", "dx": "0"
}
var land := Land.new()
var ring: Ring
var plain := ShaderMaterial.new()
var camera := Camera3D.new()
var terrain: Node3D
var _placed := false


func _ready() -> void:
	for word in OS.get_cmdline_user_args():
		args[word.get_slice("=", 0)] = word.get_slice("=", 1)
	if args["wire"] == "1":
		RenderingServer.set_debug_generate_wireframes(true)
	var began := Time.get_ticks_msec()
	land.names[2] = str(args["stones"])
	land.build()
	Banco.light(self, Banco.SUN_LOW if args["sun"] == "low" else Banco.SUN_HIGH)
	add_child(camera)
	camera.fov = 65.0
	camera.near = 0.05
	camera.make_current()
	get_viewport().anisotropic_filtering_level = Viewport.ANISOTROPY_4X
	if args["way"] == "t3d":
		terrain = load("res://suolo/t3d.gd").new()
		add_child(terrain)
		terrain.build(land, args, camera)
	else:
		_build_plain()
		if args["way"] == "ring":
			_build_ring()
	if args["crack"] != "0":
		_show_cracks()
	if args["view"] == "6":
		for child in get_children():
			if child is WorldEnvironment:
				child.environment.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	print("suolo: built in ", Time.get_ticks_msec() - began, " ms")
	if args["wire"] == "1":
		get_viewport().debug_draw = Viewport.DEBUG_DRAW_WIREFRAME
	await _run()
	get_tree().quit()


func _run() -> void:
	var z := float(args["at"])
	place(z)
	if args["way"] == "t3d":
		for i in 6:
			await get_tree().process_frame
	var path: String = ProjectSettings.globalize_path(OUT) + str(args["out"])
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var frames := int(args["walk"])
	if frames == 0:
		await Banco.shoot(self, path + ".png")
		_count()
		return
	DirAccess.make_dir_recursive_absolute(path)
	for i in frames:
		place(z - i * float(args["stride"]))
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%03d.png" % [path, i])
	_count()


## Hero on the path at `z`; the camera stands behind her.
func place(z: float) -> void:
	var hero := Vector2(Land.path_x(z) + float(args["dx"]), z)
	var eye := Vector2(hero.x + 0.5, z + 4.3)
	var up := 2.2
	var look := Vector3(hero.x, land.height_at(hero.x, hero.y) + 0.5, hero.y - 0.6)
	if args["cam"] == "low":
		eye = Vector2(hero.x + 0.6, z + 1.6)
		up = 0.32
		look = Vector3(hero.x - 0.6, land.height_at(eye.x, eye.y) + 0.36, z - 3.0)
	elif args["cam"] == "side":
		eye = Vector2(hero.x + 1.9, z + 1.3)
		up = 0.9
		look = Vector3(hero.x, land.height_at(hero.x, hero.y), hero.y - 0.3)
	if args["crack"] != "0":
		camera.look_at_from_position(
			Vector3(hero.x, land.height_at(hero.x, hero.y) + float(args["crack"]), hero.y), look * Vector3(1, 0, 1)
			+ Vector3(0, land.height_at(hero.x, hero.y), 0.601), Vector3.FORWARD
		)
	elif args["still"] == "0" or not _placed:
		camera.look_at_from_position(
			Vector3(eye.x, land.height_at(eye.x, eye.y) + up, eye.y), look, Vector3.UP
		)
	_placed = true
	if ring:
		ring.follow(hero, land.height_at(hero.x, hero.y))
		plain.set_shader_parameter("ring_box", ring.border(hero))
	plain.set_shader_parameter("target", hero)
	if terrain:
		terrain.follow(Vector3(hero.x, land.height_at(hero.x, hero.y), hero.y))


func _show_cracks() -> void:
	args["view"] = "4"
	ring.material.set_shader_parameter("view_mode", 4)
	plain.set_shader_parameter("view_mode", 5)
	for child in get_children():
		if child is WorldEnvironment:
			child.environment.background_mode = Environment.BG_COLOR
			child.environment.background_color = Color.MAGENTA
			child.environment.tonemap_mode = Environment.TONE_MAPPER_LINEAR


func _build_plain() -> void:
	plain.shader = PLAIN
	_feed(plain)
	plain.set_shader_parameter("march_steps", 0)
	if args["way"] == "plain":
		plain.set_shader_parameter("horizon_on", args["horizon"] == "2")
	var grid := PlaneMesh.new()
	grid.size = Vector2(Land.SIZE - 1, Land.SIZE - 1)
	grid.subdivide_width = Land.SIZE - 2
	grid.subdivide_depth = Land.SIZE - 2
	grid.center_offset = Vector3((Land.SIZE - 1) * 0.5, 0.0, (Land.SIZE - 1) * 0.5)
	var node := MeshInstance3D.new()
	node.mesh = grid
	node.material_override = plain
	node.custom_aabb = AABB(Vector3.ZERO, Vector3(Land.SIZE, 30.0, Land.SIZE))
	add_child(node)


func _build_ring() -> void:
	ring = Ring.new()
	add_child(ring)
	ring.build(float(args["step"]), int(args["half"]), int(args["grids"]))
	_feed(ring.material)
	var far := ring.reach()
	var fade := Vector2(minf(far * 0.6, 18.0), minf(far - 3.0, 27.0))
	for each: ShaderMaterial in [ring.material, plain]:
		each.set_shader_parameter("relief_fade", fade)
	ring.material.set_shader_parameter("march_steps", int(args["march"]))
	ring.material.set_shader_parameter("spare_steps", int(args.get("spare", "5")))
	ring.material.set_shader_parameter("margin", float(args.get("margin", "0.003")))
	print("suolo: ring of ", ring.triangles, " triangles, reach ", far, " m, fade ", fade)
	for child: MeshInstance3D in ring.get_children():
		if args["cast"] == "0":
			child.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _feed(m: ShaderMaterial) -> void:
	m.set_shader_parameter("height_map", land.height_map)
	m.set_shader_parameter("share_map", land.share_map)
	m.set_shader_parameter("colours", land.colours)
	m.set_shader_parameter("normals", land.normals)
	m.set_shader_parameter("reliefs", land.reliefs)
	m.set_shader_parameter("horizon0", land.horizon0)
	m.set_shader_parameter("horizon1", land.horizon1)
	m.set_shader_parameter("tile", Vector4(land.tile[0], land.tile[1], land.tile[2], land.tile[3]))
	m.set_shader_parameter("depth", Vector4(land.depth[0], land.depth[1], land.depth[2], land.depth[3]))
	m.set_shader_parameter("level", Vector4(Land.LEVEL[0], Land.LEVEL[1], Land.LEVEL[2], Land.LEVEL[3]))
	m.set_shader_parameter("horizon_on", args["horizon"] != "0")
	m.set_shader_parameter("relief_gain", float(args["gain"]))
	m.set_shader_parameter("view_mode", int(args["view"]))


func _count() -> void:
	var rid := get_viewport().get_viewport_rid()
	for kind: int in [
		RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,
		RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW
	]:
		print(
			"suolo: ", "camera" if kind == 0 else "shadow", " triangles ",
			RenderingServer.viewport_get_render_info(
				rid, kind, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME
			),
			" draws ",
			RenderingServer.viewport_get_render_info(
				rid, kind, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME
			)
		)
