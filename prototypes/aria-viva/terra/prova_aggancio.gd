## The hook tried on the test valley dressed up as a land of the game: on, off, and everything back
## in its place. It draws, so it needs a screen or xvfb. Exit code 1 = wrong.
## Usage: SIZE=480x270 ./scatto.sh terra/prova_aggancio.gd -- [view] [hour] [frames] [land]
## `land` stillmere or narrows: the valley with a lake, to try the open water and what lives on it.
extends SceneTree

const Living := preload("attach.gd")
const Valle := preload("../comune/valle.gd")
const REGION := 256

var _wrong := 0


class FakeLayout:
	extends RefCounted
	var data := {"river": {"pts": [[-14.0, -200.0], [-14.0, 200.0]]}}

	var level := NAN

	func has_water() -> bool:
		return not is_nan(level)

	func water_level() -> float:
		return level


class FakeData:
	extends RefCounted
	var regions: Array = []

	func get_regions_active() -> Array:
		return regions


class FakeRegion:
	extends RefCounted
	var location := Vector2i.ZERO
	var height_map: Image


class FakeTerrain:
	extends Node3D
	var data := FakeData.new()
	var region_size := REGION
	var vertex_spacing := 1.0


class FakeClock:
	extends Node
	var time_of_day := 7.0


class FakeWorld:
	extends Node3D
	var lighting_path := "res://x/cedar_deep_light_presets.json"
	var layout := FakeLayout.new()
	var terrain := FakeTerrain.new()
	var sun: DirectionalLight3D
	var environment: Environment
	var shadow_map_size := 2048
	var high_quality := true


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var view := args[0] if args.size() > 0 else "valle"
	var frames := int(args[2]) if args.size() > 2 else 12
	var world := FakeWorld.new()
	root.add_child(world)
	var land := Valle.build(world, view)
	Valle.look(land, view)
	world.sun = land.sun
	world.environment = (land.world as WorldEnvironment).environment
	world.environment.fog_enabled = true
	world.environment.fog_density = 0.004
	RenderingServer.directional_shadow_atlas_set_size(world.shadow_map_size, true)
	_make_ground(world)
	if args.size() > 3:
		_make_lake(world, args[3])
	var shafts := Node3D.new()
	shafts.name = "LightShafts"
	world.add_child(shafts)
	var clock := FakeClock.new()
	clock.name = "DayNightCycle"
	clock.set_process(false)
	clock.time_of_day = float(args[1]) if args.size() > 1 else 7.0
	world.add_child(clock)
	var before := _state(world)
	var today := await _shot("oggi", 3)
	var air: Node = Living.apply(world)
	_check(air != null, "the air comes on")
	if air != null:
		_check(Living.apply(world) == air, "asking twice gives the same one")
		while not air.call("is_on"):
			await process_frame
		_check(not shafts.visible, "the painted shafts are off")
		_check(not world.environment.fog_enabled, "the plain fog is off")
		world.environment.fog_enabled = true
		await process_frame
		await process_frame
		_check(not world.environment.fog_enabled, "and a preset cannot bring it back")
		var living := await _shot("aria", frames)
		_check(_distance(today, living) > 0.004, "the air is seen")
		print("flusso: ", air.get("flow") != null)
		if args.size() > 3:
			_check(not air.get("effect").get("_broken"), "the passes compile")
			_check(
				(air.get("effect").get("_covered") as RID).is_valid(), "the air stops on the water"
			)
			_check(air.get("flow").get("_breath") != null, "the water breathes")
		await _with_portrait()
		await _in_a_room(world, air)
		var ground: Node = air.get("ground")
		ground.call("picture", false).save_png(_folder().path_join("prova_quote.png"))
	Living.remove(world)
	await process_frame
	_check(_state(world) == before, "everything is back:\n%s\n%s" % [before, _state(world)])
	var after := await _shot("ritorno", 4)
	var left := _distance(today, after)
	_check(left < 0.002, "the picture is the one of before (%.5f)" % left)
	print("prova aggancio: %s" % ("tutto giusto" if _wrong == 0 else "%d errori" % _wrong))
	quit(1 if _wrong > 0 else 0)


## A portrait with a world and a sun of its own, as in the wardrobe: it draws its shadows in the
## same map of the engine. The air of the land must not change.
func _with_portrait() -> void:
	# The fog moves by itself: how much it does in as many frames is the measure.
	var first := await _shot("senza_ritratto", 1)
	var alone := await _shot("senza_ritratto", 12)
	var usual := _distance(first, alone)
	var portrait := SubViewport.new()
	portrait.own_world_3d = true
	portrait.size = Vector2i(128, 128)
	portrait.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var eye := Camera3D.new()
	eye.position = Vector3(0.0, 0.0, 3.0)
	portrait.add_child(eye)
	var lamp := DirectionalLight3D.new()
	lamp.shadow_enabled = true
	lamp.rotation_degrees = Vector3(-40.0, 120.0, 0.0)
	portrait.add_child(lamp)
	var body := MeshInstance3D.new()
	body.mesh = BoxMesh.new()
	portrait.add_child(body)
	root.add_child(portrait)
	var beside := await _shot("ritratto", 12)
	var away := _distance(alone, beside)
	_check(
		away < usual * 1.5 + 0.0005,
		"a portrait beside does not disturb the air (%.5f, alone %.5f)" % [away, usual]
	)
	print("ritratto: %.5f, da sola %.5f" % [away, usual])
	portrait.queue_free()


## A room swaps the environment of the land: the air is off inside and back at the door.
func _in_a_room(world: FakeWorld, air: Node) -> void:
	var holder := world.find_children("*", "WorldEnvironment", true, false)[0] as WorldEnvironment
	holder.environment = Environment.new()
	await process_frame
	await process_frame
	var effect := air.get("effect") as CompositorEffect
	_check(not effect.enabled, "in a room the air is off")
	holder.environment = world.environment
	await process_frame
	await process_frame
	_check(effect.enabled, "and back outside it is on")


func _make_ground(world: FakeWorld) -> void:
	for j in range(-1, 1):
		for i in range(-1, 1):
			var heights := PackedFloat32Array()
			for z in REGION:
				for x in REGION:
					heights.append(Valle.height(i * REGION + x, j * REGION + z))
			var region := FakeRegion.new()
			region.location = Vector2i(i, j)
			region.height_map = Image.create_from_data(
				REGION, REGION, false, Image.FORMAT_RF, heights.to_byte_array()
			)
			world.terrain.data.regions.append(region)
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Valle.HOUSE_SIZE
	shape.shape = box
	shape.position = Vector3(0.0, Valle.height(0.0, 0.0) + box.size.y * 0.5, 0.0)
	body.add_child(shape)
	world.add_child(body)


func _make_lake(world: FakeWorld, land: String) -> void:
	world.lighting_path = "res://x/%s_light_presets.json" % land
	world.layout.level = Valle.height(0.0, 0.0) - 1.0
	var water := MeshInstance3D.new()
	water.name = "Water"
	var plane := PlaneMesh.new()
	plane.size = Vector2(800.0, 800.0)
	water.mesh = plane
	var look := StandardMaterial3D.new()
	look.albedo_color = Color(0.1, 0.25, 0.3, 0.7)
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	water.material_override = look
	water.position.y = world.layout.level
	world.add_child(water)


func _state(world: FakeWorld) -> Dictionary:
	var out := {}
	for key: StringName in Living.KEPT:
		out[key] = world.environment.get(key)
	out["shafts"] = (world.get_node(^"LightShafts") as Node3D).visible
	out["shadow"] = ProjectSettings.get_setting(Living.SHADOW_SETTING)
	out["children"] = world.get_child_count()
	return out


func _folder() -> String:
	return (get_script() as Script).resource_path.get_base_dir().path_join("out")


func _shot(tag: String, frames: int) -> Image:
	for i in frames:
		await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(_folder()))
	image.save_png(_folder().path_join("prova_%s.png" % tag))
	return image


## Mean difference of brightness between two pictures (0-1).
func _distance(a: Image, b: Image) -> float:
	var sum := 0.0
	var count := 0
	for y in range(0, a.get_height(), 4):
		for x in range(0, a.get_width(), 4):
			sum += absf(a.get_pixel(x, y).get_luminance() - b.get_pixel(x, y).get_luminance())
			count += 1
	return sum / count


func _check(right: bool, what: String) -> void:
	if not right:
		_wrong += 1
		printerr("SBAGLIATO: ", what)
