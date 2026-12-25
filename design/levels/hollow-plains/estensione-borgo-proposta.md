# Proposta: il villaggio del frutteto diventa un borgo

> **Stato (24/12/2026): tavole approvate da Valerio.** La costruzione, a partire dai granai, è seguita dal lavoro sulle Pianure. Le tavole sono un riferimento, non un rilievo:
> misure, percorsi e quote si fissano in `gen_places.py` sulla pianta vera.

Tavole: `assets/art/concept/environments/hollow-plains-estensione-*.jpg` (mappa, veduta, granai, cisterna, moduli).
Sito: circa 320 × 240 m attorno a (-60, 300). Da circa 16 a circa 55 edifici. Il borgo resta abbandonato: porte aperte, nessuno.

| Zona | Dove | A cosa serve a Wren |
| --- | --- | --- |
| Piazza della fontana (esiste) | centro | acqua, orientamento |
| Granai e mulino | ovest | scorte di grano, punto alto, forno per riposare, botola verso un passaggio, solai marci |
| Botteghe | est | banco per riparare le armi, argilla e materiali, scorciatoia sui tetti |
| Frutteti e cisterna a gradini | sud-est | frutta ed erbe, acqua, tunnel verso la piazza, salto nel vuoto |
| Porta con campana | sud | segnale da lontano, ingresso |
| Recinti e rifugio | fuori le mura | pericolo (recinto bruciato), riposo |

## Da risolvere prima di costruire

- **Fluidità.** Dal mulino si vede tutto il borgo: servono LOD, istanze dei moduli ripetuti e una misura in QHD prima di aggiungere le zone.
- **Ordine.** Una zona alla volta, cominciando dai granai, ognuna con la sua misura.
- **Spazio.** Il lavoro sulle Pianure aveva indicato libere le fasce x 20..60, z 320..420 e x -140..-100, z 220..300: le zone est e ovest partono da lì.
- **Differenze tra le tavole.** La mappa ha due mulini (ne basta uno). La porta nella tavola dei moduli è una casa con campana, non il varco sulla strada: vale la versione di mappa e veduta.
- **Cisterna.** Richiede un foro nel terreno (Terrain3D) e una via d'uscita comoda.

## Tavole di dettaglio approvate (24/12/2026)

Valerio ha approvato le tavole `assets/art/concept/environments/hollow-plains-dettagli-*.jpg`: vanno in produzione così. Vale anche per la cisterna quando riprende.
