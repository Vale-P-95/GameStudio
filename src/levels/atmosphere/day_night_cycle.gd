## Day and night of a land: a clock that moves the sun and the moon, and blends the light
## presets of the visual bible at their hours (sunrise, noon, sunset, night, stars). A story
## scene that applies a preset moves the clock to its hour; a weather preset (overcast,
## storm, the Sink) holds still until the next hour preset. Data: the `day_cycle` block of
## the land's preset file. Replaces the fixed light of D-032 (Valerio, 22/12/2026).
## Add it as a child of a land scene.
class_name DayNightCycle
extends Node

signal hour_changed(hour: int)
## Sun, ambient light, fog and sky of the hour have just been set: a land with a weather of its own
## changes them here, before whatever reads the light of the sky.
signal lit

## The far scenery of a land (`tools/art/sky/bake_range.py`): its light, then its colours.
const CIRRUS_SHEET := "res://assets/art/sky/cirrus.png"
const RANGE_LIGHT := "res://assets/art/sky/range_%s_light.png"
const RANGE_PAINT := "res://assets/art/sky/range_%s_paint.png"
## Degrees over the horizon where those pictures begin.
const RANGE_LOW := -1.5
## Where the clouds go in a land without a WindField.
const CALM_WIND := Vector2(0.95, 0.32)
## Hours when the sun crosses the horizon: late, so the sunset keys still have raking light.
const SUNRISE := 6.0
const SUNSET := 19.0
## Meta of the sun node: true while it stands for the moon.
const MOONLIT := &"moonlit"
## Colour of the ground for the light it sends up into the crowns, linear (`ground_light` of the
## land's `day_cycle` changes it), and share of the four pieces of sky in the ambient.
const GROUND_LIGHT := Vector3(0.45, 0.42, 0.27)
const SKY_SHARE := Vector4(0.30, 0.20, 0.20, 0.30)

## Real minutes of a full game day. 0 stops the clock.
@export var day_minutes := 24.0
## Seconds between two updates of the sky and light values.
@export var update_interval := 0.2
## Filmic exposure and white point of the land. The default white of 1.0 burnt Wren's skin
## in the morning light; these keep it (measured with the character thread).
## Exposure follows the sun: lower at noon, opened up at dawn, dusk and night so that the
## land stays readable (at a fixed 0.75 the lake and the forest floor were lost).
@export var exposure_high_sun := 0.9
@export var exposure_low_sun := 1.3
## Night has its own value, or the dark reads like day.
@export var exposure_night := 1.3
## Extra ambient fill when the sun is low (the forest floor went black).
@export var low_sun_fill := 1.25
@export var tonemap_white := 4.0
## Real shafts of light in the air (volumetric fog, Forward+ only): for strong PCs. Also
## switched on by the `--god-rays` user argument.
@export var god_rays := false
## Height of the noon sun (degrees).
@export var noon_elevation := 62.0
## Turns the whole path of the sun around the land (degrees): where it rises and sets.
@export var sun_turn := 0.0

var time_of_day := 8.0
var holding := false
## Game days gone by: each one has its own weather.
var day := 0
## Share of its energy that a lamp of the land keeps under a high sun (`lamp_day`).
var lamp_day := VillageLights.DAY_SHARE
var _keys: Array = []
var _hours: Dictionary = {}
var _world: Node
var _seen_preset := ""
var _wait := 0.0
var _last_hour := -1
var _probes: Array[Node] = []
var _shafts: ShaderMaterial
var _clouds: CloudShadows
## Added to the sky's coverage for the shadows on the ground only: an open land shows them.
var _shadow_clouds := 0.0
## How much darker than usual those shadows are, and they keep it under a low sun.
var _shadow_weight := 1.0
## The land's `day_cycle` block, for the parts of the sky that do not change with the hour.
var _cycle: Dictionary = {}
## The clouds that cross the sky of the land.
var _drift: CloudDrift
var _wind: WindField
## Glow of the fog toward the sun, when the day cycle asks for one.
var _sun_scatter := -1.0
## Where a land hangs its moon ("moon": azimuth from north, elevation, size of the disc,
## strength of its glint on the water).
## Empty: the night light keeps the sun's path, as it always did.
var _moon: Dictionary = {}
var _rain: RainWeather
var _rain_presets: Dictionary = {}
var _showers: Dictionary = {}
## How much the distance takes the colour of the sky; under 0 the preset's own value stays.
var _fog_aerial := -1.0
## A sun that climbs and sets as the true one does over a place: {"latitude", "tilt"} in degrees
## (sun_over()). Empty: the plain arc of light_at().
var _sun_path: Dictionary = {}
## Distance fog: {"begin", "end" (m), "strength"}. Empty keeps the exponential fog.
var _depth_fog: Dictionary = {}
var _mist: ShaderMaterial
## Share of the ambient that comes from the painted sky, by direction: what looks up takes the blue
## of the zenith, what looks down the `ground` colour of the hour. 0 is one flat colour everywhere.
var _sky_light := 0.0
## What the cascades were last fitted to (near, reach, spread, side of the map), and the width of
## the texel of the last one (m).
var _seen_view := Vector4.ZERO
var _texel := 0.0
## The colour grade of the land (`grade` of the day cycle); null leaves the picture as it is.
var _grade: LandGrade
## The change of light that is going on, if the story asked for one.
var _fade: LightFade
## What the water knows of the sun: direction and strength.
var _glint := Vector4.ZERO


func _ready() -> void:
	_world = get_parent()


func _process(delta: float) -> void:
	if _keys.is_empty() and not _load():
		return
	var preset: String = _world.get("current_preset")
	if preset != _seen_preset:
		_seen_preset = preset
		if _fade != null:
			_fade.restore()
		_rain.set_amount(float(_rain_presets.get(preset, 0.0)))
		jump_to(preset)
		# No sunbeams through a storm (weather presets hold the clock: apply() does not run).
		if _shafts != null and _rain_presets.has(preset):
			_shafts.set_shader_parameter("intensity", 0.0)
		_wait = 0.0
		if _fade != null:
			_fade.aim()
	elif not holding and day_minutes > 0.0 and not get_tree().paused:
		var next := time_of_day + delta * 24.0 / (day_minutes * 60.0)
		if next >= 24.0:
			day += 1
		time_of_day = fposmod(next, 24.0)
	_move_clouds(delta)
	_wait -= delta
	if _wait <= 0.0 and not holding:
		_wait = update_interval
		if _fade != null:
			_fade.restore()
		apply()
		if _fade != null:
			_fade.aim()
	elif not holding and _fade == null and _world.get("sun") != null:
		# Every frame: five turns a second are seen as five jerks of every shadow. While the light
		# fades the sun is in the hands of LightFade.
		_turn_sun(_world.get("sun"), _to_light())
	if _fade != null:
		_go_on_fading(delta)


## The light that is on now slides into the one that `change` sets, instead of giving way to it at
## once (LightFade).
func slide(change: Callable) -> void:
	_remember_light()
	change.call()
	if _fade != null:
		_fade.aim()
		_fade.show(0.0)


## Applies a preset to a land, sliding to it if the land has a clock. False for an unknown name.
static func slide_to(land: Node, preset: String) -> bool:
	var day := land.get_node_or_null(^"DayNightCycle") as DayNightCycle
	var lighting: StillmereLighting = land.get("lighting")
	if day == null or lighting == null or not lighting.presets.has(preset):
		return land.call("apply_preset", preset)
	day.slide(Callable(land, "apply_preset").bind(preset))
	return true


func _remember_light() -> void:
	var sun: DirectionalLight3D = _world.get("sun")
	var env: Environment = _world.get("environment")
	if _keys.is_empty() or sun == null or env == null:
		return
	var paints := {}
	if _shafts != null:
		paints[_shafts] = ["intensity"]
	if _mist != null:
		paints[_mist] = ["mist_color"]
	if _clouds != null:
		paints[_clouds.material_override] = ["strength", "cloud_coverage"]
	var others := {_rain: ["amount"]}
	var wind := _world.get_node_or_null("WindField") as WindField
	if wind != null:
		others[wind] = ["storm"]
	_fade = LightFade.new(sun, env, paints, others)
	# The scene often opens a talk, which stops the game: the light must arrive all the same.
	process_mode = Node.PROCESS_MODE_ALWAYS


func _go_on_fading(delta: float) -> void:
	var goes_on := _fade.show(delta)
	var glint := _glint
	if goes_on and _fade.has_cloud():
		# The moon of its own is told by a whole 1 (see apply).
		var shown := fmod(glint.w, 1.0) * LightFade.cloud(smoothstep(0.0, 1.0, _fade.share))
		glint.w = floorf(glint.w) + shown if shown > 0.0 else 0.0
	RenderingServer.global_shader_parameter_set(&"sun_glint", glint)
	_share_sky()
	if not goes_on:
		_fade = null
		process_mode = Node.PROCESS_MODE_INHERIT
		_refresh_probes()


## Moves the clock to the hour of a preset. A preset without an hour is weather: the clock
## holds and the light stays as the world applied it.
func jump_to(preset_name: String) -> void:
	if _hours.has(preset_name):
		time_of_day = float(_hours[preset_name])
		holding = false
		apply()
	else:
		holding = true
		_share_sky()


## The light preset whose hour is the closest to now; the one in force where the clock stands still.
func nearest_preset() -> String:
	var best := String(_world.get("current_preset"))
	if holding:
		return best
	var gap := INF
	for preset_name: String in _hours:
		var off := absf(float(_hours[preset_name]) - time_of_day)
		off = minf(off, 24.0 - off)
		if off < gap:
			gap = off
			best = preset_name
	return best


## Writes sun, environment, sky and effects for the current time.
func apply() -> void:
	var sun: DirectionalLight3D = _world.get("sun")
	var env: Environment = _world.get("environment")
	if sun == null or env == null or _keys.is_empty():
		return
	var wet := Showers.amount(day, time_of_day, _showers)
	var values := Showers.overcast(sample(_keys, time_of_day), wet)
	var light := _light_now()
	var night := night_amount(time_of_day)
	sun.light_color = values["light_color"]
	sun.light_energy = float(values["energy"]) * float(light["fade"])
	var to_light := _to_light()
	var moon_size := 1.0
	if not _moon.is_empty() and not is_day(time_of_day):
		moon_size = float(_moon.get("size", 1.0))
	sun.set_meta(MOONLIT, not _moon.is_empty() and not is_day(time_of_day))
	_turn_sun(sun, to_light)
	if env.sky != null and env.sky.sky_material is ShaderMaterial:
		(env.sky.sky_material as ShaderMaterial).set_shader_parameter("moon_size", moon_size)
	var glint := clampf(sun.light_energy, 0.0, 1.0) * (1.0 - 0.6 * night)
	if moon_size > 1.0:
		glint = float(_moon.get("glint", glint)) * float(light["fade"])
	glint = minf(glint, 0.99) * (1.0 - wet)
	if moon_size > 1.0 and glint > 0.0:
		glint += 1.0  # tells the water that this is a moon of its own
	_glint = Vector4(to_light.x, to_light.y, to_light.z, glint)
	RenderingServer.global_shader_parameter_set(&"sun_glint", _glint)
	var day_exposure := lerpf(exposure_low_sun, exposure_high_sun, shaft_strength(time_of_day))
	env.tonemap_exposure = lerpf(day_exposure, exposure_night, night)
	# A key of the hour may take more or less of its light from the sky than the land does.
	var from_sky := float(values.get("sky_light", _sky_light))
	env.ambient_light_source = (
		Environment.AMBIENT_SOURCE_SKY if from_sky > 0.0 else Environment.AMBIENT_SOURCE_COLOR
	)
	env.ambient_light_sky_contribution = from_sky
	env.ambient_light_color = values["ambient_color"]
	env.ambient_light_energy = (
		float(values["ambient_energy"]) * lerpf(low_sun_fill, 1.0, shaft_strength(time_of_day))
	)
	env.fog_light_color = values["fog_color"]
	env.fog_density = float(values["fog_density"])
	if not _depth_fog.is_empty():
		apply_depth_fog(env, _depth_fog, float(values["fog_density"]))
	if _fog_aerial >= 0.0:
		env.fog_aerial_perspective = _fog_aerial
	if _sun_scatter >= 0.0:
		env.fog_sun_scatter = _sun_scatter
	_apply_sky(env, values, night)
	lit.emit()
	_share_sky()
	if _grade != null:
		_grade.apply(env, 1.0 - night)
	_apply_effects(values)
	_light_rooms(sun)
	_apply_shower(wet)
	_apply_weather_light(
		env, shaft_strength(time_of_day), float(values.get("cloud_coverage", 0.45))
	)
	if int(time_of_day) != _last_hour:
		_last_hour = int(time_of_day)
		_refresh_probes()
		hour_changed.emit(_last_hour)


## Unit vector toward the light of this moment: the sun, or the moon where the land hangs it.
func _to_light() -> Vector3:
	if not _moon.is_empty() and not is_day(time_of_day):
		return moon_direction(_moon)
	var path: Vector3 = _light_now()["to_light"]
	return path.rotated(Vector3.UP, deg_to_rad(sun_turn))


func _light_now() -> Dictionary:
	if _sun_path.is_empty() or not is_day(time_of_day):
		return light_at(time_of_day, noon_elevation)
	return sun_over(time_of_day, float(_sun_path["latitude"]), float(_sun_path["tilt"]))


## Turns the sun without shaking the edges of the shadows around the camera (SteadySun).
func _turn_sun(sun: DirectionalLight3D, to_light: Vector3) -> void:
	var camera := sun.get_viewport().get_camera_3d() if sun.is_inside_tree() else null
	if camera == null or not sun.shadow_enabled:
		sun.basis = Basis.looking_at(-to_light, Vector3.UP)
		return
	_fit_shadows(sun, camera)
	sun.basis = SteadySun.turned(sun.basis, to_light, camera.global_position, _texel)


## The cascades end where SteadySun needs them, for what the camera takes in now.
func _fit_shadows(sun: DirectionalLight3D, camera: Camera3D) -> void:
	var reach := minf(sun.directional_shadow_max_distance, camera.far)
	var view := Vector4(camera.near, reach, SteadySun.spread_of(camera), SteadySun.map_side)
	if view.is_equal_approx(_seen_view):
		return
	_seen_view = view
	var ends := SteadySun.splits(view.x, view.y, view.z)
	sun.directional_shadow_split_1 = ends[0]
	sun.directional_shadow_split_2 = ends[1]
	sun.directional_shadow_split_3 = ends[2]
	_texel = SteadySun.texel_width(view.x, view.y, view.z)


## Haze that starts some way off and leaves the near ground clear. In this mode the density is
## how opaque the far end gets, so the density of the keys is scaled by `strength`.
static func apply_depth_fog(env: Environment, spec: Dictionary, density: float) -> void:
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_depth_begin = float(spec.get("begin", 30.0))
	env.fog_depth_end = float(spec.get("end", 400.0))
	env.fog_depth_curve = 1.0
	env.fog_density = clampf(density * float(spec.get("strength", 200.0)), 0.0, 0.92)


## Sun by day (east to west over the south), moon by night. `fade` goes to 0 at the horizon
## so the change between the two never pops; the light never goes under 6 degrees, which
## keeps the shadows stable.
static func light_at(hour: float, noon_degrees: float) -> Dictionary:
	var day := is_day(hour)
	var length := SUNSET - SUNRISE if day else 24.0 - (SUNSET - SUNRISE)
	var d := fposmod(hour - (SUNRISE if day else SUNSET), 24.0) / length
	var height := sin(PI * d)
	var elevation := maxf(deg_to_rad(noon_degrees) * height, deg_to_rad(11.0))
	var azimuth := PI * d
	var flat := Vector3(cos(azimuth), 0.0, 0.35 + sin(azimuth) * 0.65).normalized()
	var to_light := flat * cos(elevation) + Vector3.UP * sin(elevation)
	return {"to_light": to_light.normalized(), "fade": smoothstep(0.0, 0.06, height)}


## The same as light_at(), on the path of the true sun of a day of the year: `latitude` of the
## place and `tilt` of the
## sun over the equator (23.4 at midsummer), in degrees. Noon stands south (+Z); at
## midsummer in the north it rises in the north-east, climbs slowly and sets in the north-west. The
## hours of light stay those of the clock, whatever the length of the true day.
static func sun_over(hour: float, latitude: float, tilt: float) -> Dictionary:
	var place := deg_to_rad(latitude)
	var season := deg_to_rad(tilt)
	var half_day := acos(clampf(-tan(place) * tan(season), -1.0, 1.0))
	var share := clampf((hour - SUNRISE) / (SUNSET - SUNRISE), 0.0, 1.0)
	var turn := (share * 2.0 - 1.0) * half_day
	var up := sin(place) * sin(season) + cos(place) * cos(season) * cos(turn)
	var south := sin(place) * cos(season) * cos(turn) - cos(place) * sin(season)
	var to_light := Vector3(-cos(season) * sin(turn), up, south)
	# A light flat on the ground draws endless shadows: it stops a degree over the sea.
	to_light.y = maxf(up, sin(deg_to_rad(1.0)))
	return {"to_light": to_light.normalized(), "fade": smoothstep(0.0, sin(deg_to_rad(2.0)), up)}


## How high the sun stands (sine of it) for the light that a land calls its sun: under the sea
## while that light is the moon, however high the moon is. Lamps and fires ask this, never the
## height of the light itself.
static func sun_height(sun: Node3D) -> float:
	return -1.0 if sun.get_meta(MOONLIT, false) else sun.global_basis.z.y


static func is_day(hour: float) -> bool:
	return hour >= SUNRISE and hour < SUNSET


## Unit vector toward a fixed moon. Azimuth 0 is north (-Z), 90 is east.
static func moon_direction(spec: Dictionary) -> Vector3:
	var azimuth := deg_to_rad(float(spec.get("azimuth", 0.0)))
	var elevation := deg_to_rad(float(spec.get("elevation", 30.0)))
	var flat := Vector3(sin(azimuth), 0.0, -cos(azimuth))
	return flat * cos(elevation) + Vector3.UP * sin(elevation)


## 0 by day, 1 at night, with dusk and dawn in between.
static func night_amount(hour: float) -> float:
	var h := fposmod(hour, 24.0)
	return 1.0 - smoothstep(5.0, 6.8, h) + smoothstep(19.2, 20.8, h)


## Shafts of light need a high sun: none at night, faint around sunrise and sunset.
static func shaft_strength(hour: float) -> float:
	var height := sin(PI * (fposmod(hour, 24.0) - SUNRISE) / (SUNSET - SUNRISE))
	return smoothstep(0.1, 0.8, height)


## Values at an hour, blended between the two keys around it (the list wraps at midnight).
## Keys are sorted by "hour"; strings starting with # are colours.
static func sample(keys: Array, hour: float) -> Dictionary:
	var h := fposmod(hour, 24.0)
	var next := 0
	while next < keys.size() and float(keys[next]["hour"]) <= h:
		next += 1
	var a: Dictionary = keys[posmod(next - 1, keys.size())]
	var b: Dictionary = keys[next % keys.size()]
	var span := fposmod(float(b["hour"]) - float(a["hour"]), 24.0)
	var t := 0.0 if span <= 0.0 else fposmod(h - float(a["hour"]), 24.0) / span
	var out := {}
	for key: String in a:
		if key == "hour" or not b.has(key):
			continue
		if a[key] is String:
			out[key] = Color(a[key]).lerp(Color(b[key]), t)
		else:
			out[key] = lerpf(float(a[key]), float(b[key]), t)
	return out


## Keys of a preset file's `day_cycle`: each names a preset and may override its values.
static func build_keys(presets: Dictionary, cycle: Dictionary) -> Array:
	var keys: Array = []
	for entry: Dictionary in cycle.get("keys", []):
		var merged: Dictionary = (
			(presets.get(entry.get("preset", ""), {}) as Dictionary).duplicate()
		)
		merged.merge(entry, true)
		for unused in ["preset", "moment", "rot_x", "rot_y"]:
			merged.erase(unused)
		keys.append(merged)
	keys.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["hour"] < b["hour"])
	return keys


func _load() -> bool:
	if _world == null or _world.get("lighting") == null:
		return false
	var parsed: Variant = JSON.parse_string(
		FileAccess.get_file_as_string(_world.get("lighting_path"))
	)
	if not parsed is Dictionary or not parsed.has("day_cycle"):
		set_process(false)
		return false
	read_cycle(parsed)
	_clouds = CloudShadows.new()
	_world.add_child.call_deferred(_clouds)
	_rain = RainWeather.new()
	_world.add_child.call_deferred(_rain)
	if god_rays or "--god-rays" in OS.get_cmdline_user_args():
		_god_rays(_world.get("environment"), _world.get("sun"))
	_shadows(_world.get("sun"))
	var env: Environment = _world.get("environment")
	env.tonemap_white = tonemap_white
	_probes = _world.find_children("*", "ReflectionProbe", true, false)
	_shafts = _material_under("LightShafts")
	_mist = _material_under("Mist")
	_seen_preset = ""
	return true


## Takes the values of the day from a preset file: also a second time, on a land that is running.
func read_cycle(parsed: Dictionary) -> void:
	var cycle: Dictionary = parsed["day_cycle"]
	_keys = build_keys(parsed["presets"], cycle)
	_hours = cycle.get("preset_hours", {})
	# A pale land (Hollow Plains) asks for less opening up than a forest.
	_shadow_clouds = float(cycle.get("cloud_shadow_bias", 0.0))
	_shadow_weight = float(cycle.get("cloud_shadow_weight", 1.0))
	_cycle = cycle
	_drift = make_drift(cycle, randi())
	var exposure: Array = cycle.get("exposure", [exposure_low_sun, exposure_high_sun])
	noon_elevation = float(cycle.get("noon_elevation", noon_elevation))
	sun_turn = float(cycle.get("sun_turn", sun_turn))
	_sun_path = cycle.get("sun_path", {})
	exposure_low_sun = float(exposure[0])
	exposure_high_sun = float(exposure[1])
	exposure_night = float(exposure[2]) if exposure.size() > 2 else exposure_low_sun
	_rain_presets = cycle.get("rain", {})
	_showers = cycle.get("showers", {})
	_fog_aerial = float(cycle.get("fog_aerial", -1.0))
	_sun_scatter = float(cycle.get("fog_sun_scatter", -1.0))
	_moon = cycle.get("moon", {})
	_depth_fog = cycle.get("depth_fog", {})
	lamp_day = float(cycle.get("lamp_day", VillageLights.DAY_SHARE))
	_sky_light = float(cycle.get("sky_light", 0.0))
	_grade = null
	if cycle.has("grade") and not "--no-land-grade" in OS.get_cmdline_user_args():
		_grade = LandGrade.new(cycle["grade"])


## Four cascades: fine near Wren, long across the valley.
func _shadows(sun: DirectionalLight3D) -> void:
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_blend_splits = false
	# A short first cascade: crisp shadows of leaves and feet around Wren.
	sun.directional_shadow_max_distance = _world.get("shadow_distance")
	sun.directional_shadow_fade_start = 0.85
	# Where the cascades end follows the camera: see _fit_shadows().
	sun.directional_shadow_split_1 = SteadySun.REACH[0]
	sun.directional_shadow_split_2 = SteadySun.REACH[1]
	sun.directional_shadow_split_3 = SteadySun.REACH[2]
	sun.shadow_normal_bias = 1.6


func _material_under(node_name: String) -> ShaderMaterial:
	var root := _world.get_node_or_null(node_name)
	if root == null or root.get_child_count() == 0:
		return null
	return (root.get_child(0) as MeshInstance3D).material_override as ShaderMaterial


## The clouds of a land, whatever the hour, from its `day_cycle`: `cloud_place` [x, y] picks the
## thin ones overhead, `clouds` tells of those that cross the sky: `set` names their pictures
## ("cumuli" if absent, see tools/art/sky/bake_clouds.py), `soft` blurs them, `gain` is their
## brightness, `body` how much they cover, `ice` how much the real cirrus high over them do (if
## absent, threads of noise take their place), and CloudDrift reads the rest. `ground_drop` is
## how far under the horizon the ground begins (0.08 if absent).
static func shape_sky(sky: ShaderMaterial, cycle: Dictionary) -> void:
	var place: Array = cycle.get("cloud_place", [0.0, 0.0])
	sky.set_shader_parameter("cloud_place", Vector2(place[0], place[1]))
	var clouds: Dictionary = cycle.get("clouds", {})
	var path := CloudDrift.SHEET % clouds.get("set", "cumuli")
	var hung := sky.get_shader_parameter("cloud_sheet") as Texture2D
	if hung == null or hung.resource_path != path:
		sky.set_shader_parameter("cloud_sheet", load(path))
	sky.set_shader_parameter("cloud_soft", float(clouds.get("soft", 0.0)))
	sky.set_shader_parameter("cloud_gain", float(clouds.get("gain", 1.0)))
	sky.set_shader_parameter("cloud_body", float(clouds.get("body", 1.0)))
	var ice := float(clouds.get("ice", 0.0))
	sky.set_shader_parameter("cirrus_ice", ice)
	if ice > 0.0:
		sky.set_shader_parameter("cirrus_sheet", load(CIRRUS_SHEET))
	_hang_range(sky, cycle.get("range", {}))
	sky.set_shader_parameter("ceiling_from", float(cycle.get("ceiling_from", 0.3)))
	sky.set_shader_parameter("ground_drop", float(cycle.get("ground_drop", 0.08)))


## The clouds of a land ready to move: another sky for every `seed_of`.
static func make_drift(cycle: Dictionary, seed_of: int) -> CloudDrift:
	var spec: Dictionary = cycle.get("clouds", {})
	return CloudDrift.new(spec, CloudDrift.pictures_of(spec.get("set", "cumuli")), seed_of)


## Carries the clouds on with the wind of the land.
func _move_clouds(delta: float) -> void:
	var env: Environment = _world.get("environment")
	if _drift == null or env == null or env.sky == null:
		return
	if _wind == null:
		_wind = _world.get_node_or_null("WindField") as WindField
	_drift.advance(delta, _wind.direction() if _wind != null else CALM_WIND)
	_drift.show_on(env.sky.sky_material as ShaderMaterial)


## The far scenery behind every mesh. `range`: name of the pictures, `air` (haze every 10 km),
## `mist` (at its foot, 0-1), `mist_top` (degrees), `gain` (brightness) and `haze` (0-1, how much
## it fades into the fog of the land instead of the sky). Without a name there is none.
static func _hang_range(sky: ShaderMaterial, spec: Dictionary) -> void:
	sky.set_shader_parameter("range_on", spec.has("name"))
	if not spec.has("name"):
		sky.set_shader_parameter("range_light", null)
		sky.set_shader_parameter("range_paint", null)
		return
	sky.set_shader_parameter("range_light", load(RANGE_LIGHT % spec["name"]))
	sky.set_shader_parameter("range_paint", load(RANGE_PAINT % spec["name"]))
	var light := sky.get_shader_parameter("range_light") as Texture2D
	# As many pixels to a degree upwards as around.
	var tall := 360.0 * light.get_height() / light.get_width()
	sky.set_shader_parameter("range_high", RANGE_LOW + tall)
	sky.set_shader_parameter("range_air", float(spec.get("air", 2.6)))
	sky.set_shader_parameter("range_mist", float(spec.get("mist", 0.6)))
	sky.set_shader_parameter("range_mist_top", float(spec.get("mist_top", 2.5)))
	sky.set_shader_parameter("range_gain", float(spec.get("gain", 1.0)))
	sky.set_shader_parameter("range_haze", float(spec.get("haze", 0.0)))


## The ambient of the moment shared out among four pieces of sky (zenith, side of the sun, side
## away from it, ground), all linear. They keep the hues of the painted sky, and their mean stays
## the ambient: a shader that sees all of them gets the light it always had.
static func sky_pieces(
	ambient: Vector3, top: Vector3, low: Vector3, sun: Vector3, height: float, ground: Vector3
) -> Array[Vector3]:
	var zenith := top.lerp(low, 0.35)
	# Away from the sun the horizon is pale and cold: the shadow of the earth climbs the sky.
	var pieces: Array[Vector3] = [
		zenith,
		low + sun * 0.5,
		(top + low) * 0.5,
		ground * (zenith * 0.6 + sun * maxf(height, 0.0)),
	]
	var mean := Vector3.ZERO
	for i in pieces.size():
		mean += pieces[i] * SKY_SHARE[i]
	var scale := ambient / mean.max(Vector3.ONE * 1e-4)
	for i in pieces.size():
		pieces[i] *= scale
	return pieces


## The four pieces of sky for the crowns: only while something reads them (LightInMatter).
func _share_sky() -> void:
	var sun: DirectionalLight3D = _world.get("sun")
	var env: Environment = _world.get("environment")
	if not LightInMatter.is_on() or sun == null or env == null:
		return
	var ambient := _linear(env.ambient_light_color) * env.ambient_light_energy
	var top := Vector3.ONE
	var low := Vector3.ONE
	if env.sky != null and env.sky.sky_material is ShaderMaterial:
		var paint := env.sky.sky_material as ShaderMaterial
		var painted: Variant = paint.get_shader_parameter("sky_top_color")
		top = _linear(painted) if painted is Color else top
		painted = paint.get_shader_parameter("sky_horizon_color")
		low = _linear(painted) if painted is Color else low
	var ground: Array = _cycle.get("ground_light", [GROUND_LIGHT.x, GROUND_LIGHT.y, GROUND_LIGHT.z])
	var pieces := sky_pieces(
		ambient,
		top,
		low,
		_linear(sun.light_color) * sun.light_energy / PI,
		sun.global_basis.z.y,
		Vector3(ground[0], ground[1], ground[2])
	)
	RenderingServer.global_shader_parameter_set(&"sky_zenith", pieces[0])
	RenderingServer.global_shader_parameter_set(&"sky_sunward", pieces[1])
	RenderingServer.global_shader_parameter_set(&"sky_farside", pieces[2])
	RenderingServer.global_shader_parameter_set(&"sky_ground", pieces[3])


static func _linear(colour: Color) -> Vector3:
	var light := colour.srgb_to_linear()
	return Vector3(light.r, light.g, light.b)


## The sky's part of the values of an hour, as a light preset (colours as hex strings).
static func sky_preset(values: Dictionary) -> Dictionary:
	var preset := {
		"light_color": (values["light_color"] as Color).to_html(false),
		"ambient_color": (values["ambient_color"] as Color).to_html(false),
		"fog_color": (values["fog_color"] as Color).to_html(false),
		"cloud_coverage": values.get("cloud_coverage", 0.5),
		"horizon_curve": values.get("horizon_curve", 0.7),
	}
	for key: String in ["sky_top", "sky_horizon", "cloud_light", "cloud_shade", "ground"]:
		if values.has(key):
			preset[key] = (values[key] as Color).to_html(false)
	return preset


func _apply_sky(env: Environment, values: Dictionary, night: float) -> void:
	if env.sky == null or not env.sky.sky_material is ShaderMaterial:
		return
	StorybookAtmosphere.apply_sky(env.sky, sky_preset(values))
	(env.sky.sky_material as ShaderMaterial).set_shader_parameter("night_amount", night)
	(env.sky.sky_material as ShaderMaterial).set_shader_parameter("haze_color", values["fog_color"])
	# With a low sun the horizon may have two colours, about the sun and away from it.
	var paint := env.sky.sky_material as ShaderMaterial
	paint.set_shader_parameter("far_side", float(values.get("far_side", 0.0)))
	paint.set_shader_parameter("far_side_color", values.get("far_side_color", values["fog_color"]))
	shape_sky(env.sky.sky_material as ShaderMaterial, _cycle)


## Thin volumetric haze that the sun lights: trees and walls cut shafts out of it.
func _god_rays(env: Environment, sun: DirectionalLight3D) -> void:
	env.volumetric_fog_enabled = true
	env.volumetric_fog_density = 0.01
	env.volumetric_fog_anisotropy = 0.75
	env.volumetric_fog_length = 90.0
	env.volumetric_fog_ambient_inject = 0.0
	sun.light_volumetric_fog_energy = 2.5


## The windows of the interiors follow the hour: the sun by day, a faint blue by night.
func _light_rooms(sun: DirectionalLight3D) -> void:
	var visits: Variant = _world.get("visits")
	if not visits is InteriorVisits:
		return
	var night := night_amount(time_of_day)
	var color := sun.light_color.lerp(Color(0.45, 0.55, 0.85), night)
	var strength := lerpf(0.35 + 0.65 * shaft_strength(time_of_day), 0.08, night)
	for room: Node in (visits as Node).get_children():
		if room is InteriorRoom:
			(room as InteriorRoom).set_daylight(color, strength)


## Cloud shadows need a sun, and dawn and dusk bloom more than noon.
func _apply_weather_light(env: Environment, sun_height: float, coverage: float) -> void:
	if _clouds != null:
		_clouds.set_sky(
			minf(sun_height * _shadow_weight, 1.3), clampf(coverage + _shadow_clouds, 0.0, 1.0)
		)
	if env.glow_enabled:
		env.glow_intensity = lerpf(0.55, 0.35, sun_height)
		env.glow_hdr_threshold = lerpf(0.85, 1.0, sun_height)


## Rain, stronger wind and no sunbeams while a shower passes.
func _apply_shower(wet: float) -> void:
	if _showers.is_empty():
		return
	if _rain != null:
		_rain.set_amount(maxf(wet, float(_rain_presets.get(_seen_preset, 0.0))))
	if _shafts != null:
		_shafts.set_shader_parameter("intensity", 0.34 * shaft_strength(time_of_day) * (1.0 - wet))
	var wind := _world.get_node_or_null("WindField") as WindField
	if wind != null:
		wind.storm = wet


## Shafts are sunlight: they fade with the night. Mist takes the colour of the fog.
func _apply_effects(values: Dictionary) -> void:
	if _shafts != null:
		_shafts.set_shader_parameter("intensity", 0.34 * shaft_strength(time_of_day))
	if _mist != null:
		var fog: Color = values["fog_color"]
		_mist.set_shader_parameter("mist_color", fog.lightened(0.12))


## A probe rendered once keeps old reflections; a tiny move makes it render again.
func _refresh_probes() -> void:
	for probe: Node3D in _probes:
		var nudge := 0.001 if _last_hour % 2 == 0 else -0.001
		probe.position.y += nudge
