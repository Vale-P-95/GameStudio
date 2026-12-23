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

`borgo-colle-profilo.png` è il primo schizzo; le quote dei ripiani non sono cambiate.

## Rigenerare il layout

Il layout in `src/levels/hollow_plains/data/` ha varianti di oggetti messe a mano (PR 435) che il generatore non
conosce. `gen_layout.py --install` le perde: confrontare l'uscita con quella del generatore precedente e portare solo
la differenza.

## Da fare

Tempo per fotogramma non misurato sulla GTX 1660 Super. Qui il numero di primitive è simile a prima.

## La salita al borgo (in corso, 2026-12-23)

`approach_land()`, `APPROACH`, `HILL_FIELDS`, `KNOLLS`, `HILL_GROVES` in `gen_layout.py`; 9 oggetti nuovi da
`tools/blender/hollow_plains_roadside.py`. Porte raggiunte: 42, nessun problema.

Da fare prima di unire: il grano nel gioco è verde scuro (in Blender è dorato; il materiale dell'erba ignora la
scelta di paglia fatta nelle UV); affioramenti e sassi da controllare da vicino (un sasso di `field_rocks` è
zebrato); confronto col concept; confronto Godot/Blender dei nuovi oggetti; misura sul PC.
