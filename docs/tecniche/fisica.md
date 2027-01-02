# Fisica: corda, stoffa, galleggiamento, collisioni

Torna all'[indice di tutte le tecniche](../TECNICHE.md). Come si compila una scheda: [modello](../TECNICHE.md#modello-di-scheda).

### Motore fisico e movimento fluido
- **Che cosa fa:** Calcola urti, cadute e appoggi con Jolt e rende fluido il movimento fra un calcolo e l'altro.
- **Stato:** in gioco.
- **Dove sta:** `project.godot` (`3d/physics_engine`, `physics_interpolation`). PR non annotata.
- **Costo:** non misurato.
- **Fonte:** strumento di Godot ([Jolt](https://docs.godotengine.org/en/4.7/tutorials/physics/using_jolt_physics.html)).
- **Immagine:** [campo di prova](../../production/qa/evidence/physics/jolt_test_range.jpg)
- **Limiti:** dopo uno spostamento istantaneo l'interpolazione va azzerata. Alcune proprietà dei giunti non funzionano con Jolt ([ricerca](../ricerche/fisica/README.md)).

### Collisioni divise per gruppi
- **Che cosa fa:** Separa mondo, Wren, creature, colpi, oggetti da usare e telecamera, così ognuno urta solo ciò che gli serve.
- **Stato:** in gioco.
- **Dove sta:** `project.godot`, voci `3d_physics/layer_1` … `layer_8`. PR non annotata.
- **Costo:** non misurato.
- **Fonte:** funzione di Godot, gruppi decisi da noi.

### Mantelli con ossa a molla
- **Che cosa fa:** Fa oscillare mantelli e code delle giacche senza farli entrare in braccia e gambe.
- **Stato:** in gioco. Sui vestiti di oggi che hanno le ossa della stoffa.
- **Dove sta:** `src/gameplay/player/equipment/cloth_rig.gd`. PR non annotata.
- **Costo:** non misurato. Stima scritta nel codice: poche centinaia di operazioni per fotogramma.
- **Fonte:** adattata: `SpringBoneSimulator3D` di Godot.
- **Immagine:** [mantelline in movimento](../../production/qa/evidence/wren-cloth/01-mantelline-in-movimento.jpg)
- **Come funziona:** ogni mantello ha otto catene di ossa che si comportano come molle; quattro capsule invisibili seguono le braccia e respingono la stoffa.

### Stoffa simulata una volta sola
- **Che cosa fa:** Le pieghe di panni e stendardi si calcolano una volta sola in Blender e nel gioco si ripetono, sfasate fra loro.
- **Stato:** in gioco. Scelta da Valerio il 26/12/2026 sul video a tre (gioco di prima, Flow, simulazione).
- **Dove sta:** `assets/art/shaders/storybook_linen.gdshader`, `assets/art/cloth/`, `tools/blender/cloth/`. Scheda dalla PR 826.
- **Costo:** 1,3 MB su disco, 1,4 MB di memoria video per tutto il gioco (calcolati dal formato). Millisecondi sul PC da misurare.
- **Fonte:** inventata (la simulazione è quella di Blender).
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/vita-ambienti/panni-fermi-e-in-moto.jpg)
- **Esito in breve:** panni e stendardi con pieghe vere, mai uguali fra loro
- **Problema:** i panni si muovevano con due onde matematiche, tutti uguali, e per un errore di verso si spostavano alle mollette invece che all'orlo (E-182).
- **Come funziona:** Blender simula un lenzuolo e un drappo con brezza e con vento forte; lo spostamento di ogni punto finisce in quattro texture 3D minuscole in ciclo di 8 secondi. Lo shader le legge, le mescola secondo la raffica del momento e gira le normali, così la luce scorre sulle pieghe. Ogni panno parte da un punto diverso del ciclo.
- **Come si usa:** `KitCloth.wear_field(materiale, "sheet" | "banner")`; per rifare i campi `tools/blender/cloth/README.md`.
- **Limiti:** il panno non sente Wren che lo tocca e non sbatte contro i muri; un drappo contro il muro usa `wall`, che lo stacca soltanto verso fuori.

### Scale lisce per il corpo e gradini veri per i piedi
- **Che cosa fa:** Il corpo sale su un piano invisibile e i piedi si posano sui gradini.
- **Stato:** nel porto di prova. Usata nel porto di prova.
- **Dove sta:** [scena](../../src/levels/narrows_porto/narrows_porto.gd). PR 889.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Come funziona:** Scale con un piano liscio per il corpo e i gradini veri solo per i piedi (strato a parte letto da `FootPlanter`).
- **Esito:** Contro ogni alzata Wren rallentava e la salita era a scatti (circa 2,1 m/s); sul piano sale costante a 3,3 m/s e i tremolii misurati della telecamera passano da 5 a 0. Da valutare per le scale delle altre terre.

### Luce nelle stoffe
- **Che cosa fa:** Fa passare la luce attraverso tende, vele e panni.
- **Stato:** in prova. Sul ramo [`claude/project-thread-djgbvp`](https://github.com/Vale-P-95/GameStudio/tree/claude/project-thread-djgbvp/tools/art/sheet_light), spenta. Pronti i primi sette pezzi.
- **Dove sta:** Scheda dalla PR 760.
- **Costo:** Millisecondi **non misurati**.
- **Fonte:** adattata.
- **Esito in breve:** sette pezzi pronti
- **Problema:** tende, vele, stendardi e lanterne sono cartoni opachi.
- **Come funziona:** uno strumento separa la tela dal resto del modello, le dà pieghe e peso, e uno shader la fa attraversare dalla luce. I modelli di oggi non cambiano.
- **Come si usa:** `tools/art/sheet_light/bake_sheets.py`, con una ricetta per pezzo.
- **Limiti:** i controlli non vedono una piega brutta: ogni pezzo va guardato da due lati. La tela non urta sé stessa.

### Scafo che galleggia per colonne
- **Che cosa fa:** Una barca sale, rolla, beccheggia e si sposta secondo le onde, il suo peso, le cime, il fondo e chi sale a bordo.
- **Stato:** spenta. Barca sotto la gru del porto, con la marea (Y).
- **Dove sta:** `src/levels/narrows_porto/zone/floating_hull.gd`, `src/levels/narrows_porto/zone/tide_works.gd`, [mare vivo](../../design/levels/narrows/mare-vivo.md).
- **Costo:** 0,034 ms per passo nel cloud; sul PC **non misurato**.
- **Fonte:** adattata: spinta sulle parti immerse ([Kerner](https://gamedeveloper.com/programming/water-interaction-model-for-boats-in-video-games)); colonne al posto dei triangoli.
- **Problema:** la barca andava solo su e giù e le cime erano disegno.
- **Come funziona:** dieci colonne, due per fetta, messe a 1/√3 della mezza larghezza: così rollano come lo scafo intero. Ognuna spinge quanto l'acqua che sposta; la pendenza dell'onda e l'acqua che va e viene la portano; le cime tirano solo da tese; i piedi toccano la sabbia. La mappa del mare sotto le colonne si rilegge una per volta.
- **Limiti:** scafi piccoli ormeggiati; non imbarca acqua e non affonda; nessun urto con i muri, la tengono le cime.
- **Imparato:** la spinta va applicata a metà dell'acqua spostata, non sul fondo della colonna: sul fondo la barca si rovesciava con Wren a bordo. Con due cime dallo stesso lato le onde la portano sempre verso quel lato. Le forze orizzontali si calcolano sugli assi orizzontali, non su quelli inclinati dello scafo.

### Oggetti presi dal mare
- **Che cosa fa:** Botti, casse, assi, travi e sacchi galleggiano o affondano secondo peso e materiale, si urtano, vanno con onde e corrente e restano in secca.
- **Stato:** spenta. Nel porto sette oggetti, messi da `harbour_afloat.gd` ([dove e perché](../../design/levels/narrows/mare-vivo.md#che-cosa-galleggia-nel-porto-e-perché)).
- **Dove sta:** `src/levels/narrows_porto/water/` (`drifting_body.gd`, `sea_drift.gd`, `sea_stream.gd`), pesi in `data/galleggianti.json`, prove in `tests/integration/levels/test_sea_drift.gd`.
- **Costo:** circa 0,009 ms per oggetto sveglio a ogni passo nel cloud, senza gli urti; sul PC **non misurato**.
- **Fonte:** scritta da noi: spinta di Archimede a punti; corrente lungo la spiaggia da Longuet-Higgins (1970), a memoria.
- **Come funziona:** gli urti sono di Jolt, acqua e peso si calcolano a ogni passo. Una cassa a listelli si riempie e si abbassa. Al massimo 8 oggetti per volta, entro 22 m, hanno il calcolo intero; gli altri seguono solo le onde; ciò che è fermo dorme finché l'acqua non basta a muoverlo.
- **Cime e passaggi:** una cima tira solo da tesa, come una molla smorzata; nelle zone da tenere sgombre l'acqua allontana gli oggetti.
- **Limiti:** le onde di scia non spingono gli oggetti: le calcola la scheda video e il gioco non le rilegge. Il vento non li sposta.
- **Imparato:** la velocità per capire se un oggetto è fermo va letta prima di aggiungere il peso, o non dorme mai. Jolt addormenta anche da solo: va controllato `sleeping`, non solo il nostro stato. L'orologio del mare deve avanzare con la fisica e l'acqua va disegnata in ritardo come i corpi, o gli oggetti sembrano staccati dall'acqua. Su una spiaggia in pendenza una botte rotola per sempre senza l'attrito della sabbia. Chi segue solo le onde non urta niente: deve guardare avanti e restare fermo in secca, o attraversa pali e massi.

### Reti da pesca mosse dall'acqua
- **Che cosa fa:** Una rete a mollo o appesa ai pali si gonfia con le onde, segue la marea e si sposta quando Wren la tocca.
- **Stato:** spenta (`HarbourSea.alive`). Due reti nel porto: una a pali sulla spiaggia, una calata dalla cengia.
- **Dove sta:** `src/levels/narrows_porto/water/sea_net.gd`, `assets/art/shaders/harbour_net*.gdshader`, prove in `tests/integration/levels/test_sea_net.gd`.
- **Costo:** nel cloud circa 0,15 ms per rete a ogni passo, cioè 30 volte al secondo, più 0,005 ms per disegnarla; sul PC **non misurato**.
- **Fonte:** scritta da noi con un metodo noto: punti con memoria della posizione precedente (Verlet) e lunghezze corrette a ogni passo.
- **Come funziona:** 55 nodi calcolati 30 volte al secondo; lo shader fa passare una curva per i nodi e disegna maglie, cime, sugheri e piombi. Da lontano i fili coprono una parte del pixel invece di sparire. In secca e ferma, oppure oltre circa 35 m, non calcola niente.
- **Limiti:** non si impiglia, non si strappa e non urta gli oggetti. FSR 2 non conosce il movimento dei nodi: possibile scia leggera, da guardare sul PC.
- **Imparato:** i colori di sugheri e piombi vanno tenuti scuri: al sole del porto quelli scelti a occhio uscivano quasi bianchi.

### Acqua che spinge e sostiene Wren
- **Che cosa fa:** Più l'acqua è alta, più Wren va piano; le onde la spingono, la corrente la porta e dove non tocca galleggia.
- **Stato:** spenta (`HarbourSea.alive`).
- **Dove sta:** `src/levels/narrows_porto/water/wader_forces.gd`, `src/gameplay/player/player_water.gd`, `tests/unit/levels/test_wader_forces.gd`.
- **Costo:** circa 0,003 ms per passo nel cloud; sul PC **non misurato**.
- **Fonte:** scritta da noi: resistenza dell'acqua, peso tolto dai piedi, presa delle suole. Misure del corpo stimate.
- **Come funziona:** i piedi tengono quanto il peso che resta su di loro. Se l'onda spinge di più, Wren si sposta. La spinta resta separata dai suoi passi, così non la frena come se fosse sua.
- **Limiti:** in acqua alta non c'è un movimento di nuoto: resta la posa di chi è in aria.

### Galleggiamento degli oggetti
- **Che cosa fa:** Fa galleggiare casse, barche e tronchi secondo il loro peso, seguendo le onde.
- **Stato:** spenta. Scritta e coperta da un test, ma nessuna terra la usa.
- **Dove sta:** `src/levels/atmosphere/buoyancy.gd`, `tests/integration/player/test_buoyancy.gd`. PR non annotata.
- **Costo:** non misurato.
- **Fonte:** adattata: spinta di Archimede calcolata su alcuni punti ([ricerca](../ricerche/fisica/README.md)).
- **Come funziona:** ogni punto immerso spinge verso l'alto quanto l'acqua che sposta, quindi l'oggetto si raddrizza da solo.

### Corda a punti
- **Che cosa fa:** Farebbe muovere una corda tesa fra due pali con il vento e con chi la tocca.
- **Stato:** solo studiata.
- **Dove sta:** [ricerca sulla fisica](../ricerche/fisica/README.md), prova 3.
- **Costo:** non misurato.
- **Fonte:** metodo di Jakobsen, letto solo in riassunto.
- **Come funziona:** la corda è una fila di 16-24 punti; a ogni passo si rimettono alla distanza giusta, tre o quattro volte.
- **Limiti:** le corde del gioco di oggi ondeggiano soltanto ([scheda](vento.md#pezzi-del-kit-che-ondeggiano-per-scatole)).

### Gru a ruota mossa da una manovella
- **Che cosa fa:** Wren, in piedi accanto alla ruota, gira la manovella a due mani e alza o cala il carico; spinge il timone e gira tutta la gru dalla riva alla banchina.
- **Stato:** nel porto di prova.
- **Come funziona:** la manovella muove un pignone di 24 denti che ingrana sui 96 pioli della ruota grande: quattro giri di mano, un giro di ruota, e il tamburo da 19 cm avvolge la fune. Un nottolino su dodici denti regge il carico quando lascia la presa. Il gioco ha un numero solo, la fune fuori; tutto il resto ruota di conseguenza. Il corpo di Wren segue l'angolo della manovella, non il tempo, e le mani sono portate sull'impugnatura da due braccia calcolate (`HaftCarry`, posa `WORK`).
- **La fune (29/12, [primo piano](../../production/qa/evidence/narrows-porto/gru-fune-2026-12-29.jpg)):** un cavo solo (`CraneRope`). La coda è fissata all'asse con una cambretta, le spire stanno una accanto all'altra a elica, il cavo teso parte tangente dall'ultima spira, passa sulla puleggia e finisce nell'occhio del gancio. Tirando su, le spire crescono e il punto di distacco si sposta di lato, da 2 a 9 giri; con il carico a terra ne restano sempre almeno due. La trama della corda scorre senza salti da un tratto all'altro. Il cavo si scosta al massimo di 1,5 gradi dalla linea dritta: i due ritti dell'albero sono distanti 23 cm perché non li tocchi.
- **Dove posa il carico (29/12):** `ground_at()` dice che cosa c'è sotto il gancio a ogni angolo: fondo della stiva, orlo della barca, sabbia o tavolato. Con la cesta sotto l'orlo della barca o della banchina la gru non gira: prima si alza.
- **I suoni (29/12):** `CraneSounds` li conta sulla strada fatta, non sul tempo: uno scatto del nottolino per dente, un gemito dell'asse ogni 290 gradi di manovella, la corda ogni 42 cm, il perno ogni 24 gradi di giro, vimini e legno quando la cesta posa. Sotto carico i suoni sono più gravi. Usa file già del progetto.
- **Come si usa:** nodo `HarbourCrane`. Tasto interagisci per afferrare e per lasciare, avanti alza, indietro cala. Per un'altra macchina: `player.work.start()`, poi `player.work.hold(...)` a ogni passo con il punto e il verso della barra.
- **Dove sta:** [codice](../../src/levels/narrows_porto/harbour_crane.gd), [Wren al lavoro](../../src/gameplay/player/player_work.gd), [modello](../../tools/blender/narrows_porto/gru_ruota.py), [fune](../../src/levels/narrows_porto/crane_rope.gd), [suoni](../../src/levels/narrows_porto/crane_sounds.gd), prove `test_narrows_crane.gd` e `test_crane_rope.gd`. PR 910 e successiva.
- **Costo:** sei pezzi che si muovono, nessuna simulazione. Le spire sono al massimo 7.000 triangoli e spariscono oltre 22 m; mentre si gira si ricaricano circa 7 volte al secondo. Millisecondi da misurare sul PC.
- **Limiti:** le braccia arrivano a 45 cm dalla spalla: manovella da 25 cm di raggio e corpo girato di 30 gradi a sinistra, altrimenti la destra si stacca a metà giro. Il peso del carico non rallenta ancora la mano. Al timone manca il gesto delle mani.
- **Provato e scartato:** spire fisse nel modello, con il cavo teso infilato a metà del rotolo (Valerio, 28/12: «è sconnesso, non segue una logica»). Ruota mossa camminandoci dentro (Valerio, 28/12: «mica sono un criceto»): entrata scomoda, camera chiusa fra i raggi. La ruota resta come moltiplica, chiusa.
- **Fonte:** gru a ruota medievali da porto; ingranaggio a pioli dei mulini; meccanica nostra.
- **Immagine:** [gru a manovella](../../production/qa/evidence/narrows-porto/gru-manovella-2026-12-28.jpg)

