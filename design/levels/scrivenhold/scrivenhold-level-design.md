# Scrivenhold, la capitale: design del livello

> **Scelta di Valerio, 23/12/2026.** Lamassu e nunda sono fuori dal gioco: il nome e la funzione della porta (K03) e lo scontro finale sono da ridefinire. I basamenti restano vuoti. Dettagli nelle schede del bestiario.

*Capitoli 12 e 13. Pilota di 512 × 512 m, 23 dicembre 2026, sessione Ambienti. Fonti: `docs/world-lore.md` (Scrivenhold, due lamassu alle porte, nue sul tetto della Cancelleria, cunicoli), `docs/quest-registry.md` (M-12, M-13, S-CA1), concept `assets/art/concept/environments/07-scrivenhold-viale.jpg` e `08-scrivenhold-mercato.jpg`.*

**Skill usate:** `level-design`, `blender-environment-kits`, `godot-genre-open-world`, `godot-scene-management`, `quest-narrative-coherence`.

**File:** `gen_layout.py` (fonte unica) e `gen_city.py` (pianta della città), `scrivenhold_layout.json`, `scrivenhold_map.png`. Si rigenera con `python3 gen_layout.py --install`. La scena è `src/levels/scrivenhold/scrivenhold_world.tscn`.

---

## 1. Idea

Una città costruita come una pagina: righe di finestre tutte uguali, simmetrie, un viale che sale dritto alla Cancelleria. Chi entra legge subito dove sta il potere, e per arrivarci deve salire.

- **Si sale sempre.** Cinque terrazze da 0 a 12,8 m. La torretta della Cancelleria si vede dalla strada fuori le mura e resta in cima a ogni rampa.
- **La pietra riflette la luce.** È notte e pioviggina sotto un cielo coperto: cubetti, lastre e gradini del viale sono bagnati e ogni lampione ci lascia una lunga striscia calda, spezzata dalle file di cubetti.
- **Il mercato è il rovescio del viale.** Caldo, storto, pieno di merce, su due piani a 1,6 m di dislivello; la piazza bassa è stretta (14,5 × 15,5 m) e i banchi stanno addosso alla fontana; il giardino dell'orologio lo ricongiunge al quartiere alto.

## 2. Percorso

| Tratto | Dove |
| --- | --- |
| 1 | Dal campo alla porta dei guardiani |
| 2 | Il viale fino alla Cancelleria, quattro salite di gradini |

Un anello evita il vicolo cieco: androne a est, piazza bassa del mercato, corte alta, giardino dell'orologio, secondo androne nel quartiere alto. Lungo il viale, il canale scende con quattro chiuse e si cammina anche sulla sua riva. Un vicolo dietro le case porta alla grata della conceria.

## 3. Luoghi

| POI | Luogo | Funzione |
| --- | --- | --- |
| K01, K02 | Road Outside the Walls, The Camp | Arrivo dal Floe; campo e riposo, scena `c12_camp` |
| K03 | Gate of the Lamassu | Scena `c12_gates`. I basamenti sono vuoti: i due lamassu spettano alla sessione delle creature |
| K04 | The Lock | Scena `c12_canal` |
| K05 | Tannery Grating | Sbocco dei cunicoli, S-CA1 |
| K06, K07 | Two-Level Market, Clock Garden | Riposo e vista |
| K08 | The Physician's Door | Scena `c12_nue_warning` |
| K09 | Chancellery Square | Riservato: arena del nue, 46 × 28 m, da progettare con la sessione dei combattimenti |
| K10 | Chancellery Door | Ingresso alla sala del capitolo 13, riservato |

## 4. Come è costruito

- **Quote.** `TERRACES` in `gen_city.py` decide i piani; muri, scale e canale ne discendono. `LevelDecks` stende i piani calpestabili dove modulo e terreno non combaciano.
- **Case.** Palazzi da 8 m schiena contro schiena, con testate di pietra dove una fila finisce in vista. Due hanno l'androne passante.
- **Facciate e retri.** Ogni tipo di palazzo ha le sue cornici: il piano nobile è il più alto e ornato, l'ultimo il più semplice. Il retro serve a chi ci vive: `a` ballatoio e scala di servizio, `b` e `bay` canna fumaria della cucina, `c` botole con la carrucola per le balle di carta, `tall` due canne fumarie; i comignoli stanno sopra le canne. Dei tipi `a`, `b`, `c` ci sono due versioni, alternate lungo ogni fila da `vary` in `gen_city.py`.
- **Bagnato.** Parametro `wet` di `kit_surface.gdshader`, solo sui pezzi elencati in `WET_PIECES`.
- **Peso.** Scatole di occlusione dentro le case (`occluders` nel layout): dalla strada, quello che sta dietro una fila di palazzi non viene disegnato. È attivo solo in questo livello.
- **Strada sotto la pioggia.** `WetStreet` (`src/levels/dressing/wet_street.gd`) disegna le strisce dei lampioni (`streaks`) e le gocce da gallerie e gronde (`drips`), in due sole chiamate di disegno; la pioggia è `RainWeather`, accesa dal preset `hold_night`.
- **Lampioni.** `lamp_fade` a 130 m: la fila di luci del viale si legge fino in cima.

## Il cortile del Grande Archivio (tavole 195, 200, 202, 205; 23 dicembre 2026)

Approvate da Valerio il 23/12/2026. La piazza della Cancelleria (K09) è il cortile della tavola 205: lastricato a grandi lastre bagnate con le righe color ceralacca, medaglione col libro aperto sul portale, stendardi, lanterne a muro, cippi col sigillo e, contro i muri, il cantiere (impalcature, scale, castello di travi, gru a calcatrice, casse e risme). Il lampione di tutta la città è ora quello della tavola 200. Pezzi in `tools/blender/village_kit/chancery.py`, posa in `archive_yard` (`gen_city.py`).

**Arena.** Il centro resta libero tra le due file di lampioni (circa 36 × 28 m; prima si contavano 46 × 28 m da muro a muro). La sessione dei combattimenti lo tenga presente.

**Facciate e torre (tavola 205).** Il cortile ha facciate proprie in calcare chiaro (`hold_archive_front_a/b/c`) e al centro il palazzo della Cancelleria (`hold_chancellery`, tavola 07): fronte di 46 m con portico a colonne e timpano, ali a mansarda con abbaini, padiglioni d'angolo, torre a gradoni con guglia alta 52,5 m e quadrante `hold_chancellery_clock` su tre lati. Porta e soglia sono dove erano. Modello in `tools/blender/village_kit/late_scriven_palazzo.py`; le finestre accese sono le stesse a ogni distanza. Pezzi in `tools/blender/village_kit/archive.py`. Il calcare è la superficie condivisa `stone_city` schiarita, in `assets/art/3d/environments/scrivenhold/limestone/`. Gli altri palazzi della città non cambiano.

## Il canale (tavola 204)

Sponde e ponticelli sono di calcare (`hold_canal_400`, `hold_canal_400_bridge` in `tools/blender/village_kit/canal204.py`): parapetto a pilastrini e pannelli di ferro, ponte ad arco con balaustra, lanterne e stendardi. Cinque chiatte (`hold_barge`, senza collisione), lampioni e paletti sulla riva ovest, lastre grandi sulla stessa riva. Pianta, quote e collisioni non cambiano: il canale resta largo 3,6 m, più stretto di quello della tavola.

Una fila di lastre di calcare larga 95 cm corre lungo le due sponde e copre lo scalino del terreno; i ponti si attraversano su lastre larghe e sfalsate. A sud, dove il canale entra in città (x -7,4, z 88), sta la casa del guardiano della chiusa (`hold_sluice_house`): l'acqua passa sotto il suo arco, la porta di servizio dà sul retro, la terrazza con balaustra guarda il viale.

Per poter risalire dall'acqua c'è un gradino sommerso lungo le sponde, aggiunto in `scrivenhold_world.gd`.

## 5. Verifiche

- `tools/godot/verify_scrivenhold.tscn`: una capsula delle dimensioni di Wren percorre i dieci sentieri nei due sensi, scale, ponticelli e androni compresi.
- `tests/unit/levels/test_scrivenhold_layout.gd`: catalogo, quote del viale, occlusione, lampioni.
- `tools/godot/scrivenhold_shots.tscn`: inquadrature per il confronto con i concept.

## 6. Da fare

- Misura sul PC di Valerio contro i 16,7 ms.
- Lamassu, nue e arena; interni delle altre case; abitanti.

## La strada sotto l'acquedotto (tavola 207)

- `hold_aqueduct`: 30 m in calcare a tre archi, cornice, parapetto di ferro, stendardi, lanterne e pinnacoli. Dal 26/12/2026 sta a est del viale, sopra il vicolo delle botteghe (x 35,1, z 40): porta l'acqua dalle case del viale al giardino e al mercato. Sul viale stava in asse e copriva la Cancelleria. Modello in `tools/blender/village_kit/aqueduct207.py`.
- `hold_tavern_a/b`: mescite con tenda rossa, tavolino, sgabelli, botti e lanterna, lungo il lato est a z 68, 60, 45, 37 e 13. Non vanno davanti agli androni (z 76 e 28), dove fermano le camminate.
- Portale della torre dell'Archivio: androne profondo, due ante di quercia semiaperte e scaffali di faldoni in controluce.
- Prova: `production/qa/evidence/scrivenhold_acquedotto/`. `verify_scrivenhold` passa.

## Giardini pensili (tavola 206)

- Nel giardino dell'orologio: quattro `hold_pergola`, aiuole `hold_bed_a/b`, graticci d'edera `hold_trellis` contro le case a nord e a est.
- `hold_roof_chimney` sui tetti del viale e del giardino. Modelli in `tools/blender/village_kit/gardens206.py`.
- Le aiuole stanno fuori dai percorsi: dopo ogni spostamento rilanciare `verify_scrivenhold`.
- Prove in `production/qa/evidence/scrivenhold_giardini/`.

## Arredi di strada (tavole 201 e 203)

- `hold_sign_*` (libro, chiave, stivale, boccale, incudine) e `hold_awning_blue` sulle facciate est del viale; `hold_laundry` nel vicolo a x 22; `hold_bell_post` e `hold_chain_stones` sul marciapiede ovest. Modelli in `tools/blender/village_kit/street201.py`.
- Il filo delle facciate est è a `XE - 0,75` (profondità dei palazzi 6,7 m): insegne, tende e mescite vanno lì, a `XE` finiscono dentro il muro.
- Prove in `production/qa/evidence/scrivenhold_strada/`.

## Oggetti di rito e fuochi (tavole 202 e 200)

- `hold_shrine`, `hold_chest_stack`, `hold_ash_basin`, `hold_papers`, `hold_scales`, `hold_brazier` sul lato ovest del viale. Modelli in `tools/blender/village_kit/rites202.py`.
- Il marciapiede ovest è il percorso `canal_walk` (x -13,2): gli oggetti stanno a x <= -14.
- Prove in `production/qa/evidence/scrivenhold_riti/`.

## Cartai, scalinata dei lampionai, mura e botteghe (tavole 197, 199 e tavole 3, 4, 6 dell'estensione; 24 dicembre 2026)

- **Quartiere dei cartai** (nord-est, x 33..68, z -6..-30, quota 12,8): due file di case che si guardano sul cortile con vasche, canaletta, ruota ad acqua, stenditoi, risme, stracci e festoni di lanterne.
- **Scalinata dei lampionai** (x 46, da z -44 verso le mura nord): due rampe con lanterne, casa e bottega del lampionaio, rastrelliere, scale e botti ai piedi.
- **Mura:** bracieri, stendardi, lanterne, fari, garitte, caditoie, balliste, mangani e calderoni alternati sui quattro lati.
- **Botteghe** nel vicolo dietro il viale (inchiostri, rilegatore, sigilli, lampade, mappe) e angoli di lettura, torchio, montacarichi e banchi di strada.
- Costruzione: `quarters()` in `gen_city.py`; moduli `cartai3a/3b`, `lampstairs4`, `muri5`, `negozi1`, `angoli3`, `trades197`, `goods199` in `tools/blender/village_kit/`.
- Verifica: percorsi di `verify_scrivenhold`; catture in `production/qa/evidence/scrivenhold_quartieri/`.

## Distretto degli archivi e borgo della cartiera (tavola 6 dell'estensione; 24 dicembre 2026)

- **Ovest del viale:** al posto della fila di palazzi uguali, dall'alto in basso case degli studiosi, sala di copia, Torre degli Indici, arco del distretto, chiostro con giardino di lettura, montacarichi dei libri, mercato dei libri, fonderia di cere e sigilli.
- **Fuori le mura, a ovest:** borgo della cartiera (mulino con ruota, capannone, due case, torre dei piccioni, stazione di posta, staccionata, vasche) con la postierla nelle mura.
- Terrazze (25/12/2026): quote 0, 1,6, 4,8, 8,0 e 12,8 m da sud a nord. Ogni edificio sta su una sola terrazza; si sale con tre gradinate e con il montacarichi. Ingressi: arco sul viale (z 28), arco sulla piazza (z -28), estremo sud, postierla di fronte alla posta (z 72).
- Funzioni: mappa dalla torre, sosta nel chiostro, scambi, fonderia, montacarichi. Regole in `design/mechanics/luoghi-con-funzione.md`. I tetti degli studiosi restano scenografia.
- Costruzione: `west_district()` in `gen_city.py`; moduli `west_*.py` nel kit. Catture in `production/qa/evidence/scrivenhold_ovest/`.

## Interni

| Edificio | Stanza | Cosa la rende riconoscibile |
|---|---|---|
| Casa della chiusa (`hold_mill_house`) | `sh_lock_keeper` | Metà casa e metà officina: l'argano alza la paratoia e la porta in fondo dà sul canale |
| Ali lunghe del palazzo (`hold_wing_400_dormer`, quattro porte) | `sh_wing_study` | Tre copisti, tre letti con scrittoio, un grande uccello di carta fatto insieme |

Le porte delle ali stanno in `scrivenhold_rooms.json`, una per posto. Immagini: `production/qa/evidence/environments/scrivenhold-interni-2026-12-26.jpg`.

## Composizione come le tavole 07 e 08 (26 dicembre 2026)

La camera di ogni tavola è stata ricavata dai conti di prospettiva e non si cambia: serve a confrontare gioco e tavola.

| Tavola | Occhio (x, altezza, z) | Guarda | Campo | Ora |
| --- | --- | --- | --- | --- |
| 07, viale | 1,5 · 3 · 81 | -4,9 · 11,5 · 41 | 58° | 22 |
| 08, mercato | 37,2 · 5,3 · 85,2 | 65 · 3 · 56,4 | 50° | 9,5 |

**Viale.** Il canale è accosto alla scalea (asse x -7,4) e nel primo tratto ha una ringhiera bassa di ferro (`hold_canal_400_rail`) e l'acqua a 75 cm dalla strada, così si vede. Due gallerie coperte lunghe (`hold_sky_gallery_long`, z 56 e 24) al posto di tre corte. Lungo il primo tratto i palazzi hanno un piano in più (`hold_palazzo_800_a5/c5/f5`). La riva ovest sale la prima terrazza con la sua gradinata.

**Mercato.** Piazza bassa a 0 m, corte a 1,6 m, giardino a 5,2 m. Dalla corte si scende per due scale, a nord (x 47,2) e a est (z 76,4); la fontana sta in mezzo ai banchi. La torre dell'orologio è a levante del giardino (69,4 · 49). A sud-ovest il loggiato del riposo (x 33..43, z 89, alto 3,6 m, scala a x 33) è il punto da cui si guarda la tavola.

**Levante.** La fila di case sotto le mura (x 76) parte dal suo suolo: cortile 1,6 m a sud di z 48, giardino 5,2 m fino a z 4, terrazza alta 12,8 m oltre. I salti sono muri con balaustra. Si passa a piedi con due scale di 3,6 m (dietro la torre dell'orologio, x 66 z 56; nel vicolo delle mura, x 82,5 z 48) e con l'androne a z 36, che unisce giardino e vicolo. Regole in `east_row()` di `gen_city.py`; prova a piedi in `tests/integration/levels/test_scrivenhold_east_walk.gd`.

Modelli nuovi in `tools/blender/village_kit/late_scriven.py`.
- **Attacco al suolo (27/12/2026):** ogni muro porta al piede lo sporco della strada, a chiazze irregolari lungo il muro: la città è usata, non appena posata.
- **Finestre degli archivi a ovest (27/12/2026):** ogni casa degli studiosi dice chi ci abita da ciò che si vede dietro i vetri; nelle facciate dell'archivio dominano scaffali, scrittoi e tende tirate.
- **Finestre del mercato (27/12/2026):** le case attorno alla piazza hanno la stanza vera dietro i vetri, come i palazzi del viale, ma restano case di bottega: cornici di pietre a spacco, finestre più alte (0,66 x 1,12 m), persiane blu nella casa d'angolo, verdi nell'ala col portone, rosse in quella con l'abbaino. Così le ali ripetute si distinguono senza cambiare pianta né collisioni.
