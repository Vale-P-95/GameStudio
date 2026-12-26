## PROTOTYPE - NOT FOR PRODUCTION
## Pictures of the local air with the slow walk of riferimento/ and the shadow of the engine:
## `./scatto.sh vapore/resa.gd -- muro|casa|fumo [vicino] [passi=256] [momenti=0,1,2,3] [senza]`
## Writes out/<view>_<moment>.png and the sheet of the four, out/<view>.png.
extends SceneTree

const Valle := preload("res://comune/valle.gd")
const Reference := preload("res://riferimento/riferimento.gd")
const Air := preload("res://vapore/local_air.gd")
const Motes := preload("res://vapore/motes.gd")
const OUT := "res://vapore/out/"
const WIND := Vector3(1.1, 0.0, 0.5)
## Seconds at which each view is taken; the landing comes at second 12.
const MOMENTS := {
	"muro": [12.12, 12.5, 13.2, 14.6],
	"casa": [2.0, 6.0, 10.0, 14.0],
	"fumo": [6.0, 10.0, 14.0, 18.0]
}
const LANDING := 12.0
const STEP := 1.0 / 30.0
## Everything else in the air, kept thin: here the local air is on trial.
const REST := """
float heavy_sigma(vec3 p) { return HAZE * exp(-max(p.y + 4.0, 0.0) / 12.0); }
float sun_through(vec3 p) {
	vec3 left = local_sun(p);
	float mu = dot(normalize(p - g.cam[3].xyz), SUNWARD);
	return left.x + left.y * 0.0795775 / two_lobes(mu, g.lobes.xyz);
}
#define HAS_SKY_THROUGH
float sky_through(vec3 p) {
	vec3 away = abs(p - vec3(0.0, 3.4, 0.0)) - vec3(4.5, 2.4, 4.0);
	return max(away.x, max(away.y, away.z)) < 0.0 ? 0.05 : local_sun(p).z;
}
"""


func _initialize() -> void:
	var name := "muro"
	var steps := 256
	var picked: Array = [0, 1, 2, 3]
	var bare := false
	var near := false
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("passi="):
			steps = arg.get_slice("=", 1).to_int()
		elif arg.begins_with("momenti="):
			picked = Array(arg.get_slice("=", 1).split(",")).map(
				func(s: String) -> int: return s.to_int()
			)
		elif arg == "vicino":
			near = true
		elif arg == "senza":
			bare = true
		else:
			name = arg
	var view := "casa" if name == "casa" else "muro"
	var land := Valle.build(root, view)
	await process_frame
	if near:
		_closer(land.camera)
	var truth := Reference.new()
	truth.attach(land)
	truth.steps = steps
	var air := Air.new(4)
	var motes := _dress(name, land, air)
	truth.reach = 14.0 if view == "casa" else 36.0
	truth.air = Air.code() + REST.replace("HAZE", "0.0" if view == "casa" else "0.004")
	truth.air_uniforms = air.uniforms
	var tag := name + ("_vicino" if near else "")
	var now := 0.0
	var landed := false
	var sheet := Image.create(1280, 720, false, Image.FORMAT_RGB8)
	for at: int in picked:
		var moment: float = MOMENTS[name][at]
		while now < moment:
			if name == "muro" and not landed and now >= LANDING:
				air.burst("landing_dust", _ground(-36.3, 21.5), 1.0)
				landed = true
			var eye: Vector3 = (land.camera as Camera3D).global_position
			air.advance(STEP, eye, WIND, (land.sun as DirectionalLight3D).global_basis.z)
			now += STEP
		if motes != null:
			motes.seconds = now
		var rd := RenderingServer.get_rendering_device()
		RenderingServer.call_on_render_thread(air.update.bind(rd))
		truth.restart()
		var began := Time.get_ticks_msec()
		while not truth.finished:
			await RenderingServer.frame_post_draw
		if truth.problem != "":
			quit(1)
			return
		if bare:
			(land.world as WorldEnvironment).compositor.compositor_effects = []
		var shot := await Valle.shoot(root, OUT + "%s_%d.png" % [tag, at], 2)
		shot.convert(Image.FORMAT_RGB8)
		var corner := Vector2i(at % 2, at / 2) * Vector2i(640, 360)
		sheet.blit_rect(shot, Rect2i(0, 0, 640, 360), corner)
		var took := (Time.get_ticks_msec() - began) / 1000.0
		print("%s %d: t %.2f s, %d puffs, %.1f s to draw" % [name, at, now, air.drawn(), took])
	if picked.size() == 4:
		sheet.save_png(OUT + tag + ".png")
	truth.detach()
	await RenderingServer.frame_post_draw
	quit()


## Same place, longer lens: to judge the shape of the puffs.
func _closer(camera: Camera3D) -> void:
	camera.fov = 34.0
	camera.look_at(Vector3(-35.4, 3.6, 18.5))


func _ground(x: float, z: float) -> Vector3:
	return Vector3(x, Valle.height(x, z), z)


func _dress(name: String, land: Dictionary, air: Air) -> Motes:
	if name == "fumo":
		air.add_source("low_smoke", _ground(-36.0, 20.5))
		air.add_source("fall_steam", _ground(-35.2, 16.6))
		return null
	if name == "muro":
		air.add_source("pool_steam", _ground(-35.2, 16.6))
		return null
	var floor_y := Valle.height(0.0, 0.0)
	var s := Valle.HOUSE_SIZE
	# Halfway into the walls: the hard side of the box never shows.
	air.add_room(AABB(Vector3(-s.x / 2, floor_y, -s.z / 2), Vector3(s.x, s.y, s.z)))
	var motes := Motes.new()
	motes.fill(AABB(Vector3(-4.3, floor_y, -3.8), Vector3(8.6, 4.4, 7.6)), 2600)
	motes.paint.set_shader_parameter("gain", 1.6)
	root.add_child(motes)
	(land.environment as Environment).ambient_light_energy = 0.3
	return motes
