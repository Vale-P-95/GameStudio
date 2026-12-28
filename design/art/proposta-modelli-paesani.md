# Proposta: modelli dei paesani

Stato: **approvata da Valerio il 22/12/2026** con 3 basi (circa 67 crediti). Tavole e basi le genera la sessione "Creare i modelli dei paesani"; rifinitura, varianti e scheletro in Blender li fa un thread dedicato.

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

1. **Basi:** image-to-3D di Higgsfield (Meshy per la forma, Tripo per la pelle, D-083), poi rifinitura in Blender con texture 4K. È quello che chiedono la regola di qualità 3D e D-084 per volti e personaggi.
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

## Scheletro: cosa serve per usare la libreria

Riferimento: `assets/art/3d/characters/mannequin/char_mannequin_ual_v01.glb` (nodo armatura `Rig`). Il modo più sicuro è partire dalla sua armatura e adattarla alla base, non crearne una nuova.

1. **53 ossa, stessi nomi e stessa gerarchia:** `root` > `DEF-hips` > `DEF-spine.001`-`003` > `DEF-neck` > `DEF-head`; per lato (`.L`, `.R`) `DEF-shoulder`, `DEF-upper_arm`, `DEF-forearm`, `DEF-hand` e cinque dita da tre ossa (`DEF-f_index|f_middle|f_ring|f_pinky.01`-`03`, `DEF-thumb.01`-`03`); `DEF-thigh`, `DEF-shin`, `DEF-foot`, `DEF-toe`.
2. **Posa di riposo a T con gli stessi orientamenti (roll compreso).** Le clip salvano rotazioni locali: un orientamento diverso torce gli arti. Le basi sono in posa ad A: si porta l'armatura sulla mesh, si fa il bind, poi si riporta tutto a T e la si applica come riposo senza cambiare i roll.
3. **Unità e assi:** metri, piedi a quota 0, faccia verso +Z in glTF (`.L` sul lato +X), trasformazioni applicate. Nel manichino il bacino è a 0,92 m e l'osso della testa a 1,57 m.
4. **Proporzioni diverse (soprattutto Pim, 1,34 m):** le tracce di posizione vanno tolte, tranne quella di `DEF-hips`, che va scalata sul rapporto di lunghezza delle gambe (o si usa il retargeting di Godot con `SkeletonProfileHumanoid`). La velocità di camminata si scala allo stesso modo, altrimenti i piedi scivolano.
5. **UAL2:** ha nomi diversi (`pelvis`, `spine_01`, `thigh_l`, `ball_l`...). La mappa è in `prototypes/paesani-aggancio-piedi/prova.gd`; le 12 ossa finali `*_leaf` si scartano. Sulle 53 comuni, gerarchia e riposo coincidono (meno di 0,04°).
6. **Gonna della donna:** pesi sulle cosce con verifica in camminata e in `Farm_PlantSeed`, per evitare compenetrazioni.

## Scivolamento dei piedi

Nella prova di UAL2 i piedi scivolavano nel passaggio da un'azione alla camminata. Una partenza dedicata con piede agganciato (IK a due ossa) porta la strisciata da 77 a 4 cm nella scena di prova: codice e misure in `prototypes/paesani-aggancio-piedi/`. Va ancora portata nel gioco quando ci saranno i modelli.
