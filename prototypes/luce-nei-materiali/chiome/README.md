# Luce nelle chiome (prototipo)

Due giri. Il secondo (`crown_leaves_2.gdshader`) è quello da valutare: `shots/giro2_confronto.jpg` (oggi, giro 1, giro 2) e `shots/giro2_dettaglio.jpg`. Il primo resta per confronto.

# Giro 2

## Problema

Il giro 1 era giusto ma timido: con il sole dietro, la chioma restava una massa scura con un bordo acceso.

## Come funziona

1. **Raggi fra i ciuffi.** Se passa il 20% del sole, non è un sole al 20% su tutte le foglie: è sole pieno sul 20% di loro. Ogni raggio di sole ha un numero fra 0 e 1, uguale lungo tutto il raggio, e illumina finché la luce che passa, `exp(-tau)`, è sopra quel numero. La media resta quella giusta. Vicino, anche ogni singola foglia ha il suo numero.
2. **Cielo.** Quattro pezzi (sopra, lato del sole, lato opposto, terra), ognuno con il suo colore, spenti dallo stesso campo: `exp(-(k s + sqrt((k s)^2 + (m q)^2)))`. Le foglie lasciano passare anche il cielo che hanno dietro. Entra da `IRRADIANCE`; l'ombra dipinta prende la tinta del cielo.
3. **Campo a corda (v2) su voxel da 22 cm**, precalcolato in Python (`bake_2.py`) in 10 s la quercia e 5 s l'ontano. Sempre 4 byte per vertice più `COLOR.a`.
4. **Densità vera.** Un fattore per specie da area fogliare e raggruppamento: quercia 4,0 x 0,67, ontano 2,8 x 0,65. Sono valori scelti dentro l'intervallo plausibile per queste piante, non misurati. Le carte della quercia risultano 1,5 volte troppo fitte, quelle dell'ontano 1,2.
5. **Rilievo delle foglie.** `leaf_relief.py` riconosce nella pittura ogni foglia e le sue due metà e dà a ciascuna un'inclinazione. Le mipmap la spengono da sole con la distanza.
6. **Niente più `dFdx` sull'ombra.** L'ombra propria viene tutta dal campo; la mappa delle ombre si legge una volta, oltre la chioma, e risponde solo di muri, colline e altri alberi. Di notte e con la pioggia si legge alla foglia, come oggi, così le lampade funzionano.

## Come si esegue

```sh
python3 leaf_relief.py oak alder      # fields/leaf_relief_*.png   (numpy, scipy, pillow)
python3 bake_2.py oak alder           # fields/*.chord             (serve anche embreex)
python3 bake_2.py --study oak         # voxel e forme del campo a confronto
python3 test_crown_2.py               # esito 0 se tutto passa
SIZE=1440x810 GODOT=/percorso/godot ./shoot.sh /tmp/scatti one:back:today one:back:crown one:back:crown2
```

## Numeri

| Misura | Quercia | Ontano |
|---|---|---|
| Luminosità a mezzogiorno contro oggi, in luce lineare / sullo schermo | +5,1% / 0% | -4,1% / -4,1% |
| Sole sulle foglie dipinte, errore medio contro i voxel | 0,115 | 0,140 |
| Contro raggi sulle carte vere: corda / quattro numeri v1 / un numero solo | 0,126 / 0,167 / 0,215 | 0,162 / 0,179 / 0,241 |
| Cielo sopra attraverso la chioma, errore medio | 0,030 | 0,027 |
| Altri tre pezzi di cielo | 0,08-0,09 | 0,07-0,08 |
| Oltre la chioma, ombra propria sparita (giusto 1) | 0,98 | 0,98 |

| Contrasto fra le masse (quercia) | Oggi | Giro 1 | Giro 2 |
|---|---|---|---|
| sole dietro, 15 gradi | 0,052 | 0,061 | 0,076 |
| sole dietro, 30 gradi | 0,064 | 0,090 | 0,101 |
| sole di lato | 0,105 | 0,109 | 0,132 |
| mezzogiorno | 0,092 | 0,093 | 0,113 |

Voxel più fini servono poco: da 40 a 22 cm l'errore della corda scende solo da 0,132 a 0,126, a 16 cm risale. Il limite sono i quattro numeri, non la griglia.

**Costo** (contato a mano, non misurato): una lettura di texture in più (rilievo, 1024 px, circa 1,3 MB compressa per specie), circa 200 operazioni per pixel più di oggi, 22 valori interpolati contro 5. Una sola lettura delle ombre, come oggi.

## Limiti

- **I raggi sono statistici**: quanta luce passa è calcolato, dove cade esattamente no. Non coincidono con i buchi veri né con le macchie d'ombra a terra.
- In ombra piena la quercia è più scura di oggi: -20% sullo schermo dietro un muro, -25% senza sole. Con il sole dietro la media scende del 6-7%, perché le ombre si chiudono e i ciuffi accesi salgono.
- Nel boschetto a 15 gradi l'effetto è debole: gli alberi dietro coprono il sole con ombre opache.
- Un muro a meno di circa 1,5 m dalla chioma lascia passare luce in alto.
- `sky_gain` è regolato a mano per specie (1,65 e 3,1) per tenere il mezzogiorno.
- Spostando la camera di mezzo pixel cambia di oltre 0,1 il 4,1% dei pixel, contro il 2,6% di oggi (3,5% nel giro 1): un po' più di brulichio. In movimento, con vento e su scheda video vera non è provato.

# Giro 1

PROTOTIPO, spento nel gioco. Stato: concluso, manca la prova su GPU vera. Ipotesi: la luce che attraversa davvero foglie e chioma dà più volume del controluce dipinto, senza cambiare lo stile. Prima e dopo: `shots/confronto.jpg`.

## Problema

Oggi il controluce delle foglie è un colore scelto a mano, acceso quando si guarda verso il sole (`pow(dot(-VIEW, LIGHT))`). La mappa delle ombre dice solo "sole sì o no", quindi una foglia dietro altre foglie è buia come una dietro un muro.

## Come funziona

1. **Quanta chioma attraversa la luce.** `bake.gd` riempie una griglia di voxel da 40 cm con l'area dipinta delle foglie, la calibra con raggi sulle carte vere, marcia in 96 direzioni da ogni vertice e riassume il risultato in quattro numeri: `tau(w) = c0 + c.w`. Sono 4 byte per vertice (`CUSTOM0`), più i metri fino all'uscita nel canale libero `COLOR.a`. I tre livelli di dettaglio leggono la stessa chioma e sono portati alla stessa luce media.
2. **Che colore passa.** La trasmittanza viene dalla pittura della foglia, texel per texel (Kubelka-Munk), tolto lo 0,03 di lucido della pelle. Il rapporto fra luce passata e riflessa si calcola sul canale più forte e vale per tutti e tre: canale per canale il rosso sparisce e l'ontano diventa verde neon.
3. **Dove si vede.** Le foglie dipinte su una carta sono girate in ogni verso: la media di Ross dà `((1+x)/2)^1,65`, mescolata con l'orientamento della carta. Nel profondo resta la luce già rimbalzata fra le foglie, `exp(-tau*sqrt(1-s)) - exp(-tau)`.
4. **Ombra propria e ombra degli altri.** Il motore legge la mappa delle ombre una volta per luce. Qui le due colonne di ogni quadretto di 2x2 pixel la leggono in due punti, alla foglia e oltre la chioma, e si scambiano la risposta con `dFdx`. Nessuna lettura in più.

La rampa a tre toni resta per la luce riflessa.

## Perché due letture (`shots/ombra_tre_soluzioni.jpg`)

Albero in campo aperto, domanda "c'è altro fra me e il sole?", risposta giusta 1:

| Lettura | Quercia | Ontano | Difetto |
|---|---|---|---|
| alla foglia | 0,34 | 0,53 | l'interno resta spento |
| alla foglia / luce media attesa | 0,68 | 0,81 | la media vale per molte foglie, non per un pixel |
| oltre la chioma | 0,96 | 0,97 | sparisce l'ombra fra i ciuffi; le lampade vicine non illuminano più le foglie |
| **tutte e due** | 0,96 | 0,97 | ombra delle foglie a metà risoluzione in orizzontale |

Dietro un muro tutte e quattro danno buio.

## Come si esegue

Copiare in `tmp_assets/` (ignorata da git) i `tree_oak_a_LOD*.glb`, `tree_alder_a_LOD*.glb` e le texture `tree_{oak,alder}_{leaves,bark,bark_normal}.png` del gioco, e creare lì un file `.gdignore`. Poi:

```sh
godot --headless --path . --script res://bake.gd -- tree_oak_a oak   # scrive fields/
godot --headless --path . --script res://test_crown.gd               # esito 0 se tutto passa
GODOT=/percorso/godot ./shoot.sh /tmp/scatti one:back:today one:back:crown
```

## Numeri

| Misura | Quercia | Ontano |
|---|---|---|
| Errore sulla luce (rms) contro la marcia: minimi quadrati su tau | 0,153 | 0,132 |
| idem, su tau della luce media di un cono | 0,116 | 0,129 |
| idem, **sulla luce `exp(-tau)`** (scelto) | 0,098 | 0,120 |
| idem, un solo numero senza direzione | 0,310 | 0,249 |
| Errore contro raggi sulle carte vere (vertici) | 0,137 | 0,166 |
| Luce media ai tre livelli, prima di pareggiarli | 0,32 / 0,37 / 0,40 | 0,52 / 0,56 / 0,57 |
| idem, dopo | 0,30 / 0,31 / 0,31 | 0,49 / 0,50 / 0,51 |
| Luminosità media a mezzogiorno, sullo schermo | +3,3% | +3,6% |
| idem, in luce lineare | +7% | +7% |

- Trasmittanza contro quattro foglie simulate (PROSPECT-D): 0,030 con un solo rapporto, 0,050 canale per canale.
- Costo per pixel: nessuna lettura di texture in più, circa 100 operazioni in più (stima a mano, non misurata su GPU). Per vertice: 4 byte e 8 valori interpolati in più. Bake: 28 s la quercia, 9 s l'ontano.

## Limiti

- In pieno controluce il centro di una chioma fitta resta scuro: la luce passa ai bordi e nei rami radi. La differenza maggiore si vede di lato e da sotto i rami.
- In ombra piena la chioma è più scura di oggi: 6-9% sullo schermo.
- Quattro numeri non descrivono un buco stretto: l'errore tipico su una foglia è 0,1-0,2 della luce del sole.
- Un muro dentro il salto (fino a circa 1,5 m oltre la chioma) può lasciar passare luce.
- Di notte il colore della luce passata è spento a mano (`moon_light`).
- Le ombre si leggono verso `sun_glint`: se sole e parametro globale non coincidono, la lettura è sbagliata.
- `dFdx` dentro `light()` è provato solo sul renderer software. Va provato su GPU vera, con MSAA e con ombreggiatura variabile (VRS).
