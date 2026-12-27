# Pulizia del movimento e controllo di qualità

Lavora sul formato `Motion` (`../motion.py`), sia sulla cattura sia sul rig del gioco.

```sh
python -m tools.mocap.studio.clean in.npz out.npz [--loop] [--in-place] [--keys 30:26,50:44]
                                   [--keyposes 12,30] [--kp2d f.kp2d.npz] [--map wren|soma|mappa.json]
                                   [--skid l:30:55,r:10:20] [--no-auto-skid] [--no-grip]
python -m tools.mocap.studio.clean.gate take.npz [--kp2d f.kp2d.npz] [--json esito.json]
                                   [--source prima.npz --keys 30:26] [--glb clip.glb --clip Nome]
                                   [--loop] [--in-place] [--contacts-from pulita.npz]
                                   [--skeleton rig.glb] [--skid l:30:55]
python -m tools.mocap.studio.clean.glb rig.glb Gait_Walk out.npz    # clip di un .glb -> Motion
```

Uscita del controllo: 0 `PASS`, 1 `FAIL`, 2 `INCOMPLETE` (niente fallisce, qualcosa non è misurabile).

## Passi della pulizia, nell'ordine

1. Tratti con confidenza sotto 0,3 (`--fill-below`): ricostruiti con una curva tra i fotogrammi visti; elencati
   in `meta["clean"]["filled"]`. La confidenza resta bassa: un tratto riempito non diventa "visto".
   Le gambe non si riempiono mai nei fotogrammi in cui quel piede è in appoggio (il piede scivolerebbe).
2. Scatti di uno o due fotogrammi che vanno e tornano e spiccano sul movimento intorno.
3. `--loop`: chiude il ciclo (ultimo fotogramma = primo) e filtra con continuità ai bordi.
4. Tremolio: filtro a fase zero solo dove il movimento è lento o incerto; fermo su pose chiave, impatti e appoggi;
   su un dato sicuro non sposta mai più di circa 6°.
5. `--keys sorgente:clip`: cambio di ritmo monotono.
6. Limiti di gomiti, ginocchia e polsi (solo oltre il limite).
7. Terreno piatto: toglie la deriva in altezza spostando tutto il corpo; tra gli appoggi interpola (i salti restano).
   La correzione è lisciata solo dentro ogni appoggio, mai a cavallo di uno stacco o di un atterraggio.
8. Appoggi: quelli della presa in ingresso (letti sui pixel dal lettore) restano; si scarta solo un fotogramma
   col piede a più di 15 cm dal terreno e non si accorciano. Solo se la presa non ne ha (o è un GEM grezzo)
   sono ricavati da velocità e altezza del piede. `meta["clean"]["contacts_from"]`: `input` o `detected`.
   Se la presa è su un `.glb` (`meta["skeleton"]`), la suola è quella della mesh (`mesh.py`), non i due punti
   delle ossa: lo stivale di Wren sporge di 2 cm dietro il tallone e di 7 cm oltre l'avampiede.
9. Peso nelle pose ferme: bacino riportato sopra i piedi (margine 8 cm, al massimo 10 cm di correzione).
10. Piedi bloccati con IK a due ossa; il bacino scende al massimo di 5 cm; la gamba non viene mai tesa oltre
    il 98,5% (un appoggio ricavato che lo richiederebbe è considerato finito) né piegata al contrario.

11. Impugnature: le braccia tornano con IK sui punti di `meta["grips"]` (solo nei fotogrammi di
    `meta["grip_report"]`); la mano tiene il suo orientamento. Scrive `meta["grip_targets"]` ed errore in cm.

Ogni passo ha il suo `--no-...` (`dejitter`, `despike`, `limits`, `ground`, `feet`, `balance`, `grip`).

## Sbandate volute (frenate, scivolate)

Si dichiarano con `--skid piede:primo:ultimo` (fotogrammi della presa in ingresso, inclusi) o con
`meta["skids"] = [{"foot": "l", "frames": [30, 55]}]`. In quei fotogrammi il piede resta a terra ma conserva
il suo percorso, e il controllo non lo conta come scivolamento (lo scrive nel dettaglio della voce 1).
Il controllo esenta solo le sbandate dichiarate.

In automatico (`skid.py`) si riconosce solo il caso netto: almeno 0,2 s, piede oltre 0,2 m/s per almeno 10 cm,
in linea retta, nella direzione del corpo, con il corpo sopra 0,5 m/s che rallenta di almeno il 20%. Lo
scivolamento da cattura somiglia a una sbandata, quindi i casi dubbi restano bloccati: vanno dichiarati. Le
sbandate trovate così sono segnate `auto`: la pulizia le lascia scorrere, ma il controllo le giudica come
appoggi (per esentarle vanno dichiarate).

## Controllo delle articolazioni

Per una presa sullo scheletro di Wren il controllo esporta da solo un `.glb` temporaneo (scheletro da
`meta["skeleton"]` o `--skeleton`) e lancia `wren_motion_check.py`. Per altri scheletri serve `--glb`. Il nome
della clip (`--clip`, altrimenti quello del file) decide se valgono i limiti delle andature.

## Nomi delle articolazioni

`rig.PRESETS` ha `soma` (cattura) e `wren` (ossa `DEF-*`), scelti da soli. Per un altro scheletro:
`--map mappa.json` con `{"ruolo": "nome"}` (ruoli: `pelvis`, `chest`, `neck`, `head`, e per `l_`/`r_`:
`upper_arm forearm hand palm thigh shin foot toe toe_end`). Il formato presume che a riposo il personaggio
guardi +Z, con la sinistra a +X e il terreno a y = 0.

## Limiti noti

- Sbandate brevi o a velocità costante non si riconoscono da sole: senza dichiararle vengono bloccate.
- Terreno piatto presunto (gradini e casse: `--no-ground`).
- La deriva in profondità della cattura non si corregge, solo lo scivolamento durante gli appoggi.
- Impugnature: si correggono le braccia, non busto né spalle; un punto fuori portata viene segnalato. Il
  contatto `surface` del retargeting non ha punti in `meta["grips"]`, quindi non viene ripristinato.
- Rotolamento del piede (tallone, poi pianta): la pulizia tiene l'orientamento del piede, non lo appiattisce.
- La voce 6 stima una sola camera ferma dagli stessi punti 2D: assorbe parte dell'errore di direzione.
- Voce 7: serve la ripresa di partenza; non la confronta direttamente col video.
- Contatti delle mani copiati dall'ingresso, non ricalcolati.
- `--keys` insieme a `--loop` non è supportato.

Test: `python -m unittest tools.mocap.studio.tests.test_clean`
