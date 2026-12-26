# PROTOTYPE - NOT FOR PRODUCTION
## Pictures of the whole air on the test valley, in out/aria/.
## ./scatto.sh aria/foto.gd -- [views] [q=0|1|2] [senza] [vero=512] [misura] [msaa=2|4]
## [frames=20] [no_fog] [sbuffi] [tag=name] [any setting=number]
## `sbuffi` adds steam, smoke and dust of vapore/ (view muro), `senza` no air,
## `vero` the slow judge, `misura` also writes <view>_<tag>_aria.bin.
extends SceneTree

const Scena := preload("scena.gd")
const OUT := "res://out/aria/"

var _scene: Scena


func _initialize() -> void:
	var views := PackedStringArray()
	var say := {"q": 0, "vero": 0, "msaa": 0, "frames": 20}
	var flags := PackedStringArray()
	var extra := {}
	var tag := ""
	for arg in OS.get_cmdline_user_args():
		var pair := arg.split("=")
		if pair.size() == 2 and pair[0] == "tag":
			tag = pair[1]
		elif pair.size() == 2 and say.has(pair[0]):
			say[pair[0]] = int(pair[1])
		elif pair.size() == 2:
			extra[StringName(pair[0])] = _number(pair[1])
		elif Scena.WEATHER.has(arg):
			views.append(arg)
		else:
			flags.append(arg)
	if views.is_empty():
		views = PackedStringArray(Scena.WEATHER.keys())
	if tag == "":
		tag = "senza" if "senza" in flags else "vero" if say.vero > 0 else "q%d" % say.q
	if say.msaa > 0:
		root.msaa_3d = Viewport.MSAA_2X if say.msaa == 2 else Viewport.MSAA_4X
	_scene = Scena.new(root, views[0], "no_fog" not in flags)
	if "sbuffi" in flags:
		_scene.breathe(12.5)
	_scene.hang(say.q, say.vero, "misura" in flags)
	for view in views:
		_scene.look(view, extra)
		await RenderingServer.frame_post_draw
		_scene.paint_sky()
		if "senza" in flags:
			_scene.air.show(false)
		_scene.air.cut()
		for i in 3 if say.vero > 0 else say.frames:
			await RenderingServer.frame_post_draw
		_scene.air.enabled = "senza" not in flags
		await Scena.Valle.shoot(root, OUT + "%s_%s.png" % [view, tag], 1)
		if "misura" in flags or say.vero > 0:
			_write(view, tag)
		print(view, " ", tag, " bytes ", _scene.air.bytes_for(root.size))
	await _scene.close()
	quit()


## "0.5" or "0.1,0.2,0.3".
func _number(words: String) -> Variant:
	var parts := words.split_floats(",")
	if parts.size() == 3:
		return Vector3(parts[0], parts[1], parts[2])
	return Vector2(parts[0], parts[1]) if parts.size() == 2 else parts[0]


## Light and transmittance the way metro/confronta.py reads them.
func _write(view: String, tag: String) -> void:
	var path := OUT + "%s_%s" % [view, tag]
	FileAccess.open(path + "_aria.bin", FileAccess.WRITE).store_buffer(_scene.air.read_air())
	var size := JSON.stringify({"larghezza": root.size.x, "altezza": root.size.y})
	FileAccess.open(path + ".json", FileAccess.WRITE).store_string(size)
