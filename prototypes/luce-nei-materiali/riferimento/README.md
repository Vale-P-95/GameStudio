# Riferimento: la verità contro cui si misurano le formule

PROTOTIPO, non per la produzione. Stato: concluso, in attesa di decidere se `light_path_v2.gdshaderinc` sostituisce `comune/light_path.gdshaderinc`.

## Problema

Le formule veloci della luce dentro la materia sembrano giuste perché le immagini sono belle. Qui si controlla se lo sono davvero, e dove sbagliano si correggono.

## Come funziona, in parole semplici

`mc_volume.c` è un simulatore lento e fedele: lancia milioni di raggi e li fa urtare, deviare, colorarsi e uscire, senza scorciatoie. I corpi provati sono una lastra, una sfera, un cuneo sottile, un cumulo di neve con il labbro sporgente e chiome fatte di migliaia di foglie vere e separate, anche raccolte in ciuffi. Il risultato è la "verità", salvata in `data/`. Le formule dello shader si confrontano con quei numeri.

Controllo del simulatore: una lastra bianca spessa 20 cammini lascia passare il 6,21%, la teoria dice 6,22%.

## Cosa cambia nella v2

1. **Campo a corda.** Ogni vertice tiene ancora quattro numeri, ma letti come i due pezzi di una corda dentro una palla: `s = d·luce`, `h = √(s² + q²)`, verso il sole `h + s`, dall'altra parte `h − s`. È esatto nella palla uniforme (teorema delle corde), non diventa mai negativo e dà gratis anche quanta materia c'è dietro.
2. **Bagliore della chioma.** La luce diffusa cresce entrando, ha il massimo circa una foglia dentro e poi si perde dal lato opposto, dove nessuno la rimanda. La v1 non contava questa perdita.
3. **Una sola formula per fogli e corpi spessi**, quella a due flussi (Kubelka-Munk): `(1 − A²)·e / (1 − A²·e²)`. Per i corpi spessi il decadimento si ricava dal colore: `k = (1 − A)(1,25 − 0,5·A)`, che vale 3/4 (1 − A) per la materia chiara e 1 per quella nera. La formula di Burley descrive la luce che riesce dal lato illuminato, non quella che attraversa.
4. **Avvolgimento misurato.** Quanto la luce gira attorno a una forma tonda non è un gusto: è `(2 + 0,8·A) · cammino libero / raggio`.

## Numeri (errore sulla frazione di luce, da 0 a 1)

| Prova | v1: massimo / medio | v2: massimo / medio |
|---|---|---|
| Lastra con sole di fronte | 0,935 / 0,295 | 0,021 / 0,005 |
| Cuneo di pelle | 0,657 / 0,192 | 0,014 / 0,005 |
| Cuneo di cera | 0,278 / 0,102 | 0,024 / 0,007 |
| Cuneo di ghiaccio | 0,187 / 0,105 | 0,037 / 0,009 |
| Labbro di neve | 0,560 / 0,139 | 0,175 / 0,043 |
| Foglia, dal suo colore alla luce che passa | 0,083 / 0,031 | 0,018 / 0,006 |
| Luce diffusa nella chioma | 0,363 / 0,073 | 0,067 / 0,006 |

"Medio" è lo scarto quadratico medio. Tra 2 e 10 cammini, su dieci dei dodici colori provati, la v1 dà in mediana il 35% della luce vera, la v2 il 99%. I massimi della lastra v1 vengono dai bordi sottilissimi, dove Burley dà il colore del corpo invece di lasciar passare tutto. Il giro di andata e ritorno di Kubelka-Munk è esatto.

La luce diffusa della v1 nelle chiome sbaglia più che non metterla affatto (0,073 contro 0,047): in mediana è 2,4 volte troppa, fino a circa 10 volte sul lato lontano dal sole.

Costanti della chioma ricavate su quattro chiome soltanto e provate sulle altre tre (fitta, alta, a ciuffi): errore medio 0,007.

### Quattro numeri per vertice: errore medio sulla luce che arriva

| Chioma | L1 (v1) | L1 + quadrato (5 numeri) | Corda | Corda rifinita |
|---|---|---|---|---|
| tonda | 0,141 | 0,061 | 0,037 | 0,018 |
| morbida | 0,145 | 0,081 | 0,059 | 0,032 |
| larga | 0,143 | 0,089 | 0,078 | 0,052 |
| alta | 0,152 | 0,090 | 0,070 | 0,037 |
| a gruppi di masse | 0,166 | 0,125 | 0,122 | 0,100 |
| cono | 0,174 | 0,123 | 0,110 | 0,057 |

"Rifinita" vuol dire qualche passo in più nel precalcolo (`fit_chord_seen` in `path_encoding.py`): in gioco costa uguale.

- **4 byte bastano**: con scala 8 e passi a radice quadrata l'errore medio è 0,003, metà della v1.
- **Si fa la media della luce, non dello spessore** (si salva `−ln` della trasmittanza media). Con ciuffi e buchi la media degli spessori scurisce: in un caso irregolare 0,14 invece di 0,33. Nella chioma a ciuffi simulata uno spessore nominale di 4,15 si comporta come 3,1.

Immagini: `plots/chioma.png`, `plots/lastra.png`, `plots/cuneo-neve.png`, `plots/sfera.png`, `plots/codifica.png`.

## Come si usa

```
godot --headless --path . -s res://test_light_path.gd        # 19 prove, codice di uscita 0 se va tutto bene
godot --path . -s res://test_light_path.gd -- gpu             # in più, lo shader vero contro la copia in GDScript
python3 measure.py                                            # rifà tabelle e immagini (numpy, scipy, matplotlib)
python3 run_truth.py ; python3 path_encoding.py               # rifà la verità (gcc, circa 20 minuti)
```

`light_path_math.gd` è la stessa matematica in GDScript, utile per il precalcolo.

## Come passare dalla v1

- I nomi della v1 compilano ancora. `path_depth` legge i campi vecchi. Quelli nuovi si leggono con `path_chord`, e si precalcolano in modo diverso: **i due formati non si mescolano**.
- `path_split` ora suppone una chioma media alle spalle. Meglio `path_glow(path_chord(campo, sole), R + T)`.
- `slab_transmittance` ora vale 1 a spessore zero, non il colore, e contiene anche la luce diretta. Va moltiplicata per `abs(N·L)`. Porta già il suo colore: si passa da `per_albedo`, come prima.
- Se la texture contiene il colore di **una** foglia, si usa `sheet_transmittance_seen`. Spessori `sx` in verde: giovane 0,63, matura 0,52, gialla 0,98.

## Costo (stimato contando le operazioni, non misurato su scheda video)

Nessuna lettura di texture, 4 byte per vertice. Operazioni scalari circa: `path_chord` 9, `path_glow` 30, foglio 25, foglio dal suo colore 55, corpo spesso 60. Il corpo spesso supera il tetto di 30: se colore e materia sono fissi, `k`, `side` e `thick` si calcolano una volta e ne restano circa 30.

## Limiti

- **Punta del labbro di neve**: la v2 dà fino a 0,17 di luce in più del vero, perché lì il sole entra di striscio e la formula non lo sa. Oltre 100 cammini dà quasi zero invece di mezzo centesimo.
- **Sfere piccole, lato buio**: serve `half_width`. Senza, la luce è circa 3 volte troppa; con, l'errore resta entro un fattore 2. Avvolgimento e corpo spesso insieme contano due volte la stessa luce sulle sfere piccole (raggio sotto 4 cammini): lì basta l'avvolgimento.
- **Luce del cielo**: `body_transmittance` è fatta per il sole di fronte. Con luce diffusa dà circa il 26% in più. Con sole radente non è stata corretta.
- **`path_glow_net`** (differenza tra le due facce della foglia) dimezza circa l'errore, ma è un aggiustamento sui dati, non una derivazione. In `path_glow` la forma viene dalla fisica, le cinque costanti dal confronto con la simulazione.
- **Chiome a masse separate**: quattro numeri non bastano per descriverle bene (errore 0,10). Conviene un campo per massa.
- I dati ottici della cera sono ipotizzati; quelli delle foglie sono simulati, non misurati. Nessuna rifrazione alla superficie.
