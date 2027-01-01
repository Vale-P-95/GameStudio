# Nebbia, fumo e raggi

Torna all'[indice di tutte le tecniche](../TECNICHE.md). Come si compila una scheda: [modello](../TECNICHE.md#modello-di-scheda).

### Foschia con la distanza
- **Che cosa fa:** Schiarisce le cose lontane e lascia nitido ciò che è vicino.
- **Stato:** in gioco.
- **Dove sta:** `apply_depth_fog` in `src/levels/atmosphere/day_night_cycle.gd`. PR non annotata.
- **Costo:** non misurato.
- **Fonte:** nebbia di Godot, regolata da noi per ora e tempo.

### Banchi di nebbia bassa
- **Che cosa fa:** Mette veli di nebbia sull'acqua e sul fondo del bosco.
- **Stato:** in gioco.
- **Dove sta:** `src/levels/atmosphere/storybook_atmosphere.gd`, `assets/art/shaders/storybook_mist.gdshader`. PR non annotata.
- **Costo:** non misurato.
- **Fonte:** nostra; scheda ricavata dal codice il 28/12/2026.
- **Come funziona:** sono fogli con una forma sfumata, che si sciolgono dove toccano qualcosa e quando la telecamera si avvicina.

### Fumo dei camini
- **Che cosa fa:** Fa salire dai camini un fumo che si allarga, si arriccia e piega con il vento.
- **Stato:** in gioco.
- **Dove sta:** `src/vfx/chimney_smoke.gd`, `assets/art/shaders/chimney_smoke.gdshader`. PR non annotata.
- **Costo:** non misurato.
- **Fonte:** nostra; scheda ricavata dal codice il 28/12/2026.
- **Immagine:** [fumi di Scrivenhold](../../production/qa/evidence/vita-ambienti/scrivenhold-fumi.jpg)

### Raggi dipinti che seguono il sole
- **Che cosa fa:** Coni di luce leggeri fra gli alberi, sempre puntati verso il sole.
- **Stato:** in gioco.
- **Dove sta:** Cedar Deep, qualità bassa compresa. Scheda dalla PR 732.
- **Costo:** non misurato.
- **Fonte:** inventata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/atmosfera-2/cedar_godrays.jpg)
- **Come funziona:** Raggi dipinti che seguono il sole.
- **Esito:** Coni leggeri che puntano sempre al sole disegnato in cielo e si allungano quando è basso (`light_shafts.gd`); prima avevano un angolo fisso e non tornavano.

### Fumo filmato da una simulazione
- **Che cosa fa:** Il fumo di un fuoco che non si spegne: un velo sfilacciato che sale, si arrotola e si perde, invece di una fila di sbuffi.
- **Stato:** nel porto di prova dal 1/1/2027: torre della luce (`light_tower.gd`), dentro e sopra il tetto. Approvato da Valerio il 1/1/2027 (D-111).
- **Dove sta:** `src/vfx/smoke_column.gd`, `assets/art/shaders/smoke_column.gdshader`; i filmati si rifanno con `tools/vfx/make_smoke_column.py fire` e `vent`.
- **Costo:** due nastri al posto di 84 sbuffi; circa 40 MB di memoria video in più (misurati in cloud). Millisecondi sul PC **non misurati** (prova pronta il 1/1/2027: `harbour_today`, voce «fumo della torre»): in cloud, senza scheda grafica, un fotogramma è stato più lento del 9-22% rispetto agli sbuffi, misura che non vale per il PC.
- **Fonte:** nostra; il modo di far scorrere un fotogramma sull'altro viene dai "motion vector flipbook" in uso negli effetti.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/narrows-porto/fumo-torre-2027-01-01.jpg)
- **Esito in breve:** densità e forma vicine al video vero
- **Problema:** gli sbuffi tondi sovrapposti restano batuffoli anche se sono tanti e poco densi.
- **Come funziona:** lo script fa salire aria calda e sporca in una scatola (peso dell'aria, vortici, cappello che la devia) e fotografa 96 momenti: luce da sei lati, opacità e quanto si sposta ogni pezzo di fumo. Nel gioco un nastro solo segue la strada che il vento dà al fumo e si gira verso chi guarda; fra due momenti il fumo scorre invece di sdoppiarsi.
- **Come si usa:** `SmokeColumn.over_fire(altezza)` fra un fuoco e un foro, `SmokeColumn.from_hood(raggio)` sopra un cappello. `throat` e `narrows` lo stringono nel foro; `density` 2 copre come due colonne una dietro l'altra; `span` sceglie quale tratto del filmato si vede: mai schiacciarlo in un'altezza diversa, o i rotoli diventano strisce; `reach` nel codice sono i numeri che lo script stampa.
- **Preso dal vero:** due video Mixkit, [fuoco a legna in un focolare di pietra](https://mixkit.co/free-stock-video/man-serving-hot-water-in-the-forest-2771/) e [comignoli di case](https://mixkit.co/free-stock-video/steam-coming-out-of-household-chimneys-28825/) (fumo o vapore, usato per forma e vento): in entrambi il fumo copre il 12% a metà classifica, il 25% a tre quarti e il 53% nei punti più densi; colore grigio neutro. Il filmato ha la stessa densità; nel gioco è rinforzato con `density` (2,1 dentro, 5,5 fuori) perché si legga contro il cielo.
- **Limiti:** filmato di 6 secondi dentro e 8 fuori che ricomincia, coperto da due respiri lenti della densità; è un nastro piatto, quindi guardato proprio da sotto perde volume; all'aperto non riceve ombre.

### Fumo illuminato da sei lati
- **Che cosa fa:** Il fumo prende luce dal lato giusto, grazie a sei illuminazioni calcolate prima.
- **Stato:** spenta. Provata sulla torre della luce il 1/1/2027 e sostituita lo stesso giorno dal fumo filmato: gli sbuffi restavano batuffoli.
- **Dove sta:** `src/vfx/six_way_smoke.gd`, `assets/art/shaders/six_way_smoke.gdshader`; le texture si rifanno con `tools/vfx/make_six_way_smoke.py`; [tech](../tech/tecniche-nuove-rendering-2026-12.md) §C. Scheda dalla PR 685.
- **Costo:** Millisecondi **non misurati**.
- **Fonte:** adattata.
- **Immagine:** [guarda l'immagine](../../production/qa/evidence/tecniche-rendering/fumo-sei-luci.jpg)
- **Esito in breve:** bello in controluce, quasi uguale negli altri casi
- **Problema:** il fumo dei camini ha una luce finta e in controluce resta grigio; la nube di gas ignora le luci.
- **Come funziona:** due texture dicono quanta luce attraversa lo sbuffo da destra, sinistra, alto, basso, davanti e dietro. Lo shader le mescola secondo la posizione di ogni luce.
- **Come si usa:** `SixWaySmoke.chimney(misura)`, `.campfire()`, `.heavy_blow(raggio).burst(nodo, punto)`. `ring` fa nascere gli sbuffi su un anello, per il fumo che esce attorno a un cappello. Per una colonna continua servono sbuffi fitti e poco densi, già aperti (`moments` da 0,35): con pochi sbuffi chiusi il fumo sembrava fatto di palline bianche.
- **Misurato:** cloud: rende in controluce e al tramonto, di lato e dall'alto è quasi pari a oggi. Letture per punto: 2,0 in media contro 2,3 di oggi, su un'area del 44% più piccola. Millisecondi **non misurati**.
- **Limiti:** in controluce ogni sbuffo ha un bordo chiaro, troppo evidente nella polvere; non riceve ombra da case e alberi; non provato in una terra vera.

### Aria con volume
- **Che cosa fa:** Riempie l'aria di foschia vera, con raggi di sole che si fermano contro le cose.
- **Stato:** spenta. Nel gioco a Cedar Deep ma **spenta** (D-069): la misura del 27/12 non è passata, ora è alleggerita e va rimisurata. In prova nelle altre terre.
- **Dove sta:** `src/rendering/living_air/`; prove, confronti e altre terre in `prototypes/aria-viva/` (stato in `STATO.md`). Scheda dalla PR 760.
- **Costo:** non misurato.
- **Fonte:** adattata; il modo di mettere i campioni e di unire nebbia, raggi e nuvole è nostro. Studi e fonti in `docs/ricerche/aria-volume/`.
- **Esito in breve:** raggi e profondità netti; sul PC costava 2,3 ms in QHD, troppo: alleggerita, da rimisurare
- **Problema:** l'aria non ha corpo: niente raggi, nebbia che scorre o foschia che si illumina.
- **Come funziona:** un effetto solo segue lo sguardo di un punto ogni nove e chiede alle ombre del sole dove l'aria è illuminata. I tratti si mettono con una formula chiusa e si pesano con lo spessore esatto dell'aria, senza tentativi ripetuti; i fotogrammi vicini ricompongono l'immagine piena. La nebbia fredda è una piccola simulazione che scende nelle conche e gira attorno a rocce e case. Le nuvole fanno ombra insieme a terra e aria. Nei boschi fitti i vuoti fra le chiome sono un disegno fermo nel mondo portato giù lungo il sole: raggi e aria in ombra anche dove le ombre del motore finiscono. Servono vuoti piccoli e rari con un sole forte: con tanti vuoti la luce si somma in un velo giallo e i raggi spariscono. L'aria sopra le chiome ha una luce a parte, così il cielo tiene il suo colore; col sole basso i vuoti si misurano di traverso alla luce. Le tinte vengono dal sole e dalla nebbia della terra, così l'aria non cambia i colori scelti da chi cura la luce.
- **Come si usa:** una terra chiama `LivingAir.follow_quality`; i numeri stanno in `src/rendering/living_air/data/<terra>.json`. **Per spegnerla:** `"on": false` in quel file, oppure `-- --no-living-air` per una sola partita; con la qualità grafica bassa è già spenta. Per confrontare: `prototypes/aria-viva/terra/scatta.sh gioco=1`; per misurare: `terra/misura.gd`, che scrive anche il tempo di ogni passaggio. Per provare modifiche agli shader in secondi: `terra/scatti.gd` registra fotogrammi veri (ordine `registra`) e `terra/ripeti.sh` rifà solo l'aria su quelli.
- **Misurato sul PC (GTX 1660 Super, 27/12, prima di alleggerirla):** QHD +2,3 ms (villaggio 23,1 → 25,5; gola 25,3 → 27,5; bosco 20,2 → 22,4), +1,4 alla qualità leggera, 1080p +1,2/1,7, +35 MB. Limite 0,9 ms: non passata.
- **Alleggerita il 27/12, da rimisurare (obiettivo 0,5 ms):** letture in QHD da 46 a circa 18 milioni per fotogramma e molti meno conti, scarto medio dell'immagine 0,14% da fermo; in cammino la grana sale da 0,3% a 0,5% e a occhio non si distingue. Che cosa ha reso: (1) le formule chiuse dipendono solo da distanza e pendenza dello sguardo, quindi si calcolano una volta a fotogramma in una tabella 256x256, e una lettura vale centinaia di conti; la stessa tabella rovesciata dà il posto dei campioni; (2) si chiede prima se il vuoto fra le chiome è aperto, e solo allora si leggono ombre e nuvole; (3) dove il bosco è chiuso non si cammina, e dove l'aria o la nebbia sono sottili si guarda in meno punti; (4) l'ultimo passaggio lavora su 2x2 pixel e salta quelli senza aria davanti; (5) la finezza si conta in righe dello schermo, non in pixel: in QHD un raggio ogni 4x4; (6) il riepilogo della nebbia si rifà solo quando la nebbia cambia.
- **Imparato:** contare le letture non basta a stimare il tempo. La stima di 1-1,5 ms ignorava i conti per raggio e per pixel, che erano la parte grossa.
- **Provato su:** Cedar Deep (villaggio nuovo, gola, bosco, sera), Stillmere e Narrows a confronto con le loro tavole, Eight Vales in una vista sola; tutto in disegno software.
- **Limiti:** in movimento resta un po' di grana (circa due volte meno di prima) e i raggi sottili si ammorbidiscono; le chiome sono una media del bosco, non seguono ogni albero. I pezzi di shader sono file `.glslinc` letti a mano: quando si farà l'esportazione vanno aggiunti ai file inclusi, con `data/*.json` e `blue_noise.png`.
