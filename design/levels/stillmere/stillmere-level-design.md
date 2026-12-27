# Stillmere: design del livello

Prima terra di *The Last Word of the Bestiary* e livello del vertical slice (prologo ridotto più atto I, 60-90 minuti). Il documento è scritto per due lettori: Valerio, che decide, e la sessione che costruisce il prototipo Godot, che deve poter lavorare senza chiedere.

**File collegati** (tutti in `design/levels/stillmere/`)

| File | Cosa contiene |
| --- | --- |
| `stillmere_map.svg` / `.png` | Mappa del livello con legenda, POI, percorso critico, perimetro dello slice |
| `stillmere_arenas.svg` / `.png` | Pianta in scala delle tre arene |
| `stillmere_layout.json` | Fonte dati per Godot: POI con coordinate e quota, percorsi, arene, percorso critico |
| `gen_layout.py` | Genera mappa, arene, JSON e heightmap `stillmere_height.r16` (4,7 MB, non versionata). Lanciarlo dopo ogni modifica al layout |

Fonti usate: `design/narrative/` (scaletta, `vertical-slice.md`, `vertical-slice-script.md`, `lore-stillmere.md`, `story-bible.md`, `regioni-e-creature.md`, `missioni.md`), `docs/quest-registry.md`, `docs/world-lore.md`, `design/bestiary/bestiario.md` (schede di hodag, kappa, Tarantasio, uomo selvatico), `design/art/esplorazione-stile.md`, ADR 0001 e 0002. `design/mechanics/meccaniche-di-gioco.md` (PR 31 e 40), allineato il 20 dicembre 2026. L'art bible non esiste ancora: ciò che ne dipende è marcato **[da allineare]**.

Convenzioni: coordinate Godot (X est, Z sud, nord = -Z, Y su), 1 unità = 1 m, origine al centro del terreno, acqua a Y = 0. `S` = nel vertical slice, `F` = gioco completo (si riserva lo spazio, si costruisce solo la sagoma).

---

## 1. Concept del livello

### 1.1 Idea in una frase

Un lago basso e nebbioso dove tutti hanno paura di un drago che nessuno ha mai visto, e dove ogni creatura ha un racconto più lungo della sua pagina.

### 1.2 Tema, emozione, regola di leggibilità

| Voce | Scelta |
| --- | --- |
| Tema | La paura ereditata (da `regioni-e-creature.md`) |
| Emozione per atto | Cap. 1 competenza ("so fare questo mestiere"), cap. 2 curiosità e primo dubbio, cap. 4 trionfo poi gelo |
| Tono | Fiaba calda con una burocrazia fredda che preme. Meraviglia prima, minaccia poi, mai grimdark |
| Verbo del livello | **Catalogare**: studiare, affrontare, riportare nel libro |
| Regola di leggibilità del mondo | **Carta bianca = tagliato. Nero = corretto dalla Cancelleria. Giallo malato = fiato del drago.** Il bianco carta si usa nel livello solo per avvisi della Cancelleria e per le parti tagliate delle creature, così il giocatore lo associa subito a "qualcuno ha tolto qualcosa" |
| Cosa il livello deve far sentire | Piccolezza davanti al lago, calore del villaggio contro la nebbia, un'ombra amministrativa che arriva in barca |

### 1.3 Le quattro domande del slice e dove trovano risposta

| Domanda (`vertical-slice.md`) | Dove nel livello |
| --- | --- |
| 1. Studiare, affrontare e riportare è divertente? | Tre cacce con tre verbi diversi: S06 (studio e scontro), S08b (inchino), S10 (grande scontro) |
| 2. La pagina che si riempie si capisce? | Ogni indizio è un luogo con un trigger e una riga di pagina: S06b, S06c, S06d, S08a, S04d |
| 3. Le parti bianche come carta si leggono? | Scena della Cancelleria al molo, S04a, con luce serale piatta e fondale scuro |
| 4. La correzione lascia voglia di sapere cosa manca? | Chiusura al fuoco R1: l'ultima scena sta nel punto più calmo del livello |

### 1.4 Flusso e ritmo (60-90 minuti)

Il livello è un **hub con tre raggi e un anello**: il villaggio (The Landing) è la base, ogni caccia parte da lì e ci ritorna. Il tempo **scorre** (D-056, supera la D-032): un giorno intero dura 24 minuti reali, con alba, tramonto, luna e stelle. La storia resta in controllo: ogni scena porta l'orologio all'ora del suo preset, la sosta di lettura fa avanzare al preset seguente e il tempo atmosferico (coperto, Sink) ferma l'orologio.

| # | Momento (script) | Luogo | Preset luce | Min | Ritmo | Intensità 0-1 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Arrivo, scena 1.1 | S01 → S04a | Alba nebbiosa | 5 | Quiete e scoperta | 0,1 |
| 2 | Tracce, odore, verso (1.2) | S05 → S06b-d | Mattina nebbia che si alza | 8 | Scoperta | 0,3 |
| 3 | Hodag, ferita nera, binding (1.3-1.4) | S06e | Mattina | 7 | **Tensione 1** | 0,7 |
| 4 | Lettura al fuoco (1.5) | S04f | Sera | 3 | Quiete (salvataggio) | 0,2 |
| 5 | Uomo selvatico, tracciamento (2.1) | S07a-d | Mattina del giorno dopo | 10 | Scoperta e dubbio | 0,3 |
| 6 | Guado e kappa (2.2-2.3) | S08 | Tramonto | 9 | Gioco, poi comicità | 0,5 |
| 7 | Passaggio al santuario, prima vista della costola | S09 | Crepuscolo | 4 | Scoperta, presagio | 0,2 |
| 8 | Lettera e racconto di Gran (3, 4.1) | S04a, S04d | Mattina, poi sera | 6 | Disagio | 0,2 |
| 9 | Preparazione facoltativa (4.2) | S07c, S09d, S09c | Pomeriggio coperto | 5 | Quiete tesa | 0,2 |
| 10 | **Tarantasio** (4.3) | S10 | Cielo coperto, luce piatta giallastra | 12 | **Boss** | 1,0 |
| 11 | Cancelleria e scelta (4.4-4.5) | S04a, S07a | Sera, lanterne | 7 | Tensione fredda | 0,6 |
| 12 | Cosa manca (4.6) | S04f | Notte | 2 | Quiete finale | 0,1 |

Totale sul percorso critico circa 78 minuti, di cui circa 12 di cammino. Gli oggetti facoltativi aggiungono 10-15 minuti. Il percorso critico misura **3.174 m** (circa 11 minuti a 4,5 m/s): il tempo vero lo fanno le attività, non la strada.

**Controllo di ritmo** (regole della skill `level-design`, applicate a mano alla tabella): si apre con un beat di insegnamento (1); mai due beat ad alta intensità di fila (0,7 poi 0,2); c'è un beat di riposo con sosta (9) subito prima del climax (10); il climax è seguito da una scena fredda e poi da una quiete. Passa tutte e tre le regole. Va ripetuto quando il prototipo darà i tempi reali.

**Sorveglianza del tempo.** Nessuna pioggia nello slice. La pioggia forte indebolisce chi è fatto d'inchiostro ed è l'indizio 7, riservato ai capitoli 5-7. Nello slice solo nebbia e cielo coperto.

### 1.4b I primi 15 minuti (proposta `onboarding-15-minuti.md`, valutata il 21 dicembre 2026)

Il livello regge la sequenza proposta dalla sessione Ispirazioni. Verifiche sul layout:
- **Camminata.** Road Gate → The Landing sono 517 m (circa 115 s) e Landing → radura dell'hodag 346 m (circa 77 s): la tabella dei 15 minuti ci sta senza spostare nessun POI. Le tre tracce (S06b, S06c, S06d) distano già circa 45-50 m una dall'altra lungo la passerella, non 100 m: con i 2,5 minuti dello studio il ritmo regge comunque.
- **Scena 1.1 a 90 secondi.** Accettata: la camminata dal cancello al molo occupa i primi 3 minuti (con la lettura della pagina sulla strada), la scena al molo dura 90 secondi. Serve un solo trigger nuovo, **`s1_road_page`**, sulla strada tra S03 e S04a, circa (-180, 280): è la sosta in cui Wren apre il quaderno. La aggiungo al layout quando il Prototipo conferma il formato dei trigger.
- **Fase 2 dell'hodag non giocata la prima volta.** Compatibile con l'arena: Resolve a zero in fase 1 non richiede spazio nuovo, e la fase 2 (carica e verso, rosso da schivare) resta per la ripetizione o per chi non catalogherà subito. Il passo 7 del blockout (arena dell'hodag) deve prevedere un interruttore `phase_2_enabled`.
- **Sangue nero alla prima ferita.** Resta opzionale come proposto: non cambia lo spazio.
- **Nessuna morte nei primi 8 minuti.** La passerella (S05) non ha vuoti letali: caduta in acqua bassa con ritorno sulla tavola.


---

## 2. Mappa

La mappa è `stillmere_map.png`/`.svg`. I valori esatti sono in `stillmere_layout.json`.

### 2.1 Dimensioni (realistiche per uno sviluppatore solo)

| Misura | Valore | Motivo |
| --- | --- | --- |
| Terreno totale | 1.536 × 1.536 m (6 × 6 regioni Terrain3D da 256 m, 1 m per vertice) | Potenza di 2, memoria ridotta (circa 30 MB di regioni) |
| Nucleo giocabile di Stillmere (gioco completo) | 1,2 × 1,2 km dentro un terreno di 1,5 km | Le meccaniche fissano Stillmere a circa 1,5 × 1,5 km: il resto è cresta di bordo e nebbia |
| Area giocabile del vertical slice | circa 0,67 km² | Metà del nucleo: il lago nord, la rocca e il mulino sono fuori |
| Percorso critico | 3.174 m, 8 tratti | Vedi sotto |
| Distanza massima tra percorso critico e un POI dello slice | 113 m (circa 25 secondi a 4,5 m/s) | Obiettivo della skill open-world: un POI ogni 30 secondi |
| Raggio hub | tutto a meno di 350 m dal molo del villaggio | Ogni caccia è una gita breve da casa |

Il lago è un'ellisse di 660 × 480 m al centro. Circa metà (la parte nord) nello slice è **vista ma non raggiungibile**: canne fitte con collisione (la filastrocca dei bambini: "tre per le canne dove non vai mai da solo"), nebbia. Dà scala al lago senza costruirlo.

### 2.2 Zone

| Zona | Dove (m) | Carattere | Fase |
| --- | --- | --- | --- |
| Approach | strada sud, da (-140, 590) a (-145, 442) | Strada rialzata nella nebbia, una sola direzione, ritmo calmo | S |
| The Landing | (-235, 70), raggio 60 | Villaggio di barcaioli su palafitte e piattaforma rialzata a +0,95 m. Hub, fuoco R1, molo | S |
| Cut Woods | (-400, -150) | Palude con ceppi e alberi tagliati, passerella da 247 m, radura dell'hodag | S |
| Wild Man's Woods | (-380, 300), colline a +36 m | Boschi in salita. Più alto, asciutto, luce che filtra: contrasto con la palude | S |
| The Ford | (20, 350) | Torrente Slow, mandriano, guado del kappa | S |
| Shore Road e Bone Shrine | strada a sud del lago, santuario (150, 128) | Passaggio che introduce il lago e la costola | S |
| The Sink | ellisse (60, 10), 340 × 280 m | Arena di Tarantasio | S |
| Wyrmcrest Crag e Keep Road | (430, -440) | Rocca di Lady Ilda. Modello vero, lo stesso della Sentina (`wyrmcrest_keep.gd`), con il portone chiuso in fondo alla strada | F |
| North Reeds | (250, -230), (-120, -290) | Whisper Reeds (kelpie corretto, M-03), rifugio degli Unbound | F |
| West Bog | (-515, -40) | Still Pool, rusalka (S-AQ1) | F |
| Mill Creek | (-545, -335) | Pulpwater Mill (cap. 7, D-041) | F |

### 2.3 Landmark (visibili da lontano, per orientarsi senza minimappa)

| Landmark | Dove | Si vede da |
| --- | --- | --- |
| Costola del santuario (bianca, alta più di una porta) | (150, 128) | Tutta la riva sud e dal belvedere S07g. È il punto più chiaro del livello |
| Lanterna del villaggio (luce calda in nebbia) | (-210, 93) | Dal ponte S02 e dalla strada. Guida l'arrivo |
| Crinale delle colline con la quercia del confine | (-310, 205) | Dal villaggio: indica "il bosco" |
| Rocca di Wyrmcrest | (428, -440) | Da tutto il lago, in nebbia. Si arriva fino al portone, che resta chiuso |
| Belvedere dei boscaioli (piattaforma a 3 m) | (-360, -168) | Dalla passerella del Cut Woods |

### 2.4 Percorso critico (tratti numerati sulla mappa)

| # | Tratto | m | Scena all'arrivo |
| --- | --- | --- | --- |
| 1 | Road Gate → The Landing | 517 | `s1_landing` (S04a) |
| 2 | Landing → radura dell'hodag per la passerella | 346 | tracce, odore, verso, `s1_first_wound`, `s1_binding` |
| 3 | Radura → fuoco R1 | 351 | `s1_rest` |
| 4 | Landing → Boundary Oak → radura dell'uomo selvatico | 297 | `s2_wild_man`, `s2_wild_man_book` |
| 5 | Pista del cervo, dalla radura al guado | 520 | `s2_ford`, `s2_kappa` |
| 6 | Guado → santuario e Pim's Perch | 226 | prima vista della costola |
| 7 | Santuario → Landing | 435 | `s3_letter`, `s4_gran` |
| 8 | Landing → santuario → arena | 482 | `s4_binding` |

Dopo il binding la scena `s4_redactor` parte con dissolvenza sul molo S04a, senza tragitto a piedi: la barca della Cancelleria arriva "la stessa sera".

### 2.5 Percorsi opzionali e scorciatoie

| Percorso | Da → a | Come si apre |
| --- | --- | --- |
| Old goat path | Radura dell'uomo selvatico → villaggio, 237 m | Si apre dal basso: una corda cala dal sentiero la prima volta che si scende. Scorciatoia in discesa, unidirezionale finché non si arriva dall'alto |
| Causeway dei barcaioli | Villaggio → santuario sul lato lago | Si attraversa una volta camminando; poi compare l'asse mancante |
| **Barchino (punt)**, rotta `punt_lane` | Molo S04h → santuario S09f, 260 m (a piedi 440 m) | Traversal tipico di Stillmere (meccaniche): barca a pertica solo su canali e lago. Si prende dai barcaioli dopo la prima caccia. Mai obbligatorio: **P2, rimandabile dopo lo slice** (I-45), perché il livello non ne dipende |
| Pontile S02 → binario delle canne | Ponte → pista del cervo | Libera dall'inizio, ma poco segnalata: premia chi esplora |
| Posti di ormeggio (8) in The Sink | Isole del lago | Richiedono **River grip** (Passage del kappa). Mai sul percorso critico |
| Belvedere S07g | Collina a ovest | Facoltativo: primo sguardo su tutta la terra |

### 2.6 Punti di riposo (lettura a riposo = salvataggio)

| ID | Dove | Quando si incontra |
| --- | --- | --- |
| R1 | Fuoco accanto alle barche, villaggio (-210, 93) | Hub |
| R4 | Fuoco dei boscaioli, Cut Woods (-345, -100) | Subito prima dell'hodag |
| R2 | Fuoco del mandriano, guado (45, 372) | Prima del kappa |
| R3 | Lanterna del santuario (145, 175) | Prima del boss |

Il viaggio rapido (meccaniche) è solo tra rifugi già letti: nello slice due, **R1 e R3**, via barchino dei barcaioli. R1 ha il **banco del rifugio** (esche e bende).

Distanza massima tra due soste lungo il percorso critico: circa 520 m (da R1 a R2 passando dal bosco). In ogni sosta niente combattimento.

### 2.7 Gating morbido con i poteri

Nel slice **nessun punto del percorso critico richiede un Passage**. Un Passage apre solo scorciatoie e segreti, così non esistono soft lock da potere mancante (regola della skill `level-design`: verificare l'ordine, non solo la connessione).

| Potere (scheda del bestiario) | Quando arriva | Cosa apre nel livello |
| --- | --- | --- |
| **Bellow** (hodag): ruggito che stordisce e fa fuggire le creature piccole | Capitolo 1, dopo l'hodag | Stormi e nidi che bloccano sentieri minori nel Cut Woods e vicino al santuario: scacciarli rivela un testo di lore e una scorciatoia |
| **River grip** (kappa): tira un nemico o se stessi sull'acqua, per tratti brevi | Capitolo 2 | I 8 pali d'ormeggio in The Sink, un guado alternativo sullo Slow, due sassi-isola vicino al ponte |
| **Marsh breath** (Tarantasio), non usabile nello slice | Dopo il boss | Gioco completo: attraversare banchi di nebbia da febbre che chiudono la strada della rocca |
| **Tracciamento** (abilità, uomo selvatico) | Capitolo 2 | Tracce facoltative: tane, un nido, la via per S-AQ3 |

---

## 3. Punti di interesse, quest, scene e lore

L'elenco completo con coordinate e quota è nel JSON (43 POI, 36 dello slice). Qui la lettura per luogo. I nomi delle scene sono i titoli del file `design/narrative/dialogue/vertical_slice.dialogue`: usarli come ID dei trigger.

### 3.1 The Landing (villaggio dei barcaioli)

| POI | Contenuto | Scena o missione | Lore collocato |
| --- | --- | --- | --- |
| S04a Landing Stone e molo | Barcaiolo e Pim; lettera di Ilda; barca della Cancelleria. Il molo è lungo 52 m, la barca 14 m | `s1_landing`, `s3_letter`, `s4_redactor`, `s4_choice` (M-01, M-04) | Pietra "HERE THE LORD OF WYRMCREST LANDED..." con il graffio *no he didnt*; boatman's pole |
| S04b Boatmen's Hall | Stanza 9,9 × 7,5 m con tavolo e bacheca | Barks | Tally dei barcaioli (ultima pagina), fair bill, le battute di sottofondo |
| S04c Oldest House | La casa più vecchia, architrave | Aggancio S-AQ3 | Architrave con l'uomo selvatico dipinto: "I am a wild man by nature..." |
| S04d Drying Racks | Griglie per il pesce | `s4_gran` | Lettera mai spedita (sorella di Pim) |
| S04e Pim's House | Finestra illuminata, Gran si sente e non si vede | S-AQ1 (F) | |
| S04f Reading Fire R1 | Fuoco tra le barche | `s1_rest`, `s4_end` | Filastrocca dei bambini sullo scafo; manuale *The Keeping of Pages* |
| S04g Bambini | Fischietti di canna **verde** | | Reed whistle |

**Case visitabili.** Diciassette palafitte hanno interni arredati (22 stanze): elenco e posizioni in `src/levels/stillmere/data/stillmere_rooms.json`. Tra queste la casa più antica (S04c), la sala dei barcaioli nella casa a timpano accanto a S04b e il cantiere delle barche. La casa di Pim (S04e) resta chiusa: Gran si sente e non si vede. Dal 23/12/2026 le diciotto case su palafitte sono più grandi, 1,3 volte in pianta e 1,15 in altezza, perché dentro ci sia spazio per camminare (`HOUSE_GROW` in `gen_layout.py`). La porta resta al suo posto sul pontile e la casa cresce all'indietro.

### 3.2 Cut Woods e radura dell'hodag

| POI | Contenuto | Scena | Lore |
| --- | --- | --- | --- |
| S05 Passerella | Tavole su palude, 247 m. La terza tavola è marcia: lo dice Pim (il giocatore vede la tavola incrinata, non cade se guarda) | M-01 | |
| S06a Boundary Stone | Pietra di confine | | "Felled by leave of the keep... it watches you do it" |
| S06h Fair Wagon Wreck | Carro da fiera marcio | | Fair ticket, fair bill |
| S06b Gouged Stumps | Ceppi con due solchi alla stessa altezza | `s1_tracks_found` | Linea di pagina: "Horned, with a row of spines" |
| S06c Reek Vent | Nube gialla bassa, odore | `s1_smell_found` | Linea: "A sickening smell goes before it" |
| S06d Woodcutters' Lookout | Piattaforma a 3 m sulla radura | `s1_bellow_heard` | Linea: "Hides in marsh and cut woods..." |
| S06f Fuoco R4 | Il bosco tagliato è dove si trova la pertica con roncola in asta (famiglia Pole), prima arma dello slice | | |
| Cerchio delle fate (-351,5, -107) | Giunchi piegati tra le tife, 9 m a ovest del fuoco R4; tre fate, danza dal tramonto all'alba | | Scheda Fate; `src/levels/stillmere/fairy_ring.gd` |
| S06g Hodag Lair | Cassa da fiera di legno e filo di ferro, tenda a brandelli | | "wood and wire. We had all seen it move": la tana è il trucco dell'hodag raccontato dal mercante |
| S06e Cut Clearing | Arena | `s1_first_wound` (sangue nero), `s1_binding` | |

Le tre tracce sono tre luoghi in una sequenza da quasi-tutorial (circa 100 m uno dall'altro), ognuno con un indizio fisico visibile ancora prima di aprire la pagina.

### 3.3 Wild Man's Woods

| POI | Contenuto | Scena |
| --- | --- | --- |
| S07a Trailhead (-265, 150) | Inizio del sentiero. **Dopo la scelta di `s4_choice` l'uomo selvatico aspetta qui**, a 110 m dal molo | `s4_wild_man_catalogue` / `s4_wild_man_spare` |
| S07b Boundary Oak (-310, 205) | Quercia enorme. Incontro: "You smell of book" (indizio 4) | `s2_wild_man` |
| S07c Wild Man's Glade (-410, 310) | Il suo campo. Sfoglia il Bestiario e vede la pagina bianca (indizio 5). Consiglio prima del lago | `s2_wild_man_book`, `s4_wild_man_advice` |
| S07d Deer Drinking Place (-300, 428) | Prima tappa del tracciamento: segni sul fango | tutorial di tracciamento |
| S07e Herders' High Pasture | Capanna e pressa del formaggio | Lore, S-AQ3 |
| S07g Hill Crest | Belvedere | Nessuna scena |
| F08 Washers' Brook | Anguana | S-AQ2 (F) |

**Tutorial di tracciamento** (l'uomo selvatico: "Try the deer"): la pista del cervo (520 m) va dalla radura a S07d, segue lo Slow sotto il ponte S02 e arriva al guado S08. Serve a tre cose: insegna il verbo, fa attraversare il bosco senza combattere e porta al guado senza una freccia sulla mappa.

### 3.4 The Ford

| POI | Contenuto | Scena | Lore |
| --- | --- | --- | --- |
| S08a Drover's Camp (R2) | Il mandriano che ha perso due buoi | `s2_ford` | Detto dei pastori sulla pressa |
| S08b The Ford | Guado e arena | `s2_kappa`, `s2_kappa_after_fight` | Palo **BOW FIRST**, più vecchio del villaggio |
| S08c Offering Ledge | Sasso piatto | Offerta di cetrioli | Spring cucumber |
| S08d Cucumber Patch | Orto: 4-6 cetrioli da raccogliere | | |

### 3.5 Shore Road, Bone Shrine, The Sink

| POI | Contenuto | Scena |
| --- | --- | --- |
| S09a Footbridge | Ponticello sul tratto finale dello Slow | |
| S09b Bone Shrine | Spit di 62 m; costola alta più di una porta | `s4_binding`. Iscrizione "These bones were great once. Leave the water where it lies." |
| S09c Shrine Lantern (R3) e Pim's Perch | Pontile sicuro, sosta | `s4_pim_shout` |
| S09d Bark Groves | Corteccia della febbre: gruppi vicino al villaggio e al santuario | Curativo |
| S09e Keep Road Barrier | Causeway allagato con canne gialle, chiuso fino a M-03. Pilastro con "ONCE IS PROOF" e un serpent token caduto | Limite morbido |
| S10 The Sink | Arena | `s4_binding` |

### 3.6 Missioni nel livello

Nello slice sono giocabili M-01, M-02, M-04 (M-00 è nell'Archivio, M-03 è rimandata). Le secondarie sono tutte rimandate, ma tre hanno già il loro posto.

| Missione | Dove | Vincolo di livello |
| --- | --- | --- |
| M-01 Il primo nome sulla pagina | S04a → S06 | Due soluzioni: scontro diretto, oppure trappola (tronchi su rampa, leva sul belvedere S06d). La trappola è nello slice (D-031) |
| M-02 Sai di libro | S07b → S08b | Due soluzioni: inchino o lotta. Il livello dà spazio a entrambe (vedi 4.2) |
| M-03 La guardia che non dorme | F: Keep, Whisper Reeds | Nel gioco completo apre la strada della rocca (S09e) |
| M-04 Il drago del lago | S10 | Scontro in acque profonde oppure in acque basse |
| S-AQ1 La sorella di Pim | F04 Still Pool, S04d | La lettera di S04d c'è già nello slice come seme |
| S-AQ2 Il nome dell'anguana | F08 | Rimandata |
| S-AQ3 Latte e segreti | S04c, S07e, S07c | **Nello slice (D-030)**: costa poco (nessuna creatura, solo dialoghi e uno scambio di oggetti), ripaga il tema "rispetto prima della caccia" |
| M-08, M-09 (ritorni a Stillmere) | F06 Mill, S10 | Vedi 4.5: l'arena deve poter cambiare con la pagina riscritta |

---

## 4. Arene e habitat

Le piante sono in `stillmere_arenas.png`. Le misure dei mostri sono proposte coerenti con le schede (hodag "grande", kappa "piccola", Tarantasio "enorme") (da confermare con gli asset).

### 4.1 Hodag: Cut Clearing (S06e)

| Voce | Valore |
| --- | --- |
| Centro | (-425, -178) |
| Forma | Ellisse 76 × 60 m, quota +0,55 m, pavimento di fango con segatura |
| Creatura | circa 4 m di lunghezza, 2 m al garrese, corna e fila di spine. Si nasconde, evita i boscaioli, ma carica quando è spinta |
| Coperture | 26 ceppi (0,6-1,0 m: coperture basse, saltabili), 6 tronchi abbattuti (6-9 m, copertura piena), 3 pozze (0,3 m, rallentano al 75%) |
| Ingressi | E, dalla passerella (-392, -150); SW, dal sentiero di selvaggina (-452, -150). Un'uscita sicura a ogni ingresso |
| Tana | (-462, -218): fuori dall'arena, il combattimento inizia quando la creatura ne esce |
| Piste di carica | Almeno 12 m liberi in 3 direzioni, per leggere la carica da lontano |
| Trappola (M-01, **nello slice**, D-031) | Leva sul belvedere (-360, -168), punto di caduta (-433, -184), rampa di 3 m |
| Tono | Tensione 1: la prima caccia, lo scontro più semplice del livello |
| Sangue nero | Il primo colpo subito dal giocatore in questa arena: telecamera lenta sul braccio, Pim a distanza di voce |

### 4.2 Kappa: The Ford (S08b)

| Voce | Valore |
| --- | --- |
| Centro | (20, 350), raggio 16 m |
| Torrente | Largo 22 m al guado, ghiaia a 0,4 m su una barra di 14 × 6 m, pozze a 1,3 m a monte e a valle |
| Creatura | Circa 1,1 m, ma la telecamera deve vederla: il piatto d'acqua sul capo è il punto di lettura, con riflesso |
| Punto dell'inchino | Sasso piatto di 3 m sulla sponda nord (8, 337): inchino con la creatura a 3-4 m |
| Lotta | La barra di ghiaia è l'unico terreno piano. Nessuna copertura (la lotta è corpo a corpo), 8 m liberi in ogni direzione |
| Tono | Gioco, poi lieve comicità; "prima creatura portata senza un colpo" |
| Sponda | Argine di 1,5 m sul lato sud: dà al kappa un posto dove scomparire dopo la lotta |
| Oggetti | Sasso delle offerte (0, 332): lasciare un cetriolo accorcia la lotta (facoltativo) |

### 4.3 Tarantasio: The Sink (S10)

Il drago (circa 28 m di lunghezza, testa a 3 m sul pelo dell'acqua nei punti bassi). Le tre fasi sono quelle di `meccaniche-di-gioco.md`, una per riga della pagina ("Devours. Fouls the air. Kill."). Qui lo spazio che ogni fase chiede.

| Fase (meccaniche) | Cosa chiede al livello | Dove |
| --- | --- | --- |
| 1. *Devours*: assalti dalle canne, morsi e affondi rapidi | Canne alte da cui esce, increspature leggibili sull'acqua, bordi dove schivare | Isole di canne verdi I1-I7 e piattaforma di acque basse. Il giocatore si muove a piedi o in barchino |
| 2. *Fouls the air*: nebbia di febbre che toglie stamina; il drago si sposta nella nebbia | Banchi di nebbia gialla, fumo o vento che li disperdono, bersagli per la fionda (sacche del fiato) | Canne gialle Y1-Y5 (si allargano del 30%), **3 bracieri di fumo di canna** sulle isole I1, I3, I5, creste dei relitti come appostamenti per la fionda |
| 3. *Kill*: si getta sulla riva, cariche e coda non parabili | Una riva su cui si getta, acque basse dove si incaglia e la postura cede, coperture piene | Banco di approdo accanto al santuario (150, 128) e **thin flats** (110, 95). Chi ha studiato le acque basse salta quasi tutta la fase |

| Zona | Quote | Funzione |
| --- | --- | --- |
| Bacino profondo, raggio 55 m | -2,6 m | Il drago si immerge; per Wren è nuoto con stamina doppia: serve a scappare dal fiato, non a combattere |
| Scarpata, 55-110 m | da -1,6 a -0,75 m | Passaggio tra bacino e piattaforma |
| Piattaforma di acque basse, 110-170 m | -0,3 / -0,75 m | Guadabile, lento (lo Stillmere-set dei Passage annulla il rallentamento) |
| Thin flats (110, 95), 150 × 80 m | circa -0,35 m | Acque sottili: il drago si incaglia |
| Banco di approdo (150, 128), 40 × 24 m | +0,45 m | Fase 3 e binding |

| Elemento | Quantità | Misura | Ruolo |
| --- | --- | --- | --- |
| Isole di canne verdi (I1-I7) | 7 | raggio 8-11 m | Riposo, vista, coperture basse |
| Canne gialle (Y1-Y5) | 5 | raggio 12-16 m | Fiato: tolgono stamina a chi ci resta |
| Relitti (W1-W4) | 4 | 9 × 3 m, alti 2,5 m | **Coperture piene** (nessun attacco colpisce attraverso le coperture) |
| Pali d'ormeggio (M1-M8) | 8 | | Ancoraggi del River grip e attracchi del barchino |
| Bracieri di fumo | 3 | | Disperdono la nebbia (fase 2) |
| Perch di Pim | 1 | (145, 175) | Bordo sicuro e sosta R3. Pim grida da qui (`s4_pim_shout`) |

**Accessi:** spit del santuario (principale, 150, 190), barchino da S04h, guado a ovest dal molo (-190, 70), causeway sud (40, 228).

**Leggibilità.** Il fiato si vede (nube gialla bassa, canne che ingialliscono). I segnali d'attacco hanno luce propria (bianco parabile, rosso inchiostro da schivare, regola delle meccaniche): il fondale del lago è quindi scuro e desaturato, per non coprirli.

**Resolve e racconto.** Le azioni "dal racconto" abbassano molto la Resolve (meccaniche): per Tarantasio sono le acque basse. Il livello le rende premianti: sulle thin flats l'incaglio dà una finestra lunga.

**Opzione B, approvata (D-029):** due paratie di drenaggio (60, 195), (-30, 185) abbassano l'acqua di 0,4 m e allargano le thin flats. Rispecchia il racconto (teme chi prosciuga le paludi) senza dire che il drago muore per questo.

### 4.4 Altre creature del livello (non nello slice)

Riservato il posto, nessun asset. Il kelpie corretto sta alle Whisper Reeds di notte, la rusalka allo Still Pool, l'anguana al Washers' Brook, il cuero nel lago aperto.

### 4.4b Le tre sorgenti di inchiostro vivo (D-042)

Per D-042 ogni creatura nasce da una **sorgente** (inkwell) nel suo ambiente: prima la creatura, poi il racconto. Il livello le mostra come tre punti di riferimento facoltativi, fuori dal percorso critico. Dati in `stillmere_layout.json` (`inkwells`, `kind: inkwell` nei POI, campo `inkwell` nelle tre arene) e sulla mappa (cerchio nero con anello oro).

| ID | Creatura | Posizione | Aspetto | Come si trova |
| --- | --- | --- | --- | --- |
| S06i | Hodag | (-448, -236), 20 m dalla tana S06g | Polla nera tra le radici del grande cedro tagliato, 4 m di diametro | Un filo nero parte dalla tana e porta alla polla. L'hodag la guarda prima della carica (segnale per il giocatore) |
| S08f | Kappa | (46, 304), 45 m a monte del guado | Sorgiva nera che alimenta lo Slow; fango liscio e scuro attorno | Seguendo l'acqua scura controcorrente dal guado (I-26: il filo d'inchiostro lungo la pista del cervo passa qui vicino) |
| S10i | Tarantasio | (40, -40), centro del bacino profondo | Macchia nera sul fondo, visibile dalla superficie come un'ombra che si muove | Solo vista: dalla riva o dal barchino. Nessuna immersione nello slice (nuoto nell'inchiostro costa doppia stamina) |

**Regole di livello.**
- **Una sorgente per creatura, mai spostata.** La creatura resta legata al luogo: le arene (4.1-4.3) non cambiano, la sorgente sta al loro margine o al centro.
- **Due stati** (`StillmereArenaState`, vedi 4.5): `alive` (inchiostro in movimento lento, particelle, filo nero) e `quiet` (liscio e fermo, nessun movimento). Dopo il binding la sorgente passa a `quiet`: è il segno visibile che "il corpo è fermo in una pagina" e che la terra è liberata. Con un ritorno a Stillmere (cap. 8) la pagina riscritta può farla ridestare in parte, come per canne e livello dell'acqua.
- **Nessuna sorgente grezza è utilizzabile.** L'inchiostro grezzo non scrive (bibbia): niente raccolta, solo lettura ambientale e una nota nel catalogo (I-03).
- **Leggibilità.** Colore blu-nero con anello oro (distinto dal bianco "cancellato", dal nero "annerito" della Cancelleria e dal giallo di Tarantasio): il nero fermo e liscio è l'inchiostro naturale, il nero con la retinatura è la censura.
- **Gating.** Nessun potere richiesto. Il tracciamento può evidenziare S06i e S08f; S10i è sempre visibile.

### 4.5 Ritorno a Stillmere (capitolo 8, "Le prime righe", D-041)

L'arena si ricostruisce con la pagina riscritta: se vince la versione dei barcaioli il drago è più aggressivo, se vince quella di Gran è più legato all'acqua. Il livello deve quindi poter **cambiare la densità delle canne** (canneti più fitti dopo il ritorno), il livello dell'acqua nell'arena e la presenza dei relitti. Tutto parametrico in un unico nodo `StillmereArenaState`.

---

## 5. Specifiche tecniche

### 5.1 Scala e metriche del giocatore

Valori in parte presi da `meccaniche-di-gioco.md` (scavalco, nuoto, schivata, arrampicata, barchino), in parte proposti (velocità, salto). Vanno misurati sul controller reale con il test di salto della skill `level-design` (adattato a `CharacterBody3D`) prima di fissare qualsiasi spazio sul percorso critico.

| Metrica | Valore proposto | Uso nel livello |
| --- | --- | --- |
| Capsula | raggio 0,35 m, altezza 1,75 m | Porte 1,1 × 2,1 m |
| Cammino / corsa / sprint | 2,0 / 4,5 / 6,5 m/s (lo sprint consuma stamina) | Tempi di percorso: la corsa è la base |
| Salto | Salto basso, senza doppio salto (meccaniche). Apice circa 1,1 m, gittata di corsa circa 3,6 m da misurare | Vuoti obbligatori ≤ 2,5 m (0,7 della gittata), facoltativi ≤ 3,3 m |
| Scalino automatico | 0,35 m | Soglie delle case |
| Scavalco automatico | ≤ 1,2 m (meccaniche) | Tronchi, ceppi, parapetti |
| Schivata | 20 stamina, 0,25 s di invulnerabilità | Corridoi di carica larghi almeno 3 m |
| Arrampicata | Solo superfici segnate dal mondo (scale di corda, travi) | Belvedere S06d con scala di corda |
| Pendenza camminabile | ≤ 40° | Colline, scarpate |
| Acque basse (≤ 0,4 m) | 85% | Pozze |
| Acque guadabili (0,4-0,9 m) | 65%, niente sprint | Piattaforma del lago |
| Acque profonde (> 1,3 m) | Si nuota consumando stamina; per l'inchiostro il doppio (Inkweight) | Bacino: attraversabile, ma costoso e senza combattere |
| Camera | Terza persona (Phantom Camera), braccio 4,0 m, minimo 2,2 m, FOV 65° | Canne ≤ 1,3 m lungo i percorsi, canne alte 2,5 m solo nelle zone vietate; le canne **non** collidono con la camera (layer dedicato) |

### 5.2 Griglia e moduli

| Elemento | Misura |
| --- | --- |
| Unità base | 1 m; griglia di costruzione 0,5 m |
| Modulo passerella | 4 × 1,6 m, a 0,35 m sopra l'acqua; tavole 0,25 m |
| Modulo molo | 4 × 2 m |
| Casa su palafitte | 6 × 8 m, colmo 5,5 m, palafitte 1,2 m |
| Chunk di scena | 8 × 8 chunk da 192 m coprono il terreno (si caricano per zona, non per griglia fitta) |

### 5.3 Piano Terrain3D (1.1.0, già in `addons/terrain_3d`)

I nomi di API sono da verificare sull'addon installato (v1.1.0-stable) prima di scriverli: il piano indica l'intento.

1. **Heightmap.** `python3 design/levels/stillmere/gen_layout.py` genera `stillmere_height.r16`: 1536 × 1536 campioni `uint16` little-endian, righe da nord a sud, altezza = -6 + v/65535 × 66 m (intervallo -6 .. 60). Importare con `Terrain3DUtil.load_image` (formato R16, `r16_range = Vector2(-6, 60)`, `r16_size = Vector2i(1536, 1536)`) e `Terrain3DData.import_images` a posizione `(-768, 0, -768)`, scala 1, offset 0.
2. **Regioni.** `region_size = 256`, `vertex_spacing = 1.0`, 6 × 6 regioni. Salvare in `res://src/levels/stillmere/terrain/`.
3. **Acqua.** Un unico piano a Y = 0 su tutta la pianura più i ruscelli come ribbon sopra i +1,5 m (nelle colline). Lo shader di acqua: profondità con `depth_texture`, normali scorrevoli, niente riflessi planari. Il terreno sotto lo 0 è già "acqua".
4. **Strati di texture** (12, albedo+altezza 1024² e normale+ruvidezza 1024²):

| # | Strato | Dove |
| --- | --- | --- |
| 0 | Torba scura (base) | Palude |
| 1 | Limo bagnato | Rive, fondo del lago |
| 2 | Erba di palude a ciuffi | Palude |
| 3 | Prato | Villaggio, pascoli |
| 4 | Humus e foglie | Bosco |
| 5 | Terra battuta | Strade, piazza |
| 6 | Ghiaia di torrente | Guado, ruscelli |
| 7 | Roccia | Pendenze > 40°, rocca |
| 8 | Segatura e trucioli | Radura dell'hodag |
| 9 | Fango giallastro (malato) | Sotto le canne gialle |
| 10 | Sabbia del fondo | Lago, acque sottili |
| 11 | Erba corta di colle | Colline |

5. **Pittura.** Base torba, auto shader per roccia sulle pendenze, poi pittura da script lungo le polilinee del JSON (`paths`: strade, sentieri) e dentro i cerchi/ellissi delle arene.
6. **Istanze.** Canne, erba e ceppi con l'istanziatore di Terrain3D o `MultiMeshInstance3D`; mai nodi singoli (regola open-world).
7. **Collisione e navigazione.** Collisione dinamica attorno alla camera. Navigazione solo nelle zone attive (villaggio, radure, guado, riva sud), non su tutto il lago.

### 5.4 Lista dei props modulari (priorità P0 = serve per il blockout giocabile, P1 = slice completo, P2 = rifinitura)

| Kit | Pezzi | Tri massimi | Quantità | P |
| --- | --- | --- | --- | --- |
| Passerelle | Modulo dritto, curva, scala, tavola marcia | 150 | 90 moduli | P0 |
| Palafitta | Casa A/B/C, tetto di canne, finestre | 800 | 12 case | P0 |
| Molo | Modulo, palo d'ormeggio, barca a remo, barca della Cancelleria | 600 (barca), 100 (resto) | 12 + 2 barche | P0 |
| Canneto | Ciuffo verde, ciuffo giallo, ciuffo basso | 60 | 40.000 istanze | P0 |
| Alberi | Ontano tagliato, ceppo, tronco abbattuto, albero vivo del bosco, quercia del confine | 300-1200 | 80 + 26 + 6 + 120 + 1 | P0/P1 |
| Pietre e ossa | Costola del santuario, pietra del molo, pietre del guado | 200-500 | 10 | P1 |
| Arredi del villaggio | Griglia essiccatoio, tavolo, rete, nasse, fuoco | 100-300 | 40 | P1 |
| Fuochi di sosta | Fuoco con ceppo e luce | 150 | 4 | P0 |
| Carro da fiera, gabbia di legno e filo | Gruppo | 900 | 2 | P1 |
| Relitti | Scafo semisommerso | 500 | 4 | P0 |
| Avvisi della Cancelleria | Foglio bianco su palo | 20 | 6 | P1 |
| Sagoma della rocca | Mesh a bassa risoluzione | 2000 | 1 | P2 |

### 5.5 Budget prestazioni (GTX 1660, 6 GB, 1080p, 60 fps)

| Voce | Budget |
| --- | --- |
| Tempo frame | 16,6 ms (GPU 13, CPU 8, con margine) |
| Triangoli visibili | ≤ 1,5 M |
| Draw call | ≤ 1.000 |
| VRAM | ≤ 4,5 GB, texture ≤ 3 GB |
| Ombre | Una luce direzionale, 3 cascate, distanza 150 m. Luci omni con ombra: 0. Luci senza ombra in vista: ≤ 12 |
| Nebbia | Nebbia di profondità e di altezza dell'`Environment`. Nebbia volumetrica spenta di default, opzione "Alta" |
| Illuminazione globale | Niente SDFGI. Ambiente dal cielo, poche `ReflectionProbe` |
| Post | Niente SSR. SSAO bassa. Scaling 3D con FSR 2.2 in modalità Qualità se si scende sotto i 55 fps |
| Vegetazione | `MultiMesh` con alpha scissor (niente blend). Distanza di visibilità 150 m, impostori oltre i 60 m. Overdraw massimo 2 strati di canne |
| Acqua | Un solo mesh grande con LOD a chunk, depth fade, nessuna rifrazione |
| Streaming | Zone come scene separate caricate con `ResourceLoader.load_threaded_request()` e aggiunte con `call_deferred`. Il lago e la collina non sono chunk: sono sempre presenti, a bassa risoluzione |
| Persistenza | Solo variazioni (cetrioli raccolti, trappole usate, scene viste), non lo stato del mondo |
| Misura | Prima di ogni PR di prototipo: profiler, screenshot in `production/qa/evidence/` |

### 5.6 Struttura delle cartelle e dei nomi

```
src/levels/stillmere/
  stillmere_world.tscn        # radice: Terrain3D, acqua, ambiente, zone
  zones/                      # landing.tscn, cut_woods.tscn, wild_woods.tscn, ford.tscn, shore.tscn, hollow.tscn
  arenas/                     # hodag_arena.tscn, kappa_ford.tscn, tarantasio_hollow.tscn
  props/                      # moduli
  data/stillmere_layout.json  # copia di design/levels/stillmere/stillmere_layout.json
  terrain/                    # regioni salvate
```

Nodi POI: `Marker3D` con nome = ID (`S04a`), gruppo `poi`, metadati `quests`, `dialogue`, `lore`. Trigger di scena: `Area3D` con nome = titolo della scena (`s1_landing`).

---

### 5.7 Livelli: il pilota (D-059, 22 dicembre 2026)

| Luogo | Cosa c'è | Quota |
| --- | --- | --- |
| Strada d'arrivo | argine che sale dalla Road Gate, con un ponte di pietra e legno sullo Slow (si passa anche sotto) | +8 m in cima |
| Discesa al villaggio | gradinata in tre rampe di pietra (2 m ciascuna) | da +8 a +1 m circa |
| The Landing | terrazza con muro di sostegno, passerella alta, due scale di legno a ovest e una scala di discesa a est | terrazza +3 m sul villaggio |

- Villaggio sull'acqua (concept `05-stillmere-palafitte`): a est del molo, pontile principale con rami, sei case su palafitte, torre di vedetta percorribile, barche e canneti, con i moduli `marsh_*` (porte comprese). I pontili sono a 1,075 m, la quota delle tavole del molo.
- Villaggio a terra: case del kit su palafitte nelle posizioni di The Landing (al posto delle tre capanne), attrezzi, barche, ontani e dossi bassi (`KNOLLS`, `land_village` in `gen_layout.py`). Una rampa di tavole porta dal suolo alla passerella del molo.
- Il molo di The Landing (`stillmere_landing.json`) si ferma dove comincia il pontile nuovo (4 moduli invece di 13).
- Le quote si cambiano in `gen_layout.py` (`add_levels`, `level_pieces`, `stilt_village`); i pezzi e le collisioni sono in `stillmere_levels.json`, montati da `src/levels/stillmere/stillmere_levels.gd`.
- Le scale si salgono sulla rampa di collisione continua: il personaggio non ha uno scalino automatico.
- Prova di camminata: `tools/godot/stillmere_levels_walk.tscn`. Schermate: `tools/godot/stillmere_levels_shots.tscn`.
- Santuario (concept `03-stillmere-ontani`): isolotto a due ripiani (3 m e 5 m) con centro (166, 122), muri, due rampe di `marsh_moss_steps` da sud e passerella curva sullo spit; `marsh_rib_arch` all'arrivo, `marsh_shrine_aedicule` e `marsh_shrine_altar` in cima, `marsh_alder_a/_b` nell'acqua, ninfee e ceppi da guado. Il banco di Tarantasio (150, 128) resta basso, a ovest. `no_cliffs` nel layout tiene la roccia automatica fuori dai ripiani. Non usati: `marsh_stone_bridge_6` e le passerelle a moduli (lo spit ha la passerella di assi di `boardwalk.gd`).
- Non ancora fatto: navigazione delle creature sui dislivelli (fase 2 del piano).

## 6. Piano di blockout per la sessione prototipo

Ogni passo ha un controllo di fine e, quando cambia ciò che si vede, uno screenshot in `production/qa/evidence/` (regola di CLAUDE.md: un controllo di sintassi non è un'esecuzione).

| Passo | Cosa fare | Controllo |
| --- | --- | --- |
| 0 | `git lfs pull`. Aprire il progetto, verificare che Terrain3D e LimboAI si carichino. Leggere questo documento e il JSON | Il progetto si apre senza errori |
| 1 | Stanza di prova delle metriche (`metrics_room.tscn`): vuoti da 2, 2,5, 3, 3,5 m, gradini, rampe a 30-45°, acqua a 0,3-1,3 m. Misurare salto e velocità del controller con lo script della skill `level-design` e **riscrivere la tabella 5.1 con i valori veri** | Tabella 5.1 aggiornata |
| 2 | Lanciare `gen_layout.py`. Importare l'R16 in Terrain3D, quote e regioni come in 5.3. Aggiungere camera libera | Screenshot del terreno dall'alto: lago, colline, rocca |
| 3 | Piano d'acqua e rallentamento per profondità: un `Area3D` per zona che calcola la profondità dall'altezza del terreno | A piedi si passa dal guado e non si cammina nel bacino |
| 4 | Importare i POI dal JSON come `Marker3D` con etichette di debug. Strade e sentieri come `Path3D` | Camminare tutto il percorso critico: 3,2 km, 8 tratti, tempi vicini a quelli di 1.4 |
| 5 | Blockout del villaggio: palafitte e molo come scatole alla misura giusta, fuoco R1, essiccatoio. Bloccare gli accessi con canne fitte | Pim, barcaiolo e molo posizionabili. Screenshot dal ponte S02 |
| 6 | Cut Woods: passerella, tre postazioni di indizio, radura con ceppi (MultiMesh), tronchi e pozze. Collegare i trigger di scena | Il giocatore sente tracce, odore e verso nell'ordine giusto |
| 7 | Hodag: arena con le distanze del punto 4.1 e piste di carica. Sostituire il mostro con un cubo che carica | Si può girare attorno a un tronco e uscire da entrambi gli ingressi |
| 8 | Boschi dell'uomo selvatico: sentiero, quercia, radura, pista del cervo con tappe | Si arriva al guado seguendo solo le tracce |
| 9 | Guado e arena del kappa: ghiaia, pozze, sasso dell'inchino, argine | Inchino e lotta funzionano con un segnaposto |
| 10 | The Sink: terreno con bacino, isole, relitti, pali, canne gialle (Area3D di febbre). Tarantasio come segnaposto che si muove tra le zone | Le tre fasi hanno spazio; accessi e Perch di Pim raggiungibili |
| 11 | Preset di luce per i 12 momenti, nebbia, riposo che avanza al preset seguente, salvataggio alla sosta | Screenshot di ogni preset |
| 12 | Passaggio prestazioni: profilo su GTX 1660 (o equivalente), rientro nei budget 5.5 | Profilo allegato |
| 13 | Verifica del livello: raggiungibilità (nessun Passage richiesto sul percorso), uscite dalle arene, nessun punto che intrappoli, percorso giocato a freddo | Lista in `production/qa/` |

### Stato del blockout (21 dicembre 2026)

Costruito in `src/levels/stillmere/` (`stillmere_world.tscn`, dati in `data/`, copia del JSON e dell'R16 del generatore). Tutto è costruito a runtime dal JSON: rilanciare `gen_layout.py` e copiare i due file in `data/` cambia il livello.

| Passo | Stato | Note |
| --- | --- | --- |
| 0 | Fatto | Terrain3D carica; servono `git lfs pull` per le librerie native |
| 1 | **Da fare** | Stanza delle metriche: la tabella 5.1 resta da misurare con il controller vero |
| 2 | Fatto | R16 importato in 36 regioni da 256 m; il giocatore si ferma sul terreno (verificato) |
| 3 | Fatto | Piano d'acqua a Y = 0 e rallentamento per profondità (`StillmereWater`: 85% nelle pozze, 65% e niente sprint nel guado, 50% in acque profonde), con due variabili nuove nel giocatore (`environment_speed_scale`, `sprint_allowed`) |
| 4 | Fatto | 48 POI come `Marker3D` nel gruppo `poi` (metadati quests, dialogue, lore), percorsi come `Path3D` con nastro; passerelle con collisione a 0,35 m sopra l'acqua |
| 5, 6, 7, 9, 10 | Parziale | Villaggio a scatole, radura dell'hodag (6 tronchi, 26 ceppi, 3 pozze, leva), guado del kappa, Hollow (7 isole, 4 relitti, 8 pali, 5 canne gialle come `Area3D` nel gruppo `fever_fog`); mancano mostri segnaposto, trigger di scena, trappola e paratie |
| 8 | Parziale | Boschi dell'uomo selvatico: percorsi, POI e l'uomo selvatico in persona, alla quercia (S07b) e seduto nella radura (S07c) ([regole](../../mechanics/incontro-uomo-selvatico.md)); mancano la quercia di confine, il campo arredato e le tappe della pista del cervo |
| 11 | Parziale | 11 preset di luce in `data/stillmere_light_presets.json` (bibbia visiva, D-032), applicati dai trigger di scena; manca il riposo che avanza al preset seguente e un controllo su tutti e 12 gli screenshot |
| 12, 13 | Parziale | Verifica automatica in `tools/godot/verify_stillmere.gd`; profilo su GTX 1660 non fatto |

Nodo `ArenaState` (`StillmereArenaState`): stato delle tre sorgenti (`alive`, `quiet`), con salvataggio delle sole variazioni. Prove: `tests/unit/levels/` (9 test), `verify_stillmere.gd` (48 POI, giocatore a 0,00 m dal terreno), cinque screenshot in `production/qa/evidence/stillmere/` (renderer Compatibility su llvmpipe: Terrain3D con Forward+ va in crash su questo software renderer; il terreno ha la scacchiera di default perché non ci sono ancora strati di texture).

**Risultato della verifica sul percorso critico.** Pendenza massima 32° (limite 40°), 0 m di acqua profonda, ma **429 m di guado** (0,4-1,3 m): 237 m nel tratto 5 (pista del cervo, che segue lo Slow) e 163 m nel tratto 6. Il guado costa il 35% di velocità e vieta lo sprint: circa 40 secondi in più sull'intero percorso. È accettabile solo se voluto: da decidere (alzare il letto del torrente lungo la pista o accettare il guado come ritmo).

**Cosa non costruire finché lo slice non gira:** rocca, mulino, kelpie, rusalka, anguana, secondarie diverse da S-AQ3. Trappola dell'hodag e paratie sono nello slice ma vengono dopo la versione base degli scontri (passi 7 e 10).

---

## 7. Conflitti, dubbi e decisioni

Non ho cambiato trama né meccaniche. Segnalo.

### Conflitti con la trama

Il 20 dicembre 2026 la sessione trama prende in carico i punti 1, 2 e 3; la scheda di Tarantasio è già corretta (PR 39).

| # | Cosa | Dove | Come l'ho trattato |
| --- | --- | --- | --- |
| 1 | M-04 richiede M-03 nel registro, ma lo slice salta M-03 e dà solo la lettera | `docs/quest-registry.md` vs `vertical-slice-script.md` | Il livello lascia la rocca chiusa. Va annotato nel registro che nello slice il prerequisito di M-04 è M-02 |
| 2 | La scheda dell'uomo selvatico dice "boschi fitti delle valli d'alta montagna", mentre trama e livello lo mettono nei boschi in salita sopra la palude | `bestiario.md` vs `regioni-e-creature.md` | Ho usato le colline (36 m). Se serve la coerenza con la scheda, va ritoccata la scheda |
| 3 | La scheda di Tarantasio dice che il lago "fu prosciugato", la decisione di Valerio dice che "si ritira dopo" | `bestiario.md` vs `vertical-slice.md` | Ho seguito la decisione. L'opzione B delle paratie rimane un'ipotesi: richiede l'ok della narrativa |
| 4 | Lo script dice "tre pagine in sei giorni", mentre lo slice dura 3-4 giorni di gioco | `vertical-slice-script.md` | Il livello usa preset di luce per scena, quindi il numero esatto dei giorni non incide |
| 5 | `s4_wild_man_catalogue` dice "aspetta sul sentiero" senza dire dove | script | Messo al Trailhead S07a, a 110 m dal molo |

### Allineamento con le meccaniche (fatto il 20 dicembre 2026)

Allineati a `meccaniche-di-gioco.md`: scavalco a 1,2 m, nuoto con stamina (doppia per l'inchiostro), barchino come traversal di Stillmere, viaggio rapido tra due rifugi, tre fasi di Tarantasio (*Devours*, *Fouls the air*, *Kill*), pertica trovata nel bosco tagliato, nessuna minimappa, nessuna pioggia forte nello slice.

Ancora aperti: velocità e salto veri (da misurare, passo 1 del blockout), quanta stamina toglie la nebbia di febbre, se il barchino si pilota in combattimento (qui: no), e la dimensione di Stillmere, che le meccaniche danno a circa 1,5 × 1,5 km (il terreno è 1,5 km, il nucleo giocabile 1,2).

### Decisioni di Valerio (20 dicembre 2026, in `docs/DECISIONS.md`)

1. **D-029** Opzione B: paratie di drenaggio per attirare Tarantasio. Sì.
2. **D-030** S-AQ3 nello slice. Sì.
3. **D-031** Trappola per l'hodag nello slice. Sì.
4. **D-032** Tempo scritto per scena. Sì.

### Idee adottate da `docs/IDEAS.md`

I-10 (il Warden si annuncia: sonoro che cala negli ultimi 80 m verso The Sink), I-13 (3 props nuovi al villaggio dopo ogni creatura), I-14 (landmark verticale: la costola bianca, senza torri-mappa), I-26 (filo d'inchiostro nell'acqua lungo la pista del cervo), I-28 (lanterna d'inchiostro dorata a ogni sosta, visibile da 80 m). I-03 e I-15 (D-039) valgono già: i luoghi facoltativi si aprono con un appunto, la mappa mostra solo ciò che si è visto. I-20 (notte che aggiunge pagine) non vale nello slice (D-032).

### Nuovo canone dalla trama (21 dicembre 2026)

- **D-042** (origine delle creature): aggiunte le tre sorgenti S06i, S08f, S10i (4.4b). Il livello ora ha 48 POI. Dubbio per la trama: S06g (tana dell'hodag come "trucco da fiera") convive con una sorgente vera a 20 m: la lettura è che il trucco copre ciò che il racconto delle cose vive ha già reso reale; se la trama preferisce altro, basta spostare S06i.
- **D-041** (nuovo ordine dei capitoli): Pulpwater Mill è il capitolo 7, il ritorno a Stillmere è il capitolo 8 ("Le prime righe"), il 9 è la terza terra; corretti i riferimenti nel documento e nel generatore.

### Controllo di coerenza con registro e lore (`quest-narrative-coherence`)

- **NPC liberi:** l'uomo selvatico dà M-02 e S-AQ3 in due momenti diversi nello stesso luogo, nessuna sovrapposizione. Pim regge S-AQ1 e M-09. Lady Ilda compare solo come lettera, quindi non occupa la rocca.
- **Luoghi nuovi non ancora in `docs/world-lore.md`:** The Landing, Cut Woods, Wild Man's Woods, The Ford, Bone Shrine, The Sink, North Reeds, West Bog, Mill Creek, Wyrmcrest Crag, torrente The Slow. Il mandriano del guado è un NPC nuovo già presente nello script. Non ho toccato `world-lore.md`: propongo di aggiungerli nella sezione Locations quando Valerio approva il livello.
- **Ricompense:** il livello non introduce ricompense nuove. Gli oggetti raccoglibili sono già nel file di lore (cetrioli, corteccia della febbre, formaggio, serpent token).
- **Nessuna contraddizione trovata** con motivazioni o cronologia. Gli unici punti da decidere sono i cinque conflitti qui sopra.

### Aggancio con la gestione delle scene (`godot-scene-management`)

Ogni zona è una scena separata. Il passaggio da una zona all'altra usa il caricamento threaded (`async_scene_manager.gd`), l'anticipo del carico mentre si cammina verso la zona seguente (`background_resource_loader.gd`: ponte S02 → guado, passerella → radura) e lo stato persistente fuori dalle scene (`scene_state_manager.gd` per cetrioli raccolti, scene viste, scelta sull'uomo selvatico). Mai `change_scene` per ricominciare uno scontro: si azzera lo stato e si riporta il giocatore al punto di sosta.

### Skill del repository usate

`level-design` (metriche, ritmo, soft lock, struttura del blockout), `godot-genre-open-world` (densità dei POI, streaming a zone, MultiMesh, persistenza a variazioni), `quest-narrative-coherence` (controllo contro registro e lore), `godot-scene-management` (caricamento per zone e stato persistente).

**Aggiornamento del 21 dicembre (sera).** Il guado sul percorso critico è sceso da 429 m a 89 m (circa 11 s persi): il letto dello Slow è rialzato lungo la pista del cervo e la risalita dal guado, tranne un tratto breve vicino al belvedere S07g e il guado dell'arena del kappa (decisione del coordinamento). Aggiunti: 23 trigger di scena (`Area3D` nel gruppo `scene_trigger`, uno per titolo di dialogo, con il nuovo `s1_road_page` al POI S03b), tre mostri segnaposto (scatole alla misura delle schede), interruttore `hodag_phase_2_enabled` (spento), strati di terreno segnaposto con la palette della bibbia visiva. Restano: texture vere, props, profilo su GTX 1660.

## Suolo mosso e arredo (secondo giro grafico, 23/12/2026)

- `floor_relief()` in `gen_layout.py` aggiunge dossi fino a 3,5 m, gobbe e spallette lungo i sentieri, solo sulla terra asciutta. Percorsi, POI, case, arene e punti di raccolta restano alla quota di prima.
- `PropVariety` (`src/levels/stillmere/prop_variety.gd`) varia usura, misure, giro e inclinazione degli oggetti ripetuti; case e passerelle cambiano solo l'usura.
- Oltre il bordo: colline con chiome (`horizon.woods` nel file di arredo) e la rocca di Wyrmcrest (F01), tre livelli dello stesso modello.


## Barche e pontili del villaggio (23/12/2026)

Dal concept 05 e dalla tavola 43 dei trasporti: cinque barche nuove oltre a quella di canne (con la polena
ad airone, da pesca con rete e nasse, coperta, chiatta, barchetta color miele), un pontile con le reti, un
pontiletto stretto e le bricole. Costruttori in `tools/blender/village_kit/boats.py`, posizioni in
`moorings()` di `gen_layout.py`. Le barche non hanno collisione solida per non chiudere il passaggio; i
pontili si camminano. Il suolo non cambia.

Da tre edifici del villaggio (barca-bottega, affumicatoio, casa a due piani) sale il fumo, fino a 90 m (`CHIMNEYS` in `stillmere_levels.gd`), come nel concept 05.

## Santuario infoltito (23/12/2026)

Dal concept `03-stillmere-ontani`: corona di ontani nell'acqua, ninfee, canne, ceppi, tronchi, felci e rocce
muschiose sull'isolotto (regole `shrine_*` in `stillmere_dressing.json`). Attorno ai muretti
`marsh_retain_250` la vegetazione si ferma a 1,2 m invece di 3 (`CLEAR_WALL`).

## Mercatino del piccolo popolo (concept 210, 23/12/2026)

Sotto il Plank Bridge (S02), sulla riva sud fra il pilone e il muro: sette banchi di canne, foglie e gusci di chiocciola, lanterne di baccello e un selciato di lastre. I banchi si vedono sempre; dal tramonto all'alba si accendono le lanterne e tre fate stanno dietro ai banchi. Wren puo' avvicinarsi e accovacciarsi, non ci sta dentro. Codice: `src/levels/stillmere/little_folk_market.gd`; pezzi: `tools/blender/village_kit/little_folk.py`. Il leprecauno resta al suo banco sul molo del villaggio.

## Vicino alle tavole (25/12/2026)

Immagini: `production/qa/evidence/environments/terra-alla-tavola-stillmere-2026-12-25.jpg`.

- **Acqua sotto le palafitte.** `village_fen.py` scrive `pools.fens` in `stillmere_dressing.json`: canali e pozze profondi 0,36 m, che si guadano. Resta asciutto sotto oggetti, reperti, strade e passi dei paesani. Si rilancia quando si spostano oggetti o paesani del borgo.
- `extra_still.py`: torbiera con la capanna dello scavatore, barche di canne in acqua, piccoli luoghi con una funzione nei vuoti lungo i percorsi.
- Riva più scura e meno erba dorata, come nella tavola.

**Secondo giro.** Immagini: `terra-alla-tavola-2-stillmere-2026-12-25.jpg`. In `extra_still.py`: seconda casa a scafo su pali con le sue passerelle, bucato e nasse; alla torbiera pontile, barca ormeggiata e cataste di torba. Il file contiene ora anche dieci pezzi che stavano solo nei dati installati, così rilanciare il generatore non li perde.

### Il villaggio ricomposto sulla tavola 05 (26/12/2026)

Immagine: `production/qa/evidence/environments/stillmere-tavola-2026-12-26.jpg`. Telecamera della tavola: occhio (-181; 4,4; 76), mira (-152,3; 4,7; 67,2), campo 50°.

- `tavola_villaggio.py` gira per ultimo e usa solo pezzi già posati. Le posizioni delle case stanno nella tabella `HOUSES`, moli e barche in `MOVE`.
- Chi sposta una casa con stanze aggiorna il suo posto in `stillmere_rooms.json` (vale entro 1 m), i passi in `stillmere_people.json` e i punti asciutti con `village_fen.py`.
- La torre (`marsh_watchtower`) è già storta nel modello: per farla pendere altrove si gira, non si inclina. Con un'inclinazione in più la terza rampa non si sale.

**Forme rifatte (26/12/2026, secondo giro).** Prima e dopo: `production/qa/evidence/environments/stillmere-forme-2026-12-26.jpg`. Pezzi in `tools/blender/village_kit/late_still_*.py`.

- **Torre**: traliccio rastremato che pende, tavolato scuro solo in alto, ballatoio su puntoni, gabbiotto a otto lati, cappello di canne alto. Scala 1,75 in (-113,2; 75): la salita resta quella di prima. La quota è -0,47 perché il primo ripiano deve stare a filo del pontile: a -0,05 c'era un gradino di 45 cm che Wren non saliva.
- **Pontili**: pochi pali sottili sotto il filo delle assi, uno solo più alto per ormeggiare. Il pezzo in (-131,3; 75) è girato di 225° perché quel palo non stia nel passaggio verso la torre.
- **Scafi neri**: fasciame, chiglia curva e apertura ad arco con dentro la casa. **Case**: canne con spiovente irregolare, intonaco chiaro, legni verde acqua. **Affumicatoio**: piano alto tondo tutto finestre, tetto di canne, camino a lanterna.
- **Canne**: solo a ciuffi ai bordi; il centro dell'acqua resta libero per le barche e i riflessi, come nella tavola.

## Strade (27 dicembre 2026)

Profilo dei sentieri: dosso al centro alla quota del terreno, canaletta fino a 18 cm sotto il bordo del prato, solchi a 80 cm dal centro solo sulla strada; la palude rosicchia i bordi (`MARSH_RAGGED` 1,9). Il profilo è solo disegnato, non cambia heightmap né collisioni: dati nel blocco `roads` del file dressing, tecnica in `docs/TECNICHE.md` ("Strade con spessore").
