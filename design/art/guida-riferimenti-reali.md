# Foto e video veri come riferimento

Vale per mare, fiumi, spiagge, foreste, piante, rocce, cielo, edifici, materiali e oggetti: ogni volta che si genera o si costruisce qualcosa che esiste in natura o nella realtà (D-106). Per le animazioni vale [guida-animazioni.md](guida-animazioni.md) §2.

La raccolta è nella cartella condivisa del progetto, `ricerche/riferimenti-reali/`, fuori dal repository. **Prima di cercare, guarda se il soggetto c'è già.**

## 1. Cercare

Da 5 a 8 foto dello stesso soggetto, di un luogo coerente con il gioco:

| Vista | Quante | Che cosa deve far vedere |
| --- | --- | --- |
| Insieme | 1-2 | forma, proporzioni, rapporto con ciò che sta intorno |
| Distanza media | 2-3 | come è composto, ripetizioni e differenze |
| Dettaglio | 1-2 | materiale, superficie, bordi, usura |
| Luce o meteo diversi | 1-2 | che cosa cambia: sole radente, coperto, bagnato |

Se il soggetto si muove (acqua, fronde, fuoco, nuvole) si aggiungono 1-2 video a camera ferma.

Fonti utili: Wikimedia Commons (foto e video), Poly Haven e ambientCG (scansioni di materiali, HDRI), iNaturalist (piante e rocce nel loro ambiente).

## 2. Controllare la licenza, file per file

| Licenza | Scaricare e allegare a un prompt | Usare dentro il gioco |
| --- | --- | --- |
| CC0, pubblico dominio | sì | sì |
| CC BY | sì, annotando l'autore | solo con il credito scritto in `docs/third-party/` |
| CC BY-SA | sì, annotando l'autore | no |
| Con NC o ND, tutti i diritti riservati, non dichiarata | no: si guarda e si tiene il link | no |

Scaricare foto e video con licenza libera (le prime tre righe) non richiede il permesso di Valerio. Generare video sì.

Su Wikimedia e iNaturalist la licenza cambia da un file all'altro: si legge nella pagina del file, non in quella del sito.

## 3. Scrivere la scheda

Una cartella per soggetto (`superfici/`, `vegetazione/`, `rocce/`, `oggetti/`, `cielo-mare/`, `persone/`) con le immagini `vera-*`, `fonte.md` (link, autore, licenza, data, uso) e `scheda.md`:

| Voce | Che cosa si scrive | Esempio per un'onda sulla riva |
| --- | --- | --- |
| Forma | sagoma e volumi | fronte basso e irregolare, mai una linea dritta |
| Proporzioni | misure o rapporti | lingua d'acqua di pochi centimetri, schiuma larga un palmo |
| Colori | 3-5 valori presi dalle foto | verde bruno sul fondo basso, grigio chiaro la schiuma |
| Materiali | superficie e risposta alla luce | velo trasparente, riflesso netto sulla sabbia bagnata |
| Movimento | che cosa si muove, con che tempi | arriva veloce, si ferma, si ritira lasciando pizzi |
| Luce e meteo | che cosa cambia | col coperto sparisce il riflesso, con la mareggiata cresce la schiuma |
| Errori da evitare | i difetti tipici di un'immagine generata o di un modello | schiuma a righe uguali, acqua che taglia di netto la riva |

Si scrivono solo i tratti **visti nelle foto**, ciascuno con la foto da cui viene. Ciò che si sa ma non si vede va segnato come tale.

## 4. Scrivere il prompt

Si parte dalla scheda, con la [guida ai prompt](guida-prompt-higgsfield.md). A ogni foto allegata si dà un ruolo: forma, materiale, colore, luce o movimento, dicendo che cosa **non** prendere da quella foto. La tavola resta un'immagine originale del nostro mondo: non si ricalca una foto né un luogo riconoscibile.

## 5. Confrontare

Prima di mostrare la tavola a Valerio si affiancano tavola e foto e si controlla la scheda riga per riga: *c'è*, *diverso* o *manca*. Un tratto di forma o di proporzione sbagliato si rigenera. Lo stesso controllo si ripete nel gioco, con la stessa inquadratura e luce, e finisce in `confronto.jpg` con la data.
