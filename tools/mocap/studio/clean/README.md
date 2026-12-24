# Pulizia del movimento e controllo di qualità

Lavora sul formato `Motion` (`../motion.py`), sia sulla cattura sia sul rig del gioco.

```sh
python -m tools.mocap.studio.clean in.npz out.npz [--loop] [--in-place] [--keys 30:26,50:44]
                                   [--keyposes 12,30] [--kp2d f.kp2d.npz] [--map wren|soma|mappa.json]
python -m tools.mocap.studio.clean.gate take.npz [--kp2d f.kp2d.npz] [--json esito.json]
                                   [--source prima.npz --keys 30:26] [--glb clip.glb --clip Nome]
                                   [--loop] [--in-place] [--contacts-from pulita.npz]
python -m tools.mocap.studio.clean.glb rig.glb Gait_Walk out.npz    # clip di un .glb -> Motion
```

Uscita del controllo: 0 `PASS`, 1 `FAIL`, 2 `INCOMPLETE` (niente fallisce, qualcosa non è misurabile).

## Passi della pulizia, nell'ordine

1. Tratti con confidenza sotto 0,3 (`--fill-below`): ricostruiti con una curva tra i fotogrammi visti; elencati
   in `meta["clean"]["filled"]`. La confidenza resta bassa: un tratto riempito non diventa "visto".
2. Scatti di uno o due fotogrammi che vanno e tornano e spiccano sul movimento intorno.
3. `--loop`: chiude il ciclo (ultimo fotogramma = primo) e filtra con continuità ai bordi.
4. Tremolio: filtro a fase zero solo dove il movimento è lento o incerto; fermo su pose chiave, impatti e appoggi;
   su un dato sicuro non sposta mai più di circa 6°.
5. `--keys sorgente:clip`: cambio di ritmo monotono.
6. Limiti di gomiti, ginocchia e polsi (solo oltre il limite).
7. Terreno piatto: toglie la deriva in altezza spostando tutto il corpo; tra gli appoggi interpola (i salti restano).
8. Appoggi: ricavati da velocità e altezza di tallone, avampiede e punta.
9. Peso nelle pose ferme: bacino riportato sopra i piedi (margine 8 cm, al massimo 10 cm di correzione).
10. Piedi bloccati con IK a due ossa; il bacino scende al massimo di 5 cm; la gamba non viene mai tesa oltre
    il 98,5% (un appoggio che lo richiederebbe è considerato finito) né piegata al contrario.

Ogni passo ha il suo `--no-...` (`dejitter`, `despike`, `limits`, `ground`, `feet`, `balance`).

## Nomi delle articolazioni

`rig.PRESETS` ha `soma` (cattura) e `wren` (ossa `DEF-*`), scelti da soli. Per un altro scheletro:
`--map mappa.json` con `{"ruolo": "nome"}` (ruoli: `pelvis`, `chest`, `neck`, `head`, e per `l_`/`r_`:
`upper_arm forearm hand palm thigh shin foot toe toe_end`). Il formato presume che a riposo il personaggio
guardi +Z, con la sinistra a +X e il terreno a y = 0.

## Limiti noti

- Un appoggio vero e uno scivolamento voluto (frenata strisciata) non si distinguono: una sbandata sotto
  0,9 m/s viene bloccata. In quel caso usare `--no-feet`.
- Terreno piatto presunto (gradini e casse: `--no-ground`).
- La deriva in profondità della cattura non si corregge, solo lo scivolamento durante gli appoggi.
- Impugnature (voce 9): la pulizia non le mantiene; il controllo le misura solo con `meta["grips"]`.
- La voce 6 stima una sola camera ferma dagli stessi punti 2D: assorbe parte dell'errore di direzione.
- Voce 7: serve la ripresa di partenza; non la confronta direttamente col video.
- Contatti delle mani copiati dall'ingresso, non ricalcolati.
- `--keys` insieme a `--loop` non è supportato.

Test: `python -m unittest tools.mocap.studio.tests.test_clean`
