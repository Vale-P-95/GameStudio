# PROTOTYPE - NOT FOR PRODUCTION
## Test scene of the small things. Keys: M on and off, V ground truth, C contact darkening,
## 1-3 the three views, arrows walk along the path. Run with `-- prove=...` it makes the evidence
## (see prove/prove.gd).
extends Node3D

const EYE_FOV := 65.0
const WALK_SPEED := 1.6

var luogo: LuogoProva
var minuteria: Minuteria
var camera := Camera3D.new()
var sole := DirectionalLight3D.new()
var ambiente := WorldEnvironment.new()
var manichino := MeshInstance3D.new()


func _ready() -> void:
	_add_light()
	luogo = LuogoProva.new()
	add_child(luogo)
	camera.fov = EYE_FOV
	camera.near = 0.05
	camera.far = 200.0
	add_child(camera)
	camera.make_current()
	_add_dummy()
	minuteria = Minuteria.new()
	for argument in OS.get_cmdline_user_args():
		if argument.begins_with("spazio="):
			minuteria.spazio = float(argument.get_slice("=", 1))
	minuteria.altezza = ImageTexture.create_from_image(luogo.height)
	minuteria.maschera = ImageTexture.create_from_image(luogo.mask)
	minuteria.angolo = LuogoProva.CORNER
	minuteria.passo = LuogoProva.TEXEL
	minuteria.ambiente = ambiente
	minuteria.sole = sole
	add_child(minuteria)
	luogo.ground.set_shader_parameter(&"open_sky", minuteria.cielo_aperto)
	luogo.ground.set_shader_parameter(&"litter_map", minuteria.deposito)
	minuteria.tavolozza.applica(luogo.ground)
	luogo.ground.set_shader_parameter(&"thinning", minuteria.diradamento)
	accendi(true)
	vista("occhi")
	for argument in OS.get_cmdline_user_args():
		if argument.begins_with("prove="):
			var proof: Node = load("res://prove/prove.gd").new()
			proof.set("what", argument.get_slice("=", 1))
			proof.set("main", self)
			add_child(proof)


func accendi(on: bool) -> void:
	minuteria.accendi(on)
	luogo.ground.set_shader_parameter(&"small_on", 1.0 if on else 0.0)


## Puts the camera at one of the three views, `ahead` metres further along the path.
func vista(which: String, ahead := 0.0) -> void:
	var z := 1.8 - ahead
	var here := Vector2(LuogoProva.path_x(z), z)
	var there := Vector2(LuogoProva.path_x(z - 5.0), z - 5.0)
	manichino.visible = which == "terza"
	match which:
		"occhi":
			camera.position = Vector3(here.x, luogo.at(here) + 1.6, here.y)
			camera.look_at(Vector3(there.x, luogo.at(there) + 0.15, there.y))
		"basso":
			here += Vector2(0.95, -0.6)
			camera.position = Vector3(here.x, luogo.at(here) + 0.5, here.y)
			camera.look_at(Vector3(there.x + 1.6, luogo.at(here) - 0.15, there.y + 1.6))
		"terza":
			var hero := Vector2(LuogoProva.path_x(z - 4.0), z - 4.0)
			manichino.position = Vector3(hero.x, luogo.at(hero) + 0.84, hero.y)
			camera.position = Vector3(here.x, luogo.at(hero) + 2.0, here.y)
			camera.look_at(manichino.position + Vector3(0.25, 0.1, 0))


func _process(delta: float) -> void:
	var walk := Input.get_axis(&"ui_down", &"ui_up")
	if walk != 0.0:
		camera.position += camera.basis * Vector3(0, 0, -walk * WALK_SPEED * delta)
		var p := Vector2(camera.position.x, camera.position.z).clampf(-30.0, 30.0)
		camera.position.y = luogo.at(p) + 1.6
	camera.rotate_y(-Input.get_axis(&"ui_left", &"ui_right") * delta)


func _unhandled_key_input(event: InputEvent) -> void:
	if not event.is_pressed() or event.is_echo():
		return
	match (event as InputEventKey).keycode:
		KEY_M:
			accendi(not minuteria.visible)
		KEY_V:
			minuteria.verita = not minuteria.verita
		KEY_C:
			minuteria.ombra_contatto = not minuteria.ombra_contatto
		KEY_1:
			vista("occhi")
		KEY_2:
			vista("basso")
		KEY_3:
			vista("terza")


func _add_light() -> void:
	sole.light_color = Color(1.0, 0.90, 0.74)
	sole.light_energy = 1.45
	sole.shadow_enabled = true
	sole.directional_shadow_max_distance = 60.0
	sole.directional_shadow_split_1 = 0.07
	sole.directional_shadow_split_2 = 0.18
	sole.directional_shadow_split_3 = 0.45
	sole.light_angular_distance = 0.4
	sole.shadow_normal_bias = 1.0
	sole.shadow_bias = 0.03
	sole.rotation_degrees = Vector3(-36, -118, 0)
	add_child(sole)
	var world := Environment.new()
	world.background_mode = Environment.BG_COLOR
	world.background_color = Color(0.72, 0.75, 0.70)
	world.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.ambient_light_color = Color(0.62, 0.68, 0.76)
	world.ambient_light_energy = 0.6
	world.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	world.fog_enabled = true
	world.fog_light_color = Color(0.76, 0.76, 0.68)
	world.fog_density = 0.009
	ambiente.environment = world
	add_child(ambiente)


func _add_dummy() -> void:
	var body := CapsuleMesh.new()
	body.radius = 0.23
	body.height = 1.68
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(0.36, 0.42, 0.40)
	body.material = paint
	manichino.mesh = body
	add_child(manichino)
