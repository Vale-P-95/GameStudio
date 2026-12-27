# Hollow Plains: design del livello

> **Scelta di Valerio, 23/12/2026.** Il qilin è fuori dal gioco: il suo incontro non si costruisce. Dettagli nelle schede del bestiario.

> **Stato (22 dicembre 2026, 07:00):** Valerio ha approvato con "Ok" dimensioni (1,5 km), durata (60-75 minuti) e boss prima in campo aperto. Le altre
> proposte della sezione 7 (creature in due fasi, numerazione quest, conferma scene) sono **scelte provvisorie**, da confermare.
>
> Documento della sessione ambienti, nel formato di Stillmere e Cedar Deep. Le proposte segnate *[PROPOSTA]* non coperte dall'approvazione restano provvisorie.

Terra 3 del gioco, atto II, capitolo 6 "The belly of the plain". È lo specchio di Wren: chi salva è temuto dai salvati. Nessun
patto con il Warden: Khodumodumo non si sazia mai.

**Fonti usate:** `design/narrative/act2-hollow-plains-script.md` (scene 6.1-6.8, pagine di bestiario),
`design/narrative/regioni-e-creature.md` (sezione Hollow Plains), `design/mechanics/incontri-terre-successive.md` (§1-§3: bonnacon,
basilisco, haetae, qilin, karkadann, bulgasari), `docs/world-lore.md`, `design/art/art-direction.md` (palette Hollow Plains),
`design/levels/stillmere/stillmere-level-design.md` (formato e metriche), concept `assets/art/concept/environments/hollow-plains-*.jpg`.

---

## 1. Concept del livello

### 1.1 Idea in una frase
Un altopiano erboso senza fine in cui il vuoto è il pericolo: villaggi con le porte aperte, un orizzonte che si avvicina, e alla fine
una scelta: combattere il mostro in campo aperto oppure farsi inghiottire e lavorare da dentro.

### 1.2 Tema, emozione, regola di leggibilità
- **Tema:** l'ingratitudine verso chi salva. Il livello non punisce: lascia che la gente rimasta usi il silenzio come un'arma (i campi seminati, il consiglio).
- **Emozione:** disagio calmo, poi meraviglia (la pancia di Khodumodumo), poi amarezza (le pietre, la sera).
- **Palette** (art direction): paglia `#D8B35A`, siena secca `#B5683A`, cielo polveroso `#E7D9B8`. Sole duro, ombre lunghe, orizzonte enorme.
- **Regola di leggibilità:** pochi oggetti verticali isolati. Ogni punto di interesse (casa vuota, pozzo, carro, albero di spine) è una verticale
  visibile da lontano su un piano orizzontale. Niente nebbia fitta: qui si vede lontano e si vede che non c'è nessuno.

### 1.3 Flusso e ritmo (proposta 60-75 minuti, come Stillmere)
| Beat | Capitolo | Intensità | Tipo |
| --- | --- | --- | --- |
| Arrivo e villaggio svuotato, haetae che esita (6.1) | apertura | 0,1 | insegna (guardare, non agire) |
| Consiglio dei capifamiglia (6.2) | dialogo | 0,2 | scelte morali, quest |
| Bonnacon sulla strada (6.3) | riposo attivo | 0,3 | prova di lettura prima dell'azione |
| La donna nascosta nella cantina (6.4) | riposo | 0,2 | lore, note di bestiario |
| Manticora sulla strada est (6.5) | combattimento | 0,6 | caccia con racconto |
| Prove opzionali (haetae, basilisco, karkadann, bulgasari) | variabile | 0,3-0,6 | esplorazione |
| Margine del cielo, scelta aperto/dentro (6.6) | tensione | 0,7 | scelta |
| Khodumodumo (campo aperto o pancia) | climax | 1,0 | boss |
| La porta nella pancia e le pietre (6.7) | consegna | 0,5 | scelta morale |
| La sera amara, rifugio (6.8) | riposo | 0,1 | lettura a riposo = salvataggio |

Rispetta la regola del ritmo: un riposo prima del climax (6.6 è tensione ma senza combattimento, c'è il rifugio sulla strada est) e uno dopo.

---

## 2. Mappa

### 2.1 Dimensioni *[PROPOSTA]*
| Misura | Valore proposto | Motivo |
| --- | --- | --- |
| Terreno totale | 1.536 × 1.536 m (6 × 6 regioni da 256 m) | Come Stillmere e Cedar Deep: stessi strumenti, stesso budget di memoria |
| Nucleo giocabile | circa 1,2 × 1,2 km | Un altopiano deve sembrare grande; il vuoto è il tema, ma a 4,5 m/s servono POI ogni 30 secondi |
| Rilievo | piatto (±12 m), con un'unica gobba bassa a est (il "margine del cielo") e due letti di torrente secco | Orizzontale totale (art direction); il piano permette di vedere i POI da 300 m |
| Percorso critico | 3.112 m, 7 tratti (misurato da `gen_layout.py`) | Ritmo da 60-75 minuti con i dialoghi |
| Distanza massima da un POI | 120 m (misurata: 91 m) | Un POI ogni 25-30 secondi |

### 2.2 Zone *[PROPOSTA di disposizione, coordinate indicative, X est, Z sud, acqua assente]*
| Zona | Dove (m) | Carattere |
| --- | --- | --- |
| Strada d'ingresso | da (0, 560) a (0, 430) | Strada sterrata su steppa, una direzione |
| Il Villaggio Vuoto (6.1) | (-60, 300), raggio 70 | Quattordici case a porte aperte, pozzo, carro, telaio; haetae sulla strada |
| Il Villaggio Abitato (6.2) | (-300, 80), raggio 60 | L'unico ancora vissuto, consiglio dei capifamiglia, campi seminati intorno |
| Il Pascolo (6.3) | (120, 160) | Prateria con il bonnacon; albero di spine isolato |
| La Cantina (6.4) | (-180, -60) | Granaio in rovina con cantina, la vecchia |
| La Strada Est (6.5) | da (150, 0) a (450, -150) | Strada della manticora, rifugio a metà |
| Il Margine del Cielo (6.6) | (480, -250) | Gobba bassa a est; da qui si vede Khodumodumo |
| L'Arena Aperta | cerchio di 150 m a (520, -300) | Campo aperto del boss |
| La Pancia (percorso "dentro") | scena separata, caricata dal Margine | Interno vivo: strade, recinti, capre, villaggi |
| Il Rifugio (6.8) | (-100, 120) | Capanna di rifugio, riposo = salvataggio |
| Torrente secco | da nord a sud, x ≈ 200 | Passaggio per basilisco e karkadann |

### 2.3 Landmark (visibili da lontano)
Albero di spine isolato nel Pascolo; torre del pozzo nel Villaggio Vuoto; il mulino del Villaggio Abitato; la gobba del Margine del Cielo,
con la linea scura di Khodumodumo sull'orizzonte che si avvicina a ogni capitolo (stesso trucco della "nebbia che avanza": cambia la quota dell'orizzonte).

### 2.4 Percorso critico *[PROPOSTA]*
1. Strada d'ingresso → Villaggio Vuoto (6.1). 2. → Villaggio Abitato (6.2). 3. → Pascolo (6.3, può essere saltato). 4. → Cantina (6.4, obbligatoria: dà le note del bestiario).
5. → Strada Est e manticora (6.5). 6. → Margine del Cielo (6.6, scelta). 7. → Arena Aperta o Pancia, poi la porta (6.7) e il rifugio (6.8).

### 2.5 Percorsi opzionali
Prova dell'haetae (nel Villaggio Vuoto, dopo 6.1), basilisco nel torrente secco, karkadann sul fianco ovest, bulgasari nel villaggio abitato (patto di metallo), qilin
all'alba dopo Khodumodumo solo se il campo è tornato a chi ne aveva diritto.

### 2.6 Punti di riposo
Rifugio (6.8), capanna sulla Strada Est, la cantina. Lettura a riposo = salvataggio.

---

## 3. Punti di interesse, quest, scene e lore
Le scene 6.1-6.8 sono nello script: si usano così come sono. Gli oggetti di scena già rifiniti: pozzo, carro, albero di spine
(`assets/art/3d/environments/hollow_plains/`), più case vuote e un granaio da modellare (priorità P0).

## 4. Arene e creature *[PROPOSTE]*
Valori da `incontri-terre-successive.md` (Resolve 150, difesa 20 per le cacce).
| Arena | Creatura | Via | Proposta di arena |
| --- | --- | --- | --- |
| Strada Est (S-HP5) | Manticora | caccia (redatta) | Strada lunga e rettilinea, 40 m di erba su ogni lato; il rifugio a metà strada; la coda a distanza |
| Pascolo | Bonnacon | patto | Prateria aperta di 100 m, senza ostacoli: la scia bruciante serve spazio per fuggire |
| Torrente secco | Basilisco | caccia | Letto stretto, 12 m, riflessi: piccola arena a sassi |
| Villaggio Vuoto | Haetae | prova | Nessuna arena: la prova avviene sulla strada |
| Fianco ovest | Karkadann | caccia | Piana con rocce sparse, 80 m |
| Villaggio Abitato | Bulgasari | patto | Fucina del villaggio; l'arma offerta si perde (riga della pagina) |
| Arena Aperta | Khodumodumo (campo aperto) | boss | Cerchio di 150 m; il Warden occupa l'orizzonte, si combatte le parti che toccano il suolo |
| La Pancia | Khodumodumo (dentro) | boss | Percorso a strade e recinti; la forma del boss cambia qui, specifica da scrivere (la specifica dei Warden è ancora da fare, `incontri-terre-successive.md` §1) |

---

## 5. Specifiche tecniche
- Metriche del giocatore e griglia: come Stillmere (§5.1-5.2). Scala 1 unità = 1 m, X est, Z sud.
- Terrain3D: 36 regioni da 256 m a 1 m per vertice; layer proposti: paglia (base), siena secca (pendii), polvere (strade), terra arata (campi del Villaggio Abitato), ghiaia (torrente secco). Strati già prodotti da Material Maker: `assets/art/environments/terrain/` (straw, dirt, gravel, terrace).
- Qualità terreno: `TerrainQuality.apply` come negli altri livelli.
- Props: pozzo, carro, albero di spine (pronti); case vuote, granaio, telaio, recinti, mulino (da generare, concept in `hollow-plains-emptied-village-concept.jpg`); scatter: erba alta, cespugli di spine, sassi, ceppi.
- Budget (GTX 1660): scatter di erba con LOD, visibilità 150 m; nessun albero fitto. Più leggero di Cedar Deep.
- Cielo e luce: preset "Hollow Plains" (sole duro, ombre lunghe), shader del cielo D-053.
- Luce nelle ore (22/12/2026, scelta del coordinatore, reversibile): alba e tramonto dorati e velati (concept `hollow-plains.jpg`); di giorno cielo azzurro e ombre viola (concept del Villaggio Vuoto). I valori sono nel `day_cycle` di `hollow_plains_light_presets.json`.

## 6. Blockout (fatto il 22 dicembre 2026)
Mappa: `hollow_plains_map.png`. Schermate: `production/qa/evidence/environments/hollow-plains-blockout-2026-12-22.jpg`.

| Cosa | Dove |
| --- | --- |
| Fonte unica di terreno, percorsi, POI, arene e oggetti | `gen_layout.py --install` scrive JSON e R16 in `src/levels/hollow_plains/data/` |
| Scena del livello | `src/levels/hollow_plains/hollow_plains_world.tscn` |
| Catalogo degli oggetti (misure, collisione, modello) | `data/hollow_plains_objects.json` |
| Edifici in Blender | `src/levels/kit/kit_building.gd` (tre livelli di dettaglio, ombra leggera, collisione, ante sui cardini, pale) e `kit_library.gd` (modelli e contorno seppia sottile) |
| Disposizione dei luoghi d'insieme | `design/levels/hollow-plains/gen_places.py`: si ferma con "pianta da correggere" se due edifici si toccano o uno finisce sulla strada |
| Volumi provvisori | `hollow_plains_shapes.gd`. Quando arriva un modello rifinito si aggiunge `model` nel catalogo e il volume sparisce |
| Erba fitta attorno alla telecamera, scatter e tinte | `data/hollow_plains_dressing.json` |
| Schermate e prova di camminata | `tools/godot/hollow_plains_shots.tscn`, `tools/godot/hollow_plains_walk.tscn` (percorre strade, scale e archi e raggiunge ogni porta da tre lati) |
| Porte e interni | `src/levels/interiors/interior_visits.gd`: dalla porta alla stanza e ritorno. Il collegamento è il campo `room` di ogni anta nel catalogo; prova: `tools/godot/hollow_plains_doors.tscn` |
| Campi arati | `ploughed_field.gd`: bordo irregolare, solchi curvi che seguono il terreno |

Oggetti posati: 2.157 (il primo blockout ne aveva 1.336). La conca a nord (HP13) viene dal concept del Villaggio Vuoto.
**Ancora da fare:** alberi propri al posto degli ontani, solchi di carro come strato del terreno, sorgenti di inchiostro (D-042: nessun documento dice dove sono in questa terra),
luci definitive e ciclo del giorno, misura dei fotogrammi sulla GTX 1660 Super, scena separata della Pancia.

### 6.1 Luoghi d'insieme (22 dicembre 2026)
Richiesta di Valerio: strutture coordinate, non edifici sparsi, "altrimenti il senso di vuoto non scompare del tutto". Regola usata: **gli edifici
chiudono uno spazio**. Facciate, portici, muri e archi coprono almeno 200° attorno a ogni piazza (test automatico), le strade entrano da un varco
e ogni spazio ha un centro (mercato, forno, aia, mastio). Concept: `assets/art/concept/environments/hollow-plains-insieme-*.jpg`.
Confronto con il gioco: `production/qa/evidence/environments/hollow-plains-luoghi-insieme-2026-12-22.jpg`.

| Luogo | Dove (X, Z) | Composizione | Funzione |
| --- | --- | --- | --- |
| Piazza del mercato | (-300, 78), Villaggio Abitato | Sala dei Capifamiglia su terrazza (+1 m) con scala, torre campanaria, mercato coperto, quercia, locanda, case a schiera, portici, arco | Scena 6.2, persone e commercio |
| Cortile dei mestieri | (-338, 74), a ovest della piazza | Fucina, vasaio, falegname, carraio, tintoria, casa-torre, muro rialzato, arco d'ingresso; fuori dall'arco scuderia e bottaio | Bulgasari (patto), botteghe |
| Fattoria con l'aia | (-60, 300), Villaggio Vuoto | Aia rotonda lastricata, case basse in cerchio, granaio grande, pollaio, panni ancora stesi, via incassata tra muri a secco | Scena 6.1, haetae, tracce di chi è andato via |
| Porta del villaggio | (-221, 162), strada dal Villaggio Vuoto | Due torri e passaggio di 3 m con ante aperte, muri a secco ai lati; sulla strada del Pascolo la casa del ricordo | Ingresso al Villaggio Abitato, segnale da lontano |
| Borgo sotto la rovina | collina nord-ovest (-430, -380) | Colle ripido con otto quote irregolari tra +9,2 m (mastio) e -11,9 m (prato della via), muri a secco con edera, scala consumata da 3,25 m più i gradini larghi al piede, sorgente con vasca, ruscello a curve con ponticello con felci e ciottoli, orto rotondo delle arnie, case nella collina, mura di cresta continue che scendono dal mastio, grande arco d'ingresso, mastio squarciato in fondo a destra, su un masso che domina le case di 10 m, raggiunto dall'arco con una seconda scala | Luogo facoltativo, landmark visibile da lontano |

Dalla tavola concept 133 (approvata il 23/12): al centro dell'aia sta una fontana asciutta con bacili di rame ossidato, attorno gli alberi da frutto del villaggio con la frutta caduta, una pergola con i teli e le funi con i panni lungo la via.

Dalla tavola concept 134: sulla sponda est del torrente secco, poco a nord dell'attraversamento (226, -78), la parete di arenaria con le case nella roccia: grotte ad arco su tre quote, ballatoi di assi, scale a pioli, una grotta col focolare acceso, e un arco di roccia lontano a nord.

Dalla tavola concept 135: a Sky's Edge (480, -250) il cerchio di pietre sta su una collina bassa (+4,5 m), raggio circa 13 m, con la lastra al centro e un menhir caduto; ci si arriva da sud per una pista in terra con il palo dallo straccio rosso, muretti e mucchi di sassi, con una fattoria abbandonata a ovest.

Dalle tavole 118-131: campana su palo, rastrelliera delle cipolle, paiolo su treppiede, cavalletto degli attrezzi, tappeto steso, tenda di toppe ed edicola delle offerte nel villaggio; reti, paioli, fiaccole e tenda alla gola; anello delle offerte, pali dei nastri e braciere sulla collina del cerchio; lanterna di confine e resti di macina sulla strada d'ingresso; massi in bilico e guglie a strati come mete in campo aperto.

Secondo lotto (tavole 118-131): rocce a tavolo, lastroni, pietraie, cordoli e acciottolati; fontanile, guado, passerella, pozzo asciutto, canne e cascata asciutta; rovine con arco, fornace e angolo di casa; mobili, contenitori, cibo, lumi, cippi, tappeti e stenditoi; alberi secchi, tronchi, ceppi, radici, cespugli e funghi. In campo aperto nulla dentro le arene.

**Cantine e sotterranei** (campo `cellar` nel layout; Valerio, 22 dicembre: interni grandi quanto ciò che si vede fuori, cantine e piani superiori dove l'edificio lo permette).
| Edificio | Sotto | Accesso |
| --- | --- | --- |
| Sala dei Capifamiglia | cantina | botola esterna sulla terrazza, a nord |
| Locanda | cantina | botola sul fianco, ante modellate |
| Casa-torre del cortile | cantina | dall'interno |
| Granaio grande della fattoria | cantina | porta bassa sul fianco |
| Mastio in rovina | sotterraneo | botola nella base visitabile, ante modellate |

Attorno alle botole resta libero almeno 1,8 m. Prove: 41 porte su 41 raggiunte a piedi, nessun intoppo.

**Compattezza e merci** (dopo il confronto con i concept: spazi troppo larghi e vuoti).
| Cosa | Prima | Ora |
| --- | --- | --- |
| Piazza del mercato | 34 × 26 m | 30 × 16 m, file di case a contatto sui lati lunghi |
| Cortile dei mestieri | più aperto | 24 × 15 m, chiuso dall'arco a ovest |
| Merci e attrezzi contro le facciate | pochi | circa 430, scelti per mestiere (`GOODS` in `gen_places.py`): botti dal bottaio, vasi dal vasaio, ceste e attrezzi dai contadini. Restano libere porte e passaggi |

**Interni collegati**: forno, tintoria, vasaio, erborista, locanda (sala, cantina, piano di sopra, camere, soffitta), bottaio, torre campanaria
(base e cella del campanaro), stanza sopra il portale, sotterraneo e archivio del mastio, cantina del granaio, e gli ingressi dalle botole di locanda e vasaio.
Portoni e botole a due ante hanno l'ingresso nel campo `ways` del catalogo, perché nessuna delle due ante sta al centro.
Mancano granaio, fucina e carradore (le stanze hanno un lato aperto o un arrivo stretto: le corregge chi cura gli interni), sala degli anziani, casa-torre e case 9-16.
Dal 26/12/2026 si aprono anche le case a schiera (`row_house_*`: `hp_row_parlour`, cucina di una famiglia di sette, e `hp_row_workroom`, bottega della cappellaia, alternate fra vicini)
e i mulini di legno (`windmill_wood`: `hp_post_mill`, dalla scala dietro; la porta davanti dà nel vuoto e resta chiusa).
Immagini: `production/qa/evidence/environments/hollow-plains-interni-2026-12-26.jpg`.
Davanti alla porta compare il tasto per entrare; si torna fuori davanti alla stessa porta. Una stanza alla volta è in memoria, 400 m sotto il terreno.
In una stanza la telecamera si avvicina (2,4 m) e resta sotto il soffitto; chi arriva da una scala compare ai suoi piedi, girato verso il lato con più spazio per la telecamera.
Immagini: `production/qa/evidence/environments/hollow-plains-porte-interni-2026-12-22.jpg`, `hollow-plains-porte-interni-2-2026-12-22.jpg` e `hollow-plains-piazza-stretta-2026-12-22.jpg` (confronto con i concept).
Le scatole rosse e le colonne colorate al posto delle creature compaiono solo nella vista di lavoro (`show_poi_labels`), qui e in Cedar Deep.

**Borgo a ripiani** (prima parte della fase 3 di `design/levels/piano-verticalita.md`, al posto dei gradoni ad anello).
| Cosa | Dove si modifica |
| --- | --- |
| Quote, scale, stradina, ruscello, muri e case | `gen_borgo.py`, in coordinate locali (u verso destra salendo, v verso valle). In cima a ogni scala il terreno ha un pianerottolo |
| Ruscello | `src/levels/dressing/brook.gd` e `storybook_brook.gdshader`: segue il terreno, non risale mai, diventa cascata dove la pendenza è forte |
| Orti | `garden_shapes.gd`: cavoli, fagioli sui pali, zucche, erbe |
| Lastricato di piazza e cortile | strato `terrain_hp_paving`, fatto da `tools/art/make_paving_texture.py`. Sostituisce l'ardesia, che all'ombra era viola |

In piazza, attorno al pozzo: banco, carretto, vasi, ceste e panni stesi. Nel cortile il drappo non copre più la visuale.
**Seconda versione, al livello del concept** (richiesta di Valerio del 22 dicembre: più dettaglio, meno spoglio).

| Cosa | Dove si regola |
| --- | --- |
| Mura di cresta continue dal mastio alla valle | `CRESTS` e `CREST_SIZE` in `gen_borgo.py`; ogni pezzo poggia sul punto più basso della sua campata |
| Verde lungo muri, sentiero e ruscello (erba, lavanda, felci, cespugli, margherite, ciottoli) | regole `borgo_*` in `hollow_plains_dressing.json`, sulle linee `lines` del layout (`green_lines` in `gen_borgo.py`) |
| Niente rocce automatiche sulle scarpate costruite | `no_cliffs` nel layout: cerchi (x, z, raggio) |
| Chiazze di erba bassa e terra calpestata | `worn()` in `gen_borgo.py`: (x, z, raggio, forza 0-1), dipinte dal mondo sul terreno |
| Erba più verde lungo acqua, muri e orti | `greens()` in `gen_borgo.py`, moltiplica la tinta del suolo e dell'erba |
| Selciato di piazza e cortile | `tools/art/make_paving_texture.py` (lastre di misure e tinte diverse, muschio, terra e paglia nelle fughe), `STONE_UV_SCALE`, ciuffi con le regole `paving_tufts_*` |
| Ora delle viste di controllo | `tools/godot/hollow_plains_shots.gd`: il nome di un preset oppure un'ora del ciclo ("14.8"), senza nuvole di passaggio |

**Piazza e cortile, terza versione** (22 dicembre: le viste di controllo guardano da sotto il portico e da sotto la casa-ponte, come le tavole).

| Cosa | Dove si regola |
| --- | --- |
| Piazza: mercato al centro, quercia dietro, scalinata con Sala dei Capifamiglia e torre campanaria sullo sfondo, pozzo con tettoia, banco e carretto davanti al portico | `lived_village()` in `gen_places.py` |
| Cortile: fucina rivolta all'ingresso, tettoia del carradore in fondo col mulino dietro, torre e vasaio sul gradone di 1 m, muri di cinta intonacati, vasca di pietra | `lived_village()`, `TERRACES`, `WEST_LANE` |
| Fuoco della fucina e luci calde (portico, mercato, casa-ponte) | `FIRES` e `LAMPS` in `gen_places.py`, chiavi `fires` e `lamps` del layout |
| Solchi dei carri sul selciato | `ruts()` in `gen_places.py`, aggiunti alle chiazze `worn` |
| Fumo dai comignoli, lampade che si accendono la sera | `smokes` e `lamps` in `gen_places.py`, costruiti da `src/levels/dressing/village_lights.gd` |
| Verde fitto ai piedi di mura e case | regole `*_foot` in `src/levels/hollow_plains/data/hollow_plains_dressing.json`; prova: `hollow-plains-verde-comignoli-2026-12-22.jpg` |
| Scala curva e arnie del borgo | `STAIRS` e `beehive_skep` in `gen_borgo.py` |

Confronto dei tre luoghi con i concept: `production/qa/evidence/environments/hollow-plains-tre-luoghi-concept-2026-12-22.jpg`.
Borgo, primo confronto: `production/qa/evidence/environments/hollow-plains-borgo-concept-2026-12-22.jpg`
(prima versione: `hollow-plains-borgo-ripiani-2026-12-22.jpg`).
Differenze rimaste: lastricato ancora scuro in ombra, dislivelli nel resto del livello.
Costo misurato in software: 385-1.590 chiamate di disegno, 1,1-2,1 milioni di primitive per vista. Manca la misura sulla GTX 1660 Super.

## 7. Domande per Valerio, con proposta
1. **Dimensioni:** 1,5 km di terreno e circa 1,2 km di nucleo? *Proposta sì: stessi strumenti, il vuoto si ottiene con la distanza tra i POI.*
2. **Percorso e durata:** 60-75 minuti con 7 tratti, la cantina obbligatoria? *Proposta sì: è la scena che spiega il Warden.*
3. **Boss in due versioni:** scelta aperto/dentro già nello script. *Proposta: costruire prima il campo aperto, poi la pancia in un secondo passo (è una scena a parte).*
4. **Creature comuni nello slice della terra:** *Proposta: manticora, bonnacon, haetae e basilisco subito; karkadann, bulgasari e qilin come seconda fase.*
5. **Il ruolo della Cancelleria** (P-07) decide come tenere la manticora; il nome delle quest HP-xx non è ancora in `docs/quest-registry.md` (solo scene dello script): *Proposta: numerarle quando il documento viene approvato.*
6. **Consistenza:** la sessione trama dovrebbe confermare le scene 6.1-6.8 come definitive.

## 8. Conflitti e dubbi
- La numerazione HP-3 (bonnacon) e HP-9 (qilin) citata nelle meccaniche non compare nel registro delle quest: da allineare.
- Nessun documento fissa la mappa di Hollow Plains; questa bozza non è vincolante.


---

## 9. Elementi per riempire il livello (lista completa, per zona)

Richiesta di Valerio (22 dicembre): il livello non deve essere spoglio, con case, villaggi, castelli. Il tema resta il vuoto, ma "vuoto" significa
**tracce di chi è andato via**, non terreno senza oggetti: ogni 30 secondi di cammino c'è un oggetto che racconta qualcosa. Le quantità sono proposte
(*[PROPOSTA]*); le misure sono reali (1 unità = 1 m). Priorità: **P0** serve al blockout giocabile, **P1** slice completo, **P2** rifinitura.
Stato: ✓ pronto e rifinito, ◐ volume provvisorio con le misure giuste, ○ da fare.

### 9.1 Edifici e strutture
| Elemento | Misure | Quantità | Dove | Pri. | Stato |
| --- | --- | --- | --- | --- | --- |
| Casa contadina a porte aperte (tetto di zolle come nel concept, 2 varianti) | 7 × 5 × 4,5 m | 14 vuote + 8 abitate | Villaggio Vuoto, Villaggio Abitato | P0 | ✓ |
| Granaio con cantina | 10 × 7 × 6 m | 3 | Cantina (6.4), campi | P0 | ✓ |
| Fienile aperto | 12 × 8 × 6 m | 4 | campi, Pascolo | P1 | ✓ |
| Mulino a vento | base 6 m, altezza 14 m | 2 | Villaggio Abitato, cresta | P1 | ✓ |
| Casa dei capifamiglia (sala del consiglio, in pietra, a due piani) | 16 × 10 × 9 m | 1 | Villaggio Abitato | P0 | ✓ |
| Rifugio sulla strada (capanna) | 5 × 4 × 3,5 m | 3 | rifugio 6.8, Strada Est | P0 | ◐ |
| Torre di guardia di legno | 3 × 3 × 10 m | 5 | Strada Est, margini | P1 | ○ |
| Recinti e stalle | 10 × 10 m | 12 | villaggi, Pascolo | P1 | ○ |
| Casa-torre in rovina (vedi 9.4) | torre 12 × 12 × 22 m + cortile 40 × 30 m | 1 | collina nord-ovest | P2 | ✓ |

### 9.2 Prop (arredo, tracce di vita, segni del vuoto)
| Elemento | Misure | Quantità | Dove | Pri. | Stato |
| --- | --- | --- | --- | --- | --- |
| Pozzo | circa 1,6 m | 6 | piazze dei villaggi, Pascolo | P0 | ✓ (`hollow_plains_well`) |
| Carro (anche rovesciato) | circa 3 m | 10 | strade, campi | P0 | ✓ (`hollow_plains_cart`) |
| Albero di spine isolato | circa 7 m | 25 | pianura, bordi strada | P0 | ✓ (`hollow_plains_thorn_tree`) |
| Telaio con navetta a metà | 2 × 1,5 × 1,8 m | 6 | case vuote | P1 | ○ |
| Tavola con pane duro, pentole su focolari freddi | prop piccoli | 30 set | case vuote | P1 | ○ |
| Staccionate e cancelli aperti | 3 m a modulo | 80 moduli | campi, case | P0 | ✓ |
| Spaventapasseri | 2,2 m | 12 | campi seminati | P1 | ○ |
| Covoni e balle di paglia | 1,2 m | 120 | campi | P1 | ○ |
| Aratro abbandonato, attrezzi | 2 m | 20 | campi | P2 | ○ |
| Abbeveratoi e mangiatoie | 2 m | 15 | stalle, Pascolo | P2 | ○ |
| Cippi di confine e pietre dei campi | 0,8-1,2 m | 40 | confini dei campi (tema: la terra contesa) | P1 | ○ |
| Altarini di strada con la campana (riferimento all'haetae) | 1,2 m | 6 | incroci | P2 | ○ |
| Ossa di animali (scheletro di capra, di bue) | 1-2 m | 15 | strada est, torrente | P2 | ○ |

### 9.3 Natura e scatter (fatto, da rifinire)
Fonti: `gen_layout.py` (alberi, massi, tavolati, zone di colore) e `data/hollow_plains_dressing.json` (tutto il resto).

| Elemento | Quantità | Stato |
| --- | --- | --- |
| Erba: secca, di prato, grano, pennacchi, canne del torrente | circa 100.000 ciuffi, più l'erba fitta attorno alla telecamera | ● |
| Fiori a chiazze: cardi lungo le strade, papaveri nel grano, margherite e fiordalisi nei prati | circa 28.000 ciuffi | ● forma provvisoria |
| Arbusti: brughiera, ginestre a gruppi, siepi di strada | circa 8.300 | ● forma provvisoria |
| Alberi: 17 boschetti, 8 filari, sponde del torrente, attorno alle case | circa 330 (ontano in due tinte) | ◐ serve una specie propria |
| Pietre piatte, ciottoli di strada, sassi di campo | circa 3.200 | ● |
| Massi: torrente, pianura, frane ai piedi dei tavolati | circa 240 | ● |
| Sei tavolati ai bordi della mappa e undici all'orizzonte (oltre il confine, non raggiungibili) | 17 | ● |

**Zone di colore** (`hollow_plains_tint.png` per suolo ed erba, `hollow_plains_zones.png` per i pesi): prato verde lungo il torrente, attorno ai villaggi
e nei boschetti; brughiera viola-salvia a nord-ovest; grano chiaro a sud; terra bruciata attorno all'Arena Aperta, dove passa Khodumodumo;
gesso nella conca. Le strade e le piazze tengono il colore della terra.

### 9.4 Il castello: deciso da Valerio (22 dicembre 2026)
Hollow Plains ha un **consiglio di capifamiglia**, non un signore. Valerio ha approvato la proposta: **nessun castello abitato**, due elementi al suo posto.
1. **La Sala dei Capifamiglia** (P0): edificio di pietra a due piani, 16 × 10 × 9 m, nel Villaggio Abitato. Ospita la scena 6.2.
2. **Casa-torre in rovina sulla collina nord-ovest**: 12 × 12 × 22 m, con cortile in macerie, visibile da lontano. Era di chi possedeva queste terre prima delle ondate di Khodumodumo.
   Luogo facoltativo da esplorare. Stendardi e porta borchiata non servono.

### 9.5 Per zona
| Zona | Elementi principali | Conteggio di riferimento |
| --- | --- | --- |
| Strada d'ingresso | 8 pali di recinto, 2 carri, 3 spine, cartello | 25 |
| Villaggio Vuoto (r 70 m) | 14 case, pozzo, 2 carri, telaio, 12 recinti, 30 set da tavola, haetae sulla strada | 120 |
| Villaggio Abitato (r 60 m) | 8 case, Sala dei Capifamiglia, mulino, fucina (bulgasari), 2 pozzi, 12 recinti, spaventapasseri | 100 |
| Campi seminati | 120 covoni, 12 spaventapasseri, aratri, cippi | 200 |
| Pascolo | albero di spine, 2 abbeveratoi, recinto aperto, bonnacon | 40 |
| Cantina | granaio in rovina, cantina, carri, botti | 30 |
| Strada Est | 5 torri di guardia, rifugio, ossa, cartelli, spine | 60 |
| Margine del Cielo | pietre erette, gobba, nessun edificio (solo orizzonte) | 25 |
| Torrente secco | ghiaia, massi, ossa, ponticello | 40 |
| Collina NO | rovina del forte | 30 |
| **Totale posati a mano** | | 670 previsti, 2.084 posati, più lo scatter |

### 9.6 Ordine di lavoro
1. P0 con volumi provvisori (case, granai, sala): per il blockout giocabile; moduli Blender in arrivo dalla prova di edifici modulari.
2. P0 pronti: pozzi, carri, alberi di spine, staccionate semplici.
3. P1 dopo il blockout approvato; P2 in rifinitura. Nessuna nuova base Hunyuan per ora (decisione di Valerio del 22 dicembre).

**Dettagli delle tavole approvate (24/12).** `data/zones/dettagli.json`: girasoli secchi, achillea, fichi d'India, pali con edera, paglia, argano da corda, mantice, tavolo abbandonato, pere al posto delle arance su quattro alberi e il carro a vela su 36 m di piano a sud-ovest del borgo (`machines`, costruito da `hollow_plains_world.gd`). Negozi, muri e angoli sono nei kit di botteghe, granai e porta. Il sentiero `evening_return` ora gira attorno alla parete della gola.

## 10. Vicino alle tavole (25/12/2026)

Immagini: `production/qa/evidence/environments/terra-alla-tavola-hollow-plains-2026-12-25.jpg`. Pagliai, balle, covoni e girasoli rifatti senza texture nuove (`tools/blender/hollow_plains_hay_install.py`). La memoria video della terra non cambia.

## Strade (27 dicembre 2026)

Profilo delle strade: larghe circa 5 m, dosso al centro alla quota del terreno, canaletta fino a 17 cm sotto il bordo, solchi fino a 12 cm; chi si scansa lascia una seconda coppia di solchi. Il profilo è solo disegnato, non cambia heightmap né collisioni: dati nel blocco `roads` del file dressing, tecnica in `docs/TECNICHE.md` ("Strade con spessore").
