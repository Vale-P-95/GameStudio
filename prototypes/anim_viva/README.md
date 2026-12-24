# Animazione viva: la memoria della posa

Prototipo del 24/12/2026. Progetto Godot 4.7.2 a sé: non tocca il gioco, legge i modelli da `assets/art/creatures/` mentre gira.

Godot dà ai materiali solo la posa di adesso. Qui ogni osso ricorda anche **dove sarebbe la sua carne se avesse inerzia**
e **dov'era un attimo fa**; gli shader usano queste due pose su qualunque creatura, senza ossa in più, senza dipingere pesi
e senza rifare i modelli.

| Effetto | Che cosa si vede |
| --- | --- |
| Carne con inerzia | pancia, giogaia, coda e criniera partono in ritardo, superano e si assestano. A velocità costante non restano indietro |
| Muscoli | la pancia dell'osso si gonfia quando l'articolazione dopo si piega |
| Pennellata | solo durante i colpi: la parte veloce lascia una pennellata del suo colore che si asciuga in inchiostro seppia |

La mappa di ogni vertice (quanto è molle, se è un muscolo, se può fare scia) si ricava da sola da ossa, pesi e nomi:
pancia molle, schiena e spine ferme, testa, occhi, corna e piedi rigidi.

## Come si prova

```sh
git lfs pull -I "assets/art/creatures/hodag/hodag_rigged.glb,assets/art/creatures/kelpie/kelpie_rigged.glb"
godot --path prototypes/anim_viva -- --creature=hodag          # a sinistra Godot oggi, a destra la tecnica
godot --path prototypes/anim_viva -- --creature=kelpie --mode=map   # rosso = molle, verde = muscolo
godot --headless --path prototypes/anim_viva -s tests/run_tests.gd
prototypes/anim_viva/demo/render.sh godot hodag /tmp/hodag.mp4   # filmato, anche senza scheda video (Linux)
```

`--mode` accetta anche `flesh`, `muscle`, `smear`. I filmati mostrano il tempo reale e poi i colpi a un quarto di velocità.

## Come si usa su un modello

```gdscript
var living := LivingBody.attach(model)   # modello con Skeleton3D
living.memory.body = model               # il nodo che lo porta in giro
living.smear(1.5)                        # all'inizio della finestra di colpo
living.smear(0.0)                        # alla fine: il passaggio in più non si disegna
```

## File

| File | Che cosa fa |
| --- | --- |
| `living/pose_memory.gd` | `SkeletonModifier3D`: molle per osso, posa passata, piega delle articolazioni |
| `living/pose_spring.gd` | molla smorzata risolta in modo esatto (stessa resa a ogni frequenza) |
| `living/vertex_map.gd` | la mappa per vertice, una texture per superficie letta con `VERTEX_ID` |
| `living/living_motion.gdshaderinc` | le funzioni da includere in qualunque shader |
| `living/living_body.gd` | collega tutto |

## Limiti, prima di portarlo nel gioco

- Le creature del gioco usano `creature_paint` e `creature_ink`: l'include va messo dentro quegli shader (e in quelli
  dei lampi di colpo). Oggi il prototipo sostituisce solo i materiali standard e salta gli altri.
- Con TAA o FSR2 i vettori di movimento non conoscono la deformazione: possibili scie fantasma. Da provare.
- La mappa si calcola in GDScript al primo uso di ogni mesh (decine di migliaia di vertici): nel gioco va preparata all'importazione.
- Costo sulla scheda video **non misurato** (qui non c'è). Serve un livello di dettaglio: oltre una certa distanza si spegne.
- Muscoli senza normali ricalcolate: l'effetto è discreto di proposito.
- Provato su hodag e kelpie, con modelli letti a runtime; non ancora con i LOD dell'importazione.
