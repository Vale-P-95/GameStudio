# Eight Vales, la valle più bassa: design del livello

> **Scelta di Valerio, 23/12/2026.** Il Simurgh è fuori dal gioco: il nido visto da V12 (EV-8) è da ridefinire. Dettagli nelle schede del bestiario.

*Capitolo 6, "Otto porte, otto tini". Pilota di 512 × 512 m, 22 dicembre 2026, sessione Ambienti. Fonti: `design/narrative/capitoli-atto2.md` (EV-1…EV-8), `design/art/art-direction.md` §9 (giada, ardesia, vermiglio, neve), concept 04 "gola di bambù" e 06 "borgo sul pendio", approvati da Valerio il 22/12/2026.*

**Skill usate:** `level-design`, `godot-genre-open-world`, `godot-scene-management`, `quest-narrative-coherence`.

**File:** `gen_layout.py` (fonte unica, con `gen_vale.py` e `gen_village.py`), `gen_rock.py` (pareti scolpite), `gen_mountains.py` (montagne attorno), `eight_vales_layout.json`, `eight_vales_map.png`. La scena è `src/levels/eight_vales/eight_vales_world.tscn`.

---

## 1. Idea

Si entra dal basso e si sale sempre: una gola chiusa e umida dove l'acqua fa tutto il rumore, poi il cielo che si apre sulle risaie, poi un borgo appeso sopra le nuvole. La valle più bassa è quella su cui cade sempre il sorteggio: la pianta lo dice, perché da ogni terrazza si guarda in su verso le altre.

- **Prima si vede, poi ci si arriva.** Dal guado si vedono insieme la pozza, le due cascate, il ponte rosso e la cima innevata: il percorso intero in un'inquadratura.
- **Niente in piano.** Dal guado (41 m) alla casa degli anziani (102 m) ci sono sei quote nella gola e undici ripiani nel borgo; ogni ripiano ha una scala, un muro e una vista sul precedente.
- **Il borgo è una scala a zigzag.** Fra la piazza del forno e la casa degli anziani si salgono 26 m in 48 m di profondità: otto rampe da 3,25 m che vanno e vengono lungo i muri a secco, come nel concept 06. Il lato a valle di ogni rampa è un muro di pietra (`FLANKS` e `LINKS` in `gen_village.py`), mai un terrapieno nudo.
- **Verticalità leggibile.** Vermiglio = passaggio (ponte, porte, lanterne). Giada = acqua. Neve = lontano.

## 2. Percorso

| Tratto | Dove | Lunghezza | Quote |
| --- | --- | --- | --- |
| 1 | Strada, guado a pietre, gradoni fino al riparo | 148 m | 40 → 46 |
| 2 | Cengia, scale scolpite, ponte rosso | 48 m | 46 → 53 |
| 3 | Taglio nella roccia, risaie, ponticello | 117 m | 53 → 73 |
| 4 | Il borgo, dalla piazza del forno alla casa di Old Tam e Old Edda | 136 m | 73 → 102 |
| 5 | Cresta dei pini e belvedere | 103 m | 102 → 115 |

Il ritorno breve scende dalla casa degli anziani lungo la rupe a ovest e riporta alle risaie: nessuna salita è un vicolo cieco.

## 3. Luoghi

| POI | Luogo | Funzione |
| --- | --- | --- |
| V01, V02 | Vale Road, Ford Stones | Ingresso e prima vista |
| V03 | Traveller's Shelter | Riposo R1 |
| V04 | Red Bridge | EV-4, di notte: il racconto vietato di Maren |
| V05, V06 | Rice Terraces, Cloud Edge | Viste sul borgo e sul mare di nuvole |
| V07 | Oven Square | EV-5: qui gli anziani delle valli si parlano |
| V08 | Water Mill | Storia: il mulino gira anche se nessuno porta grano |
| V09, V10 | Teahouse, Village Rest | EV-5 e riposo R2 |
| V11 | House of Old Tam and Old Edda | EV-1: i sette letti rifatti |
| V12 | Pine Ridge Lookout | EV-8: il nido del Simurgh, lontanissimo |
| V13, V14 | Poisoned Pass, Eight Gates Field | Riservati (EV-2 e EV-6): spazio lasciato libero, da progettare con la sessione dei combattimenti |

## 4. Come è costruito

- **Lastre e gradini.** Ogni gradino, lastra da lastricato e sasso da guado è una pietra sola, con roccia propria (`M_HP_ValeSlab`): il disegno a file di sassi resta ai muri.
- **Rocce.** Pareti, ciglio e rupe sono scolpiti in coordinate di livello (`rock_sculpt.py`, lo stesso di Cedar Deep) e lasciano liberi sentieri, scale e cascate.
- **Acqua.** La pozza è un foglio a sé a quota 40: si nuota solo lì. Il torrente e il ruscello seguono il terreno; le due cascate (`Waterfall`) hanno schiuma, spruzzi e l'arcobaleno che si vede solo con il sole alto.
- **Lontano.** Catene innevate cotte nel cielo (`tools/art/sky/ranges/eight_vales.py`, luce del sole del momento); `HighHorizon`: mare di nuvole a quota 24 e pinnacoli, che seguono la luce dell'ora.
- **Distanze di dettaglio.** Bambù, aceri e pini cambiano modello a 16 e 46 m, il sottobosco a 12 e 30 m (`lod` e `cell` in `eight_vales_objects.json`).
- **Suoni.** Vento di montagna ovunque, lo scroscio ai piedi delle due cascate, il ruscello lungo il borgo. Sono i suoni già presenti di Pianure e Cedar Deep: la valle non ha ancora un tema suo.

- **Interni.** Quattordici stanze per undici case, sulla tavola approvata `eight-vales-interni-concept.jpg`. Le porte stanno in `eight_vales_rooms.json`.

| Casa | Stanze | Cosa racconta |
| --- | --- | --- |
| Casa verde | `ev_slope_house` | La casa sul pendio: il fianco della montagna fa da parete, il focolare sta nella roccia |
| Forno | `ev_bakery` | Cucina a due bocche, cestelli per il vapore, panini piegati a mano |
| Bottega d'angolo | `ev_corner_shop` | Sete, spezie, ombrelli di carta appesi; due porte sulla strada |
| Mulino | `ev_water_mill`, `ev_mill_loft` | La ruota e le macine ci sono, la tramoggia e i sacchi sono vuoti (V08) |
| Casa del tè | `ev_teahouse`, `ev_teahouse_up` | Banco sotto la tettoia d'ardesia, veduta sulle terrazze; sopra, stuoie per chi passa la notte |
| Casa rossa del vicolo | `ev_weaver_house` | Chi tesse: telaio, arcolaio, matasse |
| Casa rossa sul ripiano | `ev_elders_house` | Old Tam e Old Edda (EV-1): sette letti rifatti, sette nastri, sette paia di scarpine; i cuscini usati sono due |
| Casa col balcone | `ev_balcony_house`, `ev_balcony_up` | Cucina sotto, camera e panni tinti sopra, con la porta sul balcone |
| Bottega del tè | `ev_tea_shop` | Graticci di foglie, tavolo della cernita, bilancia; due porte |
| Torretta della porta | `ev_gate_room` | Chi sta di guardia qui aspetta i viandanti: il gong per annunciarli, il registro dei passaggi, i mantelli di paglia, gli stivali in fila e le lanterne di carta da finire. |
| Padiglione ottagonale | `ev_pavilion_room` | Il posto dove il villaggio si ferma: panche sotto le vetrate, una partita di pietre lasciata a metà, la cetra, i nastri con le campanelle. |

Secondo giro grafico (23/12, tavole 35 e 37):

- risaie con un velo d'acqua per campo e muretti a secco con bordo erboso (`rice_banks.gd`), niente prato dentro i campi;
- pinnacoli con pini e vecchi ponti nel mare di nuvole (`far_spires.gd`, posizioni in `eight_vales_far.json`);
- oggetti di scena variati accanto a case e sentieri: rastrelliere, ceste, covoni, legna, lanterne, fioriere (`vale_props.gd`, posizioni in `eight_vales_props.json`). Non hanno collisione.

Terzo giro (23/12, tavole 136-153): modelli Blender del kit del villaggio (`eight_signs.py`, `eight_goods.py`, `eight_land.py`, `eight_green.py`, `eight_edge.py`), con collisione dove serve. Sono piazzati da `place_props.py` (scrive `props_placed.json`), fuori dalla gola per non pesare lì; l'arco di roccia sta di lato rispetto al sentiero, verso la valle. Dalle vedute 150-153 sono entrati la fortezza sulla vetta (`far_spires.gd`), le ringhiere rosse, i paletti con catena e qualche chiazza di neve. Restano da migliorare: le pietre dell'arco, ancora sfaccettate e scure, e la neve, ancora poca.

## 5. Verifiche

- `tools/godot/verify_eight_vales.tscn`: quote dei luoghi, acqua, riposi e una capsula delle dimensioni di Wren che percorre tutti i sentieri nei due sensi.
- `tests/unit/levels/test_eight_vales_layout.gd`: catalogo, linee di vegetazione, luci, cascata.
- `tools/godot/eight_vales_shots.tscn`: le inquadrature dei due concept e le altre viste.
- Immagini: `production/qa/evidence/environments/eight-vales-concept-2026-12-23.jpg` (concept 04 e 06 a sinistra, gioco a destra, sotto le risaie dall'alto e dal sentiero).
- Risaie: i ripiani seguono le curve di livello del terreno (`gen_vale.py`, funzioni `rice_*`, con `skimage.measure.find_contours`); su ogni ciglio corre un argine di terra (`src/levels/eight_vales/rice_banks.gd`), le file di riso stanno solo sulla parte piana.
- Peso (triangoli visibili più ombre, 720p): scala della gola 3,8 milioni, gola 3,4. Le pareti di roccia fanno ombra da un livello di dettaglio leggero (`GorgeWalls.SHADOW_DETAIL`) e il terreno non fa ombra propria. Bambù, iris e sottobosco stanno in celle da 10 m vicino al giocatore; oltre 60 m una cella da 40 m disegna tutto insieme (`ObjectPlacer`, `MERGE_FROM` e `MERGE_CELL`).
- Le viste si scattano una per processo: con due viste di fila l'erba della prima resta sospesa nella seconda.

## 6. Vicino alle tavole (25/12/2026)

Immagini: `production/qa/evidence/environments/terra-alla-tavola-eight-vales-2026-12-25.jpg`.

- `extra_gola.py`: roccia scavata dietro le due cascate, al posto del terreno a gradoni.
- `extra_valle.py`: sei luoghi di lavoro lungo la strada e il rio (casa da tè, giardino della luna, tintoria e altri).
- `extra_erem.py`: l'eremo del campanaro sul ciglio, dove prima c'era solo il pendio; si raggiunge dal sentiero della cresta.
- Il mulino del borgo riceve l'acqua da un canale e la restituisce al rio.

## 7. Il borgo aperto sul vuoto (26/12/2026)

Immagini: `production/qa/evidence/environments/eight-vales-tavola-2026-12-26.jpg` (stessa inquadratura della tavola 06).

- **Vuoto a destra:** il ciglio a nord-est è abbassato e senza abeti. È la direzione in cui lo sguardo esce dal borgo.
- **Una sola salita:** scala larga in diagonale dal lastricato alla casa da tè, con parapetti di pietra. Le case si affacciano sulla scala, di tre quarti.
- **Gerarchia:** la casa da tè (scala 1,42) è la sagoma più alta; padiglione e ponte coperto la seguono, le botteghe stanno sotto.
- **Porte:** ponte coperto, casa da tè, forno e casa col balcone sono stati liberati da parapetti, panche e vuoti sulla soglia. Dopo ogni spostamento si lancia `doors_check.gd -- eight_vales`.
- **Muri:** nessun tratto dritto lungo. Il ciglio cambia quota, gli spigoli hanno un torrione tondo, dove il muro è alto la fila bassa sporge a gradino, e la roccia viva interrompe la muratura. Lungo le scale il parapetto sale con i gradini.
- **Muschio:** cuscini con pietra nuda in mezzo, mai un cordone continuo sul ciglio.
