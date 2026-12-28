# I Narrows, il porto delle due rive: design del livello

> **Livello precedente.** Descrive la terra di 512 × 512 m ancora nel gioco. Dal 27/12/2026 il porto si rifà in stile realistico, con edifici ripensati (D-072, D-073), e la mappa obiettivo è porto più tre zone (D-079). [Pianta e schede nuove](https://claude.ai/artifact/XGMBQDUETf1Dp17XVbhGwb) sono approvate sulla carta e questa terra resta solo magazzino di pezzi. Lo stato è in [narrows.md](../../../docs/stato/narrows.md).

> **Fuori dal gioco (scelta di Valerio, 23/12/2026):** l'adaro non si usa e non si rifà. La sua arena (N08), la missione e il dialogo `c10_adaro_after` restano da riassegnare.

*Capitolo 10, “La luna inghiottita”. Livello di 512 × 512 m, 23 dicembre 2026, sessione Ambienti. Fonti: `design/narrative/act3-narrows-floe-script.md` (capitolo 10), `docs/world-lore.md`, `docs/quest-registry.md` (M-10, F-03, S-ST1, S-ST2, S-ST3), concept `assets/art/concept/environments/09-narrows-porto.jpg`.*

**Skill usate:** `level-design`.

**File:** `gen_layout.py` (heightmap, layout, mappa), `gen_strait.py` (forma della terra), `gen_harbour.py` (case, barche, oggetti, luci), `gen_rock.py` (pareti e massi), `narrows_layout.json`, `narrows_map.png`. La scena è `src/levels/narrows/narrows_world.tscn`.

Si rigenera con `python3 gen_layout.py --install` e poi `python3 gen_rock.py [harbour lee south windward west boulders]`.

---

## 1. Idea

Due rive che non si parlano, uno stretto in mezzo e un solo pezzo di terra che non è di nessuno.

- **Le due rive si leggono dal colore.** Sottovento (est, Ansa): muri rosa e legno verde mare, porto a gradoni contro la rupe. Sopravvento (ovest, Dorric): muri d'acqua e imposte corallo, su due gradoni bassi.
- **Il porto si vede tutto dal mare.** Davanti ai gradoni la rupe non sale mai sopra il piano che le sta dietro.
- **Il banco è la terra di nessuno.** Unisce le rive con la bassa marea, con due guadi di pochi centimetri e un fuoco solo.
- **Lo stretto si guarda dall'alto.** A nord due rupi, la caverna di Scilla su quella est e il gorgo sotto.

## 2. Percorso

| Tratto | Dove | Lunghezza | Salita |
| --- | --- | --- | --- |
| 1 | La strada della costa fino al porto | 267 m | 5 m |
| 2 | Il porto a gradoni fino alla rupe | 129 m | 20 m |
| 3 | Il cammino sopra lo stretto, verso il Floe | 205 m | 6 m |

In tutto 601 m. Fuori dal percorso principale: la spiaggia nord e la gola sotto il ponte di corda, il banco di sabbia verso la riva sopravvento, il cammino sopravvento fino al Whirl Lookout e il pontile della capanna su palafitte.

## 3. Luoghi

| POI | Luogo | Funzione |
| --- | --- | --- |
| N01 | Coast Road | Arrivo dalla terza terra: il mare, poi il faro a fasce |
| N02 | Lee Harbour | M-10. Scene `c10_arrival` (10.1) e `c10_headmen` |
| N03 | Tide-Keeper's Stair | Riposo fra le capanne sotto gli scafi rovesciati |
| N04 | Pine Spur | Vista: oltre il ponte di corda, tutto lo stretto |
| N05 | Hut on Stilts | F-03, rifugio degli Unbound: scena `c10_unbound` (10.2) |
| N06 | Nobody's Sandbar | M-10: `c10_eclipse` e `c10_feast` (10.6, 10.7) |
| N07 | Windward Village | M-10: la riva di Dorric, `c10_headmen` |
| N08 | Broken Reef | Riservato: arena dell'adaro, poi `c10_adaro_after` (10.4) |
| N09 | Scylla's Shelf | Vista sulla caverna e sul gorgo: S-ST3, `c10_strait` (10.3) |
| N10 | Whirl Lookout | Vista sul gorgo dalla rupe di fronte |
| N11 | Moon Water | Riservato: specchio di mare del Bakunawa, scena `c10_page` (10.6) |
| N12 | Road to the Floe | Uscita verso il capitolo 11 |

La scena 10.5, sul banco di sabbia nello script, ha il suo dialogo `c10_headmen` registrato nei luoghi N02 e N07: quando si collegano le missioni va deciso se si avvia da N06.

## 4. Come è costruito

- **Quote.** Il mare sta a 10 m. Banchina a 12,6 m, poi piani a 15,85, 19,1, 22,35, 25,6, 28,85 e 32,1 m: ogni salto è una scala del kit da 3,25 m su 7,8 m. La riva sopravvento ha due piani, a 13 e 16,25 m. `FLOORS`, `WEST_FLOORS` e `STAIRS` in `gen_strait.py` decidono tutto.
- **Mare fondo.** Fuori dal banco lo stretto è profondo dieci metri: Wren lo nuota con la testa fuori (piano `SwimDepth`, come nel lago di Stillmere), non cammina sul fondo.
- **Case.** 15 case fra porto (11) e riva sopravvento (4, color acqua), elencate in `HOMES` di `gen_harbour.py`. La torre delle maree è il faro.
- **Banchine.** Moduli di 3 m, con scalette e pontili, sul filo delle due rive.
- **Barche e mestieri.** Barche in secca e a galla, reti, pesce ad asciugare, nasse, panni e lampioni (pezzi `marsh_*` di Stillmere). Il ponte di corda viene da Cedar Deep, botti e panche da Hollow Plains.
- **Roccia.** 39 pareti scolpite in cinque luoghi (`ROCK_TILES`) e 6 modelli di masso; i punti dei massi stanno in `narrows_boulders.json`.
- **Piani invisibili.** `LevelDecks` copre piede e testa di ogni scala, i due capi del ponte e il passaggio dalla sabbia al pontile.
- **Acqua.** Un solo piano fino all'orizzonte, chiaro sulla sabbia e blu nello stretto; il gorgo (raggio 9 m) usa `assets/art/shaders/whirlpool.gdshader`.
- **Luce.** Giorno e notte (D-056), preset alba, mattino, mezzogiorno, tramonto e notte; il riposo li scorre in ordine.
- **Suono.** Il villaggio dei barcaioli su tutta la terra e la risacca lungo le due rive.

- **Interni.** Sedici stanze: nove sulla tavola approvata `narrows-interni-concept.jpg`, sette del 26/12/2026 (osservatorio e veleria sulle loro tavole approvate, le altre dalle case già in gioco). Le porte stanno in `narrows_rooms.json`; le case non elencate restano chiuse. La stessa stanza può stare dietro più porte, mai in due case vicine (`places`).

| Casa | Stanze | Cosa racconta |
| --- | --- | --- |
| Casa alta (`coast_loft_house`) | `nr_net_store`, `nr_loft_room` | Sotto si rammendano le reti; sopra, l'amaca e la grande finestra sul mare |
| Casa dei tamburi (`coast_gallery_houses`) | `nr_drum_house`, `nr_drum_up` | Chi costruisce e accorda i tamburi delle onde |
| Casa del sale (`coast_gallery_houses`) | `nr_salt_house`, `nr_salt_up` | Pesce ad asciugare, ghiaccio e sale; sopra, il letto fatto con una barca |
| Bottega delle conchiglie (`coast_shell_house`) | `nr_shell_shop`, `nr_shell_up` | Banco di conchiglie e coralli; sopra, la camera di chi ci lavora |
| Case nello scafo (`coast_boat_cabin_*`) | `nr_hull_cabin` | Una barca rovesciata: costole di legno, oblò, canne e reti |
| Osservatorio (`coast_terrace_observatory`) | `nr_observatory`, `nr_observer_home` | Il telescopio punta alla fessura della cupola; il ballatoio si percorre; dalla botola si scende nella casa del guardiano |
| Bottega della terrazza delle vele (`coast_row_workshop`) | `nr_sail_loft` | Una vela a metà cucitura scende dal soppalco sul tavolo lungo |
| Torre delle maree (`coast_tide_tower`) | `nr_tide_tower` | Il pozzo in contatto col mare muove la ruota di rame: si legge quanto è alta la marea |
| Casa della banchina (`coast_quay_house`) | `nr_quay_house` | Cucina di pescatori: il pescato sul tavolo, il camino, i letti a castello |
| Case alte del quartiere rosa (`coast_lee_tall`) | `nr_lee_house` | Chi costruisce aquiloni e segnavento prova il vento con un mantice |
| Casa rosa (`coast_house_pink`) | `nr_pink_house` | Due anziani, agrumi nel bow-window, marmellate per il porto |

## 5. Verifiche

- Interni: `production/qa/evidence/environments/narrows-interni-2026-12-23.jpg`, tavola approvata sopra e stanze nel gioco sotto; seconda serie `narrows-interni-nuovi-2026-12-26.jpg`.
- `tools/godot/verify_narrows.tscn`: una capsula percorre gli undici sentieri nei due sensi. All'ultima prova: 1 intoppo su 11 percorsi (una barca a remi sul sentiero della banchina). La barca è stata spostata nei dati, ma la prova non è stata ripetuta.
- `tests/unit/levels/test_narrows_layout.gd`: catalogo, pezzi e pareti presenti, ciclo delle luci, quote del porto e del banco, colori delle rive.
- `tools/godot/narrows_shots.tscn`: undici inquadrature per il confronto con il concept. Con il renderer software e qualità bassa: 850-1.410 chiamate di disegno, 1,6-2,4 milioni di primitive.
- `tools/godot/eight_vales_bench.tscn -- <out.json> all narrows`: costo di ogni parte sulla GPU vera.

## 6. Da fare

- Ripetere la prova a piedi.
- Riscolpire `lee` e `west`: la spiaggia è cambiata dopo la loro ultima scultura.
- Fedeltà al concept: case più vicine e più rosa, pozze di marea più azzurre, luccichio del sole sul mare, roccia più calda, vista dello stretto senza parete in primo piano.
- Caverna di Scilla: c'è solo la posizione (`cave` nel layout).
- Immagine di confronto in `production/qa/evidence/environments/` per la versione finale.
- Misura sul PC di Valerio contro i 16,7 ms a 2560 × 1440 (D-086).
- Collegare dialoghi, missioni e abitanti (compresi i luoghi di S-ST1 e S-ST2, che non hanno ancora un POI).

**Di altre sessioni:** arene di Bakunawa (N11) e adaro (N08), Scilla.

## La bassa marea

La sabbia scoperta dalla marea ha una pelle a parte (`src/levels/narrows/tide_flats.gd`, `assets/art/shaders/tide_flats.gdshader`): sabbia bagnata, pozze, bordi di schiuma, rigagnoli e onde lasciate nella sabbia, dal rumore in coordinate del mondo. Non ha collisioni e non cambia il terreno.

## La riva ovest: palafitte e saline

*24 dicembre 2026, tavole di estensione approvate da Valerio (PR 660, moduli “casa su palafitte” e “vasche del sale”). Skill usate: `level-design`.*

A nord del villaggio sopravvento, fra la rupe e il mare: tre case su pali nell'acqua (ballatoio, scala sul pontile, reti e barili sotto), un pontile di assi a filo della sabbia e cinque moduli di vasche con rastrello, cassa e mucchi di sale. Le case seguono i colori della riva di Dorric (muri d'acqua, imposte corallo), non il rosa della tavola.

| Cosa | Funzione |
| --- | --- |
| Sentiero `farshore` | Porto → banco di sabbia → villaggio sopravvento → pontile: la riva si raggiunge a piedi |
| N15 Salt Pans | Vista sulle saline; il sale spiega il pesce conservato sulle due rive |
| N16 Stilt Houses | Secondo punto di riposo della terra (scorre la luce), di fronte al porto |
| Raccolta | Giunchi, canne e canapa (`narrows_farshore_gathering.json`) |

Il sale non è ancora un materiale dell'inventario: aggiungerlo è una scelta di economia. Le porte delle palafitte sono soglie, senza interno.

File: `gen_farshore.py` (piana, pezzi, sentiero, luoghi), `tools/blender/village_kit/coast_farshore.py` (quattro modelli), `narrows_farshore.json` (catalogo). Foto: `tools/godot/farshore_shots.tscn`; confronto in `production/qa/evidence/environments/narrows-riva-ovest-2026-12-24.jpg`. Non misurato sul PC.

### Angoli e flora (tavole di dettaglio 3 e 4)

- Quattro angoli: argano del sale accanto alle vasche, sosta con panca sulla rupe, bucato a sud delle palafitte, approdo con barca in acqua.
- Dieci piante e rocce: salicornia, erba delle dune, rocce con balani, muschio e felci, aiuola, limone in vaso, bouganville, edera, rosmarino.
- La casa grande sull'acqua è rosa come nella tavola; le altre due restano verde acqua.

Prossimo passo, non fatto: usare le superfici 4K dei Narrows (PR 682: salt_crust, coral_plaster, fish_net) su saline e palafitte;
grotta, pontile e scala dell'approdo come nella tavola; il sale come materiale d'inventario (scelta di economia); misura sul PC.

## Vicino alle tavole (25/12/2026)

Immagini: `production/qa/evidence/environments/terra-alla-tavola-narrows-2026-12-25.jpg`. I dati stanno in quattro file che `gen_layout.py` unisce in coda:

- `extra_lee.py`: il quartiere rosa sul pendio, quattro strade in piano sostenute da muri a valle, scale fra una e l'altra.
- `extra_terr.py`: terrazze con case a filo sul lato a monte e passeggiata verso il mare; osservatorio con gradinata, orto e pergola.
- `extra_cave.py`: la grotta-approdo a ovest, raggiungibile a piedi dalla spiaggia.
- `extra_shore.py`: scogli al posto delle rocce verdi, battigia non più dritta, vicolo a Ponente.

In cima alla scala dell'affumicatoio una rampa invisibile di lato (`decks`) toglie un gradino di 23 cm che fermava chi scendeva.

**Secondo giro.** Immagini: `terra-alla-tavola-2-narrows-2026-12-25.jpg`. In `extra_lee.py` le righe `LIFE` mettono nelle quattro strade rosa bucato, reti ad asciugare, casse, corde e vasi, sempre contro il muro o il parapetto: al centro si passa. Casse appena scaricate accanto all'argano.
