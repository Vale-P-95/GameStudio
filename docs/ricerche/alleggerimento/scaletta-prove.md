# Scaletta delle prove di ottimizzazione

Chiesta da Valerio il 2/1/2027. **Elenco unico delle tecniche trovate nelle ricerche e non ancora provate.** Chi fa un giro di ricerca aggiorna questa pagina, non ne apre un'altra. Quando una prova finisce, la riga esce da qui e l'esito va nella [scheda della tecnica](../../TECNICHE.md).

Giri: [primo](tecniche-nuove-2027-01-02.md), [secondo](tecniche-nuove-giro-2-2027-01-02.md), [terzo](tecniche-nuove-giro-3-2027-01-02.md); "28/12" è la [prima raccolta](tecniche-degli-studi.md).

**Regole comuni.** QHD, FSR 2 al 67%, GTX 1660 Super, tre giri alternati, valore centrale, stesso commit prima e dopo. L'ordine è un giudizio: resa attesa, divisa per rischio e fatica. Le rese sono stime. La soglia di 0,3 ms (circa 1 fps a 60) è proposta qui, perché sotto si confonde con il rumore.

## Per il porto di oggi

| Ord. | Prova | Giro | Dove e con quali viste | Si tiene se | Dipende da | A che punto è |
|---|---|---|---|---|---|---|
| 1 | Ombre di sole e cielo con metà letture e bordo uguale | 2, n. 1 | rupe A, porta e banchina al tramonto; promontorio a mezzogiorno | almeno 0,3 ms, bordo largo uguale, niente grana in movimento | - | PR 1107, in coda sul PC |
| 2 | Immagini di ruvidità in formato leggero | 2, n. 4 | banchina al tramonto da vicino; memoria | circa 73 MB in meno e riflessi uguali | - | PR 1110, aspetta il PC |
| 3 | Vento delle foglie senza il conto inutile | 2, n. 2 | promontorio, rupe A, pineta, giorno e tramonto | almeno 0,3 ms; con vento fermo immagine uguale salvo arrotondamenti | PR 1089 (entrata) | PR 1121: fino a 0,21 ms, resta in deroga |
| 4 | Dettaglio dei modelli sui punti disegnati: soglia 1,25 e 1,5 | 3, n. 3 | prima in cloud i triangoli; poi fondo cava, piazzale di ardesia, porta al tramonto | almeno 0,3 ms e nessun contorno che cambia a occhio, anche camminando | PR 1089 (entrata), per misurare sulla base giusta | da fare |
| 5 | Causa degli scatti: contatori dei programmi grafici accanto a ogni scatto | 3, n. 5 | camminata nelle zone nuove, memoria dei programmi vuota e piena | se i contatori salgono con lo scatto si prepara prima; se no si scarta | - | da fare |
| 6 | Foglie lette meno fini con FSR 2 | 2, n. 5 | promontorio e pineta, fermi e in movimento | foglie non più morbide, e meno brulichio oppure almeno 0,3 ms | PR 1089 (entrata) | PR 1121: fino a 0,58 ms, resta (D-150) |
| 6b | Piante basse senza rilievo dal secondo livello | banco della PR 1089 | promontorio, rupe A, pineta, giorno e tramonto | almeno 0,3 ms e nessuna differenza a occhio, anche camminando | PR 1089 | PR 1121: fino a 0,298 ms, resta in deroga |
| 7 | Direct3D 12 al posto di Vulkan | 1, n. 1 | quattro viste ferme, memoria libera e con 768 MB occupati | regge meglio a memoria piena e non è più lento a memoria libera; poi decide Valerio | - | in coda sul PC |
| 8 | Ombra del cielo aperto tenuta ferma: solo il guadagno massimo | 2, n. 3 | rupe A e porta al tramonto, ombra spenta | se vale almeno 1 ms si costruisce | prova 1 | il banco è nella PR 1107 |
| 9 | Superfici senza texture: solo il guadagno massimo | 1, n. 6 | porta, banchina, spiaggia | se vale almeno 2 ms si prova la lettura a campione e le vernici più semplici da lontano | - | da fare |
| 10 | Mare nascosto: solo il guadagno massimo | 28/12, n. 10 | banchina e spiaggia | se vale almeno 2 ms si provano riflessi a metà risoluzione | - | da fare; prima controllare se il registro ha già il numero |
| 11 | Ombra di Wren da una sola lanterna | 1, n. 5 | porta al tramonto, Wren in moto | solo se alla porta mancano 1-2 fps; si vede, serve il sì di Valerio | esito delle prove 1 e 4 | rimandata |

## Per la cittadina

Da fare sul modello grigio, prima di modellare. Seguono i passi del piano approvato (D-142).

| Ord. | Prova | Giro | Dove e con quali viste | Si tiene se | Dipende da | A che punto è |
|---|---|---|---|---|---|---|
| A | Una casa con i materiali del porto più una sola fascia nuova | 3, n. 1 | accanto alla tavola, a 1 m e a 5 m; memoria | al massimo due materiali nuovi in tutta la cittadina e Valerio la trova varia | grigio approvato | da fare |
| B | Sagome che nascondono, con tetto separato dal porto | 3, n. 4 | piazza, vie, porta alta; numero di sagome lasciate fuori | nessuna sagoma del porto esclusa, niente che sparisce, almeno 0,3 ms nelle vie | modelli divisi per casa | sagome pronte nel grigio (2/1/2027): 20, 632 triangoli, conto separato, nessuna esclusa; il tetto del porto è pieno. Il guadagno si misura con i modelli, perché nel grigio ogni materiale è un pezzo solo |
| C | Visibilità calcolata prima, per zona | 28/12, n. 6 (R-022) | le stesse viste di B, ombre comprese | rende almeno 0,3 ms oltre a B | prova B | da fare solo se B non basta |
| D | Folla a tre livelli, con figure provvisorie | 3, n. 2 | piazza con 10, 20 e 40 figure | si sa quante persone stanno nei 16,7 ms | Valerio decide se e quante persone | aspetta la scelta |

## Non in scaletta

- **Nel gioco dai giri precedenti:** vento fermo lontano e pini netti (PR 1069), lanterna senza piante mosse dal vento (PR 1095).
- **Senza prova perché il processore non frena:** piante lontane a gruppi (1, n. 7), unione degli oggetti uguali (28/12, n. 7). Da riaprire se la cittadina cambia le misure.
- **Scartate:** nelle tabelle finali dei tre giri.
