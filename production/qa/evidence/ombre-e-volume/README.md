# Ombre e volume sulle Hollow Plains

Tre tecniche, **tutte spente nel gioco**: ombre d'orizzonte, ciuffi e conche nel prato, chiome come volumi. Schede in
[TECNICHE.md](../../../../docs/TECNICHE.md).

- `prima-e-dopo-7.0.jpg`, `prima-e-dopo-17.8.jpg`: stessa inquadratura, tecniche spente e tutte e tre accese.
- `prato-piu-fermo.jpg`: oggi e prato a ciuffi con i fili allargati (25/12), alle 7, bordi lisci 4x; sotto, due ritagli
  ingranditi. È la versione attuale del prato: le due immagini sopra mostrano quella prima.
- `tre-versioni.jpg`: oggi, "Luce che attraversa i materiali", queste tecniche.

Immagini fatte nel cloud (disegno del processore): valgono per l'aspetto, non per i millisecondi. Riaccese e spente di nuovo,
le viste tornano quelle di partenza: identiche dove misurate a scena ferma, entro 0,6 su 255 di media nelle prime due viste.

## Misura sul PC (QHD, un comando solo)

Dalla radice del progetto, con gli asset già importati:

```
godot --path . --rendering-method forward_plus --resolution 2560x1440 res://tools/godot/shade_compare.tscn -- production/qa/evidence/ombre-e-volume/pc
```

Scrive in `pc/` un `report.json` con scheda, dimensione, millisecondi e chiamate di disegno per quattro viste, due ore e sei
stati: `prima`, `ombre_lunghe`, `erba`, `chiome`, `insieme`, `ritorno`. `ritorno` è `prima` rifatta alla fine: la distanza fra
le due è il rumore della misura. Controllare che `size` sia `(2560, 1440)`.
