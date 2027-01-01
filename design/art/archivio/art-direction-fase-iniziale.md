> **Archiviato il 30/12/2026 (D-099).** Direzione artistica della fase iniziale superata: non fa testo. Quella attuale è [art-direction.md](../art-direction.md). I link di questo file partivano da `design/art/`.

# Art direction — The Last Word of the Bestiary

20 dicembre 2026 · Bozza 3 · Autore: sessione "Art direction" · Stato: **D1–D5 approvate da Valerio il 20/12/2026** · **Stile del mondo scelto da Valerio: variante c** (D-026), test Blender chiuso

> **Aggiornamento del 28/12/2026.** Dal 27/12 lo stile è **realistico, senza contorno disegnato** (D-078), con luce mai cupa (D-074): vince su D1 e su ogni riga qui sotto che parla di 3D dipinto, contorno o "libro illustrato". Restano l'inchiostro come segno della magia e l'incisione per Bestiario e interfaccia. Per The Narrows e Wren valgono D-071..D-083 in [DECISIONS.md](../../../docs/DECISIONS.md).

Fonti: `design/narrative/story-bible.md`, `design/narrative/regioni-e-creature.md`, `design/bestiary/bestiario.md`, `design/art/esplorazione-stile.md`, ADR 0002. Il test sul Bonnacon è in `production/qa/evidence/bonnacon-pipeline-test/`. Prima impressione di Valerio: la versione B (base Higgsfield + rifinitura) è nettamente migliore. Valerio ha scelto la **variante c**: diorama 09 (materiali) + resa leggera 04 (grana di carta, pigmento nelle ombre) + contorno a inchiostro 08, con l'incisione 05 solo per Bestiario e interfaccia. Il criterio di verifica della sezione 2 resta il metro per gli shader di Godot. Questo documento non duplica quel test.

Vincoli di partenza: sviluppatore solo, aiuto di AI e Blender, PC target GTX 1660 Super 6 GB, Godot 4.7.2 Forward+, 2560 × 1440 a 60 fps stabili (16,7 ms anche nei punti peggiori, D-086; fino al 27/12/2026 era 1080p, D-009).

## Decisioni da prendere (per Valerio)

| # | Decisione | Raccomandazione |
| --- | --- | --- |
| D1 | Stile del mondo | **"Libro illustrato vivo"**: 3D dipinto a mano morbido (materiali del 09, resa pittorica leggera del 04), con l'inchiostro (08) come linguaggio di magia e stati, e l'incisione (05) solo per Bestiario e interfaccia |
| D2 | Come si mostra una pagina tagliata | Parti **bianco carta** con bordo strappato e filo di cucitura. Pagina redatta: **barre nere**. Pagina intera: colore pieno con filo d'oro |
| D3 | Rendering | Forward+ senza SDFGI, SSR e volumetrica; luce baked dove possibile; budget post-process 1,5 ms |
| D4 | Budget poligonali | Creatura media 8–15k tri, Warden 50–80k tri, Wren 25–30k tri |
| D5 | Crediti Higgsfield | Nessun credito speso finora. Proposta: massimo 12 crediti per 8 tavole chiave, dopo il verdetto del test Blender (sezione 6) |

---

## 1. Pilastri visivi

Il tema del gioco è un libro che si è slegato: le creature sono pagine scritte con inchiostro vivo, e certe pagine sono state tagliate. Lo stile deve far sentire questo senza spiegarlo.

1. **Il mondo è una pagina viva.** Ogni superficie ha una grana di carta sotto il colore, e i contorni sono tratti d'inchiostro. Non fotorealismo, non cartone animato piatto: illustrazione che si muove.
2. **Una pagina mutilata si legge a colpo d'occhio.** Bianco carta = manca un pezzo del racconto. Barre nere = la Cancelleria ha censurato. Colore pieno = la storia è intera. Questa regola vale per creature, luoghi, UI e VFX, senza eccezioni (storia: regola 4 del mondo).
3. **Calore sotto pressione.** Il mondo è organico, caldo e curvo. La Cancelleria è geometria: linee rette, simmetria, righe da quaderno, grigio-azzurro. Dove i due si toccano c'è il conflitto, e lo si vede prima di capirlo.
4. **Prima la silhouette, poi il dettaglio.** Ogni creatura deve essere riconoscibile in nero pieno a 64 px. Il dettaglio è dipinto nelle texture, non modellato.
5. **Producibile da una persona.** Pochi materiali, pochi shader riusati ovunque, mesh semplici. Se uno stile richiede un lavoro unico per ogni asset, non è il nostro stile.
6. **Mai grimdark, mai parodia.** Tono: fiaba con inquietudine. Meraviglia prima, minaccia dopo. L'unico nero pieno è l'inchiostro vivo e la censura.

## 2. I quattro stili candidati

Esito della prima tornata (vedi `esplorazione-stile.md`): 04, 05, 08 e 09 sono quelli che Valerio ha scelto di provare su un modello 3D.

| | 04 Acquerello | 05 Incisione | 08 Inchiostro vivo | 09 Diorama |
| --- | --- | --- | --- | --- |
| Identità col tema | Media: fiaba, non libro | **Altissima**: è il Bestiario | **Altissima**: è la trama | Bassa: gioco da tavolo |
| Come si fa in Godot | Texture dipinte + overlay carta in screen space + sfumatura dei bordi. Un filtro Kuwahara è troppo caro a pieno schermo | Shader a tratteggio (tonal art map) su luce/ombra, in spazio oggetto | Palette ridotta + outline + soglia di toni. Poco costoso | Materiali morbidi "argilla", normali minime, DOF opzionale |
| Costo di produzione solo dev | Medio: texture dipinte, ma tollerante agli errori AI | **Alto**: il tratteggio sfarfalla in movimento e su terreno grande | Basso | **Basso**: regge asset AI semplificati |
| Prestazioni GTX 1660 Super | Buone se il post-process resta un solo passaggio | Medie: tratteggio sul terreno costa fill rate | Ottime | Ottime, tranne tilt-shift |
| Leggibilità in combattimento | Buona | Media (il tratteggio sporca la forma) | **Bassa** su tutto il mondo | Buona |
| Distinzione tra 7 terre | Buona (colore) | Debole (monocromo) | **Debole** (sepia e nero) | Buona |
| Rischio principale | Instabilità temporale dei bordi | Sfarfallio e costo | Sette terre tutte uguali; stati colore illeggibili | Tilt-shift contraddice una telecamera da action RPG |

**Raccomandazione D1: non scegliere uno solo, assegnare un ruolo a ciascuno.**

- **Mondo e creature: 09 + 04.** Mesh semplici e morbide, materiali dipinti a mano come nel 09 (economici, adatti all'AI), con la resa leggera del 04: grana di carta sullo schermo, pigmento che si accumula nelle ombre, bordi appena sfumati. Tilt-shift escluso.
- **Linee e magia: 08.** Il contorno è un tratto d'incisione e di miniatura, a spessore variabile con tratto netto, mai un pennello sumi-e: il tratto a pennello è il riconoscimento di Okami e va evitato (idea I-19). Contorno a inchiostro sulle creature e sugli oggetti interagibili (inverted hull, vedi sezione 6) e tutto ciò che è scritto con l'inchiostro vivo: poteri, stati delle pagine, filo d'oro. L'inchiostro è l'unico elemento emissivo del gioco.
- **Libro e interfaccia: 05.** Tavole del Bestiario e menu in stile incisione colorata a mano. Qui lo shader di tratteggio non è un costo, perché sono immagini e non una scena.

Perché funziona: il giocatore vede il mondo dipinto e leggibile, e vede il *libro* quando guarda il Bestiario o usa l'inchiostro. Il passaggio tra i due è la metafora del gioco.

**Criterio di verifica (da applicare ai risultati della sessione Blender).** Il Bonnacon, in Godot, a 1080p con la GTX 1660 Super: (a) silhouette leggibile a 30 m; (b) parte posteriore bruciata e criniera distinte in luce di mezzogiorno e di notte; (c) pagina tagliata simulata (zampe posteriori bianche) leggibile in meno di un secondo; (d) frame time del solo stile sotto 1,5 ms. Se (a)–(c) falliscono con questa miscela, il ripiego è il solo 09 con outline a inchiostro.

## 3. Style guide

### Palette globale (la spina dorsale comune)

Tutte le terre condividono carta e inchiostro, così restano un solo libro. Solo i mezzitoni cambiano per terra.

| Ruolo | Esadecimale | Uso |
| --- | --- | --- |
| Carta pagina | `#F2E6CB` | Fondo UI, cielo, luce alta |
| Bianco taglio | `#F7F3EA` | **Solo** parti tagliate. Mai usato altrove come colore dominante |
| Inchiostro seppia | `#2B1D14` | Contorni, testo, ombre profonde (mai nero puro) |
| Inchiostro vivo | `#14110F` con bordo caldo | Magia, sangue di Wren |
| Oro d'inchiostro | `#D9A441` | Emissivo: poteri, filo di una pagina intera, cose interagibili |
| Grigio Cancelleria | `#5B6B7A` | Architettura e oggetti della Cancelleria |
| Nero censura | `#0B0B0B` | **Solo** barre di redazione |
| Rosso correzione | `#B23A2E` | Segni da correttore, sigilli, creature corrette |

Regole: il bianco taglio e il nero censura non compaiono mai come colori ambientali, per poter funzionare da segnale. Il saturo massimo è riservato a creature e oggetti importanti, l'ambiente resta a saturazione media.

### Le sette terre

| Terra | Colori dominanti | Luce | Atmosfera | Forma e motivo |
| --- | --- | --- | --- | --- |
| **Stillmere** | verde salvia `#7E8F5A`, ocra canneto `#C9A961`, nebbia `#A7B8B4`, fango `#5A4A38` | Coperta, diffusa, sole basso nella nebbia | Nebbia fitta, acqua a specchio, umidità | Orizzontali lunghe, canne verticali, curve basse. Torre storta del villaggio come punto di riferimento |
| **Cedar Deep** | verde nero `#1F3A2E`, rosso cedro `#7A3E2A`, raggi d'oro `#E8C468` | Raggi di luce che cadono tra i tronchi, resto in penombra | Chiuso, quasi senza cielo | Verticali enormi, tronchi come colonne. I sette splendori di Ḫumbaba come unica luce colorata |
| **Hollow Plains** | paglia `#D8B35A`, siena secca `#B5683A`, cielo polveroso `#E7D9B8` | Sole duro, ombre lunghe, orizzonte enorme | Vento, polvere, silenzio. Villaggi vuoti | Orizzontale totale. Pochi oggetti verticali isolati (case vuote) |
| **Eight Vales** | giada a terrazze `#4E9A7A`, ardesia `#6C7FA3`, vermiglio `#C8452F`, neve | Aria limpida, contrasto alto, nuvole sotto di noi | Altitudine, vento pulito | Diagonali, terrazze, ponti. Otto di tutto (porte, tini, valli) come ritmo |
| **The Narrows** | verde-azzurro `#2F7F86`, schiuma `#A9D6CF`, legno di deriva `#8C7B65`, corallo `#E2724A`, argento luna `#C9D6E8` | Mare luminoso di giorno, luna d'argento di notte | Salsedine, riflessi | Curve di scafi, rupi gemelle ai lati dello stretto. Le due rive hanno colori diversi |
| **The Floe** | azzurro ghiaccio `#BFE1EE`, blu notte `#1D3552`, osso `#EFEFE6`, aurora `#6FE3B3` | Sole basso e radente, lunga ora dorata fredda | Aria cristallina, silenzio | Lastre, crepe, specchi. Il bianco qui è neve: serve un contrasto di materiale col bianco taglio (neve azzurrata, mai carta) |
| **Scrivenhold** | pietra `#8E8C86`, blu inchiostro notturno `#1E2A44`, ambra lampada `#F0A93C`, rosso ceralacca `#8C2F2F` | Soprattutto notte: lampioni, finestre, luna | Ordine, silenzio, righe | Simmetria, griglie, righe da quaderno nelle facciate. Linee dritte dove altrove sono curve |

Hub e momenti speciali: **Archive** (prologo) in carta e seppia quasi monocromi, è il luogo dove si capisce lo stile. **Pulpwater Mill** (metà): bozze scartate, i colori hanno la grana grossa di una carta riciclata.

### Luce e atmosfera

**Niente a caso, niente in mezzo (D-075, 27/12/2026):** ogni edificio, percorso e oggetto ha uno scopo o un motivo scenografico e lascia libero il passaggio. Proposta di misura: 2 m sui percorsi principali, 1,2 m sui secondari.

**Mai cupo (D-074, 27/12/2026):** di giorno luce viva, ombre aperte e colori pieni. Il buio resta a notte e mareggiata, e anche lì il percorso si legge sempre. Vale per tavole, preset di luce e materiali.

- Una luce direzionale con ombre (2 cascate in Godot, che ne offre 1, 2 o 4; 2048), cielo che fa da riempimento, ombre colorate di freddo e luci di caldo.
- Ombreggiatura a rampa morbida a tre toni, non a due: serve alla grana carta.
- Rim light dorato sulle creature (fresnel), intensità legata al valore di pagina: più intera, più calda.
- Nebbia in profondità con colore di terra, non volumetrica. La profondità si fa col **valore** (più chiaro e freddo in lontananza), non con il colore.
- Pioggia forte indebolisce chi è fatto di inchiostro (storia): i contorni delle creature a inchiostro si sbavano e si schiariscono.

### Forme e proporzioni

- Linguaggio: mondo = forme tonde e leggermente pesanti; Cancelleria = rette, simmetria; Unbound (Tessel) = cuciture, toppe, asimmetria.
- Ogni creatura ha **un tratto firma esagerato di circa il 30%** (la criniera del Bonnacon, le otto teste di Orochi). Tutto il resto resta semplice.
- Wren: 5,5 teste di altezza, mani e piedi leggermente grandi per leggerli in lontananza, silhouette semplice con lungo cappotto da apprendista.
- Umani nei villaggi: 5 teste, tratti semplici, abiti con una nota di colore locale.
- Niente simmetria perfetta sulle creature del mondo, simmetria perfetta quasi ovunque sulla Cancelleria.

### Livello di dettaglio

Dettaglio "alla scala della pittura": pennellate e gradienti, mai rumore fotografico. Normali solo su eroi e Warden. Erba e foglie sono ciuffi sagomati a mano, non singole lame. Il testo sulle superfici (insegne, libri) è glifi inventati, mai parole leggibili generate dall'AI. Bordi strappati e carta visibile compaiono solo dove la regola 4 lo richiede.

### Budget

| Asset | Triangoli (LOD0) | Texture | Texel density |
| --- | --- | --- | --- |
| Wren | 25–30k | 2K, 1 materiale | 768 px/m |
| Creatura piccola (< 1 m) | 3–6k | 1K | 512 px/m |
| Creatura media | 8–15k | 2K | 512 px/m |
| Creatura grande | 20–35k | 2K | 512 px/m |
| Warden | 50–80k, diviso in parti | 2 × 2K | 512 px/m |
| Umano / NPC | 8–12k | 1K | 512 px/m |
| Prop piccolo / medio | 200–1,5k / 1,5–5k | atlante condiviso | 256 px/m |
| Edificio, pezzo modulare | 2–15k | trim sheet condivisi | 128–256 px/m |
| Albero | 1–3k, LOD a 300 | atlante | 128 px/m |

Scena completa a 2560 × 1440 / 60 fps (D-086; i numeri qui sotto erano stati scelti per 1080p, da riverificare): **2–3 milioni di triangoli visibili**, **max 1500 draw call**, **VRAM ≤ 4 GB** (margine su 6 GB). Texture compresse VRAM (BC7), mipmap sempre attive. LOD e HLOD obbligatori per il mondo aperto (vedi skill `godot-genre-open-world`). Tre LOD per ogni creatura: 100% / 40% / 12%.

## 4. Linee guida per elemento

### Creature

- **Silhouette**: test del nero pieno a 64 px. Ogni creatura ha una silhouette distinta dalle altre della stessa terra. Ogni 4 creature almeno una ha una forma impossibile da confondere (alata, serpentina, enorme).
- **Leggibilità in combattimento**: il punto debole ha un accento d'oro. L'attacco ha un **tratto d'inchiostro** (arco d'oro) che compare 0,3–0,5 s prima del colpo. Nessuna informazione solo con il colore: sempre anche forma o movimento.
- **Indole** (benevola / ambigua / ostile): linguaggio della postura e dei contorni. Benevola: forme tonde, contorno sottile. Ostile: spigoli, contorno spesso. Ambigua: entrambe.
- **Qualità del 3D (D-049, 21/12/2026):** dettaglio massimo, leggibile e pulito su tutta la creatura (volto, occhi, capelli o pelo, corpo, mani, vestiti), prompt Higgsfield scritti per ogni creatura dalla sua scheda, nessun contorno disegnato (D-078). Regole e controlli in [`standard-qualita-creature-3d.md`](../standard-qualita-creature-3d.md).
- **Una sola forma per creatura: quella intera (D-046, 21/12/2026).** Le creature escono dal libro già nella loro forma definitiva. Gli stati visivi del corpo (tagliata, redatta, corretta, inchiostro amorfo) sono stati **abbandonati**: costerebbero a ogni creatura una seconda versione. Ciò che la pagina racconta (dove trovarla, come batterla, i suoi punti deboli) passa dalla pagina del Bestiario e dal gioco, non da un cambio di aspetto del corpo. Colore pieno, filo d'oro lungo i contorni, grana di pittura. Le prove sono nella storia del repository (`design/art/stati-pagina-proposte.md`, tavola 6 e prove d'inchiostro, ora superate).

### Personaggi

- **Wren**: abiti color crema e lino non tinto, il colore più simile alla carta del gioco (indizio discreto, mai spiegato). Dita sporche d'inchiostro nero, borsa con il libro. Silhouette semplice e neutra, così il giocatore la legge su tutti gli sfondi.
- **Tessel**: patchwork rosso e ocra, cesoie da tagliafili alla cintura, cuciture visibili. Calda e asimmetrica.
- **Ostrand**: alto, grigio Cancelleria, abiti abbottonati e righe verticali, lunghe cesoie da scrivano. Simmetria perfetta.
- **L'Autore**: scrivano il cui corpo e le cui parole si accorciano. Frasi a tre parole, linee di un solo spessore.
- **Pim**: unica macchia di giallo pieno nei villaggi; è la sola persona che dice cose vere ad alta voce.
- Regola: ogni personaggio importante ha **un colore firma** e una forma firma, visibili da lontano.

### Ambienti

- Composizione "da illustrazione di libro": primo piano, piano medio e fondale ben separati per valore.
- Ogni terra ha **un punto di riferimento** visibile da lontano (torre storta di Stillmere, cedro più grande di Cedar Deep, e via così).
- Il giocatore si orienta con la silhouette del terreno prima che con la mappa.
- Cancelleria: ovunque righe dritte, simmetria, sigilli; mai alberi, tranne potati.
- Segnali: ciò che si può studiare o leggere ha un lieve filo d'oro.

### Interfaccia: il libro come interfaccia

- **HUD minimo**, su carta: barra di salute come macchia d'inchiostro che si svuota, risorsa inchiostro come calamaio. Nient'altro a schermo in esplorazione.
- **Il Bestiario è lo schermo principale.** Pagina sinistra: tavola della creatura in stile incisione (05). Sconosciuta = solo contorno; più la si studia, più si colora a mano, e la barra di progresso *è* la tavola. Pagina destra: testo e note a margine in grafia a mano.
- **Salvare = leggere a riposo**: il gesto di girare pagina è l'animazione del salvataggio.
- Font da valutare (licenza da verificare, solo OFL): un serif da incisione (es. IM Fell) per il testo, una grafia a mano per le note. Testo italiano con accenti e ė̈ per i nomi come Ḫumbaba.
- Accessibilità: contrasto minimo 4,5:1 su carta, testo scalabile, ogni informazione con una forma oltre al colore. Va controllato anche con daltonismo.
- Colore: l'oro solo per ciò che si può usare, il rosso solo per la Cancelleria.

### VFX dei poteri

- **Ogni potere è un tratto.** Il giocatore *scrive* nell'aria: strisce a nastro (mesh trail) di inchiostro nero con bordo d'oro e gocce, non fiamme né scintille.
- Ogni "passaggio" ottenuto da una creatura prende l'**accento di colore della sua terra** nel canale oro, per ricordarlo.
- Particelle: scaglie di carta bruciata e gocce, mai fumo realistico.
- Budget: max 2000 particelle per effetto, max 3 effetti grandi contemporanei, GPUParticles3D, overdraw controllato (dissolvenze per soglia di rumore, niente sprite trasparenti enormi).
- Annullare una redazione: le barre nere si sciolgono in inchiostro, che sale lungo il braccio di Wren (è la fonte di risorsa).

## 5. Pipeline degli asset

### Flusso

0. **Regola dal test Bonnacon: base Higgsfield + rifinitura.** La versione che parte da un concept/modello Higgsfield e poi si rifinisce a mano in Blender batte quella costruita tutta a mano. Vale per tutte le creature medie e piccole; i Warden si rifiniscono di più.
1. **Concept** su Higgsfield, a partire dalla scheda del bestiario (modello qui sotto).
2. **Viste pulite** (frontale, laterale, tre quarti) su sfondo grigio, per riferimento.
3. **Modello base**: generazione 3D da immagine (come nel test Bonnacon) oppure blocco a mano.
4. **Blender**: ritopologia al budget, UV, dipinto delle texture, maschere di pagina (canale dedicato), armatura.
5. **Esportazione glTF 2.0** (`.glb`), asse Y su, scala 1 unità = 1 m.
6. **Godot**: import, materiale con lo shader comune, LOD, collisioni, scena `.tscn` della creatura.
7. **Registro**: ogni asset generato con AI va in `assets/ai-generated/AI_ASSET_LOG.md` (strumento, prompt, data, modifiche).

Un modello generato dall'AI non si usa mai grezzo: i file grezzi (es. i 45 MB del Bonnacon) restano in `assets/art/concept/` o fuori dal repo; in `assets/art/creatures/` entra solo l'asset ritopologizzato.

### Nomi e cartelle

```text
assets/art/creatures/{slug}/        crt_{slug}_lod0.glb, crt_{slug}_lod1.glb, crt_{slug}_lod2.glb
assets/art/creatures/{slug}/tex/    crt_{slug}_albedo.png, crt_{slug}_mask.png
assets/art/concept/{slug}/          {slug}_concept_v01.png, {slug}_ref_front.png, {slug}_ref_side.png
assets/art/3d/props/                prp_{nome}.glb
assets/art/3d/env/{terra}/          env_{terra}_{nome}.glb
assets/ui/                          ui_{nome}.png
assets/vfx/                         vfx_{nome}.tscn
```

`{slug}` minuscolo con trattini, senza accenti (`humbaba`, `yamata-no-orochi`). Versioni: `_v01`, `_v02`. Importazioni modificabili restano in `.blend` sotto `assets/art/3d/source/` (LFS).

### Canale maschera di pagina

Texture `crt_{slug}_mask.png`, canali:

| Canale | Contenuto |
| --- | --- |
| R | Parti **tagliate** (1 = bianco carta quando la pagina è tagliata) |
| G | Parti **redatte** (1 = barre nere) |
| B | Inchiostro/oro emissivo (filo, punti deboli) |
| A | Usura e grana di pittura |

Nessun parametro di stato per creatura (D-046): una sola forma, quella intera.

### Modello di prompt Higgsfield (da scheda a immagine)

**Regola generale (Valerio, 20/12/2026, anche in `CLAUDE.md`).** Ogni prompt per immagini, video e render 3D su Higgsfield è super dettagliato in ogni aspetto e si basa sulle informazioni delle altre sessioni: scheda del bestiario, narrativa, questa art direction, meccaniche. Nessun campo del modello resta generico: se un dato manca nelle fonti, si chiede o si segna come ipotesi. Per video e 3D si aggiungono: movimento e durata, camera, loop o no, topologia e scala (1 unità = 1 m), pose di riferimento.

Si compila dai campi della scheda del bestiario (Aspetto → anatomia e materiali, Comportamento → posa, Ambientazione → sfondo, taglia e indole → proporzioni e postura). Parte fissa dello stile, da aggiornare quando D1 sarà confermato:

```text
STYLE: stylized 3D game creature concept in a living storybook look: soft hand-painted materials, simple rounded forms, subtle paper grain, thin sepia ink outline, warm gold ink accents on glowing or magical details, muted-to-medium saturation. Chunky readable silhouette.
SUBJECT: {creatura, nome descrittivo non del mito}, {taglia in metri e confronto con un umano}, {indole espressa nella postura}.
ANATOMY AND PROPORTIONS: {dalla scheda}, signature trait exaggerated by about 30%: {tratto firma}.
SURFACES: {pelle, pelo, corna, materiali, colori} painted gradients, no photographic noise.
PAGE STATE: {INTERA: full color / TAGLIATA: the part of the body the tale forgot ({parte}) is blank paper white with a torn edge and a small stitched seam / REDATTA: flat black censor bars across the body}.
POSE AND ACTION: {dal Comportamento}.
SETTING: {dall'Ambientazione}, palette of {terra}: {colori della terra}.
LIGHT: {direzione}, warm key, cool fill, gold rim light.
CAMERA: full body, three-quarter view, camera at shoulder height, subject centered, clear silhouette.
CONSTRAINTS: original design, no text, no logos, not resembling any existing game or film creature, {cosa evitare dalla scheda}.
```

Per le viste di riferimento: stesso soggetto con "orthographic front view and side view, neutral grey background, even lighting, no perspective, A-pose / four-legged neutral stance".
Per i tre stati della stessa creatura: stesso seme e stesso prompt, cambiando solo la riga PAGE STATE, così le tre versioni restano confrontabili.

**Piano crediti (proposta, non speso).** 8 tavole chiave, circa 1,5 crediti l'una, **12 crediti in tutto**: (1) Wren, (2) Ostrand, (3) Archive, (4) Stillmere, (5) Scrivenhold di notte, (6) Bonnacon in tre stati su un'unica immagine, (7) schermata del Bestiario, (8) VFX di un potere. Da avviare dopo il verdetto del test Blender, per non pagare tavole nello stile sbagliato. Restano circa 58 crediti.

## 6. Realizzazione in Godot

- **Contorno**: *inverted hull* (seconda superficie con normali invertite) su creature e oggetti interagibili. È economico e stabile in movimento. Un contorno a schermo (depth + normal) solo se serve per il terreno. Da misurare.
- **Materiale creatura**: ombreggiatura a rampa, rim fresnel dorato, canale maschera di pagina, grana di carta in coordinate schermo.
- **Post-process**: **nessuno** dal 22/12/2026 (filtro carta abbandonato, D-050): la resa si ottiene da materiali, luce e tonemap. Il testo originale diceva: un solo passaggio di schermo con grana di carta, vignettatura leggera, bordi sfumati. Obiettivo ≤ 1,5 ms a 1080p sulla GTX 1660 Super. Kuwahara e altri filtri larghi solo su mezza risoluzione, se mai.
- **Luce**: niente SDFGI, niente SSR, niente volumetrica. Luce baked (LightmapGI) per hub e interni, nebbia di profondità.
- **Terreno e vegetazione**: shader unico per terreno con pennellate triplanari, ciuffi d'erba a carte, alberi con LOD e imposter lontani.
- **Trasparenza**: un materiale spaziale che scrive `ALPHA` passa alla pipeline trasparente, anche con alpha sempre 1: ordine di disegno sbagliato, niente ombre, niente SSAO. Le parti tagliate (bordo strappato) si fanno con `ALPHA_SCISSOR_THRESHOLD`, che resta nel passaggio opaco, oppure restano opache con la texture di carta.
- **Lettura dello schermo**: per il post-process si usa `hint_screen_texture` con `SCREEN_UV`, non il vecchio `SCREEN_TEXTURE`.
- **Controllo dei shader**: ogni `.gdshader` si compila in headless con lo script della skill `godot-shaders` (`tests/compile_shaders.gd`) e il log non deve contenere `SHADER ERROR`. Il compilatore headless non prova il driver della GPU: il frame time si misura sulla GTX 1660 Super.
- **Esportazione**: `.glb`, un solo materiale per creatura, test d'import automatico (conteggio triangoli e dimensione texture) prima del merge.
- **Verifica** (regola del progetto): una schermata catturata in `production/qa/evidence/` per ogni asset che cambia l'aspetto del gioco, e un profilo di frame time per lo stile.

## 7. Coerenza con le altre sessioni

- **Test Blender del Bonnacon**: questo documento dà il criterio di verifica della sezione 2. Quando i risultati arrivano, si aggiorna solo D1 e il prompt di stile della sezione 5.
- **Meccaniche** (`design/mechanics/`, in scrittura): serve a questa art direction come si guadagna e si spende l'inchiostro. Gli stati visivi delle creature sono abbandonati (D-046).
- **Narrativa**: i colori firma e i motivi delle terre vengono da `regioni-e-creature.md`; se un nome o un'ambientazione cambia, si aggiorna la tabella delle terre.

## 8. Rischi e prossimi passi

| Rischio | Mitigazione |
| --- | --- |
| La miscela di stili diventa incoerente | Un solo shader materiale e un solo post-process per tutto il mondo. Il 05 solo nell'interfaccia |
| Il bianco taglio si confonde con la neve (Floe) o con la carta dell'Archive | Neve azzurrata, mai bianco carta. L'Archive è già a carta e seppia, quindi il taglio lì ha un bordo strappato netto |
| Asset AI incoerenti tra loro | Un solo modello di prompt, ritopologia obbligatoria, un solo set di texture dipinte |
| Costo di 104 creature per una persona | Tre classi di qualità: Warden (a mano), medie (da base AI ritoccata), piccole (da base AI quasi diretta). Vertical slice con 5–8 creature |
| Prestazioni sulla GTX 1660 Super | Budget della sezione 3, misurato a ogni terra completata |

Dati dal test Bonnacon da tenere presenti: 19 428 triangoli (dentro la fascia 20–35k per le creature grandi, criniera 10 340), un solo materiale con maschera vertex color, contorno con Solidify, fumo da fare in Godot come particelle. Material Maker non esporta da riga di comando (crash): le mappe PBR restano generate in Blender con lo script del test.

Prossimi passi, in ordine:

1. Chiudere il test Blender e confermare D1 sui criteri della sezione 2.
2. Prototipo dello shader materiale e del post-process, misurati sulla GTX 1660 Super.
3. Le 8 tavole chiave (12 crediti).
4. `/art-bible` per trasformare questo documento nell'art bible ufficiale e `/asset-spec` per le schede per asset.
5. Vertical slice: Archive e Stillmere con Hodag, Kappa, Tarantasio.

## 9. Skill usate in questa revisione

Come chiede `docs/SKILLS.md`: `godot-shaders` (trasparenza, `hint_screen_texture`, controllo di compilazione headless). `art-bible` caricata ma **non eseguita**: richiede `design/gdd/game-concept.md` o `design/game-brief.md`, che non esistono, e `docs/SKILLS.md` la prevede solo se lo stile cambia. Nel suo caricamento il comando di shell iniziale non è stato eseguito perché la cartella non è fidata in questa sessione, quindi nessun controllo di configurazione è stato verificato. Questo documento resta la fonte finché non esiste un brief di gioco.

## 10. Tavole chiave (20/12/2026)

Generate su Higgsfield (`seedream_5_5`, 12 crediti in tutto) a partire dagli stessi dati delle altre sessioni: schede dei personaggi, level design di Stillmere, meccaniche (gesto Catalogue, righe mancanti), art direction. File in `assets/art/concept/key-plates/`, prompt completi in `assets/ai-generated/prompts/key-plates-2026-12-20.md`, riga per ciascuna in `AI_ASSET_LOG.md`.

| Tavola | Cosa fissa |
| --- | --- |
| 01 Wren, turnaround | Default del giocatore: cappotto color carta, dita nere d'inchiostro, un solo filo d'oro |
| 02 Ostrand | La Cancelleria è rette, simmetria e grigio-azzurro, con rosso solo nei sigilli |
| 03 Archive | Hub quasi monocromo carta e seppia, oro solo nell'inchiostro |
| 04 Stillmere | Palette salvia, ocra e nebbia; torre storta come punto di riferimento |
| 05 Scrivenhold di notte | Facciate a righe da registro, il bianco carta solo negli avvisi ufficiali |
| 06 Bonnacon in tre stati | Intera, tagliata (bianco con strappo, cucitura e tratteggio), redatta (barre nere) |
| 07 Schermata del Bestiario | La tavola si colora man mano che si studia: è la barra di progresso |
| 08 Gesto Catalogue | L'inchiostro è l'unico elemento emissivo; nastri neri con bordo d'oro |

Cose da correggere nelle prossime generazioni: nella 08 la scriba ha occhiali e chignon, ma vale il design della 01; nella 07 compare una scritta quasi leggibile che non va riprodotta. Il modello rende "illustrazione" più che "3D", come atteso per un concept: l'aspetto reale lo fanno gli shader.

## 11. Shader dello stile (20/12/2026)

Primo prototipo degli shader della variante c, in `assets/art/shaders/`, con scena di prova in `prototypes/art-style-test/` e immagini in `production/qa/evidence/art-style-test/`:

| File | Cosa fa |
| --- | --- |
| `storybook_world.gdshader` | Materiale del mondo e delle creature: rampa a tre toni morbida, rim dorato, variazione di pigmento. Una sola forma per creatura (D-046): gli stati della pagina sono stati rimossi. Opaco, non scrive `ALPHA` |
| `ink_outline.gdshader` | Contorno a scafo rovesciato, sottile e a spessore variabile, che cresce con la distanza fino a un massimo |
| ~~`paper_post.gdshader`~~ | **Rimosso il 22/12/2026 (D-050).** Era un passaggio a schermo intero con pigmento, grana, tinta carta e vignettatura |

Convenzione della maschera di pagina nei colori dei vertici: **rimossa** insieme agli stati (D-046); i colori dei vertici sono liberi.

Stato della verifica: gli shader compilano in Godot 4.7.2, la scena gira. I quattro stati della pagina, verificati qui, sono poi stati rimossi (D-046).

**Misure sulla GTX 1660 Super** (1920×1061, vsync spento, 600 fotogrammi, media di 2 esecuzioni, scena con 6000 canne, 14 capanne e una torre):

| Configurazione | Frame time medio |
| --- | --- |
| Materiale standard | 1,47 ms |
| Libro (rampa a tre toni, stati della pagina) | 1,48 ms |
| Libro + contorno a scafo rovesciato | 1,47 ms |
| Libro + contorno + grana di carta | 2,12 ms (p95 2,40 ms) |

Lettura: libro e contorno costano praticamente zero. La grana di carta aggiunge circa **0,65 ms**, dentro il budget di 1,5 ms per l'intero stile, che resta rispettato. Le prime tre righe sono quasi uguali perché 1,47 ms è probabilmente un pavimento della CPU: il costo reale della GPU per materiale e contorno è quindi *al massimo* 1,47 ms, non è misurabile con questa scena. La grana invece supera il pavimento, quindi costa almeno quei 0,65 ms. È un costo fisso per pixel, che non cresce con la quantità di geometria.

Decisione: non ottimizzo ora. Se il budget generale dovesse stringersi, il primo intervento è sostituire i due rumori procedurali di `paper_post.gdshader` con una sola lettura da una texture di rumore ripetibile (circa 8 funzioni hash in meno per pixel). Va misurato prima e dopo con lo stesso benchmark, e il passaggio si può anche spegnere dalle impostazioni grafiche (tasto P nella scena di prova).

Nota per chi aggiorna il repo: dopo ogni pull serve `godot --headless --import`, altrimenti compare l'errore "Bestiary non dichiarato".


Skill usate in questo giro: `godot-shaders` (sintassi spaziale e canvas_item, controllo di compilazione headless, regola sull'`ALPHA`); `art-bible` non eseguita (manca il brief di gioco, vedi sezione 9).

## Concept degli ambienti delle prossime terre (21/12/2026)

Tre tavole in `assets/art/concept/environments/`: Cedar Deep (`cedar-deep.jpg`), Hollow Plains (`hollow-plains.jpg`), Eight Vales (`eight-vales.jpg`), nello stile c e con le palette della sezione sulle sette terre. Servono a fissare atmosfera e luce prima di una bibbia visiva per terra (come `stillmere-bibbia-visiva.md`). Da ricontrollare: sette raggi di luce (sono 5-6), otto porte e tini (sono dieci). Prompt e job in `assets/ai-generated/prompts/environments-2026-12-21.md`.

### Prop sparsi di Stillmere e Cedar Deep (21 dicembre)

Cedro, canna e roccia low-poly (88, 27 e 20 triangoli) in `assets/art/3d/environments/props/`, modellati con `tools/blender/make_props.py` sul concept `assets/art/concept/environments/props-cedro-canna-roccia.jpg`. Sono forme di blockout rifinito, non gli asset finali (nessuna texture dipinta, nessun contorno). Le regole di spargimento stanno in `src/levels/*/data/*_dressing.json`.

## Aumento moderato della qualità grafica (21/12/2026)

Partenza misurata sulla GTX 1660 Super (1080p, libro + contorno + carta): 1,9-2,5 ms a frame, con il contorno quasi a costo zero. Il budget di frame è 16,6 ms (GPU 13), quindi c'è margine. Si spende una piccola parte di quel margine, non tutto, perché la scena reale (terreno, 40.000 canne, creature) costerà molto di più del test.

**Cosa si accende** (`style_test.gd`, `_apply_quality`, tasto `Q`, `--quality=off` per la partenza):

| Voce | Partenza | Qualità alta | Perché |
| --- | --- | --- | --- |
| Atlante ombre direzionali | 2048 | 4096 | Nello screenshot di Valerio i bordi delle ombre sono scalettati |
| Filtro ombre | morbido basso, sfocatura 1,0 | morbido alto, sfocatura 1,6 | Ombre da acquerello, non da pixel |
| MSAA 3D | spento | 2x | Bordi di canne e contorni a larghezza variabile |
| Anisotropico | spento | 8x | Strade, passerelle e terreno visti di taglio |
| SSAO | spento | **tolta dopo la misura** (era media, raggio 1,2, intensità 1,4) | Dava peso a props e creature, ma costava troppo (vedi misura) |
| Bagliore | spento | leggero (0,35), soglia 1,0 | Solo emissivo (oro, fuochi): non sbianca la scena |

Non si accende: SDFGI, SSR, nebbia volumetrica, ombre sulle luci omni (restano fuori budget, `stillmere-level-design.md` §5.5).

**Misura** (protocollo `docs/tech/ottimizzazione-godot-gtx1660.md` §7): `godot --path . prototypes/art-style-test/style_test.tscn -- --benchmark` esegue ora cinque configurazioni da 600 fotogrammi; la quinta è "tutto + qualità alta" e il confronto utile è fra la quarta (partenza) e la quinta. Risultato in `user://style_benchmark.txt`. Soglie: la quinta deve restare entro +2 ms dalla quarta; se supera, taglio in ordine SSAO, bagliore, MSAA a spento, ombre 2048. **Misura su GPU reale da fare** (da questo ambiente non è possibile: render software).

**Misura sulla GTX 1660 Super (1080p, 21/12/2026, a cura del coordinamento):** partenza (config 4) 1,86 ms, p95 2,18; qualità alta con SSAO (config 5) 4,21 ms, p95 4,72; differenza +2,35 ms, oltre la soglia di +2 ms. Primo taglio dell'ordine previsto: **SSAO tolta**. Resta: ombre 4096 con filtro alto, MSAA 2x, anisotropico 8x, bagliore leggero. Da rimisurare dopo il taglio (flag `--bench-quality=high` per far girare anche le configurazioni 0-3 a qualità alta; nel caso la differenza sia ancora sopra soglia, prossimo taglio: bagliore, poi MSAA, poi ombre 2048).

## Resa colori: nuovo standard (22/12/2026)

Il test di stile risultava opaco, sbiadito e scuro rispetto ai render Higgsfield/Blender. Corretti tonemap (ACES), rampa di luce (non più sotto 1), saturazione dell'albedo, riflessi a macchia, nebbia, cielo e carta (grana, tinta e vignetta ridotte). Tabella e valori in `stillmere-bibbia-visiva.md` §1b. Nel test: tasto `G` e `--grade=old` per il confronto. **Da verificare sulla GTX 1660 Super**: qui il render è software e non rappresentativo. Costo atteso nullo (valori e un termine speculare nella `light()`), ma il benchmark va rilanciato.

## Filtro carta abbandonato (22/12/2026, D-050)

Valerio: "abbandoniamo il filtro carta, usiamo un filtro più simile a quello di Higgsfield". Rimosso `paper_post.gdshader` (grana, tinta carta, vignettatura, pigmento) e il suo passaggio dal test di stile; ridotta anche la variazione di pigmento del materiale (0,07). La carta resta solo nell'interfaccia e nel Bestiario, non nel mondo 3D. Il benchmark ha ora quattro configurazioni: standard, libro, libro + contorno, libro + contorno + qualità alta. Risparmio atteso: circa 0,65 ms (misura del 20/12 sulla grana).
