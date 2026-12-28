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

### Gru a ruota mossa a piedi
- **Che cosa fa:** Wren cammina nella ruota e alza il carico; spinge il timone e gira tutta la gru dalla riva alla banchina.
- **Stato:** nel porto di prova.
- **Dove sta:** [codice](../../src/levels/narrows_porto/harbour_crane.gd), [modello](../../tools/blender/narrows_porto/gru_ruota.py). PR 910.
- **Costo:** cinque pezzi che si muovono, nessuna simulazione. Millisecondi da misurare sul PC.
- **Fonte:** gru a ruota medievali da porto; meccanica nostra.
- **Immagine:** [torre e gru](../../production/qa/evidence/narrows-porto/torre-gru-2026-12-28.jpg)
- **Come funziona:** la ruota non è un corpo fisico che rotola: chi cammina sta su tavole ferme, invisibili e curve, e la velocità dei suoi passi divisa per il raggio (2 m) fa girare la ruota disegnata. L'asse è il tamburo (0,19 m): un metro di passi alza il carico di 9 cm. Lei viene riportata ogni istante poco avanti al punto più basso, dove il suo peso farebbe davvero girare la ruota. Il carico è un pendolo smorzato; la fune scorre con la texture.
- **Regole:** un carico basso non passa il bordo della banchina, va prima alzato; a fine corsa la ruota si ferma e lei sale contro le tavole; la ruota vuota torna piano con l'apertura in basso.
- **Imparato:** una ruota con collisioni vere che girano sotto i piedi trascina e fa saltare chi ci cammina. La prova automatica fa il giro intero: alza dalla sabbia dove le barche restano in secca, esce, spinge, rientra, posa.
