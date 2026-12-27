## Pictures of the small shadows of the sun (`ContactShadows`) on a little scene: grass, stones,
## a fence, Wren, a wall whose shade must not be darkened twice.
##
## Usage (needs a display, or xvfb-run):
##   godot --path . --resolution 1280x720 res://tools/godot/contact_shadows_shots.tscn -- \
##     out=<dir> [views=feet,stones,fence,meadow,shade] [suns=high,low,back] [modes=off,on]
##     [msaa=0|2] [scale=1.0] [film=<frames>] [set=steps:32,reach:0.4]
## `map` among the modes saves the map itself. Prints the readings of each view.
extends Node3D

const GRASS := preload("res://assets/art/shaders/storybook_grass.gdshader")
const WREN := "res://assets/art/3d/characters/wren/char_wren_v01.glb"
const FENCE := "res://assets/art/3d/environments/hollow_plains/fence_a/fence_a.glb"
const ROCKS := "res://assets/art/3d/environments/rocks/"
## View: eye, point looked at, field of view.
const VIEWS := {
	"feet": [Vector3(0.9, 0.75, 2.6), Vector3(0.0, 0.25, 0.0), 40.0],
	"stones": [Vector3(4.6, 0.9, 2.4), Vector3(3.2, 0.1, 0.2), 45.0],
	"fence": [Vector3(-2.2, 1.3, 2.6), Vector3(-3.6, 0.4, -0.6), 50.0],
	"meadow": [Vector3(0.6, 1.7, 5.4), Vector3(-0.2, 0.7, 0.0), 60.0],
	"shade": [Vector3(7.4, 1.5, -8.6), Vector3(6.2, 0.3, -4.6), 50.0],
}
## Sun: height and heading in degrees, energy.
const SUNS := {"high": [58.0, 35.0, 1.5], "low": [13.0, 62.0, 1.3], "back": [22.0, 172.0, 1.3]}
const STONE := Color(0.66, 0.60, 0.54)
## Plain painted surface with the light of the ground of the lands.
const PLAIN := """shader_type spatial;
uniform vec3 paint : source_color = vec3(1.0);
uniform sampler2D picture : source_color, hint_default_white;
uniform float glow = 0.0;
uniform vec3 ground_shadow : source_color = vec3(0.60, 0.56, 0.74);
uniform vec3 ground_mid : source_color = vec3(0.98, 0.95, 0.90);
uniform vec3 ground_light = vec3(1.36, 1.27, 1.10);

void fragment() {
	ALBEDO = paint * texture(picture, UV).rgb;
	ROUGHNESS = 0.95;
	EMISSION = paint * glow;
}

void light() {
	float lit = clamp(dot(NORMAL, LIGHT) * 0.72 + 0.28, 0.0, 1.0) * ATTENUATION;
	float t1 = smoothstep(0.08, 0.34, lit);
	float t2 = smoothstep(0.46, 0.82, lit);
	vec3 tone = mix(mix(ground_shadow, ground_mid, t1), ground_light, t2);
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * (1.0 / PI);
}
"""

var _plain := Shader.new()
var _camera := Camera3D.new()
var _sun := DirectionalLight3D.new()
var _land := WorldEnvironment.new()
var _effect := ContactShadows.new()
var _asked := {
	"out": "/tmp/contact",
	"views": "feet,stones,fence,meadow,shade",
	"suns": "high,low",
	"modes": "off,on",
	"msaa": "0",
	"scale": "1.0",
	"film": "0",
	"set": "",
	"grass": "1.0",
}


func _ready() -> void:
	for argument in OS.get_cmdline_user_args():
		var parts := argument.split("=", true, 1)
		_asked[parts[0]] = parts[1]
	DirAccess.make_dir_recursive_absolute(_asked["out"])
	_plain.code = ContactShadows.with_shade(PLAIN)
	get_viewport().msaa_3d = int(_asked["msaa"]) as Viewport.MSAA
	get_viewport().scaling_3d_scale = float(_asked["scale"])
	RenderingServer.directional_shadow_atlas_set_size(4096, true)
	_build()
	_effect.sun = _sun
	for pair: String in String(_asked["set"]).split(",", false):
		_effect.set(pair.get_slice(":", 0), float(pair.get_slice(":", 1)))
	# The first frames only build the pipelines; the first launch also opens its own page.
	await _frames(8)
	for page in get_tree().root.find_children("*", "PresetScreen", true, false):
		page.queue_free()
	get_tree().paused = false
	if int(_asked["film"]) > 0:
		await _film(int(_asked["film"]))
	else:
		await _stills()
	get_tree().quit()


func _stills() -> void:
	# The same instant of the wind in every picture.
	Engine.time_scale = 0.0
	for sun: String in String(_asked["suns"]).split(","):
		_set_sun(sun)
		for view: String in String(_asked["views"]).split(","):
			_set_view(view)
			for mode: String in String(_asked["modes"]).split(","):
				ContactShadows.apply(_land, null if mode == "off" else _effect)
				var path := "%s/%s_%s_%s.png" % [_asked["out"], view, sun, mode]
				if mode == "map":
					await _frames(4)
					map_picture(_effect).save_png(path)
					print("%s %s: %s" % [view, sun, readings()])
				else:
					(await _shot(5)).save_png(path)


## The camera walks along the meadow while the grass moves; once for every sun.
func _film(count: int) -> void:
	var mode: String = String(_asked["modes"]).get_slice(",", 0)
	ContactShadows.apply(_land, null if mode == "off" else _effect)
	var suns := String(_asked["suns"]).split(",")
	for i in count:
		var t := float(i) / count * suns.size()
		_set_sun(suns[int(t)])
		var along := fposmod(t, 1.0)
		_camera.fov = 50.0
		_camera.position = Vector3(2.6 - 3.4 * along, 1.15, 3.6)
		_camera.look_at(Vector3(1.2 - 2.6 * along, 0.25, 0.0))
		(await _shot(4 if i == 0 else 1)).save_png("%s/%s_%04d.png" % [_asked["out"], mode, i])


func _shot(wait: int) -> Image:
	await _frames(wait)
	return get_viewport().get_texture().get_image()


func _frames(count: int) -> void:
	for i in count:
		await get_tree().process_frame
		await RenderingServer.frame_post_draw


## The map of the last frame as a grey picture. Slow: for tools only.
static func map_picture(effect: ContactShadows) -> Image:
	var rd := RenderingServer.get_rendering_device()
	var size := effect.map_size()
	return Image.create_from_data(
		size.x, size.y, false, Image.FORMAT_L8, rd.texture_get_data(effect.map(), 0)
	)


## Pixels, groups and readings of the depth per pixel for the view of now.
func readings() -> String:
	var size := _effect.map_size()
	var lens := _camera.get_camera_projection()
	lens.y = -lens.y  # as the engine draws, first row at the top
	var sunward := _camera.global_basis.inverse() * _sun.global_basis.z
	var groups := 0
	var blocks := ContactShadows.blocks_of(lens, sunward, size)
	for block in blocks:
		groups += int(block["lines"])
	var pixels := float(size.x * size.y)
	var reads := groups * 2.0 * (ContactShadows.GROUP + _effect.steps)
	return (
		"%d dispatches, %d groups, %.2f pixels done per pixel, %.2f readings per pixel at most"
		% [blocks.size(), groups, groups * 64.0 / pixels, reads / pixels]
	)


func _set_sun(which: String) -> void:
	var spec: Array = SUNS[which]
	_sun.rotation_degrees = Vector3(-spec[0], spec[1], 0.0)
	_sun.light_energy = spec[2]


func _set_view(which: String) -> void:
	var spec: Array = VIEWS[which]
	_camera.fov = spec[2]
	_camera.position = spec[0]
	_camera.look_at(spec[1])


func _build() -> void:
	var air := Environment.new()
	air.background_mode = Environment.BG_COLOR
	air.background_color = Color(0.72, 0.80, 0.90)
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color(0.75, 0.78, 0.95)
	air.ambient_light_energy = 0.45
	air.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_land.environment = air
	add_child(_land)
	# As in the lands: four cascades over 140 m.
	_sun.shadow_enabled = true
	_sun.directional_shadow_max_distance = 140.0
	_sun.directional_shadow_split_1 = 0.07
	_sun.directional_shadow_split_2 = 0.18
	_sun.directional_shadow_split_3 = 0.45
	_sun.shadow_normal_bias = 1.6
	add_child(_sun)
	_camera.far = 1000.0
	add_child(_camera)
	_camera.current = true
	var ground := PlaneMesh.new()
	ground.size = Vector2(160.0, 160.0)
	_add_mesh(ground, Vector3.ZERO, Color(0.55, 0.47, 0.30))
	_add_model(WREN, Vector3.ZERO, 0.5)
	for i in 3:
		_add_model(FENCE, Vector3(-6.6 + 3.0 * i, 0.0, -1.2), 0.0)
	_add_model(ROCKS + "rock_field_a_LOD0.glb", Vector3(3.0, 0.0, 0.2), 0.4, STONE)
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	for i in 26:
		var pebble := SphereMesh.new()
		var wide := rng.randf_range(0.03, 0.11)
		pebble.radius = wide
		pebble.height = wide * 1.2
		pebble.radial_segments = 12
		pebble.rings = 6
		var at := Vector3(rng.randf_range(1.8, 4.6), wide * 0.35, rng.randf_range(0.4, 1.9))
		_add_mesh(pebble, at, STONE)
	# A wall: its shade is as dark as shade goes, whatever stands in it.
	var wall := BoxMesh.new()
	wall.size = Vector3(5.0, 3.0, 0.3)
	_add_mesh(wall, Vector3(6.6, 1.5, -3.4), Color(0.70, 0.62, 0.52))
	for i in 5:
		var post := CylinderMesh.new()
		post.top_radius = 0.04
		post.bottom_radius = 0.05
		post.height = 0.5
		_add_mesh(post, Vector3(4.2 + i, 0.25, -5.4), Color(0.5, 0.36, 0.25))
	var lamp := _add_mesh(SphereMesh.new(), Vector3(8.6, 0.12, -4.4), Color(1.0, 0.6, 0.2))
	lamp.scale = Vector3.ONE * 0.25
	(lamp.material_override as ShaderMaterial).set_shader_parameter("glow", 3.0)
	_grow(rng)


func _grow(rng: RandomNumberGenerator) -> void:
	var shader := Shader.new()
	shader.code = ContactShadows.with_shade(GRASS.code)
	var blades := ShaderMaterial.new()
	blades.shader = shader
	blades.set_shader_parameter("contact_strength", float(_asked["grass"]))
	blades.set_shader_parameter("thins_out", 0.0)
	var kind: String = GrassMeshes.KINDS.keys()[0]
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = true
	many.mesh = GrassMeshes.patch(kind)
	var places: Array[Transform3D] = []
	for i in 900:
		var at := Vector3(rng.randf_range(-16.0, 8.0), 0.0, rng.randf_range(-26.0, 3.0))
		# Bare earth around the stones and in the shade of the wall, thin grass around Wren.
		if at.x > 1.6 and at.z > -7.0:
			continue
		if Vector2(at.x, at.z).length() < 0.9:
			continue
		places.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU), at))
	many.instance_count = places.size()
	for i in places.size():
		many.set_instance_transform(i, places[i])
		many.set_instance_custom_data(i, Color(0.5, 0.5, 0.5, 0.5))
	var meadow := MultiMeshInstance3D.new()
	meadow.multimesh = many
	meadow.material_override = blades
	# In the game the blades are not in the shadow map either.
	meadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(meadow)


func _add_mesh(mesh: Mesh, at: Vector3, paint: Color) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.position = at
	node.material_override = _painted(paint, null)
	add_child(node)
	return node


func _add_model(path: String, at: Vector3, turn: float, tint := Color.WHITE) -> void:
	var model := (load(path) as PackedScene).instantiate() as Node3D
	model.position = at
	model.rotation.y = turn
	add_child(model)
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			var own := part.get_active_material(i) as BaseMaterial3D
			if own != null:
				var colour := own.albedo_color * tint
				part.set_surface_override_material(i, _painted(colour, own.albedo_texture))


func _painted(paint: Color, picture: Texture2D) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = _plain
	material.set_shader_parameter("paint", paint)
	if picture != null:
		material.set_shader_parameter("picture", picture)
	return material
