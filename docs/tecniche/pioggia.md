# Pioggia e bagnato

Torna all'[indice di tutte le tecniche](../TECNICHE.md). Come si compila una scheda: [modello](../TECNICHE.md#modello-di-scheda).

### Pioggia di ogni terra
- **Che cosa fa:** Fa cadere la pioggia attorno alla telecamera, inclinata dal vento, e bagna tutto ciò che si vede.
- **Stato:** in gioco. Nelle terre con la pioggia nei dati di luce. Il porto nuovo usa invece [Pioggia che conosce i tetti](#pioggia-che-conosce-i-tetti).
- **Dove sta:** `src/levels/atmosphere/rain_weather.gd`, `assets/art/shaders/storybook_rain.gdshader`, `assets/art/shaders/storybook_wet.gdshader`. PR non annotata.
- **Costo:** non misurato.
- **Fonte:** nostra; scheda ricavata dal codice il 28/12/2026.
- **Immagine:** [tempesta a Cedar Deep](../../production/qa/evidence/atmosfera-2/cedar_storm.jpg)
- **Come funziona:** le strisce cadono in una scatola che segue la telecamera. Un passaggio a tutto schermo scurisce i colori, stende un velo di cielo sui piani e disegna pozze e cerchi delle gocce. Sopra una certa forza arrivano lampi e tuoni. Sotto un tetto cambia il suono.
- **Limiti:** il velo bagnato ha un colore proprio, non riflette ciò che c'è attorno e bagna anche sotto gli archi.

### Acquazzoni di passaggio
- **Che cosa fa:** In alcuni giorni di gioco piove per qualche ora e poi schiarisce.
- **Stato:** in gioco. Nelle terre che hanno la voce `showers`: Hollow Plains e Stillmere.
- **Dove sta:** `src/levels/atmosphere/showers.gd`. PR non annotata.
- **Costo:** non misurato.
- **Fonte:** nostra; scheda ricavata dal codice il 28/12/2026.
- **Come funziona:** ogni giorno ha il suo tempo, sempre lo stesso. Mentre piove il sole si indebolisce, il cielo si chiude e la foschia si addensa. Il primo giorno è sempre asciutto.

### Riflessi delle lampade e gocce dalle gronde
- **Che cosa fa:** Sul selciato bagnato allunga i riflessi delle lampade e fa cadere gocce da gronde e balconi.
- **Stato:** in gioco. Nelle strade che lo chiedono.
- **Dove sta:** `src/levels/dressing/wet_street.gd`, `assets/art/shaders/lamp_streak.gdshader`, `assets/art/shaders/rain_drip.gdshader`. PR non annotata.
- **Costo:** non misurato.
- **Fonte:** nostra; scheda ricavata dal codice il 28/12/2026.
- **Immagine:** [riflessi accesi e spenti a Scrivenhold](../../production/qa/evidence/scrivenhold_pioggia/viale_riflessi_acceso_spento.jpg)
- **Come funziona:** posti delle lampade e delle gronde stanno in un elenco. I riflessi seguono le lampade durante la giornata; le gocce cadono solo se piove.

### Pioggia che conosce i tetti
- **Che cosa fa:** La pioggia bagna e fa luccicare le pietre, si ferma sotto i tetti e cola dalle gronde.
- **Stato:** nel porto di prova. Nel porto nuovo di Narrows (28/12/2026), seconda versione. Le altre terre usano ancora `storybook_wet`.
- **Dove sta:** `src/levels/narrows_porto/harbour_rain.gd`, `assets/art/shaders/harbour_rain_*.gdshader`, `harbour_roofs.gdshaderinc`, `harbour_eaves.gdshader`. PR 904.
- **Costo:** Millisecondi sul PC **non misurati**; quando è asciutto non disegna niente. Memoria: circa 0,6 MB.
- **Fonte:** inventata qui.
- **Immagine:** [prima e dopo](../../production/qa/evidence/narrows-porto/meteo-prima-dopo-2026-12-28.jpg) e [selciato bagnato](../../production/qa/evidence/narrows-porto/selciato-bagnato-prima-dopo-2026-12-28.jpg)
- **Esito in breve:** pietra scura e lucida con cielo e lanterne riflessi, asciutto sotto i tetti, senza toccare i materiali
- **Problema:** il velo bagnato era di un blu fisso, non rifletteva niente, e pioveva anche sotto gli archi.
- **Come funziona:** un solo passaggio a tutto schermo legge profondità e normali già disegnate. Scurisce ciò che è poroso e stende una pellicola che il motore illumina da sé, perché lo shader gli dà la posizione vera di ogni punto (`LIGHT_VERTEX`): così cielo e lanterne si riflettono senza calcoli a mano. Solo nelle pozze, 16 passi nell'immagine cercano che cosa riflettere. `tetti.py` cuoce la quota più alta di ogni punto: sotto quella non si bagna e le gocce si fermano; dai bordi bassi dei tetti cadono le gronde. I muri si bagnano con colature che partono dalla cima o da una fessura, ognuna con la sua lunghezza, e dal basso per gli schizzi. Quattro veli attorno all'occhio (6,5, 13, 24 e 48 m) fanno la pioggia che non si vede goccia per goccia: un foglio solo, una sola fusione per punto.
- **Costo per strato:** stime in [confronto-cielo.md](../ricerche/acqua-cielo-meteo/confronto-cielo.md#costo-atteso). Oltre 25 m la mappa dei tetti si legge metà delle volte: cambia in modo visibile meno dello 0,3% dei punti.
- **Come si usa:** nodo `HarbourRain` accanto a `RainWeather`; dopo `esporta.py` si rilancia `python3 tools/blender/narrows_porto/tetti.py`. `RainWeather.wear()` cambia le strisce per una terra sola.
- **Tetti che si muovono (29/12):** `HarbourRain.move_roof()` scrive nella mappa il tetto della gru dove sta ora e rimette le quote di prima dove non sta più. Senza, travi e corda sotto quel tetto si bagnavano e riflettevano il cielo a chiazze bianche. Lo shader non cambia: nessun costo in più da ferma.
- **Trappole:** il foglio a tutto schermo deve scrivere anche `VERTEX` come raggio dell'occhio (`skip_vertex_transform`), altrimenti il riflesso guarda dalla parte sbagliata. Le normali vengono dal passaggio di profondità, che c'è già per l'occlusione ambientale: dove è spenta, il bagnato lo riaccende.
- **Trappola degli archi:** la facciata bagnata si scurisce e raggiunge il tono dell'interno dell'arco, asciutto: lo spigolo davanti sparisce e un arco tondo sembra a punta. Ciò che è al coperto deve restare più scuro; `tools/godot/harbour_sky/sagome.py` misura lo stacco.
- **Fonti:** [come gli studi fanno la pioggia](../ricerche/acqua-cielo-meteo/pioggia-degli-studi.md).
- **Pavimento:** ciò che sta entro 3 cm dalla quota della mappa (o della banchina, `quay`, dove un tetto la copre) è pavimento, comunque giri la pietra: così il velo riempie crepe e fughe, che altrimenti restano righe nere senza riflesso. Attorno alle pozze il velo è più spesso e più lucido (`film`). Le lastre restano asciutte e vere nel loro materiale: non serve nessun parametro. Se cambiano le quote del porto si rilancia `tetti.py`, o le pozze spariscono. Il velo riflette il cielo solo dove la strada è libera: cinque passi nella mappa delle quote lungo il riflesso (`sky_mirrored`) trovano muri e gradini, e lì la pietra riflette altra pietra; senza, i gradini avevano bordi bianchi seghettati (tolto il 28/12, costo sul PC da misurare). Una prova di bagnato vuole anche il cielo coperto (`HarbourWeather`): col solo `set_soak(1.0)` sotto il sole la pietra riflette un cielo sereno e sembra poco bagnata.
- **Limiti:** la spiaggia non fa pozze; ciò che è fuori dallo schermo non si riflette; i riflessi delle lanterne non hanno ombra; prima di entrare nel gioco va aggiunta a `PipelineWarmup`.
- **Misurato:** in nuvola solo l'aspetto. Millisecondi sul PC **non misurati**; quando è asciutto non disegna niente. Memoria: circa 0,6 MB.

### Meteo vivo
- **Che cosa fa:** Lega pioggia, nuvole, vento e bagnato in un solo tempo che cambia.
- **Stato:** in prova. (solo scena separata).
- **Dove sta:** `prototypes/atmosfera-viva/meteo/`, ricerche in `docs/ricerche/acqua-cielo-meteo/`. Scheda dalla PR 717.
- **Costo:** Millisecondi sul PC **non misurati**, probabilmente oltre 0,8 ms.
- **Fonte:** adattata.
- **Esito in breve:** coerente, ma forse troppo caro
- **Problema:** nuvole, ombre e pioggia sono indipendenti: piove ovunque con qualunque cielo.
- **Come funziona:** una mappa del tempo di 4 km simulata sulla scheda grafica dice dove sono le nubi; cielo, ombre, cortine di pioggia, suolo bagnato, pozzanghere e arcobaleno leggono quella.
- **Come si usa:** nodo `WeatherField`, con comandi per le scene di storia; vedi il README.
- **Misurato:** cloud: 7 controlli superati; nella scena di prova pesa quasi quanto il resto. Millisecondi sul PC **non misurati**, probabilmente oltre 0,8 ms.
- **Limiti:** la mappa si ripete ogni 4 km; pioggia anche sotto i tetti; bordi delle nubi da rifinire.

### Memoria del bagnato
- **Che cosa fa:** Ricorderebbe quanto è bagnato ogni punto: la pioggia riempie, il sole asciuga.
- **Stato:** solo studiata.
- **Dove sta:** [ricerca su acqua, cielo e meteo](../ricerche/acqua-cielo-meteo/README.md), idea 2.
- **Costo:** non misurato.
- **Fonte:** idea nostra, da tecniche note elencate nella ricerca.
