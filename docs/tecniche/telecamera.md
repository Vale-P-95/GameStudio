# Telecamera

Torna all'[indice di tutte le tecniche](../TECNICHE.md). Come si compila una scheda: [modello](../TECNICHE.md#modello-di-scheda).

### Telecamera che prevede gli ostacoli
- **Che cosa fa:** La telecamera vede arrivare muri e soffitti e si sposta prima di toccarli.
- **Stato:** in gioco. In tutte le terre, negli interni e nella Sentina.
- **Dove sta:** `src/gameplay/player/camera_arm.gd`, `player_camera.gd`, `interior_room.gd` (`_add_camera_walls`); prove in `tests/unit/player/test_camera_arm.gd` e `tests/integration/player/test_camera_course.gd`. Scheda dalla PR 742.
- **Costo:** Costo 0,09-0,18 ms per fotogramma sul processore del cloud.
- **Fonte:** adattata.
- **Esito in breve:** scatti gravi da 3518 a 265
- **Problema:** la molla di Phantom Camera accorciava la distanza nel fotogramma in cui toccava un muro. La vista saltava a ogni angolo, palo e porta, entrava nel corpo di Wren con un muro alle spalle e finiva sott'acqua guardando in alto dalla riva.
- **Come funziona:** `CameraArm` spinge una sfera da Wren verso la telecamera dove la vista è adesso e dove sarà tra 0,08 e 0,6 secondi, se lei e la vista continuano così: comincia ad avvicinarsi prima che il muro arrivi. Torna indietro piano, e solo se nulla sta per spingerla di nuovo. Ciò che è sottile (un palo, un tronco giovane) le passa davanti senza muoverla; se resta lì, dopo 0,35 s la telecamera lo supera. Ciò che nessuno può prevedere la fa entrare veloce (18 m/s), non di colpo. Con un muro alle spalle la vista va sopra la spalla che ha più spazio e guarda più in basso. Con un nemico agganciato si sposta di lato quanto basta perché Wren non lo copra. Vicino all'acqua limita lo sguardo in alto. Nelle stanze incontra i muri e i soffitti come sono disegnati (livello fisico 8, `camera_only`), mentre i corpi incontrano scatole semplici. Lo stesso vale nella Sentina per i pezzi appesi a muri e volte (`CameraWalls`): una grata è una scatola sola, un argano è come è disegnato. Ciò che resta fra Wren e l'obiettivo a meno di 60 cm nelle stanze (stendini, lampade, montanti dei letti) si dissolve: vedi la scheda [Dissolvenza davanti all'obiettivo](#dissolvenza-davanti-allobiettivo).
- **Aste e stenditoi (2/1/2027):** una scatola con i due lati corti entro 26 cm (`ROD`) è un'asta e non ferma la vista, anche se è lunga; davanti a una cosa sottile la telecamera passa solo se resta almeno 1,2 m da Wren (`LEAST_BEFORE_THIN`), altrimenti le resta dietro. Negli orti, 2.088 viste misurate: sotto 1 m da 55 a 4, sotto 1,5 m da 110 a 43. [Prima e dopo](../../production/qa/evidence/narrows-porto/camera-orti-piante-in-mano-2027-01-02.jpg).
- **Come si usa:** da sola. Chi sposta Wren di colpo chiama `reset_physics_interpolation()` e `camera_rig.snap()`. Una terra con l'acqua assegna `camera_rig.water`. I valori da regolare sono negli export di `player_camera.gd` e nelle costanti di `camera_arm.gd`.
- **Misurato:** cloud, 143 minuti di gioco in 7 terre, stanze e Sentina, stesso giro prima e dopo: scatti gravi da 3518 a 265, critici da 1793 a 15, secondi dentro il corpo di Wren da 291 a 12, sott'acqua da 41 a 14. Costo 0,09-0,18 ms per fotogramma sul processore del cloud; PC non misurato. Tabella ed elenco dei difetti in `production/qa/telecamera-2026-12-25.md`.
- **Limiti:** sotto un metro di spazio (stanze minuscole, sottoscala) resta addosso a Wren. Non rende trasparenti gli oggetti: chiome grandi, mobili alti possono coprirla. Un giro della vista partito di scatto accanto allo stipite di una porta accorcia ancora la distanza in fretta.

### Dissolvenza davanti all'obiettivo
- **Che cosa fa:** Mobili e lampade si sciolgono quando stanno per coprire Wren.
- **Stato:** in gioco. In tutte le stanze arredate.
- **Dove sta:** `assets/art/shaders/lens_fade.gdshaderinc`, `interior_kit_near.gdshader`, `interior_ink_near.gdshader`. Scheda dalla PR 805.
- **Costo:** Il costo sulla scheda video del PC non è misurato: per questo la dissolvenza non è negli shader usati all'aperto.
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/telecamera/casa-tonda-cedar-deep.jpg)
- **Esito in breve:** mobili e lampade spariscono prima di coprire Wren
- **Problema:** mobili e oggetti appesi non fermano la telecamera, altrimenti la vista salterebbe a ogni oggetto. Quando l'obiettivo li attraversava coprivano Wren e mostravano l'interno vuoto del modello (stendino della casa tonda a ovest, Cedar Deep).
- **Come funziona:** sotto i 60 cm dall'obiettivo i pixel spariscono con una grana fine, sotto i 22 cm non ne resta nessuno. Muri, soffitti e pavimento restano pieni, perché la telecamera ne sta già fuori. Le ombre non cambiano.
- **Come si usa:** da sola: `InteriorRoom.dress` dà `interior_kit_near.tres` a tutto ciò che non si chiama `Wall*` o `Ceiling*`. Chi cambia un valore in `interior_kit.tres` lo cambia anche nell'altro (lo controlla `test_camera_walls.gd`).
- **Misurato:** solo a vista, sullo stesso giro prima e dopo (`production/qa/evidence/telecamera/casa-tonda-cedar-deep.jpg`). Il costo sulla scheda video del PC non è misurato: per questo la dissolvenza non è negli shader usati all'aperto.
- **Limiti:** un `discard` fa eseguire la superficie anche nel passaggio di profondità. Gli oggetti della Sentina non l'hanno ancora.

### Pesce appeso che svanisce davanti a Wren
- **Che cosa fa:** Il pesce degli stenditoi svanisce piano dove copre Wren, e torna quando non la copre più.
- **Stato:** nel porto di prova, da far vedere a Valerio.
- **Dove sta:** `src/levels/narrows_porto/lens_veil.gd`, `assets/art/shaders/wren_veil.gdshaderinc`, `stoccafisso.gdshaderinc` e `stoccafisso_velo.gdshader` in `assets/art/environments/narrows_porto/`; prove in `tests/unit/levels/test_lens_veil.gd`.
- **Costo:** a riposo nessun disegno in più, solo un `discard` nel materiale del pesce; mentre svanisce il pesce si disegna una seconda volta (circa 8 mila triangoli per stenditoio). Ms sul PC non misurati.
- **Fonte:** nostra.
- **Immagine:** [prima, dopo e con FSR 2](../../production/qa/evidence/narrows-porto/pesce-che-svanisce-2027-01-02.jpg)
- **Problema:** con la telecamera che resta dietro lo stenditoio, il pesce appeso copriva busto e testa di Wren.
- **Come funziona:** `LensVeil` guarda se uno stenditoio sta fra l'obiettivo e Wren e in 0,25 s porta il velo da 0 a 1. Lo shader calcola una sagoma morbida attorno al suo corpo, vista dall'obiettivo: lì il materiale pieno non disegna e un secondo passaggio (`next_pass`) disegna lo stesso pesce in trasparenza vera. Traversa, pali e legature restano; l'ombra a terra resta intera.
- **Come si usa:** per un'altra cosa appesa si include `wren_veil.gdshaderinc` nel suo materiale e si aggiunge il passaggio trasparente.
- **Misurato:** tre viste dietro gli stenditoi, e otto fotogrammi con FSR 2 al 67% mentre svanisce e mentre la camera gira: nessuna grana nella parte che svanisce.
- **Limiti:** la grana di pixel della scheda «Dissolvenza davanti all'obiettivo» qui non va bene, perché con FSR 2 si vedrebbe.

### Telecamera dietro la spalla
- **Che cosa fa:** Tiene Wren sempre nello stesso punto dello schermo e si allarga quando corre.
- **Stato:** nel porto di prova. Usata nel porto di prova, scelta da Valerio il 27/12.
- **Dove sta:** [dati](../../src/data/camera_view.gd). PR 889.
- **Costo:** non misurato.
- **Fonte:** adattata.
- **Come funziona:** Telecamera dietro la spalla che tiene Wren a una frazione fissa della larghezza (`CameraView`), con distanza e campo che crescono con la velocità e si accorciano fra i muri.
- **Esito:** La soglia dei passaggi stretti deve sfumare, non scattare: la larghezza misurata cambia a ogni giro dello sguardo. Le altre terre tengono la telecamera di prima.

### Telecamera che segue Wren attraverso le porte
- **Che cosa fa:** Passa per la stessa apertura di Wren invece di saltare oltre il muro.
- **Stato:** nel porto di prova. Usata nel porto di prova.
- **Dove sta:** [braccio](../../src/gameplay/player/camera_arm.gd). PR 889.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Come funziona:** Telecamera che segue Wren attraverso porte e arcate: se ai due lati dello sguardo c'è lo stesso muro, la lente guarda da un'apertura e rientra dalla parte di lei (`CameraArm.through_doors`).
- **Esito:** Locanda: da un salto di 2,0 m in un fotogramma a 0,6; loggia: da 0,8 a 0,6. Le pareti di un vicolo non contano, perché non guardano verso di lei. Resta uno scatto ai gradini della gru, dove si gira fra due muri. Accesa solo con le viste nuove (`CameraView`).

### Più telecamere sullo stesso percorso
- **Che cosa fa:** Gira lo stesso percorso con telecamere diverse, per sceglierne una a confronto.
- **Stato:** strumento in uso. Usata per scegliere la telecamera.
- **Dove sta:** [script](../../tools/blender/narrows_porto/telecamera.py). PR 887.
- **Costo:** nessuno nel gioco: è uno strumento. Zero crediti.
- **Fonte:** inventata.
- **Come funziona:** Più telecamere sullo stesso percorso (`telecamera.py`): Wren a una frazione fissa della larghezza dello schermo, distanza che cresce con la velocità e si accorcia fra i muri; animazioni vere mescolate sulla falcata misurata.
- **Esito:** Sei filmati da 26 s, zero crediti. Per non avere scatti il minimo si cerca su una finestra larga almeno tre volte la sfumatura che segue.
