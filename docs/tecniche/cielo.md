# Cielo, nuvole e distanza

Torna all'[indice di tutte le tecniche](../TECNICHE.md). Come si compila una scheda: [modello](../TECNICHE.md#modello-di-scheda).

### Giorno e notte
- **Che cosa fa:** Fa girare sole e luna e passa da alba a notte mescolando le luci scelte per ogni ora.
- **Stato:** in gioco.
- **Dove sta:** `src/levels/atmosphere/day_night_cycle.gd`, `assets/art/shaders/storybook_sky.gdshader`. PR non annotata.
- **Costo:** non misurato.
- **Fonte:** nostra; scheda ricavata dal codice il 28/12/2026.
- **Immagine:** [tramonto a Stillmere](../../production/qa/evidence/day-night/stillmere_tramonto.jpg)
- **Come funziona:** ogni terra ha le sue luci per alba, mezzogiorno, tramonto e notte. Una scena della trama può spostare l'orologio o fermarlo su un temporale.

### Ombre delle nuvole sul terreno
- **Che cosa fa:** Fa scorrere sulla terra l'ombra delle nuvole.
- **Stato:** in gioco.
- **Dove sta:** `src/levels/atmosphere/cloud_shadows.gd`, `assets/art/shaders/storybook_cloud_shadows.gdshader`. PR non annotata.
- **Costo:** non misurato.
- **Fonte:** nostra; scheda ricavata dal codice il 28/12/2026.
- **Immagine:** [con le ombre delle nuvole](../../production/qa/evidence/atmosfera-2/clouds_on_0.jpg)
- **Come funziona:** un passaggio a tutto schermo scurisce ciò che è già disegnato, quindi terreno, alberi e case prendono la stessa ombra.
- **Limiti:** acqua e altre superfici trasparenti restano senza ombra.

### Mare di nuvole e aurora
- **Che cosa fa:** Stende il mare di nuvole sotto le Eight Vales e accende l'aurora a Floe.
- **Stato:** in gioco.
- **Dove sta:** `assets/art/shaders/cloud_sea.gdshader`, `src/levels/dressing/aurora.gd`, `assets/art/shaders/aurora.gdshader`. PR non annotata.
- **Costo:** non misurato.
- **Fonte:** nostra; scheda ricavata dal codice il 28/12/2026.

### Nuvole e sfondi lontani cotti con la luce
- **Che cosa fa:** Mette in cielo nuvole e montagne lontane già calcolate con la loro luce, senza geometria.
- **Stato:** in gioco. Nelle sette terre dal 26/12/2026. Origine: le nuvole a "sei direzioni di luce" degli effetti di fumo e i paesaggi a colonne dei vecchi simulatori di volo, uniti e riscritti per il cielo dipinto (rispetta D-053: niente volumi calcolati nel gioco).
- **Dove sta:** `tools/art/sky/`, `assets/art/sky/`, `assets/art/shaders/storybook_sky.gdshader`, `DayNightCycle.shape_sky`. Scheda dalla PR 803.
- **Costo:** nessuna geometria e nessuna ombra; poche letture di immagine per punto di cielo, solo dove il cielo si vede. Le righe vuote sopra la cima più alta si tagliano da sole (Stillmere 128 righe invece di 512) e dove `clouds.soft` è alto basta un foglio a metà misura (`bake_clouds.py veils <cartella> --soft`). Tolti il calcolo dei mucchi e il passaggio a metà risoluzione. Memoria: 5,3 MB le nuvole e 6,7 MB lo sfondo per la terra caricata (misurati 11 MB in più a 960x540; in QHD meno, perché sparisce il passaggio a metà risoluzione: Stillmere 537 MB prima, 542 dopo, 533 con le immagini tagliate). A Eight Vales sostituisce le montagne modellate e le loro due immagini da 4096 e 2048: 214.000 triangoli e **69 MB in meno**.
- **Fonte:** adattata.
- **Esito in breve:** cumuli, veli e nubi cariche come nelle tavole, meno conti di prima
- **Problema:** le nuvole erano cerchi sommati nello shader, piatte e uguali; dietro il terreno c'erano una linea vuota, sfere al posto dei boschi o sagome grigie. Nelle tavole il lontano è metà del quadro.
- **Come funziona:** fuori dal gioco si costruisce il volume vero (nuvole) o il rilievo vero (catene, tavolati, conifere e chiome una per una) e si misura la luce che ogni punto prende **da destra, da sinistra e dal lato di chi guarda**. Le tre luci stanno nei tre colori di un'immagine, la copertura nel quarto. Il cielo mescola le tre luci secondo dove sta il sole in quel momento: alba, controluce, tramonto e luna vengono da soli, con i colori dell'ora.
- **Nuvole:** dal 27/12 un foglio di nuvole separate al posto della striscia: vedi [Nuvole che vivono](#nuvole-che-vivono).
- **Sfondi:** giro completo (8192 x 512 la luce, 4096 x 256 il colore e la distanza; Eight Vales 800 e 400 righe, perché le cime arrivano a 33 gradi). Ogni terra ha un file di poche righe con altezza della cresta per direzione, distanza, alberi, neve e colori.
- **Come si usa:** `python3 tools/art/sky/bake_range.py ranges/narrows.py assets/art/sky` (circa un minuto; `--draft --preview prova.jpg` in 15 secondi), `python3 tools/art/sky/bake_clouds.py cumuli assets/art/sky`. Nei preset di luce, `day_cycle`: `clouds`, `range` (`name`, `air`, `mist`, `mist_top`, `gain`, `haze`: quanto il lontano sfuma nella nebbia della terra invece che nel cielo, 1 a Cedar Deep).
- **Limiti:** ciò che è nel cielo non si sposta quando si cammina, quindi vale da circa 700 m in poi: le cose più vicine restano modelli.
- **Trappole:** un pendio che toglie dettaglio in base al segno della cresta fa gradini a colonna (serve una soglia morbida); un tavolato va spezzato alla distanza, non abbassato, o sembra una collina; sotto l'orizzonte ogni colonna comincia a un'altezza diversa e si vede una riga a dentini (`settle` la spiana).
- **Provato: Sfondi lontani cotti con rilievo vero:** in uso. catene, rupi e boschi fino a 24 km senza un triangolo.

### Nuvole che vivono
- **Che cosa fa:** Ogni nuvola nasce, cresce, attraversa il cielo col vento e si scioglie: il cielo non è mai uguale.
- **Stato:** in gioco. Nelle sette terre dal 27/12/2026. Inventata qui; resta dentro D-053 (cielo dipinto, nessun volume calcolato nel gioco).
- **Dove sta:** `src/levels/atmosphere/cloud_drift.gd`, `assets/art/shaders/storybook_sky.gdshader` (`drifting`, `cirrus`), `tools/art/sky/bake_clouds.py`, `tests/unit/levels/test_cloud_drift.gd`. Scheda dalla PR 870.
- **Costo:** il cielo si disegna nel 61% del tempo di prima (178 contro 290 ms per fotogramma nel cloud senza scheda, media di 15 viste nelle sette terre: conta il rapporto, non il numero); 0,08 ms di processore per fotogramma con 32 nuvole. Memoria uguale: fogli della stessa misura delle strisce, 5,3 MB. Sul PC da misurare.
- **Fonte:** inventata qui.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/cieli-vivi-2026-12-27.jpg)
- **Esito in breve:** un cielo mai uguale, senza volumi calcolati nel gioco
- **Problema:** la prima versione cuoceva una sola striscia di nuvole, letta due volte attorno e una terza specchiata: sei copie, che giravano in blocco una volta all'ora, con toni a gradini. Valerio: «una tavola di vernice con nuvole identiche e fisse».
- **Come funziona:** ogni set è un foglio (4096 x 1024) con una dozzina di nuvole diverse, ognuna col suo volume e le tre luci cotte, più un `.json` con i riquadri. `CloudDrift` ne tiene fino a 32 su un piano sopra la terra: le muove col vento della terra, le fa crescere, sciogliere e rinascere altrove con un'altra immagine, specchio e proporzioni; la quantità sale e scende da sola. Chi si avvicina sale e si ingrandisce, chi si allontana cala nella foschia. Lo shader ne sfrangia i bordi con un rumore che scorre, così la sagoma cambia mentre passa, e le ombreggia in modo continuo. In alto restano fili di cirro.
- **Come si usa:** blocco `clouds` in `day_cycle`: `set` (`cumuli`, `swept`, `veils`, `veils_soft`, `storm`), `count`, `size`, `speed`, `life`, `swing`, `soft`, `gain`, `body`. Un set nuovo: `python3 tools/art/sky/bake_clouds.py <set> assets/art/sky`.
- **Trappole:** una nuvola larga curvata lungo l'orizzonte diventa un arcobaleno: va disegnata su un piano tangente. Una lunga e vicina si inclina come un bastone: chi è largo nasce lontano. Sciogliere con un rumore fine lascia briciole che sembrano uccelli: prima si perde il dettaglio (immagini più piccole del foglio), poi il corpo. Chi esce prima del tempo mentre cresce deve tornare indietro da dov'è, non saltare a «intera»: lo prende `test_no_cloud_appears_or_vanishes_at_once`.
- **Limiti:** le nuvole non gettano ombre proprie: quelle a terra restano un disegno a parte, con lo stesso vento.
- **Provato: Striscia di nuvole cotta attorno all'orizzonte:** scartata il 27/12. la stessa striscia sei volte e quasi ferma: una tavola dipinta.

### Sole e luna rotondi
- **Che cosa fa:** Tiene tondi sole e luna anche ai bordi dello schermo.
- **Stato:** in gioco. Nelle sette terre dal 27/12/2026.
- **Dove sta:** `assets/art/shaders/storybook_sky.gdshader`, prova in `tests/unit/levels/test_land_sky.gd`. Scheda dalla PR 880.
- **Costo:** uguale a prima (88,5 contro 89,4 ms per fotogramma nel cloud senza scheda, 21 viste, due giri): i conti attorno al sole si saltano oltre 37 gradi.
- **Fonte:** inventata qui.
- **Esito in breve:** un obiettivo largo non li allunga più a uovo ai bordi, senza costo misurabile
- **Problema:** il disco del sole era largo 11,5 gradi (quello vero 0,5), giallo piatto, e vicino ai bordi dello schermo si allungava a uovo, perché un obiettivo largo stira tutto ciò che sta di lato.
- **Come funziona:** `round_distance` in `storybook_sky.gdshader` misura la distanza dal sole in pixel, con i passi della direzione da un pixel all'altro (`dFdx`, `dFdy`): il disco resta un cerchio ovunque, senza sapere nulla della telecamera. La cubemap dei riflessi usa la distanza semplice.
- **Misure:** sole 3,4 gradi (`sun_disc_size`), luna 4,6 (`moon_disc_size`). Narrows tiene la sua grande luna delle tavole, 14,5 gradi: `moon.size` 10 nei preset (è un rapporto di area).
- **Raggi:** partono dallo stesso punto, il centro del disco è la direzione della luce.
- **Trappola:** moltiplicare il colore della luce per farlo brillare lo taglia in un giallo acido: prima si schiarisce verso il bianco, poi si alza.

### Mezza distanza scolpita
- **Che cosa fa:** Riempie la distanza fra 200 e 700 metri con rocce, cedri e ponti veri ma leggeri.
- **Stato:** in gioco. A Eight Vales dal 27/12/2026 (guglie, cedri, ponti e fortezza nel mare di nuvole). Adattata: impostori e triplanare sono noti, la catena è nostra.
- **Dove sta:** `src/levels/dressing/far_spires.gd`, posizioni in `eight_vales_far.json`, modelli in `assets/art/3d/environments/eight_vales/far/`, prova in `tests/unit/levels/test_far_spires.gd`. Scheda dalla PR 873.
- **Costo:** 358 mila triangoli nella vista larga contro 369 mila di prima; memoria 2,8 MB in più (i due fogli dei cedri), perché ardesia e atlante sono già caricati dalla valle. Millisecondi sul PC da misurare.
- **Fonte:** adattata.
- **Esito in breve:** il vuoto di Eight Vales ha roccia, cedri e una fortezza veri a 200-700 m, con meno triangoli di prima
- **Problema:** fra la valle e le montagne cotte nel cielo (200-700 m) c'erano forme nate dal codice con un colore pieno: Valerio vedeva «ritagli piatti», abeti a sagoma tutti uguali e una pagoda su blocchi lisci. Le ombre diventavano azzurro acceso.
- **Rocce:** `tools/blender/rocks/make_far_needles.py` scolpisce cinque guglie (colonne, spaccature verticali, ripiani) in un volume, le riduce a 5.200 triangoli e scrive nei vertici cielo visto, erba e spigoli. Lo shader ci stende l'ardesia della valle da tre lati, con la vena in piedi.
- **Alberi:** `tools/art/far/bake_far_trees.py` ritrae otto cedri veri della valle: un foglio di colore, uno con il verso di ogni ramo e il cielo che vede. Ogni albero costa due triangoli e prende comunque il sole dell'ora dal lato giusto.
- **Fortezza e ponti:** `tools/blender/village_kit/late_vales_fortress.py`, con i pezzi e l'atlante delle case; un'unità vale 4 m. Si spedisce solo il livello più leggero.
- **Luce:** `far_light.gdshaderinc`, uguale per i tre: sole e cielo dell'ora, ombra cotta, aria. Il piede si scioglie a grana nel mare di nuvole vero: tingerlo del colore delle nuvole lasciava un bordo, perché luce e ombra del mare cambiano da punto a punto.
- **Trappole:** il colore del cielo usato puro come luce d'ombra tinge tutto d'azzurro: a mezza distanza se ne tiene metà. La vena orizzontale fa sembrare le guglie pile di piatti. Di notte serve la luna, o restano sagome nere.
- **Limiti:** pensate per essere viste da oltre 150 m, dalla valle; Wren non ci arriva.

### Sfumature senza bande
- **Che cosa fa:** Toglie le strisce nelle sfumature del cielo e della nebbia.
- **Stato:** in gioco. Costo sul PC da misurare (la guida di Godot lo dà per molto piccolo).
- **Dove sta:** `project.godot`. Scheda dalla PR 785.
- **Costo:** non misurato.
- **Fonte:** trovata.
- **Esito in breve:** un'impostazione di Godot; il cielo l'aveva già, il resto no
- **Problema:** su foschia, neve e acqua le sfumature lente possono mostrare gradini di colore.
- **Come funziona:** `rendering/anti_aliasing/quality/use_debanding`: un rumore sotto la soglia visibile, aggiunto dopo la tavolozza della terra, nello stesso passaggio.
- **Misurato:** cloud: il cielo ingrandito non mostrava bande nemmeno prima, perché il suo shader ha già la correzione propria.

### Sole con il suo vero percorso
- **Che cosa fa:** Il sole segue il percorso vero per latitudine e stagione, e al tramonto passa dentro l'arco.
- **Stato:** nel porto di prova. Solo nel porto grigio; le altre terre restano sull'arco semplice.
- **Dove sta:** `DayNightCycle.sun_over`, `src/levels/narrows_porto/arch_beam.gd`, `src/levels/narrows_porto/data/porto_luci.json`. PR 889.
- **Costo:** nullo. `ArchBeam` aggiunge un raggio dipinto che esce dall'arco solo in quei minuti: una mesh trasparente.
- **Fonte:** adattata (formule dell'astronomia).
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/luce-e-mare-2026-12-27.jpg)
- **Esito in breve:** porta il tramonto dentro l'arco; costo nullo
- **Problema:** nell'arco semplice il sole non scende sotto 11 gradi e sorge e tramonta a est e ovest: a Narrows il tramonto dentro l'arco di roccia era impossibile.
- **Come funziona:** `sun_path` in `day_cycle` dà latitudine e stagione, e il sole segue il cammino che avrebbe davvero. A 66 gradi, in piena estate, sorge a nord-est dietro la rupe e tramonta a nord-ovest, in asse con la galleria.

### Porto sotto un cielo vero
- **Che cosa fa:** Illumina il porto con la foto di un cielo vero, per confrontarlo con il nostro.
- **Stato:** strumento in uso. Come strumento (28/12/2026).
- **Dove sta:** `tools/godot/harbour_sky/`, risultati in [confronto-cielo.md](../ricerche/acqua-cielo-meteo/confronto-cielo.md). PR 904.
- **Costo:** nessuno nel gioco.
- **Fonte:** adattata.
- **Immagine:** [confronto](../../production/qa/evidence/narrows-porto/cielo-meteo-confronto-2026-12-28.jpg)
- **Esito in breve:** mostra che cosa non torna in cielo, coperto, pioggia e foschia senza toccare il gioco
- **Problema:** cielo e meteo si giudicano a occhio, senza un riferimento con la stessa scena e la stessa vista.
- **Come funziona:** una foto a 360 gradi CC0 fa da sfondo e da luce al porto; il sole ha forza e altezza misurate nella foto ed è girato dalla parte del nostro. Esposizione e tono restano quelli del gioco.
- **Come si usa:** [README](../../tools/godot/harbour_sky/README.md): `prepara.py`, la scena con i tasti, `confronto.py` per la tavola.
- **Limiti:** la foto non porta pioggia né superfici bagnate; la sua luminosità è scelta a occhio; servono foto con il mare dal lato giusto.

### Cirri presi da cieli veri
- **Che cosa fa:** le nuvole alte del porto hanno la trama di cirri fotografati, al posto dei fili ondulati disegnati dallo shader.
- **Stato:** nel porto di prova dal 1/1/2027, da far vedere a Valerio. Le altre terre tengono i fili di prima.
- **Dove sta:** [bake_cirrus.py](../../tools/art/sky/bake_cirrus.py) scrive `assets/art/sky/cirrus.png`; `real_cirrus()` in `storybook_sky.gdshader`; si accende con `clouds.ice` in `porto_luci.json` (0,6).
- **Costo:** un foglio da 2048 px, circa 2,7 MB stimati. Millisecondi sul PC non misurati.
- **Fonte:** nostra, da due cieli CC0 di Poly Haven (rocky_ridge_puresky, scythian_tombs_puresky).
- **Immagine:** [prima e dopo](../../production/qa/evidence/narrows-porto/massi-stoviglie-cirri-2027-01-01.jpg)
- **Esito in breve:** nuvole alte vere, senza onde
- **Problema:** i fili ondulati non sembravano naturali (screen di Valerio).
- **Come funziona:** dalla foto si ricava quanto ghiaccio copre l'azzurro, si stende la volta in piano e si chiude il foglio su se stesso. Il vento sposta un numero intero di fogli all'ora, così quando il tempo dello shader riparte il cielo non salta.
- **Limiti:** verso l'orizzonte le strisce si allungano.

### Tempo grigio del porto
- **Che cosa fa:** Chiude il cielo del porto con nubi basse o con la foschia, e spegne sole e ombre nette.
- **Stato:** nel porto di prova. Nodo `HarbourWeather` (28/12/2026).
- **Dove sta:** `src/levels/narrows_porto/harbour_weather.gd`, `assets/art/shaders/storybook_sky.gdshader` (`stratus`, `mist_veil`, spenti per le altre terre). PR 904.
- **Costo:** non misurato sul PC.
- **Fonte:** inventata qui.
- **Immagine:** [prima e dopo](../../production/qa/evidence/narrows-porto/meteo-prima-dopo-2026-12-28.jpg)
- **Esito in breve:** coperto e foschia senza sole né ombre nette, e archi che restano leggibili
- **Problema:** il coperto era un soffitto uniforme con i raggi del sole attraverso; la foschia era blu sotto nuvole nitide.
- **Come funziona:** `DayNightCycle.lit` avvisa quando l'ora ha messo la sua luce; il nodo spegne quasi il sole, alza la luce del cielo, cambia i colori e accende le lanterne in parte, senza ombre. Nello shader `stratus` disegna mucchi bassi su una volta curva: il chiaro si ricava confrontando lo spessore poco davanti e poco dietro, così ogni nube ha testa chiara e pancia scura.
- **Trappole:** su un soffitto piano le nubi verso l'orizzonte si stirano in strisce: serve la volta. La luce diffusa del motore entra uguale anche sotto i tetti e appiattisce la loggia: la toglie il velo del bagnato dove la mappa dei tetti nasconde il cielo.
- **Limiti:** i colori sono del giorno; alba e notte sono da regolare.

### Orizzonte a due colori
- **Che cosa fa:** Al tramonto accende solo il cielo attorno al sole e lascia azzurro quello dalla parte opposta.
- **Stato:** nel porto di prova. Approvato da Valerio il 28/12/2026; spento per le altre terre.
- **Dove sta:** `horizon_at()` in `assets/art/shaders/storybook_sky.gdshader`, voci `far_side`, `far_side_color` e `sky_light` nelle ore di `src/levels/narrows_porto/data/porto_luci.json`. PR 904.
- **Costo:** non misurato sul PC; nessuna lettura in più, solo poche operazioni per punto di cielo.
- **Fonte:** inventata qui, guardando foto di cieli veri.
- **Immagine:** [prima e dopo](../../production/qa/evidence/narrows-porto/tramonto-giorno-prima-dopo-2026-12-28.jpg)
- **Esito in breve:** il tramonto non è più viola e arancio dappertutto, e le ombre sono neutre
- **Problema:** una tinta unica colorava cielo, nebbia e pietra; la luce diffusa malva faceva viola le ombre.
- **Come funziona:** l'orizzonte passa da un colore all'altro secondo l'angolo dal sole. La luce diffusa è bruna e in quell'ora prende meno blu dal cielo.
- **Trappola:** una voce delle ore vale solo se c'è in tutte le ore: se manca in una delle due vicine, il ciclo la salta.
