# Acqua e riva

Torna all'[indice di tutte le tecniche](../TECNICHE.md). Come si compila una scheda: [modello](../TECNICHE.md#modello-di-scheda).

### Onde del lago legate al vento
- **Che cosa fa:** Muove laghi e mari con tre onde che seguono il vento, e fa salire e scendere le barche ormeggiate.
- **Stato:** in gioco.
- **Dove sta:** `src/levels/atmosphere/water_waves.gd`, `src/levels/atmosphere/water_motion.gd`, `assets/art/shaders/storybook_water.gdshaderinc`. PR non annotata.
- **Costo:** non misurato.
- **Fonte:** adattata: onde di acqua profonda, con velocità che dipende dalla lunghezza ([fisica](../ricerche/fisica/README.md)).
- **Come funziona:** la stessa formula sta nell'immagine e nel codice, quindi le barche stanno davvero sulle onde. La superficie è una griglia fitta vicino alla telecamera e rada lontano. Vicino a riva l'onda si spegne.
- **Limiti:** nelle terre del gioco l'onda non gira verso la spiaggia e non si rompe: lo fa [Mare che conosce la riva](#mare-che-conosce-la-riva) nel porto nuovo.

### Cerchi nell'acqua sotto i passi
- **Che cosa fa:** Wren e le creature lasciano cerchi che si allargano dove camminano nell'acqua.
- **Stato:** in gioco.
- **Dove sta:** `src/vfx/water_ripple_field.gd`, `src/gameplay/player/water_wake.gd`. PR non annotata.
- **Costo:** non misurato.
- **Fonte:** nostra; scheda ricavata dal codice il 28/12/2026.
- **Immagine:** [cerchi sotto i passi](../../production/qa/evidence/vfx/03-cerchi-sotto-i-passi.jpg)
- **Come funziona:** gli anelli sono disegnati dallo shader dell'acqua, quindi piegano anche i riflessi. Wren ne fa partire uno ogni 0,9 metri. Quando sono troppi, il più vecchio lascia il posto.

### Cascate, arcobaleno e gorgo
- **Che cosa fa:** Fa scendere le cascate in fili che accelerano, con schiuma e arcobaleno, e gira il gorgo dello stretto.
- **Stato:** in gioco.
- **Dove sta:** `src/levels/dressing/waterfall.gd`, `assets/art/shaders/waterfall.gdshader`, `assets/art/shaders/rainbow.gdshader`, `assets/art/shaders/whirlpool.gdshader`. PR non annotata.
- **Costo:** non misurato.
- **Fonte:** nostra; scheda ricavata dal codice il 28/12/2026.

### Marea da due onde vere
- **Che cosa fa:** Fa salire e scendere il mare del porto con le ore, con maree vive e morte.
- **Stato:** spenta. È nel porto, ferma per ogni luce; si accende con Y o con `tide=1` finché Valerio non approva (D-141).
- **Dove sta:** `src/levels/narrows_porto/harbour_tide.gd` (quote e formula), `tide_keeper.gd` (chi muove il mare), `harbour_sea.gd` (`level`); prova grigia in `prototypes/maree/`.
- **Costo:** non misurato. Il livello è una formula; pesano onde e bagnato, che oggi valgono per un solo livello.
- **Fonte:** adattata: ampiezze di luna e sole del mareografo di Lymington ([tavole](https://coastalmonitoring.org/realtimedata/TidePredictions2026.pdf)).
- **Immagine:** [secca e piena nel porto](../../production/qa/evidence/narrows-porto/marea-nel-gioco-2027-01-02.jpg)
- **Come funziona:** due coseni, uno di 12,42 ore e uno di 12, sommati sull'ora assoluta: niente da salvare. Il livello è un solo valore globale degli shader, `sea_level`, scritto solo da `HarbourSea`: acqua, sabbia, bagnato e pioggia lo leggono tutti da lì. [Progetto e piano](../../design/levels/narrows/maree.md).
- **Limiti:** onde e velo bagnato sono ancora calcolati per il mare a -0,30: con la piena la spiaggia ha troppe righe di schiuma, con la secca la sabbia scoperta è subito asciutta.

### Distesa scoperta dalla bassa marea
- **Che cosa fa:** Mostra sabbia bagnata, pozze e rivoli dove il mare si è ritirato.
- **Stato:** in gioco. Alle Narrows di oggi, non nel porto nuovo.
- **Dove sta:** `src/levels/narrows/tide_flats.gd`, `assets/art/shaders/tide_flats.gdshader`. PR non annotata.
- **Costo:** non misurato.
- **Fonte:** nostra; scheda ricavata dal codice il 28/12/2026.

### Riva ferma e acqua limpida
- **Che cosa fa:** Tiene ferma la linea della riva, rende l'acqua bassa trasparente e scioglie il bordo sulla terra.
- **Stato:** in gioco. In tutte le terre (D-068).
- **Dove sta:** `storybook_water.gdshaderinc`, `storybook_brook.gdshader`, `water_motion.gd`; E-205, E-206, E-207. Scheda dalla PR 840.
- **Costo:** PC: millisecondi e memoria da misurare; la mappa pesa 64 KB.
- **Fonte:** inventata
- **Immagine:** [prima e dopo](../../production/qa/evidence/acqua/rive_riflessi_prima_dopo_2026-12-26.jpg)
- **Esito in breve:** la riva non avanza più di metri, il fondale si vede e il bordo si scioglie; costo sul PC da misurare
- **Problema:** le onde allagavano e asciugavano metri di riva piatta; il bordo era un taglio dritto lungo i triangoli del terreno; l'acqua era opaca già a una mano di profondità; il sole lasciava stelline.
- **Come funziona:** una mappa della profondità, calcolata al caricamento, spegne l'onda dove l'acqua è bassa, e le barche la leggono allo stesso modo. Lo shader misura l'acqua in verticale e non lungo lo sguardo, scioglie gli ultimi centimetri in una pellicola irregolare che lascia il terreno bagnato, e piega il fondale con le increspature. Dove si specchia una casa non si somma più il cielo. Il sole brilla sulle faccette delle onde. Sull'acqua aperta vista di sbieco le onde si inclinano verso chi guarda (`swell_lean`): danno indietro il cielo alto e non la foschia dell'orizzonte, quindi il lago resta scuro e la scia del sole si allunga e si spezza.
- **Come si usa:** `WaterMotion` fa tutto da solo; ogni terra regola `alpha_shallow`, `shore_fade` e `depth_fade` del suo materiale, i ruscelli `clearness`, il lago aperto `swell_lean` e `wave_strength`. Per vedere un cambio in pochi secondi: `tools/godot/water_bench.tscn -- <cartella> stillmere,narrows`; nella terra vera: `tools/godot/water_film.tscn`.
- **Misurato:** cloud, stesse inquadrature prima e dopo. PC: millisecondi e memoria da misurare; la mappa pesa 64 KB.
- **Limiti:** il fondale piegato c'è solo nell'acqua con lo specchio, che ha già la copia dello schermo. Solo Stillmere ha onde vere.

### Acqua senza copia dello schermo
- **Che cosa fa:** Fiumi e sorgenti senza specchio usano un'acqua più leggera, che non copia lo schermo.
- **Stato:** in gioco. (PR 727).
- **Dove sta:** `storybook_water.gdshaderinc`, `storybook_water_plain.gdshader`; E-160.
- **Costo:** non misurato.
- **Fonte:** adattata
- **Esito in breve:** fiumi, sorgenti e polle senza specchio non pagano più lo specchio
- **Problema:** basta che lo shader dell'acqua dichiari la lettura dello schermo perché il motore copi l'intero fotogramma prima di disegnare ciò che è trasparente, anche con lo specchio a zero.
- **Come funziona:** il corpo dello shader sta in un file comune; la versione senza specchio non dichiara la lettura dello schermo.
- **Come si usa:** `StorybookAtmosphere.drop_mirror(materiale)`. `Brook` lo fa da solo quando `mirror` è 0,3 o meno.
- **Misurato:** cloud: stesso aspetto. PC: non ancora misurato da solo.
- **Limiti:** se nella vista c'è un'altra acqua con lo specchio, la copia si fa lo stesso. La lettura della profondità resta.
- **Verdetto:** **Non ancora giudicabile:** stesso aspetto nel cloud, ma il guadagno non è mai stato misurato da solo sul PC.

### Torrente a pozze e salti
- **Che cosa fa:** Il torrente scende a gradini, con pozze ferme e salti fra massi veri.
- **Stato:** in gioco. A Cedar Deep (PR 727).
- **Dove sta:** `design/levels/cedar-deep/`, `src/levels/dressing/brook.gd` e `waterfall.gd`.
- **Costo:** PC, QHD, 25/12: cascata da 20,3 a 19,7 ms rispetto a prima.
- **Fonte:** adattata
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/acqua/cedar_deep_fiume_2.jpg)
- **Esito in breve:** il Cedar Run scende a gradini fra massi veri, come nelle tavole
- **Problema:** il Cedar Run era un nastro piatto; le tavole 100 e 103 mostrano pozze, soglie di pietra e salti.
- **Come funziona:** uno script scava il letto a gradini, posa massi e soglie dalla stessa lista che disegna la corrente, e mette una cascata vera dove il terreno scende. La schiuma sfuma dove tocca acqua e roccia (`soft_foot`); i massi non leggono le texture che non si vedono (`skip_unseen`).
- **Come si usa:** `design/levels/cedar-deep/gen_stream.py` e `gen_water.py`, poi `tools/blender/bake_flow_map.py cedar_run`.
- **Limiti:** gradoni e sponde prefabbricati sono stati provati e tolti; anche un settimo strato di ghiaia nel terreno, perché il limite è sei strati da 2048.
- **Provato: Gradoni e sponde prefabbricati nel torrente:** scartata. sembravano oggetti posati e costavano un cedro gigante.
- **Provato: Settimo strato di ghiaia nel terreno:** scartata. il terreno accetta al massimo sei strati da 2048: usciva a scacchi.

### Acqua sotto un villaggio
- **Che cosa fa:** Mette l'acqua del lago sotto le case su palafitte.
- **Stato:** in gioco. A Stillmere.
- **Dove sta:** `src/levels/stillmere/marsh_pools.gd`, chiave `pools.fens`. Scheda dalla PR 753.
- **Costo:** Nessuna texture in più. Millisecondi non misurati.
- **Fonte:** adattata.
- **Esito in breve:** palafitte con i piedi nell'acqua
- **Problema:** le palafitte stavano su un prato asciutto.
- **Come funziona:** `MarshPools` scava pozze basse nell'area del villaggio e lascia asciutti i punti elencati in `dry` (oggetti, reperti, strade, passi dei paesani). Il file dell'altezza non cambia.
- **Come si usa:** `python3 design/levels/stillmere/village_fen.py` dopo ogni spostamento nel borgo.
- **Limiti:** l'acqua resta sotto 0,4 m: si guada, non si nuota.

### Mare che conosce la riva
- **Che cosa fa:** Le onde sanno dov'è la riva: girano verso la spiaggia, si alzano, si rompono e bagnano la sabbia.
- **Stato:** nel porto di prova. Nel porto grigio di Narrows (PR 889). Le terre del gioco non cambiano.
- **Dove sta:** `src/levels/narrows_porto/harbour_sea.gd`, `assets/art/shaders/harbour_sea.gdshader`, `assets/art/shaders/harbour_waves.gdshaderinc`, `tools/blender/narrows_porto/mare.py`; prove `tests/unit/levels/test_harbour_light_and_sea.gd`. PR 889.
- **Costo:** Mappa 256 x 256 da 512 KB. L'acqua nuova intera, bagnato compreso, costa da 2,2 a 6,5 ms più di quella di prima; i riflessi da soli fino a 3,6 ms ([misure](../ricerche/alleggerimento/dati/prove-acqua-sabbia-2026-12-29.md), GTX 1660 Super, 2560 × 1440, 29/12/2026).
- **Fonte:** inventata qui, da fisica nota (equazione dell'iconale, conservazione dell'energia, rottura sul basso fondale). Fonti in `docs/ricerche/acqua-cielo-meteo/`.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/luce-e-mare-2026-12-27.jpg)
- **Esito in breve:** onde, schiuma e sabbia bagnata coerenti senza simulazioni; costo misurato
- **Problema:** le onde del gioco vicino a riva si spengono soltanto: nessuna gira verso la spiaggia, si alza, si rompe o bagna la sabbia.
- **Come funziona:** uno script calcola una volta sola, casella per casella, quando arriva l'onda lunga, quanto è alta, dove si rompe e quanto è fondo. Nel gioco basta leggere quella mappa: l'onda è `coseno(tempo - arrivo)`, quindi le creste si piegano da sole attorno agli scogli e verso la riva. La schiuma nasce dove l'onda si rompe e si consuma con il tempo passato dalla cresta, senza simulazioni. La sabbia legge la stessa mappa e sa da quanto è stata bagnata: scura e lucida, poi asciutta. Il colore viene dai metri d'acqua attraversati (il rosso si perde per primo), il riflesso dall'angolo.
- **Come si usa:** `python3 tools/blender/narrows_porto/mare.py` rifà la mappa quando cambia la pianta; nodo `HarbourSea`; chi deve bagnarsi include `harbour_waves.gdshaderinc` e riceve i valori da `HarbourSea.tell()`.
- **Limiti:** un solo verso dell'onda lunga; niente spruzzi in aria contro gli scogli; Wren non fa ancora cerchi in quest'acqua; la luce che danza sotto l'arco manca.
- **Imparato:** il fondale bagnato e lucido sotto l'acqua dà macchie verdi col sole basso: la pellicola lucida va tolta sotto il pelo del mare.

### Luci spezzate, riflessi e onde contro gli ostacoli nel mare del porto
- **Che cosa fa:** Spezza in scintille le luci sul mare, riflette le case e fa rimbalzare le onde su pali e muri.
- **Stato:** nel porto di prova. Nel porto grigio di Narrows, nelle vasche si confronta con l'acqua vera.
- **Dove sta:** `assets/art/shaders/harbour_sea.gdshader`, `src/levels/narrows_porto/harbour_sea.gd`, `tools/blender/narrows_porto/mare.py`. PR 897.
- **Costo:** 512 KB in più di memoria video. Millisecondi sul PC **non misurati**: più letture di texture per punto, e calcoli per ogni luce.
- **Fonte:** adattata (riflesso di Beckmann, mappa di distanze); la partenza dell'onda dalla parete a ogni cresta è nostra.
- **Immagine:** [prima e dopo](../../production/qa/evidence/narrows-porto/acqua-porto-prima-dopo-2026-12-28.jpg)
- **Esito in breve:** scia di scintille e cerchi attorno ai pali senza simulazioni; costo sul PC da misurare
- **Problema:** sole, luna e lanterne facevano una macchia tonda; i riflessi erano a schegge; le onde attraversavano pali e muri, con un filo bianco fisso attorno.
- **Come funziona:** funzione `light()` propria, che vede increspature più fini vicino all'occhio e una luce più larga lontano. Il raggio dei riflessi usa solo le onde ampie, e l'immagine sfuma con la distanza della cosa riflessa. Una seconda mappa (`porto_sponde.bin`, 512 x 512, un quarto di metro) dice quanto è lontana la parete più vicina: da lì ripartono onde corte e una schiuma breve.
- **Schiuma:** non più celle. Le linee dove un rumore fine cambia segno danno i filamenti; quattro letture lungo il verso della risacca li stirano mentre invecchiano; sul fronte un rotolo pieno. Il rumore riparte a ogni onda, quindi si legge con `textureGrad`, altrimenti si vede una riga sottile sulla giunta.
- **Pioggia, galleggianti, fondo:** cerchi a griglia (una goccia per casella, tre strati) entro 16 metri, oltre solo superficie più opaca; un oggetto portato con `carry()` sale con le onde e ne manda di sue; la rete di luce si allarga e si sfoca con la profondità.
- **Come si usa:** `mare.py` rifà anche questa mappa. `lapping` regola le onde contro gli ostacoli (0 le spegne), `ripple_strength` la scia delle luci.
- **Misurato:** 512 KB in più di memoria video. Millisecondi sul PC **non misurati**: più letture di texture per punto, e calcoli per ogni luce. La misura è pronta: `python tools/godot/harbour_water_bench.py GODOT CARTELLA` accende e spegne ogni parte, con Wren in scena.
- **Limiti:** la mappa copre 128 metri attorno alla banchina e vale solo per cose ferme; l'acqua si piega contro i pali ma la superficie non vi sale; fuori dallo schermo il riflesso è indovinato dal bordo dell'immagine; quattro galleggianti al massimo.
- **Imparato:** un tetto unico alla forza delle scintille brucia di bianco il sole lontano: lì i punti si fondono, e il tetto va abbassato con la distanza. Un colore misurato su un fondo neutro va ricontrollato nella scena vera.

### Riva che resta bagnata
- **Che cosa fa:** Sabbia, muri e pali restano bagnati dove è arrivata l'ultima onda e poi si asciugano.
- **Stato:** nel porto di prova. Nel porto grigio di Narrows e nelle vasche.
- **Dove sta:** `assets/art/shaders/harbour_shore.gdshaderinc`, `assets/art/shaders/harbour_wet_coat.gdshader`, `src/levels/narrows_porto/greybox.gdshader`. PR 897.
- **Costo:** Nessuna memoria in più. Da 1,8 a 5,9 ms secondo la vista: è la parte più cara dell'acqua nuova, da alleggerire a parità di immagine ([misure](../ricerche/alleggerimento/dati/prove-acqua-sabbia-2026-12-29.md), GTX 1660 Super, 2560 × 1440, 29/12/2026).
- **Fonte:** inventata qui, dall'idea di Valerio del bagnasciuga (28/12/2026).
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/riva-bagnata-2026-12-28.jpg)
- **Esito in breve:** sabbia, muri e pali si bagnano e si asciugano con l'onda vera, senza mappe da aggiornare; costo misurato
- **Problema:** il bagnato seguiva solo l'onda in corso, e la sabbia tornava asciutta in un attimo. Una mappa del bagnato da aggiornare a ogni fotogramma avrebbe voluto memoria e un passaggio in più.
- **Come funziona:** le onde del mare sono una formula, quindi ogni punto può calcolare da solo quando è uscito dall'acqua. Per le ultime quattro onde lo shader inverte la curva dell'onda, trova l'istante in cui l'acqua è scesa sotto quel punto e per quanto l'ha coperto. Chi è stato coperto meno si asciuga prima: per questo il bordo alto si asciuga per primo (4 secondi) e quello basso per ultimo (17). Ne escono tre valori: quanto è scuro, quanto è lucido (il lucido sparisce a metà dell'asciugatura) e la schiuma rimasta dove l'onda si è fermata.
- **Muri, pali, scogli:** stessa funzione, con uno schizzo diverso per ogni onda sopra la cresta. Sui pezzi già finiti si stende una mano d'acqua trasparente (`material_overlay`) che scurisce e luccica senza toccare i loro materiali: la mette `HarbourSea.wet()`, solo su ciò che l'acqua raggiunge.
- **Risalita e rimbalzo:** la risalita sulla spiaggia è passata da 6 a 13 cm di altezza, cioè 2-3 metri di sabbia. Contro un muro l'onda cresce fino al 60 per cento, perché quella che arriva e quella che torna si sommano: è scritto nella mappa da `mare.py` e non costa nulla mentre si gioca. Rallentare e alzarsi sul basso fondale c'era già, dalla stessa mappa.
- **Come si misura:** a 2560 × 1440 con scala 3D al 100%: grafica automatica, scala salvata e v-sync si mettono da parte, e se l'immagine esce più piccola il comando si ferma. Per il confronto scambia per qualche minuto i file dell'acqua, e li rimette anche se viene fermato (`--rimetti` dopo uno spegnimento). `--prova` arriva in fondo in fretta. **Trappola per ogni film:** con `--write-movie` Godot ignora `--resolution` e gira a 1152 × 648, la finestra del progetto; la dimensione va messa in `override.cfg`.
- **Come si usa:** `drying` (secondi in alto e in basso), `spray_up` (schizzo sui muri), `RISALITA` e `RIMBALZO` in `mare.py`.
- **Limiti:** vale solo per onde da formula; la pioggia e gli spruzzi di Wren non bagnano la sabbia; Wren esce dall'acqua asciutta.
- **Imparato:** un rumore a celle lascia sempre una rete, anche piegato e mescolato: fili bianchi e grumi, visti da vicino sulla sabbia vera, sembravano vermicelli disegnati. Il velo semitrasparente provato dopo, fatto di rumori mescolati, da vicino sembrava nebbia. Ora la schiuma è una pellicola bianca con fori rotondi di quattro grandezze (da 1,5 a 19 cm), calcolati nello shader senza texture: più la pellicola si assottiglia, più i fori si allargano, finché restano solo bollicine sciolte. Tutto ciò che la indebolisce (tempo, bordo alto, acqua ancora sopra) deve allargare i fori, non abbassare la trasparenza, altrimenti sfoca. Ogni fila di fori scorre di una quantità propria, o si vede la griglia. Il bordo alto del bagnato sfuma negli ultimi 3 cm di dislivello, altrimenti è una riga scura; e la schiuma comincia a posarsi 0,7 secondi prima che l'acqua se ne vada, altrimenti sul fronte si vede un taglio. Anche la schiuma dell'onda che sale aveva una riga dritta parallela alla riva: il disegno cambiava onda proprio sulla cresta, e poco prima veniva stirato in tratti diagonali. Il fronte deve appartenere già all'onda che arriva, con un disturbo morbido che lo divide in lobi. Un velo lucido su un muro in ombra riflette il cielo del tramonto e lo fa sembrare acceso: sui muri il lucido va quasi tolto.

### Riva del porto: marea, massi e alghe
- **Che cosa fa:** Disegna su muro, massi e sabbia le fasce lasciate dalla marea, con balani, licheni e alghe.
- **Stato:** nel porto di prova. Dall'angolo campione sotto lo scolo a tutta la riva.
- **Dove sta:** `tools/blender/narrows_porto_verde/`, `assets/art/environments/narrows_riva/`, `src/levels/narrows_porto/riva/`. PR 899.
- **Costo:** Cloud, inquadratura della tavola a 1280×720: 50 disegni e 1,27 milioni di triangoli con le ombre. Memoria delle texture 108 MB in BC7, calcolata dalle dimensioni. Millisecondi sul PC non misurati.
- **Fonte:** inventata, con massi e sabbia da scansioni CC0.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/angolo-marea-2026-12-28.jpg)
- **Esito in breve:** licheni, balani e pietra nera sulla stessa linea su muro, massi e sabbia, senza dipingere ogni pezzo
- **Problema:** scogli e muro dovevano sembrare bagnati dalla stessa marea, con alghe che pendono dalla pietra e non tappeti incollati.
- **Come funziona:** le fasce (licheni gialli, licheni neri, balani, alghe) si calcolano dalla quota nel mondo in un pezzo di shader condiviso. Balani e licheni stanno su un foglio che si ripete; il canale alfa dice a ognuno quando comparire, così non esistono mezzi gusci. Le fronde nascono in Blender da un punto della pietra, cadono per il loro peso e si fermano dove toccano. Le alghe hanno tre livelli, uno ogni 3 m di riva.
- **Come si usa:** [come si rifà](../../assets/art/environments/narrows_riva/README.md).
- **Misurato:** cloud, inquadratura della tavola a 1280×720: 50 disegni e 1,27 milioni di triangoli con le ombre. A 10 m e a 25 m il cambio delle alghe, fotografato dallo stesso punto con i due livelli, si vede appena. Memoria delle texture 108 MB in BC7, calcolata dalle dimensioni. Millisecondi sul PC non misurati.
- **Limiti:** la marea è ferma e le alghe non si muovono. Il cambio fra i livelli delle alghe è netto. Con le ombre di contatto accese (SSAO) il motore calcola questi materiali due volte: nel cloud il primo passaggio pesa più del disegno stesso (17 s contro 6,5). È la prima cosa da guardare nella misura sul PC.
- **Provato e scartato:** fronde disegnate come file di tondi (parevano salsicce: ora il contorno è un'unica forma), strisce con le facce al contrario (alghe nere), rumore fine sul banco di roccia (carta stropicciata), pietra da costruzione sul banco di roccia (sembrava gesso), macchie lette da un solo lato di sbieco (sulle facce inclinate diventavano strisce: ora si leggono dai tre lati).
- **Provato: Balani e licheni su un foglio con l'ordine di comparsa nel canale alfa:** in prova. la quantità cambia senza mai tagliare un guscio a metà.
- **Provato: Fronde posate una a una sulla pietra vera:** in prova. ogni alga parte dalla roccia, cade per peso e si appoggia.

### Passi in acqua letti dai piedi
- **Che cosa fa:** Ogni piede che rompe l'acqua alza gocce e un anello, più forti se corre.
- **Stato:** nel porto di prova. Usata nel porto di prova.
- **Dove sta:** [codice](../../src/vfx/wading_feet.gd). PR 889.
- **Costo:** Costo sul PC da misurare.
- **Fonte:** inventata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/passi-in-acqua-2026-12-27.jpg)
- **Come funziona:** Passi in acqua letti dai piedi: ogni piede che rompe la superficie lancia gocce e un anello nello shader del mare (`WadingFeet`, `WaterSplash`), con l'onda calcolata anche in gioco (`HarbourSwell`).
- **Esito:** Niente oggetti nuovi a ogni passo: due emettitori tengono 400 particelle. La forza segue la velocità del piede. Costo sul PC da misurare.

### Acqua viva
- **Che cosa fa:** Fa rispondere l'acqua a corpi e ostacoli, con onde che si propagano.
- **Stato:** in prova. (solo scena separata).
- **Dove sta:** `prototypes/atmosfera-viva/acqua/`. Scheda dalla PR 717.
- **Costo:** Millisecondi sul PC **non misurati** (stima 0,3-0,6 ms).
- **Fonte:** adattata.
- **Esito in breve:** funziona in una scena a parte; costo non misurato
- **Problema:** l'acqua del gioco ha tre onde da formula e cerchi disegnati: non reagisce davvero.
- **Come funziona:** la scheda grafica simula le onde in una finestra che segue il giocatore; rive e rocce le fanno rimbalzare, i corpi fanno scie, la schiuma nasce e viene trasportata.
- **Come si usa:** nodo `LivingWater`; vedi il README.
- **Misurato:** cloud: 5 controlli numerici superati. Millisecondi sul PC **non misurati** (stima 0,3-0,6 ms).
- **Limiti:** un solo livello d'acqua, niente cascate o fiumi in pendenza.

### Vasche dell'acqua
- **Che cosa fa:** Mette la nostra acqua sotto cieli fotografati, accanto a quella vera, per vedere che cosa non torna.
- **Stato:** strumento in uso. Come strumento di prova. Le prime correzioni trovate qui sono nel mare del porto (28/12/2026).
- **Dove sta:** `tools/godot/water_tanks/`. PR 897.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** adattata. L'idea delle vasche grigie affiancate viene da uno sviluppatore indipendente visto da Valerio (28/12/2026); nostri il cielo vero come luce e come riferimento, e l'unione in una fila sola.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/acqua-vasche-2026-12-28.jpg)
- **Esito in breve:** vero e gioco hanno la stessa luce, quindi ogni differenza è colpa dell'acqua
- **Problema:** nella scena del porto luce, sabbia, nebbia e colori si mescolano, e non si capisce se un difetto è dell'acqua o del resto.
- **Come funziona:** ogni vasca è un mondo separato (`SubViewport` con `own_world_3d`), con lo stesso shader del porto e una foto a 360 gradi scattata sull'acqua (Poly Haven, CC0). La foto illumina, fa da sfondo e, ritagliata con la stessa esposizione e la stessa resa filmica, è il riferimento.
- **Come si usa:** [README](../../tools/godot/water_tanks/README.md). Altri valori si provano dalla riga di comando, senza toccare lo shader.
- **Trovato:** con `murk` 0,75 (era 0,16), `body_color` (0,10; 0,16; 0,14) e `ripple_strength` 0,8 (era 0,42) spariscono il turchese da piscina e la macchia unica del sole. Elenco completo e correzioni: [confronto](../ricerche/acqua-cielo-meteo/confronto-vasche.md).
- **Limiti:** onde un po' ammorbidite nelle foto a 360 gradi; fondo grigio neutro, non la sabbia del porto; costo sul PC non misurato.

### Acqua a strati dipinti
- **Che cosa fa:** Acqua dipinta a pochi strati di schiuma, come nei disegni animati.
- **Stato:** scartata.
- **Dove sta:** [ricerche/video-youtube](../ricerche/video-youtube/README.md), secondo giro. Scheda dalla PR 763.
- **Costo:** non misurato.
- **Fonte:** trovata.
- **Esito in breve:** Valerio: l'acqua deve essere verosimile e realistica
- **Perché era stata proposta:** un video mostra l'acqua di Wind Waker, dipinta con pochi strati di schiuma, leggera per la scheda.
- **Perché no:** Valerio (25/12/2026): non gli piace, vuole acqua «verosimile e realistica, proseguendo ciò che stavamo già facendo». Mai provata nel gioco.
- **Che cosa si fa invece:** si prosegue con l'acqua di oggi (`storybook_water.gdshader`, `storybook_brook.gdshader`) e con [Acqua viva](#acqua-viva). Decisione D-068.

### Velo bagnato solo dove serve
- **Che cosa fa:** Il velo d'acqua sopra pietra e legno rinuncia subito ai punti asciutti, senza calcolarne le luci.
- **Stato:** nel porto di prova
- **Dove sta:** `assets/art/shaders/harbour_wet_coat.gdshader`.
- **Costo:** nessuno in più.
- **Fonte:** inventata.
- **Esito in breve:** immagine identica sul PC, guadagno piccolo
- **Problema:** il velo ridisegna per intero i pezzi vicini al mare, e anche dove aggiunge zero (asciutto, o sotto la superficie) calcola luci e riflessi.
- **Come funziona:** dove non c'è niente da scurire né da far brillare il punto viene scartato (`discard`) prima delle luci.
- **Come si usa:** niente da fare, è automatico.
- **Misurato:** PC (GTX 1660 Super, 2560 × 1440), 0 punti diversi in 18 viste, da fermo e in movimento; 0,03 ms in media, fino a 0,25 nella vista della torre ([misure](../ricerche/alleggerimento/dati/giro-2026-12-29-pomeriggio.md)). Cloud: 0 punti diversi.
- **Limiti:** il guadagno è vicino al rumore tranne dove si vede molto velo.
- **Verdetto:** **Buona, guadagno trascurabile:** PC, QHD, 0,03 ms in media (fino a 0,25), 0 punti diversi in 18 viste. Full HD non misurato.

### Velo bagnato solo su chi si può bagnare
- **Che cosa fa:** Il velo d'acqua non si stende più sui pezzi che stanno sopra l'onda più alta del loro punto di riva.
- **Stato:** scartata. Provata il 2/1/2027, non nel gioco.
- **Dove sta:** nel commit c476054d della PR 1109, poi annullato (`harbour_sea.gd`, `wet`).
- **Costo:** nessuno a schermo; un conto solo al caricamento.
- **Fonte:** nostra.
- **Esito in breve:** stessa immagine, nessun guadagno sul PC
- **Problema:** il velo ridisegna per intero i pezzi vicini al mare: 704, 5,33 milioni di triangoli a pieno dettaglio. La regola usava la stessa altezza, 1,4 m, ovunque, anche dove le onde sono basse.
- **Come funziona:** la mappa del mare dice quanto è alta l'onda in ogni metro. Lo shader non bagna niente sopra quell'altezza più lo spruzzo: i pezzi fermi che stanno tutti più su non ricevono il velo. Ciò che si muove (montacarichi, barche) lo tiene sempre.
- **Misurato:** cloud, mezzogiorno: pezzi con il velo da 704 a 564. Triangoli nella vista, calcolati: banchina da 3,07 a 2,94 milioni, spiaggia da 3,40 a 3,28, rupi e porta quasi uguali. PC, 2/1/2027, commit 38401804 e c476054d: immagini uguali; in QHD da 0 a 0,3 fps in più, entro il rumore. In Full HD la spiaggia al tramonto è scesa in tutti e tre i giri, da 72,0 a 70,2 fps, per una causa non trovata.
- **Limiti:** i pezzi tolti erano asciutti, e lì il velo si fermava già da solo prima dei conti pesanti.
- **Verdetto:** **Scartata:** nessun guadagno misurabile in QHD, codice in più da mantenere.

### Schiuma e bagnato senza calcoli che si buttano
- **Che cosa fa:** La schiuma e il bagnato lasciati dal mare (pietra, sabbia, grigio) saltano i conti che non arrivano nell'immagine.
- **Stato:** nel porto di prova
- **Dove sta:** `assets/art/shaders/harbour_shore.gdshaderinc` (`shore_at`, `shore_holes`, `shore_bubbles`).
- **Costo:** nessuno in più.
- **Fonte:** inventata.
- **Esito in breve:** immagine identica sul PC, guadagno piccolo
- **Problema:** sul PC il bagnato valeva 1,8-5,9 ms. Bolle e buchi lontani venivano disegnati e poi sostituiti dalla loro media, e sopra il punto più alto di ogni onda si provavano comunque le ultime quattro onde.
- **Come funziona:** chi è troppo lontano per vedere bolle e buchi prende subito la media; dove la schiuma è troppo sottile non si tagliano buchi e dove non ci sono bolle non si cercano; sopra l'altezza massima che un'onda può raggiungere in quel punto si esce subito.
- **Come si usa:** niente da fare, è automatico.
- **Misurato:** PC (GTX 1660 Super, 2560 × 1440), 0 punti diversi in 18 viste, da fermo e in movimento; 0,06 ms in media, fino a 0,29 ([misure](../ricerche/alleggerimento/dati/giro-2026-12-29-pomeriggio.md)). Nel cloud i colori coincidono solo con un sorteggio a numeri interi.
- **Limiti:** il guadagno è vicino al rumore in molte viste.
- **Verdetto:** **Buona, guadagno trascurabile:** PC, QHD, 0,06 ms in media (fino a 0,29), 0 punti diversi in 18 viste. Full HD non misurato.

### Getti e veli d'acqua che cade
- **Che cosa fa:** Fa cadere l'acqua da scoli, gronde e sorgenti come una corda trasparente che si assottiglia e si spezza, e la fa scorrere aderente alla pietra dove trabocca.
- **Stato:** nel porto di prova
- **Dove sta:** `tools/blender/narrows_porto_verde/acqua_cadente.py`, `acqua_cadente.glb` e gli shader `getto_acqua`, `velo_acqua`, `cerchi_acqua`, `spruzzi_acqua` in `assets/art/environments/narrows_riva/`; nodo `FallingWater`.
- **Costo:** circa 9.000 triangoli in tutto il porto e nessuna texture nuova. Millisecondi sul PC non misurati.
- **Fonte:** inventata, con la caduta calcolata dalla gravità.
- **Immagine:** [prima e dopo](../../production/qa/evidence/narrows-porto/acqua-cadente-2027-01-01.jpg)
- **Esito in breve:** getti e troppo pieno non sembrano più nastri; costo sul PC da misurare
- **Problema:** i getti erano strisce piatte bianche, e nella loggia un solido opaco con la luce cotta.
- **Come funziona:** il getto è un tubo tondo che segue la caduta vera e si stringe quando accelera. Nella UV c'è il tempo di caduta: lo shader segue la stessa acqua mentre scende, quindi le strozzature corrono alla velocità giusta. Dietro si vede lo sfondo piegato come da una lente. I veli sono stesi con raggi sulla pietra finita: la scuriscono e luccicano soltanto. Cerchi, bolle e goccioline stanno dove il getto arriva e si muovono nello shader, senza particelle.
- **Come si usa:** si aggiunge una chiamata a `getto`, `velo`, `cerchi`, `spruzzi` nello script e si riesporta: `python3 acqua_cadente.py USCITA.glb`.
- **Misurato:** cloud, 960 × 540, tre filmati da 36 fotogrammi, accanto a un video vero (Mixkit 51968, solo riferimento): stesse strozzature, orlo scuro e centro chiaro. PC: da misurare.
- **Limiti:** il getto legge lo schermo, quindi dove non c'è altra acqua con lo specchio si paga la copia del fotogramma (E-160). Un getto davanti a una vasca non vede l'acqua della vasca dietro di sé.
- **Provato e scartato:** getti troppo sottili (sparivano sul muro chiaro), gocce bianche e piene (parevano chicchi di riso), schiuma a punti (coriandoli), velo solo trasparente agli orti (non si vedeva: ora porta un po' d'aria, `velo_vasca`), increspature fitte e lucide sul velo (parevano lustrini), strozzature oltre 15 al secondo (a 30 fotogrammi sembrerebbero ferme).

### Segnali della marea: cesto sull'albero e tavola nel pozzo
- **Che cosa fa:** Dice a chi sta al guado se si passa, da lontano e senza scritte; nella casa della marea si legge il livello esatto.
- **Stato:** nel porto di prova
- **Dove sta:** `src/levels/narrows_porto/zone/tide_signs.gd`, posati da `narrows_town.gd` con i dati `segni_della_marea` di `cittadina_grigio.json`; prove in `test_narrows_town_high.gd`.
- **Costo:** tre oggetti che si muovono, nessun calcolo d'acqua. PC non misurato.
- **Fonte:** pozzo di calma con galleggiante ([NOAA](https://oceanservice.noaa.gov/education/tutorial_tides/tides10_oldmeasure.html)) e palle issate nei porti ([Irvine](https://irvineharbourside.org/places_pilothouse.php)); realizzazione nostra.
- **Esito in breve:** cesto e guado d'accordo a tutte e cinque le maree; aspetta il giudizio di Valerio
- **Problema:** la marea chiudeva il guado e lo si scopriva solo entrando in acqua.
- **Come funziona:** tutti e due leggono il livello fermo del mare. Il segno sta sulla fune del galleggiante, quindi sale con il mare, metro per metro. Il cesto si alza 25 cm prima che il guado si chiuda: la soglia la calcola `cittadina.py` dal fondo del guado.
- **Come si usa:** nessuna regolazione nella scena; se cambiano marea o guado si rilancia `cittadina.py scrivi`.
- **Misurato:** cloud, prove nel gioco.
- **Limiti:** segue il livello, non le onde. Il suono delle canne non c'è ancora.
- **Verdetto:** **Da giudicare.** Funziona nel grigio; manca il parere di Valerio.

### Zattera che sale e scende con la marea
- **Che cosa fa:** Fa da ascensore lento: con la bassa sta sul fondo, con l'alta porta Wren dove prima non arrivava.
- **Stato:** nel porto di prova
- **Dove sta:** `src/levels/narrows_porto/zone/tide_raft.gd`, posata da `narrows_town.gd` con i dati `zattere` di `cittadina_grigio.json`; prove in `test_narrows_town_tide.gd`.
- **Costo:** un corpo e sette travi; nessun calcolo d'acqua. PC non misurato.
- **Fonte:** inventata.
- **Esito in breve:** stessa grotta, due percorsi diversi secondo la marea; aspetta il giudizio di Valerio
- **Problema:** la marea apriva e chiudeva i passaggi, ma l'alta serviva solo a dire di no.
- **Come funziona:** il ponte sta al livello fermo del mare meno il pescaggio, mai sotto il fondo. Il ripiano si mette a quasi 3,6 m sopra il ponte con il mare di oggi e a meno di 3 con l'alta media: saltando e appendendosi Wren sale di circa 3,4 m. Sopra il ripiano servono quasi 2,5 m liberi, per la telecamera.
- **Come si usa:** una voce in `zattere` (punto, misure, gradi); chi mette un ripiano controlla la distanza dal ponte a tutte le maree e anche il salto di corsa dalla riva.
- **Misurato:** cloud, prove nel gioco: ripiano raggiunto con alta media e viva, fuori portata con bassa media e mare di oggi.
- **Limiti:** segue il livello, non le onde; non si inclina sotto il peso. Le barche del porto seguono la marea con un altro sistema (PR 1126).
- **Verdetto:** **Da giudicare.** Funziona nel grigio; manca il parere di Valerio.
