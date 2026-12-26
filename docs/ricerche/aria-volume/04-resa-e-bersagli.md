# Aria con volume: la resa e i bersagli

Studio del 25/12/2026, solo lettura e misure: nessun file del gioco è cambiato e il gioco **non** è stato avviato (qui non c'è Godot).
`[A]` = pagina letta tramite un riassunto automatico, non parola per parola. `[N]` = pagina non leggibile, dato non verificato. "Nostro" = deduzione nostra.

## 0. In breve

1. Nelle tavole la foschia **non è un velo**: schiarisce soprattutto gli scuri lontani e lascia i neri al primo piano. È il segno più costante.
2. L'aria ha **due colori**: caldo e saturo dove arriva il sole, freddo o neutro e più scuro dove non arriva. Un colore solo = velo grigio.
3. I raggi delle tavole sono 3-7 volte più luminosi dell'aria accanto e muoiono verso terra. I nostri circa 2 volte.
4. Oggi nel gioco la gola di Cedar lontana è **più scura e senza tinta** (L 37, croma 4) dove la tavola è **chiara e blu** (L 55, croma 24). Questo è il primo buco da chiudere.
5. Molte viste "prova" guardano **con il sole alle spalle**: lì i raggi veri quasi non si vedono, per fisica. Ho scelto viste in controluce.

## 1. Tavole misurate

Dieci immagini approvate, lette a 1000 px di lato. Per ogni piano ho misurato un riquadro scelto a mano.
- **L** = chiarezza media (0-100, scala Lab). **Nero** = 5° percentile di L: dice quanto si sono alzati gli scuri.
- **Contr.** = L al 95% meno L al 5% nel riquadro. **Sat** = saturazione media (0-1). **Tinta** = colore medio del riquadro.

| Tavola | Piano | L | Nero | Contr. | Sat | Tinta |
|---|---|---|---|---|---|---|
| Cedar Deep (`cedar-deep.jpg`) | tronco vicino | 20 | 5 | 36 | 0,56 | `#482A1D` |
| | tronco medio | 30 | 14 | 42 | 0,52 | `#5D412D` |
| | tronco lontano | 38 | 28 | 28 | 0,43 | `#69563C` |
| | tronchi di fondo | 49 | 39 | 27 | 0,33 | `#7F7457` |
| Gola dei ponti (`01-cedar-ponti.jpg`) | tronco vicino | 12 | 4 | 16 | 0,66 | `#321911` |
| | tronco medio | 22 | 10 | 25 | 0,55 | `#4F2C22` |
| | tronco lontano | 24 | 17 | 13 | 0,31 | `#493237` |
| | aria della gola, in ombra | 55 | 43 | 19 | 0,33 | `#7383AD` |
| Ontani (`03-stillmere-ontani.jpg`) | tronco vicino | 48 | 18 | 53 | 0,18 | `#73726B` |
| | alberi di fondo | 74 | 66 | 17 | 0,07 | `#B8B6AC` |
| Stillmere (`key-plates/04-stillmere.jpg`) | canne vicine | 39 | 17 | 47 | 0,49 | `#6B5B3F` |
| | alberi lontani | 54 | 46 | 25 | 0,18 | `#7E836E` |
| | colli di fondo | 77 | 60 | 30 | 0,13 | `#C0BEAA` |
| Palafitte (`05-stillmere-palafitte.jpg`) | legno vicino | 50 | 24 | 41 | 0,52 | `#9E6C4B` |
| | alberi lontani, lato ombra | 71 | 66 | 17 | 0,07 | `#B2ADB3` |
| | alberi di fondo, lato sole | 88 | 77 | 17 | 0,18 | `#EFDAC2` |
| Eight Vales (`eight-vales.jpg`) | rocce vicine | 44 | 17 | 60 | 0,29 | `#786459` |
| | monte lontano | 61 | 48 | 33 | 0,23 | `#8594A7` |
| | monte di fondo | 80 | 71 | 25 | 0,13 | `#BFC8D4` |
| Hollow Plains (`hollow-plains.jpg`) | terra vicina | 55 | 19 | 57 | 0,50 | `#A47A57` |
| | case lontane | 57 | 34 | 48 | 0,41 | `#A38463` |
| | colli di fondo | 80 | 71 | 19 | 0,25 | `#DAC3A4` |
| Floe (`10-floe-costa.jpg`) | roccia vicina | 37 | 13 | 49 | 0,32 | `#545564` |
| | monti lontani, poi di fondo | 55, 61 | 44, 54 | 26, 18 | 0,15, 0,19 | `#918181`, `#A58E84` |

Scrivenhold (`07-scrivenhold-viale.jpg`): di notte l'aria c'è solo **attorno ai lampioni** (alone `#9D725E`, L 52 contro muri a L 31). Il palazzo lontano resta a L 35 con nero a 20: niente foschia generale.
Interno (`cedar-deep-interni-concept.jpg`): raggi caldi e corti, solo dalla finestra; angoli della stanza nitidi e scuri.

### Aria in luce e aria in ombra

| Tavola | Al sole | In ombra | Differenza di L |
|---|---|---|---|
| Cedar Deep | `#AB966C` (L 63, croma 25) | `#585149` (L 35, croma 6) | 28 |
| Gola dei ponti | raggio `#D3AB61` | `#7383AD`, blu-viola | 17 |
| Ontani | `#D9C9B5` (croma 12) | `#989D9B` (croma 2) | 18 |
| Stillmere | `#FAF0DA` (cielo vicino al sole) | `#A6ABA0` | 26 |
| Palafitte | `#ECCDA9` (croma 22) | `#AEAFB3` (croma 2) | 12 |
| Eight Vales | `#D6D8DC` | `#94999F` | 23 |
| Hollow Plains | `#CEAC83` (croma 27) | `#BBA68F` (croma 15) | 4: polvere, quasi piatta |

### Raggi

| Tavola, punto del raggio | L raggio / L accanto | Rapporto di luce | Colori |
|---|---|---|---|
| Cedar Deep, alto (3 raggi) | 81-90 / 28-38 | **7,5-11x** | `#F2D184` / `#59543A` |
| Cedar Deep, basso | 75 / 33-46 | 3,2-6,4x | `#D6B576` / `#776C51` |
| Cedar Deep, al piede | 74 / 51 | 2,4x | `#CCB47E` / `#8B7955` |
| Gola dei ponti, alto / medio / basso | 72, 67, 61 / 47, 39, 43 | 2,8 / 3,4 / 2,2x | `#D3AB61` / `#7C6D4E` |
| Interno Cedar, a metà raggio | 52 / 36 | 2,2x | `#C16128` / `#834420` |

Larghezza di un raggio: 2-5% dello schermo, tutte diverse. Bordo morbido, ma non sfumato fino a sparire. Si interrompono dietro i tronchi.

## 2. Dove siamo oggi (schermate già salvate nel repo)

Fonti: `production/qa/evidence/environments/cedar-gola-villaggio-concept-2026-12-22.jpg` e `production/qa/evidence/atmosfera-4/hollow_plains_controsole_mattina.jpg` (22/12: possono non essere l'ultima versione).

| Vista del gioco | Misura nostra | Tavola | Che cosa manca |
|---|---|---|---|
| Gola, fondo in ombra | L 37, nero 26, croma 4, `#5F5654` | L 55, nero 43, croma 24, `#7383AD` | aria nella gola: +18 L e tinta blu |
| Gola, tronchi vicini | L 37, nero **18** | L 12, nero **4** | neri veri vicino: oggi manca il punto da cui staccarsi |
| Gola, tronchi lontani | L 49, nero 36, croma 3 | L 49, nero 34, croma 16 | la chiarezza c'è già, manca la tinta |
| Raggio della gola | 2,1x, `#7A6A57` | 2,8-3,4x, `#D3AB61` | forza e soprattutto colore |
| Pianura, colli di fondo | L 76, nero 55, sat 0,31 | L 80, nero 71, sat 0,25 | poco: qui siamo già vicini |

**Conseguenza:** aggiungere aria dappertutto peggiora Cedar. Serve più aria **solo** nella gola e in lontananza, e meno sul primo piano.

## 3. Bersagli numerici

Si misurano sull'immagine finale a schermo, non sui valori interni dello shader (esposizione, curva filmica e bagliore li spostano).

| # | Che cosa | Bersaglio | Bocciato se |
|---|---|---|---|
| B1 | Nero vicino (0-15 m) | entro +2 L da aria spenta; bosco ≤ 10, aperto ≤ 20 | sale di più di 4: è un velo |
| B2 | Nero dell'ultimo piano rispetto al vicino | bosco **+30/+40**, terre aperte **+40/+55** | sotto +20 |
| B3 | Scalino di L fra due piani vicini (bosco, stesso materiale) | **+8/+12** a piano, almeno 3 piani leggibili | due piani con meno di 4 di differenza |
| B4 | Contrasto del fondo rispetto al vicino | bosco 0,7-0,8; pianura, lago, valli **0,3-0,5** | sotto 0,2: sagome perse |
| B5 | Saturazione del fondo rispetto al vicino | 0,3-0,6 | fondo grigio con croma < 3 (salvo gli ontani in ombra) |
| B6 | Aria al sole meno aria in ombra | **+18/+28 L** (polvere: +4/+10) | meno di 10 dove il sole entra |
| B7 | Croma dell'aria al sole / in ombra | sole 12-27, ombra 2-6; gola di Cedar in ombra 20-24, blu | stessa tinta nelle due zone |
| B8 | Raggio / aria accanto (luce lineare) | bosco **3-6x in alto**, 2-2,5x al piede; interni 1,8-2,5x | sotto 1,5x, o uguale dall'alto al piede |
| B9 | Raggi: larghezza | 2-5% dello schermo, mai due uguali | file regolare |
| B10 | Nebbia al suolo | bordo alto irregolare; un oggetto alto ne esce con la testa pulita (differenza di nero testa/piede ≥ 12) | sfuma uguale su tutta l'altezza |

- **B2-B4 in formula** (nostra): `colore = oggetto × T + aria × (1 − T)`, dove T è quanta luce passa. Bosco: T di fondo circa 0,75; terre aperte circa 0,35-0,45. T va applicato **prima** della curva filmica.
- B8 è sotto al massimo misurato (11x) apposta: la tavola accende tre raggi contro buio quasi nero, nel gioco abbaglierebbe.
- B1, B3, B6, B8 e B10 sono scelte nostre a partire dalle misure, non regole trovate altrove. I limiti di bocciatura vanno confermati da Valerio guardando.

Colori di partenza dell'aria (dalle tavole, da correggere a schermo): **sole** Cedar `#D3AB61`, Stillmere `#ECCDA9`, Eight Vales `#D6D8DC`, Pianure `#CEAC83`, Floe `#E3BD8F`;
**ombra** Cedar `#7383AD`, Stillmere `#989D9B`, Eight Vales `#94999F`, Pianure `#BBA68F`, Floe `#918181`.

## 4. Come lo fa oggi il gioco, e che cosa è finto

| Pezzo | Come funziona | Che cosa è finto |
|---|---|---|
| Foschia (`day_night_cycle.gd`) | nebbia di Godot. Con la distanza: Cedar 35-240 m, Stillmere 45-420, Pianure 60-650. Esponenziale nelle altre quattro terre | un colore per tutta la terra; non sa se il punto è in ombra; nessuna quota, nessun ostacolo. L'altezza (`fog_height`), prevista dalla bibbia visiva §3, nel codice non è usata |
| `Mist` (`storybook_mist.gdshader`) | fogli verticali che girano verso la camera, rumore che scivola di lato. Lago: 40 da 34×7 m | niente luce né ombra, un solo colore, ignora il vento comune e gli ostacoli. Eight Vales ne ha solo 6, alle cascate |
| `LightShafts` (`storybook_light_shaft.gdshader`) | coni luminosi sommati all'immagine, 3 per punto d'interesse, solo a Cedar | posti a caso, non nei varchi fra le chiome; angolo fisso di 58° deciso all'avvio: **non seguono il sole**; la lama non si ferma dietro un tronco. A 18:00 e a mezzogiorno pendono uguali |
| Raggi interni (`interior_shaft.gdshader`) | tre nastri incrociati per finestra più una luce con sagoma | intensità 0,065; la polvere (120 granelli) brilla anche fuori dal raggio |
| Ombre di nuvole (`cloud_shadows.gd`) | passata a tutto schermo che scurisce ciò che è già disegnato, fino a 250-650 m | l'ombra sta sulle superfici, non nell'aria |
| Raggi veri (`--god-rays`) | nebbia volumetrica di Godot: densità 0,01, 90 m, anisotropia 0,75, ambiente 0 | prova grezza: con ambiente 0 l'aria in ombra **toglie** luce e basta, quindi sporca invece di tingere |

## 5. Che cosa si rompe accendendo un'aria vera

1. **Doppia nebbia.** `--god-rays` non spegne la nebbia normale: le due si sommano oltre 35-60 m. A Cedar alle 8:30 la normale arriva già a coprire il 73% a 240 m. Rimedio: aria vera da 0 a X, nebbia normale che comincia a X, con T uguale nel punto di giunzione.
2. **Doppi raggi.** I coni restano accesi sopra i raggi veri, con un angolo diverso dal sole. Vanno spenti con l'aria vera, e tenuti solo per la qualità bassa.
3. **Doppia nebbia bassa.** `Mist`, `vfx_fog_card`, `drifting_fog` e `cloud_sea` sono `fog_disabled`: il volume non li vela e si vedrebbero come fogli incollati davanti. Vale anche per lampade, scintille, arcobaleno, aurora, bagnato e contorni a inchiostro: 23 shader in tutto, da passare uno per uno.
4. **Doppia ombra di nuvola.** La passata scurisce superficie **e** foschia già fusa. Se l'aria ha la sua ombra di nuvola, la passata va letta solo dal sole, prima dell'aria; stesso rumore e stesso vento.
5. **Ombre del sole corte.** Arrivano a 120-190 m. Oltre, l'aria non sa che cosa è in ombra: di colpo tutta illuminata. Serve una dissolvenza o una mappa di altezza del terreno.
6. **Luci.** Ogni lampada accende il volume (a Scrivenhold di notte sono tante): partire da energia volumetrica 0 e accendere solo quelle scelte. `dusk_ray.gd` è già a 0 e ha un suo cono.
7. **Tempo fermo.** Con pioggia, temporale, tarantasio l'orologio è fermo e `apply()` non gira: l'aria nuova deve ricevere i valori anche dal preset.
8. **Interni.** Entrando si cambia tutto l'ambiente (`interior_visits.gd`): l'aria della terra sparisce e la stanza deve avere la sua, con transizione alla porta.
9. **Esposizione e bagliore.** All'alba l'esposizione sale a 1,2-1,35 e il bagliore parte prima (soglia 0,85): i raggi rischiano il bianco. Tarare a quattro ore, non solo a mezzogiorno.
10. **Renderer.** La volumetrica di Godot esiste solo in Forward+ `[A]`; gli esempi scritti dentro `cedar_deep_shots.gd`, `hollow_plains_shots.gd` e `day_night_shots.gd` usano `opengl3`: confronto falso.
11. **Regole.** `art-direction.md`, bibbia visiva §3 e `ottimizzazione-godot-gtx1660.md` oggi dicono "niente nebbia volumetrica", e D-053 sceglie carte e raggi sommati. Serve una decisione di Valerio registrata in `docs/DECISIONS.md` prima di accenderla.

## 6. Come fanno gli altri

| Opera | Che cosa abbiamo trovato | Che cosa ne prendiamo |
|---|---|---|
| Ghost of Tsushima | [Volume 128×64×64](https://advances.realtimerendering.com/s2021/jpatry_advances2021/index.html) `[A]`, densità che cala con l'altezza, variazione locale con **particelle**, luce soprattutto in avanti (verso il sole), circa 0,5 ms su PS4. [Banchi di nebbia lungo i margini dei boschi](https://blog.playstation.com/2021/01/12/how-stunning-visual-effects-bring-ghost-of-tsushima-to-life/) `[A]`, fumo e pollini nel vento comune | volume piccolo e liscio per la luce, forma data da banchi piazzati e mossi da `wind_field` |
| Breath of the Wild | [Tre distanze](https://www.thefamicast.com/2017/12/part-5-art-and-implementation-of-3d.html) (CEDEC 2017) `[A]`: aria umida con granelli che prendono il sole, luce più forte nei varchi fra i rami e nelle finestre; ciò che funziona prima di ciò che è esatto. Un'[analisi di un appassionato](https://www.resetera.com/threads/zelda-breath-of-the-wild-the-technical-analysis.8197) `[A]` vede rumore nella nebbia che riceve sole e ombra | tecnica diversa per vicino, medio e lontano |
| Tears of the Kingdom | nessuna fonte tecnica trovata sull'aria `[N]` | - |
| Firewatch | [Strati di colore netti](https://www.thumbsticks.com/gdc-2015-the-art-of-firewatch) `[A]`, la foschia aggiunge distanza; il colore della nebbia si legge da una [striscia sfumata](https://grrava.blogspot.com/2018/08/stylistic-fog-from-firewatch-with.html) `[A]` (ricostruzione di terzi) | tinta che cambia con la distanza, non un colore solo |
| Sea of Thieves | [Nuvole come geometria sfocata e ricomposta](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf) `[A]`, senza raggi marcianti; bordi lontani resi netti. Sulla nebbia dice poco | bordo disegnato: anche il vapore deve avere una forma |
| Kena | [Personaggi stilizzati con luce realistica](https://www.unrealengine.com/developer-interviews/the-magic-of-creating-kena-bridge-of-spirits) `[A]` e granelli nell'aria. Tecnica della nebbia non trovata | luce credibile su forme semplici |
| Ori 2 | [Direzione della luce dipinta a mano](https://www.thegamer.com/ori-and-the-will-of-the-wisps-art-interview/) `[A]`: automatica veniva "di plastica". Nebbia non trattata | poche direzioni decise da noi, non rumore ovunque |
| Ghibli | Oga [studia dal vero la foschia che sale dalle valli](https://animationobsessive.substack.com/p/what-kazuo-oga-thinks-about-when) `[A]` e dipinge l'essenziale. In Mononoke una scena è composta in [5 strati](https://www.nausicaa.net/wiki/Princess_Mononoke_(computer_graphics)) `[A]` | nebbia che nasce in un posto preciso; 3-5 piani |
| Assassin's Creed 4 | [Volume 160×90×64](https://www.advances.realtimerendering.com/s2014/wronski/bwronski_volumetric_fog_siggraph2014.pdf) `[A]`, 50-128 m, circa 1,1 ms, **un** rumore mosso dal vento, due colori verso il sole e opposto. Difetti detti da loro: troppo morbida, e troppo scura in ombra senza luce del cielo | due colori scelti; luce del cielo obbligatoria in ombra |

**La rende tridimensionale:** si ferma contro qualcosa; ha una quota; riceve ombra; cambia colore fra sole e ombra; si muove a velocità diverse vicino e lontano; lascia nero il primo piano.
**La rende un velo grigio:** un colore solo; parte dalla camera; densità uguale ovunque; ombra senza luce del cielo; rumore che scorre sullo schermo invece che nel mondo; alza i neri vicini.

## 7. Le cinque viste del confronto

Sole calcolato dalla formula di `light_at()`: "in faccia" = la camera guarda verso il sole. Comandi non eseguiti qui: provarli una volta sul PC. Stessa testa del codice per prima e dopo, `--resolution 1920x1080`.

| # | Terra e vista | Ora | Perché | Bersagli |
|---|---|---|---|---|
| V1 | Cedar Deep, `gola` | 11:00 | stessa inquadratura della tavola dei ponti. Sole **alle spalle** (161°): prova l'aria blu in ombra, non i raggi | B1, B2, B5, B7 |
| V2 | Cedar Deep, `gola_guado` | 12:30 | dal fondo della gola, sole quasi **in faccia** (22°), alto 62°: raggi fra i tronchi | B3, B6, B8, B9 |
| V3 | Eight Vales, `gola_ponte` | 10:30 | in controluce (27°) sopra la cascata: vapore che nasce dalla pozza e resta fra le pareti | B6, B10 |
| V4 | Hollow Plains, `controsole_mattina` | 7:00 | contro il sole basso: polvere, case, orizzonte. È la terra già più vicina: qui si vede se **peggioriamo** | B1, B4, B6 polvere |
| V5 | Stillmere, lago verso il villaggio | 18:00 | nebbia bassa sull'acqua, sole in faccia (6°), torre che ne esce | B2, B6, B10 |
| Interno | Cedar, `cd_long_house`, foto 0 | fissa | due finestre in campo, una quasi al centro (4°): raggi e polvere | B1, B8 interni |

```
godot --path . --rendering-method forward_plus --resolution 1920x1080 res://tools/godot/cedar_deep_shots.tscn -- out/aria gola,gola_guado
godot --path . --rendering-method forward_plus --resolution 1920x1080 res://tools/godot/eight_vales_shots.tscn -- out/aria gola_ponte
godot --path . --rendering-method forward_plus res://tools/godot/day_night_shots.tscn -- out/aria hollow_plains
godot --path . --rendering-method forward_plus --resolution 1920x1080 --fixed-fps 30 --write-movie out/aria/lago.png --quit-after 75 -s res://tools/godot/capture_spot.gd -- res://src/levels/stillmere/stillmere_world.tscn Terrain 18.0 "0:-110,3.5,20:-200,10,80:60"
godot --path . --rendering-method forward_plus --resolution 1920x1080 res://tools/godot/interior_bench.tscn -- out/aria cd_long_house
```

Per la prova grezza di oggi si aggiunge `--god-rays` in fondo ai primi due comandi; non agli altri (`interior_bench` lo leggerebbe come nome di stanza).
Riserve: Eight Vales `nuvole` 16:30 (mare di nuvole), Floe `campo` 17:36 (controprova: aria tersa), Scrivenhold `viale` 22:00 (aloni dei lampioni, senza velo generale).

**Scatti, attenzione:**
- `cedar_deep_shots.gd` spegne sempre il bagliore: i raggi risultano più deboli che in gioco.
- Scatta pochi fotogrammi dopo aver mosso la camera: un'aria con memoria fra fotogrammi verrebbe ripresa a metà. Aspettarne almeno 30 (`day_night_shots.gd` ne aspetta 40).
- `lake_village` di `atmosphere_shots` alle 7:00 ha il sole di lato e dietro (119°); per questo V5 usa `capture_spot.gd`, dove contano solo gli ultimi fotogrammi (i primi 60 assestano il livello).
- Una foto non prova il movimento: per V3 e V5 servono anche 8 secondi di video con la camera che avanza.

## 8. Metodo e limiti

- Script Python (Pillow, numpy): da sRGB a luce lineare a Lab; colore medio calcolato in luce lineare. Riquadri scelti a occhio: ±3 L è rumore, non risultato.
- Le tavole non hanno metri: "vicino" e "fondo" sono giudizi visivi, non distanze. Materiali diversi cambiano L per conto loro: il confronto più pulito è Cedar, tronco contro tronco.
- Le tavole raccontano un istante, senza movimento e senza fotogrammi al secondo. Costo e budget vanno misurati sulla GTX 1660 Super.
- La pagina di Godot 4.7 sulla nebbia volumetrica non è risultata leggibile: ho usato il [testo della 4.4](https://docs.godotengine.org/uk/4.4/_sources/tutorials/3d/volumetric_fog.rst.txt) `[A]`; da ricontrollare sulla 4.7.
