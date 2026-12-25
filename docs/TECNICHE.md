# Know-how: tecniche e strumenti Godot

Richiesto da Valerio il 24/12/2026. Qui si registra **come funziona** ogni tecnica o strumento nuovo. Gli errori e le correzioni restano in [ERRORI.md](ERRORI.md): qui si cita solo il numero (E-nn), senza ripeterne il contenuto.

## Quando si aggiorna

- **Chi crea, accende, spegne o scarta una tecnica o uno strumento aggiorna questa pagina nella stessa PR.** Si aggiunge la scheda e la riga nella tabella, oppure si cambia lo stato.
- Si riportano solo **misure fatte davvero**, con dove sono state fatte. Una stima si scrive come stima. Se non è stato misurato, si scrive "non misurato".
- Una tecnica scartata non si cancella: si scrive il perché, così nessuno la rifà.
- I dettagli lunghi (tabelle, fonti, confronti) stanno nei documenti di `docs/tech/`: qui si mette il collegamento.

## Modello di scheda

```markdown
### Nome
- **Stato:** in uso | spenta | in prova | scartata
- **Problema:** che cosa non andava.
- **Come funziona:** in parole semplici.
- **Come si usa:** interruttore o comando.
- **Misurato:** numero, dove (PC o cloud), data o PR. Altrimenti "non misurato".
- **Limiti:** che cosa non fa, che cosa può rompere.
- **Dove sta:** file, PR, documento.
```

**Gli stati.** *In uso*: agisce nel gioco, o lo strumento si usa. *Spenta*: il codice è in `main` ma non agisce. *In prova*: ancora in una PR aperta o in lavorazione. *Scartata*: provata e abbandonata.

**Le misure.** "PC" è il computer di Valerio (GTX 1660 Super). "Cloud" è il disegno fatto dal processore, senza scheda grafica: vale per confrontare le immagini e contare i triangoli, **non** per i millisecondi. Le regole di misura sono in [tech/misure-prestazioni.md](tech/misure-prestazioni.md).

## Indice (stato al 24/12/2026)

| Tecnica o strumento | A che serve | Stato |
|---|---|---|
| Ombra del sole con metà letture | fluidità | in uso |
| Dissolvenza in lontananza | niente oggetti che compaiono di colpo | in uso |
| Stesso punto di misura per i livelli di dettaglio | case che non spariscono | in uso |
| Effetti preparati in caricamento | niente scatto al primo effetto | in uso |
| Erba: ciuffi invisibili saltati e fili lontani coricati | fluidità | in uso |
| Terreno: un passaggio dove il suolo è uniforme | fluidità | in uso |
| Grafica automatica | fluidità su computer diversi | spenta |
| Memoria del suolo | fluidità nelle viste dall'alto | spenta |
| Terreno che sente chi passa | erba che reagisce ai corpi | spenta |
| Bordi pieni, colori su un quarto dei punti | fluidità in QHD | spenta |
| Fumo illuminato da sei lati | resa di fumo e polvere | spenta |
| Ombre di contatto | erba e oggetti che toccano terra | spenta |
| Impronte su neve e fango | tracce che restano e si seguono | spenta |
| Luce del cielo che sa che cosa la copre | ombre profonde e viola-blu, incavi scuri | spenta |
| Scelta pianta per pianta sulla scheda grafica ("setaccio") | fluidità | spenta |
| Superfici proprie di Stillmere | resa degli edifici | in uso |
| Studio di animazione da video | movimenti di Wren presi da un video | in prova |
| Appoggio e peso delle creature | piedi che toccano terra, corpo che anticipa le curve | nel gioco |
| Memoria della posa | carne con inerzia e muscoli | nel gioco, su nove creature |
| Passaggi per inerzia dei paesani | nessuno strappo tra un gesto e l'altro | nel gioco |
| Sonda del borgo | dove vanno i millisecondi | in uso |
| Mappa dei costi | dove vanno i millisecondi, parte per parte | in uso, non ancora misurata sul PC |
| Lente dei costi | oggetti più costosi e lavoro sprecato | in uso |
| Camminata anti pop-in (`popin_walk`) | scatti, lampi, comparse | in uso |
| Telecamera che prevede gli ostacoli | niente scatti, muri attraversati o Wren coperta | in uso |
| Collaudatore della telecamera (`check=camera`) | misura la telecamera in ogni ambiente | in uso |
| Collaudatore automatico | difetti di una terra, senza giocarla | in prova |
| Ombre d'orizzonte | ombre lunghe nelle vedute, meno ombre da disegnare | spenta |
| Ciuffi e conche nel prato | prato con forme, luce e ombra | spenta |
| Chiome come volumi | alberi con un lato in luce e uno in ombra | spenta |
| Regista del fotogramma | niente scatti da lavori pesanti | in prova |
| Lontananza in cartolina | fluidità nelle vedute | in prova |
| Kit dei contenitori (scrigni e nascondigli) | modelli animati dalle tavole, senza crediti | in uso (non ancora posati) |
| Acqua viva (onde simulate sulla scheda) | scie, pioggia, rimbalzi, schiuma che resta | in prova |
| Meteo vivo (una sola mappa del tempo) | nuvole, ombre, pioggia, pozzanghere e arcobaleno coerenti | in prova |
| Luce che attraversa i materiali | volume di chiome e prato; ghiaccio, tende e lanterne in prototipo | in prova |
| Rilievo vero delle superfici | pietre, terra, tetti e tronchi con spessore, contorno e ombre propri | in prova |
| Pennellate ancorate in lontananza | ciuffi in luce e in ombra lontano | scartata |
| Precisione di calcolo adattiva | fluidità | scartata |
| Altre prove di alleggerimento | fluidità | scartate |

## Tecniche nel gioco

### Ombra del sole con metà letture
- **Stato:** in uso in Pianure, Stillmere, Narrows e Floe. Le altre terre leggevano già 8 punti.
- **Problema:** il bordo morbido dell'ombra costa caro, perché ogni punto dello schermo legge la mappa delle ombre 16 volte.
- **Come funziona:** si legge 8 volte e si allarga la sfumatura (`sun_shadow_blur` da 1,6 a 2,4). Il bordo resta uguale.
- **Come si usa:** è già attiva. Si torna indietro rimettendo i due valori.
- **Misurato:** PC, QHD: da 0,6 a 1,4 ms in meno (PR 638 e 642). Cloud, 1080p: differenza media dell'immagine 0,14 su 255.
- **Limiti:** con 4 letture da vicino si vede la grana. In movimento lo sfarfallio è stato controllato solo nel cloud.
- **Dove sta:** PR 642; [tech/tecniche-nuove-rendering-2026-12.md](tech/tecniche-nuove-rendering-2026-12.md) §1.

### Dissolvenza in lontananza
- **Stato:** in uso.
- **Problema:** erba, rocce, cespugli, fiumi e pareti comparivano o sparivano a blocchi (E-62, E-70, E-71).
- **Come funziona:** Godot nasconde un gruppo di oggetti tutto insieme, misurando dal suo centro. `DrawDistance` tiene in vita il gruppo più a lungo e fa ritirare ogni cosa per conto suo, rimpicciolendola nello shader o sfumandola a puntini. I pezzi grandi restano finché il loro bordo più vicino è lontano abbastanza.
- **Come si usa:** agisce da sola. Per shader e oggetti nuovi valgono le regole di [tech/pop-in.md](tech/pop-in.md).
- **Misurato:** PC: fotogrammi oltre 20 ms da 26-39 a 1-2 a Stillmere e da 30-37 a 4-6 nelle Pianure, insieme al limite sulla creazione dell'erba (PR 462). Bambù che sfuma fra 90 e 109 m; comparse nel Floe da 185 a 8 punti dello schermo (PR 561).
- **Limiti:** uno shader nuovo che non include `far_fade.gdshaderinc` torna a far comparire le cose di colpo.
- **Dove sta:** `src/levels/dressing/draw_distance.gd`; test `tests/unit/levels/test_draw_distance.gd`.

### Stesso punto di misura per i livelli di dettaglio
- **Stato:** in uso.
- **Problema:** correndo verso una casa, per un istante non si disegnava (E-73).
- **Come funziona:** un oggetto ha più versioni, dettagliata da vicino e semplice da lontano. Ognuna misurava la distanza dal proprio centro. Ora hanno tutte lo stesso riquadro.
- **Come si usa:** `LodBounds.share(radice, parti)` quando si costruiscono i livelli.
- **Misurato:** 55 pezzi su 82 avevano centri diversi di oltre 2 cm (PR 486).
- **Limiti:** vale solo per chi lo chiama.
- **Dove sta:** `src/levels/dressing/lod_bounds.gd`.

### Effetti preparati in caricamento
- **Stato:** in uso.
- **Problema:** la prima volta che compare un effetto la scheda deve preparare il suo programma, e il gioco fa uno scatto.
- **Come funziona:** appena c'è una camera 3D, ogni effetto viene disegnato una volta dietro uno schermo nero.
- **Come si usa:** automatico. Un effetto creato a gioco avviato va aggiunto qui; il test elenca quelli attesi.
- **Misurato:** non ho trovato misure annotate.
- **Limiti:** copre solo gli effetti dell'elenco.
- **Dove sta:** `src/vfx/pipeline_warmup.gd`; test `tests/unit/vfx/test_pipeline_warmup.gd`.

### Erba: meno lavoro per ciò che non si vede
- **Stato:** in uso.
- **Problema:** l'erba pesa molto, anche per i ciuffi fuori dalla dissolvenza e per i fili lontani più sottili di un punto dello schermo.
- **Come funziona:** i ciuffi fuori dalle distanze non calcolano colori, vento e onde (tutte le terre). Nelle Pianure, fra 20 e 32 m, una parte dei fili si corica; le spighe restano.
- **Come si usa:** la seconda parte si regola con `thin_share` e `thin_over` (0 la spegne).
- **Misurato:** ciuffi saltati: 0,05% di punti diversi nell'immagine, millisecondi non misurati (PR 560). Fili coricati: nessuna misura annotata.
- **Limiti:** il guadagno in millisecondi non è noto.
- **Dove sta:** `assets/art/shaders/storybook_grass.gdshader`, `src/levels/dressing/grass_ring.gd`.

### Terreno: un passaggio dove il suolo è uniforme
- **Stato:** in uso.
- **Problema:** il plugin del terreno legge le texture quattro volte per punto, anche quando il risultato è identico.
- **Come funziona:** se i quattro angoli hanno lo stesso suolo, si legge una volta sola.
- **Come si usa:** automatico.
- **Misurato:** cloud: immagine uguale (differenza massima 1 su 255), il 63-76% del suolo prende la via breve. PC: da 0 a 0,5 ms (PR 619). La stima iniziale era 3 ms.
- **Limiti:** se il plugin cambia il suo shader, va ricontrollato.
- **Dove sta:** `src/levels/terrain_quality.gd`, PR 619.

### Superfici proprie di Stillmere
- **Stato:** in uso (PR 654).
- **Problema:** gli edifici di Stillmere usavano le texture del villaggio delle Pianure.
- **Come funziona:** un atlante 4K composto dalle superfici dipinte già esistenti, con la stessa disposizione, così nessun modello cambia.
- **Come si usa:** `tools/art/material_maker/surface_atlas.py`.
- **Misurato:** memoria video in più circa 45 MB.
- **Limiti:** confrontato con un render di Blender, non nel gioco.
- **Dove sta:** PR 654.

### Kit dei contenitori
- **Stato:** in uso come strumento; i modelli non sono ancora posati nelle terre.
- **Problema:** 56 contenitori con apertura propria, senza crediti e senza texture nuove.
- **Come funziona:** script Blender sopra i kit di armi e oggetti; parti con perno e passi di un'unica animazione `open` (o una forma che si trasforma), superfici 4K condivise. Ai materiali morbidi (intrecci, corde, stoffe) si abbassa la maschera degli spigoli, altrimenti lo shader li consuma e li sbiadisce.
- **Come si usa:** `tools/blender/containers/build.py`, poi `link_weapon_materials.py`; in gioco `ContainerModel.create(...)`.
- **Misurato:** cloud: fino a circa 54 mila triangoli a contenitore, 81 MB di GLB in tutto.
- **Limiti:** un solo livello di dettaglio; prestazioni sul PC non misurate.
- **Dove sta:** `assets/art/3d/props/containers/`.

## Tecniche pronte ma spente

### Grafica automatica
- **Stato:** spenta di default, finché Valerio non vede il confronto. Si accende dal menu Grafica.
- **Problema:** lo stesso gioco deve restare fluido su computer diversi.
- **Come funziona:** fa una prima scelta in base a scheda e schermo, poi guarda il tempo della scheda. Se è lenta abbassa a gradini la risoluzione del 3D e, per ultimo, la qualità. Se c'è margine risale. Sotto il 100% l'immagine si ricostruisce con FSR 1.
- **Come si usa:** menu Grafica, "Grafica automatica". Confronto sul PC: `tools/godot/graphics_compare.tscn`.
- **Misurato:** non misurata sul PC.
- **Limiti:** sotto il 100% l'immagine perde qualcosa; da controllare contorno, erba e foglie in movimento.
- **Dove sta:** `src/core/settings/auto_graphics.gd` e `auto_graphics_driver.gd`; [note di prova](../production/qa/evidence/grafica-automatica/README.md).

### Memoria del suolo
- **Stato:** spenta.
- **Problema:** il terreno rimescola a ogni fotogramma le stesse texture, che non cambiano mai.
- **Come funziona:** dipinge il suolo una volta, visto dall'alto, in tre anelli attorno alla camera, poi lo rilegge. Camminando dipinge solo le strisce nuove.
- **Come si usa:** nessuna scena la usa. Si prova con `tools/godot/rendering_ideas_probe.tscn`.
- **Misurato:** PC, QHD: 1,4-2,4 ms in meno nelle viste dall'alto, niente a piedi. Memoria video in più: circa 680-850 MB (PR 638).
- **Limiti:** in gioco si sta quasi sempre a piedi, dove l'erba copre il suolo. A Stillmere la memoria video è già quasi al limite.
- **Dove sta:** `src/rendering/ground_memory.gd` e `ground_memory_code.gd`; E-101; [tech](tech/tecniche-nuove-rendering-2026-12.md) §2.

### Terreno che sente chi passa
- **Stato:** spenta (`grass_feels_steps` è falso).
- **Problema:** Wren e le creature attraversano l'erba senza toccarla.
- **Come funziona:** una griglia di 40 m attorno alla camera, calcolata sulla scheda grafica. Dove passa un corpo l'erba si corica, resta calpestata, si rialza in una decina di secondi. I colpi d'ala la scuotono.
- **Come si usa:** `grass_feels_steps` sulla terra. Filmato e tempi: `tools/godot/touch_field_film.tscn`.
- **Misurato:** memoria prevista meno di 1 MB. Tempo sulla scheda **non ancora misurato** sul PC (la stima è sotto 0,2 ms).
- **Limiti:** non provata in uno scontro vero; fino a 16 corpi e 8 raffiche insieme.
- **Dove sta:** `src/rendering/touch_field.gd`, `touch_field.glsl`, `meadow_steps.gd` (PR 647); E-103.

### Bordi pieni, colori su un quarto dei punti
- **Stato:** spenta (in `main` dalla PR 661).
- **Problema:** in QHD quasi tutto il tempo cresce con il numero di punti da colorare.
- **Come funziona:** bordi e fili d'erba restano a piena risoluzione, i colori si calcolano su un quarto dei punti. L'immagine si ricompone usando anche i fotogrammi precedenti.
- **Come si usa:** si accende aggiungendo il nodo `SplitShading` sotto la vista della terra.
- **Misurato:** cloud, errore medio su 255 contro un'immagine di riferimento: 3,4-4,7, contro 2,6-3,2 del disegno normale e 5,0-6,3 dell'FSR 2 di Godot a parità di punti. Millisecondi **non ancora misurati** sul PC.
- **Limiti:** immagine più morbida; non provata con Wren e creature in movimento; non va sommata all'FSR 2.
- **Dove sta:** `src/rendering/split_shading*.gd` e `.glsl` (PR 661); [tech](tech/tecniche-nuove-rendering-2026-12.md) §8.

### Fumo illuminato da sei lati
- **Stato:** spenta: nessuna scena la usa.
- **Problema:** il fumo dei camini ha una luce finta e in controluce resta grigio; la nube di gas ignora le luci.
- **Come funziona:** due texture dicono quanta luce attraversa lo sbuffo da destra, sinistra, alto, basso, davanti e dietro. Lo shader le mescola secondo la posizione di ogni luce.
- **Come si usa:** `SixWaySmoke.chimney(misura)`, `.campfire()`, `.heavy_blow(raggio).burst(nodo, punto)`.
- **Misurato:** cloud: rende in controluce e al tramonto, di lato e dall'alto è quasi pari a oggi. Letture per punto: 2,0 in media contro 2,3 di oggi, su un'area del 44% più piccola. Millisecondi **non misurati**.
- **Limiti:** in controluce ogni sbuffo ha un bordo chiaro, troppo evidente nella polvere; non riceve ombra da case e alberi; non provato in una terra vera.
- **Dove sta:** `src/vfx/six_way_smoke.gd`, `assets/art/shaders/six_way_smoke.gdshader`; le texture si rifanno con `tools/vfx/make_six_way_smoke.py`; [tech](tech/tecniche-nuove-rendering-2026-12.md) §C.

### Ombre di contatto
- **Stato:** spenta: nessuno shader del gioco la legge.
- **Problema:** l'erba non sta nella mappa delle ombre, quindi non fa ombra e sembra appoggiata.
- **Come funziona:** prima dei colori un calcolo parte da ogni punto dello schermo e cerca verso il sole se qualcosa lo copre. Il risultato toglie solo la luce del sole: lampade, cielo e ciò che è già in ombra non cambiano.
- **Come si usa:** `effect.sun = sole; ContactShadows.apply(world_environment, effect)`, e gli shader devono includere `contact_shade.gdshaderinc`.
- **Misurato:** cloud: differenza 0 su muro in ombra, lampada e cielo; il prato si scurisce da 128 a 120 su 255. Millisecondi **non misurati**, stima 0,7-1,3 ms in QHD.
- **Limiti:** le ombre dei fili sottili sono tratteggiate e da vicino sfarfallano di più (da 2,8 a 7,4 nella prova a 720p, ombre in movimento comprese). Per stivali e sassi vicini il guadagno è minimo. Agisce solo su ciò che è a schermo.
- **Dove sta:** `src/rendering/contact_shadows.gd` e `.glsl`; prova `tools/godot/contact_shadows_shots.tscn`; [tech](tech/tecniche-nuove-rendering-2026-12.md) §6.

### Impronte su neve e fango
- **Stato:** spenta: il terreno del gioco non la legge ancora.
- **Problema:** neve e fango restano intatti dove si cammina, e una pista non si può seguire (I-128).
- **Come funziona:** ogni impronta sta in una lista con forma (stivale, zampa, zoccolo, solco), profondità ed età. Una mappa di 20 m attorno alla camera, 2 cm a punto, ridisegna solo i riquadri che cambiano. Tornando sul posto le impronte ci sono ancora, invecchiate.
- **Come si usa:** nodo `FootprintField`, poi `dress(materiale)`, `lit_by(sole)` e `stamp(...)` a ogni piede che tocca terra.
- **Misurato:** cloud: allontanandosi 60 m e tornando l'immagine è identica. Memoria 5,2 MB. Millisecondi **non misurati**, stima sotto 0,2 ms.
- **Limiti:** tracce deboli sulla neve a sole alto; svaniscono a circa 14 m davanti alla camera; non si salvano su disco; non ancora legate ai piedi animati; zoccolo e `follow()` mai guardati a schermo.
- **Dove sta:** `src/rendering/footprint_field.gd`, `.glsl`, `footprint_ground.gdshaderinc`; prova `tools/godot/footprint_shots.tscn`; [tech](tech/tecniche-nuove-rendering-2026-12.md) §B.

### Luce del cielo che sa che cosa la copre
- **Stato:** spenta. Resa approvata da Valerio il 24/12/2026; si accende se la misura sul PC rientra nei limiti (1080p sotto 16,7 ms; in QHD al massimo +0,8 ms, oppure comunque sotto 16,7 ms).
- **Problema:** la luce d'ambiente è un colore caldo uguale ovunque: sotto gronde, chiome e muri non c'è buio, e l'ombra ha la tinta del sole.
- **Come funziona:** dalla profondità dell'immagine si calcola, a metà risoluzione, quanto cielo è coperto attorno a ogni punto e quanta luce rimbalza dalle cose vicine. Il risultato va al motore al posto della sua occlusione, che resta spenta: vale per tutti i materiali senza toccarne gli shader. La luce d'ambiente vira al viola-blu ma tiene la forza decisa dall'ora e dal tempo.
- **Come si usa:** `SkyShade.apply(world_environment, SkyShade.new())`; con `null` si toglie. Manopole: `radius`, `power`, `sky_hue`, `sky_share`, `sky_fill`, `on_lights`, `bounce`.
- **Misurato:** cloud: camminando nel prato non sfarfalla più di oggi (6,8 su 255 con e senza; borgo non misurato), prato più scuro del 4% (rosso da 165 a 156 su 255 dopo la regolazione, prima 149). Di notte le ombre si approfondiscono senza perdere le finestre. Versione leggera, `SkyShade.new(1)`: a occhio uguale. Millisecondi **non misurati**, stima 1,4 ms in QHD; la mappa dei costi ha le righe "con luce del cielo coperta, giri 2" (piena) e "giri 1" (leggera).
- **Limiti:** vede solo ciò che è sullo schermo; il prato perde un poco d'oro; negli interni si fa da parte, perché le stanze hanno già la loro luce e la loro occlusione; provata in Hollow Plains, e in Cedar Deep senza le texture del suolo; non provata con il disegno su filo separato.
- **Dove sta:** `src/rendering/sky_shade.gd` e `.glsl`; [tech](tech/tecniche-nuove-rendering-2026-12.md) §9.

### Ombre d'orizzonte
- **Stato:** spenta, solo Hollow Plains. Si accende se la misura sul PC la conferma.
- **Problema:** oltre l'ombra di Godot gli oggetti sembrano appoggiati sul nulla, e disegnare ombre lontane costa caro.
- **Come funziona:** la terra vista dall'alto diventa una mappa di altezze (suolo, case, chiome con la loro base). Un calcolo sulla scheda segue da ogni punto due raggi, al bordo alto e al bordo basso del sole: fra i due c'è la penombra. Entro 40-51 m resta l'ombra di Godot, oltre subentra la mappa. Si rifà solo quando il sole si sposta, a strisce, e sfuma dalla vecchia alla nuova. Gli shader si modificano in memoria, senza toccare i file.
- **Come si usa:** `-- --horizon-shadows` all'avvio, `true` nella riga di `hollow_plains_world.gd`, oppure `set_enabled(true)` durante il gioco.
- **Misurato:** cloud, alle 7: chiamate di disegno delle ombre all'arrivo da 1881 a 399, dall'alto da 782 a 21; triangoli nelle ombre da 1,18 milioni a 395 mila e da 631 a 114 mila. Millisecondi sul PC **non misurati**.
- **Limiti:** celle da 1,5 m, quindi vicino alle case le ombre di alberi affiancati possono fondersi; i materiali standard di Godot e le mesa non la ricevono; ombre brune come quelle di oggi, non viola.
- **Dove sta:** `src/rendering/horizon_*`; misura `tools/godot/shade_compare.tscn`; [confronti](../production/qa/evidence/ombre-e-volume/README.md); [ricerche](ricerche/ombre/README.md).

### Ciuffi e conche nel prato
- **Stato:** spenta, solo Hollow Plains. **Alternativa** alla parte prato di "Luce che attraversa i materiali": se quella è accesa, questa non parte.
- **Problema:** l'erba è un tappeto alto uguale, con la stessa luce alla radice e in punta.
- **Come funziona:** un solo campo di altezze attorno a chi guarda decide quanto cresce ogni ciuffo e ferma il sole lungo il suo raggio. La luce non viene tolta ma spostata: misurata contro la media di pochi metri attorno, va sulle cime e lascia viola le conche. Vicino a strade e case l'erba tiene l'altezza di oggi.
- **Come si usa:** `-- --meadow-shade`, `true` nella riga di `hollow_plains_world.gd`, oppure `set_enabled(true)`. Manopole: `shape`, `turn`, `splay`, `violet`, `ground_shade`.
- **Misurato:** cloud, camminando a passi di 6 cm senza anti-sfarfallio nel tempo: differenza fra un fotogramma e l'altro 25,1 su 255 contro 22,4 di oggi (+12%). Quando la mappa si sposta con chi cammina, entro 25 m la luce non cambia affatto e la sua media al massimo dello 0,3%: nessun salto. Millisecondi sul PC **non misurati**.
- **Limiti:** a mezzogiorno si vede poco; in campo aperto l'erba più alta può coprire oggetti piccoli e creature.
- **Dove sta:** `src/rendering/meadow_shade*`; prova in movimento `tools/godot/meadow_walk_check.tscn`; [confronti](../production/qa/evidence/ombre-e-volume/README.md).

### Chiome come volumi
- **Stato:** spenta, solo Hollow Plains. **Alternativa** alla parte chiome di "Luce che attraversa i materiali": se quella è accesa, questa non trova foglie da vestire.
- **Problema:** le chiome sono un blocco di un solo verde.
- **Come funziona:** per ogni foglia si calcola una volta quante foglie ha attorno in sei direzioni, e il numero sta in otto byte del vertice. Il sole si spegne attraversandole: lato chiaro, lato freddo, solchi scuri. Vale per tutti i livelli di dettaglio e non legge texture in più. Il calcolo si fa all'accensione, quindi un albero nuovo non va preparato.
- **Come si usa:** `-- --canopy-volume`, `true` nella riga di `hollow_plains_world.gd`, oppure `set_enabled(true)`. Manopola: `density`.
- **Misurato:** cloud: accensione 0,67 s, circa 0,4 MB più la copia delle mesh. Millisecondi sul PC **non misurati**.
- **Limiti:** veste solo gli alberi presenti all'accensione; al tramonto il lato in ombra è quasi una tinta sola.
- **Dove sta:** `src/rendering/canopy_*`; [confronti](../production/qa/evidence/ombre-e-volume/README.md).

## Tecniche in prova

### Scelta pianta per pianta sulla scheda grafica ("setaccio")
- **Stato:** spento (in `main` dalla PR 669). Entra solo con almeno 1 ms in meno sul PC, senza picchi peggiori e dopo che Valerio ha visto il confronto.
- **Problema:** Godot sceglie cosa disegnare a celle di piante, quindi disegna anche ciò che è fuori vista, nascosto o troppo fine.
- **Come funziona:** la scheda grafica controlla ogni pianta e ogni sasso e disegna solo quelli che servono, con il dettaglio giusto. Alberi e cespugli tengono il dettaglio di oggi, perché cambiandolo perdono rami (E-105).
- **Come si usa:** nessun livello lo usa. Prova sul PC: `tools/godot/instance_sieve_probe.tscn -- <terra> <viste> <cartella>`, lanciata con `tools/godot/model_lab/godot_forward.sh`.
- **Misurato:** cloud, conteggi: triangoli in meno dal 21% al 58% (borgo delle Pianure da 7,0 a 2,9 milioni); al cantiere di Cedar Deep chiamate di disegno da 3665 a 1481. Millisecondi **non misurati**.
- **Limiti:** non tocca ombre, collisioni, erba ad anelli e pezzi dei kit. Più memoria video (circa 50 MB nella prima prova sulle Pianure). Dopo una svolta secca un oggetto può comparire con un fotogramma di ritardo.
- **Dove sta:** `src/rendering/instance_sieve.gd` e `.glsl`, `far_depth.gd`; [tech/setaccio-istanze.md](tech/setaccio-istanze.md).

## Tecniche in prova

### Studio di animazione da video
- **Stato:** in prova (PR 687 aperta).
- **Problema:** i movimenti ricavati da un video hanno buchi, tremolio, piedi che scivolano e parti che la camera non ha visto.
- **Come funziona:** un modello 3D (GEM-X) ricava il corpo, MediaPipe le dita e dice che cosa si è visto davvero. Ogni articolazione ha una confidenza: sotto 0,5 è "non misurata". Poi si pulisce in ordine: buchi, scatti, chiusura del ciclo, filtro dove il moto è lento, limiti delle articolazioni, terreno, peso, piedi. Infine si riporta sullo scheletro di Wren.
- **Come si usa:** `tools/mocap/studio/` e il pannello di confronto `tools/godot/anim_studio/` (README sul ramo della PR).
- **Trappola nota:** un video a 24 fps portato a 30 ripetendo un fotogramma fa pulsare il movimento ogni 5. Si passano solo i fotogrammi veri e si ricampiona a 30; di ogni clip si controlla il ritmo, non solo le pose (E-106, sul ramo della PR 687).
- **Regole del video:** camera fissa, una persona, fondo liscio, abiti aderenti, figura intera.
- **Misurato:** nelle prove 2D e 3D differiscono sugli arti di 8-26 gradi (mediana): la profondità da una sola camera è debole.
- **Limiti:** un controllo che non si può misurare non conta come superato. Nel gioco entrano solo le animazioni.
- **Licenze e tecniche complete:** `docs/tech/studio-animazione-licenze.md` (PR 687). Le clip vanno dichiarate nel modulo IA di Steam.

### Regista del fotogramma
- **Stato:** in prova (prototipo separato, non agganciato al gioco).
- **Problema:** istanziare e costruire tutto insieme dà scatti.
- **Come funziona:** i lavori diventano passi piccoli, eseguiti entro il tempo che resta.
- **Come si usa:** progetto Godot autonomo, comandi nel suo README.
- **Misurato:** cloud, resto del gioco simulato: fotogrammi oltre 16,7 ms da 229 a 2. Millisecondi sul PC non misurati.
- **Limiti:** non accorcia un passo grosso; l'anticipo sul movimento non ha dato vantaggi.
- **Verdetto per ora (25/12/2026):** non si aggancia. Nelle misure esistenti nessuno scatto del gioco viene dal creare oggetti mentre si gioca; l'erba ha già il suo limite di 3 ms. Da riaprire se `popin_walk bench` sul PC mostra picchi con `process_ms` alto e nodi nuovi.
- **Dove sta:** [prototypes/grafica-nuova/regista-fotogramma](../prototypes/grafica-nuova/regista-fotogramma/README.md).

### Lontananza in cartolina
- **Stato:** in prova (prototipo separato, non agganciato al gioco).
- **Problema:** nelle vedute molto lavoro sta lontano e cambia poco.
- **Come funziona:** il lontano si disegna di rado in una cache e si ricompone con la parallasse.
- **Come si usa:** progetto Godot autonomo, comandi nel suo README.
- **Misurato:** cloud: draw da circa 500 a 100 da fermi. Millisecondi sul PC non misurati.
- **Limiti:** si rompe dall'alto; guadagno gonfiato dalla scena di prova.
- **Dove sta:** [prototypes/grafica-nuova/lontananza-in-cartolina](../prototypes/grafica-nuova/lontananza-in-cartolina/README.md).

### Acqua viva
- **Stato:** in prova (solo scena separata).
- **Problema:** l'acqua del gioco ha tre onde da formula e cerchi disegnati: non reagisce davvero.
- **Come funziona:** la scheda grafica simula le onde in una finestra che segue il giocatore; rive e rocce le fanno rimbalzare, i corpi fanno scie, la schiuma nasce e viene trasportata.
- **Come si usa:** nodo `LivingWater`; vedi il README.
- **Misurato:** cloud: 5 controlli numerici superati. Millisecondi sul PC **non misurati** (stima 0,3-0,6 ms).
- **Limiti:** un solo livello d'acqua, niente cascate o fiumi in pendenza.
- **Dove sta:** `prototypes/atmosfera-viva/acqua/`.

### Meteo vivo
- **Stato:** in prova (solo scena separata).
- **Problema:** nuvole, ombre e pioggia sono indipendenti: piove ovunque con qualunque cielo.
- **Come funziona:** una mappa del tempo di 4 km simulata sulla scheda grafica dice dove sono le nubi; cielo, ombre, cortine di pioggia, suolo bagnato, pozzanghere e arcobaleno leggono quella.
- **Come si usa:** nodo `WeatherField`, con comandi per le scene di storia; vedi il README.
- **Misurato:** cloud: 7 controlli superati; nella scena di prova pesa quasi quanto il resto. Millisecondi sul PC **non misurati**, probabilmente oltre 0,8 ms.
- **Limiti:** la mappa si ripete ogni 4 km; pioggia anche sotto i tetti; bordi delle nubi da rifinire.
- **Dove sta:** `prototypes/atmosfera-viva/meteo/`, ricerche in `docs/ricerche/acqua-cielo-meteo/`.

### Luce che attraversa i materiali
- **Stato:** in prova. Chiome e prato sono pronti in `src/`, spenti. Ghiaccio, tende, lanterne, pelo e neve sono solo prototipi.
- **Problema:** la luce si ferma alla superficie. Le chiome sono un blocco unico, l'erba è chiara fino alla radice, il ghiaccio brilla anche al buio, tende e lanterne sono cartoni opachi.
- **Come funziona:** per ogni punto quattro numeri dicono quanta materia c'è fra lui e l'aria aperta, in ogni direzione. Dal sole si ricava quanta luce arriva e con che colore, calcolato dalla materia e non scelto a mano (Kubelka-Munk per i fogli sottili, assorbimento per ghiaccio e corpi spessi). Ogni modello di albero porta un piccolo volume; il prato usa una formula e una mappa di dove cresce l'erba, fatta al caricamento.
- **Come si usa:** aggiungere `-- light-in-matter` all'avvio, oppure `LightInMatter.use(true)` prima di caricare una terra. Un albero nuovo si prepara con `tools/art/crown_light/bake_crowns.py`; senza, tiene l'aspetto di oggi. Confronti: `tools/godot/light_in_matter_shots.tscn`.
- **Misurato:** cloud: nelle Pianure la luminosità media resta entro il 2% di oggi di giorno, con masse di foglie in luce e in ombra e steli scuri alla base ([prima e dopo](../production/qa/evidence/luce-nei-materiali/pianure-prima-e-dopo.jpg)). Chiome: 237 operazioni per punto contro 256, ma 718 per vertice contro 230. Erba: 2236 per punto contro 2185, circa 1620 per vertice contro 1219. Suolo: 7006 contro 6859. Memoria: al massimo 66 KB per modello di albero, 2,4 MB per la mappa del prato. Millisecondi e memoria video sul PC **non misurati**.
- **Limiti:** il guadagno è netto da vicino e a mezzogiorno, piccolo da lontano e sulle querce verdi con il sole dietro. L'erba sfarfalla un po' di più (55-70% in più sui dettagli fini). Di giorno le lampade non illuminano le chiome. Canne, felci e fiori restano come oggi.
- **Scartati per strada:** pelle e capelli di Wren, piume, membrane delle ali: nessun guadagno visibile. Il ghiaccio perde ancora contro oggi al crepuscolo.
- **Dove sta:** `src/rendering/light_in_matter.gd`, `src/rendering/crown_field.gd`, `src/levels/dressing/meadow_map.gd`, `assets/art/shaders/crown_*` e `meadow_*`, `prototypes/luce-nei-materiali/`, ricerche in `docs/ricerche/luce-nei-materiali/`.

### Rilievo vero delle superfici
- **Stato:** suolo pronto in `src/`, ma nessuna terra lo accende; mura, muretti a secco e fontana delle Pianure **in gioco**; edifici e tronchi solo prototipi.
- **Problema:** terra, selciati, tetti e tronchi sono piatti con una normal map: niente spessore, niente contorno.
- **Come funziona:** un anello di triangoli fitti (1,6 cm ai piedi) segue Wren e si sposta con l'altezza delle texture del suolo; il dettaglio più fine lo trova una ricerca corta nel pixel; orizzonti precalcolati dicono dove il rilievo si fa ombra da solo. Il terreno liscio si apre sotto l'anello con un foro quadrato. Pezzi nuovi: mesh scolpite dalla mappa di altezza. Muri già fatti: ogni pietra ritagliata a tagli piani e UV ricotte ([prova](../prototypes/rilievo-vero/rocce/README.md)), a pari triangoli.
- **Come si usa:** `tools/relief/bake_ground_relief.py` cuoce orizzonti e altezze di una terra; poi `GroundRelief.apply(terreno, sole, strati)` dopo `paint_storybook`, `follow(posizione)` a ogni fotogramma, `lift_at(punto)` per gli oggetti posati. I piedi si adattano da soli: `FootPlanter` (Wren) e `CreatureFooting` (creature) chiedono la quota a `DrawnGround`, che risponde solo se il raggio ha toccato quel terreno. Un `FootprintField` deve vestire anche `material()`. Vuole altezze vere nell'alfa del colore (1 = sporgente): la luminanza del dipinto non basta. Lastre e selciati senza rotazione anti-ripetizione, altrimenti le pietre si tagliano.
- **Misurato:** cloud: selciato, strada e greto delle Pianure cambiano a colpo d'occhio ([prima e dopo](../production/qa/evidence/rilievo-suolo/prima-e-dopo.jpg)); 88 mila triangoli; 3,3 MB di memoria video per cinque strati; `lift_at` 0,002-0,015 ms (prima 0,03-0,04 sulla stessa macchina) e combacia con la forma disegnata. Piedi di Wren con le clip vere: punti sepolti da 0,5-2,4 a 0,1-1,1 cm (95° percentile), 0,01-0,05 ms in più per tick. Millisecondi sul PC **non misurati**: la prova è pronta in `tools/godot/ground_relief_bench.gd`. La prima versione era stimata 3-5 ms in QHD; questa sceglie le texture prima di leggerle e non rifà i conti del terreno.
- **Limiti:** sui pendii ripidi si spegne da solo; erba, abitanti e fisica stanno ancora sul suolo liscio (fino a 10 cm nei solchi); Wren è [provato nel gioco](../production/qa/evidence/rilievo-suolo/piedi-di-wren.jpg), fra le creature solo Tarantasio e solo coi numeri. Oltre i 30 m manca la seconda scala delle texture; si fondono due strati per punto, non di più. Quando l'anello si sposta di 10 cm a telecamera ferma cambia lo 0,3% dei pixel del selciato, lo 0,03% in modo netto: punti isolati sul bordo delle pietre. In corsa i tremolii sono 0,29-0,33% dei punti contro 0,25-0,28% del suolo di oggi, dall'alto 0,19 contro 0,10. Muri ritagliati: bene mura, muretti a secco e fontana ([nel gioco](../production/qa/evidence/rilievo-suolo/muri-prima-e-dopo.jpg)); i muri di sostegno perdono carattere e vanno lasciati. Mura, muretti a secco e fontana delle Pianure sono già in gioco così.
- **Scartati per strada:** mappe di coni (12-16% di letture in più), tessellazione di Terrain3D (arrotonda i sassi, più triangoli), ritaglio del contorno sui tronchi del gioco (scopre il guscio dell'inchiostro).
- **Strati definitivi delle Pianure:** cotti con `tools/relief/lands/hollow_plains.json` in `assets/art/environments/ground/hollow_plains/hollow_plains_relief.tres` (4,0 MB di memoria video per sei strati). Profondità scelte a schermo: paglia 5 cm, sentiero 4, ghiaia 7, solchi 12, selciato 5,5, argilla 7 ([prima e dopo](../production/qa/evidence/rilievo-suolo/strati-definitivi-prima-e-dopo.jpg)). Sui pendii il rilievo arriva fin dove la terra smette di prendere le texture dall'alto (`side_view`: 44 gradi nelle Pianure, 33 altrove).
- **Dove sta:** `src/rendering/ground_relief*`, `tools/relief/`, `prototypes/rilievo-vero/`; [ricerche](ricerche/rilievo-superfici/README.md).

## Strumenti per misurare e controllare

### Sonda del borgo
- **Stato:** in uso.
- **Problema:** non si sapeva quale parte pesasse, e si ottimizzava a caso (E-74).
- **Come funziona:** misura una vista intera, poi spegne una parte alla volta. La differenza è il costo di quella parte.
- **Come si usa:** `godot --path . --resolution 1920x1080 res://tools/godot/village_probe.tscn -- <uscita.json>` sul PC.
- **Misurato:** nelle viste alte del borgo il terreno costa 5-6 ms in 1080p.
- **Limiti:** solo le due viste alte delle Pianure; nel cloud i numeri non valgono.
- **Dove sta:** `tools/godot/village_probe.gd` (PR 578).

### Mappa dei costi
- **Stato:** in uso; la prima corsa sul PC è in coda.
- **Problema:** serve la stessa misura per ogni terra e per ogni passata del motore.
- **Come funziona:** disegna ogni vista intera e senza una parte alla volta, e legge il profilo del motore.
- **Come si usa:** `python tools/audit/gpu_cost_map.py --godot <eseguibile> --land <terra> --views <viste> --out <cartella>`.
- **Misurato:** non ancora sul PC.
- **Limiti:** serve Python; le parti si coprono, quindi la somma non fa il totale. Nel conteggio dei triangoli il motore sbaglia per le piante con livelli di dettaglio (i millisecondi sono giusti).
- **Dove sta:** `tools/audit/gpu_cost_map.py`, `tools/godot/gpu_cost_map.gd` (PR 647).

### Lente dei costi
- **Stato:** in uso (PR 669).
- **Problema:** la mappa dei costi dice quale parte pesa, non quali oggetti.
- **Come funziona:** per ogni inquadratura elenca gli oggetti in ordine di triangoli, con quanti sono fuori vista, nascosti o più fini del necessario, e il costo nelle ombre.
- **Come si usa:** `tools/godot/cost_lens/cost_lens_run.tscn -- <terra> <viste> <cartella>`, lanciata con `tools/godot/model_lab/godot_forward.sh`. Funziona anche nel cloud.
- **Misurato:** cloud: nel borgo delle Pianure circa metà dei triangoli è fuori inquadratura o più fine del necessario; al cantiere di Cedar Deep il 40% è nascosto.
- **Limiti:** conta il lavoro, non i millisecondi.
- **Dove sta:** `tools/godot/cost_lens/`; [tech/setaccio-istanze.md](tech/setaccio-istanze.md).

### Camminata anti pop-in (`popin_walk`)
- **Stato:** in uso.
- **Problema:** scatti, lampi e comparse si vedono solo muovendosi.
- **Come funziona:** la camera percorre una linea. In `film` salva i fotogrammi e segna quelli che cambiano di colpo; in `bench` elenca i fotogrammi lenti e dove è andato il tempo; `flicker` cerca i lampi.
- **Come si usa:** `tools/godot/popin_walk.tscn -- <terra> <x0> <z0> <x1> <z1> <uscita> [film|bench|flicker]`.
- **Misurato:** ha trovato uno scatto di 11,6 ms ogni 0,4 s nelle Pianure, poi corretto (PR 521, E-72).
- **Limiti:** `flicker` scatta anche per il solo movimento di erba e corpi.
- **Dove sta:** `tools/godot/popin_walk.gd`.

### Telecamera che prevede gli ostacoli
- **Stato:** in uso in tutte le terre, negli interni e nella Sentina.
- **Problema:** la molla di Phantom Camera accorciava la distanza nel fotogramma in cui toccava un muro. La vista saltava a ogni angolo, palo e porta, entrava nel corpo di Wren con un muro alle spalle e finiva sott'acqua guardando in alto dalla riva.
- **Come funziona:** `CameraArm` spinge una sfera da Wren verso la telecamera dove la vista è adesso e dove sarà tra 0,08 e 0,6 secondi, se lei e la vista continuano così: comincia ad avvicinarsi prima che il muro arrivi. Torna indietro piano, e solo se nulla sta per spingerla di nuovo. Ciò che è sottile (un palo, un tronco giovane) le passa davanti senza muoverla; se resta lì, dopo 0,35 s la telecamera lo supera. Ciò che nessuno può prevedere la fa entrare veloce (18 m/s), non di colpo. Con un muro alle spalle la vista va sopra la spalla che ha più spazio e guarda più in basso. Con un nemico agganciato si sposta di lato quanto basta perché Wren non lo copra. Vicino all'acqua limita lo sguardo in alto. Nelle stanze incontra i muri e i soffitti come sono disegnati (livello fisico 8, `camera_only`), mentre i corpi incontrano scatole semplici.
- **Come si usa:** da sola. Chi sposta Wren di colpo chiama `reset_physics_interpolation()` e `camera_rig.snap()`. Una terra con l'acqua assegna `camera_rig.water`. I valori da regolare sono negli export di `player_camera.gd` e nelle costanti di `camera_arm.gd`.
- **Misurato:** cloud, 143 minuti di gioco in 7 terre, stanze e Sentina, stesso giro prima e dopo: scatti gravi da 3518 a 265, critici da 1793 a 15, secondi dentro il corpo di Wren da 291 a 12, sott'acqua da 41 a 14. Costo 0,09-0,18 ms per fotogramma sul processore del cloud; PC non misurato. Tabella ed elenco dei difetti in `production/qa/telecamera-2026-12-25.md`.
- **Limiti:** sotto un metro di spazio (stanze minuscole, sottoscala) resta addosso a Wren. Non rende trasparenti gli oggetti: chiome grandi e mobili alti possono coprirla. Un giro della vista partito di scatto accanto allo stipite di una porta accorcia ancora la distanza in fretta.
- **Dove sta:** `src/gameplay/player/camera_arm.gd`, `player_camera.gd`, `interior_room.gd` (`_add_camera_walls`); prove in `tests/unit/player/test_camera_arm.gd` e `tests/integration/player/test_camera_course.gd`.

### Collaudatore della telecamera
- **Stato:** in uso.
- **Problema:** gli scatti della telecamera si vedevano solo giocando, e una correzione in un punto ne peggiorava un altro.
- **Come funziona:** il collaudatore gioca la terra guardandosi intorno e a ogni fotogramma misura distanza, sobbalzi, muri, acqua, corpo di Wren, nemico e strada coperti. Un percorso di prova con muri, pali, vicolo, stanza bassa e scale gira nella CI a passo fisso.
- **Come si usa:** `check=camera` (vedi `tools/godot/playtester/README.md`); `tools/godot/film_camera.tscn` filma lo stesso punto con due versioni.
- **Misurato:** cloud, 3-4 minuti per terra e per gruppo di prove; a passo fisso due giri uguali danno gli stessi numeri.
- **Limiti:** a passo fisso non misura i millisecondi. I modelli delle creature vere non ci sono: il nemico è finto.
- **Dove sta:** `tools/godot/playtester/camera_*.gd`.

### Collaudatore automatico
- **Stato:** in prova (PR 666 aperta).
- **Problema:** blocchi, cadute e oggetti attraversabili si scoprivano solo giocando.
- **Come funziona:** Wren percorre da sola i sentieri e il fuori strada con il controllo vero, poi scrive un resoconto per gravità con mappa e foto. `compare_views.gd` alterna `main` e un ramo sulle stesse viste e dà un verdetto.
- **Come si usa:** `tools/godot/playtester/README.md` sul ramo della PR.
- **Misurato:** cloud, primo giro su Stillmere: 30 km, 52.891 oggetti controllati, 64 difetti.
- **Limiti:** fluidità e lampi richiedono il PC; non guarda creature, dialoghi e interni; non giudica la bellezza. Sul PC gira da solo solo per una notte di prova, approvata una volta.
- **Dove sta:** `tools/godot/playtester/`.

## Scartate

### Pennellate ancorate in lontananza
- **Perché si era provata:** erba, chiome e suolo lontani sono masse uniformi.
- **Come funzionava:** un passaggio del Compositor aggiungeva a schermo masse di ciuffi ancorate alle superfici.
- **Perché no:** Valerio (25/12/2026): non basta «pennellare qui e là», servono tecniche che aggiungano dettaglio e tridimensionalità. Niente filtri o decorazioni sopra l'immagine.
- **Dove sta:** codice tolto; si ritrova nella storia della PR 723.

### Macchie di sole sotto le chiome
- **Perché si era provata:** l'ombra degli alberi è una macchia piena, senza la luce che filtra.
- **Come funzionava:** immagini tonde del sole disegnate a terra e sull'erba dove la chioma ha un varco.
- **Perché no:** cloud, 25/12/2026: sull'erba fitta diventano puntini, e la vista peggiora rispetto a oggi.
- **Dove sta:** codice non unito; lo studio è in [ricerche/ombre](ricerche/ombre/README.md).

### Precisione di calcolo adattiva (VRS)
- **Perché si era provata:** calcolare un colore ogni 2×2 punti nelle zone piatte.
- **Misurato:** PC: 0 ms. Cloud: salta solo l'11% dei colori, quasi tutti nel cielo e nel prato lontano (E-102).
- **Perché no:** il nostro stile ha pennellate e fili d'erba ovunque.
- **Dove sta:** `src/rendering/adaptive_shading.gd` e `.glsl`, spento.

### Altre prove di alleggerimento
Occlusion culling a Eight Vales, ombre a metà distanza, celle di piante da 20 m e letture di texture condivise sul terreno (PR 583, non unita) non hanno dato guadagno o cambiavano l'immagine (E-74). Le ombre fuse fra un livello e l'altro (`blend_splits`) costavano circa 1,1 ms (PR 462).

## Idee non ancora provate

Classifica con stime e fonti in [tech/tecniche-nuove-rendering-2026-12.md](tech/tecniche-nuove-rendering-2026-12.md): impronte su neve e fango, fumo illuminato da sei lati, particelle che rimbalzano, ombre di contatto. Ricerche: [tech/ricerca-tecniche-godot-2026-12.md](tech/ricerca-tecniche-godot-2026-12.md), [tech/salto-grafico-godot-4.7.md](tech/salto-grafico-godot-4.7.md). Strumenti esterni provati e messi da parte: fine di [ERRORI.md](ERRORI.md).

### Passaggi per inerzia dei paesani
- **Stato:** in uso.
- **Problema:** la dissolvenza tra due clip strappa se arriva un terzo gesto prima che sia finita, e i paesani cambiano gesto di continuo.
- **Come funziona:** al cambio di clip si misura, osso per osso, quanto il corpo è lontano dalla posa nuova e a che velocità andava. La clip nuova parte subito e la differenza svanisce come una molla senza rimbalzo.
- **Come si usa:** da sola, dentro `Villager.play()`. Durata in `blend_time` di `villagers.json`. Dopo uno spostamento fuori vista si chiama `blend.forget()`.
- **Misurato:** cloud, Pianure, 8 persone per 60 secondi: movimenti bruschi delle ossa da 51 a 11.
- **Limiti:** costa solo nel mezzo secondo dopo un cambio; le creature e Wren hanno sistemi propri.
- **Dove sta:** `src/gameplay/villagers/villager_blend.gd`; misura con `tools/godot/villager_motion_audit.tscn`.

### Appoggio e peso delle creature
- **Stato:** nel gioco su tutte le creature con `CreatureFooting`. Il kelpie (PR 532) lo riceverà quando entra; le sue piante sono già lette.
- **Problema:** il gioco conosceva solo le ossa, non la pelle: tallone, dita e artigli finivano sotto terra (Humbaba fino a 28,7 cm quando parte), oppure il piede restava sospeso. Gambe tese al 100% con il ginocchio che scattava, corpo rigido nelle curve.
- **Come funziona:** di ogni piede si conoscono i punti della pianta (`creature_soles.tres`). Se entrano nel terreno si piegano le dita, poi si alza il piede; un piede d'appoggio scende finché tocca. La gamba resiste dal 94,5% e non supera il 98,5% della lunghezza; il bacino si abbassa se serve; se la gamba non arriva più, la creatura fa un passo invece di trascinare il piede. `CreatureWeight` aggiunge testa e schiena che anticipano la curva e il tronco che si inclina in curva, in accelerazione e in frenata; durante un colpo si spegne da solo.
- **Come si usa:** automatico. Se cambia il modello o lo scheletro di una creatura: `godot --headless --path . -s res://tools/godot/bake_creature_soles.gd -- nome`.
- **Come si controlla:** `tools/godot/creature_weight_bench.gd` misura la pelle vera su un percorso fisso (affonda, galleggia, scivola, gamba tesa, scatto del ginocchio); `film_creature.gd` ha la vista `feet` e l'azione `wheel` (curva di corsa).
- **Misurato (cloud, 25/12/2026), affondo massimo in camminata prima e dopo:** Humbaba 28,7 e 2,3 cm; Tarantasio 23,2 e 2,1; mapinguari 14,6 e 3,0; hodag 3,8 e 0,5. Costo per creatura vicina: circa 0,35 ms di processore per hodag (prima 0,12) e 0,26 per Humbaba (prima 0,08), solo entro 45 m dalla camera. Nessuna memoria video in più. Non misurato sul PC.
- **Limiti:** il Tarantasio in corsa e in curva ha ancora qualche piede d'appoggio alto fino a 8-10 cm (gamba di 1,6 m), come prima. Il ginocchio di hodag e kappa scatta ancora in corsa, meno di prima: è nelle clip. La pianta non segue la pelle che appartiene soprattutto alla tibia.
- **Dove sta:** `src/gameplay/creatures/creature_footing.gd`, `creature_weight.gd`, `creature_soles.gd`; immagini in `production/qa/evidence/appoggio-creature/`.

### Memoria della posa (animazione viva)
- **Stato:** nel gioco su hodag, humbaba, kappa, mapinguari, sasabonsam, tarantasio, leshy, uomo selvatico e squonk. Manca il kelpie (non ancora nel gioco). Il prototipo resta in `prototypes/anim_viva/`.
- **Problema:** le creature si muovono come statue snodate, e i materiali di Godot conoscono solo la posa di adesso.
- **Come funziona:** per ogni osso si tiene la posa "con inerzia" (una molla che reagisce solo ai cambi di velocità); una piccola texture la porta agli shader. Ne nascono carne che ondeggia e muscoli che si gonfiano. La mappa di quanto è molle ogni punto si ricava da sola dal modello, quando Godot lo importa. Code, criniere e barbe sono catene: ogni osso ruota soltanto, appeso a quello prima, così tengono lunghezza e spessore, e si appoggiano a terra invece di affondare.
- **Come si accende su una creatura:** `living_flesh = true` nel suo `.tres`, e `import_script/path="res://src/gameplay/creatures/living/living_import.gd"` nel `.glb.import` del modello con le ossa. Senza la seconda riga funziona lo stesso, ma il calcolo si fa al caricamento (circa mezzo secondo).
- **Come si tara un corpo:** tre valori nel `.tres` (leshy, uomo selvatico e squonk, che non hanno un `CreatureData`, li tengono nella costante `FLESH` del loro script). `living_give` è quanto cede la carne (1,2 il normale, meno per corpi asciutti o corazzati), `living_muscle` quanto si gonfia un muscolo quando il giunto si piega (0,18), `living_frequency` quanto è svelta a tornare (1,9; un colosso sta fra 1 e 1,5).
- **Come si evitano gli strappi:** il passaggio fra rigido e molle è graduale, con una pendenza massima calcolata all'importazione, così un guscio non si stacca dalla pelle. Il muscolo spinge in fuori dall'asse dell'osso e non lungo la normale, altrimenti i ciuffi di pelo si gonfiano. Le ossa si riconoscono per parole intere del nome (`forearm` non è un `ear`).
- **Come si controlla:** `tools/film/memoria_posa.tscn` filma la creatura contro Wren con e senza (`memoria=si|no`); `prova=si` le fa eseguire i suoi attacchi in fila.
- **Attenzione:** uno strato steso sulla pelle (preavviso, macchia) va vestito con `creature.living.dress(materiale, variante)`, altrimenti resta fermo mentre la carne si muove.
- **Immagini:** `production/qa/evidence/memoria-posa-cinque-creature.jpg` e `memoria-posa-leshy-uomo-selvatico-squonk.jpg`.
- **Misurato:** nel cloud, circa 0,2-0,3 ms di processore per creatura (29 ossa); oltre 60 m dalla camera si spegne. Memoria video in più per specie (la mappa): leshy 0,81 MB, hodag 0,65, uomo selvatico 0,60, squonk 0,48, sasabonsam 0,58, tarantasio 0,56, humbaba 0,54, kappa 0,51, mapinguari 0,50; più pochi KB per ogni creatura. Costo sulla scheda video non ancora misurato.
- **Limiti:** vettori di movimento (TAA, FSR2) non aggiornati, da provare sul PC.
- **Messi da parte (25/12/2026):** volume alle articolazioni (dual quaternion) e carne che si schiaccia a terra. Dimezzano il volume perso ai giunti (hodag dal 5,2% al 2,6%), ma dalla stessa inquadratura si nota poco. Da riprendere quando una creatura si sdraia o cade di peso: filmato e codice in `animazioni/memoria-posa/` tra i file del progetto.
- **Scartata:** la pennellata d'inchiostro sui colpi (Valerio, 25/12/2026): si leggeva come una macchia nera sul corpo. Vedi I-163.
- **Dove sta:** `prototypes/anim_viva/README.md`.
