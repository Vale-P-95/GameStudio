# Paesani, modelli 3D per il gioco

Otto figure ricavate in Blender, senza altri crediti, dalle tre basi approvate da Valerio il 22/12/2026 (Pim, un uomo, una donna: `design/art/proposta-modelli-paesani.md`).

| Figura | Base | Altezza | Passo che non scivola | Segni distintivi |
| --- | --- | --- | --- | --- |
| `pim` | Pim | 1,25 m | 0,58 m/s | testa ridotta in gioco (`head_scale`), scalzo, galleggiante alla cintura |
| `boatman` | uomo | 1,72 m | 0,93 m/s | remo, corda a tracolla, barba corta |
| `woodcutter` | uomo | 1,85 m | 1,05 m/s | barba rossa lunga, berretto, grembiule di cuoio, ascia |
| `herder` | uomo | 1,78 m | 1,02 m/s | curvo, mantella di vello, cappello largo, bastone |
| `reed_cutter` | uomo | 1,81 m | 1,05 m/s | giovane, cappello a cono, fascio di canne |
| `rack_woman` | donna | 1,76 m | 1,09 m/s | crocchia grigia, grembiule, cesta di pesce |
| `net_mender` | donna | 1,59 m | 0,97 m/s | giovane, fazzoletto giallo, scialle rosso |
| `basket_elder` | donna | 1,48 m | 0,91 m/s | curva, capelli bianchi, gerla, bastone |

### Le Pianure e Cedar Deep

Nove figure nuove, dalle stesse basi e senza crediti:

| Figura | Base | Altezza | Passo che non scivola | Segni distintivi |
| --- | --- | --- | --- | --- |
| `smith` | uomo | 1,67 m | 0,89 m/s | bandana, baffi folti, grembiule di cuoio bruciacchiato, martello |
| `headman` | uomo | 1,76 m | 0,98 m/s | barba grigia, mantellina, fascia rossa, bastone |
| `market_woman` | donna | 1,59 m | 0,97 m/s | cuffia bianca, corpetto rosso, cesto di mele |
| `dyer` | donna | 1,67 m | 1,04 m/s | fazzoletto blu, grembiule macchiato di indaco, paletta |
| `farm_girl` | Pim | 1,19 m | 0,56 m/s | codino, fazzoletto a pois, grembiulino, scalza |
| `sawyer` | uomo | 1,77 m | 0,97 m/s | barba scura, camicia a quadri, sega a telaio |
| `young_cutter` | uomo | 1,75 m | 1,00 m/s | berretto di maglia, corda, ascia |
| `old_cutter` | uomo | 1,58 m | 0,86 m/s | barba bianca, mantella di vello, coltello e legnetto |
| `camp_cook` | donna | 1,69 m | 1,04 m/s | foulard verde, scialle, mestolo lungo |

Cinque cambi di volto e vestito (`model` in villagers.json): solo texture nuove, il `.glb` è quello di un'altra figura. `cartwright` usa `woodcutter`, `spinner` usa `net_mender`, `farm_boy` usa `pim`, `hauler` usa `boatman`, `herb_gatherer` usa `basket_elder`. Non metterli nello stesso villaggio della figura da cui vengono.

## La vita del villaggio

`VillageLife` (`src/gameplay/villagers/village_life.gd`) legge `src/levels/<terra>/data/<terra>_people.json` e muove i paesani; ogni persona è un `VillagerRoutine`, che spiega in testa al file tutte le voci del JSON. Sono abitate Stillmere, Pianure, Cedar Deep, Eight Vales, Narrows, Floe e Scrivenhold.

- **Giornata**: `day` divide le ore in parti (lavoro, pasto, chiusura), ognuna con i suoi passi; dopo le 21 rientra in casa chi ha `home`. Chi è lontano più di `active_distance` si ferma, oltre `visible_to` sparisce.
- **Cose vere** (`items`, `VillageItem`): si prendono da un punto, si portano (davanti, in spalla, di lato, in mano) e si lasciano altrove. Un passo che prende una cosa si salta se la cosa non è lì. Ogni cosa deve tornare al suo posto o finire `"away"`.
- **Mani sul lavoro** (`touch`, `VillagerHands`): il punto vero dove le mani arrivano, qualunque sia la statura; correggono fino a 0,4 m.
- **Piedi** (`VillagerFooting`): stanno fermi mentre il corpo gira o si piega, e fanno un passetto quando serve. `"floor": "solid"` per tutti: pontili, scale e gradini fino a 0,32 m.
- **Passaggi tra i gesti** (`VillagerBlend`): a ogni cambio di clip il corpo conserva posa e velocità e le lascia svanire, invece di dissolvere una clip nell'altra. Un gesto interrotto a metà non strappa.
- **Strade** (`ways`, `links`): le trova lo strumento, non si scrivono a mano. Dopo ogni cambio di posti, case o postazioni:

```
godot --headless --path . res://tools/godot/village_life_shots.tscn -- <terra> <cartella> roads
python3 tools/pipelines/village_roads.py <terra> <cartella>/<terra>_roads.json
godot --headless --path . res://tools/godot/village_life_shots.tscn -- <terra> <cartella> check
```

`check` percorre tutta la giornata: urti, piedi staccati, mani lontane, passi mai raggiunti, sedili di altezza sbagliata. `people`, `strip`, `views` e `night` fanno le immagini, `villager_motion_audit.tscn` misura scivolamenti e scatti, `village_film.tscn` gira i filmati.

I gesti di lavoro (`villager_work_anims.glb`, 71 clip) si fanno con `scripts/work/`, vedi il README lì dentro. Quando e con quale mano ogni gesto tocca il lavoro sta in `src/resources/villagers/work_clips.json`, scritto dallo stesso script. Attrezzi: `../../props/village_tools/`; merci e postazioni: `../../props/village_goods/`.

Il banco da sega di Cedar Deep (`../../environments/cedar_deep/sawbuck/`) è fatto da `scripts/cavalletto.py`.

### Eight Vales

Dieci figure dai concept 04 e 06 (giacche incrociate, fasce, paglia): `old_tam`, `old_edda`, `vales_elder`, `vales_baker`, `vat_brewer`, `goatherd`, `bridge_porter`, `rice_farmer`, `vales_child` e `rice_helper`, che riusa il modello di `rice_farmer` con altre tinte. Si fanno con `paesani3.py <figura>`, poi `esporta.py <figura>` e `esporta.py dati3`, che aggiunge le voci al JSON senza toccare le altre. Il corpo nascosto sotto la giacca viene tolto (`togli_coperte`), così nei gesti ampi non la buca. Maren manca: dalla base di Pim sembrava un bambino, le serve una base propria.

I posti stanno in `src/levels/eight_vales/data/eight_vales_people.json`. Chi ha una `"y"` cammina sulle lastre della piazza e del cortile alto; se quelle quote cambiano va cambiato anche quel numero.

## Come si usano

```gdscript
var pim := Villager.create(&"pim")            # riposo della figura (Idle, Idle_Staff, ...)
add_child(pim)
pim.play(&"Idle_Talking")
pim.play(&"Walk")                             # il nodo va mosso a pim.walk_speed()
pim.sit(Vector3(0.4, 0.45, 0.72), Vector3.FORWARD, &"Sitting_Idle")   # centro della seduta, direzione dello sguardo
```

Va usata la classe `Villager` (`src/gameplay/villagers/villager.gd`), non il `.glb` da solo: i modelli non contengono né texture né animazioni, che sono in comune. I dati per figura stanno in `src/resources/villagers/villagers.json`. Le figure guardano verso +Z. Godot toglie `_Loop` dai nomi delle clip: `Walk_Loop` diventa `Walk` e si ripete.

## Cosa c'è nei file

- `<figura>/<figura>.glb`: `Body_LOD0` (36-82 mila triangoli), `Body_LOD1` (15 mila), `Body_LOD2` (4,5 mila) e, se c'è, `Tool` (remo, ascia, bastone, cesta), visibile solo nelle clip che lo tengono in mano. Cambio a 10 e 24 m; `Body_LOD2` è senza contorno.
- Colore: testa 4K, corpo 2K, accessori 2K. Rilievo in comune in `shared/`, uno per base; `net_mender` e `reed_cutter` hanno il proprio per il volto più giovane.
- `villager_anims.glb`: 34 clip per lo scheletro a 53 ossa del manichino UAL (CC0, `../mannequin/`), usate da tutte le figure. Quattro sono scritte a mano (`scripts/gesti.py`): `Hammer` (piano di lavoro a 90 cm), `Saw` (tronco a 65 cm), `Stir`, `Sitting_Whittle`. Solo il bacino si sposta, scalato con `motion_scale` sulla lunghezza delle gambe.
- Materiale: `CreaturePaint` (`src/gameplay/creatures/creature_paint.gd`), lo stesso delle creature: in ombra volti e vestiti tengono i loro colori.
- Contorno: `ink_outline.gdshader`, seppia `#4a3021`, sul volto un terzo dello spessore del corpo.

## Come si rifanno

Le basi grezze, le tavole e le viste stanno fuori dal repo, in `/mnt/project-files/paesani/`. Gli script (`scripts/`, Python 3.13 con `bpy==5.3.1`, OpenCV e SciPy) lavorano in una cartella fissata da `W` in `paes.py`. Ordine:

`source_tex` → `base1` → `fill` → `base2` → `corpo` → `zone` → `scheletro` → `materia` → `figure.py <figura>` → `esporta.py <figura>` ed `esporta.py anim`, poi `esporta.py` senza argomenti per il JSON.

Le figure delle Pianure e di Cedar Deep, e i cambi, si fanno con `paesani2.py <figura>`; `provagesti.py` controlla scatti e piedi dei gesti di lavoro.

`piedi.py` misura lo scivolamento dei piedi, `tavola.py` fa il confronto con le tavole. Le riprese in Godot: `tools/godot/capture_villagers.gd` (modi `row`, `bodies`, `faces`, `walk`, `table`, `portraits`, `far`).

## Limiti noti

- `blender-asset-qa` segnala ancora facce sovrapposte tra ciocche, vello e stoffa a strati, poche facce UV ad area nulla e, su Pim, bordi con verso discorde nelle cuciture nascoste. Nelle riprese in Godot non si vedono difetti.
- `Fixing_Kneeling` fa entrare le mani nella gonna: da non usare per le tre donne. Il pastore seduto sfiora le cosce con le mani.
- `old_cutter` è senza due dita alla mano sinistra: un vecchio incidente di lavoro, non un difetto.
- I vestiti seguono le ossa: niente simulazione della stoffa.
