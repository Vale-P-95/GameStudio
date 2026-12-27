## Sky, water, low mist and light shafts of the open lands (decision of 21/12/2026 in the
## thread on water, sky and clouds; design/art/stillmere-bibbia-visiva.md section 7).
## Painted shaders only: no volumetric fog, no SSR, no planar reflection, as the art
## direction asks for the GTX 1660 Super budget. Values come from the light preset and from
## the `atmosphere` block of the land's preset file, so each land tunes its own look.
class_name StorybookAtmosphere
extends RefCounted

const SKY_SHADER := preload("res://assets/art/shaders/storybook_sky.gdshader")
const WATER_SHADER := preload("res://assets/art/shaders/storybook_water.gdshader")
## The same water without its mirror: with it in view the engine copies no screen.
const WATER_PLAIN := preload("res://assets/art/shaders/storybook_water_plain.gdshader")
const MIST_SHADER := preload("res://assets/art/shaders/storybook_mist.gdshader")
const SHAFT_SHADER := preload("res://assets/art/shaders/storybook_light_shaft.gdshader")

## Sky colours from the visual bible after the colour pass (section 1b).
const DEFAULT_SKY_TOP := Color("#8FB4CC")
const DEFAULT_SKY_HORIZON := Color("#F2E3BF")
## Water of the bible (section 7): lake, ford and the Sink.
const WATER_KINDS := {
	"lake": {"deep": "#1C3236", "shallow": "#31504A", "foam": "#DDE8E2", "fade": 1.5},
	"ford": {"deep": "#7C9A92", "shallow": "#9AB8B0", "foam": "#E4ECE6", "fade": 2.5},
	"sink": {"deep": "#3E4A3C", "shallow": "#4A5040", "foam": "#B5A845", "fade": 0.8},
	"river": {"deep": "#3F5A52", "shallow": "#7E9C8E", "foam": "#DCE6DE", "fade": 0.35},
}
## The lake of Stillmere: clear over the shallows; waves that lean to the eye keep it dark.
const LAKE_LOOK := {
	"deep_color": Color("#1B4A46"),
	"shallow_color": Color("#468072"),
	"alpha_shallow": 0.6,
	"shore_fade": 1.1,
	"wave_strength": 0.16,
	"swell_lean": 0.28,
}


## Sky values for a light preset. A preset may set `sky_top`, `sky_horizon`, `ground`,
## `cloud_coverage` and `cloud_light`; what it leaves out is derived from its fog and
## ambient colours, so every preset of every land gets a sky that matches its light.
static func sky_values(preset: Dictionary) -> Dictionary:
	var fog := Color(preset.get("fog_color", "#BCD2DC"))
	var ambient := Color(preset.get("ambient_color", "#C9D3CE"))
	var light := Color(preset.get("light_color", "#FFE9C4"))
	var top: Color = (
		Color(preset["sky_top"]) if preset.has("sky_top") else ambient.lerp(DEFAULT_SKY_TOP, 0.35)
	)
	var horizon: Color = (
		Color(preset["sky_horizon"])
		if preset.has("sky_horizon")
		else fog.lerp(DEFAULT_SKY_HORIZON, 0.3).lightened(0.08)
	)
	var cloud_light: Color = (
		Color(preset["cloud_light"]) if preset.has("cloud_light") else horizon.lerp(light, 0.35)
	)
	return {
		"sky_top_color": top,
		"sky_horizon_color": horizon,
		# Also the light that the ground throws back up, in a land that asks for `sky_light`.
		"ground_color": Color(preset["ground"]) if preset.has("ground") else fog.darkened(0.25),
		"sun_glow_color": light,
		"cloud_light_color": cloud_light.lightened(0.06),
		"cloud_shade_color":
		(
			Color(preset["cloud_shade"])
			if preset.has("cloud_shade")
			else top.lerp(fog, 0.5).darkened(0.12)
		),
		"cloud_coverage": float(preset.get("cloud_coverage", 0.5)),
		# Below 0.7 the pale horizon band gets thinner and the blue comes down to eye level.
		"horizon_curve": float(preset.get("horizon_curve", 0.7)),
	}


## A Sky using the painted sky shader. Radiance at 64 px updated over several frames: the
## clouds move only in the visible sky, not in the reflections.
static func make_sky() -> Sky:
	var material := ShaderMaterial.new()
	material.shader = SKY_SHADER
	material.set_shader_parameter("cloud_noise", _noise_texture(512, 4.0, 4, 11, false))
	var sky := Sky.new()
	sky.sky_material = material
	sky.radiance_size = Sky.RADIANCE_SIZE_64
	sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	return sky


## Sets the sky shader to the values of a preset. Does nothing when the sky is not painted.
static func apply_sky(sky: Sky, preset: Dictionary) -> void:
	if sky == null or not sky.sky_material is ShaderMaterial:
		return
	var material := sky.sky_material as ShaderMaterial
	var values := sky_values(preset)
	for key: String in values:
		material.set_shader_parameter(key, values[key])


## Water material of one kind of WATER_KINDS ("lake" when the kind is unknown).
static func make_water_material(kind: String = "lake") -> ShaderMaterial:
	var spec: Dictionary = WATER_KINDS.get(kind, WATER_KINDS["lake"])
	var material := ShaderMaterial.new()
	material.shader = WATER_SHADER
	material.set_shader_parameter("deep_color", Color(spec["deep"]))
	material.set_shader_parameter("shallow_color", Color(spec["shallow"]))
	material.set_shader_parameter("foam_color", Color(spec["foam"]))
	material.set_shader_parameter("depth_fade", float(spec["fade"]))
	material.set_shader_parameter("normal_a", _noise_texture(256, 6.0, 3, 21, true))
	material.set_shader_parameter("normal_b", _noise_texture(256, 9.0, 2, 37, true))
	if kind == "river":
		material.set_shader_parameter("foam_distance", 0.12)
		material.set_shader_parameter("wave_dir_a", Vector2(0.05, 0.02))
	return material


## Takes the mirror off a water: one whose strength is 0 would still ask for a copy of the screen.
static func drop_mirror(water: ShaderMaterial) -> void:
	water.shader = WATER_PLAIN
	water.set_shader_parameter("reflection_strength", 0.0)


## A ReflectionProbe rendered once at start: the water near it reflects houses and boats
## without a second camera. `extents` is the half size of the box in metres.
static func make_reflection_probe(at: Vector3, extents: Vector3) -> ReflectionProbe:
	var probe := ReflectionProbe.new()
	probe.name = "WaterReflection"
	probe.update_mode = ReflectionProbe.UPDATE_ONCE
	probe.size = extents * 2.0
	# A wide blend: at the default 1 m the box showed as a straight edge across the lake.
	probe.blend_distance = 30.0
	probe.position = at
	probe.max_distance = 400.0
	probe.ambient_mode = ReflectionProbe.AMBIENT_DISABLED
	probe.enable_shadows = false
	return probe


## One reflection probe per {"at": [x, y, z], "extents": [x, y, z]} entry.
static func build_probes(parent: Node3D, specs: Array) -> void:
	for spec: Dictionary in specs:
		var at: Array = spec["at"]
		var ext: Array = spec["extents"]
		parent.add_child(
			make_reflection_probe(Vector3(at[0], at[1], at[2]), Vector3(ext[0], ext[1], ext[2]))
		)


## Mist cards from a preset-file block {"size": [w, h], "color": "#...", "opacity": a}.
static func build_mist_spec(parent: Node3D, points: PackedVector3Array, spec: Dictionary) -> Node3D:
	var size: Array = spec.get("size", [30.0, 6.0])
	return build_mist(
		parent,
		points,
		Vector2(size[0], size[1]),
		Color(spec.get("color", "#C9D4CF")),
		float(spec.get("opacity", 0.45))
	)


## Upright mist cards at the given positions, each `size` wide and tall (m).
static func build_mist(
	parent: Node3D, points: PackedVector3Array, size: Vector2, color: Color, opacity: float
) -> Node3D:
	var root := Node3D.new()
	root.name = "Mist"
	parent.add_child(root)
	var material := ShaderMaterial.new()
	material.shader = MIST_SHADER
	material.set_shader_parameter("mist_color", color)
	material.set_shader_parameter("opacity", opacity)
	material.set_shader_parameter("mist_noise", _noise_texture(256, 3.0, 3, 53, false))
	var quad := QuadMesh.new()
	quad.size = size
	quad.center_offset = Vector3(0.0, size.y * 0.5, 0.0)
	for i in points.size():
		var card := MeshInstance3D.new()
		card.name = "Card%d" % i
		card.mesh = quad
		card.material_override = material
		card.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		card.position = points[i]
		# Cards only matter in the middle distance: hide the far ones entirely.
		card.visibility_range_end = 260.0
		card.visibility_range_end_margin = 40.0
		card.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		root.add_child(card)
	return root


## `count` points scattered evenly over an ellipse {"c": [x, z], "a": rx, "b": rz}, with
## their height from `height_of(x, z)`. The same seed always gives the same points.
static func ellipse_points(
	ellipse: Dictionary, count: int, rng_seed: int, height_of: Callable
) -> PackedVector3Array:
	var centre: Array = ellipse["c"]
	var rng := RandomNumberGenerator.new()
	rng.seed = rng_seed
	var points := PackedVector3Array()
	for i in count:
		var angle := rng.randf() * TAU
		var radius := sqrt(rng.randf_range(0.15, 1.0))
		var x := float(centre[0]) + cos(angle) * float(ellipse["a"]) * radius
		var z := float(centre[1]) + sin(angle) * float(ellipse["b"]) * radius
		points.append(Vector3(x, height_of.call(x, z), z))
	return points


## Light shafts standing on the given ground points and leaning along `light_dir`, the
## direction the light travels (from the sky toward the ground).
static func build_light_shafts(
	parent: Node3D, points: PackedVector3Array, light_dir: Vector3, height: float, color: Color
) -> Node3D:
	var root := Node3D.new()
	root.name = "LightShafts"
	parent.add_child(root)
	var material := ShaderMaterial.new()
	material.shader = SHAFT_SHADER
	material.set_shader_parameter("shaft_color", color)
	material.set_shader_parameter("shaft_noise", _noise_texture(128, 8.0, 2, 71, false))
	var axis := -light_dir.normalized()
	if axis.y < 0.3:
		axis = Vector3(axis.x, 0.3, axis.z).normalized()
	for i in points.size():
		var cone := CylinderMesh.new()
		cone.top_radius = 0.55 + float(i % 3) * 0.45
		cone.bottom_radius = cone.top_radius * 1.8
		cone.height = height
		cone.cap_top = false
		cone.cap_bottom = false
		cone.radial_segments = 12
		cone.rings = 1
		var shaft := MeshInstance3D.new()
		shaft.name = "Shaft%d" % i
		shaft.mesh = cone
		shaft.material_override = material
		shaft.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		shaft.visibility_range_end = 220.0
		shaft.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		shaft.visibility_range_end_margin = 30.0
		# The cylinder's axis is +Y: point it at the sun and stand it on the ground point.
		shaft.basis = _basis_from_up(axis)
		shaft.position = points[i] + axis * height * 0.5
		root.add_child(shaft)
	return root


static func _basis_from_up(up: Vector3) -> Basis:
	var side := up.cross(Vector3.FORWARD)
	if side.length() < 0.01:
		side = up.cross(Vector3.RIGHT)
	side = side.normalized()
	return Basis(side, up, side.cross(up).normalized())


## Seamless noise baked on the spot (no NoiseTexture2D worker thread, so the first frame
## already has it and every run gives the same picture).
static func _noise_texture(
	size: int, frequency_scale: float, octaves: int, noise_seed: int, as_normal: bool
) -> ImageTexture:
	var noise := FastNoiseLite.new()
	noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	noise.seed = noise_seed
	noise.frequency = frequency_scale / float(size)
	noise.fractal_octaves = octaves
	var image := noise.get_seamless_image(size, size, false, false, 0.5, true)
	image.convert(Image.FORMAT_RGBA8)
	if as_normal:
		image.bump_map_to_normal_map(4.0)
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)
