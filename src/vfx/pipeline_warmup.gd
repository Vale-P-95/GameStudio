extends Node
## Draws every effect the game creates while playing once, as soon as the first 3D camera
## exists, so its pipelines compile behind a short black screen and not in the middle of a fight
## (autoload "PipelineWarmup", see docs/tech/salto-grafico-godot-4.7.md, section 1).
##
## The samples stay in the tree, hidden and switched off: Godot drops a generated shader when
## its last material goes away, and would compile it again the next time.

## Frames the samples are drawn for.
const FRAMES := 4
## Frames waited after the camera appears, so the world has finished building itself.
const SETTLE_FRAMES := 2
const AHEAD := 3.0
const INTERIOR_SHAFT := "/interior_shaft.tres"
const AMBIENT_SCENES: Array[String] = [
	"res://src/vfx/fireflies.tscn",
	"res://src/vfx/falling_leaves.tscn",
	"res://src/vfx/drifting_fog.tscn",
]

var _waited := 0
var _samples: Node3D


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	# No renderer, nothing to compile.
	set_process(DisplayServer.get_name() != "headless")


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	_waited += 1
	if _waited < SETTLE_FRAMES:
		return
	set_process(false)
	warm_up(camera)


## Shows the samples in front of `camera` for a few frames, then puts them away.
func warm_up(camera: Camera3D) -> void:
	var cover := _make_cover()
	add_child(cover)
	_samples = build_samples(get_tree().root)
	add_child(_samples)
	_samples.global_position = camera.global_transform * Vector3(0.0, -0.3, -AHEAD)
	# Interiors turn SSAO on mid-game: draw with it once, so those pipelines exist too.
	var env := _environment_of(camera)
	var had_ssao := env != null and env.ssao_enabled
	if env != null:
		env.ssao_enabled = true
	for i in FRAMES:
		await get_tree().process_frame
	if env != null:
		env.ssao_enabled = had_ssao
	_samples.visible = false
	_samples.process_mode = Node.PROCESS_MODE_DISABLED
	cover.queue_free()


## The hidden samples, or null before the warm-up.
func samples() -> Node3D:
	return _samples


static func _environment_of(camera: Camera3D) -> Environment:
	if camera.environment != null:
		return camera.environment
	return camera.get_world_3d().environment


## One drawable of each effect. `world` is searched for the combat particle pools, for the creature
## meshes that can take a sling stain and for who carries a snare. Only looks are built: nothing
## here joins a gameplay group or listens to events.
static func build_samples(world: Node) -> Node3D:
	var holder := Node3D.new()
	holder.name = "WarmupSamples"
	_add_fire(holder)
	_add_ambient(holder)
	_add_clouds(holder)
	if snare_carried(world):
		_add_snare(holder)
	_add_ground_marks(holder)
	_add_weather(holder)
	_add_interior(holder)
	_add_combat(holder, world)
	return holder


static func _add_fire(holder: Node3D) -> void:
	var fire := HearthFire.new()
	fire.name = "Hearth"
	holder.add_child(fire)


## Smoke of the chimneys, insects, leaves, fog, dust, lamps and the ink of the fairy ring.
static func _add_ambient(holder: Node3D) -> void:
	var chimney := ChimneySmoke.new()
	chimney.name = "ChimneySmoke"
	holder.add_child(chimney)
	for path: String in AMBIENT_SCENES:
		holder.add_child((load(path) as PackedScene).instantiate())
	var dust := SkidDust.burst(Vector3.FORWARD)
	dust.name = "SkidDust"
	dust.one_shot = false
	holder.add_child(dust)
	var lamps: Array[Dictionary] = [
		LampGlow.lamp(Vector3.ZERO, Color.WHITE, Vector2.ONE * 0.1, 1, true, true)
	]
	holder.add_child(LampGlow.create(lamps))
	holder.add_child(
		LandLife.make_flock(
			{"model": "songbird_fly", "count": 1, "ring": [1, 1], "lap_seconds": 60}
		)
	)
	var grain := {"count": 2, "colors": ["#ffffff"], "size": [0.1, 0.1], "swarm": [0.5, 0.5]}
	holder.add_child(LandLife.make_motes(grain))
	holder.add_child(InkSparks.create(2, {}, func(_at: Vector3) -> float: return 0.0))


static func _add_clouds(holder: Node3D) -> void:
	var smoke_tool := QuickToolData.new()
	smoke_tool.radius = 0.5
	_take_looks(holder, SmokeCloud.create(smoke_tool), "Smoke")
	_take_looks(holder, FeverCloud.create(0.5, 1.0, 0.0), "Fever")
	var ripple := (load(WaterRipple.SCENE_PATH) as PackedScene).instantiate()
	ripple.set_script(null)
	ripple.name = "Ripple"
	holder.add_child(ripple)


## True if a player in `world` has a snare in the belt. Its look wears the village kit of the Hollow
## Plains, 26 MB of video memory for as long as the game runs: not for who cannot lay one.
static func snare_carried(world: Node) -> bool:
	for wren: Player in world.find_children("*", "Player", true, false):
		for tool in wren.stats.quick_tools:
			if tool.kind == QuickToolData.Kind.SNARE:
				return true
	return false


static func _add_snare(holder: Node3D) -> void:
	var rope := QuickToolData.new()
	rope.radius = 0.5
	# The snare's look is a kit piece: it builds its meshes when it enters the tree.
	var snare := Snare.create(rope)
	var loop := snare.get_child(0)
	snare.remove_child(loop)
	loop.name = "Snare1"
	holder.add_child(loop)
	snare.free()


static func _add_ground_marks(holder: Node3D) -> void:
	var sweep := LowSweepMark.new()
	var ink := ShaderMaterial.new()
	ink.shader = LowSweepMark.SHADER
	sweep._material = ink
	var ring := MeshInstance3D.new()
	ring.name = "Sweep"
	ring.mesh = sweep._ring(0.5, 1.0)
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.add_child(ring)
	sweep.free()

	var hazard := HumbabaHazard.new()
	hazard.shape = HumbabaHazard.Shape.DISC
	hazard.size = 0.5
	hazard._build_mesh()
	_take_looks(holder, hazard, "Hazard")

	var smear := ShaderMaterial.new()
	smear.shader = CreatureMark.SMEAR_SHADER
	_add_mesh(holder, "Smear", PlaneMesh.new(), smear)


static func _add_weather(holder: Node3D) -> void:
	var drops := RainWeather._make_drops()
	drops.name = "Rain"
	holder.add_child(drops)
	var wet := RainWeather._make_wet_pass()
	wet.name = "Wet"
	holder.add_child(wet)


static func _add_interior(holder: Node3D) -> void:
	var room := InteriorRoom.new()
	room.dust_motes = 8
	room._add_dust({"size": [1.0, 1.0, 1.0]})
	for child in room.get_children():
		room.remove_child(child)
		holder.add_child(child)
	room.free()
	var shaft := load(InteriorRoom.ASSET_DIR + INTERIOR_SHAFT) as Material
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for corner: Vector3 in [Vector3.ZERO, Vector3.RIGHT, Vector3.UP]:
		tool.set_color(Color.RED)
		tool.set_uv(Vector2(corner.x, corner.y))
		tool.add_vertex(corner)
	tool.generate_normals()
	_add_mesh(holder, "Shaft", tool.commit(), shaft)


static func _add_combat(holder: Node3D, world: Node) -> void:
	var trail := ShaderMaterial.new()
	trail.shader = WeaponTrail.SHADER
	var ribbon := ImmediateMesh.new()
	ribbon.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for corner: Vector3 in [Vector3.ZERO, Vector3.RIGHT, Vector3.UP]:
		ribbon.surface_set_color(Color.WHITE)
		ribbon.surface_set_uv(Vector2(corner.x, corner.y))
		ribbon.surface_add_vertex(corner)
	ribbon.surface_end()
	_add_mesh(holder, "Trail", ribbon, trail)

	# The stain is an extra pass over a creature's own mesh: same mesh, same pipeline.
	var stain := ShaderMaterial.new()
	stain.shader = CreatureMark.STAIN_SHADER
	# Bodies with pose memory wear the variant that swings with them.
	var living_stain := ShaderMaterial.new()
	living_stain.shader = CreatureMark.STAIN_LIVING_SHADER
	var stained := {}
	for node in world.find_children("*", "MeshInstance3D", true, false):
		var body := node as MeshInstance3D
		if body.skin == null or body.mesh == null or stained.has(body.mesh):
			continue
		stained[body.mesh] = true
		var copy := _add_mesh(holder, "Stain%d" % stained.size(), body.mesh, null)
		copy.material_overlay = living_stain if LivingMesh.is_mapped(body.mesh) else stain

	var bursts := 0
	for node in world.find_children("*", "", true, false):
		if not node is CombatFeedback:
			continue
		for child in node.get_children():
			var pool := child as GPUParticles3D
			if pool == null:
				continue
			var burst := pool.duplicate() as GPUParticles3D
			bursts += 1
			burst.name = "Burst%d" % bursts
			burst.one_shot = false
			burst.emitting = true
			holder.add_child(burst)


static func _add_mesh(
	holder: Node3D, label: String, mesh: Mesh, material: Material
) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.name = label
	instance.mesh = mesh
	instance.material_override = material
	holder.add_child(instance)
	return instance


## Moves the meshes and particles of an effect that was never in the tree into `holder`, then frees
## it, so none of its gameplay runs.
static func _take_looks(holder: Node3D, effect: Node, label: String) -> void:
	var count := 0
	var looks := effect.find_children("*", "GeometryInstance3D", true, false)
	for node in looks:
		node.get_parent().remove_child(node)
		node.owner = null
		count += 1
		node.name = "%s%d" % [label, count]
		holder.add_child(node)
	effect.free()


static func _make_cover() -> CanvasLayer:
	var layer := CanvasLayer.new()
	layer.layer = 127
	var black := ColorRect.new()
	black.color = Color.BLACK
	black.mouse_filter = Control.MOUSE_FILTER_IGNORE
	black.set_anchors_preset(Control.PRESET_FULL_RECT)
	layer.add_child(black)
	return layer
