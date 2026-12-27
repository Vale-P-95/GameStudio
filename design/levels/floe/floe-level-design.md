# Costa di Floe: design del livello

> **Scelta di Valerio, 23/12/2026.** L'akhlut è fuori dal gioco: l'arena I11 e le orme (I05) sono da riassegnare a un'altra creatura. Dettagli nelle schede del bestiario.

*Capitolo 11, il ghiaccio. Pilota di 512 × 512 m, 22 dicembre 2026, sessione Ambienti. Fonti: `design/narrative/capitoli-atto3.md` (capitolo 11), `design/narrative/act3-narrows-floe-script.md` (11.1–11.4), `design/art/art-direction.md` (ghiaccio, blu notte, osso, aurora), concept 10 "costa di Floe", approvato da Valerio il 22/12/2026.*

**Skill usate:** `level-design`, `blender-environment-kits`, `godot-genre-open-world`, `godot-scene-management`, `quest-narrative-coherence`.

**File:** `gen_layout.py` (fonte unica, con `gen_coast.py` e `gen_camp.py`), `gen_rock.py` (pareti scolpite e massi), `floe_layout.json`, `floe_map.png`. La scena è `src/levels/floe/floe_world.tscn`.

---

## 1. Idea

Una costa stretta fra due cose che non perdonano: il mare nero a ovest e la rupe a est. In mezzo, il campo dei cacciatori è l'unica luce calda. L'aurora comincia già al tramonto.

- **Il caldo è piccolo.** Falò, bracieri e porte sono gli unici arancioni; tutto il resto è blu. Si legge da lontano dove si può stare.
- **Il ghiaccio chiama.** La grotta turchese si vede dal campo e sta accanto alla scala: chi sale al piano alto ci passa davanti. Dal 23/12/2026 è larga una volta e mezza il pezzo del kit, come nel concept, sotto un dosso di roccia più alto della rupe.
- **Le tracce finiscono nell'acqua.** Orme di lupo vere sulla neve portano dal pendio al bordo della banchisa e lì si fermano: è la prima prova dell'akhlut.

## 2. Percorso

| Tratto | Dove | Lunghezza |
| --- | --- | --- |
| 1 | Strada sul mare gelato, varchi nelle creste di pressione, campo | 212 m |
| 2 | Le tracce fino al bordo del ghiaccio | 41 m |
| 3 | Campo, scala sulla rupe, piano alto, riparo nella neve | 225 m |
| 4 | Rampa nord, baia delle lastre, strada per Scrivenhold | 139 m |

Due anelli evitano i vicoli ciechi: la banchisa a nord riporta dal campo alla baia, il sentiero a est passa dall'avamposto e dalla casa assediata e scende alle creste con la rampa sud.

## 3. Luoghi

| POI | Luogo | Funzione |
| --- | --- | --- |
| I01, I02 | Ice Road, Pressure Ridges | Arrivo dai Narrows; dal varco si vedono campo e aurora |
| I03, I04 | Hunters' Camp, Bone Hall Rest | Scena `c11_hunters` e riposo |
| I05 | Where the Feet Stop | Scena `c11_edge`: le orme finiscono in acqua |
| I06 | Ice Cave | Grotta turchese, si entra |
| I07 | Lookout Cairn | Vista su tutta la costa |
| I08 | Chancellery Outpost | Avamposto di Calla: cubo di pietra grigia col sigillo; dentro si entra (`floe_outpost_room`). Dal 23/12/2026 è 1,3 volte più grande, come le due ghiacciaie |
| I09 | Snowbank Shelter | Scena `c11_storm`: la notte di tempesta con Calla, nella stanza scavata nella neve |
| I10 | Besieged House | La famiglia assediata |
| I11, I12 | Wolf's Door, Knocking Ice | Riservati: arena dell'akhlut e qalupalik, da progettare con la sessione dei combattimenti |
| I13 | Road to Scrivenhold | Uscita |

## 4. Come è costruito

- **Terreno.** Quattro strati dipinti: neve, roccia a lastroni sui pendii (`terrain_frostcliff`, un disegno ogni 45 m circa), neve calpestata, ghiaccio marino. La neve ha toni di luce suoi (`tones` nel file di vegetazione), così l'ombra è blu e non viola.
- **Specchi di ghiaccio nero.** Acqua gelata, quindi solo nel punto più basso del loro posto (`POND` in `floe_world.gd`); dove il basso è meno di un terzo del posto resta la neve.
- **Riva.** Una spezzata con denti di qualche metro; il bordo è fatto con i pezzi `floe_shelf_edge_*`, e le lastre che si staccano gli stanno addosso.
- **Neve mossa.** Dune di vento, gradini di ghiaccio e creste di pressione fra un luogo e l'altro; vicino alle rampe il terreno resta dolce. Sul cammino: scheletro di balena, due archi di ghiaccio, torri di ghiaccio, torrioni di roccia sul piano alto. Il bordo della banchisa è coperto di lastre accavallate, mai dove si cammina.
- **Roccia e ghiaccio dei pezzi (tavola concept 172).** Lastroni blu notte e ghiaccio sfaccettato con le superfici condivise `rock_mountain` e `ice_glacier` (copie in `materials/floe/`, rifatte da `tools/art/material_maker/floe_surfaces.py`), shader `floe_rock` e `floe_ice` senza contorno sui due materiali (il contorno si apriva sugli spigoli vivi), coltri di neve spessa dal costruttore `floe.py`.
- **Ossa, legni, piante e rive (tavole 173-175).** Archi di zanne, alberi morti, pali incisi, tronchi, ceppi e cespugli (`floe_wood.py`), fiori di gelo, arbusti, licheni, erbe e funghi (`floe_flora.py`), passerelle, paletti del buco da pesca, frittelle di ghiaccio e fessure fumanti (`floe_water.py`). Grana di osso e corteccia dalle superfici condivise (shader `floe_grain`). Posati nel layout con `zone` `wood`, `flora`, `water`.
- **Mare.** Blu scuro come nel concept: riflette poco il cielo viola (`SEA_LOOK`), resta la striscia d'oro sotto il sole.
- **Riva dei cacciatori.** Pontile di tre moduli e testata con la barca da carico e il kayak in acqua, dritto davanti alle tende; rimessa sotto lo scafo rovesciato (si entra), bottega delle slitte, ghiacciaia, tamburo, telai di pelli e rastrelliere di arpioni attorno al fuoco; il buco nel ghiaccio sta a I12.
- **Rocce.** Rupe e gradoni del piano alto scolpiti in coordinate di livello (`rock_sculpt.py`), con la neve al posto del muschio.
- **Mare gelido.** Il bordo è alto 1,2 m e dall'acqua non si risale: dopo 1,4 secondi in acqua fonda Wren torna sull'ultimo punto asciutto. Valori `COLD_*` in `floe_world.gd`, da confermare con la sessione delle meccaniche.
- **Orme.** `SnowTracks` stende lupo, stivali e pattini di slitta lungo le linee `tracks` del layout.
- **Aurora.** `Aurora`: tre tende di luce a nord, a metà forza al tramonto, quando il sole basso e dorato sta davanti al campo (`sun_turn` nei preset gira il suo cammino), e piene dalle 20. Seguono l'orologio e spariscono sotto la nevicata.
- **Luce.** Sole mai oltre 24 gradi; il livello parte alle 17:36.
- **Suoni.** Vento e risacca sono quelli già presenti di Pianure e Stillmere: il vento polare è da fare.

## 5. Verifiche

- `tools/godot/verify_floe.tscn`: quote dei luoghi, ritorno dal mare gelido, riposo e una capsula delle dimensioni di Wren che percorre tutti i sentieri nei due sensi, scala e grotta comprese.
- `tests/unit/levels/test_floe_layout.gd`: catalogo, luoghi all'asciutto, orme, ore dell'aurora.
- `tools/godot/floe_shots.tscn`: l'inquadratura del concept e le altre viste.
- Immagini: `production/qa/evidence/environments/floe-concept-2026-12-23.jpg`; concept, prima e dopo in `floe-prima-dopo-2026-12-23.jpg`.
- Rocce e ghiaccio contro la tavola 172: `floe-rocce-172-2026-12-23.jpg`.
- Tavole 173-175: `floe-ossa-piante-rive-173-175-2026-12-24.jpg`.
- Peso alla qualità ridotta: circa 1.000 chiamate di disegno e 1,1 milioni di triangoli sul campo, 2,9 milioni davanti alla grotta. Il tempo sulla GTX 1660 Super è da misurare con `eight_vales_bench` (livello `floe`).

## 6. Vicino alle tavole (25/12/2026)

Immagini: `production/qa/evidence/environments/terra-alla-tavola-floe-2026-12-25.jpg`.

- `extra_ice.py`: le lastre della banchisa si incastrano come un mosaico rotto e diradano al largo; restano aperti il canale delle barche e l'acqua sotto l'umiak.
- `extra_faro.py`: il segnale di fuoco sulla rupe, e il campo ricomposto per funzioni (focolare, armi, slitte, pelli). Gli oggetti lasciano libera la rete di passi dei paesani (`floe_people.json`, `ways` e `links`): chi li sposta la ricontrolla con `village_life_shots.tscn -- floe <cartella> check`.
- `baia.py`: il mare davanti alle tende, come nella tavola. Taglia la banchisa fra (-35, -10) e (-17, 55) senza toccare `COAST`, rifà il bordo con gli stessi pezzi, porta alla riva nuova pontile, barche, attrezzi, orme e la buca delle foche, e mette nella baia le lastre alla deriva dello stesso tratto. Gira prima di `crevasse.py`; sposta verso terra (e lo scrive) ogni oggetto che resterebbe oltre l'orlo.
- `crevasse.py`: il crepaccio di marea fra villaggio e piano alto (concept `floe-estensione-1-mappa.jpg`), in tre tratti ai piedi della rupe: z 51-97, 118-136 e 153-256. Si passa al campo del relitto e alla rampa sud. Le pareti scendono a picco nell'acqua gelata: chi cade torna sul ghiaccio, come dalla riva. `gen_layout.py` lo scava per ultimo e toglie i pezzi sparsi sul vuoto; `python3 crevasse.py` stampa i contorni per `bare` in `floe_dressing.json`, dove non cresce niente. Immagine: `production/qa/evidence/terreni/floe-crepaccio.jpg`.

### Secondo giro: il primo piano del campo

Immagini: `production/qa/evidence/environments/terra-alla-tavola-2-floe-2026-12-25.jpg`.

- `extra_vita.py`: gruppi con una funzione, vicino a chi li usa. Stenditoi fra il banco del pesce e la cucina; sosta delle slitte dove la strada entra nel campo, con finimenti e casse scaricate; umiak rovesciato a riparare sulla riva; legna e racchette davanti alle tende.
- `gen_camp.py`, `tracks()`: le piste battute e le orme seguono i giri veri dei paesani. Se un giro cambia, si rilancia `gen_layout.py --install`.

### Terzo giro: la tavola ricomposta (26/12/2026)

Immagine: `production/qa/evidence/environments/floe-tavola-2026-12-26.jpg`. Telecamera della tavola 10, ricavata dall'orizzonte: occhio (-4,4; 8,8; 65), mira (-4,4; 13,1; 5), campo 50°.

- `baia.py`: la riva davanti alle tende segue 18 punti presi dalla tavola; `COAST` non cambia. Il pontile parte dalla riva nuova.
- `rupe.py`: lo sperone (`floe_rupe_spur`) è un pezzo solo con grotta, scala di lato a 35°, pianerottolo a 18,5 m e vedetta a 29,9 m. I muri di roccia vecchi che restavano nascosti sono alleggeriti.
- `campo.py`: gira per ultimo. Casa lunga a scala 1,3, casa di zolle a (13,6; 27,0), banco del pesce all'ingresso della strada, primo piano sgombro. Rimette calderone e stenditoio nel punto che cuoca e pescatore toccano davvero.
- Chi sposta la casa di zolle sposta anche il suo posto in `floe_people.json` (casa e pala da neve) e rilancia `python3 tools/pipelines/village_roads.py`.

## Interni

| Edificio | Stanza | Cosa la rende riconoscibile |
|---|---|---|
| Avamposto (`floe_outpost`) | `floe_outpost_room` | Posto di guardia della Cancelleria (PR 756) |
| Ghiacciaia (`floe_ice_house`) | `floe_ice_cellar` | Pesce e carne sotto ghiaccio (PR 756) |
| Casa lunga di ossa (`floe_bone_hall`) | `floe_bone_hall` | Volta di costole di balena; il fumo esce dal colmo aperto sull'aurora |
| Casa di zolle (`floe_sod_house`) | `floe_sled_shop` | Slitta sui cavalletti, arpioni alla parete, botola sull'acqua per la pesca |

Tavola approvata: `floe-interni-1-casa-lunga-e-officina.jpg`. Immagini: `production/qa/evidence/environments/floe-interni-2026-12-26.jpg`.

### Quarto giro: il campo raccolto (26/12/2026)

- `tavola.py`: gira per ultimo, dopo `campo.py`. Quattro tende grandi ad arco, casa lunga di tre quarti (scala 1,2, giro 32°), casa di zolle accanto al fuoco (9,4; 27,8), un solo falò basso in (-1,5; 33,8) e due stenditoi. Neve pulita fra campo, riva e rupe.
- Un posto per ogni lavoro: pelli davanti alla casa di zolle; calderone, stufa e tavolo dietro di lei; legna e dispensa verso la ghiacciaia; kayak al riparo della seconda tenda; reti ai piedi del pontile.
- Il vecchio campo a nord sulla banchisa sta ora sul ripiano dell'orlo, (17; -42), dietro lo sperone.
- `rupe.py`: via il dente di roccia dietro la scala, spalla più bassa davanti: la scala si legge contro il cielo. Grotta più larga che alta. `camp_walk` passa fra la casa lunga e la casa di zolle.

### Attacco al suolo (27/12/2026)
La neve si accumula al piede di tutto ciò che sta fermo: blocchi, tende, casse, pali. Dice da quanto tempo una cosa è lì e unisce il campo al terreno.
