# Porto di The Narrows: revisione della mappa e ampliamento a passi

Proposta del 29/12/2026. **Valerio ha scelto il 29/12 di partire dalla revisione in grigio** (passo 0); molo, saline e ciglio si decidono dopo averla provata. Pagina con le piante: https://claude.ai/artifact/RUrSFEv6ThrDKew5XgJ5YD. Base: D-079 e [costruire-le-zone.md](costruire-le-zone.md). Fonti: [ricerca](../../../docs/ricerche/revisione-mappa-porto/README.md).

Misure prese dal modello grigio del 28/12 (`zone_grigio.json`, `porto_grigio.json`). Coordinate di gioco: x verso est, z verso sud, y in alto. Percorsi non provati camminando, millisecondi non misurati.

## Stato del grigio (29/12/2026)

Il passo 0 è costruito in grigio: `tools/blender/narrows_porto/zone/revisione.py`, chiamato da `zone.py`, scrive in `zone_grigio.json`. Il porto finito e `porto_grigio.json` non cambiano. Scena: `src/levels/narrows_porto/zone/narrows_zone.tscn`. In giallo le pareti che si scalano.

Wren completa da sola gli 11 percorsi con salti e arrampicate (`test_every_climb_and_jump_of_the_review`), con le mosse che il gioco ha già. Dai tetti non si aggira il cancello dello scivolo (`test_the_roofs_do_not_lead_round_the_gate`). [Immagini](../../../production/qa/evidence/narrows-porto/revisione-grigio-2026-12-29.jpg). Per filmarli: `zone_tour.tscn -- film=CARTELLA part=review grey=1`.

Cambi rispetto alla pianta approvata, nati costruendo:
- **Torre:** la base è larga solo mezzo metro intorno al muro, quindi i pioli partono da un ripiano nuovo accanto alla porta.
- **Torre, da decidere nel modello:** in cima lo spazio intorno al fuoco è stretto, circa 1,3 m, e la telecamera finisce addosso a Wren. Serve una vista dedicata o una galleria più larga.
- **Cengia:** masso e varco sono sul percorso obbligato per la cantina. Chi cade in acqua torna sull'ultimo punto asciutto.
- **Tetto della rimessa:** ci si sale, ma sopra il cancello c'è un limite invisibile. Nel modello finito servirà una parete vera.
- **Barca sotto la gru:** ha la stiva aperta, con il fondo a 0,5 m, per ricevere la cesta.

Restano fuori: interno della veleria, portone (con le saline), scala accanto al montacarichi, reazione dei sacchi ai colpi.

## Zone vuote

| N. | Zona | Misura | Proposta | Peso stimato |
| --- | --- | --- | --- | --- |
| 1 | Altopiano a +19 (x 30..54, z -52..-19) | 756 m² | Orti con muretti a secco, rastrelliere per seccare il pesce, passaggio veleria-cava | Basso |
| 2 | Dietro la veleria, +17 | 150 m² | Corderia: spazio lungo e dritto; due sacchi per provare i colpi | Basso |
| 3 | Promontorio | 312 m² | Capanna della vedetta: orientarsi dall'alto | Modello basso, vista media |
| 4 | Spiaggia | 646 m² | Resta aperta; si sposta solo la barca sotto la gru | Nullo |
| 5 | Cengia 34 m, strada della cava 33 m, discesa 47 m | | Mosse ai punti 12 e 13; la discesa resta com'è | Basso |

## Oggetti e bordi da correggere

6. **Gru:** gancio a circa 5 m dalla barca. Barca in secca, puntellata, sotto il gancio. File della sessione della gru: solo segnalato.
7. **Barca a remi sul piazzale** (x 36,4..37,9): lascia 1,4 m contro i 2 m di regola. Va sulle guide dello scivolo.
8. **Torre:** porta chiusa. Pioli esterni fino alla luce (punto 15).
9. **Altre cinque porte chiuse** (case 1 e 3, veleria, deposito del sale, portone): veleria e portone si aprono con i loro lavori, le altre mostrano sbarra, catenaccio o reti.
10. **Bordi:** 16 m scoperti dietro la veleria su 16,5 m di caduta (105 danni su 100 di vita) e 11 m nel cortile della locanda. I 24 blocchi invisibili sopra i parapetti impediscono lo scavalco: varco solo nei punti dei salti.

Minore: la scala accanto al montacarichi, promessa nella scheda, manca nel grigio.

## Salti e arrampicate

| N. | Dove | Misure | Mosse |
| --- | --- | --- | --- |
| 11 | Via dei tetti: veleria, casa 2, casa 3, terrazza, loggia, arco, banchina | Cadute 4,3 e 4,4 m; da +17 a +3,5 | Scavalco, salto, capriola |
| 12 | Cengia | Masso 0,9 m, varco 1,8 m, scala di corda 10 m | Scavalco, salto, scala |
| 13 | Altopiano | Appiglio 2 m dalla veleria, parete 4 m dalla strada | Appiglio, arrampicata |
| 14 | Blocchi della cava | 1,2, 1,3 e 2,5 m: serve una lastra da 0,4 m | Appiglio |
| 15 | Torre | Pioli da +5,6 a +14 | Scala |
| 16 | Muro della banchina, x 3 | 3,5 m sugli anelli d'ormeggio | Arrampicata |

Il lato est della rimessa deve restare più alto della loggia, altrimenti i tetti aggirano il cancello dello scivolo.

**Movimenti del nuovo Wren da creare:** scavalco, appiglio, scala, arrampicata. Il codice c'è già (`player_stats.gd`), le animazioni sono del vecchio Wren. Salto e capriola hanno la base nuova; l'atterraggio va corretto. Nessuna mossa nuova da zero.

## Ampliamento, un passo alla volta

| Ordine | Zona | Area | Giro | Manca oggi | Peso stimato |
| --- | --- | --- | --- | --- | --- |
| 0 | Revisione dentro il porto | 0 | | Tutto quanto sopra | Basso |
| 1 | Molo vecchio, a sud | circa 350 m² | 69 m, 12 s di corsa | Inizio tranquillo, primo salto, attracco in acqua profonda | Pochi modelli, vista pesante |
| 2 | Saline di levante, a est | circa 800 m² | 142 m, 24 s | Raccolta, scontro in piano, origine del sale; chiude il giro | Medio |
| 3 | Ciglio e mulino, a nord, +34 | circa 500 m² | 70 m, 12 s, salite escluse | Arrampicata lunga, vista dell'isola; corda che scende alla locanda | Alto: solo dopo pini e piante alleggeriti |

Totale circa 1.650 m² in più su 5.000. Aree e posizioni si fissano nel grigio. Lo script delle scorciatoie dà 19 luoghi, 32 combinazioni, nessun blocco: si torna sempre a spiaggia e locanda.

Non proposti: secondo villaggio, altra grotta, barca da guidare, nuoto, scivolate.

## Contraddizioni segnalate, non risolte

- La tavola approvata del portone mostra una strada e colline: su un'isola diventano il sentiero delle saline.
- La parete nord era approvata senza appigli: il ciglio ne aggiunge una via.
- I documenti descrivono The Narrows con due rive e come capitolo 10. Se ne parla quando riprende la trama.
- Alcuni documenti prevedono il nuoto; il codice riporta all'ultimo punto asciutto. Si consiglia di tenere il codice.
