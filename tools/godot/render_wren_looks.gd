## Renders presentation shots of Wren in several looks (coat + weapon).
##
## Usage (needs a display; in a container wrap with xvfb-run):
##   godot --path . res://tools/godot/render_wren_looks.tscn -- <out_dir>
## Writes wren_look_<n>.png (1200x1500) to <out_dir>, one per entry in LOOKS,
## then quits. Each look is a coat, the weapon's part ids and grafts.
extends Node

const BODY := "res://assets/art/3d/characters/wren/char_wren_v01.glb"
const PARTS := "res://src/resources/weapons/parts/%s.tres"
const GRAFTS := "res://src/resources/weapons/grafts/%s.tres"
const OUTFITS := "res://src/resources/equipment/outfits/outfit_%s.tres"
const SIZE := Vector2i(1200, 1500)
const LOOKS := [
	{
		"name": "apprentice",
		"outfit": "default",
		"family": "pole",
		"parts": ["head_iron_cap", "haft_ash_pole", "binding_waxed_cord"],
		"grafts": [],
		"yaw": 25.0,
	},
	{
		"name": "marsh",
		"outfit": "water",
		"family": "pole",
		"parts": ["head_billhook", "haft_oak_pole", "binding_tarred_hemp"],
		"grafts": ["graft_beeswax"],
		"yaw": 15.0,
	},
	{
		"name": "fever",
		"outfit": "fever",
		"family": "twin",
		"parts": ["head_binder_awl", "haft_bone_grip", "binding_sinew_twist"],
		"grafts": ["graft_pike_tooth"],
		"yaw": 30.0,
	},
	{
		"name": "cold",
		"outfit": "cold",
		"family": "maul",
		"parts": ["head_binder_mallet", "haft_short_oak", "binding_iron_bands"],
		"grafts": ["graft_ox_horn"],
		"yaw": 30.0,
	},
	{
		"name": "hunter",
		"outfit": "default",
		"family": "crossbow",
		"parts": ["head_hunting_bolt", "haft_hunting_stock", "binding_leather_wrap"],
		"grafts": ["graft_heron_feather"],
		"yaw": 35.0,
	},
	{
		"name": "boatman",
		"outfit": "water",
		"family": "hook",
		"parts": ["head_harpoon", "haft_hemp_rope", "binding_waxed_cord"],
		"grafts": ["graft_tarantasio_scale"],
		"yaw": 20.0,
	},
]

var _viewport: SubViewport
var _turntable: Node3D
var _rig: EquipmentRig
var _anim: AnimationPlayer


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out_dir := args[0] if args.size() > 0 else "user://looks"
	DirAccess.make_dir_recursive_absolute(out_dir)
	_build_stage()
	for i in LOOKS.size():
		_dress(LOOKS[i])
		for _frame in 8:
			await RenderingServer.frame_post_draw
		var path := "%s/wren_look_%d_%s.png" % [out_dir, i + 1, LOOKS[i].name]
		_viewport.get_texture().get_image().save_png(path)
		print("wrote ", path)
	get_tree().quit()


func _build_stage() -> void:
	_viewport = SubViewport.new()
	_viewport.size = SIZE
	_viewport.own_world_3d = true
	_viewport.msaa_3d = Viewport.MSAA_4X
	_viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_viewport)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = UiPalette.PAPER
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(1.0, 0.95, 0.88)
	env.environment.ambient_light_energy = 0.55
	env.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_viewport.add_child(env)
	var key := DirectionalLight3D.new()
	key.rotation_degrees = Vector3(-35, 35, 0)
	key.light_energy = 1.4
	key.shadow_enabled = true
	_viewport.add_child(key)
	var rim := DirectionalLight3D.new()
	rim.rotation_degrees = Vector3(-20, 200, 0)
	rim.light_energy = 0.6
	rim.light_color = Color(1.0, 0.85, 0.65)
	_viewport.add_child(rim)
	var camera := Camera3D.new()
	camera.fov = 30.0
	camera.position = Vector3(0, 1.05, 4.0)
	_viewport.add_child(camera)
	camera.look_at(Vector3(0, 0.95, 0))
	_turntable = Node3D.new()
	_viewport.add_child(_turntable)
	var body := (load(BODY) as PackedScene).instantiate() as Node3D
	_turntable.add_child(body)
	var players := body.find_children("*", "AnimationPlayer", true, false)
	if not players.is_empty():
		_anim = players[0] as AnimationPlayer
		_anim.play(&"Idle")
		_anim.seek(0.4, true)
		_anim.pause()
	_rig = EquipmentRig.new()
	_rig.skeleton = body.find_children("*", "Skeleton3D", true, false)[0]
	var hand := Node3D.new()
	_rig.slot(&"DEF-hand.R").add_child(hand)
	_rig.hand_mount = hand
	add_child(_rig)


func _dress(look: Dictionary) -> void:
	_rig.apply_outfit(load(OUTFITS % look.outfit))
	var family := WeaponFamily.new()
	family.id = StringName(look.family)
	var weapon := Weapon.new()
	weapon.display_name = look.name
	weapon.family = family
	weapon.head = load(PARTS % look.parts[0])
	weapon.haft = load(PARTS % look.parts[1])
	weapon.binding = load(PARTS % look.parts[2])
	for id: String in look.grafts:
		weapon.grafts.append(load(GRAFTS % id))
	# Right-hand fist grip (mirror of the off hand), posed in the family's grip idle.
	var grip: Transform3D = _rig.off_hand_offset
	grip.origin.x = -grip.origin.x
	_rig.hand_mount.transform = grip
	var idle := PlayerAnimator.idle_clip(family.id, &"Idle")
	if _anim != null and _anim.has_animation(idle):
		_anim.play(idle)
		_anim.seek(0.4, true)
		_anim.pause()
	_rig.show_weapons(weapon, [], null)
	_turntable.rotation_degrees.y = look.yaw
