## PROTOTYPE - NOT FOR PRODUCTION
## Job for the shared bench: copy it to /home/user/shots/coda/edifici_<n>.gd.
extends RefCounted
const OUT := "/home/user/shots/ed/"
const SEEN := {
	"edificio_vicino": "edificio_vicino", "borgo_scala": "borgo_scala", "piazza": "piazza",
	"pietra": [Vector3(-392.2, 1.5, -350.3), Vector3(-390.7, 1.3, -352.4), 60.0, "16.5"],
	"paglia": [Vector3(52.5, 2.3, 366.6), Vector3(55.1, 2.7, 368.4), 60.0, "16.5"],
	"trave": [Vector3(-302.6, 1.6, 77.0), Vector3(-303.9, 1.6, 75.4), 60.0, "16.5"],
}
func run(host: Node) -> void:
	var p: RefCounted = ResourceLoader.load("res://prototypes/rilievo-vero/gioco/edifici/pannello.gd", "", ResourceLoader.CACHE_MODE_IGNORE).new()
	p.start(host)
	for name in SEEN:
		await host.view(SEEN[name])
		p.wear(false)
		await host.shoot(OUT + "f_%s_oggi.png" % name)
		await host.shoot(OUT + "f_%s_oggi2.png" % name)
		p.wear(true)
		p.set_all({"relief_gain": 0.0})
		await host.shoot(OUT + "f_%s_zero.png" % name)
		p.set_all({"relief_gain": null})
		await host.shoot(OUT + "f_%s_relief.png" % name)
		for n in [1, 2, 5, 6, 7, 9, 12, 16, 24]:
			p.set_all({"relief_view": n})
			await host.shoot(OUT + "f_%s_n%d.png" % [name, n])
		p.set_all({"relief_view": 0})
	p.stop()
