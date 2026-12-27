# Altezze dell'atlante degli edifici (prototipo)

**Domanda:** si può ricavare un'altezza credibile per gli edifici delle Pianure senza ridipingere l'atlante?
**Stato:** concluso per la parte altezze. Sì per travi, pietre, paglia e vimini; quasi inutile sull'intonaco.

```
python3 ibrido/altezze_atlante.py ../../assets/art/3d/environments/hollow_plains/hollow_plains_kit \
  --out uscita/ibrido/hollow_plains_kit_h.png --horizons --sheet uscita/ibrido/prova.jpg
```

Scrive `*_h.png` (2048, 8 bit, 1 = superficie, 0 = fondo), `*_h.json` (strisce in pixel dell'atlante 4096) e
`*_h_or0/1.png` (orizzonti k 0-3 e 4-7, `sqrt(t/2)`, chiusi al bordo della striscia). Circa 10 secondi.

**Atlanti in uso nelle Pianure** (`KitSurface._dress`): i GLB con `hp_village_kit` vestono `hollow_plains_kit` (128 modelli,
quasi tutti gli edifici); quelli con `hp_house_kit` vestono `hollow_plains_house` (197: staccionate, muretti, fieno, rocce, menhir).
Servono due mappe: stessa disposizione, dipinti diversi. Le texture citate nei GLB non sono quelle che si vedono.

| Striscia (px 4096) | mm/px U x V (mediana) | Rilievo |
|---|---|---|
| 8 assi 2048x256, y 0-1024 | 1,08 x 1,25 | 2,2 cm; assi dipinte del kit (y 512-1024) 1,0 cm |
| 16 pietre 512x512, y 1024-2048 | 1,76 x 1,95 | 4,5 cm |
| intonaco 0,2048 2048x1024 | 1,96 x 1,96 | 0,6 cm |
| zolla 2048,2048 2048x1024 | 1,88 x 3,12 | 6 cm |
| paglia 0,3072 2048x1024 | 1,14 x 3,12 | 8 cm |
| teste di tronco (due) | 0,40 x 0,40 | 0,3 cm |
| cotto / vimini / ferro | 1,9x1,4 / 1,4x2,1 / 3,1x0,1 | 0,2 / 1,5 / 0,2 cm |
| scuro, fili d'erba, vetro | - | 0 |

**Metodo.** Le sorgenti non hanno altezza (solo colore e normale), quindi si integra la normale già composta, che porta anche
muschio, crepe e festuche aggiunti dopo. Minimi quadrati con bordi liberi (FFT in U se la striscia si ripete), via la deriva
lenta, più la luce dipinta dove la normale non conosce la forma: mazzi della paglia, zolle, fughe del legno.

**Trappole**
- Ogni riquadro di pietra è la faccia di UNA pietra: le fughe del muro sono già geometria. Il rilievo sta dentro la pietra.
- I metri per pixel cambiano molto da pezzo a pezzo (V del legno 0,5-12 mm/px, `stone_arch` e `far_spire` oltre 20). Lo shader deve
  ricavarli dalle derivate di posizione e UV, e limitare la profondità; il json dà solo la mediana.
- Gli orizzonti valgono per i metri/pixel del json: su un pezzo stirato vanno divisi per il fattore di stiramento.
- Le mesh non leggono mai oltre la striscia: bloccare la marcia nel rettangolo, non ripetere. Spostamento `stone_shift` anche qui.
- La normale dipinta è più ripida del vero (le pietre direbbero 4-25 cm): va tenuta per la luce, non per la profondità.
- La cella luminosa (2012,1500, lato 72) è spianata e va esclusa.
