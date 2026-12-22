# Proposta: modelli dei paesani

Stato: **proposta** (22/12/2026), da approvare. Nessun credito speso. Il file è di competenza di Art direction: questa è la proposta, non una decisione.

## Cosa manca

Nel gioco non c'è nessun modello di paesano e in `assets/art/concept/characters/` ci sono solo i concept di Wren. Le battute di Stillmere (`src/levels/stillmere/data/stillmere_table.json`) nominano Pim, il barcaiolo, una donna alle griglie del pesce, un boscaiolo e un pastore. La nonna di Pim si sente e non si vede, quindi non serve. L'uomo selvatico è un personaggio a parte e non rientra qui.

## Quanti servono per Stillmere

| Figura | Modello | Note |
|---|---|---|
| Pim, 10 anni | base **bambino**, unica | ha il suo colore firma e un volto che si vede da vicino |
| Barcaiolo, boscaiolo, pastore | base **uomo adulto** | tre varianti |
| Donna alle griglie | base **donna adulta** | una variante |
| Tre figure di sfondo | le due basi adulte | tre varianti |

Totale: **8 figure da 3 basi**. Le figure di sfondo sono un'ipotesi mia per non avere un villaggio vuoto.

## Da quali concept

Non esistono ancora. Tre tavole multivista (una per base, quattro viste in posa A) con `muse_image_2_0`, scritte dalle descrizioni di `design/narrative/stillmere-parti-comuni.md` (Pim) e dalla direzione artistica, con la palette di `design/art/stillmere-bibbia-visiva.md`. Vanno approvate prima delle basi 3D.

## Come si fanno

1. **Basi:** image-to-3D di Higgsfield (`hunyuan3d_v3_1_image_to_3d`), poi rifinitura in Blender con texture 4K. È quello che chiedono la regola di qualità 3D e D-055 per volti e personaggi.
2. **Scheletro:** quello del manichino (Universal Animation Library), pesato in Blender, a zero crediti. Così le clip di UAL e UAL2 valgono per tutti; per il bambino vanno controllate per le proporzioni.
3. **Varianti in Blender, zero crediti:** colori dei vestiti, grembiuli, cappelli, scialli, cesti e attrezzi, altezza e corporatura. Il volto resta quello della base (regola "volto dalla base"): cappelli e capelli servono a non farlo notare.

## Costo stimato

| Voce | Crediti |
|---|---|
| 3 tavole concept (0,25 l'una) | 0,75 |
| 3 basi 3D con 4 viste (22 l'una) | 66 |
| Rig, varianti, animazioni | 0 |
| **Totale** | **circa 67** |

Saldo letto il 22/12/2026: **217,62**. Gli ultimi 100 sono riservati ai concept, quindi i disponibili sono 117,62: dopo la spesa resterebbero circa 150 crediti di saldo, con margine per rifare una o due basi (22 l'una). Prima di ogni base si fa il preventivo (`get_cost`). Vale il limite del piano consumi: nessuna nuova base se più di 2 aspettano Blender.

**Più avanti:** le altre terre riusano le due basi adulte con vestiti nuovi fatti in Blender; solo i personaggi con un arco proprio (per esempio Lord Fell) chiedono una base loro, 22 crediti ciascuno.

## Alternative a zero crediti

| Opzione | Vantaggio | Limite |
|---|---|---|
| [Universal Base Characters](https://quaternius.com/packs/universalbasecharacters.html) (CC0, compatibile con UAL) | gratis e subito animabile | non ha un corpo da bambino; volti e stile non sono quelli dei nostri concept |
| [MPFB2](https://static.makehumancommunity.org/about/license.html) per Blender (contenuti base CC0) | corpi di ogni età | rig da adattare; aspetto realistico, lontano dal libro illustrato |

Le consiglio solo come **segnaposto** finché le basi non sono pronte: come modelli finali andrebbero contro la regola sui volti.

## Prima di usare le animazioni

Nella prova di UAL2 i piedi scivolano nel passaggio da un'azione alla camminata ([ricerca-strumenti-github-2026-12.md](../../docs/tech/ricerca-strumenti-github-2026-12.md)). La correzione è in prova a parte.

## Decisione richiesta

Approvare le 3 basi (circa 67 crediti) e l'elenco delle 8 figure, oppure ridurre a Pim più una base adulta (circa 45 crediti, villaggio più ripetitivo).
