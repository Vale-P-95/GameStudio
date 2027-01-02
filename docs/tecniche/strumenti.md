# Strumenti di misura e controllo

Torna all'[indice di tutte le tecniche](../TECNICHE.md). Come si compila una scheda: [modello](../TECNICHE.md#modello-di-scheda).

### Giudice alla cieca contro il concept
- **Che cosa fa:** Un agente che non sa nulla del lavoro confronta la schermata con la tavola approvata e dice che cosa tradisce la più debole.
- **Stato:** in prova.
- **Dove sta:** `docs/ricerche/video-youtube/prove/`. Scheda dalla PR 833.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Esito in breve:** trova differenze non annotate; una prova sola
- **Problema:** chi ha costruito un luogo non vede più che cosa lo distingue dalla tavola.
- **Come funziona:** un agente nuovo vede concept e schermata come A e B, senza sapere altro, e nomina le tre cose che tradiscono la più debole.
- **Come si usa:** [coppie_giudice.py](../ricerche/video-youtube/prove/coppie_giudice.py) e le domande nella [prova](../ricerche/video-youtube/prove/giudice_alla_cieca.md); poi controllo a occhio.
- **Misurato:** sette terre, un agente, circa 94 mila token; circa metà delle 21 segnalazioni non era nelle pagine di stato.
- **Limiti:** riconosce sempre il concept; risente di camera diversa e ritagli piccoli.

### Controllo dei pezzi sospesi
- **Che cosa fa:** Trova nei modelli i pezzi rimasti a mezz'aria, come le pietre staccate dei camini.
- **Stato:** strumento in uso.
- **Dove sta:** `docs/ricerche/video-youtube/prove/pezzi_sospesi.py`. Scheda dalla PR 838.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata.
- **Esito in breve:** ha trovato le pietre staccate in cima ai camini di Narrows e pezzi staccati in 107 edifici controllati
- **Problema:** nei modelli montati da script un pezzo può restare a mezz'aria e nessuno lo nota.
- **Come funziona:** divide il modello in pezzi collegati e segnala quelli sopra il terreno che non stanno entro 3 cm da un altro e non lo attraversano.
- **Come si usa:** `python3 docs/ricerche/video-youtube/prove/pezzi_sospesi.py modello.glb` (serve `bpy`).
- **Misurato:** 12 case in 22 secondi; confermato a occhio il difetto dei camini di Narrows.
- **Limiti:** non distingue i pezzi sospesi di proposito; presume il terreno a quota 0.
- **Correggere senza riesportare:** quando il difetto è lo stesso in molti modelli si spostano solo i vertici dentro il `.glb` (numpy), LOD compresi, e si corregge anche il generatore: triangoli, UV e materiali restano identici. Per i camini: `python3 tools/pipelines/chimney_collar_fix.py --check <cartella>` elenca i difetti, senza `--check` li corregge; rifarlo è innocuo.

### Controllo degli accessi
- **Che cosa fa:** Controlla in ogni terra che scale, porte e pavimenti si possano davvero usare e che nessuna casa sia sospesa.
- **Stato:** strumento in uso. Nei test di ogni PR.
- **Dove sta:** [tools/godot/access_audit/](../../tools/godot/access_audit/README.md), `tests/integration/levels/test_building_access.gd`. Scheda dalla PR 877.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata
- **Esito in breve:** scale ed edifici sospesi, porte ostacolate e piani senza collisione: 109 segnalazioni nel primo giro
- **Problema:** scale che finivano a mezz'aria, oggetti davanti alle porte, assi che non reggevano Wren (Valerio, 27/12/2026); case intere sollevate da terra.
- **Come funziona:** trova le scale nei modelli dalle file di pioli, poi in ogni terra guarda con raggi che cosa c'è sotto il piede, se in cima si sta in piedi, che cosa sta davanti alle porte e quali piani raggiungibili non hanno collisione. Di ogni edificio guarda anche la base: se oltre il 40% ha più di 60 cm d'aria sotto, è sospeso.
- **Come si usa:** `godot --headless --path . -s res://tools/godot/access_audit/run.gd -- <terra>`; con `floors` per i pavimenti.
- **Misurato:** 12.000 pezzi in 7 terre, 10-30 secondi l'una, nel cloud (27/12).
- **Limiti:** non guarda le stanze interne; una scala in un modello nuovo si vede solo dopo `tools/audit/find_ladders.py`; una casa a cavallo di un salto, sospesa per meno del 40% della base, non viene segnalata.

### Facce rovesce nei modelli
- **Che cosa fa:** Trova le facce girate al contrario, che in Blender si vedono e nel gioco spariscono.
- **Stato:** strumento in uso.
- **Dove sta:** `tools/pipelines/facce_rovesce.py`. Scheda dalla PR 856.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata.
- **Esito in breve:** trova i pezzi che nel gioco sembrano di un altro materiale
- **Problema:** una faccia girata al contrario si vede in Blender e nelle anteprime, ma nel gioco sparisce e al suo posto appare il guscio seppia del contorno: la scalinata del borgo sembrava di tronchi scuri (E-220).
- **Come funziona:** 40.000 raggi dall'alto e da ognuno dei quattro lati; conta quanti colpiscono per primo il retro di una faccia. Erba e stoffe, che hanno due facce, non contano.
- **Come si usa:** `python tools/pipelines/facce_rovesce.py modello.glb` (servono numpy ed embreex, circa un secondo a modello). Sotto il 3% va bene.
- **Limiti:** il retro dei muri di contenimento sta nella terra e risulta alto senza essere un errore.

### Anteprima veloce della tavola
- **Che cosa fa:** Disegna in un secondo l'inquadratura della tavola a tinte piatte, per spostare i pezzi senza aprire il gioco.
- **Stato:** strumento in uso. A Stillmere.
- **Dove sta:** `tools/pipelines/anteprima_tavola.py`. Scheda dalla PR 856.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata.
- **Esito in breve:** la composizione si giudica in un secondo, senza aprire il gioco
- **Problema:** aprire la terra per una foto costa 5-6 minuti: troppo per decidere dove spostare una torre.
- **Come funziona:** legge le posizioni dei pezzi e i modelli lontani, e li disegna a tinte piatte dalla telecamera della tavola, con la pianta accanto.
- **Come si usa:** `python tools/pipelines/anteprima_tavola.py pezzi.json uscita.jpg` (numpy e Pillow, circa un secondo).
- **Limiti:** niente terreno, acqua, luce e texture: serve per masse, altezze e sovrapposizioni. La foto vera resta obbligatoria.

### Controllo delle comparse tra i livelli di dettaglio
- **Che cosa fa:** Avvicinandosi piano a un pezzo, controlla che niente compaia o cambi di colpo.
- **Stato:** strumento in uso. Parte da solo su ogni PR che tocca un pezzo (lavoro «Comparse tra i livelli di dettaglio»).
- **Dove sta:** `tools/blender/village_kit/pop_check.py`. Scheda dalla PR 846.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata.
- **Esito in breve:** trova edera, erbe e pietre che cambiano avvicinandosi, e ferma le PR che le peggiorano
- **Problema:** il controllo delle camminate cerca salti fra un fotogramma e l'altro. Una dissolvenza di 1,2 s non salta mai, quindi l'edera che compare passava.
- **Come funziona:** disegna con i raggi i due modelli alla distanza del cambio, da otto lati, e confronta quadratini di mezzo grado. Misura quanta sagoma cambia, quanto verde (o fiori) compare, se cambia una zona grande come una finestra, se si vede il cielo attraverso un muro.
- **Come si usa:** `python tools/blender/village_kit/pop_check.py --png <cartella> <terra o pezzo>`: circa un minuto per una terra intera.
- **In CI:** la PR si ferma se un pezzo toccato pesa più di 4 (1 = si nota appena) e più di quanto pesava prima (`--limit 4 --before <commit>`): si può migliorare un pezzo difficile, non peggiorarlo.
- **Limiti:** niente ombre, contorni, vento né shader delle terre; le texture dentro i .glb non le legge. I pezzi grandi si guardano anche a occhio: le medie nascondono i danni piccoli.

### Controllo delle radici sospese
- **Che cosa fa:** Trova gli alberi con le radici in aria.
- **Stato:** strumento in uso.
- **Dove sta:** `CEDAR_TURN`, `ROOT_SLOPE` e `ROOT_FILL` in `design/levels/cedar-deep/gen_gorge.py`. Scheda dalla PR 786.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata.
- **Esito in breve:** ha trovato 8 cedri giganti con radici in aria
- **Che cosa fa:** dice di quanti metri le radici di un albero grande restano in aria vicino a un ciglio.
- **Come:** si prendono i vertici bassi del modello, si girano e scalano come nella scena e si confronta la loro altezza con quella del terreno sotto. Si prova ogni rotazione a passi di 5° e si tiene la migliore; se non basta si arretra l'albero o si aggiunge un pendio di terra sotto le radici.
- **Risultato:** a Cedar Deep 8 cedri giganti avevano radici in aria, fino a 7,7 m.

### Controllo delle soglie senza aprire la terra
- **Che cosa fa:** Controlla in meno di un minuto che davanti a ogni porta ci siano pavimento e spazio.
- **Stato:** strumento in uso. Per Narrows, Floe, Hollow Plains e Scrivenhold (26/12/2026).
- **Dove sta:** `tools/godot/doors_check.gd`. Scheda dalla PR 808.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata
- **Esito in breve:** Dice in meno di un minuto se davanti a ogni porta visitabile c'è pavimento e posto per Wren
- **Problema:** il giro delle porte del collaudatore chiede la terra intera, con texture e personaggi: nel cloud sono centinaia di MB da scaricare.
- **Come funziona:** costruisce solo gli oggetti entro 14 m dagli edifici, senza immagini. Davanti a ogni porta cerca il pavimento con un raggio e prova se una capsula grande come Wren ci sta.
- **Come si usa:** `godot --headless --path . -s res://tools/godot/doors_check.gd -- narrows`. Bastano i `.glb` e i `_collision.glb`.
- **La strada fino alla porta (26/12/2026):** scrive `alone` accanto a una porta a cui non si arriva a piedi da 6 m, con lo stesso riempimento del pavimento del collaudatore. È giusto per una porta su un ballatoio che si apre da dentro, sbagliato per una porta di strada.
- **Il giro completo con Wren:** `playtester.tscn -- <terra> <cartella> check=rooms` funziona anche in un lavoro di GitHub, che ha già la cache degli asset: quattro terre insieme in circa 20 minuti, senza scaricare nulla nel cloud. Il lavoro si aggiunge al ramo e si toglie prima dell'unione.
- **Misurato:** da 6 a 47 porte in meno di un minuto. Alle Strette ha trovato soglie sospese fino a 70 cm e tre porte chiuse da reti ad asciugare.
- **Limiti:** non prova l'interno della stanza; i corpi più grossi della forma vera danno falsi allarmi.

### Controllo delle scale interne
- **Che cosa fa:** Misura pendenza, larghezza e altezza di ogni scala interna.
- **Stato:** strumento in uso. (26/12/2026).
- **Dove sta:** `tools/godot/stairs_check.gd`, E-180. Scheda dalla PR 825.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata
- **Esito in breve:** Pendenza, passaggio, altezza sopra la testa, imbocco e telecamera di ogni rampa in mezzo minuto
- **Problema:** una scala può essere bella e raggiungibile e finire lo stesso con la testa nel soffitto; il giro automatico cammina, ma non misura.
- **Come funziona:** il generatore scrive in `interiors.json` le rampe di ogni stanza (`stairs`). Il controllo monta la stanza arredata e, ogni pochi centimetri di salita, cerca con dei raggi la larghezza, l'altezza e il posto della telecamera nella direzione migliore; davanti al primo gradino fa avanzare il corpo di Wren.
- **Come si usa:** `godot --headless --path . -s res://tools/godot/stairs_check.gd -- stanza1 stanza2`; senza nomi le prova tutte.
- **Misurato:** 29 rampe in 24 stanze in meno di un minuto; 12 fuori misura, ora nessuna su 31.
- **Limiti:** non cammina: se una rampa ripida prosegue sul piano di sopra serve anche il giro `check=rooms` (nella tintoria ha trovato una caduta di lato e uno stop contro il bordo del solaio che le misure non vedevano).

### Sonda del borgo
- **Che cosa fa:** Spegne una parte del borgo alla volta e misura quanto pesa.
- **Stato:** strumento in uso.
- **Dove sta:** `tools/godot/village_probe.gd` (PR 578).
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata.
- **Esito in breve:** dice quale parte pesa
- **Problema:** non si sapeva quale parte pesasse, e si ottimizzava a caso (E-74).
- **Come funziona:** misura una vista intera, poi spegne una parte alla volta. La differenza è il costo di quella parte.
- **Come si usa:** `godot --path . --resolution 1920x1080 res://tools/godot/village_probe.tscn -- <uscita.json>` sul PC.
- **Misurato:** nelle viste alte del borgo il terreno costa 5-6 ms in 1080p.
- **Limiti:** solo le due viste alte delle Pianure; nel cloud i numeri non valgono.

### Mappa dei costi
- **Che cosa fa:** Fa la stessa misura di velocità in ogni terra, per poterle confrontare.
- **Stato:** strumento in uso.
- **Dove sta:** `tools/audit/gpu_cost_map.py`, `tools/godot/gpu_cost_map.gd` (PR 647).
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata.
- **Esito in breve:** stessa misura per ogni terra
- **Problema:** serve la stessa misura per ogni terra e per ogni passata del motore.
- **Come funziona:** disegna ogni vista intera e senza una parte alla volta, e legge il profilo del motore.
- **Come si usa:** `python tools/audit/gpu_cost_map.py --godot <eseguibile> --land <terra> --views <viste> --out <cartella>`. Con `--pictures` salva anche le immagini delle varianti da giudicare a occhio.
- **Misurato:** la prima corsa sul PC sulla luce del cielo non vale, per un errore nella tecnica misurata (E-132); va rifatta (PR 720).
- **Limiti:** serve Python; le parti si coprono, quindi la somma non fa il totale. Nel conteggio dei triangoli il motore sbaglia per le piante con livelli di dettaglio (i millisecondi sono giusti).

### Costo del porto voce per voce, in QHD
- **Che cosa fa:** dice quanti millisecondi costano ombre, luci, acqua, riflessi, Wren e il resto nei tre punti più pesanti del porto, a mezzogiorno e al tramonto, a 2560 × 1440.
- **Stato:** strumento in uso. Provato per intero nel cloud, prima corsa sul PC da fare (PR 889).
- **Dove sta:** `tools/godot/harbour_cost.gd`.
- **Costo:** meno di 8 minuti stimati sul PC.
- **Fonte:** nostra, dalla [mappa dei costi](#mappa-dei-costi).
- **Come funziona:** guarda attorno a ogni 5 m dei percorsi e tiene i tre punti peggiori; li disegna interi e senza una voce alla volta; salva la stessa immagine nativa e con FSR 2 al 67%, ferma e con la camera che gira. La corsa non vale se il gioco rimette una voce spenta, se la scala 3D non è quella voluta, se Wren non si vede o se l'immagine non è della misura chiesta.
- **Come si usa:** `godot --path . --disable-vsync res://tools/godot/harbour_cost.tscn -- <cartella>`. Con `2560x1440 riva` in coda misura invece i tre punti pieni di rocce e piante (rupe est, spiaggia, promontorio) e toglie un gruppo della riva alla volta.
- **Limiti:** il peggior fotogramma è quello della vista ferma, non della camminata. Le voci si coprono, la somma non fa il totale.
- **Provato e scartato:** fermare il mondo con `Engine.time_scale = 0` riempie le posizioni di valori non finiti: si mette in pausa. `get_viewport().get_texture().get_size()` conta nelle unità dell'interfaccia: la misura vera si legge dall'immagine. Una `Camera3D` spostata a salti va senza interpolazione fisica, o disegna ancora dal punto prima.

### Giro delle misure
- **Che cosa fa:** lancia in fila tutte le misure pronte, ognuna sulla sua versione del gioco, con un solo comando e un solo riepilogo.
- **Stato:** strumento in uso. Provato nel cloud, prima corsa sul PC da fare (PR 889).
- **Dove sta:** `tools/misure/`, prove in `tests/misure`.
- **Costo:** la somma delle misure in `tools/misure/misure.json`, più importazione e pause.
- **Fonte:** nostra.
- **Come funziona:** porta la copia sul commit di ogni misura, importa, aspetta che la scheda torni a 55 °C e lancia. Rilanciato, salta quelle riuscite sullo stesso commit e con lo stesso driver. Alla fine rimette la copia dov'era.
- **Come si usa:** si copia `tools/misure` fuori dalla copia di lavoro, poi `python giro_misure.py --godot <Godot console> --copia <copia> --uscita <cartella>`.
- **Limiti:** si ferma se c'è un altro Godot aperto, se nella copia ci sono modifiche non salvate o se restano meno di 6 GB.

### Lente dei costi
- **Che cosa fa:** Trova gli oggetti disegnati per niente: nascosti, fuori campo o troppo fini.
- **Stato:** strumento in uso. (PR 669).
- **Dove sta:** `tools/godot/cost_lens/`; [tech/setaccio-istanze.md](../tech/setaccio-istanze.md).
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata.
- **Esito in breve:** trova gli oggetti sprecati
- **Problema:** la mappa dei costi dice quale parte pesa, non quali oggetti.
- **Come funziona:** per ogni inquadratura elenca gli oggetti in ordine di triangoli, con quanti sono fuori vista, nascosti o più fini del necessario, e il costo nelle ombre.
- **Come si usa:** `tools/godot/cost_lens/cost_lens_run.tscn -- <terra> <viste> <cartella>`, lanciata con `tools/godot/model_lab/godot_forward.sh`. Funziona anche nel cloud.
- **Misurato:** cloud: nel borgo delle Pianure circa metà dei triangoli è fuori inquadratura o più fine del necessario; al cantiere di Cedar Deep il 40% è nascosto.
- **Limiti:** conta il lavoro, non i millisecondi.

### Camminata anti pop-in (`popin_walk`)
- **Che cosa fa:** Fa camminare Wren e segna ogni scatto e ogni comparsa improvvisa.
- **Stato:** strumento in uso.
- **Dove sta:** `tools/godot/popin_walk.gd`.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata.
- **Esito in breve:** ha trovato uno scatto ogni 0,4 s
- **Problema:** scatti, lampi e comparse si vedono solo muovendosi.
- **Come funziona:** la camera percorre una linea. In `film` salva i fotogrammi e segna quelli che cambiano di colpo; in `bench` elenca i fotogrammi lenti e dove è andato il tempo; `flicker` cerca i lampi.
- **Come si usa:** `tools/godot/popin_walk.tscn -- <terra> <x0> <z0> <x1> <z1> <uscita> [film|bench|flicker]`.
- **Misurato:** ha trovato uno scatto di 11,6 ms ogni 0,4 s nelle Pianure, poi corretto (PR 521, E-72).
- **Limiti:** `flicker` scatta anche per il solo movimento di erba e corpi.

### Collaudatore della telecamera
- **Che cosa fa:** Misura quando la telecamera entra nei muri, sott'acqua o dentro Wren.
- **Stato:** strumento in uso.
- **Dove sta:** `tools/godot/playtester/camera_*.gd`. Scheda dalla PR 742.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata.
- **Esito in breve:** misura la vista in ogni ambiente
- **Problema:** gli scatti della telecamera si vedevano solo giocando, e una correzione in un punto ne peggiorava un altro.
- **Come funziona:** il collaudatore gioca la terra guardandosi intorno e a ogni fotogramma misura distanza, sobbalzi, muri, acqua, corpo di Wren, nemico e strada coperti. Un percorso di prova con muri, pali, vicolo, stanza bassa e scale gira nella CI a passo fisso.
- **Come si usa:** `check=camera` (vedi `tools/godot/playtester/README.md`); `tools/godot/film_camera.tscn` filma lo stesso punto con due versioni.
- **Misurato:** cloud, 3-4 minuti per terra e per gruppo di prove; a passo fisso due giri uguali danno gli stessi numeri.
- **Limiti:** a passo fisso non misura i millisecondi. I modelli delle creature vere non ci sono: il nemico è finto.

### Collaudatore automatico
- **Che cosa fa:** Gira da solo per una terra e segnala buchi, incastri e oggetti fuori posto.
- **Stato:** strumento in uso. (PR 666, poi esteso con il controllo generale, PR 705, e con `check=camera`).
- **Dove sta:** `tools/godot/playtester/`.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata.
- **Esito in breve:** 64 difetti nel primo giro a Stillmere
- **Problema:** blocchi, cadute e oggetti attraversabili si scoprivano solo giocando.
- **Come funziona:** Wren percorre da sola i sentieri e il fuori strada con il controllo vero, poi scrive un resoconto per gravità con mappa e foto. `compare_views.gd` alterna `main` e un ramo sulle stesse viste e dà un verdetto.
- **Come si usa:** [README](../../tools/godot/playtester/README.md).
- **Misurato:** cloud, primo giro su Stillmere: 30 km, 52.891 oggetti controllati, 64 difetti.
- **Limiti:** fluidità e lampi richiedono il PC; non guarda creature, dialoghi e interni; non giudica la bellezza. Sul PC gira da solo solo per una notte di prova, approvata una volta.

### Copia leggera per provare il codice senza file pesanti
- **Che cosa fa:** prova gli script dove i file Git LFS sono solo puntatori, come nel cloud di Codex.
- **Stato:** strumento in uso. (2/1/2027).
- **Dove sta:** `tools/ci/progetto_leggero.sh`.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata.
- **Problema:** senza i file veri l'importazione dell'intero progetto non finisce (ferma al 9% dopo 9 minuti).
- **Come funziona:** copia a parte solo script, shader, scene e dati di testo (circa 60 MB), importa quelli e lancia i test indicati.
- **Come si usa:** `GODOT=/percorso/godot tools/ci/progetto_leggero.sh /tmp/leggero tests/unit/…/test_x.gd`.
- **Misurato:** circa 20 secondi, importazione compresa.
- **Limiti:** non partono i test che chiedono modelli, immagini, LimboAI o Terrain3D, anche solo attraverso un'altra classe (per esempio `TideWorks`). Quelli li prova la CI.

### Import riusato e test in parallelo nella CI
- **Che cosa fa:** Evita di reimportare i modelli non cambiati e divide i test in gruppi.
- **Stato:** strumento in uso. (25/12/2026).
- **Dove sta:** `tools/ci/`, `.github/workflows/godot-ci.yml`.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** adattata.
- **Esito in breve:** un giro completo era arrivato a 70 minuti
- **Problema:** il giro completo su `main` era arrivato a 70 minuti su un limite di 75: 26 di test, 24 di import, 9 per salvare una cache mai ripresa.
- **Come funziona:** `import_sidecars.sh` conserva nella cache anche i `.import` scritti da Godot; senza, il motore reimporta ogni modello che non li ha in git (circa 7000). Se un `.import` cambia in git, vince git. `run_tests.sh` divide i file di test in due processi di durata simile (tre fino all'1/1/2027, poi la memoria non bastava più, E-313), ognuno con la sua cartella `user://`, e fallisce se un file non è stato eseguito. I file che nominano il porto vanno tutti nel gruppo 1, per non caricarlo in più processi insieme, e il registro riporta la memoria mentre i gruppi girano (E-293).
- **Come si usa:** gira da solo. In locale, con Godot 4.7.2 nel percorso: `tools/ci/run_tests.sh 2`. I tempi in `tools/ci/test_seconds.txt` servono solo a bilanciare i gruppi.
- **Misurato:** su un progetto di prova, da 5 modelli reimportati su 6 a nessuno; un modello cambiato viene reimportato. Nella CI, con la cache nuova: import da 30 a 4 minuti, test da 26 a 11, giro di una PR da circa 45 a 22 minuti (PR 787).
- **Limiti:** dopo modifiche a molti modelli l'import torna lungo. Su `main` si aggiungono 4-5 minuti per salvare la cache. I file LFS si riscaricano a ogni giro (11 GB, sopra il limite delle cache di GitHub).

### Laboratorio della luce
- **Che cosa fa:** Prova luce e colori di una terra senza ricaricarla ogni volta.
- **Stato:** strumento in uso.
- **Dove sta:** `tools/godot/light_lab.gd`. Scheda dalla PR 785.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata.
- **Esito in breve:** prova luce e colori di una terra senza ricaricarla
- **Problema:** ogni prova di luce ricostruiva la terra, un minuto e mezzo ogni volta.
- **Come funziona:** costruisce la terra una volta e resta in attesa; ogni file `.job` nella cartella rifà le stesse viste con altri preset, altri valori dell'acqua o dei materiali.
- **Come si usa:** `tools/godot/light_lab.tscn -- <terra> <cartella>`; il formato è in testa allo script. Funziona anche nel cloud.
- **Più terre:** se ne apre una alla volta (6-9,5 GB di memoria l'una), con i lavori in coda. Una vista con `eye_level` tiene la telecamera all'altezza degli occhi; l'ora si chiede con un numero, perché il nome di un preset mostra il preset grezzo e non il giorno.
- **Misurato:** cloud: circa 30 secondi per vista a 960x540.
- **Limiti:** dopo un cambio di ora aspetta che il cielo si ridipinga: senza, la notte usciva rosa. Non misura i tempi. Resta un caso raro, non spiegato: una notte delle Pianure uscita con la luce chiara di un'altra ora e normale alla seconda foto. Una vista che stona si rifà prima di correggere i valori.

### Film di Godot con prova di un secondo
- **Che cosa fa:** Gira un filmato con Godot e prima controlla con un secondo di prova che tutto funzioni.
- **Stato:** strumento in uso, nel cloud e sul PC.
- **Dove sta:** `prototypes/wren-animazioni/gira.gd`. PR 890.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** script nostro
- **Problema:** un giro lungo sul PC può fallire a metà per un file mancante o uno shader rotto, e PowerShell cambia da macchina a macchina.
- **Come funziona:** `gira.gd` è uno script di Godot, quindi è lo stesso su Linux e Windows. Controlla versione, file e spazio, importa, gira un secondo di film e si ferma se trova errori, un'immagine nera o una durata prevista troppo lunga; poi scrive un filmato per mossa in una cartella nuova, senza cancellare nulla.
- **Risoluzione:** con `--write-movie` Godot registra alla misura del progetto e ignora `--resolution`: i 2560x1440 stanno in `project.godot`, e lo script si ferma se il primo fotogramma ha un'altra misura.
- **Misurato:** si ferma con file mancante, schermo assente, tempo scaduto e shader rotto, anche in una cartella con spazi e accenti. Sul PC (28-29/12/2026): 3.755 fotogrammi a 2560x1440 in circa 17 minuti, 237 ms l'uno, scheda sotto i 60 °C, 1,5 GB di filmati.
- **Da ricordare:** i fogli di texture a strati (`Texture2DArray`) vanno spediti con il loro file `.import`: senza, Godot li importa come immagini semplici e il materiale non si carica. Lo script controlla che ci siano.
- **Cartella dal repository:** `prepara.gd`, accanto, monta la cartella dei film dai file di GitHub e si ferma se un file LFS non è scaricato; niente zip da passare a mano.
- **Conversione in MP4:** `ffmpeg -threads 1 -i film.ogv ...`. Con più processi in parallelo ffmpeg legge male i filmati Theora a 2560x1440 e lascia quadratini verdi sparsi, diversi a ogni lettura; con uno solo nessuno in quattro prove. Il filmato è sano. Dopo la conversione si cercano comunque i pixel verdi in tutti i fotogrammi: uno su 3.555 convertiti sul PC li aveva.
- **Scartata:** la versione in PowerShell, che dal cloud non si poteva provare.

### Collaudatore nel cloud con OpenGL
- **Che cosa fa:** Fa girare il controllo automatico delle terre nel cloud usando meno memoria.
- **Stato:** strumento in uso.
- **Dove sta:** [README del collaudatore](../../tools/godot/playtester/README.md). Scheda dalla PR 855.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** provata.
- **Come funziona:** Collaudatore nel cloud con OpenGL invece della scheda simulata.
- **Esito:** Con lavapipe il controllo degli oggetti supera i 16 GB in Cedar Deep e Hollow Plains; con OpenGL passa.

### Oggetti sospesi cercati nella scena
- **Che cosa fa:** Cercava nella terra intera gli oggetti che non toccano nulla.
- **Stato:** scartata.
- **Dove sta:** Scheda dalla PR 855.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Come funziona:** Oggetti sospesi cercati nella scena (scatole che non arrivano a terra né a un appoggio).
- **Esito:** Quasi tutti falsi allarmi: sfondi, ghiaccio sull'acqua, cose appese a muri più grandi di 25 m.

### Mappa dipinta sulla pianta vera
- **Che cosa fa:** Trasforma la geometria del gioco in una mappa dipinta e controlla che ogni luogo cada nel punto giusto.
- **Stato:** nel porto di prova.
- **Dove sta:** `tools/mappa_porto/pianta.py`, `src/ui/map/chart_screen.gd`, `src/levels/narrows_porto/data/harbour_chart.json`.
- **Costo:** 11 MB di memoria video stimati (4K BC7 con mipmap), caricati alla prima apertura; a mappa chiusa resta solo il segnale della destinazione.
- **Fonte:** inventata.
- **Esito in breve:** una sola tavola da 3,25 crediti, già allineata.
- **Problema:** un disegno generato da un testo non rispetta le misure, e i segni cadrebbero fuori posto.
- **Come funziona:** la pianta vista dall'alto esce dalla stessa geometria del livello, con ombre e contorni; il modello la ridipinge senza spostare nulla; lo stesso script rimette i contorni veri sopra il risultato.
- **Come si usa:** `python3 tools/mappa_porto/pianta.py guida.png`, poi `... controllo.png DISEGNO`. Un'altra terra: un suo file come `harbour_chart.json` e `ChartScreen.set_up()`.
- **Limiti:** un piano solo: i luoghi sotto terra si distinguono dal nome. La mappa non sa se una via è chiusa.
