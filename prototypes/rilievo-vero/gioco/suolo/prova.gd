## PROTOTYPE - NOT FOR PRODUCTION
## Pictures of the ground on the shared stage (../banco_gioco.gd): today, new layers flat, relief.
extends RefCounted

const HERE := "res://prototypes/rilievo-vero/gioco/suolo/"
const OUT := "/home/user/GameStudio/prototypes/rilievo-vero/uscita/gioco-suolo/"
const NAMES := ["straw", "dirt", "gravel", "furrows", "hp_paving"]
const SWELL := {"hp_paving": 0.0, "furrows": 0.0, "straw": 0.6}
const VIEWS := {
	"terreno_vicino": [Vector3(-6, 1.5, 470), Vector3(-10, 0, 464), 65.0, "plains_morning"],
	"piazza": [Vector3(-301.0, 1.9, 82.6), Vector3(-298.4, 3.7, 70.0), 76.0, "14.8"],
	"vicino_corso": [Vector3(-399, 3.0, -329), Vector3(-409, 0.2, -318), 60.0, "13.0"],
	"radente": [Vector3(-6.0, 0.62, 481.5), Vector3(-8.6, 0.0, 473.5), 60.0, "17.0"],
	"radente_giorno": [Vector3(-6.0, 0.62, 481.5), Vector3(-8.6, 0.0, 473.5), 60.0, "14.8"],
	"fontana": [Vector3(-51.5, 1.5, 305), Vector3(-56, 0, 303), 62.0, "14.8"],
	"torrente": [Vector3(209.6, 1.3, -4), Vector3(207.5, 0, -14), 60.0, "14.8"],
	"selciato": [Vector3(-305.0, 0.9, 82.0), Vector3(-299.0, 0.0, 78.5), 60.0, "17.0"],
}


static func fresh(file: String) -> Object:
	return ResourceLoader.load(HERE + file, "", ResourceLoader.CACHE_MODE_IGNORE).new()


## `states`: "oggi", "piatto", "rilievo", "creta", "letture".
static func shots(host: Node, views: Array, states: Array, prefix := "", settings := {}) -> void:
	var terrain: Terrain3D = host.world.terrain
	var layers: Object = null
	for state: String in ["oggi", "piatto", "rilievo", "creta", "letture"]:
		if not state in states:
			continue
		if state != "oggi" and layers == null:
			layers = fresh("ground_layers.gd")
			layers.swap(terrain, NAMES, SWELL)
		var relief: Node3D = null
		if state in ["rilievo", "creta", "letture"]:
			relief = fresh("terrain_relief.gd")
			relief.settings = settings.duplicate()
			relief.settings["view"] = ["rilievo", "creta", "letture"].find(state)
			host.say("relief %s, %d triangles" % [relief.apply(terrain, null, layers.layers), relief.triangles])
		for name: String in views:
			await host.view(VIEWS[name])
			if relief != null:
				var ahead: Vector3 = -host.camera.global_basis.z
				relief.follow(host.camera.global_position + Vector3(ahead.x, 0, ahead.z).normalized() * 4.0)
				await host.frames(1)
			await host.shoot(OUT + prefix + name + "_" + state + ".png")
		if relief != null:
			relief.remove()
	if layers != null:
		layers.restore()
	host.world.apply_preset("plains_morning")
