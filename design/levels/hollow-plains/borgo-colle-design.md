# Borgo sotto la rovina: un colle vero

Voce 6 di `design/art/revisione-grafica-2026-12-22.md`. Concept:
`assets/art/concept/environments/hollow-plains-insieme-borgo-sotto-rovina.jpg`. Confronto:
`production/qa/evidence/environments/hollow-plains-colle-borgo-2026-12-23.jpg`.

## Com'è fatto (`gen_layout.py`)

- `crag()`: ripiani, muri, sentieri, ruscello e masso del mastio restano alle loro quote; fuori da questa impronta il
  terreno cade di circa 17 m in 11 m, fino alla pianura. Verso valle, dove sale il sentiero, la caduta è più dolce.
  `CliffDressing` veste le pareti di roccia. Manopole: `CRAG`.
- `crag_keeps()`: `no_cliffs` copre solo il borgo costruito (prima un cerchio di 46 m).
- Case del borgo più ampie (`s=1.3` e `1.4` in `gen_borgo.py`), con `house_hill` 2 m più a ovest.

`borgo-colle-profilo.png` è il primo schizzo, superato dalla pianta del 26/12/2026 (sotto).

## La pianta presa dalla tavola (26/12/2026)

La telecamera della tavola è stata ricavata coi conti: coordinate locali (u -11,8; v 62), occhio a quota 43,5 m, sguardo dritto
verso monte, 2,8° in giù, campo 52°. Da lì ogni massa ha avuto il suo posto:

- Mastio (scala 1,12) in fondo a destra, su un masso che sale di 7,5 m sopra la corte: `KEEP`, fianco di circa 35°.
- Dal grande arco una seconda scala e una rampa portano al mastio; attorno alla torre si gira a piedi.
- Mura di cresta spostate verso il centro: il colle è più stretto e a sinistra si vede la pianura.
- Orto delle arnie più basso (2,1 m) e a mezza costa: dall'alto della via si vede dentro.
- Casa a onda accanto alla casa nella collina, ponticello fra il sentiero e il loro cortile, sorgente con vasca nel cortile di sopra.

## Le forme della tavola (26/12/2026, secondo giro)

Prima e dopo: `production/qa/evidence/environments/hollow-plains-forme-2026-12-26.jpg`.

- **Scalinata** (`stairs_borgo`, `FLIGHT_*` in `gen_borgo.py`): scende 4,6 m in 14 m con una curva dolce, dal ripiano delle arnie al prato
  basso. `FLIGHT_AXIS` e' l'asse del modello: se si rifa' il pezzo si aggiorna qui, perche' da li' vengono lo scavo del terreno
  (`FLIGHT_BED`, 30 cm sotto i gradoni), il sentiero e le zone senza erba.
- **Arco** a scala 1,1 (era 1,3): il modello nuovo ha gia' 6 m di luce e muro spesso 2,4 m.
- **Muri di contenimento**: i moduli non stanno mai piu' larghi del loro passo di 3 m, altrimenti resta una fessura.
- **Mura di cresta**: sequenza `cabcaba`, due moduli girati, cosi' le torrette non si ripetono.
- **Casa nella collina con porta tonda** (`house_burrow`) al posto della casa a onda; la stanza dentro e' la stessa.
- **Prato**: tutto il colle e' tinto di verde-dorato (`greens()`), la tavola lo stacca dalla piana di grano.

## Rigenerare il borgo

`hollow_plains_layout.json` ha correzioni fatte a mano: `gen_layout.py --install` le perde, quindi non si usa. Dopo una modifica a
`gen_borgo.py` si lancia `python3 design/levels/hollow-plains/recompose_borgo.py`: riscrive solo gli oggetti del borgo, le voci che ne
dipendono e la finestra del colle in terreno e tinta. Se cambia il ruscello, controllare anche i punti di raccolta
(`hollow_plains_gathering.json`: `stone_brook`, `rush_brook`, `rush_brook_low`, `beeswax_tower`) e il cesto `basket_tower_bees`.

## Da fare

Tempo per fotogramma non misurato sulla GTX 1660 Super. Qui il numero di primitive è simile a prima.

## La salita al borgo

`approach_land()`, `APPROACH`, `HILL_FIELDS`, `KNOLLS`, `HILL_GROVES` in `gen_layout.py`: ondulazioni, via incassata
con cordoli e muretti, due campi di grano, poggi rocciosi, alberi. Nove oggetti da
`tools/blender/hollow_plains_roadside.py`; il grano si tinge d'oro con `tint` nel catalogo. Confronto:
`production/qa/evidence/environments/hollow-plains-salita-2026-12-23.jpg`.

Da controllare sul PC: tempo per fotogramma sulla salita; resa Godot/Blender dei nuovi oggetti con `model_lab.py`.
