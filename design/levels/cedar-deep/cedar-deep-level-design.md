# Cedar Deep: design del livello

*Capitolo 5, "Il guardiano dei cedri". Proposta di level design, 21 dicembre 2026. Scritta dalla sessione Level design con la stessa struttura di Stillmere. Fonti: `design/narrative/act2-cedar-deep-script.md`, `regioni-e-creature.md` (Cedar Deep, Ḫumbaba), `design/levels/cedar-deep/cedar-deep-pacing.md` (proposta della sessione Ispirazioni, ripresa qui), `design/mechanics/meccaniche-di-gioco.md`, `docs/quest-registry.md` (M-05, S-BO1..S-BO3), D-042 (sorgenti), D-046 (una sola forma per creatura).*

**Skill usate:** `level-design` (metriche, pacing come dati, soft-lock), `godot-genre-open-world` (densità di POI: nessun punto del percorso critico a più di 30 s da un POI), `quest-narrative-coherence` (controllo con registro e lore), `pacing-and-the-player-journey` (curva tensione-riposo del capitolo), `godot-scene-management` (struttura delle scene e delle zone).

**File:** `gen_layout.py` (fonte unica), `cedar_deep_layout.json`, `cedar_deep_map.svg/.png`, `cedar_deep_arenas.svg/.png`, `cedar_deep_height_preview.png`. L'R16 (`cedar_deep_height.r16`, 1024 × 1024, 2 MB) si rigenera con lo script e non è nel repository.

---

## 1. Concept

### 1.1 Idea in una frase
Una foresta di cedri che sale da un cantiere a un bosco sacro: più si sale, più gli alberi sono grandi e più il suono si ritira, fino a un guardiano che non è un mostro ma uno che non sa smettere.

### 1.2 Tema, emozione, leggibilità
- **Tema:** il dovere scambiato per ferocia. Il livello lo mostra con lo spazio: il cantiere è aperto, rumoroso e pieno di conti; il bosco sacro è chiuso, silenzioso e pieno di alberi più larghi di una casa.
- **Emozione.** Capitolo 5: competenza nuova (Annotate), poi dubbio (la pagina dice "terribile" ma i morti stanno tutti ai grandi cedri), poi rispetto. Non è una caccia: è una prova.
- **Regola di leggibilità.** Luce che scende con la salita: il basso è verde e pieno di luce, il bosco sacro è quasi buio con i sette fuochi come unici punti caldi. Le sorgenti d'inchiostro sono pozze nere con bordo dorato, sempre visibili (I-14, I-28).
- **Nessun nemico a caso.** Combattimento solo nell'arena della vedetta (5.5) e nella via FORZA (sette fuochi). Il labirinto del leshy, la squonk e il guardiano nella via PATTO non si combattono.

### 1.3 Struttura
Una **valle che sale** da sud a nord, 1024 × 1024 m (4 × 4 regioni da 256 m), con il fiume Cedar Run al centro e pareti che chiudono i lati. Un asse principale (il cantiere, il labirinto, il campo, la cresta, i cedri) e tre rami facoltativi (volpe a ovest, basajaun a est, mapinguari a sud-est).

Tratti del percorso critico, via PATTO (lunghezze in `cedar_deep_layout.json`):

| Tratto | Scene | Lunghezza | Salita | Pendenza max |
| --- | --- | --- | --- | --- |
| 1 | A1 rifugio, 5.1 cantiere | 186 m | 5 m | 7° |
| 2 | A2 tempesta, 5.2 labirinto | 180 m | 14 m | 13° |
| 3 | 5.3 Squonk Glen | 238 m | 33 m | 15° |
| 4 | 5.4 campo dei boscaioli | 254 m | 16 m | 31° |
| 5 | 5.5 Watch Ridge | 262 m | 29 m | 18° |
| 6 | 5.6 Hunter's Hollow e avvicinamento | 236 m | 5 m | 6° |
| 7 | 5.7 ritorno al cantiere, 5.8 patto | 730 m (ritorno incluso, poi di nuovo all'andata) | 8 m | 23° |

Totale **2086 m** (2816 m con il secondo viaggio ai cedri della via PATTO). A 4,5 m/s sono 8-10 minuti di sola camminata su 110-125 minuti di terra: il resto è scena, studio e combattimento, come nel pacing. Il giocatore passa per tutte le terre con lo stesso passo: una terra dell'atto II dura più di una della vertical slice perché ha meno strada e più scene.

### 1.4 Ritmo (ripreso da `cedar-deep-pacing.md`)

| Momento | Scena | POI | Tensione | Min. | Spazio |
| --- | --- | --- | --- | --- | --- |
| 1 | A1 il rifugio | C02a | 1 | 6 | Rifugio, riposo R1 |
| 2 | 5.1 il signore del bosco | C03a, C03b | 2 | 8 | Cantiere, hub |
| 3 | A2 la tempesta | C04a | 3 | 5 | Strada, solo ambiente |
| 4 | 5.2 camminare in tondo | C04b-C04j | 2 | 15 | Anello del leshy |
| 5 | 5.3 le lacrime nel sacco | C05a, C05b | 2 | 8 | Radura, riposo emotivo |
| 6 | 5.4 i vecchi boscaioli | C06a | 1-2 | 10 | Campo, R2, Annotate |
| 7 | 5.5 la vedetta | C07e | **4** | 12 | Watch Ridge (arena) |
| 8 | riposo dopo il picco | C08a | 1 | 4 | Hunter's Hollow, R3 |
| 9 | 5.6 davanti al guardiano | C09a | **4-5** | 10 | Avvicinamento in silenzio, linea d'ascia |
| 10 | PATTO 5.7, 5.8 | C03b, C09b | 3, **5** | 10, 8 | Cantiere, poi sorgente maggiore |
| 10 | FORZA 5.9 | C09a, fuochi F1-F7 | **5** | 20 | Sette fuochi con micro-riposi |
| 11 | 5.10 sera al rifugio | C02a | 1 | 6 | Rifugio, riposo R1 |

Regole controllate sul diagramma: si apre con riposo e dialogo (insegnamento); nessun intervallo oltre 12 minuti senza un beat a tensione ≤ 2; un riposo entro 5 minuti da ogni picco (R3 dopo 5.5, lettura al cantiere dopo 5.6); prima del climax c'è sempre una sosta (R3 o il cantiere); la tempesta sta nel tratto 2, lontana dai picchi (proposta 5 del pacing).

---

## 2. Mappa

### 2.1 Zone

| Zona | Centro | Funzione |
| --- | --- | --- |
| Approach / Refuge | (-100, 470) / (-150, 440) | Ingresso, A1 e 5.10, riposo R1 |
| Timber Yard, villaggio dei boscaioli | (-22, 394), raggio 50 | Hub: Lord Fell, conti, riposo R4, lettura ad alta voce (5.7). Quattro quote: cortile, terrazza a +5 m con lo sperone della casa della campana, anelli e ponti di corda sui cedri |
| Gola del Cedar Run | da (-32, -32) a (30, 92) | Percorso critico su tre quote: fondo con torrente e ritorno, cigli a +15 m con ponte di tronco, ponte di corda in alto |
| Lower Forest (leshy) | (-190, 250), anello r 120 | Labirinto, storm road |
| Squonk Glen | (-290, 210) | Radura delle lacrime |
| Old Cutters' Camp | (-60, 120) | Annotate, R2, scivolo dei tronchi |
| Watchman's Path / Watch Ridge | da (-20, 75) a (85, -95) | Salita, ponti di corda, arena del sasabonsam |
| Hunter's Hollow / Dark Approach | (30, -205) → (-20, -300) | R3 e avvicinamento di circa 220 m |
| Great Cedars | (-20, -300), raggio 150 | Plateau del guardiano, sette fuochi, sorgente maggiore |
| Cedar Run | fiume da (-30, -330) a (140, 500) | Spina della valle, ritorno PATTO |
| Rami facoltativi | ovest (-385, -125), est (330, 100), sud-est (290, 300) | Volpe a nove code (S-BO3), basajaun, curupira, mapinguari |

### 2.2 Landmark (senza minimappa)
- **I grandi cedri** si vedono dal cantiere sopra le cime (i tronchi come case, la chioma sopra la nebbia): la direzione è sempre "nord e in su".
- **Il fiume Cedar Run**: l'acqua scorre sempre verso il cantiere, quindi controcorrente si arriva ai cedri.
- **Il cedro caduto (C10e)** sul ritorno e **le tre sorgenti minori** (C10b, C10c, C10d) come pozze nere con bordo dorato, una a ogni terzo della salita.
- **I sette fuochi** dalla cima del Hunter's Hollow (C08b): punti caldi nel buio.

### 2.3 Soft gating con i poteri
Nessun potere è richiesto sul percorso critico. I poteri aprono solo ciò che è facoltativo:
- **Scivolo dei tronchi** (C06d → cantiere): discesa a senso unico, si apre dall'alto, riduce il ritorno al cantiere.
- **Tracciamento** (uomo selvatico): evidenzia le piste facoltative (basajaun, volpe, curupira).
- **Bellow** (hodag): scaccia gli stormi lungo la salita (sciami di calabroni sul sentiero della cresta).
- **Passage del leshy** (si guadagna qui, S-BO2): non serve in questa terra.
- Il **guado a pietre** sul Cedar Run (C10a) è la scorciatoia del ritorno, praticabile anche a piedi.

### 2.4 Punti di riposo (lettura = salvataggio)

| Id | Dove | Quando |
| --- | --- | --- |
| R1 | Refuge (C02a) | Apre e chiude la terra (A1, 5.10) |
| R4 | Fuoco del cantiere (C03c) | Dopo 5.1, e per la lettura di 5.7 |
| R2 | Campo dei boscaioli (C06b) | Dopo 5.4, prima della salita |
| R3 | Hunter's Hollow (C08a) | Dopo il picco di 5.5, prima del guardiano |

Viaggio rapido solo tra riposi già letti.

---

## 3. Punti di interesse, scene e quest

48 POI nel JSON (`phase L` nel capitolo, `F` riservati). Elenco ragionato (id e dialoghi sono quelli dello script):

### 3.1 Refuge e Timber Yard
- **C02a Refuge**: `a1_refuge`, `c5_rest`. **C02b** appunti sul muro, facoltativo.
- **Com'è fatto (concept `02-cedar-boscaioli.jpg`, ricomposto il 25/12/2026)**: si arriva da un dosso da cui si vede tutto il villaggio, poi la strada piega a sinistra del cavalletto e passa fra i due cedri. A sinistra la casa dei boscaioli e le cataste; a destra la terrazza a +5 m, tutta in roccia, con la casa della loggia, lo scivolo e la gru. Uno **sperone** della terrazza porta la **casa alta** (tetto a falde curve, due balconi, finestre accese) accanto al cedro di destra, con la rimessa ai suoi piedi e la scala fra le due. È il segno che si riconosce da lontano. I due cedri del villaggio sono più grandi degli altri (scala 1,35): attorno al tronco, a 16,5 m, hanno un anello di legno con una **casa tonda** girata verso il cortile, e una **scala a chiocciola** che ci sale girando sul davanti. Il ponte basso (10 m) unisce il cedro di sinistra allo sperone, quello alto (16 m) unisce i due anelli dietro la casa. Undici cedri lontani, lo stesso modello girato e scalato, chiudono il cielo dietro al villaggio. In fondo alla strada c'è una seconda casa e, nella foschia, una vedetta su un cedro lontano.
  - *A che serve ogni pezzo nuovo*: la casa alta è la sede dei boscaioli e domina il cortile; le case tonde stanno lontane dall'umido, quella a ovest è un dormitorio e quella a est la corderia che rifornisce ponti e carrucole; il cavalletto grande regge il tronco mentre in due tirano la sega, e la catasta grande aspetta lo scivolo; carretto col telo e barile d'asce portano gli attrezzi al taglio; corde e assi servono allo scivolo e alla rimessa; i barili tengono la resina; il parapetto protegge chi lavora sul ciglio; la vedetta ha lanterna e corno per avvisare quando cade un albero; le lanterne sono legate ai tronchi con cavicchi, mai inchiodate, perché i cedri sono sacri.
  - *Vincoli*: i cedri giganti hanno radici di 12 m. Vicino a un ciglio si girano o si arretrano (`CEDAR_TURN` in `gen_gorge.py`) finché nessuna radice resta sospesa. Il tronco ferma Wren con un raggio che segue la scala del cedro.
- **C03a Timber Yard**: hub con Lord Fell (`c5_lord_fell`); **C03b** tavolo del signore, dove si legge ad alta voce (`c5_yard_reading`, PATTO 5.7); **C03d** file di cedri abbattuti (scala di ciò che è in gioco); **C03e** conti dei morti; **C03c** fuoco R4.

### 3.2 Lower Forest: il labirinto del leshy (5.2)
Anello di 735 m con **sei indizi** (C04d-C04i) a distanza regolare (circa 120 m, cioè uno ogni 25-30 s di giro) e un nuovo indizio ogni 90 s di permanenza (proposta 2 del pacing): un segno d'ascia, un cappotto rovesciato, muschio al contrario, un ceppo senza ombra, voci dei boscaioli, sale. Si esce dopo l'offerta al ceppo di pane e sale (C04c) o rovesciando il cappotto (S-BO2). **C04b** moglie del boscaiolo (`c5_leshy_wife`); **C04a** tratto della tempesta A2 (`a2_storm`). Il labirinto non ha nemici e non è un muro: l'uscita C04j si apre in modo leggibile.

### 3.3 Squonk Glen (5.3) e campo dei boscaioli (5.4)
**C05a** `c5_squonk` (al crepuscolo lo squonk vero, in cinque punti intorno al centro), **C05b** il sacco (S-BO1). **C06a** `c5_old_cutters` (Annotate), **C06b** R2, **C06c** sorgente del campo, **C06d** scivolo.

### 3.4 Watchman's Path e Watch Ridge (5.5)
Salita con due ponti di corda (C07a, C07d) e una superficie segnata da arrampicare (C07b): è il solo punto dove il mondo marca l'arrampicata. **C07c** giovane boscaiolo (`c5_sasabonsam_warning`), **C07e** arena (`c5_sasabonsam_after`), **C07f** ramo basso.

La gola (concept `01-cedar-ponti.jpg`) sta fra il campo e la cresta. Dal ciglio ovest si vede subito tutto: ponte di tronco, scala di radici, scivolo e torrente. Chi scende trova il sentiero di ritorno (via PATTO), chi sale a chiocciola sui cedri trova il ponte di corda.

### 3.5 Hunter's Hollow, avvicinamento e Great Cedars (5.6-5.9)
**C08a** R3. **C08b** vista dei sette fuochi, **C08c** linea d'ascia (la prova si fa qui). **C09a** Ḫumbaba (`c5_humbaba`), **C09b** sorgente maggiore sotto le radici (5.6, 5.8), **C09c** pietra dei sette splendori. **C10f Undici cumuli** (risposta alla domanda di 5.1: tutti i morti sono ai grandi cedri, non al margine) e **C10e** cedro caduto, sul ritorno.

### 3.6 Facoltativi
**C11a** altare della volpe (S-BO3), **C11b** rifugio del basajaun (avvisa della tempesta), **C11c** tana del curupira; **F01** palude del mapinguari (dal 23/12 è lì, in agguato verso la pista); **F02-F03** riservati (corte della volpe, passo verso le altre terre).

**C11d** radura dei ceppi (concept 213, Valerio 23/12/2026): a 27 m dalla strada fra Refuge e Timber Yard, per un sentiero breve. Nove ceppi di cedro con tre tacche d'ascia parallele, un pane sul ceppo grande, tre porte del piccolo popolo del muschio fra le radici di tre cedri e tre stenditoi di erbe. Facoltativa; i pezzi sono in `tools/blender/village_kit/little_folk.py`, la disposizione in `gen_layout.py` (`moss_clearing`).

**Tre luoghi dalle tavole 115, 116 e 117 (27/12/2026).** Oggetti, luci e sentieri in `design/levels/cedar-deep/gen_places.py` (scrive `outposts/luoghi.json`), modelli in `tools/blender/village_kit/late_cedar_gate.py`, `late_cedar_tower.py`, `late_cedar_hollow.py`.
- **C13a Bridge Watch**, la portineria (tavola 117). Sta sulla spalla est della gola, contro il cedro, fronte alla testa del ponte di tronco. Il guardiano conta chi sale e chi torna: registro sul banco, un piolo per ogni nome, campana. Gli stendardi rossi attraversano il sentiero della guardia e stanno su quando la cresta è chiusa per il sasabonsam. Si entra dai gradini, stanza libera al centro.
- **C13b House of the Lantern**, la casa del lume (tavola 116). Torre a tetti sovrapposti su un ceppo di cedro largo 12 m, allo stesso piano del villaggio sulle funi. Ci si arriva con un ponte di 18 m dall'anello est, la cui apertura prima dava nel vuoto. Il lume in cima guida chi si perde nel bosco del leshy; dentro resta accesa una lanterna per ogni boscaiolo ancora fuori. Il ceppo è già tagliato da secoli: nessun cedro vivo porta il peso.
- **C13c Weeping Hollow**, la conca della sorgente (tavola 115). La sorgente C06c corre fino al ciglio, cade per 9 m nella pozza, esce da sud e sparisce fra le radici di un cedro. Tettoia per chi viene a prendere acqua, muretto che la ripara dal vento, grotta di radici con una lanterna tenuta accesa da chi viene a prendere acqua (il ceppo delle offerte sta solo nel cerchio del leshy). È un luogo di riposo. Sentiero dal ritorno del patto allo scivolo dei tronchi, con una lastra sullo scolo. Terreno, acqua e roccia in `gen_hollow.py`.

### 3.7 Missioni nel livello

| Missione | Dove | Note di livello |
| --- | --- | --- |
| M-05 Il guardiano dei cedri | tutto l'asse | Prerequisito M-04: vedi conflitti |
| S-BO1 Lacrime nel sacco | C05a, C05b | Riposo emotivo, nessun combattimento |
| S-BO2 L'offerta al leshy | C04b, C04c | Passage del leshy (da non usare qui) |
| S-BO3 La perla della volpe | C11a | Sulla pista della volpe, a ovest |

---

## 4. Arene (vedi `cedar_deep_arenas.png`)

### 4.1 Il labirinto del leshy (C04c)
Anello di 120 m di raggio, 735 m di circonferenza. Bosco fitto con una sola regola: **ogni 90 secondi compare un indizio nuovo**. L'uscita è visibile solo da vicino. Il giocatore non combatte, ma il labirinto deve essere leggibile come spazio: cinque o sei sentieri che tornano indietro, nessun vicolo cieco senza un segno.

### 4.2 Watch Ridge: il sasabonsam (C07e)
| Voce | Valore |
| --- | --- |
| Centro | (85, -95), ellisse 110 × 90 m |
| Cedri giganti | 5 (T1-T5), tronco 3,5 m di raggio, piattaforme a 12 m, collegate da 4 ponti di corda |
| Coperture a terra | 3 tronchi caduti (7-9 m) |
| Ganci | 3 punti dove il sasabonsam pende a fine scontro (C07f); non ancora usati: oggi si arrende a terra |
| Ramo | a 9,55 m sul terzo cedro: ci sta seduto, e si può spezzare ([incontro-sasabonsam.md](../../mechanics/incontro-sasabonsam.md)) |
| Ingressi | S (sentiero), E (ponte di corda 2, uscita alta), N (verso il Hollow) |

Il sasabonsam sta in alto: l'arena obbliga a guardare in su e a usare le piattaforme per raggiungere i punti deboli. **Una sola forma** (D-046): niente barre nere sul corpo; la redazione cade nel racconto (vedi conflitti).

### 4.3 Great Cedars: Ḫumbaba (C09a)
| Voce | Valore |
| --- | --- |
| Centro | (-20, -300), raggio 150 m, piano a 84 m |
| Grande cedro | (-30, -322), tronco 7 m, con la sorgente maggiore alle radici |
| Linea d'ascia | (-12, -278), 30 m: dove si fa la prova (via PATTO) |
| Sette fuochi | F1-F7 su un cerchio di 70 m, ciascuno con una mini-arena di 16 m |
| Avvicinamento | 220 m dal Hunter's Hollow, sonoro che cala negli ultimi 80 m (I-10) |

**Via PATTO:** la prova è una conversazione alla linea d'ascia: nessun combattimento. **Via FORZA:** si gira sui sette fuochi in ordine; ogni fuoco insegna o verifica una sola abilità, l'ultimo le combina (I-55), con 20 s di micro-riposo tra uno e l'altro (proposta 3 del pacing). Nessun fuoco oltre 3 minuti. Il guardiano si sposta nel cerchio senza lasciare l'arena. I punti di cura sono i fuochi spenti.

### 4.4 Altre creature
Non nell'asse: curupira (ambiguo), basajaun (benevolo), volpe a nove code (ambigua), mapinguari (ostile, vivo nella sua palude, F01). Per gli altri solo tane e piste.

### 4.5 Le sorgenti (D-042)
Una maggiore (C09b) e tre minori (C10b-C10d). Stato `alive`/`quiet` come a Stillmere. Non ricaricano mai l'inchiostro: sono luoghi, non fonti (regola di mondo; l'inchiostro vivo si guadagna annullando una redazione, e questo dipende dal nuovo ruolo della Cancelleria). Le sorgenti minori sono landmark e, come proposta, punti di lettura facoltativi ma non di salvataggio (da decidere con le Meccaniche).

---

## 5. Specifiche tecniche

### 5.1 Scala e metriche
Le stesse di Stillmere (`design/levels/stillmere/stillmere-level-design.md` 5.1, **da misurare con il controller vero**): scavalco 1,2 m, pendenza camminabile fino a 40°, camera a 4 m, niente minimappa. **Verifica sul layout:** pendenza massima sul percorso critico 31° (campo dei boscaioli), nessun tratto sopra il limite. Distanza massima da un POI al percorso critico: **101 m** (circa 22 s), dentro la regola di un POI ogni 30 s.

### 5.2 Terreno (Terrain3D 1.1.0)
Heightmap R16 1024 × 1024, intervallo -4..180 m, 4 × 4 regioni da 256 m, importazione a (-512, 0, -512). `gen_layout.py` produce il file; per ora non è in `src/`: il blockout lo copia in `src/levels/cedar_deep/data/` come per Stillmere. Il terreno ha: valle che sale da 8 a circa 80 m, plateau dei cedri piatto a 84 m, cresta della Watch Ridge a circa +16 m, fiume incassato di 3,4 m, terrazzi per rifugio, campo, Hollow e radura, sentieri levigati.

**Suolo del bosco (`gen_floor.py`, 23 dicembre).** Dossi e buche entrano nella heightmap, quindi in `height_at` e nella collisione: cumuli di 6,5-12 m alti fino a 2,4 m, zolle di 2,6-5,8 m, sponde di 0,85 m ai lati dei sentieri, che ondeggiano (`winding`, `ring`). Restano com'erano: il battuto dei sentieri, il raggio dei luoghi, gola e villaggio, i punti del leshy (`STILL`) e il passo dei boscaioli (`WOODCUTTERS`). Le arene hanno un terzo del rilievo o meno. Prove: `tests/unit/levels/test_cedar_deep_floor.gd`.

**Piazzale e rupe del villaggio (26 dicembre).** Strada, solchi, pozze e trucioli li dipinge il terreno (`TerrainQuality.dress_yard`), solo entro 40 m dal piazzale, dalla mappa `yard_paint` che `gen_village.py` mette nel layout: niente piani d'acqua appoggiati. La rupe usa la roccia della gola con parametri suoi (`YARD_LOOK` in `gorge_walls.gd`) e si rifà da sola con `python3 gen_gorge_rock.py yard`. Lo sfondo sta nelle liste `BOSCO_*` di `gen_village.py`: giganti senza ombra propria nei varchi fra i due cedri, aceri bassi e felci arboree dietro le case, blu-viola come nella tavola (la foschia resta grigio-azzurra, il viola viene dalle piante). `BOSCO_GIRO` chiude il resto del giro, da est a ovest passando per sud, a 45-80 m dal cortile. Le lanterne delle case tonde e della casa alta sono in `LAMPS`.

### 5.3 Acqua
Il fiume Cedar Run non è un lago: ruscello (4-9 m di larghezza) con ribbon e rallentamento nei tratti sotto 0,9 m. Nessun piano d'acqua globale (`water_level_y` è null nel JSON).

### 5.4 Vegetazione e prestazioni (GTX 1660)
- Foresta: MultiMesh con alpha scissor, tre densità (cantiere diradato, bosco basso fitto, bosco sacro a pochi alberi enormi). Nel bosco sacro pochi alberi molto alti rendono meno costoso il fogliame.
- Luce: un solo sole direzionale con tre cascate, nebbia di altezza, niente SDFGI né SSR (come in Stillmere). Il buio del bosco sacro viene dal grading e dalla nebbia, non da luci aggiuntive.
- Budget: 16,7 ms a 2560 × 1440 (D-086), 1,5 M di triangoli visibili, 1000 draw call, 4,5 GB di VRAM (proposta).

**Pareti scolpite.** Nella gola e sulla terrazza la roccia non è fatta di pezzi appoggiati: `gen_gorge_rock.py` legge la heightmap e scolpisce una parete unica, con lastre verticali che sporgono fino a 2 m, fessure, mensole e orlo di muschio. Lo stesso script fa i massi del torrente. Sentieri, scala e scivolo restano liberi perché lo script ne conosce il tracciato. Il materiale è `gorge_rock.gdshader`, con le texture `gorge_rock` e `cedar_moss`. Ordine di lancio: `gen_layout.py --install`, poi `gen_gorge_rock.py`.

### 5.5 Moduli (priorità P0 per il blockout)
P0: cedro gigante (tronco cilindrico 3,5 e 7 m di raggio), tronco caduto, ceppo, ponte di corda, piattaforma a 12 m, scivolo dei tronchi, capanna. P1: casa del cantiere, segheria, fuochi. P2: rifiniture.

**Percorso dell'acqua (regola: ogni pezzo d'acqua deve avere un'origine, una funzione e uno scolo).** `gen_water.py` lo costruisce così: la sorgente maggiore sta sotto il Grande Cedro (z -322); il Cedar Run scende sempre, e nel tratto ripido a z -105 salta fra i massi, ai piedi dei cedri; poi attraversa la gola; a z 164, a monte della segheria, la chiusa di tronchi alza il pelo di 0,8 m e fa un bacino; dal bacino una paratoia a pioli regola quanta acqua entra nel canale di legno (cinque moduli `forest_mill_leat`, pendenza 1 cm al metro), che scavalca il sentiero del basajaun e arriva in testa a `forest_log_flume`, sopra la ruota; quello che la chiusa non trattiene cade dallo stramazzo e resta nel letto. A valle, la polla (z 362) è una risorgiva che esce fra le radici di un cedro gigante vivo, come nella tavola 103: il fusto è quello del bosco, il pezzo porta solo radici, pietre e acqua. Il suo rivolo parte dal pelo della polla, scavalca la soglia e scende dal terrazzo fino al torrente. Il rivolo è in `rills` nel JSON e usa `Brook`. I gradoni prefabbricati (`forest_stream_steps`) sono fuori: per fargli posto sparivano il cedro gigante e il tronco caduto, e le loro pietre squadrate stonavano accanto ai massi del torrente. La cascata della spaccatura (`forest_fall_cleft`) è fuori: davanti alla parete della gola sembrava un oggetto posato.

**Letto del torrente a pozze e salti (tavole 100 e 103).** `gen_stream.py` scava il letto: pozze quasi piane chiuse da soglie di pietra, sponde di massi e un salto vero all'uscita della gola (z 104 → 114), dove il terreno scende da solo di circa 5 metri in 15: lì sta la cascata, con la sua pozza. Il letto si scava soltanto, non si alza mai; il piano dei sentieri vicini e le zone costruite (ponti, chiusa, segheria, polla) restano com'erano. Le pietre stanno in `cedar_deep_stream_boulders.json`; `tools/blender/bake_flow_map.py` legge lo stesso file, così corrente e schiuma girano attorno alle pietre che si vedono. Sul fondo c'è il fango bagnato della tavola dei terreni, visibile attraverso l'acqua bassa.

**Segheria sul Cedar Run (tavola 36).** `gen_sawmill.py` mette sulla sponda ovest, attorno a (52, 196), la segheria con la ruota che gira nel fiume, il canale, lo scivolo dei tronchi e la passerella, quattro capanne diverse lungo il sentiero del ritorno, cataste, cavalletti e attrezzi. Spiana un piano sotto ogni costruzione e tiene gli alberi lontani con dischi di terra battuta. L'acqua scorre nel canale e cade sulla ruota (`sawmill_water.gd`), sotto la ruota il torrente fa un gradino bianco fra massi muschiosi, e due boscaioli lavorano alla sega e alle assi (`cedar_deep_people.json`).

---

**Interni.** Tredici stanze sulla tavola approvata `cedar-deep-interni-concept.jpg`; quelle del villaggio dei boscaioli sono del 25 e 26/12/2026. Le porte stanno in `cedar_deep_rooms.json`. Confronto con la tavola: `production/qa/evidence/environments/cedar-deep-interni-2026-12-23.jpg`.

| Casa | Stanza | Cosa racconta |
| --- | --- | --- |
| Casa lunga | `cd_long_house` | La squadra mangia e dorme insieme: tavolo apparecchiato sul tappeto intrecciato, camino di pietra, seghe e asce in fila, letti a soppalco. |
| Capanna fra le radici | `cd_root_hut` | Chi raccoglie erbe, sotto il ceppo: radici che scendono dal soffitto, erbe e vasetti, il letto chiuso nell'armadio. |
| Capanna a spioventi | `cd_a_frame` | Un taglialegna solo: stufa di ferro, pelle a terra, ceppo per tavolo, racchette da neve al muro. |
| Capanna sui pali | `cd_stilt_hut` | Chi lavora le pelli: quelle tese ad asciugare, corna, coperta di pezze e il banco per la concia. |
| Segheria | `cd_saw_hall` | La sala delle ruote dietro la porta rossa sul fondo: ingranaggi mossi dal fiume, il tronco sul carrello, assi, segatura. |
| Casa alta, piano terra | `cd_great_hall` | La sala dei boscaioli: undici asce e undici tazze capovolte sul panno rosso, il dodicesimo piolo con il solo nastro, il registro delle squadre aperto sul tavolo di cedro, il focolare con le panche dentro. La scala interna sale al piano di sopra. |
| Casa alta, piano di sopra | `cd_great_loft` | La stanza del registro: il plastico della gola con undici spilli ai cedri giganti, le undici paghe mai ritirate sullo scrittoio, le tacche dei turni, il letto nell'arco. Porta sul ballatoio. |
| Casa tonda a ovest | `cd_ring_west` | Il dormitorio di una squadra: letti curvi lungo il muro, bauletti con il segno di ciascuno, stufa con i panni ad asciugare, partita a carte lasciata a metà. |
| Casa tonda a est | `cd_ring_east` | La corderia: qui si fanno le funi dei ponti e delle carrucole del Watch Ridge. Fuso, rocchetti, matasse, un pezzo di ponte sul cavalletto e undici piantine di cedro sul davanzale. |
| Casa dei boscaioli (accanto al cedro di sinistra) | `cd_infirmary` | L'infermeria: brandina con la gamba in trazione, balsami di resina, stampelle su misura, la pertica dei primi passi. Sul davanzale un animale intagliato per ogni guarito; sulla brandina vuota l'ultimo è rimasto a metà. |
| Casa contro la roccia | `cd_cold_larder` | La dispensa fredda: la vena d'acqua riempie la vasca di latte, burro e trote ed esce dal canaletto sotto la grata. Formaggi, funghi sui tronchi, miele. La fila alta delle porzioni non l'ha ritirata nessuno. |
| Casa della loggia | `cd_carvers` | La bottega degli intagliatori: il corno di un colmo a metà lavoro, il tornio a pertica, le figure da portare in offerta al bosco. L'orso storto dell'apprendista sta accanto a quello del maestro. Porta di destra; quella di sinistra è sbarrata da dentro. |
| Seconda casa dei boscaioli, ai margini | `cd_hearth_school` | La casa dei bambini, che ci stanno e imparano mentre gli altri sono al taglio: teatrino d'ombre, orme in argilla da riconoscere, villaggio in miniatura, tana nel tronco cavo. Un posto da adulto è apparecchiato per chi deve tornare. |

## 6. Piano di blockout (sessione prototipo)
Stessa pipeline di Stillmere (`src/levels/stillmere/`: `StillmereLayout`, `StillmereWorld`, `StillmereArenaState`). Passi proposti:

| Passo | Cosa fare | Controllo |
| --- | --- | --- |
| 0 | `git lfs pull`, import. Lanciare `gen_layout.py`, copiare JSON e R16 in `src/levels/cedar_deep/data/` | Terrain3D carica |
| 1 | Generalizzare `StillmereWorld` in un costruttore di terre guidato dal JSON (acqua opzionale, arene dal JSON) o duplicarlo per Cedar Deep | Stesso verificatore headless |
| 2 | Terreno, fiume, POI e percorsi | Il giocatore si ferma sul terreno, 48 POI |
| 3 | Anello del leshy con sei indizi a tempo, uscita condizionata | Si esce solo dopo l'offerta o il cappotto |
| 4 | Watch Ridge: cinque cedri, ponti di corda, piattaforme, ganci | Si sale e si scende senza soft-lock |
| 5 | Great Cedars: sette fuochi, linea d'ascia, sorgente maggiore, stati `alive` e `quiet` | I sette fuochi si girano in ordine |
| 6 | Preset di luce per i momenti 1-11 | Screenshot per preset |
| 7 | Verifica: pendenza, raggiungibilità, uscite delle arene, tempi del percorso | Lista in `production/qa/` |

---

## 7. Conflitti, dubbi e decisioni

### Conflitti con la trama (segnalati, non cambiati)
| # | Conflitto | Dove | Come lo gestisco |
| --- | --- | --- | --- |
| 1 | **Ruolo della Cancelleria.** Lo script usa redazioni (barre nere sulla vedetta, "Someone at the Chancery gave him this", inchiostro guadagnato annullando una redazione). Valerio ha rifiutato il ruolo scritto nella bibbia (P-07, D-046) | 5.5, 5.6, 5.1 | Il layout non dipende dalle redazioni: l'arena e le sorgenti restano uguali. Marcati **[da allineare]** il guadagno di inchiostro (la regola "annullando" potrebbe cambiare), le barre nere sul sasabonsam, l'avviso della Cancelleria al cantiere |
| 2 | **D-046:** una sola forma, niente stati visivi | 5.5 | Il sasabonsam non ha una versione redatta e una intera: è una forma sola. La scena 5.5 va riscritta se le redazioni cambiano |
| 3 | M-05 richiede M-04 in registro, ma la vertical slice salta alcune tappe | `quest-registry.md` | Come in Stillmere: la verifica spetta alla sessione trama |
| 4 | "Il guardiano della foresta sacra" e il giocatore che si libera di lui hanno due vie: **PATTO** ha 18 minuti di scena senza combattimento, **FORZA** 20 minuti di combattimento | pacing | Le due vie hanno lo stesso numero di scelte, non la stessa durata (proposta 6) |
| 5 | La tempesta A2 cade in Cedar Deep o nella prima terra giocata? | script A2 | La metto sul tratto 2; se è in un'altra terra, il tratto resta una strada senza evento |

### Dubbi
- Le sorgenti minori sono anche punti di lettura (salvano)? Proposta: no, solo landmark.
- Una terra dell'atto II dura 110-125 minuti: sono una stima della sessione Ispirazioni, da misurare.
- I valori di velocità e di salto vanno misurati con il controller vero (passo 1 del blockout di Stillmere).

### Controllo di coerenza (`quest-narrative-coherence`)
Luoghi nuovi non in `docs/world-lore.md`: Timber Yard, Lower Forest, Squonk Glen, Old Cutters' Camp, Watch Ridge, Hunter's Hollow, Great Cedars, Cedar Run. NPC liberi: Lord Fell, la moglie del boscaiolo, il giovane boscaiolo, i vecchi boscaioli, un cacciatore; nessun doppio impegno. Non ho toccato `world-lore.md`.

## 8. Stato (aggiornato il 22 dicembre)

Il blockout giocabile esiste: `src/levels/cedar_deep/cedar_deep_world.tscn` (classe `CedarDeepWorld`, che estende `StillmereWorld`).
Dati in `src/levels/cedar_deep/data/` (JSON, R16, luci provvisorie). Controllo: `godot --headless --fixed-fps 60 --path . res://tools/godot/verify_cedar_deep.tscn` (quote, pendenze, scene, riposi e camminata vera nella gola e nel villaggio, nei due sensi).
Screenshot (renderer Compatibility) in `production/qa/evidence/cedar-deep/`.

| Pezzo | Stato |
|---|---|
| Terreno 1024 m, 48 POI, 17 sentieri, trigger di scena, punti di riposo | fatto |
| Anello del leshy (6 indizi, ceppo dell'offerta, uscita) | fatto, primitive |
| Watch Ridge: 5 cedri, piattaforme a 12 m, 4 ponti di corda, ganci, coperture | fatto, primitive |
| Great Cedars: grande cedro, 7 fuochi con luce, linea d'ascia | fatto, primitive |
| Segnaposto sasabonsam e Humbaba | fatto (dimensioni provvisorie) |
| Luci | 6 preset provvisori, in attesa dell'art director |
| Il riposo (tasto `interact` su un POI di riposo) avanza al preset seguente | fatto, vale anche per Stillmere |
| Gola e villaggio dei boscaioli dai concept 01 e 02 (22 dicembre) | fatto: moduli, pareti scolpite, verde, luci; confronto in `production/qa/evidence/environments/` |
| Fumo dai comignoli, lampade che seguono l'orologio, pozze nei solchi (`village_lights.gd`, `chimney_smoke.gd`, `puddle.gdshader`; dati nelle chiavi `lamps`, `smokes`, `puddles` del layout) | fatto |
| Profilo GTX 1660 | da rifare con le ombre leggere della PR 435: prima misura 20,7-22,6 ms (limite 16,7); viste più piene: villaggio 5.491 chiamate di disegno e 7,8 M di primitive, gola 5.781 e 10,7 M, oltre il budget del §5.4 |

### 8.1 Grandi Cedri e Watch Ridge: da dove riprendere (23 dicembre)

Confronto con `cedar-deep-great-cedars-concept.jpg` e `cedar-deep-watch-ridge-concept.jpg`: sono i luoghi più lontani dal concept rimasti nel livello. Ai Grandi Cedri il cedro sta in una piana aperta sotto molto cielo; il concept è un bosco fitto e scuro, con radici enormi e fuochi vicini.

**Fatto:** sette pezzi in `tools/blender/village_kit/cedar_rites.py`, già esportati in `assets/art/3d/environments/cedar_deep/` ma non ancora posati né provati in Godot.

**Da fare**
1. Posare `forest_great_roots` al grande cedro (-30, -322): il varco verso -Y del pezzo, 12 gradi a destra, è per la pozza nera (C09b). Se le punte si staccano dal tronco, scala 0,95.
2. Bosco fitto attorno: il vuoto di C09a in `cedar_deep_dressing.json` è di 58 m; i sette fuochi stanno a circa 70 m dal centro dell'arena e devono restare liberi (raggio 16).
3. `forest_cairn_axe` per gli undici cumuli (C10f), `forest_fallen_giant` per il cedro caduto (C10e).
4. Cresta: `forest_hook_chain` ai tre `hook_anchors`, `forest_rope_ladder` e `forest_claw_bark` sui cinque cedri (raggio 3,5 m), `forest_fungus_log` a terra. La posa dello scatto `cresta` va cambiata: oggi l'immagine esce nera.
5. Luce `cedar_fires` più scura e azzurra, da concordare con la sessione delle luci.
