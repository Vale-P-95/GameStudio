# Pelo e piume: la luce entra nel manto

PROTOTIPO, NON PER LA PRODUZIONE. Stato: concluso. Spento nel gioco.

## Problema

Oggi una creatura pelosa è una statua dipinta: la luce si ferma sulla superficie (`creature_paint`).
In controluce le ciocche sono sagome piatte, tra una ciocca e l'altra l'ombra è grigia, il riflesso
è quello della plastica.

**Ipotesi:** se il modello sa quanti peli la luce incontra in ogni direzione, volume e colore escono
da soli, senza aloni scelti a mano.

## Come funziona

1. **Quanti peli.** `strumenti/bake_coat.py` lancia 96 raggi da ogni vertice della mesh vera e misura
   quanto manto c'è fino all'aria. Ne restano quattro numeri: `n(w) = max(c0 + c·w, 0)`.
   In più: direzione del pelo (dove rilievo e pittura cambiano meno), maschera pelo/pelle, altezza nel manto.
2. **Che cosa prende ogni pelo.** Dal colore dipinto `R`, per canale:
   `k = 0,1 (1 − R²) / √R`, `e = exp(−k n)`, luce che esce dietro `T = (1 − R²) e / (1 − R² e²)`.
   È Kubelka-Munk con diffusione per pelo `0,2 √R`: la costante viene dai fotoni di `fibre_montecarlo.py`.
   Un pelo bruno toglie più blu che rosso: in profondità il manto si scalda invece di ingrigire.
3. **Lato al sole.** Radici sotto `n = peli (1 − h) / (N·L)` peli, punte in piena luce; Lommel-Seeliger al
   posto di Lambert per la luce diffusa una volta sola. Riflesso lungo il pelo, largo 10 gradi (Marschner).
4. **Controluce.** `T(n)` verso il sole, con l'ombra cercata sul lato lontano della ciocca (`LIGHT_VERTEX`).
   Non è un bordo legato allo sguardo: dove il manto è spesso resta scuro, in ombra piena non passa nulla.
5. **Piume** (`feather.gdshader`). Conta le lamine invece dei peli. Due lamine valgono una lamina doppia,
   `T(2) = T² / (1 − R²)`. Il rachide è opaco.

## Come si avvia

```sh
godot --headless --path . --import
godot --headless --path . --script res://strumenti/estrai.gd -- basajaun volpe bonnacon wren ala tarabuso
cd strumenti && pip install numpy scipy pillow embreex
python3 bake_coat.py basajaun 150 0.45
python3 bake_coat.py volpe 300 0.25
python3 bake_coat.py bonnacon 300 0.3
python3 bake_coat.py wren 900 0.12
python3 bake_coat.py ala 1 0.3 sheets
for i in 0 1 2 3 4; do python3 bake_coat.py tarabuso_$i 1 0.06 shells; done
python3 fibre_montecarlo.py && python3 verifica.py   # esce con 1 se una prova fallisce
cd .. && ./tutto.sh                                  # immagini in shots/
```

I `.glb` elencati in `modelli.gd` vanno copiati dal gioco in `tmp_assets/` (fuori da git).
`comune/` è un collegamento a `../comune`. `shaders/oggi/` è la copia degli shader di oggi.

## Numeri

| Prova | Risultato |
|---|---|
| Luce che attraversa il manto, contro i fotoni | errore medio 0,034 (il prodotto semplice `a^n`: 0,151) |
| La stessa a 60 gradi | 0,022 |
| Luce restituita da un manto finito | 0,016 |
| Energia, lato al sole e lato lontano | mai sopra 1 |
| Quattro numeri per vertice, contro i raggi | errore medio 0,17 sulle creature, 0,13 sull'ala: è l'anello debole |
| Peso | 8 byte per vertice; `volpe_nove_code_LOD1`: 275 KB |
| Letture di texture | 4 per pixel (oggi 3), la quarta è un mip piccolo |
| Operazioni per pixel | circa 260 contro 70 (stima a mano, non misurata) |

Luminosità rispetto a oggi, sulle parti che cambiano:

| | Controluce | Di lato | Mezzogiorno | Ombra piena | Luna alle spalle |
|---|---|---|---|---|---|
| Basajaun | 1,33 | 1,12 | 0,95 (figura intera 0,90) | 0,89 | 1,9 |
| Bonnacon | 0,97 | 1,12 | 0,96 | 0,90 | 1,4 |
| Volpe | 1,29 | 1,17 | 1,03 | non in tavola | non in tavola |
| Capelli di Wren | 0,72 | 0,82 | 0,95 | non in tavola | non in tavola |
| Ala di prova | 1,86 | 0,98 | 0,96 | identica | non in tavola |

A mezzogiorno il basajaun intero supera di poco la soglia del 5%: si corregge con `height_mean`.

## Limiti

- **Capelli di Wren: non conviene.** Sono così scuri che la luce non passa, in controluce perdono il bordo
  chiaro di oggi e a mezzogiorno il riflesso è a chiazze. Tenere `wren_hair.gdshader`.
- **Tarabuso: non pronto.** Pochi vertici per ala: la luce passa a macchie. Le zampe si accendono e il filo
  d'ala in controluce è più spento di oggi. Servono piume modellate e una maschera. Il corpo ha anche le
  normali rovesciate nel file del gioco. L'effetto delle piume si vede sull'ala di prova, che non è un asset.
- Di lato e a mezzogiorno il guadagno è discreto, non spettacolare. Il salto è in controluce, sulle punte.
- Su peli chiari l'ombra di una ciocca sull'altra in controluce ha un taglio netto (code della volpe).
- Solo il basajaun ha la maschera pelle/pelo. Corna, muso e zoccoli del bonnacon sono trattati come pelo.
- Provato su modelli fermi: le animazioni non sono state provate. I millisecondi vanno misurati sulla GTX 1660 Super.
- La direzione del pelo è dedotta: dove il manto è liscio diventa "verso il basso".
