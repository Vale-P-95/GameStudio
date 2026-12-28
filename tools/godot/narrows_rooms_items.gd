## What each part of the picture costs the graphics card in the rooms of The Narrows: takes one
## part away at a time, so that the time saved is what that part costs. Used by narrows_rooms_bench.
extends RefCounted

## The names say what is taken away, as in harbour_cost.gd.
## "tutto acceso" comes first and last: how far apart they are says how
## much to trust the numbers in between.
const ITEMS: Array[String] = [
	"tutto acceso",
	"ombra del fuoco",
	"solo movimento del fuoco",
	"solo ombre delle luci locali",
	"luci locali e loro ombre",
	"solo ombra del cielo aperto",
	"luce del cielo aperto e sua ombra",
	"ombre del sole",
	"morbidezza delle ombre",
	"sagome d'ombra delle stanze",
	"occlusione ambientale",
	"post-effetti",
	"antialiasing",
	"riflessi",
	"fiamme e scintille",
	"materiali delle stanze",
	"stanze intere",
	"acqua",
	"Wren da vicino",
	"tutto acceso, di nuovo",
]

var _level: NarrowsPorto
var _view: Viewport
## Puts back what the last item took away.
var _undo: Array[Callable] = []


func _init(level: NarrowsPorto, view: Viewport) -> void:
	_level = level
	_view = view


## Takes `item` away; the one before comes back first.
func take_away(item: String) -> void:
	put_back()
	var picture := _level.environment
	match item:
		"ombra del fuoco":
			for fire in _all("RoomFire"):
				for lamp in fire.find_children("*", "OmniLight3D", true, false):
					_change(lamp, &"shadow_enabled", false)
		"solo movimento del fuoco":
			for fire in _all("RoomFire"):
				_change(fire, &"sway", 0.0)
		"solo ombre delle luci locali":
			for lamp in _lanterns():
				_change(lamp, &"shadow_enabled", false)
		"luci locali e loro ombre":
			for lamp in _lanterns():
				_change(lamp, &"shadow_enabled", false)
				_change(lamp, &"omni_range", 0.001)
		"solo ombra del cielo aperto":
			_change(_level.get_node("OpenSky"), &"shadow_enabled", false)
		"luce del cielo aperto e sua ombra":
			_change(_level.get_node("OpenSky"), &"strength", 0.0)
		"ombre del sole":
			_change(_level.sun, &"shadow_enabled", false)
		"morbidezza delle ombre":
			_filter(RenderingServer.SHADOW_QUALITY_HARD, RenderingServer.SHADOW_QUALITY_HARD)
			_undo.append(_usual_filter)
		"sagome d'ombra delle stanze":
			for room: LitRoom in _all("LitRoom"):
				for drawn: MeshInstance3D in room.find_children("*", "MeshInstance3D", true, false):
					if drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
						_change(drawn, &"visible", false)
		"occlusione ambientale":
			_change(picture, &"ssao_enabled", false)
		"post-effetti":
			_change(picture, &"glow_enabled", false)
		"antialiasing":
			_change(_view, &"msaa_3d", Viewport.MSAA_DISABLED)
		"riflessi":
			for probe: ReflectionProbe in _all("ReflectionProbe"):
				_change(probe, &"visible", false)
		"fiamme e scintille":
			for fire in _all("RoomFire"):
				for part in fire.find_children("*", "GeometryInstance3D", true, false):
					_change(part, &"visible", false)
		"materiali delle stanze":
			var plain := StandardMaterial3D.new()
			plain.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			for drawn in _room_meshes():
				_change(drawn, &"material_override", plain)
		"stanze intere":
			for drawn in _room_meshes():
				_change(drawn, &"visible", false)
		"acqua":
			for sea in _all("HarbourSea"):
				for drawn in sea.find_children("*", "MeshInstance3D", true, false):
					_change(drawn, &"visible", false)
		"Wren da vicino":
			_change(_level.player, &"visible", false)


func put_back() -> void:
	while not _undo.is_empty():
		(_undo.pop_back() as Callable).call()


func _change(who: Object, what: StringName, value: Variant) -> void:
	_undo.append(who.set.bind(what, who.get(what)))
	who.set(what, value)


func _all(kind: String) -> Array[Node]:
	return _level.find_children("*", kind, true, false)


func _lanterns() -> Array[Node]:
	var lit: Array[Node] = []
	for corner in _all("FinishedCorner"):
		for lamp: OmniLight3D in corner.find_children("*", "OmniLight3D", true, false):
			if lamp.shadow_enabled:
				lit.append(lamp)
	return lit


## What is seen of the rooms, not the shapes that only throw shadows.
func _room_meshes() -> Array[Node]:
	var drawn: Array[Node] = []
	for room in _all("LitRoom"):
		for mesh: MeshInstance3D in room.find_children("*", "MeshInstance3D", true, false):
			if mesh.layers == LitRoom.ROOM_LAYER:
				drawn.append(mesh)
	return drawn


static func _filter(
	of_sun: RenderingServer.ShadowQuality, of_lamps: RenderingServer.ShadowQuality
) -> void:
	RenderingServer.directional_soft_shadow_filter_set_quality(of_sun)
	RenderingServer.positional_soft_shadow_filter_set_quality(of_lamps)


func _usual_filter() -> void:
	_filter(
		RenderingServer.SHADOW_QUALITY_SOFT_HIGH,
		ProjectSettings.get_setting(
			"rendering/lights_and_shadows/positional_shadow/soft_shadow_filter_quality"
		)
	)
	_level.apply_quality(true)
