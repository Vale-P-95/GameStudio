# Animazioni e contatto dei piedi

Torna all'[indice di tutte le tecniche](../TECNICHE.md). Come si compila una scheda: [modello](../TECNICHE.md#modello-di-scheda).

### Turni d'attacco e caratteri di gruppo
- **Che cosa fa:** Le creature in gruppo si danno il turno per attaccare, ognuna con il suo carattere.
- **Stato:** in gioco. (PR 765). Oggi si vede solo se due creature combattono insieme: le nidiate non ci sono ancora.
- **Dove sta:** `src/gameplay/creatures/group/`, [scontri-di-gruppo.md](../../design/mechanics/scontri-di-gruppo.md).
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Immagine:** [prima e dopo](../../production/qa/evidence/scontri-di-gruppo/2026-12-25-prima-dopo.jpg)
- **Esito in breve:** scontri con più creature leggibili, senza file d'attesa
- **Problema:** ogni creatura attaccava per conto suo; con tre insieme i colpi si sovrapponevano e i corpi si attraversavano.
- **Come funziona:** chi vuole attaccare chiede il turno con un punteggio (inquadrata, vicina, appena colpita, attesa, fortuna). Le altre girano, vanno alle spalle, entrano e scappano, minacciano od osservano, secondo il carattere scritto nella loro scheda.
- **Come si usa:** `group_temper` nella scheda della creatura, numeri comuni in `src/resources/creatures/group_rules.tres`.
- **Misurato:** cloud, hodag, kappa e mapinguari per 40 s con `tools/godot/group_fight.tscn`: due o più attacchi insieme dal 17% del tempo a mai; attacchi da 30 a 14; chi non attacca si muove il 63% del tempo invece del 45%.
- **Limiti:** le creature non trovano la strada attorno a muri e burroni: se si bloccano, tornano indietro.

### Coppia di attrezzi con due metà diverse
- **Che cosa fa:** Un attrezzo composto da due pezzi diversi, uno per mano.
- **Stato:** in gioco. Per il compasso diviso di Scrivenhold.
- **Dove sta:** `src/data/weapons/weapon.gd`, `weapon_visual.gd`, `equipment_rig.gd`; colonna `PARTED` di `make_regional_resources.py`. Scheda dalla PR 883.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Esito in breve:** il compasso diviso ha l'arco in una mano e la vite nell'altra
- **Problema:** le armi gemelle mostravano due volte lo stesso modello.
- **Come funziona:** `Weapon.off_hand_scene` è il modello della seconda metà, in mano e sulla schiena; se manca resta tutto come prima.

### Appoggio e peso delle creature
- **Che cosa fa:** Le creature poggiano i piedi sul terreno vero e spostano il peso prima di una curva.
- **Stato:** in gioco. Su tutte le creature con `CreatureFooting`. Anche il kelpie (25/12/2026): il suo nodo resta in piano, la pendenza la dà l'appoggio.
- **Dove sta:** `src/gameplay/creatures/creature_footing.gd`, `creature_weight.gd`, `creature_soles.gd`; immagini in `production/qa/evidence/appoggio-creature/`. Scheda dalla PR 761.
- **Costo:** non misurato.
- **Fonte:** adattata (due video di YouTube, `docs/ricerche/video-youtube/README.md`).
- **Immagine:** [prima e dopo](../../production/qa/evidence/appoggio-creature/prima-dopo.jpg)
- **Esito in breve:** piedi a terra e corpo che anticipa le curve
- **Problema:** il gioco conosceva solo le ossa, non la pelle: tallone, dita e artigli finivano sotto terra (Humbaba fino a 28,7 cm quando parte), oppure il piede restava sospeso. Gambe tese al 100% con il ginocchio che scattava, corpo rigido nelle curve.
- **Come funziona:** di ogni piede si conoscono i punti della pianta (`creature_soles.tres`). Se entrano nel terreno si piegano le dita, poi si alza il piede; un piede d'appoggio scende finché tocca. La gamba resiste dal 94,5% e non supera il 98,5% della lunghezza (in aria resiste già dall'89%); il bacino si abbassa se serve; se la gamba non arriva più, la creatura fa un passo invece di trascinare il piede. `CreatureWeight` aggiunge testa e schiena che anticipano la curva e il tronco che si inclina in curva, in accelerazione e in frenata; durante un colpo si spegne da solo, e su una schiena lunga il busto si alza meno, perché le zampe davanti non si stacchino. Un corpo che corre a più di 11 gambe al secondo (il kappa) non pianta i piedi: resterebbero indietro in un fotogramma e il ginocchio frusterebbe.
- **Come si usa:** automatico. Se cambia il modello o lo scheletro di una creatura: `godot --headless --path . -s res://tools/godot/bake_creature_soles.gd -- nome`.
- **Come si controlla:** `tools/godot/creature_weight_bench.gd` misura la pelle vera su un percorso fisso (affonda, galleggia, scivola, gamba tesa, scatto del ginocchio); `film_creature.gd` ha la vista `feet` e l'azione `wheel` (curva di corsa).
- **Misurato (cloud, 25/12/2026), affondo massimo in camminata prima e dopo:** Humbaba 28,7 e 2,3 cm; Tarantasio 23,2 e 3,0; mapinguari 14,6 e 1,0; hodag 3,8 e 0,5. Piede d'appoggio più alto (Tarantasio): nel passo da 3,9 a 1,2 cm, in corsa da 9,2 a 4,8. Scatto del ginocchio in corsa: hodag da 47 a 23 gradi per fotogramma, kappa da 76 a 45, il livello delle clip da sole. Costo per creatura vicina: circa 0,35 ms di processore per hodag (prima 0,12) e 0,26 per Humbaba (prima 0,08), solo entro 45 m dalla camera. Nessuna memoria video in più. Non misurato sul PC.
- **Limiti:** il Tarantasio in curva stretta ha ancora piedi d'appoggio alti fino a 6 cm (gamba di 1,6 m). Le ginocchia di hodag e kappa in corsa sono rapide quanto le clip: per andare oltre vanno rifatte le clip. La pianta non segue la pelle che appartiene soprattutto alla tibia, che può sfiorare il terreno.

### Memoria della posa (animazione viva)
- **Che cosa fa:** Muscoli, pelle e pancia delle creature seguono il movimento con un piccolo ritardo.
- **Stato:** in gioco. Nel gioco su hodag, humbaba, kappa, mapinguari, sasabonsam, tarantasio, leshy, uomo selvatico, squonk e kelpie (dove arriva dopo il nodo "Footing"). Il prototipo resta in `prototypes/anim_viva/`.
- **Dove sta:** `prototypes/anim_viva/README.md`. Scheda dalla PR 719.
- **Costo:** Nel cloud, circa 0,2-0,3 ms di processore per creatura (29 ossa); oltre 60 m dalla camera si spegne. Memoria video in più per specie (la mappa): leshy 0,81 MB, hodag 0,65, kelpie 0,61, uomo selvatico 0,60, squonk 0,48, sasabonsam 0,58, tarantasio 0,56, humbaba 0,54, kappa 0,51, mapinguari 0,50; più pochi KB per ogni creatura. Costo sulla scheda video non ancora misurato.
- **Fonte:** inventata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/memoria-posa-cinque-creature.jpg)
- **Esito in breve:** carne e muscoli vivi su dieci creature
- **Problema:** le creature si muovono come statue snodate, e i materiali di Godot conoscono solo la posa di adesso.
- **Come funziona:** per ogni osso si tiene la posa "con inerzia" (una molla che reagisce solo ai cambi di velocità); una piccola texture la porta agli shader. Ne nascono carne che ondeggia e muscoli che si gonfiano. La mappa di quanto è molle ogni punto si ricava da sola dal modello, quando Godot lo importa. Code, criniere e barbe sono catene: ogni osso ruota soltanto, appeso a quello prima, così tengono lunghezza e spessore, e si appoggiano a terra invece di affondare.
- **Come si accende su una creatura:** `living_flesh = true` nel suo `.tres`, e `import_script/path="res://src/gameplay/creatures/living/living_import.gd"` nel `.glb.import` del modello con le ossa. Senza la seconda riga funziona lo stesso, ma il calcolo si fa al caricamento (circa mezzo secondo).
- **Come si tara un corpo:** tre valori nel `.tres` (leshy, uomo selvatico, squonk e kelpie, che non hanno un `CreatureData`, li tengono nella costante `FLESH` del loro script). `living_give` è quanto cede la carne (1,2 il normale, meno per corpi asciutti o corazzati), `living_muscle` quanto si gonfia un muscolo quando il giunto si piega (0,18), `living_frequency` quanto è svelta a tornare (1,9; un colosso sta fra 1 e 1,5).
- **Come si evitano gli strappi:** il passaggio fra rigido e molle è graduale, con una pendenza massima calcolata all'importazione, così un guscio non si stacca dalla pelle. Il muscolo spinge in fuori dall'asse dell'osso e non lungo la normale, altrimenti i ciuffi di pelo si gonfiano. Le ossa si riconoscono per parole intere del nome (`forearm` non è un `ear`).
- **Come si controlla:** `tools/film/memoria_posa.tscn` filma la creatura contro Wren con e senza (`memoria=si|no`); `prova=si` le fa eseguire i suoi attacchi in fila.
- **Attenzione:** uno strato steso sulla pelle (preavviso, macchia) va vestito con `creature.living.dress(materiale, variante)`, altrimenti resta fermo mentre la carne si muove.
- **Immagini:** `production/qa/evidence/memoria-posa-cinque-creature.jpg` e `memoria-posa-leshy-uomo-selvatico-squonk.jpg`, `memoria-posa-kelpie.jpg`.
- **Limiti:** vettori di movimento (TAA, FSR2) non aggiornati, da provare sul PC.
- **Messi da parte (25/12/2026):** volume alle articolazioni (dual quaternion) e carne che si schiaccia a terra. Dimezzano il volume perso ai giunti (hodag dal 5,2% al 2,6%), ma dalla stessa inquadratura si nota poco. Da riprendere quando una creatura si sdraia o cade di peso: filmato e codice in `animazioni/memoria-posa/` tra i file del progetto.
- **Scartata:** la pennellata d'inchiostro sui colpi (Valerio, 25/12/2026): si leggeva come una macchia nera sul corpo. Vedi I-163.
- **Provato: Pennellata d'inchiostro sui colpi:** scartata. Valerio: sembra una macchia nera sul corpo.
- **Provato: Volume alle articolazioni (dual quaternion):** messa da parte. la differenza si nota poco.

### Passaggi per inerzia dei paesani
- **Che cosa fa:** I paesani passano da un gesto all'altro senza strappi.
- **Stato:** in gioco.
- **Dove sta:** `src/gameplay/villagers/villager_blend.gd`; misura con `tools/godot/villager_motion_audit.tscn`. Scheda dalla PR 744.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Esito in breve:** movimenti bruschi da 51 a 11
- **Problema:** la dissolvenza tra due clip strappa se arriva un terzo gesto prima che sia finita, e i paesani cambiano gesto di continuo.
- **Come funziona:** al cambio di clip si misura, osso per osso, quanto il corpo è lontano dalla posa nuova e a che velocità andava. La clip nuova parte subito e la differenza svanisce come una molla senza rimbalzo.
- **Come si usa:** da sola, dentro `Villager.play()`. Durata in `blend_time` di `villagers.json`. Dopo uno spostamento fuori vista si chiama `blend.forget()`.
- **Misurato:** cloud, Pianure, 8 persone per 60 secondi: movimenti bruschi delle ossa da 51 a 11.
- **Limiti:** costa solo nel mezzo secondo dopo un cambio; le creature e Wren hanno sistemi propri.

### Transizioni a inerzia e piedi a terra di Wren
- **Che cosa fa:** Wren cambia passo senza scatti e il piede d'appoggio resta fermo a terra.
- **Stato:** in gioco.
- **Dove sta:** `src/gameplay/player/inertial_blend.gd`, `foot_planter.gd`; per creature e paesani `creature_footing.gd` e `villager_footing.gd`.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Esito in breve:** il piede d'appoggio non scivola
- **Problema:** le dissolvenze fra due clip facevano scivolare il piede d'appoggio e strappavano le pose (E-104, E-105, E-107).
- **Come funziona:** la clip nuova parte subito e la differenza con la posa vecchia svanisce da sola. Il piede in appoggio resta piantato: il ginocchio si ricalcola con un verso di piega fisso.
- **Come si usa:** da sola. Banco comune: `tools/godot/wren_bench.md`.
- **Misurato:** scivolamento mediano del piede d'appoggio: camminata da 0,23 a 0,00 m/s, corsa da 0,83 a 0,00 (numeri della PR 580, riportati in ERRORI.md).
- **Limiti:** una clip si giudica nel gioco, dopo la mescolanza; la posa si legge dopo i modificatori dello scheletro (E-106).

### Piedi sui gradini veri
- **Che cosa fa:** Posa ogni scarpone sulla pedata giusta e piega la gamba senza scatti.
- **Stato:** nel porto di prova. Usata nel porto di prova.
- **Dove sta:** [codice](../../src/gameplay/player/foot_planter.gd). PR 889.
- **Costo:** non misurato.
- **Fonte:** nostra.
- **Come funziona:** Piedi sui gradini veri (`FootPlanter.follow_steps`): l'altezza del gradino resta nel mondo, lo scarpone si sposta sulla pedata per non entrare nell'alzata, la gamba si apre e si piega a velocità limitata.
- **Esito:** Errore mediano sotto la suola vicino a 0; punta nell'alzata da 10 cm a quasi 0 al passo; ginocchio da 64° a 36° per fotogramma scendendo di corsa. Scartato: altezza misurata dal corpo che sale (ritardo di 10-18 cm). Le misure dello scarpone sono due valori da rifare con il corpo nuovo la quota del piede va tenuta nel mondo: misurata dal corpo che sale a 2 m/s e poi ammorbidita, restava indietro di 10-18 cm. Solo il salto da un gradino all'altro si ammorbidisce; il bacino scende quanto serve alle gambe. Niente misure del corpo scritte a mano: vale per ogni scheletro.

### Studio di animazione da video
- **Che cosa fa:** Ricava una prima animazione da un video.
- **Stato:** in prova. Lo strumento è in `main` (PR 687), nessuna clip nuova è ancora nel gioco.
- **Dove sta:** PR 687.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Esito in breve:** la profondità da una sola camera è debole
- **Problema:** i movimenti ricavati da un video hanno buchi, tremolio, piedi che scivolano e parti che la camera non ha visto.
- **Come funziona:** un modello 3D (GEM-X) ricava il corpo, MediaPipe le dita e dice che cosa si è visto davvero. Ogni articolazione ha una confidenza: sotto 0,5 è "non misurata". Poi si pulisce in ordine: buchi, scatti, chiusura del ciclo, filtro dove il moto è lento, limiti delle articolazioni, terreno, peso, piedi. Infine si riporta sullo scheletro di Wren.
- **Come si usa:** `tools/mocap/studio/` e il pannello di confronto `tools/godot/anim_studio/` (ognuno ha il suo README).
- **Trappola nota:** un video a 24 fps portato a 30 ripetendo un fotogramma fa pulsare il movimento ogni 5. Si passano solo i fotogrammi veri e si ricampiona a 30; di ogni clip si controlla il ritmo, non solo le pose (E-129, la riga sulla pulsazione).
- **Regole del video:** camera fissa, una persona, fondo liscio, abiti aderenti, figura intera.
- **Misurato:** nelle prove 2D e 3D differiscono sugli arti di 8-26 gradi (mediana): la profondità da una sola camera è debole.
- **Limiti:** un controllo che non si può misurare non conta come superato. Nel gioco entrano solo le animazioni.
- **Licenze e tecniche complete:** [tech/studio-animazione-licenze.md](../tech/studio-animazione-licenze.md). Le clip vanno dichiarate nel modulo IA di Steam.

### Ossa di torsione e mezze ossa alle giunture
- **Che cosa fa:** Aggiunge ossa di aiuto perché polsi, gomiti e ginocchia non si strizzino piegandosi.
- **Stato:** in prova. Su tubi con le misure di Wren (27/12/2026). In Godot la calcola `LimbHelpers`, che nelle sette pose coincide con Blender entro 0,02 mm. Non è ancora attaccato a nessun personaggio: il Wren di oggi non ha queste ossa.
- **Dove sta:** `tools/blender/wren/scheletro.py`, `src/gameplay/player/limb_helpers.gd`, [pagina](https://claude.ai/artifact/F9bP5nu6Tzt8Rsias4RbbP). PR 887.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Esito in breve:** braccia e gambe non si strizzano più nelle pose estreme
- **Problema:** con le 53 ossa di oggi, girando la mano di 85° il polso scende al 54% della sezione e il ginocchio piegato al 42%.
- **Come funziona:** tre ossa per tratto di arto distribuiscono il giro attorno all'asse. Un osso per giuntura gira della metà della piega e spinge di pochi millimetri verso l'esterno. Conta la sfumatura dei pesi: deve avere il massimo piatto, non a punta, altrimenti il ginocchio diventa uno spigolo.
- **Risultato:** sezione al 94% nelle torsioni, 74-89% nelle pieghe; volume fra 93 e 98% in sette pose.
- **Limiti:** resta una piccola fessura dietro il ginocchio a 130°, da chiudere con i pesi della maglia vera. L'osso di correzione deve avere gli stessi assi dell'osso che lo comanda.

### Impugnatura per contatto
- **Che cosa fa:** Chiude le dita di Wren sul manico finché lo toccano, senza entrarci.
- **Stato:** in prova.
- **Dove sta:** [confronto](../../production/qa/evidence/wren-definitivo/riepilogo-notte.jpg), punto 5. PR 890.
- **Costo:** non misurato.
- **Fonte:** inventata
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/wren-definitivo/riepilogo-notte.jpg)
- **Esito in breve:** dita e pollice si chiudono da soli sul manico, pose uguali alla tavola
- **Problema:** chiudere a mano 15 falangi su un manico ovale lascia dita sospese o dentro il legno.
- **Come funziona:** le falangi diventano capsule con il raggio letto dalla mesh, il manico un ovale. Un calcolo ai minimi quadrati cerca insieme posizione del manico nel palmo e piega di ogni dito, finché toccano senza entrare. Poi il pollice si posa su indice e medio. Il risultato sono gradi per osso e la posizione della spada rispetto alla mano.
- **Come si usa:** `python tools/blender/wren/corpo/19_impugna.py`, controllo con `prova_presa.py`.
- **Misurato:** mano destra, cloud, 28/12/2026: 342 punti a meno di 1,5 mm dal manico, 19 oltre 2 mm dentro, massimo 6,3 mm.
- **Limiti:** provata la mano destra. La sinistra è calcolata ma non guardata. Per lance e pugnali basta cambiare i due semiassi, ma non è stato provato.

### Pesi da un corpo pieno
- **Che cosa fa:** Decide quale osso muove ogni punto degli abiti, anche dove sono vuoti o sovrapposti.
- **Stato:** in prova.
- **Dove sta:** `tools/blender/wren/corpo/18_collega.py`, pose in `pose.py`. PR 890.
- **Costo:** non misurato.
- **Fonte:** inventata
- **Esito in breve:** il calore delle ossa passa anche negli abiti vuoti e sovrapposti
- **Problema:** i pesi automatici di Blender su abiti vuoti e sovrapposti danno schegge: il lato interno vede l'osso e quello esterno no.
- **Come funziona:** tutti i pezzi diventano una griglia di voxel da 7 mm, riempita fetta per fetta. I pesi automatici si calcolano su questo corpo pieno, e ogni vestito li legge con una media dei punti vicini: fodera e stoffa si muovono insieme. Torsione, correzioni di gomito e ginocchio e ossa della giacca si ricavano dopo, con una formula.
- **Lezione:** il braccio alzato trascinava il fianco della giacca. Oltre 15 cm dall'osso del braccio, 10 nel farsetto, il peso torna al busto. La distanza però non basta: a riposo il braccio è vicino al fianco. Ora il taglio segue la linea dell'ascella e i pesi si sfumano lungo la stoffa, non nello spazio. La cintura segue solo il bacino: se la muovono anche le cosce, borsa e pendenti si staccano quando ci si accovaccia. La giacca chiede 8 ossa per punto: con 4 il bordo si frastaglia.

### Camminata dal movimento catturato
- **Che cosa fa:** Una camminata ricavata da un movimento umano catturato, con i piedi fermi a terra.
- **Stato:** in prova. In attesa del parere di Valerio.
- **Dove sta:** `tools/blender/wren/anima/`, con le correzioni a mano in `REGOLE`. PR 890.
- **Costo:** non misurato.
- **Fonte:** pratica comune, script nostro; cattura CMU 39_04 ([credito](../third-party/art-assets.md))
- **Problema:** una cattura portata così com'è non si ripete senza scatto, il piede scivola e la punta entra nel terreno, perché attore e personaggio hanno gambe e scarpe diverse.
- **Come funziona:** ogni segnale della cattura diventa una somma di poche onde, quindi il ciclo si chiude da sé e si ricampiona a 60 fotogrammi. Il piede si ricostruisce sulla suola vera dello scarpone: tallone, pianta, giuntura, punta, alla velocità del terreno. Il bacino descrive un arco sopra la gamba d'appoggio, la gamba si chiude con due ossa. Giacca, borsa, pendenti, capelli e polsi arrivano in ritardo, come molle.
- **Misurato:** ciclo di 1,067 s, 1,36 m/s, falcata 1,45 m. In appoggio il piede scivola meno di 0,8 mm a fotogramma, tranne il primo contatto; la suola non scende sotto −1 mm.
- **Scartate:** circa 50 catture (passo irregolare, braccia diverse fra loro, curva). 100STYLE Neutral è lenta, 0,77 m/s, e curva.
- **Corsa (28/12):** stesso script, regole `VELOCE`, cattura CMU 102_10 (fotogrammi 8-85). Ciclo di 0,567 s, 6,02 m/s come deciso da Valerio, falcata 3,40 m. In appoggio il piede scivola al massimo 1,9 mm a fotogramma.
- **Gomiti nella corsa (29/12):** l'attore tiene le braccia sempre dietro (fino a 85° dalla verticale). `braccia_avanti` sposta in avanti tutta l'oscillazione di 32°: da 18° davanti a 54° dietro, con il gomito 15 cm sotto la spalla.

### Mani naturali nel passo
- **Che cosa fa:** Orienta palmi e dita in modo naturale mentre Wren cammina.
- **Stato:** in prova. Rifatte il 29/12 dopo il parere di Valerio ("inchiodate a paletta") e approvate lo stesso giorno, "per il momento".
- **Dove sta:** `tools/blender/wren/anima/mani.py`; `dita_vive.py` rifà le sole dita di una mossa già pronta. PR 890.
- **Costo:** non misurato.
- **Fonte:** inventata
- **Problema:** le mani catturate erano piatte e con i palmi indietro: la cattura non ha le dita, e il giro del polso era preso rispetto a una posa neutra diversa dalla nostra.
- **Come funziona:** si dice nel mondo dove guarda il palmo (la coscia, un po' indietro) e lo si porta sulla mano con il pollice avanti. Le dita stanno raccolte a cascata, più chiuse verso il mignolo.
- **Contro l'effetto paletta:** ogni dito ha una piega diversa in ogni nocca (indice quasi dritto, mignolo il più chiuso), il pollice sta staccato dall'indice, il polso cade un poco. Ogni dito si muove di 4° per conto suo, con tempi diversi fra le due mani.

### Pose chiave costruite da zero
- **Che cosa fa:** Costruisce le pose di un colpo a mano, senza movimento catturato, per approvarle ferme prima di animarle.
- **Stato:** in prova. Le sei pose del colpo pesante sono approvate da Valerio (29/12); il colpo animato aspetta il suo parere.
- **Dove sta:** `tools/blender/wren/anima/chiavi.py` (pose), `colpo_chiavi.py` (movimento), scheda `anima/schede/pesante_pose.json`, scatti con `prototypes/wren-animazioni/prova.tscn`. PR 890.
- **Costo:** nessuno in gioco.
- **Fonte:** pratica comune, script nostro
- **Problema:** il primo colpo pesante veniva da una battuta di baseball, con mani e lama guidate sopra un corpo che faceva altro: senza coordinazione né peso.
- **Come funziona:** la scheda dice dove stanno bacino, busto, testa, piedi, mani e lama. I piedi piatti restano a terra e il tallone si alza ruotando sull'avampiede; gambe e braccia si chiudono con due ossa; la clavicola accompagna la mano; tutte e due le mani tengono il manico.
- **Limiti del polso:** lo script misura piega e giro di ogni polso e cerca come girare il pugno sul manico. Sopra i 50° circa la posa si corregge spostando mani, lama e gomiti.
- **Misurato (sei pose):** mani sul manico entro 0,1 mm, polsi fra 1° e 57°, lama ad almeno 30 mm dal corpo.
- **Braccio davanti al petto:** se il braccio attraversa il petto oltre il davanti (provato a 85°) la manica rientra nella giacca. Lo script stampa l'angolo (`traversa`); sotto i 30° circa la spalla resta pulita, senza toccare scheletro e pesi.
- **Dalle pose al movimento:** `colpo_chiavi.py` dà a ogni parte i suoi tempi (`schede/pesante_tempi.json`): parte il bacino, poi petto, mani e lama. Il pugno gira lungo gli archi fra le chiavi, il piede dietro ruota sull'avampiede. Durata 1,55 s, impatto a 0,645 s, punta a 21-22 m/s, filo entro 15° dalla direzione del moto, lama mai a meno di 30 mm dal corpo.
- **Fonti lette:** [colpi di spada a due mani](../ricerche/colpi-di-spada/README.md).

### Salti da pose chiave agganciati a un'altra mossa
- **Che cosa fa:** Costruisce salto lungo in corsa e discesa dall'alto, che partono e finiscono dentro corsa o posa ferma senza scatti.
- **Stato:** in prova. Discesa dall'alto approvata da Valerio (29/12). Il salto lungo era "troppo alla Matrix, da atletica": rifatto più basso e pesante, approvato ("decisamente meglio", 29/12).
- **Dove sta:** `tools/blender/wren/anima/salti.py`, schede `salto_lungo.json` e `discesa.json`, scena `prototypes/wren-animazioni/salti.tscn`. PR 890.
- **Costo:** nessuno in gioco oltre alla clip.
- **Fonte:** inventata, si appoggia alle pose chiave
- **Problema:** un salto costruito a parte non si attacca alla corsa: gambe e braccia si trovano in un punto diverso del passo.
- **Come funziona:** le prime e le ultime chiavi sono fotogrammi veri della corsa o della posa ferma, quelle in mezzo sono pose date a mano. Il salto lungo stacca di sinistro e atterra di destro, così il passo continua da dove era. I piedi si muovono dal punto sotto l'avampiede: il tallone sale e scende senza farli scivolare. Giacca, capelli e dita ai due capi tornano quelli della mossa vicina.
- **Tempi:** gravità del gioco, 9,8 che in discesa vale 1,6 volte. Salto lungo con spinta propria di 3,2 m/s: 0,58 s di volo, 52 cm di altezza. Con i 5 m/s del salto normale restava in aria 0,91 s e arrivava a 1,28 m: nessuno salta così in corsa, e nessuna posa lo rende credibile. Discesa da 3 m: 0,75 s di volo.
- **Quanto salta:** 4,4 m da punta a punta di piede. Un varco credibile è di circa 3 m fra i bordi, 3,5 al limite. Dopo il bordo servono 4-5 m liberi: per i varchi corti del porto (1,8 m sulla cengia, 2,2 m previsti fra gli scogli del relitto) manca ancora un arrivo che si fermi in circa 2 m, oppure si usa il salto normale.
- **Arrivo pesante:** la velocità scende da 6 a 4,2 m/s, un passo di recupero, poi la corsa riprende. La scheda dà il profilo (`velocita`) e lo script scrive i metri percorsi a ogni fotogramma (`salto_lungo_moto.json`): il gioco deve seguirli, altrimenti il piede scivola.
- **Misurato:** punta del piede d'appoggio ferma entro 1 mm nel salto lungo e 2 nella discesa; mani e avambracci fuori dai vestiti nel salto lungo, nella discesa al massimo 5 mm lontano dai capi della clip.

### Scavalco dei muretti
- **Che cosa fa:** Porta Wren sopra un muretto in corsa: mano sinistra e piede destro sulla pietra, la gamba sinistra passa in mezzo.
- **Stato:** in prova. Prime e seconde pose respinte da Valerio (29/12): gambe innaturali e deformi. Le terze, ricavate da riprese vere, [approvate](../../production/qa/evidence/wren-definitivo/scavalco-terze-pose.jpg) lo stesso giorno, tranne il ginocchio destro della quarta, poi corretto. Approvato anche il [movimento](../../production/qa/evidence/wren-definitivo/scavalco-animazione.jpg). Nel gioco dal 29/12 sul Wren di oggi ([come](#mosse-nuove-nel-gioco-di-oggi)).
- **Dove sta:** `tools/blender/wren/anima/scavalco.py` (movimento), `scavalco_pose.py` (pose ferme), `appoggia_giacca.py`, scheda `anima/schede/scavalco.json`. I `.blend` stanno nei file del progetto, `wren/animazioni/definitive-2912/`. PR 890.
- **Costo:** nessuno in gioco oltre alla clip.
- **Fonte:** [24 scavalchi veri misurati, guide di tecnica](../ricerche/scavalco/README.md); le pose sono scritte da noi, nessun movimento è copiato
- **Problema:** il nuovo Wren non ha lo scavalco, e le catture disponibili saltano senza mani.
- **Come funziona:** le pose si danno nel mondo del muretto (0,9 m di altezza, 0,5 di profondità), partendo dal bacino e dal peso. La mano poggiata e il piede d'appoggio restano fermi sulla pietra; una gamba libera si dà per angoli (`gamba_L`, `gamba_R`: anca avanti, in fuori, giro, ginocchio, caviglia, dita), così non può uscire dai limiti per caso. Stacca di sinistro e atterra di sinistro, come nelle riprese.
- **Perché le seconde erano deformi:** la coscia sinistra andava all'indietro di 136° e 154° (naturale 17°) e la destra era girata di 158° su se stessa. `gamba` in `salti.py` ricavava il lato del ginocchio dalla coscia e lo ribaltava quando questa superava il punto da guardare; ora lo ricava dalla linea fra anca e caviglia. [Diagnosi](../../production/qa/evidence/wren-definitivo/scavalco-diagnosi-gambe.jpg). Il ginocchio aveva anche un difetto del modello: [scheda](wren.md#ginocchio-e-risvolto-dello-stivale).
- **Controllo:** `tools/blender/wren/anima/angoli_gambe.py` stampa gli angoli di ogni giuntura accanto a quelli naturali ([fonti](../ricerche/scavalco/README.md)).
- **Misurato:** in tutto il movimento di bozza nessuna parte del corpo nel muretto (un fotogramma su tre) e mani fuori dai vestiti; piede d'appoggio sulla pietra entro 1 mm. Da rifinire: palmo staccato fino a 23 mm per circa 0,1 s, ginocchio a 142° in pochi fotogrammi (naturale 138°, atleti 144°). Dallo stacco all'arrivo 0,77 s.
- **Movimento:** entra dalla corsa e ne esce. Lo script sposta le pose sulla cima chiesta (0,35, 0,9 e 1,2 m), poi misura la mesh in ogni fotogramma e corregge finché stivali, braghe e mano non entrano nella pietra né nel terreno. La clip resta sul posto; `<uscita>_moto.json` dà i metri percorsi, la distanza dal muretto e i tempi delle fasi. Il gioco mescola le tre altezze.
- **Misurato sul movimento:** 96 fotogrammi, dallo stacco all'arrivo 0,67 s; niente nella pietra o nel terreno alle tre altezze; mano a non più di 16 mm dalla pietra; piede poggiato fermo; ginocchio destro al massimo 129°, sinistro 135° (atleti 144°).
- **Giacca:** le ossa dei lembi seguono il petto, quindi a busto piegato l'orlo restava dritto in aria. `appoggia_giacca.py` fa cadere i lembi che guardano in alto finché toccano farsetto o braghe.
- **A schiena curva:** i lembi ruotano e scorrono con la schiena; prima la giacca si apriva come un guscio (E-283).
- **Trappola:** nella versione più leggera del farsetto manca la schiena, perché la giacca la copre: per sapere dove si posa l'orlo serve quella intermedia.
- **Limite:** muretti profondi fino a circa 0,6 m; il gioco ne permette fino a 1 m.

### Arrampicata su parete
- **Che cosa fa:** Fa salire Wren su una parete con gli appigli: mano destra, mano sinistra, piede sinistro, piede destro.
- **Stato:** in prova. Pose e movimento approvati da Valerio (29/12). Nel gioco dal 29/12 sul Wren di oggi ([come](#mosse-nuove-nel-gioco-di-oggi)).
- **Dove sta:** `tools/blender/wren/anima/arrampicata.py` (movimento), `parete_pose.py` (pose ferme), scheda `anima/schede/arrampicata.json`. PR 953.
- **Costo:** nessuno in gioco oltre alla clip.
- **Fonte:** [quattro fotogrammi di una scalatrice vera e misure sulla sbarra](../ricerche/arrampicata/README.md)
- **Problema:** il nuovo Wren non ha l'arrampicata.
- **Come funziona:** le curve passano per le quattro pose e si chiudono in un ciclo di 1,4 s che sale di 0,69 m. Mani e punte in appoggio hanno un punto fisso sulla pietra; nel passo si staccano, partono e arrivano piano. Le dita si aprono in volo e si chiudono sul bordo. Lo script misura quanto stivali e vestiti entrano nel muro e scosta piedi e bacino finché non entra niente.
- **Misurato:** 84 fotogrammi; mani e piedi a 0 mm dalla presa; niente nel muro oltre 3 mm; ginocchia al massimo a 129°; giro massimo di un osso 13° per fotogramma.
- **Differenza dalle pose:** la mano sinistra sta 4 cm più in fuori e il piede sinistro 3 cm più in dentro, perché il piede non urti l'appiglio lasciato dalla mano.
- **Nel gioco:** la clip sale a 0,49 m/s; `climb_speed` è sceso da 1,5 a 0,75, quindi va una volta e mezza più in fretta.
- **Limite:** solo salita; discesa e spostamento di lato mancano. Servono pietre che sporgono circa 5 cm.

### Appiglio e risalita sul bordo
- **Che cosa fa:** Porta Wren da appeso al bordo a in piedi sopra, già in cammino.
- **Stato:** in prova. Pose approvate da Valerio (29/12); il movimento per lui va bene per ora, ma lo vuole più faticoso: da rifare dopo venerdì. Nel gioco dal 29/12 sul Wren di oggi ([come](#mosse-nuove-nel-gioco-di-oggi)).
- **Dove sta:** `tools/blender/wren/anima/appiglio.py` (movimento), `parete_pose.py` (pose ferme), scheda `anima/schede/appiglio.json`. PR 953.
- **Costo:** nessuno in gioco oltre alla clip.
- **Fonte:** [fotogrammi veri posa per posa](../ricerche/arrampicata/README.md)
- **Problema:** il nuovo Wren non sa risalire un bordo alto.
- **Come funziona:** bacino e busto passano per le sei pose più una di passaggio. Mani e piedi hanno una tabella di contatti: fermi sulla pietra finché poggiano, poi viaggiano e riatterrano. I palmi si staccano dal polso, le dita per ultime. L'uscita entra nella camminata col piede già a terra. Appeso ha le mani pari, così da lì potrà partire anche di lato.
- **Misurato:** 3 s in tutto, in piedi dopo 2,3; mani a non più di 1 cm dalla presa, e solo mentre si staccano; vestiti e stivali fuori dalla pietra (3 mm al massimo), polpastrelli dentro di 9 mm nel cambio di presa; ginocchio al massimo a 141°, anca a 146°; giro massimo di un osso circa 10° per fotogramma.
- **Limite:** il video dell'uscita è su un muretto con rincorsa: la trazione da appeso è più lenta e i suoi tempi sono una scelta nostra. Accovacciato, la linguetta davanti resta in parte coperta dalla coscia.
- **Trappola:** con mani e piedi insieme sul bordo l'anca si chiudeva oltre 165° e la coscia si schiacciava. Bacino meno inclinato, schiena più curva e ginocchia fra le braccia.
- **Nel gioco:** la clip resta sul posto; `<uscita>_moto.json` dà i metri in avanti e in alto e la distanza dal muro.
- **Confronto:** [le sei pose](../../production/qa/evidence/wren-definitivo/appiglio-pose.jpg)

### Mosse nuove nel gioco di oggi
- **Che cosa fa:** Porta scavalco, arrampicata e risalita sul bordo nel gioco, prima che ci sia il nuovo Wren.
- **Stato:** in prova. Montate il 29/12; aspettano il parere di Valerio con il gioco in mano.
- **Dove sta:** `tools/blender/wren/anima/al_gioco.py` le porta sullo scheletro di oggi; clip e strade in `assets/art/3d/characters/wren/char_wren_moves.glb` e `.json`; `src/gameplay/player/wren_moves.gd`, `player_traversal.gd`, `player_animator.gd`; valori in `src/data/player_stats.gd`. PR 953.
- **Costo:** 0,6 MB di clip, nessuna texture. Millisecondi non misurati.
- **Fonte:** inventata; le mosse sono le tre schede qui sopra e sotto
- **Problema:** il gioco spingeva il corpo a velocità costante e la clip andava per conto suo: mani e piedi scivolavano. Il nuovo Wren (102 ossa, 1,80 m) non è ancora montato; quello di oggi ne ha 53 ed è alto 1,70 m.
- **Come funziona:** la mossa si riduce del 12% intorno al punto toccato e braccia e gambe si ricalcolano perché mani e piedi restino sulla pietra. Nel gioco il corpo percorre la strada scritta nel `.json` e la clip sta sempre allo stesso istante della strada. Lo scavalco sceglie la clip più vicina all'altezza del muro (0,35, 0,9 o 1,2 m). In parete la clip avanza con i metri saliti.
- **Valori cambiati:** salita da 1,5 a 0,75 m/s, con più presa prima di stancarsi; lo scavalco parte fino a 1,1 m dal muro (`vault_reach`) e dura quanto la clip: `vault_time` non c'è più; la risalita dura circa 2,5 s (`ledge_rate`).
- **Controllo:** `tests/unit/player/test_wren_moves.gd` e `tests/integration/player/test_traversal.gd`. [Fotogrammi in Godot](../../production/qa/evidence/wren-definitivo/mosse-nel-gioco-godot.jpg).
- **Limite:** la scala a pioli usa ancora le clip vecchie. Di lato in parete si ripete la salita. Accovacciato sul bordo l'asta della lancia sfiora la testa. Le mani si agganciano al muro, non alle singole pietre.

### Presa della spada nel gioco
- **Che cosa fa:** tiene le mani di Wren chiuse sull'impugnatura come mani vere, a una mano e a due, con i polsi entro gli angoli di una persona.
- **Stato:** in gioco, approvata da Valerio (D-155). La prima versione (PR 1128) era stata respinta: pollice allungato e polsi innaturali.
- **Dove sta:** `src/gameplay/player/sword_grip.gd`, con i dati `wren_impugnatura.json` calcolati da `impugna.py`; braccia delle clip da `polsi.py`; misure con `presa.py` e `misura_presa.py`, foto con `tools/godot/sword_grip.gd` ([gioco](../../tools/blender/wren/gioco/README.md)).
- **Costo:** 15 ossa girate e una lettura della posa a fotogramma, nessuna texture, nessun osso nuovo. Millisecondi sul PC non misurati.
- **Fonte:** nostra; il riferimento è la tavola approvata della presa a una mano.
- **Immagine:** [riferimento, prima e dopo](../../production/qa/evidence/wren-impugnatura/0-riferimento-prima-dopo.jpg), [mano destra](../../production/qa/evidence/wren-impugnatura/1-mano-destra.jpg), [due mani](../../production/qa/evidence/wren-impugnatura/2-due-mani.jpg), [figura intera](../../production/qa/evidence/wren-impugnatura/3-figura.jpg), [con e senza scheletro dedicato](../../production/qa/evidence/wren-impugnatura/4-scheletro-dedicato.jpg)
- **Problema:** la spada stava di traverso alla mano (89 gradi) e lontana dal palmo. Per arrivarci il pollice si piegava di lato, girato alla base di 61-89 gradi, e la pelle si tirava fino a 2,75 volte; i polsi compensavano.
- **Come funziona:** il manico attraversa il palmo in diagonale (57 gradi), il pollice si piega solo come un pollice vero e si chiude sull'indice. La sinistra è la stessa presa allo specchio, 13 cm più in basso e girata di 120 gradi attorno al manico. Nei colpi la spada resta dov'era, fotogramma per fotogramma: si ricalcolano spalla, gomito, avambraccio e polso, scegliendo la strada che costa meno entro i limiti umani. Nelle altre mosse il polso gira di circa 15 gradi per tenere bassa la punta.
- **Misurato (2/1/2027, cloud, nel gioco, un fotogramma ogni 3):** piega massima del polso destro: colpo leggero da 54 a 41 gradi, pesante da 69 a 37; sinistro nel pesante da 69 a 29 circa. Da fermo da 24 a 13, in cammino da 35 a 25, in corsa da 28 a 19. Pelle del pollice: massimo da 2,75 a 1,78. Pelle dentro il manico al massimo 4,8 mm a destra e 6,4 a sinistra, guardia mai toccata. Fra le due mani restano 5 mm.
- **Scheletro dedicato, provato e scartato:** su una copia, 8 mezze ossa in più (polso e tre giunture del pollice per lato) con pesi rifatti. Stessa immagine, pelle del pollice 1,77 invece di 1,78. L'avambraccio ha già tre ossa di torsione per lato. Memoria: 0,5 kB in più; 8 ossa in più da calcolare a fotogramma.
- **Trappole:** una sola posa giusta non basta, perché il polso sbaglia negli altri fotogrammi: si misura tutta la mossa. La sinistra specchiata senza girarla attorno al manico porta il polso a 62 gradi. Le pose lette fuori dal segnale `skeleton_updated` non hanno i modificatori. La spada nel fodero va letta allo stesso istante della mano.
- **Limiti:** estrazione e rinfodero sono rifatti a parte, nella [loro scheda](#estrazione-e-rinfodero-della-spada). Nel colpo leggero la sinistra libera passa fino a 15 cm più in là di prima: così non attraversa più spada e mano destra (prima fino a 14 mm dentro).

### Due pose da fermo con la spada
- **Che cosa fa:** con la spada in mano Wren sta calmo, con la sinistra sul fodero, oppure in allerta, con le ginocchia piegate; passa da una posa all'altra con un passo.
- **Stato:** in gioco. Approvata da Valerio sul video il 2/1/2027 (D-156).
- **Dove sta:** clip da [`attesa.py`](../../tools/blender/wren/gioco/attesa.py); scelta in `src/gameplay/player/sword_stance.gd` (il comando per i nemici è `player.real_wren.stance.alert = true`), piedi in `src/gameplay/player/stance_steps.gd`; foto, film e misure con `tools/godot/wren_stance.gd`.
- **Costo:** 1,9 MB di clip; nessuna texture, nessun osso nuovo. Il calcolo dei due passi lavora solo per circa un secondo quando si ferma. Millisecondi sul PC non misurati.
- **Fonte:** nostra; il riferimento sono le due tavole approvate.
- **Immagine:** [tavola, prima e dopo](../../production/qa/evidence/wren-posa-spada/1-nel-gioco.jpg)
- **Problema:** da fermo la spada era un'aggiunta alla posa di sempre: braccia lungo i fianchi e nessuna differenza fra quiete e pericolo.
- **Come funziona:** si decide dove stanno bacino, busto, testa, piedi e spada, poi gomiti e ginocchia si ricavano cercando il polso più comodo. Respiro (15 al minuto da calmo, 25 in allerta), peso e sguardo sono onde che tornano al punto di partenza. Il piede sinistro è nello stesso punto in tutte le pose, quindi fra una e l'altra basta un passo del destro. Dopo un colpo, una camminata o una corsa i piedi sono altrove: `StanceSteps` li tiene dove sono e li porta al posto uno alla volta.
- **Quando:** allerta se `stance.alert` è acceso, se una creatura ha Wren come bersaglio, o per 4 s dopo un colpo (`sword_guard_time`); poi calmo. I 3 s del rinfodero (`sword_sheathe_time`) partono quando è arrivato nella posa calma: dall'ultimo colpo al rinfodero passano circa 8 s invece di 3. Estratta con il suo tasto, la spada resta fuori.
- **Misurato (2/1/2027, cloud, nel gioco, ogni fotogramma):** piedi che scivolano entrando in posa: al massimo 11 mm, contro 262 della posa di prima. Polso destro 27 gradi da calmo e 15 in allerta, 35 nel passaggio; sinistro 8 e 35. Punta ad almeno 25 cm da terra. Mano sinistra dentro il fodero: 3 mm al massimo da calmo, mentre estrae e mentre rinfodera (la pelle che cede), contro 8,9 di prima.
- **Trappole:** coscia e stinco girati di mezzo giro sembrano quasi giusti nelle foto da ferme, ma nei passaggi i piedi volano: confrontare le ossa con una clip buona. Un passaggio che finisce dove comincia il ciclo non vuole un'altra fusione, che farebbe scattare la mano mentre estrae. In allerta la coscia alzata entra nel fodero: lì pende 17 gradi più in fuori.
- **Limiti:** nei distacchi più veloci (un colpo, l'inizio di una camminata, l'estrazione affrettata) un dito può ancora sfiorare l'interno del fodero per 1-3 fotogrammi. Camminata e corsa con la spada non cambiano. Da accovacciato le due pose non ci sono.

### Mano sinistra sul fodero
- **Che cosa fa:** la sinistra tiene il fodero come una mano vera: palmo sulla faccia esterna, dita attorno al bordo davanti, pollice appoggiato, tutto sotto la bocca.
- **Stato:** in gioco. Corregge un difetto visto da Valerio; approvata il 2/1/2027.
- **Dove sta:** presa da [`fodero.py`](../../tools/blender/wren/gioco/fodero.py), dati alla voce `fodero` di `wren_impugnatura.json`; nel gioco `src/gameplay/player/sheath_hand.gd`.
- **Costo:** nessuna texture, nessun osso nuovo; un calcolo del braccio sinistro per fotogramma. Millisecondi sul PC non misurati.
- **Fonte:** nostra, stesso metodo della presa sulla spada.
- **Immagine:** [prima e dopo](../../production/qa/evidence/wren-posa-spada/2-mano-sul-fodero.jpg)
- **Problema:** il pugno era quello di un manico tondo e il fodero, piatto, lo attraversava.
- **Come funziona:** si cercano insieme il posto del fodero nella mano e le dita, con limiti umani e il fodero trattato come pieno. Le clip avvicinano la mano da fuori con le dita distese, posano il palmo e poi chiudono. Nel gioco `SheathHand` tiene la mano ferma sulla pelle fra una clip e l'altra e nel respiro; quando va via prima apre le dita, poi si stacca; in cammino e in corsa scosta la mano se le dita incrociano il fodero.
- **Misurato (2/1/2027, cloud, ogni fotogramma del gioco, `fodero.py misura`):** pelle dentro al massimo 3 mm con la mano sul fodero, prima 8,9. Polso 8 gradi da calmo, prima 21; 31 al massimo mentre estrae e rinfodera. La spada in mano non arriva mai a meno di 3 cm dalla sinistra mentre rientra.
- **Trappole:** con il fodero pieno e una distanza semplice il pollice resta intrappolato a metà spessore: palmo e pollice devono poter stare solo fuori, le ultime falangi solo dentro.
- **Limiti:** nei distacchi più veloci un dito può sfiorare il fodero per 1-3 fotogrammi.

### Estrazione e rinfodero della spada
- **Che cosa fa:** Wren tira fuori la spada dal fodero e ce la rimette, anche mentre cammina o corre; arriva nella posa calma, o in allerta se c'è un pericolo.
- **Stato:** in gioco. Rifatta a mano il 2/1/2027, approvata da Valerio (D-163).
- **Dove sta:** [`estrazione.py`](../../tools/blender/wren/gioco/estrazione.py) con le curve in `estrazione_curve.npz`; clip `Estrae`, `Estrae_Allerta` e `Rinfodera` e dati in `assets/art/3d/characters/wren/definitivo/wren_spada.glb` e `.json`; nel gioco `src/gameplay/player/real_wren.gd`. La versione di prima è `tools/blender/wren/anima/estrae.py`.
- **Costo:** una clip in più (1,2 s), nessuna texture. Millisecondi e memoria non misurati.
- **Fonte:** inventata, da un [video vero](../ricerche/estrazione-spada/README.md)
- **Immagine:** [prima e dopo](../../production/qa/evidence/wren-estrazione/prima-dopo.jpg), [mano destra](../../production/qa/evidence/wren-estrazione/mano.jpg)
- **Problema:** il polso destro arrivava a 94 gradi estraendo e a 88 rinfoderando: la lama è lunga quanto il braccio e il fodero restava quasi fermo, quindi la mano doveva girarsi per farla uscire.
- **Come funziona:** la sinistra gira il fodero quasi orizzontale e lo tira indietro di circa 9 cm mentre la destra tira avanti e il busto si apre: la spada esce dritta con il polso comodo. Finché la punta è nel fodero comanda la spada, che scorre solo sul suo asse; fuori comanda la mano. Le pose e i tempi sono scelti a mano; un calcolo cerca le curve più lisce che tengono polsi, gomiti e spalle comodi e la lama lontana dal corpo. La mano vuota passa fra il manico e il ventre e si chiude lì, senza attraversarlo. I fianchi accompagnano le braccia. Nel gioco la mossa muove solo busto, testa e braccia, sopra qualunque cosa facciano le gambe.
- **Comandi:** T estrae o ripone. Un colpo a spada riposta la estrae una volta e mezza più in fretta e parte da solo dopo 0,45 s, come prima. Chi cambia idea con la lama a metà rivede la stessa mossa al contrario.
- **Misurato (2/1/2027, cloud, nel gioco, ogni fotogramma):** polso destro al massimo 36 gradi estraendo (era 94) e 41 rinfoderando (era 88), 35 in allerta; sinistro 34. Cambio brusco più forte della mano destra da 70 a 40 mm per fotogramma. Spada dentro i vestiti: mai, prima 6 mm nella cintura. Fodero nella mano sinistra al massimo 2,8 mm. Mano e manico 11 mm per un attimo mentre si chiude, prima 17,5. Estrazione 1,2 s (era 1,1), rinfodero 1,87; fra il tasto e il colpo nessuna differenza.
- **Fuori dal terreno (2/1/2027):** `_keep_off_ground` alza la punta della spada in mano e del fodero a 3 cm dal suolo (`RealHands.lift`). Misurato su terreno piano: la lama non entrava già più (minimo 8 cm); la punta del fodero entrava di 7,6 cm inginocchiandosi a raccogliere, ora resta 1,7 cm sopra.
- **Trappole:** la spada nel fodero è girata di 180°: nell'altro verso il polso arrivava a 140°, e con la mano presa da sopra a 85-89. Fodero e spada hanno la stessa scala di Wren (1,0594), altrimenti la spada cambia misura quando esce. Tra l'uscita della lama e la posa calma ci sono due giri possibili: quello più corto la fa girare attorno al corpo. Il passaggio da un istante all'altro della stessa mossa fa saltare la mano: meglio tornare indietro. Uno scatto fra due fotogrammi dispari non si vede nel film, si vede nelle misure.
- **Limiti:** in allerta il fodero sfiora i pantaloni di 4-6 mm per 4 fotogrammi. Interrompendo un rinfodero appena cominciato la lama può passare nell'avambraccio per circa 3 fotogrammi. Cambiando idea a metà il polso sinistro tocca 55 gradi per un attimo. Nel ritorno dal colpo leggero all'allerta la lama attraversa i pantaloni fino a 30 mm: era così anche prima, e va corretto nel colpo. Da accovacciato, in volo o durante un'altra azione la spada passa ancora di colpo.

### Borsa e linguette appoggiate alla coscia
- **Che cosa fa:** Tiene la borsa e le linguette della cintura sopra i pantaloni quando la coscia si alza.
- **Stato:** in prova. Applicata il 29/12 a corsa, salto lungo, discesa, colpo pesante e pose dello scavalco; la camminata non ne aveva bisogno. Capriola, salto e colpo leggero non sono ancora passati di qui.
- **Dove sta:** `tools/blender/wren/anima/appoggia_cintura.py`. PR 890.
- **Costo:** nessuno in gioco: cambia solo le chiavi di tre ossa della clip.
- **Fonte:** inventata
- **Problema:** con la coscia alta la borsa ci finiva dentro e ne spuntava solo il bordo chiaro, che sembrava pelle tra le gambe.
- **Come funziona:** a ogni fotogramma prova giri in avanti e in fuori e tiene quello che costa meno: un millimetro che affonda vale due gradi di giro. Dentro o fuori lo decide l'angolo solido delle braghe, che regge anche se il tubo è aperto. Poi il giro si distende nel tempo, senza scendere sotto il minimo.
- **Misurato:** la borsa non entra più nei pantaloni in corsa e colpo pesante, 4 mm al massimo nel salto lungo e 14 nell'accosciata della discesa, dove una linguetta entra ancora di 40 mm. Dal 29/12 le linguette possono girare fino a 78° invece di 48°: in salita e appiglio si sdraiano sulla coscia. Le mosse di prima non sono state rifatte con il limite nuovo.
- **Trappole:** la distanza dalla faccia più vicina, da sola, inganna: vicino al bordo aperto dà per interni punti che sono fuori e la borsa si ribalta.

### Presa di oggetti e raccolta
- **Che cosa fa:** Wren si accovaccia o allunga il braccio e prende davvero l'oggetto: a terra o a mezza altezza, con la spada in mano o nel fodero.
- **Stato:** in prova. Collegata alle erbe dei campi e all'orto del porto; aspetta il parere di Valerio.
- **Dove sta:** `src/gameplay/player/pick_up.gd` (sequenza riusabile), `real_hands.gd` (mano portata sull'oggetto), `real_wren.gd`; clip in `definitivo/wren_presa.glb`, fatte da `tools/blender/wren/anima/raccogli.py`. PR 964.
- **Costo:** non misurato.
- **Fonte:** due riprese vere ([ricerca](../ricerche/presa-oggetti/README.md)).
- **Problema:** l'erba spariva da sola, senza che la mano la toccasse.
- **Come funziona:** `PickUp.play(player, punto, azione, oggetto)` la avvicina, sceglie la clip dall'altezza e dalla spada, e chiama l'azione quando le dita si chiudono. Una copia piccola resta in mano finché va alla cintura. Con la spada in mano prende la sinistra. Un colpo ricevuto prima della presa la annulla e l'oggetto resta al suo posto.
- **Misurato:** da terra 2,35 s (presa a 1,02), da un tavolo 1,55 s (presa a 0,60); mano a 2-3 cm dall'oggetto a terra, 0 sul tavolo; punta della spada ad almeno 28 cm da terra.
- **Limiti:** un oggetto grande in mano è solo la sua copia rimpicciolita; aspetto da vedere sul PC.

### Manovella della gru sul Wren realistico
- **Che cosa fa:** Porta sul nuovo corpo il giro di manovella già approvato sul vecchio, con le mani ferme sulla barra.
- **Stato:** in prova; il movimento era già approvato, il corpo è nuovo.
- **Dove sta:** `tools/godot/estrai_manovella_wren.gd` legge il movimento vecchio, `tools/blender/wren/anima/manovella.py` lo adatta, `real_hands.gd` aggancia le mani. PR 964.
- **Costo:** non misurato.
- **Fonte:** animazione già del gioco.
- **Problema:** il Wren realistico davanti alla gru restava fermo: il movimento esisteva solo per lo scheletro vecchio.
- **Come funziona:** le braccia nuove sono più corte, quindi il busto si piega di più finché le mani arrivano; il resto lo chiude l'aggancio delle mani alla barra.
- **Misurato:** nocche a 3,8 cm al massimo dalla barra (limite 7,5); braccia al massimo 4,7° per fotogramma; prove della gru 5 su 5.

### Posa viva da fermo e gesti
- **Che cosa fa:** Tiene vivo Wren quando sta fermo, con respiro, peso che passa da una gamba all'altra e tre gesti.
- **Stato:** in prova. Approvata da Valerio (29/12) tranne le mani "a paletta", rifatte: aspettano il suo parere. Accesa nel gioco (`_stand` in `real_wren.gd`): provata in Godot il 30/12, parte dopo 7 s, si toglie al primo passo, mai con l'arma in mano. I tre gesti vanno a turno; quello che guarda intorno si nota poco.
- **Dove sta:** `tools/blender/wren/anima/fermo.py`, occhi e palpebre in `prototypes/wren-animazioni/volto.gd`. PR 890.
- **Costo:** non misurato.
- **Fonte:** inventata
- **Problema:** un personaggio fermo e immobile sembra un manichino.
- **Come funziona:** il ciclo dura 16 s, con quattro respiri e un cambio di gamba non simmetrico. Ogni gesto (si guarda intorno, si sistema la giacca, scioglie la spalla) è lo stesso ciclo dal secondo zero con un movimento sopra: alla fine il ciclo riprende dallo stesso secondo. Prima si muovono gli occhi, poi la testa, poi il busto. Occhi e palpebre stanno in un file a parte, un valore per fotogramma.
- **Come si accende (deciso con Valerio):** un gesto dopo 6-8 s senza comandi, mai due volte lo stesso di fila; qualsiasi tasto lo interrompe subito; niente gesti in combattimento; la telecamera non si muove da sola.
- **Misurato:** mani nei vestiti al massimo 3 mm.
- **Senza giacca (D-153):** nel gioco il gesto della giacca non parte più; restano guardarsi intorno e sciogliere la spalla.

### Salti, capriole e colpi da movimento catturato
- **Che cosa fa:** Salti, capriole e colpi di spada ricavati da movimenti catturati.
- **Stato:** in prova. Valerio tiene salto, capriola e colpo leggero come base; il colpo pesante a spazzata è bocciato (29/12) e si rifà da [pose costruite da zero](#pose-chiave-costruite-da-zero).
- **Dove sta:** `tools/blender/wren/anima/azione.py`, `tocca_corpo.py`, `esporta_colpo.py`, schede in `anima/schede/`, film di prova in `prototypes/wren-animazioni/`. PR 890.
- **Costo:** non misurato.
- **Fonte:** pratica comune, script nostro
- **Problema:** una mossa singola non si ripete, si stacca da terra, tocca il suolo con tutto il corpo e porta una spada che l'attore non aveva.
- **Come funziona:** una scheda JSON per mossa dice cattura, tempi, appoggi, passi e piano del colpo; `azione.py` fa il resto.
  - Tempi: il caricamento rallenta e il colpo accelera, senza toccare le pose.
  - Capriola: si misura il punto più basso della mesh vera e si sposta il bacino finché il corpo poggia a terra, né dentro né sospeso.
  - Spada: la mano destra decide la lama, la sinistra arriva al manico con due ossa. Il polso resta indietro nel caricamento (circa 110° fra lama e avambraccio) e frusta fino a 35° all'impatto.
  - Lama e corpo: testa, collo, spalle e schiena sono capsule. Se la lama ci entra, si sposta la mano quanto basta e la correzione si distribuisce sui fotogrammi vicini; nel caricamento una posa di guardia tiene i gomiti naturali.
  - Ginocchio: a gamba tesa lo guida la punta del piede, perché lì la cattura è solo rumore.
  - Mani e avambracci fuori dal corpo: `tocca_corpo.py` lancia raggi dall'asse del corpo verso fuori, misura di quanto pelle e vestiti sporgono oltre la mano e allarga il braccio dalla spalla, con la spinta distribuita sui fotogrammi vicini. Il punto più vicino sulla superficie non basta: su giacca e cintura, che sono gusci aperti, sbaglia lato.
  - Capriola: mento al petto e testa verso la spalla sinistra (`raccogli_testa`): il peso passa da gomito a braccio, spalla e schiena, e la pelle della testa resta ad almeno 8 cm da terra (prima 7 mm).
  - Atterraggio (`talloni`): dopo l'avampiede il tallone scende a terra in 4 fotogrammi e ci resta, mentre ginocchia, anche e busto assorbono.
  - Colpi (`torci`, `mani`, `lama`): bacino, poi petto, poi lama; dopo l'impatto un passo assorbe lo slancio e la guardia torna senza fermarsi.
  - Verso del filo: nel colpo guarda dove va la lama, da ferma segue l'avambraccio. Seguendo solo l'avambraccio la mano si ribaltava all'impatto.
  - Gomito: a braccio quasi teso non ha un verso stabile e scatta. Il suo verso si liscia nel tempo, una volta sola (a ogni giro del calcolo si sposterebbe), e il polso rallenta prima del limite. Scatto massimo del colpo pesante da 20° a 5,5°, del leggero 3,4°.
  - Fasi (`fasi`): carica, colpo, impatto, recupero e concatena sono segnalibri dell'azione. `esporta_colpo.py` scrive sorgente Blender, GLB e un JSON con base e punta della lama a ogni fotogramma, per scie ed effetti.
- **Misurato dopo le correzioni:** mani e avambracci nel corpo, al massimo: corsa da 143 a 4 mm, camminata da 31 a 2, salto da 64 a 2, capriola da 250 a 0. Capriola: in tutto il rotolamento il punto più basso sta entro 1 cm da terra; resta un tuffo di 5 cm per tre fotogrammi, com'è nella cattura. Corsa: busto a 9° in avanti (prima 5°), sguardo dritto. Tallone del salto a 1-2 mm da terra dal quarto fotogramma dopo il contatto (prima restava a 40-57). Lama nel corpo nei quattro colpi nuovi: al massimo 5 mm.
- **Da rifare (30/12):** la capriola fa 2,8 m in 1 s, ma fra 0,5 e 0,8 s le gambe restano larghe e distese con il bacino a terra, e sembra una caduta sulla schiena; poi passa dal ginocchio a in piedi in meno di 5 fotogrammi. Servono talloni raccolti al bacino e una risalita che continua il rotolamento.
- **Misurato al primo giro:** salto 1,73 s; capriola 1,18 s, il corpo non scende sotto terra e resta entro 2 cm dal suolo, tranne un tuffo di 6 cm all'inizio; colpo leggero 0,8 s; colpo pesante 1,45 s. Le gambe dei colpi girano al massimo 6° a fotogramma (prima lo scatto era di 27°).
- **Colpi scelti da Valerio (28/12):** leggero da 02_08 (montante a una mano, scherma vera, impatto a 0,27 s) e pesante da 124_07 (spazzata larga a due mani, battuta di baseball, impatto a 0,52 s). Sono la base; quelli personalizzati si faranno dopo tutte le animazioni base e la mappa completa. Non scelte: diagonale a due mani (124_07) e fendente dall'alto (79_01), nei file del progetto, `wren/animazioni/colpi-in-scelta/`. Le catture del primo giro giravano il bacino solo di 4-28°: per questo i colpi sembravano deboli.
- **Cercate e non usabili:** catture di spada a due mani. Bath "Touché" non è raggiungibile e ha un file di licenza incerta, Longsword di EUROCAST è chiusa, longsword-spatial-physics-100 su Hugging Face è vuota.
- **Scartate al primo giro:** 02_08 per il colpo leggero con la lama su un piano (ora la direzione della lama è data a mano); 80_71 senza specchiarla (caricava dal lato sbagliato).

### Salti nuovi, atterraggi, passo furtivo e corsa laterale
- **Che cosa fa:** Darà a Wren due salti nuovi, atterraggi diversi per altezza, camminata accovacciata e corsa laterale.
- **Stato:** in prova. Prime pose respinte da Valerio il 1/1/2027. Per il solo passo furtivo si provano video generati con Higgsfield (D-108). Niente nel gioco.
- **Dove sta:** [fonti e video](../ricerche/salti-e-passi/README.md). Le schede respinte sono nella storia della PR 986.
- **Costo:** nessuno in gioco oltre alle clip.
- **Fonte:** [video guardati](../ricerche/salti-e-passi/README.md)
- **Problema:** mancano un salto da fermo che copra i varchi corti, un salto che si aggrappa e il passo furtivo; con il nemico agganciato Wren va di lato con il ciclo della corsa in avanti.
- **Scartato:** pose ricavate dall'archivio CMU, con lo scheletro stilizzato come riferimento, e pose scritte a mano. Le mosse non si capivano e mancava il video vero (E-292).
- **Visto nella prova Higgsfield (Seedance Mini):** con primo e ultimo fotogramma dati, il video di lato tiene altezza, colori e piedi fermi, ma decide da solo quanti passi fare (quattro lunghi invece di sei) e appoggia il tallone per primo. Il numero di passi si guida con la distanza tra i due fotogrammi, non con le parole. Il video di fronte ricavato da quello di lato non è sincronizzato: non vale come seconda camera.
- **Come funziona:** per ogni mossa un video vero di lato, pose ricavate dai suoi fotogrammi, tavola con il fotogramma accanto a Wren, poi animazione.

### Passo furtivo da video generato
- **Che cosa fa:** Camminata bassa di Wren, di tre quarti, per non farsi notare e passare sotto i ripari; da un video dell'attore in tuta letto da GEM-X.
- **Stato:** in gioco. Terza versione approvata da Valerio (D-119). Nel gioco con Ctrl sinistro. Prima: ripresa 1 approvata (D-112), poi appoggio neutro (D-117, «è migliorato»).
- **Dove sta:** `tools/blender/wren/anima/furtivo.py`, `furtivo_fermo.py` e `mano_al_fodero.py`; nel gioco `src/gameplay/player/player_crouch.gd` (corpo) e `real_wren.gd` (clip); filmato con `tools/godot/crouch_film.tscn`; presa, clip e tavole nei file del progetto, `animazioni/passo-furtivo-tre-quarti/` (versioni prima: `passo-furtivo-higgsfield/`).
- **Costo:** nessuno in gioco oltre alle quattro clip (1,3 MB).
- **Fonte:** video Higgsfield approvato per questo movimento (D-119), lettura con GEM-X, script nostro.
- **Problema:** la versione prima era dritta davanti e «un po' base». Nel video nuovo il busto si apre e si chiude di 15 gradi a ogni passo, i passi vanno da 48 a 90 cm e il piede arriva di tallone.
- **Come funziona:** si leggono le ossa viste dalla camera e raddrizzate con la verticale di GEM-X: lì la quota non deriva. La strada è quella di traverso alla camera: presa dallo spostamento stimato era storta di 18 gradi, e il tre quarti spariva. Bacino, petto e testa hanno ognuno un giro medio fisso (`volta_*`, `inclina_*`, `piega_*` in `cammina.py`) e del video resta solo una piccola oscillazione. I due passi durano uguale. L'appoggio si ricostruisce sullo scarpone: piede quasi pari al contatto, poi tutta la pianta, poi il tallone. La mano sinistra sta sul fodero con la presa dell'estrazione: il fodero nel gioco è fermo rispetto al bacino, quindi lo è anche la mano. Di tre quarti le due braccia fanno cose diverse, quindi non si rendono uguali fra loro; le gambe sì.
- **Misurato (in Blender, ogni fotogramma del ciclo):** linea delle spalle girata di 27-32 gradi per tutto il ciclo (nel video 17-34), bacino di 22-26, spalle quasi pari (3-7 gradi). Busto 37-40 gradi in avanti, nel video 37-40. Passi di 60 cm tutti e due. Caviglie a 23 cm l'una dall'altra, prima 18. Al contatto la punta è su di 5 gradi, tutta la pianta è a terra dopo 0,1 s. Suola mai oltre 1 mm sotto terra. Cima dei capelli fra 1,33 e 1,36 m, sotto il corpo di gioco da 1,40. Palmo sinistro sull'asse del fodero, polso piegato di 30-38 gradi. Mano destra mai dentro i vestiti. Caviglia piegata al massimo di 42 gradi (sinistra, quando il tallone si alza). Nel gioco: spalle e mano controllate da `test_crouch.gd`; [riferimento, prima e adesso](../../production/qa/evidence/wren-passo-furtivo/tre-quarti-prima-dopo.jpg).
- **Scelto a mano:** passi di 60 cm, piedi a 23 cm l'uno dall'altro, piede destro più aperto (20 gradi), un passo ogni 0,72 s. Nel video è uno al secondo: il ritmo più svelto tiene la velocità di prima, 0,84 m/s.
- **Posa ferma, discesa e risalita:** la posa ferma è quella dell'attore nei primi 4 fotogrammi della stessa ripresa, con il respiro di `fermo.py` e la mano sul fodero. Il braccio destro no: lì è teso indietro e sembra rigido, quindi si prende dal momento più raccolto del passo (fotogrammi 35-38), con il gomito piegato e la mano sopra il ginocchio. Il movimento per scendere e rialzarsi **non è ripreso**, è calcolato fra la posa in piedi del gioco e quella ferma. Piede destro fermo, passo avanti del sinistro, 0,6 s; le dita si chiudono sul fodero nella seconda metà.
- **Nel gioco:** la clip avanza con i metri percorsi e la velocità viene dal passo (1,20 m in 1,43 s), così i piedi non scivolano. Camminando si passa da un'andatura all'altra a parità di piede. Corpo alto 1,40 m invece di 1,80; sotto un tetto basso la richiesta di alzarsi resta in attesa finché c'è posto per tutta la larghezza del corpo. Corsa, salto, capriola e colpi la fanno alzare, se c'è posto. La camera scende di 35 cm.
- **Limiti:** il busto pende a destra di 15-20 gradi, nel video di 10-19. La linguetta della cintura sta sulla coscia sinistra alzata e al massimo affonda di 5 mm nei pantaloni per un decimo di secondo (prima 18): oltre a girare deve scorrere lungo la cintura, fino a 6 cm in fuori e 3 indietro. Il riferimento è un video generato e ripreso di lato: larghezza dei piedi e giro del busto sono scelti guardando anche la tavola di fronte. Non provati: PC di Valerio, gamepad.

### Guardia degli scarponi
- **Che cosa fa:** Evita che gli scarponi entrino negli scalini, guardando un attimo avanti.
- **Stato:** in prova. Non nel gioco.
- **Dove sta:** `prototypes/wren-passo/`. PR 890.
- **Costo:** Costo dei raggi non misurato.
- **Fonte:** inventata, si appoggia ai piedi a terra già in uso
- **Problema:** su scale e rampe i piedi a terra lasciavano entrare la punta fino a 7 cm.
- **Come funziona:** dopo i piedi a terra controlla la suola ogni 2 cm, sui due bordi, e guarda 0,07 s avanti lungo la direzione del piede: lo scalino si evita prima di toccarlo. La punta si piega verso l'alto, la caviglia sale per il resto, con una velocità massima per non scattare.
- **Misurato:** scale in salita 0 mm, in discesa al massimo 9 mm (con cinque punti e senza guardare avanti erano 26). Costo dei raggi non misurato.

### Controllo delle clip con `keyframe-coach`
- **Che cosa fa:** Controlla se in un'animazione i piedi entrano a terra o la ripetizione scatta.
- **Stato:** strumento in uso. Come skill.
- **Dove sta:** [ricerche/skill-video-e-addon](../ricerche/skill-video-e-addon/README.md). Scheda dalla PR 760.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** trovata.
- **Esito in breve:** utile, ma con falsi allarmi noti
- **Come funziona:** legge una clip e segnala piedi che scivolano o affondano, giunte che saltano, rotazioni sbagliate.
- **Misurato:** 66 clip di Wren e tre creature: piedi 5-7 cm sotto terra, giunta di `Climb_Loop` di 8,6 cm.
- **Limiti:** dà falsi allarmi; quelli noti sono elencati nella ricerca.

### Mano che si chiude da sola, prova semplice
- **Che cosa fa:** Calcola quanto si piega ogni dito attorno a un manico.
- **Stato:** strumento in uso. Usata come guida per la presa.
- **Dove sta:** [script](../../tools/blender/narrows_porto/presa.py). PR 887.
- **Costo:** nessuno nel gioco: è uno strumento.
- **Fonte:** inventata.
- **Come funziona:** Mano che si chiude da sola (`presa.py`): ogni falange si piega finché tocca il manico, con misure e limiti veri; polso e avambraccio a parte.
- **Esito:** Dà angoli delle dita riusabili nello scheletro e mostra che due mani stanno in un manico di 19 cm.
